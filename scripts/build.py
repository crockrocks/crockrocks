"""Generate the SVG cards in assets/ for the profile README.

Run: python scripts/build.py
Edit the content in PROJECTS / STACK / ABOUT below, then re-run and commit.
Text sits at fixed positions, so keep lines about as long as the current ones.
"""
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

BG, PANEL, LINE, TEXT, MUTED, SOFT = "#0d0f12", "#14171c", "#232830", "#ebe8e2", "#868c96", "#b9bdc5"
HOT, COOL = "#ff7a45", "#5ad1c8"

STYLE = f"""<style>
.serif{{font-family:Georgia,'Times New Roman',serif}}
.mono{{font-family:ui-monospace,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace}}
.sans{{font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif}}
</style>"""


def svg(w, h, body, extra_style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f"{STYLE}{extra_style}{body}</svg>\n")


def card(w, h):
    return f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{BG}" stroke="{LINE}"/>'


def brackets(x, y, w, h, color, n=16, sw=2):
    """Detection-box corner brackets."""
    p = []
    for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        p.append(f"M{cx+dx*n},{cy} H{cx} V{cy+dy*n}")
    return f'<path d="{" ".join(p)}" fill="none" stroke="{color}" stroke-width="{sw}"/>'


def header(num, title, meta, w=1000):
    return (f'<text x="40" y="58" class="mono" font-size="13" fill="{HOT}">[{num}]</text>'
            f'<text x="88" y="62" class="serif" font-size="40" font-style="italic" fill="{TEXT}">{escape(title)}</text>'
            f'<text x="{w-40}" y="58" class="mono" font-size="12" fill="{MUTED}" text-anchor="end">{escape(meta)}</text>'
            f'<line x1="40" y1="86" x2="{w-40}" y2="86" stroke="{LINE}"/>')


def chip(x, y, label, size=12, stroke=LINE, fill="none", color=SOFT):
    w = len(label) * size * 0.62 + 20
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{size*2:.0f}" rx="{size:.0f}" fill="{fill}" stroke="{stroke}"/>'
            f'<text x="{x+w/2:.0f}" y="{y+size*1.38:.0f}" class="mono" font-size="{size}" fill="{color}" text-anchor="middle">{escape(label)}</text>'), w


