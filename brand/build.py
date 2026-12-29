"""Draws every Sahil Labs brand file from geometry. python brand/build.py

The symbol is one continuous line through the eight corners of a regular octagon, one corner per founding lab.
Taken in this order the line is an S, and its long middle stroke passes exactly through the centre.
The letters use the same 45-degree cuts, and the first S of SAHIL and the last S of LABS are the same shape."""
import json, math, subprocess, sys
from pathlib import Path
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
from shapely import affinity
OUT = Path(__file__).resolve().parent.parent / "public" / "brand"; OUT.mkdir(parents=True, exist_ok=True)
INK, NIGHT, ICE, BLUE = "#F8FAFC", "#05070A", "#5CD6FF", "#397BFF"

ORDER = [22.5, 67.5, 112.5, 157.5, 337.5, 292.5, 247.5, 202.5]
def octagon(r): return [(r * math.cos(math.radians(a)), -r * math.sin(math.radians(a))) for a in ORDER]
def stroke(pts, w): return LineString(pts).buffer(w / 2, cap_style="flat", join_style="mitre", mitre_limit=8)
def star(x, y, r, k=0.13):
    """Four-point star with concave sides, the mark both brands share."""
    p = []
    for q in range(4):
        a = math.radians(90 * q - 90); b = a + math.pi / 4; c = a + math.pi / 2
        tip, nxt, mid = (math.cos(a), math.sin(a)), (math.cos(c), math.sin(c)), (k * math.cos(b), k * math.sin(b))
        for i in range(12):
            t = i / 12; p.append(tuple((1 - t) ** 2 * tip[j] + 2 * t * (1 - t) * mid[j] + t * t * nxt[j] for j in (0, 1)))
    return Polygon([(x + r * u, y + r * v) for u, v in p])

def path(g, nd=2):
    f = lambda v: f"{round(v, nd):g}"
    parts = []
    for poly in (g.geoms if hasattr(g, "geoms") else [g]):
        for ring in [poly.exterior, *poly.interiors]:
            c = list(ring.coords)[:-1]; parts.append("M" + "L".join(f"{f(x)} {f(y)}" for x, y in c) + "Z")
    return "".join(parts)

def symbol(r=100, w=30):
    s = stroke(octagon(r), w)
    # The star sits past the open end of the line, up and to the right, where the line is heading.
    sx, sy = r * 1.05, -r * 1.03
    return s, star(sx, sy, r * 0.30)

H, W = 100, 19  # cap height and stroke
def L(*p): return stroke(p, W)
h = W / 2; T, M, B = h, H / 2, H - h; c = 17
def S(w=132):
    a, b = h, w - h
    body = L((w, T), (a + c, T), (a, T + c * .82), (a, M - c * .82), (a + c, M), (b - c, M), (b, M + c * .82), (b, B - c * .82), (b - c, B), (0, B))
    # slanted ends
    cut = unary_union([Polygon([(w + 1, -1), (w + 9, -1), (w + 9, W + 1), (w - W - 1, W + 1)]), Polygon([(-1, H + 1), (-9, H + 1), (-9, H - W - 1), (W + 1, H - W - 1)])])
    return body.difference(cut), w
def A(w=146):
    o = Polygon([(0, H), (w / 2 - 14, 0), (w / 2 + 14, 0), (w, H), (w - 25, H), (w / 2, 22), (25, H)]); return o, w
def Hh(w=122): return unary_union([L((h, 0), (h, H)), L((w - h, 0), (w - h, H)), L((0, M), (w, M))]), w
def I(): return L((h, 0), (h, H)), W
def Ll(w=112): return L((h, 0), (h, B), (w, B)).difference(Polygon([(w + 1, H + 1), (w + 9, H + 1), (w + 9, H - W - 1), (w - W - 1, H - W - 1)])), w
def Bb(w=128):
    b = w - h
    o = unary_union([L((h, T), (b - c, T), (b, T + c * .82), (b, M - c * .82), (b - c * .82, M), (h, M)), L((h, M), (b - c * .82, M), (b, M + c * .82), (b, B - c * .82), (b - c, B), (h, B)), L((h, 0), (h, H))]); return o, w
GAP = {"SA": 15, "AH": 14, "HI": 30, "IL": 30, "LA": 13, "AB": 16, "BS": 24}
GLYPH = {"S": S, "A": A, "H": Hh, "I": I, "L": Ll, "B": Bb}
def word(t):
    x, parts, spots = 0, [], []
    for i, ch in enumerate(t):
        g, w = GLYPH[ch](); parts.append(affinity.translate(g, x, 0)); spots.append((x, w)); x += w + (GAP[t[i:i + 2]] if i + 1 < len(t) else 0)
    return parts, spots, x

