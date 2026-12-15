"""Publish one prepared post to Instagram with the official API (Facebook Login / system-user path).

    python pipeline/post_instagram.py --day 3

Needs: IG_USER_ID, IG_ACCESS_TOKEN and MEDIA_BASE_URL (public folder that serves media/).
Without the two Instagram values it does nothing and says so (dry run).
On success it records the day in state.json so the next run moves on.
"""
import argparse, json, os, sys, time, urllib.error, urllib.parse, urllib.request

import config as c

# A system-user token from Meta Business Suite works on graph.facebook.com with the
# Instagram account ID (17841...), and never expires.
API = "https://graph.facebook.com/" + os.environ.get("IG_API_VERSION", "v25.0")


def call(method, path, **params):
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        url, data = f"{url}?{data.decode()}", None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        # Never print the request: it carries the token.
        sys.exit(f"Instagram refused ({e.code}): {e.read().decode(errors='replace')[:500]}")


def is_public(url):
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", type=int, required=True)
    a = ap.parse_args()

    posts = json.loads(c.POSTS.read_text(encoding="utf-8"))
    post = next(p for p in posts if p["day"] == a.day)
    user = (os.environ.get("IG_USER_ID") or "").strip()
    token = (os.environ.get("IG_ACCESS_TOKEN") or "").strip()  # a pasted secret often ends in a newline
    if not (user and token):
        print("DRY RUN: IG_USER_ID / IG_ACCESS_TOKEN are not set, so nothing was posted.")
        return

    base = os.environ.get("MEDIA_BASE_URL", "").rstrip("/")
    image_url = f"{base}/day-{a.day:03d}.jpg"
    for _ in range(10):                      # a fresh push can take a moment to be served
        if is_public(image_url):
            break
        time.sleep(15)
    else:
        sys.exit(f"{image_url} is not publicly reachable. Instagram fetches the picture by URL, "
                 "so the repository (or MEDIA_BASE_URL) must be public.")

    box = call("POST", f"{user}/media", image_url=image_url, caption=post["caption"],
               alt_text=post["alt_text"], access_token=token)["id"]
    for _ in range(5):
        status = call("GET", box, fields="status_code", access_token=token)["status_code"]
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram could not process the picture: {status}")
        time.sleep(60)
    else:
        sys.exit("Instagram was still processing after 5 minutes. Not published; the next run retries.")

    media = call("POST", f"{user}/media_publish", creation_id=box, access_token=token)["id"]
    c.STATE.write_text(json.dumps({"last_day": a.day, "last_media_id": media}, indent=2) + "\n")
    print(f"Published day {a.day} as media {media}")


if __name__ == "__main__":
    main()
