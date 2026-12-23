"""Build the animated SVG assets for the sharan-wut profile README.

Run:  python scripts/build_assets.py
Outputs go to assets/*.svg

All motion uses CSS animations inside the SVG. Elements are visible by
default, so the README still reads correctly if a viewer blocks animation.
"""

from pathlib import Path

from ascii_banner import svg as ascii_banner_svg

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

SANS = "ui-sans-serif,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'SFMono-Regular',Menlo,Consolas,'Courier New',monospace"

BG = "#05060f"
INK = "#e9eeff"
MUTED = "#96a3c4"
DIM = "#6b789b"
VIOLET = "#8b5cf6"
CYAN = "#22d3ee"
PINK = "#f472b6"
TEAL = "#5eead4"
GREEN = "#34d399"

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def css(extra: str = "") -> str:
    return f"""
  <style>
    .fade{{animation:fade .9s ease both}}
    .fade-up{{animation:fadeUp .9s cubic-bezier(.2,.7,.3,1) both}}
    .d1{{animation-delay:.15s}}.d2{{animation-delay:.35s}}.d3{{animation-delay:.55s}}
    .d4{{animation-delay:.75s}}.d5{{animation-delay:.95s}}.d6{{animation-delay:1.15s}}
    .d7{{animation-delay:1.35s}}.d8{{animation-delay:1.55s}}.d9{{animation-delay:1.75s}}
    @keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
    @keyframes fadeUp{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}
    .ping{{transform-box:fill-box;transform-origin:center;animation:ping 2.6s ease-out infinite}}
    @keyframes ping{{0%{{transform:scale(.6);opacity:.65}}70%{{transform:scale(2.4);opacity:0}}100%{{opacity:0}}}}
    .breathe{{transform-box:fill-box;transform-origin:center;animation:breathe 2.6s ease-in-out infinite}}
    @keyframes breathe{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.18)}}}}
    .blink{{animation:blink 1.1s steps(1) infinite}}
    @keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
    .sweep{{animation:sweep 9s cubic-bezier(.4,0,.6,1) infinite}}
    @keyframes sweep{{0%{{transform:translateX(0)}}55%,100%{{transform:translateX(1500px)}}}}
    .arrow{{animation:nudge 2.6s ease-in-out infinite}}
    @keyframes nudge{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(5px)}}}}
    .bar{{transform-box:fill-box;transform-origin:bottom;animation:bar 1.1s ease-in-out infinite}}
    @keyframes bar{{0%,100%{{transform:scaleY(.35)}}50%{{transform:scaleY(1)}}}}
    {extra}
    {REDUCED}
  </style>"""


def defs_common(extra: str = "") -> str:
    return f"""
  <defs>
    <linearGradient id="nameGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="45%" stop-color="#ded8ff"/>
      <stop offset="100%" stop-color="{CYAN}"/>
    </linearGradient>
    <linearGradient id="glass" x1="0" y1="0" x2="0.6" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.32"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.05"/>
      <stop offset="100%" stop-color="{CYAN}" stop-opacity="0.22"/>
    </linearGradient>
    <linearGradient id="aurora" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{VIOLET}"/>
      <stop offset="50%" stop-color="{CYAN}"/>
      <stop offset="100%" stop-color="{PINK}"/>
    </linearGradient>
    {extra}
  </defs>"""


def blob(cx, cy, r, color, cls, op="0.5"):
    return f"""
    <circle class="{cls}" cx="{cx}" cy="{cy}" r="{r}" fill="{color}" opacity="{op}" filter="url(#blur)"/>"""


BLOB_CSS = """
    .b1{animation:drift1 19s ease-in-out infinite alternate}
    .b2{animation:drift2 23s ease-in-out infinite alternate}
    .b3{animation:drift3 27s ease-in-out infinite alternate}
    .b4{animation:drift4 21s ease-in-out infinite alternate}
    @keyframes drift1{from{transform:translate(0,0)}to{transform:translate(70px,45px)}}
    @keyframes drift2{from{transform:translate(0,0)}to{transform:translate(-60px,-40px)}}
    @keyframes drift3{from{transform:translate(0,0)}to{transform:translate(-40px,60px)}}
    @keyframes drift4{from{transform:translate(0,0)}to{transform:translate(35px,55px)}}
"""


