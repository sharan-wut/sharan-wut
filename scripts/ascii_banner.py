"""Build the ASCII / glitch banner for the profile README.

Run:  python scripts/build_assets.py

The name is drawn as ASCII art (one character per pixel of a raster font),
the background is a low-opacity field of characters that keeps swapping,
and CSS keyframes tear the name into glitching slices.
"""

import random
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Windows-first heavy sans used only to rasterise the name into cells.
ART_FONT = Path("C:/Windows/Fonts/segoeuib.ttf")
FALLBACK_FONT = Path("C:/Windows/Fonts/arialbd.ttf")

MONO = "Consolas,'Courier New',ui-monospace,monospace"
BG = "#04050c"
INK = "#e9eeff"
CYAN = "#22d3ee"
PINK = "#f472b6"
VIOLET = "#a78bfa"
GREEN = "#34d399"
DIM = "#5b6a92"
TEAL = "#5eead4"

W, H = 1200, 560
FS = 14            # font size of every character on the banner
ADV = FS * 0.6     # monospace advance
ROW = 11.2         # distance between character rows
PAD = 56

# classic ASCII ramp: density of the glyph decides the character
RAMP = ((0.66, "@"), (0.42, "#"), (0.22, "+"), (0.08, "."))



def sp(token: str) -> str:
    """NBSP keeps column alignment: Chrome drops runs of normal spaces in SVG text."""
    return escape(token.replace(" ", " "))


