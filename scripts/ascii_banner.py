"""Build the ASCII hero banner for the profile README.

Run:  python scripts/build_assets.py

One style: a near-black screen, monospace characters everywhere, an ASCII-art
name, and one faint field of characters behind it. Only two things move: the
lines under the name type themselves in, and the prompt cursor blinks.
"""

import random
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Windows-first heavy sans, used only to rasterise the name into cells.
ART_FONT = Path("C:/Windows/Fonts/segoeuib.ttf")
FALLBACK_FONT = Path("C:/Windows/Fonts/arialbd.ttf")

MONO = "Consolas,'Courier New',ui-monospace,monospace"
BG = "#04050c"
INK = "#e6edf3"
CYAN = "#22d3ee"
PINK = "#f472b6"
GREEN = "#34d399"
DIM = "#5b6a92"
VIOLET = "#a78bfa"

W, H = 1200, 480
FS = 14            # font size of every character
ADV = FS * 0.6     # monospace advance
ROW = 11.2         # distance between character rows
PAD = 56

RAMP = ((0.66, "@"), (0.42, "#"), (0.22, "+"), (0.08, "."))


def sp(token: str) -> str:
    """NBSP keeps column alignment: Chrome drops runs of normal spaces in SVG text."""
    return escape(token.replace(" ", "\u00a0"))