# ---------------------------------------------------------------- hero
def hero():
    W, H = 1000, 380
    vx, vy = 830, 196
    style = f"""<style>
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:.15}}}}
@keyframes scan{{from{{transform:translateY(24px)}}to{{transform:translateY(352px)}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes track{{0%{{transform:translate(-38px,-30px)}}30%{{transform:translate(22px,-8px)}}60%{{transform:translate(-6px,30px)}}100%{{transform:translate(-38px,-30px)}}}}
.rec{{animation:blink 1.4s steps(1) infinite}}
.scan{{animation:scan 6s linear infinite}}
.ring{{transform-origin:{vx}px {vy}px;animation:spin 24s linear infinite}}
.trk{{animation:track 7s ease-in-out infinite}}
</style>"""
    b = [card(W, H),
         '<defs><pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
         f'<circle cx="2" cy="2" r="1" fill="#1b2028"/></pattern>'
         f'<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{HOT}" stop-opacity=".16"/>'
         f'<stop offset="1" stop-color="{HOT}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{COOL}" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="{COOL}" stop-opacity=".22"/></linearGradient></defs>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="url(#dots)"/>',
         f'<ellipse cx="340" cy="196" rx="360" ry="170" fill="url(#glow)"/>',
         brackets(20, 20, W - 40, H - 40, "#3a414c", n=22, sw=1.5),
         # HUD
         f'<circle class="rec" cx="44" cy="46" r="5" fill="#ff4d4d"/>',
         f'<text x="56" y="51" class="mono" font-size="13" fill="{TEXT}">REC</text>',
         f'<text x="100" y="51" class="mono" font-size="13" fill="{MUTED}">CAM_01  /  github.com/crockrocks</text>',
         f'<text x="{W-44}" y="51" class="mono" font-size="13" fill="{MUTED}" text-anchor="end">NOIDA, IN  ·  LIVE</text>',
         # name in a detection box
         f'<rect x="48" y="118" width="604" height="150" fill="none" stroke="{HOT}" stroke-width="2"/>',
         f'<rect x="48" y="92" width="172" height="26" fill="{HOT}"/>',
         f'<text x="58" y="110" class="mono" font-size="14" font-weight="700" fill="{BG}">ml_engineer  0.98</text>',
         f'<text x="74" y="232" class="serif" font-size="112" font-style="italic" fill="{TEXT}" textLength="552" lengthAdjust="spacingAndGlyphs">Harsh Pant</text>',
         f'<text x="48" y="310" class="sans" font-size="21" fill="{TEXT}">I build software that sees, listens and talks.</text>',
         f'<text x="48" y="340" class="mono" font-size="14" fill="{MUTED}">computer vision  ·  voice agents  ·  LLM systems</text>',
         # viewfinder
         f'<circle cx="{vx}" cy="{vy}" r="92" fill="none" stroke="#2a3038"/>',
         f'<circle class="ring" cx="{vx}" cy="{vy}" r="108" fill="none" stroke="{COOL}" stroke-opacity=".55" stroke-dasharray="3 11"/>',
         f'<path d="M{vx-120},{vy} H{vx-70} M{vx+70},{vy} H{vx+120} M{vx},{vy-120} V{vy-70} M{vx},{vy+70} V{vy+120}" stroke="#3a414c"/>',
         f'<circle cx="{vx}" cy="{vy}" r="3" fill="{HOT}"/>',
         f'<g class="trk"><g transform="translate({vx},{vy})">'
         f'<rect x="-22" y="-22" width="44" height="44" fill="none" stroke="{COOL}" stroke-width="1.5"/>'
         f'<text x="-22" y="-28" class="mono" font-size="10" fill="{COOL}">track_07</text></g></g>',
         f'<text x="{W-44}" y="340" class="mono" font-size="12" fill="{MUTED}" text-anchor="end">FPS 30.0   OBJ 02   LAT 41ms</text>',
         # scanline
         f'<g class="scan"><rect x="22" y="-40" width="{W-44}" height="40" fill="url(#scan)"/>'
         f'<rect x="22" y="0" width="{W-44}" height="1" fill="{COOL}" fill-opacity=".5"/></g>']
    return svg(W, H, "".join(b), style)


# ---------------------------------------------------------------- marquee
TICKER = ["COMPUTER VISION", "REAL-TIME VIDEO", "VOICE AGENTS", "INDIC SPEECH",
          "AGENTIC RAG", "LLM EVALS", "EDGE INFERENCE", "PYTHON"]


def marquee():
    W, H, fs = 1000, 46, 15
    xs, x = [], 0.0
    for t in TICKER:
        xs.append(x)
        x += len(t) * (fs * 0.62 + 1.5) + 56
    period = round(x)
    items = []
    for copy in (0, period):
        for t, tx in zip(TICKER, xs):
            items.append(f'<text x="{tx+copy:.0f}" y="29" class="mono" font-size="{fs}" font-weight="700" '
                         f'letter-spacing="1.5" fill="{BG}">{t}</text>')
            items.append(f'<text x="{tx+copy-30:.0f}" y="29" class="mono" font-size="12" fill="{BG}">◆</text>')
    style = (f"<style>@keyframes run{{to{{transform:translateX(-{period}px)}}}}"
             f".run{{animation:run {period/55:.0f}s linear infinite}}</style>")
    body = (f'<defs><clipPath id="c"><rect width="{W}" height="{H}" rx="10"/></clipPath></defs>'
            f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{HOT}"/>'
            f'<g class="run"><g transform="translate(40,0)">{"".join(items)}</g></g></g>')
    return svg(W, H, body, style)


# ---------------------------------------------------------------- about
ABOUT = ["I like the unglamorous middle part: getting",
         "models out of notebooks and into systems that",
         "run all day on real cameras and phone lines."]
FACTS = [("BASED", "Noida, India"), ("DOING", "ML engineering, 2.5 yrs"),
         ("STUDIED", "B.Tech AI, 2025"), ("WRITES", "Python, mostly")]


