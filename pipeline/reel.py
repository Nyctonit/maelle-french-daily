"""Turn a finished post picture and its voice recording into a 9:16 video.

    python pipeline/reel.py --day 3

Needs media/day-003.jpg (from generate.py), content/voice/day-003.mp3 and ffmpeg.
Prints the path of the video it wrote. Videos are not committed.
"""
import argparse, json, pathlib, re, subprocess, tempfile

from PIL import Image, ImageDraw, ImageFont

import config as c
from generate import load_post, wrap

W, H = 1080, 1920
CREAM, NAVY, ROSE, GREY = (250, 245, 236), (24, 40, 80), (250, 215, 205), (110, 110, 120)
BOX = (60, 1250, 1020, 1545)        # Instagram's own buttons cover roughly the lowest 320 px


def dialogue(text):
    """One entry per speaker: "A ? — B !" becomes ["A ?", "— B !"]."""
    text = re.sub(r" ([!?])", "\u00a0\\1", text)          # French keeps "!" and "?" with the word before
    first, *rest = re.split(r"\s*—\s*", text)
    return [first] + [f"— {r}" for r in rest]


def example_box(d, post):
    x0, y0, x1, y1 = BOX
    d.rounded_rectangle(BOX, 28, fill=NAVY)
    for size in range(44, 23, -2):
        bold, reg = ImageFont.truetype(c.FONT_BOLD, size), ImageFont.truetype(c.FONT_REG, size - 6)
        rows = [(l, bold, "white") for t in dialogue(post["example_fr"]) for l in wrap(d, t, bold, x1 - x0 - 80)]
        rows += [(l, reg, ROSE) for t in dialogue(post["example_en"]) for l in wrap(d, t, reg, x1 - x0 - 80)]
        height = sum(int(f.size * 1.3) for _, f, _ in rows)
        if height <= y1 - y0 - 50:
            break
    y = y0 + (y1 - y0 - height) // 2
    for text, font, colour in rows:
        d.text((x0 + 40, y), text, font=font, fill=colour)
        y += int(font.size * 1.3)


def frames(post, card):
    """The still before the example is spoken, and the one with it."""
    before = Image.new("RGB", (W, H), CREAM)
    before.paste(card.crop((0, 0, W, 1240)), (0, 0))      # everything above the card's own footer
    d = ImageDraw.Draw(before)
    small = ImageFont.truetype(c.FONT_REG, 26)
    d.text((60, 1562), c.DISCLOSURE_VIDEO, font=small, fill=GREY)
    d.text((60, 1597), c.VOICE_CREDIT, font=small, fill=GREY)
    after = before.copy()
    example_box(ImageDraw.Draw(after), post)
    return before, after


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", type=int, required=True)
    a = ap.parse_args()
    post, name = load_post(a.day), f"day-{a.day:03d}"
    voice = c.VOICE / f"{name}.mp3"
    start = json.loads((c.VOICE / "timing.json").read_text())[str(a.day)]
    length = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                             str(voice)], check=True, capture_output=True, text=True).stdout.strip()
    out = c.MEDIA / f"{name}.mp4"
    with tempfile.TemporaryDirectory() as tmp:
        stills = [pathlib.Path(tmp) / "before.png", pathlib.Path(tmp) / "after.png"]
        for img, path in zip(frames(post, Image.open(c.MEDIA / f"{name}.jpg").convert("RGB")), stills):
            img.save(path)
        loop = ["-loop", "1", "-framerate", "30", "-t", length, "-i"]
        # Instagram wants H.264 4:2:0, AAC, the index at the front and no edit lists.
        subprocess.run(["ffmpeg", "-v", "error", "-y", *loop, str(stills[0]), *loop, str(stills[1]),
                        "-i", str(voice), "-filter_complex",
                        f"[0][1]overlay=enable='gte(t,{start})',scale=out_color_matrix=bt709:out_range=tv,"
                        "format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
                        "-c:v", "libx264", "-tune", "stillimage", "-bf", "0", "-g", "60",
                        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-t", length,
                        "-movflags", "+faststart", "-use_editlist", "0", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    main()
