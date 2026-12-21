"""Daily profile frame: run RF-DETR on Wikimedia's picture of the day and draw it.

Writes assets/frame-dark.svg and assets/frame-light.svg, and rewrites the
frame caption in README.md. If VLM_URL points at an OpenAI-compatible server
with a vision model (llama.cpp's llama-server in the workflow), that model also
captions the picture and grades its caption against the human one.
Nothing is written unless every step succeeds, so a failed run leaves the
last good frame in place.

Run: python scripts/frame.py [--date YYYY-MM-DD]
     VLM_URL=http://127.0.0.1:8080 python scripts/frame.py   # with a local llama-server
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import io
import json
import os
import re
import sys
import time
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
README = ROOT / "README.md"
HISTORY = ASSETS / "frame-history.json"  # pictures already shown, so none repeats
USER = "crockrocks"
UA = {"User-Agent": "profile-frame/1.0 (daily GitHub profile renderer; python-requests)"}

THRESHOLD = 0.5
SEARCH_DAYS = 60  # pictures checked per run, at most
IMG_W, MAX_IMG_H = 952, 560

VLM_URL = os.environ.get("VLM_URL", "").rstrip("/")
VLM_NAME = os.environ.get("VLM_NAME", "vlm")
CAPTION_PROMPT = ("Caption this photo in 6 to 10 words, as one line with no full stop. "
                  "Name the main subject as specifically as you can.")
SHORTEN_PROMPT = "Rewrite this caption in at most 10 words, as one line with no full stop: \"{cap}\""
CAPTION_CHARS = 80  # what fits on the VLM SAYS line
JUDGE_PROMPT = ("Expert caption of a photo: \"{human}\"\nModel caption of the same photo: \"{model}\"\n"
                "Fill in: subject = the photo's main subject per the expert caption, in 1 to 4 words; "
                "named = true if the model caption names that subject or a correct, less specific word for it; "
                "missed = the most specific name of the subject that the model caption lacks "
                "(its species, model or proper name), at most 5 words, or an empty string.")
JUDGE_SCHEMA = dict(type="object", required=["subject", "named", "missed"], properties=dict(
    subject=dict(type="string"), named=dict(type="boolean"), missed=dict(type="string")))

THEMES = {  # lavender for what a model found, lime for signals and evals
    "dark": dict(bg="#0c0b10", line="#24212e", text="#ece9f5", muted="#8a8699",
                 hot="#b8a4ff", cool="#c8f560", frame="#3b3749", ink="#0c0b10"),
    "light": dict(bg="#f6f4fa", line="#e0dcea", text="#1a1726", muted="#6c687a",
                  hot="#6a4fd6", cool="#4d7c0f", frame="#bdb6cc", ink="#ffffff"),
}


# ------------------------------------------------------------------ inputs
def picture_of_the_day(day: dt.date) -> dict | None:
    url = f"https://en.wikipedia.org/api/rest_v1/feed/featured/{day:%Y/%m/%d}"
    r = requests.get(url, headers=UA, timeout=30)
    if r.status_code == 404:  # no feed for that day (yet)
        return None
    r.raise_for_status()
    im = r.json().get("image")
    if not im or "thumbnail" not in im:
        return None
    desc = re.sub(r"<[^>]+>|\s+", " ", (im.get("description") or {}).get("text", "")).strip().rstrip(".")
    title = desc or re.sub(r"^File:|\.(jpe?g|png|tiff?|webp)$", "", im["title"], flags=re.I)
    full = title
    if len(title) > 90:
        title = title[:89].rsplit(" ", 1)[0] + "…"
    artist_html = (im.get("artist") or {}).get("html") or (im.get("artist") or {}).get("text", "unknown")
    artist = re.sub(r"<br\s*/?>", "; ", artist_html, flags=re.I)
    artist = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", artist)).strip(" ;")
    return dict(day=day, title=title, full=full, artist=artist[:60],
                license=(im.get("license") or {}).get("type", "see file page"),
                page=im.get("file_page", "https://commons.wikimedia.org"),
                src=im["thumbnail"]["source"])


def download(src: str) -> Image.Image:
    r = requests.get(src, headers=UA, timeout=60)
    r.raise_for_status()
    return Image.open(io.BytesIO(r.content)).convert("RGB")


# ------------------------------------------------------------------ model
def detect(model, img: Image.Image):
    model.predict(img, threshold=THRESHOLD)  # warm-up, so the timing below is steady-state
    t = time.perf_counter()
    det = model.predict(img, threshold=THRESHOLD)
    ms = (time.perf_counter() - t) * 1000
    # RF-DETR returns COCO category ids (1-90, with gaps), not indexes into an 80-name list
    from rfdetr.assets.coco_classes import COCO_CLASSES
    boxes = [dict(xyxy=[float(v) for v in xyxy], label=COCO_CLASSES.get(int(c), f"class {int(c)}"), conf=float(p))
             for xyxy, c, p in zip(det.xyxy, det.class_id, det.confidence)]
    boxes.sort(key=lambda b: -b["conf"])
    return boxes[:12], ms


def chat(content, max_tokens: int, schema: dict | None = None) -> str:
    body = dict(messages=[dict(role="user", content=content)], max_tokens=max_tokens, temperature=0)
    if schema:  # llama-server constrains the output to this JSON schema
        body["response_format"] = dict(type="json_schema", json_schema=dict(name="grade", schema=schema))
    r = requests.post(f"{VLM_URL}/v1/chat/completions", timeout=300, json=body)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


def one_line(text: str) -> str:
    line = next((x for x in text.splitlines() if x.strip()), "")
    return re.sub(r"\s+", " ", line).strip(" \"'*").rstrip(".")


def second_opinion(img: Image.Image, human: str) -> dict | None:
    """Caption the picture with the vision-language model, then have it grade itself."""
    if not VLM_URL:
        return None
    small = img.copy()
    small.thumbnail((640, 640))
    buf = io.BytesIO()
    small.save(buf, "JPEG", quality=88)
    url = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    try:
        t = time.perf_counter()
        cap = one_line(chat([dict(type="image_url", image_url=dict(url=url)), dict(type="text", text=CAPTION_PROMPT)], 32))
        secs = time.perf_counter() - t
        if len(cap) > CAPTION_CHARS or len(cap.split()) > 12:  # too long, or cut off by the token limit
            cap = one_line(chat(SHORTEN_PROMPT.format(cap=cap), 32))
        grade = json.loads(chat(JUDGE_PROMPT.format(human=human, model=cap), 80, JUDGE_SCHEMA))
    except (requests.RequestException, KeyError, IndexError, ValueError) as e:
        print("vlm skipped:", e)
        return None
    # The verdict is decided here from the structured grade, not by the model's own wording.
    subject = str(grade.get("subject", "")).strip(" .").lower()[:28] or "subject"
    missed = str(grade.get("missed", "")).strip(" .")[:32]
    if grade.get("named") is not True:
        verdict, note = "miss", f"missed the {subject}"
    elif missed and missed.lower() not in ("none", "n/a", "nothing"):
        verdict, note = "partial", f"right subject, not \"{missed}\""
    else:
        verdict, note = "match", f"named the {subject}"
    if len(cap) > CAPTION_CHARS:  # last resort; the two passes above almost always fit
        cap = cap[:CAPTION_CHARS].rsplit(" ", 1)[0]
    print(f"vlm: {cap!r} -> {verdict} | {note} ({secs:.1f} s)")
    return dict(caption=cap, verdict=verdict, note=note, secs=secs, name=VLM_NAME)


# ------------------------------------------------------------------ render
def summary(boxes) -> str:
    if not boxes:
        return "nothing above 0.50"
    counts = Counter(b["label"] for b in boxes)
    return ", ".join(f"{c} {lbl}" if c == 1 else f"{c} {lbl}s" for lbl, c in counts.most_common(4))


def render(theme: str, img: Image.Image, boxes, ms: float, pic: dict, where: str, vlm: dict | None) -> str:
    t = THEMES[theme]
    W = 1000
    scale = min(IMG_W / img.width, MAX_IMG_H / img.height)
    iw, ih = round(img.width * scale), round(img.height * scale)
    ix, iy = (W - iw) // 2, 70
    H = iy + ih + 96 + (56 if vlm else 0)

    buf = io.BytesIO()
    img.resize((iw, ih), Image.LANCZOS).save(buf, "JPEG", quality=78, optimize=True)
    data = base64.b64encode(buf.getvalue()).decode()

    mono = "ui-monospace,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
    style = f"""<style>