def about():
    W, H = 1000, 266
    b = [card(W, H), header("01", "About", "who / what")]
    for i, line in enumerate(ABOUT):
        b.append(f'<text x="40" y="{142+i*38}" class="serif" font-size="27" fill="{TEXT}">{escape(line)}</text>')
    b.append(f'<line x1="690" y1="112" x2="690" y2="236" stroke="{LINE}"/>')
    for i, (k, v) in enumerate(FACTS):
        y = 132 + i * 30
        b.append(f'<text x="714" y="{y}" class="mono" font-size="12" fill="{MUTED}">{k}</text>'
                 f'<text x="796" y="{y}" class="mono" font-size="13" fill="{TEXT}">{escape(v)}</text>')
    return svg(W, H, "".join(b))


# ---------------------------------------------------------------- projects
PROJECTS = [
    dict(slug="interviewassist", title="InterviewAssist", tag="AGENTIC RAG", color=COOL,
         desc=["Screens candidates with a LangGraph pipeline:",
               "routes each question, searches Qdrant with dense",
               "+ BM25, rewrites weak queries, scores with RAGAS."],
         chips=["LangGraph", "Qdrant", "FastAPI", "RAGAS"]),
    dict(slug="business-use-case", title="Business_Use_Case", tag="MULTI-AGENT", color=COOL,
         desc=["Give it a company: it researches the industry,",
               "finds where AI/ML fits, and writes the full",
               "use-case report. Three agents behind a Flask API."],
         chips=["Multi-agent", "LLMs", "Web search", "Flask"]),
    dict(slug="phone-agent-indic", title="phone-agent-indic", tag="BUILDING", color=HOT,
         desc=["A Hindi/English phone receptionist for clinics.",
               "Calls arrive over Plivo SIP; LiveKit runs speech-",
               "to-text, an LLM and text-to-speech in real time."],
         chips=["LiveKit", "Plivo SIP", "Sarvam", "Python"]),
    dict(slug="bud", title="BUD", tag="FIRST PROJECT", color=MUTED,
         desc=["An AI companion app where you chat with",
               "characters. Flutter app, two Python model",
               "services, and a React web version."],
         chips=["Flutter", "Python", "React", "Firebase"]),
]


def project(i, p):
    W, H = 490, 250
    b = [card(W, H), brackets(10, 10, W - 20, H - 20, p["color"], n=14, sw=1.5),
         f'<text x="30" y="44" class="mono" font-size="12" fill="{MUTED}">P/{i:02d}</text>']
    pw = len(p["tag"]) * 11 * 0.62 + 20
    b.append(f'<rect x="{W-30-pw:.0f}" y="28" width="{pw:.0f}" height="22" rx="11" fill="none" stroke="{p["color"]}"/>'
             f'<text x="{W-30-pw/2:.0f}" y="43" class="mono" font-size="11" fill="{p["color"]}" text-anchor="middle">{p["tag"]}</text>')
    b.append(f'<text x="30" y="98" class="serif" font-size="34" fill="{TEXT}">{escape(p["title"])}</text>')
    for j, line in enumerate(p["desc"]):
        b.append(f'<text x="30" y="{134+j*23}" class="sans" font-size="16" fill="{SOFT}">{escape(line)}</text>')
    x = 30
    for c in p["chips"]:
        s, w = chip(x, 200, c)
        b.append(s)
        x += w + 8
    return svg(W, H, "".join(b))


def projects_header():
    W, H = 1000, 100
    return svg(W, H, card(W, H) + header("02", "Projects", "personal · open source"))


# ---------------------------------------------------------------- stack
STACK = [("VISION", ["PyTorch", "OpenCV", "YOLO", "RF-DETR", "SAM2 / SeC", "ONNX Runtime", "CUDA"]),
         ("LLMS & VOICE", ["LangGraph", "Qdrant", "RAGAS", "llama.cpp", "vLLM", "LiveKit", "Whisper"]),
         ("BACKEND", ["Python", "FastAPI", "Flask", "Docker", "NATS", "Redis", "PostgreSQL"]),
         ("FRONTEND", ["React", "TypeScript", "Tailwind", "Flutter"])]


