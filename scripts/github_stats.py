"""Render assets/stats.svg from the GitHub API.

Run:  python scripts/github_stats.py        (uses the gh CLI token locally)
CI:   set GITHUB_TOKEN in the environment

The card is a small ASCII terminal box, so it matches the rest of the profile.
Only the Python standard library is used.
"""

import json
import os
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "stats.svg"

LOGIN = "sharan-wut"
MONO = "Consolas,'Courier New',ui-monospace,monospace"
BG = "#04050c"
DIM = "#5b6a92"
INK = "#cfe0ff"
CYAN = "#22d3ee"

W, H, FS = 440, 236, 14
BOX = 46          # characters inside the box border
INSIDE = BOX - 4

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(privacy: PUBLIC, first: 100, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        primaryLanguage { name }
      }
    }
  }
}
"""


def token() -> str:
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        return tok
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def graphql(tok: str) -> dict:
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"bearer {tok}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def streaks(calendar: dict) -> tuple[int, int]:
    """Return (current streak, longest streak) in days."""
    days = []
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            days.append(day["contributionCount"] > 0)
    if not days:
        return 0, 0

    # today can still be empty, so a zero on the last day does not break the streak
    tail = days[:-1] if not days[-1] else days
    current = 0
    for active in reversed(tail):
        if not active:
            break
        current += 1

    longest = run = 0
    for active in days:
        run = run + 1 if active else 0
        longest = max(longest, run)
    return current, longest


def collect(data: dict) -> dict:
    user = data["data"]["user"]
    repos = user["repositories"]
    nodes = repos["nodes"]
    langs = {}
    for n in nodes:
        name = (n.get("primaryLanguage") or {}).get("name")
        if name:
            langs[name] = langs.get(name, 0) + 1
    top = sorted(langs, key=lambda k: (-langs[k], k)) if langs else []
    calendar = user["contributionsCollection"]["contributionCalendar"]
    current, longest = streaks(calendar)
    return {
        "repos": repos["totalCount"],
        "contributions": calendar["totalContributions"],
        "streak": f"{current} d",
        "longest": f"{longest} d",
        "followers": user["followers"]["totalCount"],
        "langs": top[:3],
    }


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    )


def sp(text: str) -> str:
    return esc(text.replace(" ", "\u00a0"))


def card(stats: dict) -> str:
    head = "-- github "
    top = "+" + head + "-" * (BOX - 2 - len(head)) + "+"
    bottom = "+" + "-" * (BOX - 2) + "+"
    rows = [
        ("repos", f"{stats['repos']}"),
        ("contributions", f"{stats['contributions']}"),
        ("streak", stats["streak"]),
        ("longest streak", stats["longest"]),
        ("followers", f"{stats['followers']}"),
        ("top", "  ".join(stats["langs"]) or "building"),
    ]

    body = [
        f'<text x="24" y="34" font-size="{FS}" fill="{DIM}">{sp(top)}</text>'
    ]
    for i, (key, value) in enumerate(rows):
        y = 34 + (i + 1) * 22
        body.append(
            f'<text x="28" y="{y}" font-size="{FS}" fill="{DIM}">{sp(key)}</text>'
            f'<text x="396" y="{y}" font-size="{FS}" fill="{INK}" text-anchor="end">{sp(value)}</text>'
        )
    body.append(
        f'<text x="24" y="{34 + (len(rows) + 1) * 22}" font-size="{FS}" fill="{DIM}">{sp(bottom)}</text>'
        f'<text x="24" y="{34 + (len(rows) + 2) * 22}" font-size="12" fill="{DIM}"><tspan fill="{CYAN}">$</tspan>{sp(" gh stats --user sharan-wut")}</text>'
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="My GitHub stats">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <g font-family="{MONO}">
    {''.join(body)}
  </g>
</svg>
"""


def main() -> None:
    tok = token()
    data = graphql(tok)
    stats = collect(data)
    OUT.write_text(card(stats), encoding="utf-8")
    print("wrote", OUT.relative_to(ROOT), stats)


if __name__ == "__main__":
    main()