def raster(word: str, rows: int):
    """Turn a word into rows of ASCII art using glyph coverage per cell."""
    font_path = ART_FONT if ART_FONT.exists() else FALLBACK_FONT
    size = 320
    font = ImageFont.truetype(str(font_path), size)
    probe = Image.new("L", (size * 8, size * 2), 0)
    ImageDraw.Draw(probe).text((size, size // 2), word, fill=255, font=font)
    box = probe.getbbox()
    if not box:
        return []
    image = probe.crop(box)
    cols = max(1, round(image.width / image.height * rows * (ADV / ROW)))
    small = image.resize((cols, rows), Image.LANCZOS)
    lines = []
    for y in range(rows):
        line = []
        for x in range(cols):
            cover = small.getpixel((x, y)) / 255
            char = " "
            for threshold, glyph in RAMP:
                if cover >= threshold:
                    char = glyph
                    break
            line.append(char)
        lines.append("".join(line).rstrip())
    return lines


def art_block(words, rows, top, left, art_id):
    lines = []
    y = top
    for idx, word in enumerate(words):
        for line in raster(word, rows):
            if line:
                lines.append(
                    f'<text x="{left}" y="{y:.1f}" font-size="{FS}">{sp(line)}</text>'
                )
            y += ROW
        if idx == 0:
            y += ROW  # one blank row between the two words
    body = "\n".join(lines)
    return f'<g id="{art_id}" font-family="{MONO}">{body}</g>'


def field(cols, rows, seed=11):
    """One still field of characters. No animation, kept faint on purpose."""
    rnd = random.Random(seed)
    chars = ".:-=+*#%01{}[]<>/\\|"
    out = []
    for r in range(rows):
        y = PAD // 2 + r * ROW
        text = "".join(rnd.choice(chars) if rnd.random() > 0.2 else " " for _ in range(cols))
        out.append(
            f'<text x="0" y="{y:.1f}" font-size="{FS}" fill="#7c8bb5">{sp(text)}</text>'
        )
    return "\n    ".join(out)


def box(title, items, width=44):
    head = f"-- {title} "
    lines = ["+" + head + "-" * (width - 2 - len(head)) + "+"]
    for key, value in items:
        lines.append("| " + f"{key:<9}{value}".ljust(width - 4) + " |")
    lines.append("+" + "-" * (width - 2) + "+")
    return lines


def typed(idx, text, x, y, duration, delay, color):
    """A clip that opens in character steps, so the line types itself in."""
    width = len(text) * ADV + 4
    steps = max(1, len(text))
    css = (
        f".tw{idx}{{animation:tw{idx} {duration}s steps({steps},end) {delay}s both}}\n"
        f"    @keyframes tw{idx}{{from{{width:0}}to{{width:{width:.0f}px}}}}"
    )
    clip = (
        f'<clipPath id="t{idx}"><rect class="tw{idx}" x="0" y="{y - FS * 1.1:.1f}" '
        f'width="{width:.0f}" height="{FS * 1.7:.1f}"/></clipPath>'
    )
    body = (
        f'<g clip-path="url(#t{idx})"><text x="{x}" y="{y}" font-size="{FS}" '
        f'fill="{color}">{sp(text)}</text></g>'
    )
    return body, css, clip


def svg() -> str:
    cols = int(W / ADV)
    rows = int((H - PAD // 2) / ROW)

    art_rows = 12
    art_top = 84
    art_bottom = art_top + (art_rows * 2 + 1) * ROW

    name_svg = art_block(["SHARAN", "PRANAV"], art_rows, art_top + FS * 0.8, PAD, "nameArt")

    panel = box(
        "profile.yaml",
        [
            ("name", "sharan pranav"),
            ("role", "full-stack / ai engineer"),
            ("degree", "b.tech cse & data sci"),
            ("class", "2029 @ sai university"),
            ("status", "open to internships"),
            ("", "available for freelance"),
            ("stack", "ts next.js python pg"),
            ("focus", "agents, etl, interface"),
        ],
    )
    panel_x, panel_top, panel_gap = 700, 110, 21
    panel_svg = []
    for i, line in enumerate(panel):
        color = DIM if line.startswith("+") else "#cfe0ff"
        panel_svg.append(
            f'<text x="{panel_x}" y="{panel_top + i * panel_gap}" font-size="{FS}" '
            f'fill="{color}">{sp(line)}</text>'
        )

    typed_parts, typed_css, typed_clips = [], [], []
    specs = [
        (1, "> full-stack products  //  ai agents  //  data pipelines", art_bottom + 40, 1.6, 0.4, "#cbd5e1"),
        (2, "> b.tech computing & data science  //  sai university  //  2029", art_bottom + 68, 1.6, 1.9, DIM),
        (3, "[ open to internships ]   [ available for freelance ]   [ let's talk ]", art_bottom + 104, 1.3, 2.6, "#5eead4"),
    ]
    for idx, text, y, dur, delay, color in specs:
        body, css, clip = typed(idx, text, PAD, y, dur, delay, color)
        typed_parts.append(body)
        typed_css.append(css)
        typed_clips.append(clip)

    css = """
    .cursor{animation:blink 1.05s steps(1,end) infinite}
    @keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
    """ + "\n    ".join(typed_css) + """
    @media (prefers-reduced-motion: reduce){*{animation:none!important}}
    """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Sharan Pranav, full-stack developer">
  <defs>
    <style>{css}</style>
    {''.join(typed_clips)}
    <linearGradient id="nameFill" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="65%" stop-color="#e3ecff"/>
      <stop offset="100%" stop-color="#9fe9f7"/>
    </linearGradient>
    {name_svg}
  </defs>

  <rect width="{W}" height="{H}" fill="{BG}"/>
  <g font-family="{MONO}" opacity="0.06">
    {field(cols, rows)}
  </g>

  <text x="{PAD}" y="54" font-family="{MONO}" font-size="15"><tspan fill="{VIOLET}">sharan</tspan><tspan fill="{DIM}">@</tspan><tspan fill="{GREEN}">wut</tspan><tspan fill="{DIM}">:~$</tspan><tspan fill="{INK}"> whoami</tspan></text>
  <rect class="cursor" x="{PAD + 170}" y="42" width="9" height="14" fill="{CYAN}"/>
  <text x="{W - PAD}" y="54" text-anchor="end" font-family="{MONO}" font-size="12" fill="{DIM}">// README.md</text>

  <g font-family="{MONO}">
    {''.join(panel_svg)}
  </g>

  <g font-family="{MONO}">
    <use xlink:href="#nameArt" x="-1.2" fill="{CYAN}" fill-opacity="0.3"/>
    <use xlink:href="#nameArt" x="1.2" fill="{PINK}" fill-opacity="0.26"/>
    <use xlink:href="#nameArt" fill="url(#nameFill)"/>
  </g>

  {''.join(typed_parts)}
</svg>
"""


def main():
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "banner.svg").write_text(svg(), encoding="utf-8")
    print("wrote assets/banner.svg")


if __name__ == "__main__":
    main()
