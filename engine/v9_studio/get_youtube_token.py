#!/usr/bin/env python3
r"""ONE-TIME HELPER (Run once on your Windows PC to get YT_REFRESH_TOKEN for GitHub Secrets!)
Zero pip packages needed — uses Python's built-in browser + localhost HTTP callback!

Usage in CMD (D:\undercurrent-engine>):
  python engine/v9_studio/get_youtube_token.py
"""
from __future__ import annotations
import http.server, json, urllib.parse, urllib.request, webbrowser

SCOPES = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube"
REDIRECT_URI = "http://localhost:8765/"


def main():
    print("\n=== UNDERCURRENT — YouTube Auto-Upload 1-Time OAuth Token Generator ===\n")
    client_id = input("1) Paste your Google OAuth Client ID: ").strip()
    client_secret = input("2) Paste your Google OAuth Client Secret: ").strip()

    auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "response_type": "code",
        "scope": SCOPES,
        "access_type": "offline",
        "prompt": "consent",
    })

    code_holder = {"code": None}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if "code" in q:
                code_holder["code"] = q["code"][0]
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.end_headers()
                self.wfile.write(b"<h2>Success! You can close this tab and go back to your CMD window.</h2>")
            else:
                self.send_response(400)
                self.end_headers()
        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("localhost", 8765), Handler)
    print("\n3) Opening browser... Sign into your YouTube channel Google account and click Allow.")
    webbrowser.open(auth_url)
    while not code_holder["code"]:
        server.handle_request()

    token_data = urllib.parse.urlencode({
        "code": code_holder["code"],
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
    }).encode("utf-8")
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=token_data, headers={"Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.loads(r.read().decode("utf-8"))

    rt = res.get("refresh_token")
    if not rt:
        print("\nERROR: No refresh_token returned:", res)
        return

    print("\n" + "=" * 72)
    print("SUCCESS! Add these 3 Secrets to GitHub -> Settings -> Secrets -> Actions:")
    print("=" * 72)
    print(f"YT_CLIENT_ID      = {client_id}")
    print(f"YT_CLIENT_SECRET  = {client_secret}")
    print(f"YT_REFRESH_TOKEN  = {rt}")
    print("=" * 72 + "\n")


if __name__ == "__main__":
    main()