def panel_icon(x, y, kind, color):
    if kind == "code":
        return f"""<g transform="translate({x},{y})" stroke="{color}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path d="M9 4 2 12l7 8M21 4l7 8-7 8M16 2 13 22"/></g>"""
    if kind == "spark":
        return f"""<g transform="translate({x},{y})" stroke="{color}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <path d="M14 2l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/><path d="M25 18l1.4 3.6L30 23l-3.6 1.4L25 28l-1.4-3.6L20 23l3.6-1.4z"/></g>"""
    return f"""<g transform="translate({x},{y})" stroke="{color}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round">
      <circle cx="4" cy="22" r="3"/><circle cx="20" cy="22" r="3"/><circle cx="12" cy="4" r="3"/>
      <path d="M6 21l4-13M18 21l-4-13M7 22h10"/></g>"""


def about() -> str:
    cards = [
        ("code", VIOLET, "Full-stack products", ["Next.js, TypeScript, Node and MongoDB.", "I ship end to end: schema, API, UI."], "6s"),
        ("spark", CYAN, "AI agent engineering", ["Multi-agent workflows and prompt design", "for documents, search and assistants."], "7.5s"),
        ("flow", TEAL, "Data &amp; pipelines", ["Python ETL, API ingestion and clean", "datasets that are ready to analyse."], "9s"),
    ]
    out = []
    for i, (icon, color, title, lines, dur) in enumerate(cards):
        x = 24 + i * 392
        out.append(f"""
    <g class="fade-up d{i + 2}">
      <rect x="{x}" y="20" width="368" height="248" rx="20" fill="url(#glass)" stroke="#ffffff" stroke-opacity="0.10"/>
      <rect x="{x + 24}" y="26" width="110" height="2.5" rx="1.2" fill="{color}" opacity="0.9"/>
      <circle cx="{x + 44}" cy="70" r="24" fill="{color}" opacity="0.10"/>
      <circle class="breathe" cx="{x + 44}" cy="70" r="36" fill="{color}" opacity="0.07" style="animation-duration:{dur}"/>
      {panel_icon(x + 32, 58, icon, color)}
      <text x="{x + 24}" y="130" font-family="{SANS}" font-size="21" font-weight="700" fill="{INK}">{title}</text>
      <text x="{x + 24}" y="164" font-family="{SANS}" font-size="14.5" fill="{MUTED}">{lines[0]}</text>
      <text x="{x + 24}" y="188" font-family="{SANS}" font-size="14.5" fill="{MUTED}">{lines[1]}</text>
    </g>""")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="288" viewBox="0 0 1200 288" fill="none" role="img" aria-label="What Sharan builds">
{defs_common()}{css(BLOB_CSS)}
  <rect width="1200" height="288" fill="{BG}" rx="24"/>
  {blob(120, 260, 220, VIOLET, "b1", "0.18")}
  {blob(1080, 20, 200, CYAN, "b2", "0.14")}
  <rect x="0.5" y="0.5" width="1199" height="287" rx="24" fill="none" stroke="#ffffff" stroke-opacity="0.06"/>
  {''.join(out)}
