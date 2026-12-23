"""Render assets/spotify.svg from the Spotify Web API.

Runs in GitHub Actions every 30 minutes. Needs three repository secrets:
  SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REFRESH_TOKEN
Create the refresh token once with scripts/spotify/get_refresh_token.py.

Only the Python standard library is used.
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

SANS = "ui-sans-serif,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'SFMono-Regular',Menlo,Consolas,'Courier New',monospace"

BG = "#05060f"
INK = "#e9eeff"
MUTED = "#96a3c4"
DIM = "#6b789b"
CYAN = "#22d3ee"
GREEN = "#34d399"
VIOLET = "#8b5cf6"

W, H = 420, 148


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


def cover_data_uri(url):
    try:
        raw = http(url)
        mime = "image/jpeg"
        if raw[:8] == b"\x89PNG\r\n\x1a\n":
            mime = "image/png"
        return f"data:{mime};base64," + base64.b64encode(raw).decode()
    except Exception:
        return None


def esc(text):
    return (
        text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    )


def trim(text, limit):
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "\u2026"


def note_icon(x, y, color=VIOLET):
    return (
        f'<g transform="translate({x},{y})" stroke="{color}" stroke-width="1.9" fill="none" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M14 22V6l10-3v16"/>'
        '<circle cx="9" cy="24" r="4.5"/><circle cx="19" cy="21" r="4.5"/></g>'
    )


def card(label, title, subtitle, art=None, progress=0.0, playing=False, link=None):
    art_block = (
        f'<image x="18" y="26" width="96" height="96" preserveAspectRatio="xMidYMid slice" '
        f'clip-path="url(#artClip)" href="{art}"/>'
        if art
        else f'<rect x="18" y="26" width="96" height="96" rx="12" fill="{VIOLET}" fill-opacity="0.12"/>'
        + note_icon(46, 54)
    )
    dot = (
        f'<circle cx="131" cy="44" r="4" fill="{GREEN}">'
        f'<animate attributeName="opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite"/></circle>'
        if playing
        else f'<circle cx="131" cy="44" r="4" fill="{DIM}"/>'
    )
    bars = ""
    if playing:
        for i, delay in ((0, "0s"), (1, ".22s"), (2, ".44s"), (3, ".11s")):
            bars += (
                f'<rect class="bar" x="{392 + i * 6}" y="70" width="3" height="14" rx="1.5" '
                f'fill="{CYAN}" opacity="0.85" style="animation-delay:{delay}"/>'
            )
    body = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" role="img" aria-label="Spotify: {esc(title)}">
  <style>
    .bar{{transform-box:fill-box;transform-origin:bottom;animation:bar 1.2s ease-in-out infinite}}
    @keyframes bar{{0%,100%{{transform:scaleY(.3)}}50%{{transform:scaleY(1)}}}}
    .glow{{animation:glow 7s ease-in-out infinite}}
    @keyframes glow{{0%,100%{{opacity:.16}}50%{{opacity:.30}}}}
    @media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
  </style>
  <defs>
    <linearGradient id="glass" x1="0" y1="0" x2=".6" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{VIOLET}"/><stop offset="100%" stop-color="{CYAN}"/>
    </linearGradient>
    <clipPath id="artClip"><rect x="18" y="26" width="96" height="96" rx="12"/></clipPath>
    <clipPath id="panel"><rect width="{W}" height="{H}" rx="22"/></clipPath>
  </defs>
  <g clip-path="url(#panel)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <circle class="glow" cx="392" cy="24" r="110" fill="{CYAN}" opacity="0.18"/>
    <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="22" fill="url(#glass)"/>
    <rect width="{W}" height="2.5" fill="url(#accent)"/>
    {art_block}
    <text x="131" y="48" font-family="{MONO}" font-size="10" letter-spacing="2.4" fill="{CYAN}">{label}</text>
    {dot}
    <text x="131" y="80" font-family="{SANS}" font-size="16.5" font-weight="700" fill="{INK}">{esc(trim(title, 30))}</text>
    <text x="131" y="103" font-family="{SANS}" font-size="13" fill="{MUTED}">{esc(trim(subtitle, 34))}</text>
    <rect x="131" y="120" width="268" height="4" rx="2" fill="#ffffff" fill-opacity="0.10"/>
    <rect x="131" y="120" width="{max(6, int(268 * progress))}" height="4" rx="2" fill="url(#accent)"/>
    {bars}
    <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="#ffffff" stroke-opacity="0.10"/>
  </g>
</svg>
"""
    if link:
        body = body.replace(
            f'<g clip-path="url(#panel)">',
            f'<a href="{link}" target="_blank"><title>{esc(title)}</title>',
        ).replace("</svg>", "</a></svg>")
    return body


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
    except Exception as exc:  # network or auth problem: never break the workflow
        print(f"Spotify request failed: {exc}")
        return

    if not data or not data.get("item"):
        svg = card("SPOTIFY", "Not playing right now", "Probably deep in a terminal", playing=False)
        OUT.write_text(svg, encoding="utf-8")
        print("wrote idle card")
        return

    item = data["item"]
    is_episode = item.get("type") == "episode"
    title = item.get("name", "Unknown")
    if is_episode:
        subtitle = item.get("show", {}).get("name", "Podcast")
    else:
        subtitle = ", ".join(a["name"] for a in item.get("artists", [])) or "Unknown artist"

    images = (item.get("album") or item.get("show") or {}).get("images") or []
    art = cover_data_uri(images[-1]["url"]) if images else None

    duration = item.get("duration_ms") or 0
    progress = (data.get("progress_ms") or 0) / duration if duration else 0.0
    playing = bool(data.get("is_playing"))

    svg = card(
        "NOW PLAYING" if playing else "LAST PLAYED",
        title,
        subtitle,
        art=art,
        progress=min(1.0, max(0.0, progress)),
        playing=playing,
        link=item.get("external_urls", {}).get("spotify"),
    )
    OUT.write_text(svg, encoding="utf-8")
    print(f"wrote card: {title} - {subtitle}")


if __name__ == "__main__":
    main()
