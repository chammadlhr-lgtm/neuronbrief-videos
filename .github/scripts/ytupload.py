"""Upload a video to YouTube with the YouTube Data API (no Zapier).

Usage: python ytupload.py ytupload/<file>.json [...]
Request file: {"account": "neuronbrief"|"lantern", "video_path", "title", "description", "tags": [],
  "category_id": "28", "privacy_status": "public", "made_for_kids": false, "notify_subscribers": true,
  "thumbnail_path"?: "...jpg", "playlist_id"?: "PL..."}
Env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN_NB, YT_REFRESH_TOKEN_LANTERN, DRY_RUN, FORCE
Writes "results" back into the request file: status uploaded / failed / skipped_no_credentials / dry_run_ok.
Never uploads twice: a file whose results say "uploaded" is skipped unless FORCE=true.
"""
import json, os, sys, time, datetime
import requests

CID = os.environ.get("YT_CLIENT_ID", "").strip()
SECRET = os.environ.get("YT_CLIENT_SECRET", "").strip()
TOKENS = {"neuronbrief": os.environ.get("YT_REFRESH_TOKEN_NB", "").strip(),
          "lantern": os.environ.get("YT_REFRESH_TOKEN_LANTERN", "").strip()}
TITLES = {"neuronbrief": "Neuron Brief", "lantern": "The Lantern Files"}
DRY = os.environ.get("DRY_RUN", "false").lower() == "true"
FORCE = os.environ.get("FORCE", "false").lower() == "true"
API = "https://www.googleapis.com/youtube/v3"


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def check(r):
    if r.status_code >= 400:
        raise RuntimeError(f"HTTP {r.status_code}: {r.text[:600]}")
    return r.json() if r.text else {}


def access_token(refresh):
    return check(requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": CID, "client_secret": SECRET, "refresh_token": refresh,
        "grant_type": "refresh_token"}, timeout=30))["access_token"]


def upload(req, tok):
    h = {"Authorization": f"Bearer {tok}"}
    ch = check(requests.get(f"{API}/channels", params={"part": "snippet", "mine": "true"}, headers=h, timeout=30))
    title = (ch.get("items") or [{}])[0].get("snippet", {}).get("title")
    want = TITLES[req.get("account", "neuronbrief")]
    if title != want:
        raise RuntimeError(f"wrong channel: token is for {title!r}, expected {want!r}")
    path = req["video_path"]
    size = os.path.getsize(path)
    body = {"snippet": {"title": req["title"][:100], "description": req["description"][:5000],
                        "tags": req.get("tags", []), "categoryId": str(req.get("category_id", "28")),
                        "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": req.get("privacy_status", "public"),
                       "selfDeclaredMadeForKids": bool(req.get("made_for_kids", False)),
                       "embeddable": True, "publicStatsViewable": True}}
    if DRY:
        return {"status": "dry_run_ok", "channel": title, "bytes": size}
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos",
                      params={"uploadType": "resumable", "part": "snippet,status",
                              "notifySubscribers": str(req.get("notify_subscribers", True)).lower()},
                      headers={**h, "Content-Type": "application/json; charset=UTF-8",
                               "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                      data=json.dumps(body), timeout=60)
    check(r)
    session = r.headers["Location"]
    for attempt in range(5):
        with open(path, "rb") as f:
            u = requests.put(session, data=f, headers={"Content-Type": "video/mp4", "Content-Length": str(size)}, timeout=1800)
        if u.status_code in (200, 201):
            vid = u.json()["id"]
            break
        if u.status_code in (500, 502, 503, 504):
            time.sleep(10 * (attempt + 1))
            continue
        check(u)
    else:
        raise RuntimeError("upload did not finish after 5 tries")
    out = {"status": "uploaded", "video_id": vid, "url": f"https://www.youtube.com/watch?v={vid}", "channel": title}
    if req.get("thumbnail_path"):
        try:
            with open(req["thumbnail_path"], "rb") as f:
                check(requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set",
                                    params={"videoId": vid}, headers={**h, "Content-Type": "image/jpeg"}, data=f, timeout=120))
            out["thumbnail"] = "set"
        except Exception as e:
            out["thumbnail"] = f"failed: {str(e)[:300]}"
    if req.get("playlist_id"):
        try:
            check(requests.post(f"{API}/playlistItems", params={"part": "snippet"}, headers=h, json={
                "snippet": {"playlistId": req["playlist_id"], "resourceId": {"kind": "youtube#video", "videoId": vid}}}, timeout=30))
            out["playlist"] = "added"
        except Exception as e:
            out["playlist"] = f"failed: {str(e)[:300]}"
    return out


def handle(path):
    req = json.load(open(path))
    prev = req.get("results", {})
    if prev.get("status") == "uploaded" and not FORCE:
        print(path, "already uploaded", prev.get("video_id"))
        return True
    if req.get("dry_run_only") and not DRY:
        print(path, "dry_run_only request: skipped (run it with dry_run ticked)")
        return True
    refresh = TOKENS.get(req.get("account", "neuronbrief"), "")
    if not (CID and SECRET and refresh):
        req["results"] = {"status": "skipped_no_credentials", "at": now()}
    else:
        try:
            req["results"] = {**upload(req, access_token(refresh)), "at": now()}
        except Exception as e:
            req["results"] = {"status": "failed", "error": str(e)[:800], "at": now()}
    json.dump(req, open(path, "w"), indent=1, ensure_ascii=False)
    print(path, req["results"])
    return req["results"]["status"] != "failed"


if __name__ == "__main__":
    ok = all([handle(p) for p in sys.argv[1:] if p.endswith(".json")])
    sys.exit(0 if ok else 1)
