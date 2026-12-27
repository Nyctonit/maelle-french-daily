"""Shared settings for the Maëlle pipeline."""
import os, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTS = ROOT / "content" / "posts.json"
STATE = ROOT / "state.json"
MEDIA = ROOT / "media"
VOICE = ROOT / "content" / "voice"

# One fixed description + one fixed seed keeps the character as stable as a free
# text-to-image model allows. The strong accessories (beret, glasses, stripes) carry
# the recognisability when the face drifts a little.
# Close-ups only: this model distorts her face when it is small in the picture.
CHARACTER = (
    "Pixar animated movie still, close-up face of Maelle, a cheerful 3D cartoon girl with huge "
    "eyes, red beret, round gold glasses, short brown bob, navy and white striped shirt"
)
STYLE = "blurred background, soft warm light, not a photo, no text"
SEED = int(os.environ.get("CHARACTER_SEED", "2026"))

IMAGE_API = "https://image.pollinations.ai/prompt/"   # free, no key, 1 image per 45 s per IP
IMAGE_W, IMAGE_H = 860, 684                            # 1080x860 shape, inside the free 768x768 area limit

CANVAS = (1080, 1350)                                  # Instagram 4:5 portrait
FONT_BOLD = os.environ.get("FONT_BOLD", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
FONT_REG = os.environ.get("FONT_REG", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
HANDLE = os.environ.get("IG_HANDLE", "@maelle.speaks.french")
DISCLOSURE = "AI-generated character · Images virtuelles"
DISCLOSURE_VIDEO = "AI-generated character and voice · Images virtuelles"
VOICE_CREDIT = "Voice: Kokoro, trained on SIWIS recordings (CC BY 4.0)"
