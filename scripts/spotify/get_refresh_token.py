"""One-time helper: get a Spotify refresh token for the now-playing card.

1. Create an app at https://developer.spotify.com/dashboard
   - Add redirect URI exactly: http://127.0.0.1:8888/callback
2. Run this script with your client id and secret:

   PowerShell:
     $env:SPOTIFY_CLIENT_ID="..."; $env:SPOTIFY_CLIENT_SECRET="..."; python scripts/spotify/get_refresh_token.py

3. Approve in the browser. The refresh token is printed in the terminal.
4. Add SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET and SPOTIFY_REFRESH_TOKEN
   as repository secrets (Settings -> Secrets and variables -> Actions).
"""

import base64
import http.server
import json
import os
import secrets
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOKEN_FILE = ROOT / ".preview" / "spotify_refresh_token.txt"

REDIRECT = "http://127.0.0.1:8888/callback"
SCOPES = "user-read-currently-playing user-read-playback-state"

state = secrets.token_urlsafe(16)
result = {}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        query = urllib.parse.urlparse(self.path).query
        params = urllib.parse.parse_qs(query)
        if params.get("state", [""])[0] != state:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"State mismatch. Run the script again.")
            return

        code = params.get("code", [""])[0]
        error = params.get("error", [""])[0]
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        if error:
            self.wfile.write(f"<h2>Spotify returned: {error}</h2>".encode())
            result["error"] = error
        else:
            body = urllib.parse.urlencode(
                {"grant_type": "authorization_code", "code": code, "redirect_uri": REDIRECT}
            ).encode()
            basic = base64.b64encode(
                f"{os.environ['SPOTIFY_CLIENT_ID']}:{os.environ['SPOTIFY_CLIENT_SECRET']}".encode()
            ).decode()
            req = urllib.request.Request(
                "https://accounts.spotify.com/api/token",
                data=body,
                headers={"Authorization": f"Basic {basic}", "Content-Type": "application/x-www-form-urlencoded"},
            )
            try:
                with urllib.request.urlopen(req, timeout=20) as r:
                    result.update(json.loads(r.read()))
                self.wfile.write(b"<h2>Done. Close this tab and check the terminal.</h2>")
            except Exception as exc:
                self.wfile.write(f"<h2>Token exchange failed: {exc}</h2>".encode())

    def log_message(self, *args):
        pass


def main():
    client_id = os.environ.get("SPOTIFY_CLIENT_ID", "").strip()
    client_secret = os.environ.get("SPOTIFY_CLIENT_SECRET", "").strip()
    if not (client_id and client_secret):
        raise SystemExit("Set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET first.")

    auth_url = "https://accounts.spotify.com/authorize?" + urllib.parse.urlencode(
        {
            "client_id": client_id,
            "response_type": "code",
            "redirect_uri": REDIRECT,
            "scope": SCOPES,
            "state": state,
        }
    )
    print("Opening Spotify login. Approve access, then return here.\n")
    webbrowser.open(auth_url)
    print("If the browser did not open, visit:\n" + auth_url + "\n")

    server = http.server.HTTPServer(("127.0.0.1", 8888), Handler)
    server.handle_request()

    if "refresh_token" in result:
        TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        TOKEN_FILE.write_text(result["refresh_token"].strip(), encoding="utf-8")
        print("\nSPOTIFY_REFRESH_TOKEN=" + result["refresh_token"])
        print(f"\nSaved to {TOKEN_FILE}")
        print("Set it with one of these, so no character is lost in a copy:")
        print(f'  PowerShell: gh secret set SPOTIFY_REFRESH_TOKEN --body (Get-Content "{TOKEN_FILE}" -Raw).Trim()')
        print(f'  Bash:       gh secret set SPOTIFY_REFRESH_TOKEN < "{TOKEN_FILE}"')
    else:
        print("\nNo refresh token received.", result.get("error", ""))


if __name__ == "__main__":
    main()
