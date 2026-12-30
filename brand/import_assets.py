"""Makes the independent local copies this site uses: film posters and portrait.
SOURCES_DIR=/path/to/clones python brand/import_assets.py      Reads the division repositories, never writes to them."""
import os
from pathlib import Path
from PIL import Image
R, HERE = Path(os.environ["SOURCES_DIR"]), Path(__file__).resolve().parent.parent
PUB = HERE / "public"
def save(im, name, sizes):
    for suffix, size in sizes: im.resize(size, Image.LANCZOS).save(PUB / "images" / f"{name}{suffix}.webp", quality=82, method=6)
for k in ("three-ways-to-be-misled", "the-average-wait", "confident-in-what", "one-record-three-stories"):
    save(Image.open(R / f"naad-forge/public/media/{k}/poster-landscape.jpg").convert("RGB"), f"films/{k}", (("", (1200, 676)), ("-640", (640, 360))))
im = Image.open(R / "sahiljangra12.github.io/docs/assets/profile/sahil-portrait.webp").convert("RGB"); w, h = im.size; s = int(w * .62); x, y = int(w * .19), int(h * .07)
im.crop((x, y, x + s, y + s)).resize((640, 640), Image.LANCZOS).save(PUB / "images/sahil.webp", quality=86)
