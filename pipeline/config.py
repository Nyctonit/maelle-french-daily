"""Shared settings for the Maëlle pipeline."""
import os, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTS = ROOT / "content" / "posts.json"
STATE = ROOT / "state.json"
MEDIA = ROOT / "media"

# One fixed description + one fixed seed keeps the character as stable as a free
# text-to-image model allows. The strong accessories (beret, glasses, stripes) carry
# the recognisability when the face drifts a little.
CHARACTER = (
    "soft 3D animated film style illustration of Maelle, a friendly young Parisian woman "
    "with a short chestnut bob haircut, round gold glasses, light freckles, a red beret "
    "and a navy and white striped sailor top"
)
STYLE = "warm pastel colours, soft lighting, clean background, centered character in the lower part of the frame, empty space above the head, no text, no letters"
SEED = int(os.environ.get("CHARACTER_SEED", "2026"))

IMAGE_API = "https://image.pollinations.ai/prompt/"   # free, no key, 1 image per 45 s per IP
IMAGE_SIZE = 768                                       # free tier maximum

CANVAS = (1080, 1350)                                  # Instagram 4:5 portrait
FONT_BOLD = os.environ.get("FONT_BOLD", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
FONT_REG = os.environ.get("FONT_REG", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
HANDLE = os.environ.get("IG_HANDLE", "@maelle.speaks.french")
DISCLOSURE = "AI-generated character · Images virtuelles"
