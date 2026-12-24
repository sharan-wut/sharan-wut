"""Render assets/spotify.svg from the Spotify Web API.

Runs in GitHub Actions every 30 minutes. Needs three repository secrets:
  SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REFRESH_TOKEN
Create the refresh token once with scripts/spotify/get_refresh_token.py.

Only the Python standard library is used. The card is a small ASCII terminal
box, so the Soundtrack section matches the rest of the profile.
"""

import base64
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "spotify.svg"

MONO = "Consolas,'Courier New',ui-monospace,monospace"
BG = "#04050c"
INK = "#e6edf3"
DIM = "#5b6a92"
CYAN = "#22d3ee"

W, H = 440, 132
FS = 13
BOX = 52              # characters inside the box border
INSIDE = BOX - 4      # usable characters on a text line


def http(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def access_token(client_id, client_secret, refresh_token):
    basic = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    body = urllib.parse.urlencode(
        {"grant_type": "refresh_token", "refresh_token": refresh_token}
    ).encode()
    raw = http(
        "https://accounts.spotify.com/api/token",
        data=body,
        headers={"Authorization": f"Basic {basic}", "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    return json.loads(raw)["access_token"]


def now_playing(token):
    req = urllib.request.Request(
        "https://api.spotify.com/v1/me/player/currently-playing?additional_types=track,episode",
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            if r.status == 204:
                return None
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 204:
            return None
        raise


def esc(text):
    return (
        text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    )


def trim(text, limit):
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "\u2026"


def sp(token):
    return esc(token.replace(" ", "\u00a0"))


def card(label, title, subtitle, progress=0.0, playing=False, link=None):
    """One small terminal box: label, track, artist, ASCII progress bar."""
    head = f"-- {label} "
    top = "+" + head + "-" * (BOX - 2 - len(head)) + "+"
    bottom = "+" + "-" * (BOX - 2) + "+"
    filled = max(0, min(20, int(round(progress * 20))))
    bar = "[" + "#" * filled + "-" * (20 - filled) + "]"
    marker = ">" if playing else " "

    def row(content):
        return "| " + content.ljust(INSIDE) + " |"

    rows = [
        (top, DIM),
        (row(f"{marker} {trim(title, INSIDE - 2)}"), INK),
        (row(f"  {trim(subtitle, INSIDE - 2)}"), DIM),
        (row(f"  {bar}" + (f"  {int(round(progress * 100)):>3}%" if playing else "")), CYAN),
        (bottom, DIM),
    ]
    body = "\n".join(
        f'<text x="24" y="{32 + i * 20}" font-size="{FS}" fill="{color}">{sp(line)}</text>'
        for i, (line, color) in enumerate(rows)
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Spotify: {esc(title)}">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <g font-family="{MONO}">
    {body}
  </g>
</svg>
"""
    if not link:
        return svg
    return svg.replace(
        '<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG),
        f'<a href="{esc(link)}" target="_blank"><rect width="{W}" height="{H}" fill="{BG}"/></a>',
    )


def main():
    client_id = os.environ.get("SPOTIFY_CLIENT_ID", "").strip()
    client_secret = os.environ.get("SPOTIFY_CLIENT_SECRET", "").strip()
    refresh = os.environ.get("SPOTIFY_REFRESH_TOKEN", "").strip()

    if not (client_id and client_secret and refresh):
        print("Spotify secrets are not set; keeping the current card.")
        return

    try:
        token = access_token(client_id, client_secret, refresh)
        data = now_playing(token)
    except urllib.error.HTTPError as exc:  # show Spotify's own message, it says what is wrong
        detail = exc.read().decode("utf-8", "replace")
        print(f"Spotify request failed: {exc} {detail}")
        return
    except Exception as exc:  # network problem: never break the workflow
        print(f"Spotify request failed: {exc}")
        return

    if not data or not data.get("item"):
        OUT.write_text(card("spotify", "not playing right now", "probably in a terminal"), encoding="utf-8")
        print("wrote idle card")
        return

    item = data["item"]
    if item.get("type") == "episode":
        subtitle = item.get("show", {}).get("name", "Podcast")
    else:
        subtitle = ", ".join(a["name"] for a in item.get("artists", [])) or "Unknown artist"

    duration = item.get("duration_ms") or 0
    progress = (data.get("progress_ms") or 0) / duration if duration else 0.0
    playing = bool(data.get("is_playing"))

    svg = card(
        "now playing" if playing else "last played",
        item.get("name", "Unknown"),
        subtitle,
        progress=min(1.0, max(0.0, progress)),
        playing=playing,
        link=item.get("external_urls", {}).get("spotify"),
    )
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote card: {item.get('name')} - {subtitle}")


if __name__ == "__main__":
    main()
