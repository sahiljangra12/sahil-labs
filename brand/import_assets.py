"""Makes the independent local copies this site uses: typeface, division logos, preview images, portrait.
SOURCES_DIR=/path/to/clones python brand/import_assets.py      Reads the division repositories, never writes to them."""
import os, re, subprocess
from pathlib import Path
from PIL import Image
R, HERE = Path(os.environ["SOURCES_DIR"]), Path(__file__).resolve().parent.parent
PUB = HERE / "public"
subprocess.run(["pyftsubset", str(HERE / "node_modules/@fontsource-variable/mona-sans/files/mona-sans-latin-wdth-normal.woff2"), "--unicodes=U+0020-007E,U+00A0-00FF,U+2010-2027,U+2032-2033,U+2039-203A,U+20AC,U+2122,U+2190-2193,U+2212", "--flavor=woff2", "--layout-features=*", f"--output-file={HERE}/src/assets/fonts/mona-sans.woff2"], check=True)
LABS = {"asankh-orbit": ("open-graph.png", "symbol-dark.svg", "symbol-light.svg"), "proof-gravity": ("social-preview.png", "mark-dark-background.svg", "mark.svg"), "strata-dynamo": ("open-graph.png", "symbol-dark.svg", "symbol-light.svg"),
        "vital-parallax": ("open-graph.png", "symbol-dark.svg", "symbol.svg"), "tensor-ignition": ("og.png", "symbol-dark.svg", "symbol-light.svg"), "theorem-drive": ("og.png", "symbol-dark.svg", "symbol-light.svg"),
        "bodh-foundry": ("og.png", "symbol.svg", "symbol-light.svg"), "naad-forge": ("../media/three-ways-to-be-misled/poster-landscape.jpg", "symbol-on-dark.svg", "symbol-on-light.svg")}
def save(im, name, sizes):
    for suffix, size in sizes: im.resize(size, Image.LANCZOS).save(PUB / "images" / f"{name}{suffix}.webp", quality=82, method=6)
for k, (og, dark, light) in LABS.items():
    d = R / k / "public" / ("brand" if k == "naad-forge" else "branding"); im = Image.open(d / og).convert("RGB"); w, h = im.size; t = round(w * 630 / 1200)
    save(im.crop((0, (h - t) // 2, w, (h - t) // 2 + t)), f"labs/{k}", (("", (1200, 630)), ("-640", (640, 336))))
    for mode, f in (("dark", dark), ("light", light)):
        t = (d / f).read_text()
        if re.search(r"<script|\son\w+=|javascript:|<foreignObject|href=\"(?!#)|<!ENTITY", t, re.I): raise SystemExit(f"unsafe SVG: {k}/{f}")
        (PUB / "logos" / f"{k}-{mode}.svg").write_text(t)
for k in ("three-ways-to-be-misled", "the-average-wait", "confident-in-what", "one-record-three-stories"):
    save(Image.open(R / f"naad-forge/public/media/{k}/poster-landscape.jpg").convert("RGB"), f"films/{k}", (("", (1200, 676)), ("-640", (640, 360))))
im = Image.open(R / "sahiljangra12.github.io/docs/assets/profile/sahil-portrait.webp").convert("RGB"); w, h = im.size; s = int(w * .62); x, y = int(w * .19), int(h * .07)
im.crop((x, y, x + s, y + s)).resize((640, 640), Image.LANCZOS).save(PUB / "images/sahil.webp", quality=86)
