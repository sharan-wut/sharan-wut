"""Build the small ASCII images for the sharan-wut profile README.

Run:  python scripts/build_assets.py
Writes assets/banner.svg, assets/projects.svg and assets/footer.svg.

One style everywhere: near-black screen, monospace characters, thin ASCII
boxes. The banner does the moving; every other image is still.
"""

from pathlib import Path

from ascii_banner import svg as banner_svg

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

MONO = "Consolas,'Courier New',ui-monospace,monospace"
BG = "#04050c"
DIM = "#5b6a92"
CYAN = "#22d3ee"
GREEN = "#34d399"

FS = 14
GAP = 22


def sp(token: str) -> str:
    """NBSP keeps column alignment: Chrome drops runs of normal spaces in SVG text."""
    return token.replace(" ", "\u00a0")


def box(title, items, width=48):
    head = f"-- {title} "
    lines = ["+" + head + "-" * (width - 2 - len(head)) + "+"]
    for row in items:
        if row is None:
            lines.append("|" + " " * (width - 2) + "|")
        elif isinstance(row, str):
            lines.append("| " + row.ljust(width - 4) + " |")
        else:
            left, right = row
            lines.append("| " + left.ljust(width - 4 - len(right)) + right + " |")
    lines.append("+" + "-" * (width - 2) + "+")
    return lines


def projects() -> str:
    lines = box(
        "~/projects",
        [
            None,
            ("lifeos", "next.js"),
            ("treetodo", "prisma"),
            ("campus-lost-found", "express"),
            None,
        ],
    )
    width = 440
    height = GAP * len(lines) + 70
    body = []
    for i, line in enumerate(lines):
        color = DIM if line.startswith("+") else "#cfe0ff"
        if line.startswith("|") and any(name in line for name in ("lifeos", "treetodo", "campus")):
            color = CYAN
        body.append(
            f'<text x="28" y="{38 + i * GAP}" font-size="{FS}" fill="{color}">{sp(line)}</text>'
        )
    prompt_y = 38 + len(lines) * GAP + 12
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="My top projects: LifeOS, Tree Todo, Campus Lost and Found">
  <rect width="{width}" height="{height}" fill="{BG}"/>
  <g font-family="{MONO}">
    {''.join(body)}
    <text x="28" y="{prompt_y}" font-size="{FS}"><tspan fill="{GREEN}">$</tspan><tspan fill="{DIM}"> ls -1 projects/</tspan><tspan fill="{CYAN}">_</tspan></text>
  </g>
</svg>
"""


def footer() -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="96" viewBox="0 0 1200 96" role="img" aria-label="End of profile">
  <rect width="1200" height="96" fill="{BG}"/>
  <line x1="120" y1="26" x2="1080" y2="26" stroke="{DIM}" stroke-opacity="0.45" stroke-dasharray="2 6"/>
  <g font-family="{MONO}" font-size="{FS}" text-anchor="middle">
    <text x="600" y="58" fill="{DIM}"><tspan fill="{CYAN}">#</tspan>{sp(" thanks for reading  //  built by hand, one character at a time")}</text>
    <text x="600" y="80" fill="{DIM}" font-size="12">{sp("github.com/sharan-wut  ·  sharanpranavanand@gmail.com")}</text>
  </g>
</svg>
"""


def main():
    files = {
        "banner.svg": banner_svg(),
        "projects.svg": projects(),
        "footer.svg": footer(),
    }
    for name, content in files.items():
        (ASSETS / name).write_text(content, encoding="utf-8")
        print("wrote", (ASSETS / name).relative_to(ROOT))
    for old in ("about.svg", "project-lifeos.svg", "project-treetask.svg", "project-lostfound.svg"):
        path = ASSETS / old
        if path.exists():
            path.unlink()
            print("removed", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