</svg>
"""


def chip(x, y, label, color="#8fa3c8"):
    w = 13 + len(label) * 7.6
    return f"""<g>
      <rect x="{x}" y="{y}" width="{w:.0f}" height="27" rx="13.5" fill="#ffffff" fill-opacity="0.05" stroke="#ffffff" stroke-opacity="0.12"/>
      <text x="{x + w / 2:.0f}" y="{y + 18}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{color}">{label}</text>
    </g>"""


def project(num, repo, title, tagline1, tagline2, stack, color, color2):
    chips = []
    cx = 30
    for s in stack:
        chips.append(chip(cx, 244, s))
        cx += 13 + len(s) * 7.6 + 10
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400" fill="none" role="img" aria-label="{title}, project by Sharan Pranav">
{defs_common(f'''<linearGradient id="cardAccent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{color}"/><stop offset="100%" stop-color="{color2}"/>
    </linearGradient>
    <radialGradient id="cardGlow" cx="0.15" cy="0.05" r="0.9">
      <stop offset="0%" stop-color="{color}" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="{color}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="cardClip"><rect width="400" height="400" rx="22"/></clipPath>''')}{css()}
  <g clip-path="url(#cardClip)">
    <rect width="400" height="400" fill="#080b16"/>
    <rect width="400" height="400" fill="url(#cardGlow)"/>
    <rect width="400" height="3" fill="url(#cardAccent)"/>
    <circle class="breathe" cx="360" cy="56" r="64" fill="{color}" opacity="0.10" style="animation-duration:8s"/>
    <g class="fade d1">
      <text x="30" y="52" font-family="{MONO}" font-size="11" letter-spacing="2.6" fill="{DIM}">{num} &#8212; FEATURED</text>
    </g>
    <g class="fade-up d2">
      <text x="28" y="112" font-family="{SANS}" font-size="27" font-weight="700" fill="{INK}" letter-spacing="-0.6">{title}</text>
    </g>
    <g class="fade-up d3">
      <text x="30" y="158" font-family="{SANS}" font-size="15" fill="#b9c6e4">{tagline1}</text>
      <text x="30" y="181" font-family="{SANS}" font-size="15" fill="#b9c6e4">{tagline2}</text>
    </g>
    <g class="fade d4">
      <text x="30" y="232" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{DIM}">STACK</text>
      <rect x="30" y="316" width="340" height="1" fill="#ffffff" fill-opacity="0.08"/>
      {''.join(chips)}
    </g>
    <g class="fade d5">
      <text x="30" y="352" font-family="{MONO}" font-size="11" fill="{DIM}">@sharan-wut/{repo}</text>
    </g>
    <g class="fade d6">
      <text x="30" y="382" font-family="{SANS}" font-size="14.5" font-weight="600" fill="{color2}">View repository</text>
      <g class="arrow" stroke="{color2}" stroke-width="1.6" fill="none" stroke-linecap="round">
        <path d="M148 377h14m-5-5 5 5-5 5"/>
      </g>
    </g>
    <rect x="0.5" y="0.5" width="399" height="399" rx="22" fill="none" stroke="#ffffff" stroke-opacity="0.10"/>
  </g>
</svg>
"""


def footer() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="130" viewBox="0 0 1200 130" fill="none" role="img" aria-label="Footer">
{defs_common()}{css('''
    .wave1{animation:wave1 12s ease-in-out infinite}
    .wave2{animation:wave2 16s ease-in-out infinite}
    @keyframes wave1{0%,100%{transform:translate(0,0)}50%{transform:translate(40px,6px)}}
    @keyframes wave2{0%,100%{transform:translate(0,0)}50%{transform:translate(-40px,-4px)}}
''')}
  <rect width="1200" height="130" fill="{BG}"/>
  <g opacity="0.55">
    <path class="wave1" d="M-40 96C160 40 300 128 480 82s320-70 500-24 220 34 300 18" stroke="url(#aurora)" stroke-width="1.4" fill="none" stroke-opacity="0.5"/>
    <path class="wave2" d="M-40 116C180 60 320 148 520 100s300-60 500-16 180 26 240 12" stroke="url(#aurora)" stroke-width="1.2" fill="none" stroke-opacity="0.28"/>
  </g>
  <text x="600" y="66" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{DIM}">Designed and built by Sharan Pranav &#183; always shipping</text>
</svg>
"""


def main():
    files = {
        "banner.svg": ascii_banner_svg(),
        "about.svg": about(),
        "project-lifeos.svg": project(
            "01", "LifeOS", "LifeOS",
            "One dashboard for tasks, habits, journal",
            "and money, built on Next.js and Supabase.",
            ["Next.js", "TypeScript", "Supabase", "Tailwind"], VIOLET, "#a78bfa",
        ),
        "project-treetask.svg": project(
            "02", "TreeTaskTodo", "Tree Todo",
            "A local-first canvas where every node",
            "is a to-do list and tasks branch forever.",
            ["Next.js", "Prisma", "React Flow", "Vitest"], CYAN, "#67e8f9",
        ),
        "project-lostfound.svg": project(
            "03", "campus-lost-found", "Campus Lost &amp; Found",
            "Report, search and claim lost items with",
            "JWT auth, claims and an admin dashboard.",
            ["Express", "MongoDB", "JWT", "Chart.js"], PINK, "#f9a8d4",
        ),
        "footer.svg": footer(),
    }
    for name, content in files.items():
        (ASSETS / name).write_text(content, encoding="utf-8")
        print("wrote", (ASSETS / name).relative_to(ROOT))


if __name__ == "__main__":
    main()