.m{{font-family:{mono}}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:.15}}}}
@keyframes draw{{from{{stroke-dashoffset:var(--p)}}to{{stroke-dashoffset:0}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes scan{{from{{transform:translateY({iy}px)}}to{{transform:translateY({iy+ih}px)}}}}
.rec{{animation:blink 1.4s steps(1) infinite}}
.box{{animation:draw .9s ease-out both}}
.tag{{animation:fade .4s ease-out both}}
.scan{{animation:scan 5s linear infinite}}
</style>"""
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', style,
         f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>',
         f'<circle class="rec" cx="30" cy="38" r="5" fill="#ff4d4d"/>',
         f'<text x="42" y="43" class="m" font-size="13" fill="{t["text"]}">REC</text>',
         f'<text x="84" y="43" class="m" font-size="13" fill="{t["muted"]}">CAM_01  /  HARSH PANT  /  DAILY FRAME {pic["frame_day"]:%Y-%m-%d}</text>',
         f'<text x="{W-24}" y="43" class="m" font-size="13" fill="{t["muted"]}" text-anchor="end">rf-detr-nano  ·  {where}</text>',
         f'<image x="{ix}" y="{iy}" width="{iw}" height="{ih}" preserveAspectRatio="none" xlink:href="data:image/jpeg;base64,{data}"/>',
         f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="none" stroke="{t["line"]}"/>']

    n = 16  # viewfinder corner brackets around the picture
    for cx, cy, dx, dy in ((ix - 8, iy - 8, 1, 1), (ix + iw + 8, iy - 8, -1, 1),
                           (ix - 8, iy + ih + 8, 1, -1), (ix + iw + 8, iy + ih + 8, -1, -1)):
        o.append(f'<path d="M{cx+dx*n},{cy} H{cx} V{cy+dy*n}" fill="none" stroke="{t["frame"]}" stroke-width="1.5"/>')

    for i, b in enumerate(boxes):
        x1, y1, x2, y2 = (v * scale for v in b["xyxy"])
        x1, y1, x2, y2 = ix + x1, iy + y1, ix + x2, iy + y2
        w, h = max(x2 - x1, 2), max(y2 - y1, 2)
        per = 2 * (w + h)
        delay = 0.35 + i * 0.18
        o.append(f'<rect class="box" style="--p:{per:.0f};animation-delay:{delay:.2f}s" x="{x1:.1f}" y="{y1:.1f}" '
                 f'width="{w:.1f}" height="{h:.1f}" fill="none" stroke="{t["hot"]}" stroke-width="2" '
                 f'stroke-dasharray="{per:.0f}"/>')
        label = f'{b["label"]} {b["conf"]:.2f}'
        lw = len(label) * 13 * 0.62 + 14
        lx = min(max(x1, ix), ix + iw - lw)
        ly = y1 - 22 if y1 - 22 >= iy else y1
        o.append(f'<g class="tag" style="animation-delay:{delay+0.5:.2f}s">'
                 f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{lw:.0f}" height="22" fill="{t["hot"]}"/>'
                 f'<text x="{lx+7:.1f}" y="{ly+15.5:.1f}" class="m" font-size="13" font-weight="700" fill="{t["ink"]}">{escape(label)}</text></g>')

    o.append(f'<g class="scan"><rect x="{ix}" y="0" width="{iw}" height="1.5" fill="{t["cool"]}" fill-opacity=".55"/></g>')

    y = iy + ih + 44
    title = pic["title"] if len(pic["title"]) <= 58 else pic["title"][:57] + "…"
    o += [f'<text x="24" y="{y}" class="m" font-size="12" fill="{t["muted"]}">DETECTED</text>',
          f'<text x="104" y="{y}" class="m" font-size="14" fill="{t["text"]}">{escape(summary(boxes))}</text>',
          f'<text x="{W-24}" y="{y}" class="m" font-size="12" fill="{t["muted"]}" text-anchor="end">LATENCY '
          f'<tspan fill="{t["cool"]}" font-size="14">{ms:.0f} ms</tspan></text>']
    if vlm:
        tone = {"match": t["cool"], "partial": t["hot"]}.get(vlm["verdict"], t["muted"])
        note = f'  ·  {vlm["note"]}'
        o += [f'<text x="24" y="{y+28}" class="m" font-size="12" fill="{t["muted"]}">VLM SAYS</text>',
              f'<text x="104" y="{y+28}" class="m" font-size="14" fill="{t["hot"]}">“{escape(vlm["caption"])}”</text>',
              f'<text x="24" y="{y+56}" class="m" font-size="12" fill="{t["muted"]}">VERDICT</text>',
              f'<text x="104" y="{y+56}" class="m" font-size="14" fill="{t["text"]}"><tspan fill="{tone}">{vlm["verdict"]}</tspan>'
              f'{escape(note)}</text>',
              f'<text x="{W-24}" y="{y+56}" class="m" font-size="12" fill="{t["muted"]}" text-anchor="end">'
              f'{escape(vlm["name"])}  ·  llama.cpp  ·  <tspan fill="{t["cool"]}">{vlm["secs"]:.0f} s</tspan></text>']
        y += 56
    o += [f'<text x="24" y="{y+28}" class="m" font-size="12" fill="{t["muted"]}">SOURCE</text>',
          f'<text x="104" y="{y+28}" class="m" font-size="12" fill="{t["muted"]}">{escape(title)}  ·  '
          f'{escape(pic["artist"])}  ·  {escape(pic["license"])}  ·  Wikimedia Commons</text>',
          "</svg>\n"]
    return "".join(o)


# ------------------------------------------------------------------ readme
def replace_block(text: str, name: str, body: str) -> str:
    pat = re.compile(rf"(<!-- {name}:start -->).*?(<!-- {name}:end -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"README is missing the {name} markers")
    return pat.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(2)}", text)


def caption(pic, boxes, ms, where, vlm) -> str:
    found = summary(boxes) if boxes else "nothing it was confident about"
    potd = "picture of the day" if pic["day"] == pic["frame_day"] else f"picture of the day for {pic['day'].day} {pic['day']:%B %Y}"
    text = (f"<sub>Today's frame: RF-DETR Nano ({where}) looked at Wikimedia Commons' {potd}, "
            f"[{pic['title']}]({pic['page']}) by {pic['artist']} ({pic['license']}), and found {found} "
            f"in {ms:.0f} ms.")
    if vlm:
        graded = f"graded itself **{vlm['verdict']}** ({vlm['note']})"
        text += (f" {vlm['name']}, a small vision-language model run with llama.cpp on the same machine, "
                 f"described it as “{vlm['caption']}” and then {graded} against the human caption.")
    return text + " A GitHub Action in this repo redraws all of it every morning.</sub>"


# ------------------------------------------------------------------ main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", type=dt.date.fromisoformat, default=dt.datetime.now(dt.timezone.utc).date())
    args = ap.parse_args()
    sys.stdout.reconfigure(errors="replace")  # picture titles are often non-ASCII

    from rfdetr import RFDETRNano  # imported late: slow, and not needed for --help
    model = RFDETRNano()
    where = "github actions cpu" if os.environ.get("GITHUB_ACTIONS") else "local cpu"

    history = json.loads(HISTORY.read_text(encoding="utf-8")) if HISTORY.exists() else []
    shown = {h["page"] for h in history}

    # Today's picture if the model finds something in it. Otherwise keep walking back
    # through the archive from the oldest picture already shown: every day between that
    # one and today was either shown or had no detections, and the model is deterministic,
    # so nothing is checked twice and the archive (10+ years) never runs dry.
    oldest = min((dt.date.fromisoformat(h["picture_day"]) for h in history), default=args.date)
    days = [args.date] + [oldest - dt.timedelta(days=i) for i in range(1, SEARCH_DAYS + 1)]
    chosen = fallback = None
    for day in days:
        pic = picture_of_the_day(day)
        if not pic or pic["page"] in shown:
            continue
        img = download(pic["src"])
        boxes, ms = detect(model, img)
        print(f"{pic['day']} {pic['title'][:50]!r}: {summary(boxes)} ({ms:.0f} ms)")
        if day == args.date:
            fallback = (pic, img, boxes, ms)
        if boxes:
            chosen = (pic, img, boxes, ms)
            break
    chosen = chosen or fallback
    if chosen is None:
        sys.exit("no unused picture of the day found")
    pic, img, boxes, ms = chosen
    pic["frame_day"] = args.date
    history = (history + [dict(frame=str(args.date), picture_day=str(pic["day"]), page=pic["page"])])[-400:]

    vlm = second_opinion(img, pic["full"])
    files = {ASSETS / f"frame-{th}.svg": render(th, img, boxes, ms, pic, where, vlm) for th in THEMES}
    files[README] = replace_block(README.read_text(encoding="utf-8"), "frame", caption(pic, boxes, ms, where, vlm))
    files[HISTORY] = json.dumps(history, indent=1) + "\n"

    ASSETS.mkdir(exist_ok=True)
    for path, content in files.items():
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(content, encoding="utf-8", newline="\n")
        tmp.replace(path)
    print("wrote", ", ".join(p.name for p in files))


if __name__ == "__main__":
    main()