def stack():
    W = 1000
    H = 120 + len(STACK) * 50
    b = [card(W, H), header("03", "Stack", "tools I reach for")]
    for i, (label, items) in enumerate(STACK):
        y = 116 + i * 50
        b.append(f'<text x="40" y="{y+18}" class="mono" font-size="12" fill="{MUTED}">{escape(label)}</text>')
        x = 190
        for it in items:
            s, w = chip(x, y, it, size=13, stroke="#2c323b", fill=PANEL, color=TEXT)
            b.append(s)
            x += w + 10
    return svg(W, H, "".join(b))


# ---------------------------------------------------------------- now
NOW = [("building", "phone-agent-indic, a Hindi phone agent on LiveKit + Plivo"),
       ("exploring", "small vision-language models on consumer GPUs")]


def now():
    W, H = 1000, 230
    style = "<style>@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.cur{animation:blink 1.1s steps(1) infinite}</style>"
    b = [card(W, H), header("04", "Now", "december 2026")]
    for i, (k, v) in enumerate(NOW):
        y = 134 + i * 34
        b.append(f'<text x="40" y="{y}" class="mono" font-size="15" fill="{HOT}">$</text>'
                 f'<text x="62" y="{y}" class="mono" font-size="15" fill="{MUTED}">{k}</text>'
                 f'<text x="170" y="{y}" class="mono" font-size="15" fill="{TEXT}">{escape(v)}</text>')
    y = 134 + len(NOW) * 34
    b.append(f'<text x="40" y="{y}" class="mono" font-size="15" fill="{HOT}">$</text>'
             f'<rect class="cur" x="62" y="{y-14}" width="9" height="18" fill="{TEXT}"/>')
    return svg(W, H, "".join(b), style)


# ---------------------------------------------------------------- contact
def contact():
    W, H = 1000, 190
    b = [card(W, H),
         f'<text x="40" y="96" class="serif" font-size="56" font-style="italic" fill="{TEXT}">Let\'s build something.</text>',
         f'<text x="40" y="140" class="mono" font-size="14" fill="{MUTED}">portfolio <tspan dx="6">→</tspan><tspan dx="8" fill="{TEXT}">harsh-pant.vercel.app</tspan></text>',
         f'<text x="380" y="140" class="mono" font-size="14" fill="{MUTED}">linkedin <tspan dx="6">→</tspan><tspan dx="8" fill="{TEXT}">in/crockrocks</tspan></text>',
         f'<rect x="{W-252}" y="40" width="212" height="110" fill="none" stroke="{COOL}" stroke-width="1.5" stroke-dasharray="6 6"/>',
         f'<rect x="{W-252}" y="16" width="150" height="24" fill="{COOL}"/>',
         f'<text x="{W-244}" y="33" class="mono" font-size="12" font-weight="700" fill="{BG}">open_to_ideas  0.99</text>',
         f'<text x="{W-146}" y="104" class="serif" font-size="40" fill="{COOL}" text-anchor="middle">↗</text>']
    return svg(W, H, "".join(b))


def button(label, sub):
    W, H = 240, 64
    b = [card(W, H), f'<text x="22" y="30" class="mono" font-size="11" fill="{MUTED}">{escape(sub)}</text>',
         f'<text x="22" y="50" class="sans" font-size="17" font-weight="600" fill="{TEXT}">{escape(label)}</text>',
         f'<text x="{W-22}" y="44" class="serif" font-size="24" fill="{HOT}" text-anchor="end">↗</text>']
    return svg(W, H, "".join(b))


def main():
    OUT.mkdir(exist_ok=True)
    files = {"hero.svg": hero(), "marquee.svg": marquee(), "about.svg": about(),
             "projects.svg": projects_header(), "stack.svg": stack(), "now.svg": now(),
             "contact.svg": contact(),
             "btn-portfolio.svg": button("Portfolio", "harsh-pant.vercel.app"),
             "btn-linkedin.svg": button("LinkedIn", "in/crockrocks")}
    for i, p in enumerate(PROJECTS, 1):
        files[f"p-{p['slug']}.svg"] = project(i, p)
    for name, data in files.items():
        (OUT / name).write_text(data, encoding="utf-8")
    print("wrote", len(files), "files to", OUT)


if __name__ == "__main__":
    main()
