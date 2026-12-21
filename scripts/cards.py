"""Static profile cards in the same viewfinder style as the daily frame.

Writes assets/header-{dark,light}.svg and assets/project-<name>-{dark,light}.svg.
Edit the data below and rerun: python scripts/cards.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frame import ASSETS, THEMES  # noqa: E402

W = 1000
MONO = "ui-monospace,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
CH = 0.6  # monospace advance, in em

NAME = "HARSH PANT"
ROLE = ("software engineer", "computer vision · ML · LLM systems")
NOW = "exploring new trends in AI"
PLACE = "noida, india"

# Each project is a small system diagram: nodes at (column, row) and edges between them.
# kind: "io" for inputs and outputs, "model" where a model runs, "eval" for measurement.
PROJECTS = {
    "daily-frame": dict(
        blurb="This profile's frame: two models look at a fresh photo every morning, and one grades itself.",
        tags="github actions · rf-detr · llama.cpp · qwen3-vl",
        nodes={"cron": ("github actions cron", "io", 0, 0), "potd": ("picture of the day", "", 1, 0),
               "det": ("rf-detr nano", "model", 2, 0), "vlm": ("qwen3-vl 2b · llama.cpp", "model", 3, 0),
               "out": ("svg + readme commit", "io", 4, 0),
               "hist": ("history: no repeats", "", 1, 1), "grade": ("json-schema self-grade", "eval", 3, 1)},
        edges=[("cron", "potd"), ("potd", "det"), ("det", "vlm"), ("vlm", "out"), ("hist", "potd"),
               ("vlm", "grade"), ("grade", "out")]),
    "InterviewAssist": dict(
        blurb="Candidate screening as a LangGraph agent that retries weak retrieval and scores itself.",
        tags="langgraph · qdrant · fastapi · react · mlflow · k8s",
        nodes={"q": ("screening request", "io", 0, 0), "route": ("intent router", "model", 1, 0),
               "screen": ("resume screener", "model", 2, 0), "ret": ("dense + bm25", "", 3, 0),
               "grade": ("relevance grader", "model", 4, 0), "ans": ("score + why", "io", 5, 0),
               "rw": ("query rewriter", "model", 3.5, 1), "ragas": ("ragas → mlflow", "eval", 5, 1)},
        edges=[("q", "route"), ("route", "screen"), ("screen", "ret"), ("ret", "grade"), ("grade", "ans"),
               ("grade", "rw"), ("rw", "ret"), ("ans", "ragas")]),
    "Business_Use_Case": dict(
        blurb="Three agents turn a company name into a report on where AI and ML would pay off.",
        tags="flask · groq · serper",
        nodes={"in": ("company + industry", "io", 0, 0), "res": ("researcher", "model", 1, 0),
               "gen": ("use-case writer", "model", 2, 0), "col": ("resource finder", "model", 3, 0),
               "out": ("report", "io", 4, 0),
               "web": ("web search", "", 1, 1), "data": ("kaggle · hf · papers", "", 3, 1)},
        edges=[("in", "res"), ("res", "gen"), ("gen", "col"), ("col", "out"), ("web", "res"), ("data", "col")]),
    "BUD": dict(
        blurb="My first project: an AI companion you chat with as different characters, on phone and web.",
        tags="flutter · flask · react · firebase",
        nodes={"app": ("flutter app", "io", 0, 0), "web": ("react web", "io", 0, 2),
               "char": ("character model · flask", "model", 1, 0), "emo": ("emotion model · flask", "model", 1, 1),
               "auth": ("firebase sign-in", "", 1, 2), "quiz": ("personality quiz", "", 2, 2)},
        edges=[("app", "char"), ("app", "emo"), ("web", "auth"), ("auth", "quiz")]),
}


def style(extra: str = "") -> str:
    return (f"<style>.m{{font-family:{MONO}}}"
            "@keyframes pulse{0%{stroke-dashoffset:14}35%,100%{stroke-dashoffset:-100}}"
            "@keyframes ping{0%{r:4;opacity:.9}100%{r:13;opacity:0}}"
            "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
            ".sig{animation:pulse 3.2s linear infinite}.ping{animation:ping 1.8s ease-out infinite}"
            f".cur{{animation:blink 1.1s steps(1) infinite}}{extra}</style>")


def shell(t: dict, h: int) -> list[str]:
    o = [f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>']
    n, m = 14, 12  # viewfinder corner brackets
    for cx, cy, dx, dy in ((m, m, 1, 1), (W - m, m, -1, 1), (m, h - m, 1, -1), (W - m, h - m, -1, -1)):
        o.append(f'<path d="M{cx+dx*n},{cy} H{cx} V{cy+dy*n}" fill="none" stroke="{t["frame"]}" stroke-width="1.5"/>')
    return o


def header(theme: str) -> str:
    t = THEMES[theme]
    h = 128
    name_w = len(NAME) * 36 * CH + len(NAME) * 5
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">', style()]
    o += shell(t, h)
    o += [f'<text x="40" y="66" class="m" font-size="36" font-weight="700" letter-spacing="5" fill="{t["text"]}">{NAME}</text>',
          f'<rect class="cur" x="{40+name_w:.0f}" y="40" width="14" height="30" fill="{t["hot"]}"/>',
          f'<text x="40" y="98" class="m" font-size="15" fill="{t["muted"]}"><tspan fill="{t["text"]}">{ROLE[0]}</tspan>'
          f'<tspan dx="12">/</tspan><tspan dx="12">{escape(ROLE[1])}</tspan></text>']
    x = W - 40
    now_w = len("NOW") * 12 * CH
    o += [f'<text x="{x}" y="54" class="m" font-size="12" letter-spacing="2" fill="{t["muted"]}" text-anchor="end">NOW</text>',
          f'<circle cx="{x-now_w-22:.0f}" cy="50" r="4" fill="{t["cool"]}"/>',
          f'<circle class="ping" cx="{x-now_w-22:.0f}" cy="50" r="4" fill="none" stroke="{t["cool"]}" stroke-width="1.5"/>',
          f'<text x="{x}" y="78" class="m" font-size="14" fill="{t["cool"]}" text-anchor="end">{escape(NOW)}</text>',
          f'<text x="{x}" y="98" class="m" font-size="13" fill="{t["muted"]}" text-anchor="end">{escape(PLACE)}</text>',
          "</svg>\n"]
    return "".join(o)


def route(a, wa, b, wb, nh) -> str:
    """Path from node a to node b: straight within a row or column, else an elbow
    from the bottom of the upper node into the side of the lower one."""
    (ax, ay), (bx, by) = a, b
    if abs(ay - by) < 1:
        x1, x2 = (ax + wa / 2, bx - wb / 2) if bx > ax else (ax - wa / 2, bx + wb / 2)
        return f"M{x1:.1f},{ay:.1f} H{x2 - 2 if bx > ax else x2 + 2:.1f}"
    if abs(ax - bx) < 10:
        y1, y2 = (ay + nh / 2, by - nh / 2) if by > ay else (ay - nh / 2, by + nh / 2)
        return f"M{ax:.1f},{y1:.1f} V{y2 - 2 if by > ay else y2 + 2:.1f}"
    if ay < by:  # a above b
        side = bx - wb / 2 if bx > ax else bx + wb / 2
        return f"M{ax:.1f},{ay + nh / 2:.1f} Q{ax:.1f},{by:.1f} {side:.1f},{by:.1f}"
    side = ax - wa / 2 if bx < ax else ax + wa / 2
    return f"M{side:.1f},{ay:.1f} Q{bx:.1f},{ay:.1f} {bx:.1f},{by + nh / 2 + 2:.1f}"


def project(name: str, p: dict, theme: str) -> str:
    t = THEMES[theme]
    nodes, edges = p["nodes"], p["edges"]
    fs, nh = 12, 34
    widths = {k: len(lbl) * fs * CH + 24 for k, (lbl, *_rest) in nodes.items()}
    cols = max(c for *_x, c, _r in nodes.values())
    rows = max(r for *_x, _c, r in nodes.values())
    left, right, top, gap_y = 40, W - 40, 108, 62
    first = max(widths[k] for k, n in nodes.items() if n[2] == 0)
    last = max(widths[k] for k, n in nodes.items() if n[2] == cols)
    step = (right - last / 2 - left - first / 2) / cols if cols else 0
    centre = {k: (left + first / 2 + c * step, top + r * gap_y + nh / 2) for k, (_l, _k, c, r) in nodes.items()}
    h = int(top + rows * gap_y + nh + 34)

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">',
         style(), f'<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
         f'<path d="M0,0 L8,4 L0,8 z" fill="{t["frame"]}"/></marker></defs>']
    o += shell(t, h)
    o += [f'<text x="40" y="50" class="m" font-size="20" font-weight="700" fill="{t["text"]}">{escape(name)}</text>',
          f'<text x="{W-40}" y="50" class="m" font-size="12" fill="{t["muted"]}" text-anchor="end">{escape(p["tags"])}</text>',
          f'<text x="40" y="76" class="m" font-size="13" fill="{t["muted"]}">{escape(p["blurb"])}</text>']

    for i, (a, b) in enumerate(edges):
        d = route(centre[a], widths[a], centre[b], widths[b], nh)
        o.append(f'<path d="{d}" fill="none" stroke="{t["frame"]}" stroke-width="1.3" marker-end="url(#a)"/>')
        o.append(f'<path class="sig" style="animation-delay:{i * 0.32:.2f}s" d="{d}" pathLength="100" fill="none" '
                 f'stroke="{t["cool"]}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="14 200"/>')

    for k, (lbl, kind, _c, _r) in nodes.items():
        (x, y), w = centre[k], widths[k]
        stroke = {"model": t["hot"], "eval": t["cool"]}.get(kind, t["frame"])
        dash = ' stroke-dasharray="4 3"' if kind == "io" else ""
        fill = t["muted"] if kind == "io" else t["text"]
        o += [f'<rect x="{x - w/2:.1f}" y="{y - nh/2:.1f}" width="{w:.0f}" height="{nh}" rx="6" fill="{t["bg"]}" '
              f'stroke="{stroke}" stroke-width="1.3"{dash}/>',
              f'<text x="{x:.1f}" y="{y + 4.5:.1f}" class="m" font-size="{fs}" fill="{fill}" text-anchor="middle">{escape(lbl)}</text>']
    o.append("</svg>\n")
    return "".join(o)


def main() -> None:
    files = {}
    for th in THEMES:
        files[ASSETS / f"header-{th}.svg"] = header(th)
        for name, p in PROJECTS.items():
            files[ASSETS / f"project-{name.lower()}-{th}.svg"] = project(name, p, th)
    for path, content in files.items():
        path.write_text(content, encoding="utf-8", newline="\n")
    print("wrote", ", ".join(p.name for p in files))


if __name__ == "__main__":
    main()