# --------------------------------------------------------------------------
# ASCII art from a real font
# --------------------------------------------------------------------------
def raster(word: str, rows: int):
    """Turn a word into rows of ASCII art using glyph coverage per cell."""
    font_path = ART_FONT if ART_FONT.exists() else FALLBACK_FONT
    size = 320
    font = ImageFont.truetype(str(font_path), size)
    probe = Image.new("L", (size * 8, size * 2), 0)
    draw = ImageDraw.Draw(probe)
    draw.text((size, size // 2), word, fill=255, font=font)
    box = probe.getbbox()
    if not box:
        return []
    image = probe.crop(box)
    # cells must keep the banner's character aspect ratio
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


def art_block(words, rows, top, left, cls="", art_id=None):
    """Emit the ASCII art as monospace rows. No fill: the caller inherits one."""
    lines = []
    y = top
    for idx, word in enumerate(words):
        for line in raster(word, rows):
            if line:
                lines.append(
                    f'<text x="{left}" y="{y:.1f}" font-size="{FS}" xml:space="preserve">{sp(line)}</text>'
                )
            y += ROW
        if idx == 0:
            y += ROW  # blank row between the two words
    body = "\n".join(lines)
    if art_id:
        return f'<g id="{art_id}" font-family="{MONO}" xml:space="preserve">{body}</g>'
    return f'<g class="{cls}" font-family="{MONO}" xml:space="preserve">{body}</g>'


# --------------------------------------------------------------------------
# Animated background field
# --------------------------------------------------------------------------
def field(cols, rows, accent_rows=()):
    """Three stacked layers per row. CSS swaps them, so characters appear to change."""
    chars = ".:-=+*#%01{}[]<>/\\|"
    rnd = random.Random(7)
    groups = []
    for r in range(rows):
        y = PAD // 2 + r * ROW
        opacity = 0.10 + 0.09 * abs((r / rows) - 0.5) + rnd.random() * 0.05
        duration = round(rnd.uniform(3.2, 7.4), 2)
        delay = round(-rnd.uniform(0, duration), 2)
        layers = []
        for layer, fill in ((0, "#7c8bb5"), (1, VIOLET), (2, CYAN)):
            text = "".join(rnd.choice(chars) if rnd.random() > 0.18 else " " for _ in range(cols))
            layers.append(
                f'<text class="fL{layer}" x="0" y="{y:.1f}" font-size="{FS}" fill="{fill}" '
                f'style="animation-duration:{duration}s;animation-delay:{delay}s">'
                f"{sp(text)}</text>"
            )
        extra = ""
        if r in accent_rows:
            bright = "".join(
                rnd.choice("01<>[]{}/*\\") if rnd.random() > 0.86 else " " for _ in range(cols)
            )
            extra = (
                f'<text class="fLacc" x="0" y="{y:.1f}" font-size="{FS}" fill="{CYAN}" '
                f'style="animation-duration:{round(rnd.uniform(6, 11), 2)}s;'
                f'animation-delay:-{round(rnd.uniform(0, 6), 2)}s">'
                f"{sp(bright)}</text>"
            )
        groups.append(
            f'<g opacity="{opacity:.2f}" class="row">'
            + "".join(layers)
            + extra
            + "</g>"
        )
    return "\n    ".join(groups)


# --------------------------------------------------------------------------
# Typed line: a clip that opens in character steps
# --------------------------------------------------------------------------
def typed(idx, text, x, y, duration, delay, chars, color, extra=""):
    width = len(text) * ADV + 4
    css = (
        f".tw{idx}{{animation:tw{idx} {duration}s steps({chars},end) {delay}s both}}\n"
        f"    @keyframes tw{idx}{{from{{width:0}}to{{width:{width:.0f}px}}}}"
    )
    clip = (
        f'<clipPath id="t{idx}"><rect class="tw{idx}" x="0" y="{y - FS * 1.1:.1f}" '
        f'width="{width:.0f}" height="{FS * 1.7:.1f}"/></clipPath>'
    )
    body = (
        f'<g clip-path="url(#t{idx})"><text x="{x}" y="{y}" font-size="{FS}" '
        f'xml:space="preserve" fill="{color}" {extra}>{sp(text)}</text></g>'
    )
    return body, css, clip


def svg() -> str:
    rows = 47
    cols = int(W / ADV)

    art_rows = 14
    name_art = raster("SHARAN", art_rows)
    name_rows = len(name_art) * 2 + 1
    art_top = 94
    art_bottom = art_top + name_rows * ROW

    name_svg = art_block(["SHARAN", "PRANAV"], art_rows, art_top + FS * 0.8, PAD, art_id="nameArt")

    def band(n, y0, y1):
        return f'<clipPath id="band{n}"><rect x="0" y="{y0:.0f}" width="{W}" height="{y1 - y0:.0f}"/></clipPath>'

    band_h = name_rows * ROW / 3

    # right-hand ASCII panels
    gap = 21

    def box(title, items, width=44):
        head = f"-- {title} "
        lines = ["+" + head + "-" * (width - 2 - len(head)) + "+"]
        for key, value in items:
            lines.append("| " + f"{key:<9}{value}".ljust(width - 4) + " |")
        lines.append("+" + "-" * (width - 2) + "+")
        return lines

    panels = [
        (110, box("profile.yaml", [
            ("name", "sharan pranav"),
            ("role", "full-stack / ai engineer"),
            ("degree", "b.tech cse & data sci"),
            ("class", "2029 @ sai university"),
            ("status", "open to internships"),
            ("", "available for freelance"),
            ("stack", "ts next.js python pg"),
            ("focus", "agents, etl, interface"),
        ])),
        (356, box("links", [
            ("github", "github.com/sharan-wut"),
            ("mail", "sharanpranavanand@gmail.com"),
            ("repo", "you are reading it"),
            ("mode", "shipping, always"),
        ], width=41)),
    ]
    panel_x = 720
    panel_lines = []
    for top, lines in panels:
        for i, line in enumerate(lines):
            color = DIM if line.startswith("+") else "#cfe0ff"
            panel_lines.append(
                f'<text x="{panel_x}" y="{top + i * gap}" font-size="{FS}" fill="{color}">{sp(line)}</text>'
            )

    divider = "".join(
        f'<text x="672" y="{art_top + i * ROW:.1f}" font-size="{FS}">|</text>'
        for i in range(name_rows)
    )

    # typed lines under the name
    typed_parts = []
    typed_css = []
    typed_clips = []
    specs = [
        (1, "> full-stack products  //  ai agents  //  data pipelines", PAD, art_bottom + 40, 1.5, 1.5, 58, "#cbd5e1"),
        (2, "> b.tech computing & data science  //  sai university  //  2029", PAD, art_bottom + 68, 1.5, 2.2, 66, DIM),
        (3, "[ open to internships ]   [ available for freelance ]   [ let's talk ]", PAD, art_bottom + 104, 1.2, 2.9, 74, TEAL),
    ]
    for idx, text, x, y, dur, delay, chars, color in specs:
        body, css, clip = typed(idx, text, x, y, dur, delay, chars, color)
        typed_parts.append(body)
        typed_css.append(css)
        typed_clips.append(clip)

    css = f"""
    .fL0,.fL1,.fL2{{animation-iteration-count:infinite;animation-timing-function:steps(1,end)}}
    .fL0{{animation-name:swapA}}
    .fL1{{animation-name:swapB;opacity:0}}
    .fL2{{animation-name:swapC;opacity:0}}
    @keyframes swapA{{0%,33%{{opacity:1}}33.01%,66%{{opacity:0}}66.01%,100%{{opacity:0}}}}
    @keyframes swapB{{0%,33%{{opacity:0}}33.01%,66%{{opacity:1}}66.01%,100%{{opacity:0}}}}
    @keyframes swapC{{0%,66%{{opacity:0}}66.01%,100%{{opacity:1}}}}
    .fLacc{{animation-name:accent;opacity:0;animation-iteration-count:infinite;animation-timing-function:steps(1,end)}}
    @keyframes accent{{0%,88%{{opacity:0}}88.01%,94%{{opacity:0.55}}94.01%,100%{{opacity:0}}}}
    .field{{animation:flicker 5.3s steps(1,end) infinite}}
    @keyframes flicker{{0%,100%{{opacity:1}}71%{{opacity:0.82}}73%{{opacity:1}}86%{{opacity:0.9}}}}
    .scan{{animation:scanMove 6.4s linear infinite}}
    @keyframes scanMove{{from{{transform:translateY(-140px)}}to{{transform:translateY(560px)}}}}
    .cursor{{animation:cursor 1s steps(1,end) infinite}}
    @keyframes cursor{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
    .nameWrap{{animation:jump 5.9s steps(1,end) infinite}}
    @keyframes jump{{0%,87%,100%{{transform:translate(0,0)}}87%{{transform:translate(-5px,0)}}88.5%{{transform:translate(4px,1px)}}90%{{transform:translate(-1px,0)}}}}
    .b1{{animation:band1 4.3s steps(1,end) infinite}}
    @keyframes band1{{0%,84%{{transform:translateX(0)}}84%{{transform:translateX(-19px)}}86%{{transform:translateX(12px)}}87.5%,100%{{transform:translateX(0)}}}}
    .b2{{animation:band2 6.1s steps(1,end) infinite}}
    @keyframes band2{{0%,91%{{transform:translateX(0)}}91%{{transform:translateX(16px)}}92.5%{{transform:translateX(-10px)}}94%,100%{{transform:translateX(0)}}}}
    .b3{{animation:band3 5.2s steps(1,end) infinite}}
    @keyframes band3{{0%,78%{{transform:translateX(0)}}78%{{transform:translateX(-9px)}}80%{{transform:translateX(21px)}}81.5%{{transform:translateX(0)}}100%{{transform:translateX(0)}}}}
    .ghost{{animation:ghost 3.7s steps(1,end) infinite}}
    @keyframes ghost{{0%,100%{{opacity:0.5}}62%{{opacity:0.85}}64%{{opacity:0.3}}}}
    {''.join(typed_css)}
    @media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
    """

    accent_rows = {3, 9, 17, 26, 33, 41, 45}

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Sharan Pranav, full-stack developer">
  <defs>
    <style>{css}</style>
    <clipPath id="frame"><rect width="{W}" height="{H}"/></clipPath>
    {band(1, art_top - 8, art_top + band_h)}
    {band(2, art_top + band_h, art_top + band_h * 2)}
    {band(3, art_top + band_h * 2, art_bottom + 8)}
    {''.join(typed_clips)}
    <linearGradient id="scanGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{CYAN}" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="{CYAN}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="nameFill" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="60%" stop-color="#dfe7ff"/>
      <stop offset="100%" stop-color="#9fe9f7"/>
    </linearGradient>
    <radialGradient id="vignette" cx="0.5" cy="0.42" r="0.75">
      <stop offset="55%" stop-color="#000000" stop-opacity="0"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.55"/>
    </radialGradient>
    <pattern id="crt" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1.1" fill="#ffffff" fill-opacity="0.022"/>
    </pattern>
    {name_svg}
  </defs>

  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <g class="field" font-family="{MONO}">
    {field(cols, rows, accent_rows)}
    </g>
    <rect width="{W}" height="{H}" fill="url(#vignette)"/>
    <rect width="{W}" height="{H}" fill="url(#crt)"/>
    <g clip-path="url(#frame)">
      <rect class="scan" x="0" y="0" width="{W}" height="140" fill="url(#scanGrad)"/>
    </g>

    <!-- prompt -->
    <text x="{PAD}" y="58" font-family="{MONO}" font-size="15" xml:space="preserve"><tspan fill="{VIOLET}">sharan</tspan><tspan fill="{DIM}">@</tspan><tspan fill="{GREEN}">wut</tspan><tspan fill="{DIM}">:~$</tspan><tspan fill="{INK}"> whoami</tspan></text>
    <rect class="cursor" x="{PAD + 170}" y="46" width="9" height="14" fill="{CYAN}"/>
    <text x="{W - PAD}" y="58" text-anchor="end" font-family="{MONO}" font-size="12" fill="{DIM}" xml:space="preserve">// README.md</text>

    <!-- glyph divider -->
    <g font-family="{MONO}" font-size="{FS}" fill="{CYAN}" fill-opacity="0.28" xml:space="preserve">{divider}</g>

    <!-- right panel -->
    <g font-family="{MONO}" xml:space="preserve" fill-opacity="0.92">
      {''.join(panel_lines)}
    </g>

    <!-- the name, torn into three bands -->
    <g class="nameWrap">
      <g clip-path="url(#band1)">
        <g class="b1">
          <use xlink:href="#nameArt" x="-1.6" fill="{CYAN}" fill-opacity="0.5"/>
          <use xlink:href="#nameArt" x="1.6" fill="{PINK}" fill-opacity="0.4"/>
          <use xlink:href="#nameArt" fill="url(#nameFill)"/>
        </g>
      </g>
      <g clip-path="url(#band2)">
        <g class="b2">
          <use class="ghost" xlink:href="#nameArt" x="-1.6" fill="{CYAN}" fill-opacity="0.45"/>
          <use xlink:href="#nameArt" x="1.6" fill="{PINK}" fill-opacity="0.36"/>
          <use xlink:href="#nameArt" fill="url(#nameFill)"/>
        </g>
      </g>
      <g clip-path="url(#band3)">
        <g class="b3">
          <use xlink:href="#nameArt" x="-1.6" fill="{CYAN}" fill-opacity="0.45"/>
          <use xlink:href="#nameArt" x="1.6" fill="{PINK}" fill-opacity="0.38"/>
          <use xlink:href="#nameArt" fill="url(#nameFill)"/>
        </g>
      </g>
    </g>

    {''.join(typed_parts)}
  </g>
</svg>
"""


def main():
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "banner.svg").write_text(svg(), encoding="utf-8")
    print("wrote assets/banner.svg")


if __name__ == "__main__":
    main()
