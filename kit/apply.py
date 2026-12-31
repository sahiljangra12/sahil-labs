"""Copies the shared design and the logos into a lab's repository. python kit/apply.py LAB_ID PATH_TO_REPOSITORY"""
import shutil, subprocess, sys
from pathlib import Path
from PIL import Image
K = Path(__file__).resolve().parent; ROOT = K.parent
def main(lab, repo):
    out = repo / "src" / "family"; out.mkdir(parents=True, exist_ok=True)
    for f in ("labs.css", "Mark.astro", "LabsRow.astro", "Header.astro", "Footer.astro", "Brand.astro", "labs.ts", "shell.ts", "family.json", "Scene.astro", "photos.json", "Find.astro", "find.ts", "search-core.ts", "site-index.mjs"): shutil.copy(K / f, out / f)
    shutil.copytree(K / "fonts", out / "fonts", dirs_exist_ok=True)
    (out / "README.md").write_text("# Shared design\n\nThese files are the same in Sahil Labs and all eight labs. Change them in the sahil-labs repository, in `kit/`, and copy them here with `python kit/apply.py`.\n")
    src = ROOT / "public" / "brand" / lab; dst = repo / "public" / ("brand" if lab == "naad-forge" else "branding"); dst.mkdir(parents=True, exist_ok=True)
    new = {f.name for f in src.iterdir()}
    for f in list(dst.iterdir()):  # addresses of earlier files keep working and show the new logo
        n = f.name
        if n in new or f.suffix not in (".svg", ".png") or n.startswith(("og", "open-graph", "social-preview")): continue
        tone = "white" if any(k in n for k in ("on-dark", "logo-dark", "symbol-dark", "wordmark-dark", "dark-background", "white", "logo-primary", "watermark")) or (lab, n) == ("bodh-foundry", "symbol.svg") else "black"
        if (lab, n) == ("vital-parallax", "logo-primary.svg"): tone = "black"
        if "endorsement" in n: shutil.copy(ROOT / "public/brand/sahil-labs/logo-white.svg", f); continue
        icon = any(k in n for k in ("icon", "social", "apple")); kind = "app-icon" if icon else "symbol" if ("symbol" in n or n.startswith("mark")) else "logo-stacked" if "primary" in n and lab == "naad-forge" else "logo"
        a = src / (f"{kind}.svg" if icon else f"{kind}-{tone}.svg")
        if f.suffix == ".svg": shutil.copy(a, f)
        else: subprocess.run(["rsvg-convert", "-w", str(Image.open(f).width), str(a), "-o", str(f)], check=True)
    for f in src.iterdir(): shutil.copy(f, dst / f.name)
    pub = repo / "public"
    for f in pub.rglob("*"):
        if f.name == "favicon.svg" and f.parent != dst: shutil.copy(src / "favicon.svg", f)
        elif f.parent != dst and f.suffix == ".png" and (f.name.startswith(("favicon", "apple-touch-icon", "icon-"))): subprocess.run(["rsvg-convert", "-w", str(Image.open(f).width), str(src / ("favicon.svg" if f.name.startswith("favicon") else "app-icon.svg")), "-o", str(f)], check=True)
if __name__ == "__main__": main(sys.argv[1], Path(sys.argv[2]).resolve())