def svg(body, box, title="Sahil Labs", bg=None, extra=""):
    x, y, w, hh = box; r = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{hh:g}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:g} {y:g} {w:g} {hh:g}" role="img" aria-label="{title}">{r}{body}{extra}</svg>\n'
def P(g, fill, cls=""): return f'<path fill="{fill}"{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} d="{path(g)}"/>'

def horizontal():
    a, sa, wa = word("SAHIL"); b, sb, wb = word("LABS"); gap = 74
    b = [affinity.translate(g, wa + gap, 0) for g in b]; w = wa + gap + wb
    return a + b, star(w + 27, -25, 27), w

def main():
    s, st = symbol(); box = (-142, -146, 284, 284)
    for name, ink, acc in (("symbol-dark", INK, ICE), ("symbol-light", NIGHT, BLUE), ("symbol-mono-white", "#fff", "#fff"), ("symbol-mono-black", "#000", "#000")):
        (OUT / f"{name}.svg").write_text(svg(P(s, ink) + P(st, acc), box))
    letters, wstar, w = horizontal(); one = unary_union(letters)
    for name, ink, acc in (("wordmark-dark", INK, ICE), ("wordmark-light", NIGHT, BLUE), ("wordmark-mono-white", "#fff", "#fff"), ("wordmark-mono-black", "#000", "#000")):
        (OUT / f"{name}.svg").write_text(svg(P(one, ink) + P(wstar, acc), (0, -54, w + 56, 156)))
    k = .74; sym = affinity.scale(s, k, k, origin=(0, 0)); sst = affinity.scale(st, k, k, origin=(0, 0))
    mv = lambda g, x, y: affinity.translate(g, x, y); y0 = 0
    for name, ink, acc in (("logo-horizontal-dark", INK, ICE), ("logo-horizontal-light", NIGHT, BLUE)):
        (OUT / f"{name}.svg").write_text(svg(P(mv(sym, 88, 50), ink) + P(mv(sst, 88, 50), acc) + P(mv(one, 232, 0), ink), (0, -54, 232 + w + 4, 190)))
    # Vertical: symbol above, SAHIL and LABS on one line beneath.
    vk = 2.2; vs, vst = (affinity.scale(g, vk, vk, origin=(0, 0)) for g in (s, st))
    for name, ink, acc in (("logo-vertical-dark", INK, ICE), ("logo-vertical-light", NIGHT, BLUE)):
        (OUT / f"{name}.svg").write_text(svg(P(vs, ink) + P(vst, acc) + P(mv(one, -w / 2, 330), ink), (-w / 2 - 6, -320, w + 12, 760)))
    # Small sizes lose the star and gain weight.
    small = stroke(octagon(100), 38); (OUT.parent / "favicon.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-128 -128 256 256"><rect x="-128" y="-128" width="256" height="256" rx="56" fill="{NIGHT}"/>{P(affinity.scale(small, .84, .84, origin=(0, 0)), INK)}</svg>\n')
    icon = lambda sc: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-256 -256 512 512"><rect x="-256" y="-256" width="512" height="512" fill="{NIGHT}"/>{P(affinity.scale(s, sc, sc, origin=(0, 0)), INK)}{P(affinity.scale(st, sc, sc, origin=(0, 0)), ICE)}</svg>'
    (OUT / "app-icon.svg").write_text(icon(1.45)); (OUT / "social-profile.svg").write_text(icon(1.28))
    for src, dst, px in (("app-icon.svg", OUT.parent / "apple-touch-icon.png", 180), ("app-icon.svg", OUT.parent / "icon-192.png", 192), ("app-icon.svg", OUT.parent / "icon-512.png", 512), ("social-profile.svg", OUT / "social-profile.png", 1080)):
        subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), str(OUT / src), "-o", str(dst)], check=True)
    subprocess.run(["rsvg-convert", "-w", "48", "-h", "48", str(OUT.parent / "favicon.svg"), "-o", str(OUT.parent / "favicon-48.png")], check=True)
    # Geometry the site uses to draw the opening.
    g = {"symbol": path(s), "star": path(st), "box": list(box), "letters": [path(x) for x in letters], "wordStar": path(wstar), "wordBox": [0, -54, w + 56, 156], "order": ORDER}
    (Path(__file__).resolve().parent.parent / "src" / "lib").mkdir(parents=True, exist_ok=True)
    (Path(__file__).resolve().parent.parent / "src" / "lib" / "brand.json").write_text(json.dumps(g))
main()
