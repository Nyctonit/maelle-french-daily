"""Build today's post image.

    python pipeline/generate.py            # next post in the queue, picture from the free image API
    python pipeline/generate.py --day 3    # a specific post
    python pipeline/generate.py --offline  # no network: plain background (layout test only)

If the post already has a picture in media/, it is kept: pictures checked in advance are used as
they are. Delete the file to make a new one.

Prints the path of the JPEG it wrote. Does not change state.json.
"""
import argparse, io, json, sys, time, urllib.error, urllib.parse, urllib.request

from PIL import Image, ImageDraw, ImageFont

import config as c


def next_day():
    state = json.loads(c.STATE.read_text()) if c.STATE.exists() else {}
    return state.get("last_day", 0) + 1


def load_post(day):
    posts = json.loads(c.POSTS.read_text(encoding="utf-8"))
    for p in posts:
        if p["day"] == day:
            return p
    sys.exit(f"No post for day {day}: the queue has {len(posts)} posts. Add more to content/posts.json.")


def fetch_character(scene, tries=4, seed=c.SEED, model=None, prompt=None):
    prompt = prompt or f"{c.CHARACTER}, {scene}, {c.STYLE}"
    url = (c.IMAGE_API + urllib.parse.quote(prompt)
           + f"?width={c.IMAGE_W}&height={c.IMAGE_H}&seed={seed}"
           + (f"&model={model}" if model else ""))
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "daily-post-bot"})
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
                if not r.headers.get("Content-Type", "").startswith("image/"):
                    raise ValueError("reply was not an image")
            img = Image.open(io.BytesIO(data))
            img.load()
            return img.convert("RGB")
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("Retry-After") or 60)
            print(f"image API said {e.code}, waiting {wait}s (try {attempt}/{tries})", file=sys.stderr)
            time.sleep(min(wait, 300) + 5)
        except Exception as e:  # network error or a broken image: wait and retry
            print(f"image fetch failed: {e} (try {attempt}/{tries})", file=sys.stderr)
            time.sleep(60)
    sys.exit("Could not get a picture from the image API. Nothing was posted.")


def placeholder():
    img = Image.new("RGB", (c.IMAGE_W, c.IMAGE_H), (243, 214, 200))
    ImageDraw.Draw(img).ellipse((280, 192, 580, 492), fill=(200, 60, 60))
    return img


def fit(draw, text, font_path, max_width, start, floor=36):
    size = start
    while size > floor:
        font = ImageFont.truetype(font_path, size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 4
    return ImageFont.truetype(font_path, floor)


def wrap(draw, text, font, max_width):
    lines, line = [], ""
    for word in text.split(" "):   # not split(): a no-break space must hold
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def compose(post, picture):
    W, H = c.CANVAS
    cream, navy, red, grey = (250, 245, 236), (24, 40, 80), (200, 50, 50), (110, 110, 120)
    canvas = Image.new("RGB", (W, H), cream)
    top = 860
    # The picture is requested in the same shape as this area, so nothing is cropped off.
    pic = picture.resize((W, top), Image.LANCZOS)
    canvas.paste(pic, (0, 0))
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, top, W, top + 10), fill=red)

    pad, width = 60, W - 120
    y = top + 44
    f = fit(d, post["fr"], c.FONT_BOLD, width, 96)
    d.text((pad, y), post["fr"], font=f, fill=navy)
    y += f.size + 22
    f = ImageFont.truetype(c.FONT_REG, 40)
    d.text((pad, y), f"say: {post['say']}", font=f, fill=red)
    y += 68
    f = ImageFont.truetype(c.FONT_BOLD, 48)
    for line in wrap(d, post["en"], f, width)[:2]:
        d.text((pad, y), line, font=f, fill=(40, 40, 50))
        y += 60

    f = ImageFont.truetype(c.FONT_REG, 26)
    d.text((pad, H - 62), c.DISCLOSURE, font=f, fill=grey)
    d.text((W - pad - d.textlength(c.HANDLE, font=f), H - 62), c.HANDLE, font=f, fill=grey)

    f = ImageFont.truetype(c.FONT_BOLD, 30)
    label = f"French phrase #{post['day']}"
    d.rounded_rectangle((pad - 20, 40, pad + 20 + d.textlength(label, font=f), 100), 30, fill=navy)
    d.text((pad, 52), label, font=f, fill="white")
    return canvas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", type=int)
    ap.add_argument("--offline", action="store_true")
    a = ap.parse_args()
    post = load_post(a.day or next_day())
    c.MEDIA.mkdir(exist_ok=True)
    out = c.MEDIA / f"day-{post['day']:03d}.jpg"
    if out.exists() and not a.offline:
        print(out, "(already made)")
        return
    picture = placeholder() if a.offline else fetch_character(post["scene"])
    compose(post, picture).save(out, "JPEG", quality=92)
    print(out)


if __name__ == "__main__":
    main()
