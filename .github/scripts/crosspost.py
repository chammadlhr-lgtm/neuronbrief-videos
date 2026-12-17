"""Post a Short/Reel to Instagram Reels and a Facebook Page via the Meta Graph API.

Usage: python crosspost.py crosspost/<file>.json [...]
Env: META_ACCESS_TOKEN, IG_USER_ID, FB_PAGE_ID (Neuron Brief),
     LANTERN_META_ACCESS_TOKEN (falls back to META_ACCESS_TOKEN), LANTERN_IG_USER_ID, LANTERN_FB_PAGE_ID
     (The Lantern Files; used when the request has "account": "lantern"), REPO, DRY_RUN, FORCE
Results are written back into each request file under "results".
"""
import json, os, sys, time, datetime
import requests

GRAPH = "https://graph.facebook.com/v21.0"
TOKEN = os.environ.get("META_ACCESS_TOKEN", "").strip()
IG_USER = os.environ.get("IG_USER_ID", "").strip()
PAGE = os.environ.get("FB_PAGE_ID", "").strip()
REPO = os.environ.get("REPO", "chammadlhr-lgtm/neuronbrief-videos")
DRY = os.environ.get("DRY_RUN", "false").lower() == "true"
FORCE = os.environ.get("FORCE", "false").lower() == "true"

ACCOUNTS = {
    "neuronbrief": (TOKEN, IG_USER, PAGE),
    "lantern": (
        os.environ.get("LANTERN_META_ACCESS_TOKEN", "").strip() or TOKEN,
        os.environ.get("LANTERN_IG_USER_ID", "").strip() or "17841452765916551",
        os.environ.get("LANTERN_FB_PAGE_ID", "").strip() or "1498592036676531",
    ),
}


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def social_caption(c):
    """YouTube caption -> Reels caption (#Shorts -> #Reels, max 2,200 chars)."""
    c = c.replace("#Shorts", "#Reels").replace("#shorts", "#Reels")
    return c[:2200]


def check(r):
    try:
        data = r.json()
    except ValueError:
        data = {"raw": r.text[:500]}
    if r.status_code >= 400 or "error" in data:
        err = data.get("error", data)
        raise RuntimeError(f"HTTP {r.status_code}: {json.dumps(err)[:600]}")
    return data


def page_token():
    """A Page token is needed for Page posts; derive it from a user/system-user token."""
    r = requests.get(f"{GRAPH}/{PAGE}", params={"fields": "access_token", "access_token": TOKEN}, timeout=30)
    data = check(r)
    return data.get("access_token") or TOKEN


def post_instagram(video_url, caption):
    d = check(requests.post(f"{GRAPH}/{IG_USER}/media", data={
        "media_type": "REELS", "video_url": video_url, "caption": caption,
        "share_to_feed": "true", "access_token": TOKEN}, timeout=60))
    cid = d["id"]
    for _ in range(60):  # up to ~10 min of processing
        time.sleep(10)
        s = check(requests.get(f"{GRAPH}/{cid}", params={"fields": "status_code,status", "access_token": TOKEN}, timeout=30))
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram processing failed: {s}")
    else:
        raise RuntimeError("Instagram processing timed out")
    p = check(requests.post(f"{GRAPH}/{IG_USER}/media_publish", data={"creation_id": cid, "access_token": TOKEN}, timeout=60))
    mid = p["id"]
    link = check(requests.get(f"{GRAPH}/{mid}", params={"fields": "permalink", "access_token": TOKEN}, timeout=30)).get("permalink")
    return {"id": mid, "url": link}


def post_facebook(video_url, caption):
    ptok = page_token()
    s = check(requests.post(f"{GRAPH}/{PAGE}/video_reels", data={"upload_phase": "start", "access_token": ptok}, timeout=60))
    vid = s["video_id"]
    up = requests.post(f"https://rupload.facebook.com/video-upload/v21.0/{vid}",
                       headers={"Authorization": f"OAuth {ptok}", "file_url": video_url}, timeout=300)
    check(up)
    check(requests.post(f"{GRAPH}/{PAGE}/video_reels", data={
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
        "description": caption, "access_token": ptok}, timeout=60))
    return {"id": vid, "url": f"https://www.facebook.com/reel/{vid}"}


POSTERS = {
    "instagram": (post_instagram, lambda: bool(TOKEN and IG_USER)),
    "facebook": (post_facebook, lambda: bool(TOKEN and PAGE)),
}


def handle(path):
    global TOKEN, IG_USER, PAGE
    req = json.load(open(path))
    TOKEN, IG_USER, PAGE = ACCOUNTS[req.get("account", "neuronbrief")]
    results = req.setdefault("results", {})
    video_url = f"https://raw.githubusercontent.com/{REPO}/main/{req['video_path']}"
    head = requests.head(video_url, timeout=30, allow_redirects=True)
    caption = social_caption(req["caption"])
    for name in req.get("platforms", ["instagram", "facebook"]):
        prev = results.get(name, {})
        if prev.get("status") == "posted" and not FORCE:
            print(f"{path} {name}: already posted, skipping")
            continue
        poster, ready = POSTERS[name]
        if not ready():
            results[name] = {"status": "skipped_no_credentials", "at": now()}
            print(f"{path} {name}: no credentials, skipped")
            continue
        if head.status_code != 200:
            results[name] = {"status": "failed", "error": f"video URL returned {head.status_code}", "at": now()}
            continue
        if DRY:
            results[name] = {"status": "dry_run_ok", "at": now()}
            print(f"{path} {name}: dry run ok")
            continue
        try:
            out = poster(video_url, caption)
            results[name] = {"status": "posted", **out, "at": now()}
            print(f"{path} {name}: posted {out}")
        except Exception as e:  # report, never crash the other platform
            results[name] = {"status": "failed", "error": str(e)[:800], "at": now()}
            print(f"{path} {name}: FAILED {e}")
    json.dump(req, open(path, "w"), indent=2, ensure_ascii=False)
    return all(r.get("status") != "failed" for r in results.values())


if __name__ == "__main__":
    ok = True
    for p in sys.argv[1:]:
        if p.endswith(".json") and os.path.exists(p):
            ok = handle(p) and ok
    sys.exit(0 if ok else 1)
