"""Publish one prepared post to Instagram with the official API (Facebook Login / system-user path).

    python pipeline/post_instagram.py --day 3

Posts media/day-003.mp4 as a Reel when it exists. If Instagram does not accept the video, or there
is none, it posts the picture instead, so the day is never missed.

Needs: IG_USER_ID, IG_ACCESS_TOKEN and MEDIA_BASE_URL (public folder that serves media/).
Without the two Instagram values it does nothing and says so (dry run).
On success it records the day in state.json so the next run moves on.
"""
import argparse, json, os, sys, time, urllib.error, urllib.parse, urllib.request

import config as c

# A system-user token from Meta Business Suite works on graph.facebook.com with the
# Instagram account ID (17841...), and never expires.
API = "https://graph.facebook.com/" + os.environ.get("IG_API_VERSION", "v25.0")
UPLOAD = "https://rupload.facebook.com/ig-api-upload/"


class Refused(Exception):
    """Instagram did not accept something. Nothing has been published."""


def send(request, timeout=60):
    try:
        with urllib.request.urlopen(request, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        # Never print the request: it carries the token.
        raise Refused(f"Instagram refused ({e.code}): {e.read().decode(errors='replace')[:500]}")
    except (OSError, ValueError) as e:
        raise Refused(f"No usable answer from Instagram: {type(e).__name__}")


def call(method, path, **params):
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    if method == "GET":
        url, data = f"{url}?{data.decode()}", None
    return send(urllib.request.Request(url, data=data, method=method))


def is_public(url):
    try:
        req = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200
    except Exception:
        return False


def wait_until_ready(box, token):
    for _ in range(5):
        status = call("GET", box, fields="status_code", access_token=token)["status_code"]
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            raise Refused(f"Instagram could not process the file: {status}")
        time.sleep(60)
    raise Refused("Instagram was still processing after 5 minutes")


def prepare_video(user, token, post, video):
    """Upload the video straight to Instagram and return the container to publish."""
    box = call("POST", f"{user}/media", media_type="REELS", upload_type="resumable",
               caption=post["caption"], share_to_feed="true", access_token=token)["id"]
    data = video.read_bytes()
    reply = send(urllib.request.Request(UPLOAD + box, data=data, method="POST", headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data)),
        "Content-Type": "application/octet-stream"}), timeout=300)
    if not reply.get("success"):
        raise Refused(f"video upload failed: {str(reply)[:300]}")
    wait_until_ready(box, token)
    return box


def prepare_picture(user, token, post, image_url):
    for _ in range(10):                      # a fresh push can take a moment to be served
        if is_public(image_url):
            break
        time.sleep(15)
    else:
        raise Refused(f"{image_url} is not publicly reachable. Instagram fetches the picture by URL, "
                      "so the repository (or MEDIA_BASE_URL) must be public.")
    box = call("POST", f"{user}/media", image_url=image_url, caption=post["caption"],
               alt_text=post["alt_text"], access_token=token)["id"]
    wait_until_ready(box, token)
    return box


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
    video = c.MEDIA / f"day-{a.day:03d}.mp4"
    box = kind = None
    try:
        if video.exists():
            try:
                box, kind = prepare_video(user, token, post, video), "video"
            except Refused as e:
                print(f"::warning::Video not accepted, posting the picture instead. {e}")
        else:
            print("::warning::There is no video for this post, posting the picture instead.")
        if box is None:
            box, kind = prepare_picture(user, token, post, f"{base}/day-{a.day:03d}.jpg"), "picture"
        # Only this call publishes, and it runs once, so a fallback can never post twice.
        media = call("POST", f"{user}/media_publish", creation_id=box, access_token=token)["id"]
    except Refused as e:
        sys.exit(f"Not published. {e}")
    c.STATE.write_text(json.dumps({"last_day": a.day, "last_media_id": media}, indent=2) + "\n")
    print(f"Published day {a.day} as a {kind}, media {media}")


if __name__ == "__main__":
    main()
