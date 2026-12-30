"""Draws the link previews and lab pictures: the lab's own artwork, its logo and one sentence. python kit/previews.py [REPOSITORIES_FOLDER]"""
import base64, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
K = Path(__file__).resolve().parent; R = K.parent; fam = json.loads((K / "family.json").read_text())
T = {"sahil-labs": ("night", "Exploring the questions that shape tomorrow."), "asankh-orbit": ("asankh-orbit", "One planet.<br>Countless questions."), "proof-gravity": ("proof-gravity", "How strong is<br>the evidence?"), "strata-dynamo": ("strata-dynamo", "A living planet.<br>A changing world."), "vital-parallax": ("vital-parallax", "Health beyond<br>the individual."),
     "tensor-ignition": ("tensor-ignition", "Intelligence that<br>advances discovery."), "theorem-drive": ("theorem-drive", "Every discovery<br>begins with a question."), "bodh-foundry": ("bodh-foundry", "Understand anything.<br>Discover something."), "naad-forge": ("naad-forge", "The world is more<br>interesting when you<br>understand it.")}
OUT = {"asankh-orbit": "public/branding/open-graph.png", "proof-gravity": "public/branding/social-preview.png", "strata-dynamo": "public/branding/open-graph.png", "vital-parallax": "public/branding/open-graph.png", "tensor-ignition": "public/branding/og.png", "theorem-drive": "public/branding/og.png", "bodh-foundry": "public/branding/og.png", "naad-forge": "public/brand/og-default.png"}
b64 = lambda p: base64.b64encode(Path(p).read_bytes()).decode()
def page(id_):
    art, line = T[id_]; f = fam[id_]; x, y, w, h = f["box"]; font = b64(K / "fonts/mona-latin.woff2"); own = id_ == "sahil-labs"
    return f"""<style>@font-face{{font-family:M;src:url(data:font/woff2;base64,{font});font-weight:200 900;font-stretch:75% 125%}}*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;background:#000 url(data:image/webp;base64,{b64(R / f'public/images/panels/{art}.webp')}) center/cover;color:#fff;font-family:M;position:relative}}body::before{{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,.72),rgba(0,0,0,.25) 50%,transparent 70%),linear-gradient(0deg,rgba(0,0,0,.6),transparent 55%)}}svg{{position:absolute;left:64px;top:56px;height:{120 if own else 52}px;width:auto;fill:#fff}}h1{{position:absolute;left:64px;bottom:58px;max-width:900px;font-size:{64 if id_ != 'naad-forge' else 58}px;font-weight:620;font-stretch:114%;line-height:1.06;letter-spacing:-.024em}}</style><svg viewBox="{x} {y} {w} {h}"><path d="{f['logo']}"/></svg><h1>{line}</h1>"""
def main():
    repos = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); g = b.new_page(viewport={"width": 1200, "height": 630})
        for id_ in T:
            g.set_content(page(id_)); g.evaluate("document.fonts.ready"); g.wait_for_timeout(150); shot = g.screenshot()
            from PIL import Image; import io; im = Image.open(io.BytesIO(shot)).convert("RGB")
            if id_ == "sahil-labs": im.save(R / "public/og.png", optimize=True); continue
            im.save(R / f"public/images/labs/{id_}.webp", quality=84, method=6); im.resize((640, 336), Image.LANCZOS).save(R / f"public/images/labs/{id_}-640.webp", quality=82, method=6)
            if repos: im.save(repos / id_ / OUT[id_], optimize=True)
        b.close()
main()
