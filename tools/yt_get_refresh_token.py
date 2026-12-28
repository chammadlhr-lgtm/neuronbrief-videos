"""Run once on your own computer to get a YouTube refresh token (see docs/YOUTUBE_UPLOAD_SETUP.md).

python3 tools/yt_get_refresh_token.py <client_id> <client_secret>
Opens a Google sign-in page; pick the Google account, then the channel (Neuron Brief or The Lantern Files).
Prints the refresh token. Run it twice, once per channel.
"""
import http.server, json, sys, threading, urllib.parse, urllib.request, webbrowser

cid, secret = sys.argv[1], sys.argv[2]
port = 8765
redirect = f"http://127.0.0.1:{port}/"
scope = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube"
url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": cid, "redirect_uri": redirect, "response_type": "code", "scope": scope,
    "access_type": "offline", "prompt": "consent select_account"})
code = {}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        code["c"] = q.get("code", [""])[0]
        self.send_response(200); self.end_headers()
        self.wfile.write(b"Done. You can close this tab and go back to the terminal.")

    def log_message(self, *a):
        pass


srv = http.server.HTTPServer(("127.0.0.1", port), H)
threading.Thread(target=srv.handle_request, daemon=True).start()
print("Opening:", url)
webbrowser.open(url)
while "c" not in code:
    pass
data = urllib.parse.urlencode({"code": code["c"], "client_id": cid, "client_secret": secret,
                               "redirect_uri": redirect, "grant_type": "authorization_code"}).encode()
tok = json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", data))
print("\nREFRESH TOKEN (keep it secret, paste it into the GitHub secret):\n")
print(tok.get("refresh_token", tok))
