"""Draws the Sahil Labs logo and the logos of its eight labs from geometry. python brand/family.py

The Sahil Labs logo is the Sahil Lab logo with one letter added: every shape of the original is kept where it was measured,
and the new S is the first letter of SAHIL at the size of the small line. The eight labs share its star, its cuts and one alphabet."""
import json, math, subprocess
from pathlib import Path
import numpy as np
from pathops import Path as PP, op, PathOp, LineCap, LineJoin, PathVerb
ROOT = Path(__file__).resolve().parent.parent
INK, NIGHT = "#FFFFFF", "#000000"

# ---------- small path toolkit
def parse(d):
    """SVG path data (absolute M L H V C A Z) to a Skia path; circular arcs become cubics."""
    import re
    t = re.findall(r"[MLHVCAZ]|-?\d*\.?\d+", d); i = 0; p = PP(); x = y = 0.0; pen = p.getPen(glyphSet=None); op_ = False
    def n():
        nonlocal i; i += 1; return float(t[i - 1])
    c = ""
    while i < len(t):
        if t[i].isalpha(): c = t[i]; i += 1
        if c == "M": x, y = n(), n(); (pen.endPath() if op_ else None); pen.moveTo((x, y)); op_ = True; c = "L"
        elif c == "L": x, y = n(), n(); pen.lineTo((x, y))
        elif c == "H": x = n(); pen.lineTo((x, y))
        elif c == "V": y = n(); pen.lineTo((x, y))
        elif c == "C": a = (n(), n()); b = (n(), n()); x, y = n(), n(); pen.curveTo(a, b, (x, y))
        elif c == "A":
            rx, ry, _, large, sweep, X, Y = (n() for _ in range(7))
            for q in arc(x, y, rx, ry, large, sweep, X, Y): pen.curveTo(*q)
            x, y = X, Y
        elif c == "Z": pen.closePath(); op_ = False
    if op_: pen.endPath()
    return p
def arc(x1, y1, rx, ry, large, sweep, x2, y2):
    dx, dy = (x1 - x2) / 2 / rx, (y1 - y2) / 2 / ry; d = dx * dx + dy * dy
    if d > 1: rx *= math.sqrt(d); ry *= math.sqrt(d); dx /= math.sqrt(d); dy /= math.sqrt(d); d = 1
    s = math.sqrt(max(0, 1 / d - 1)) * (-1 if large == sweep else 1); cx, cy = s * dy, -s * dx
    a1 = math.atan2(dy - cy, dx - cx); a2 = math.atan2(-dy - cy, -dx - cx); da = a2 - a1
    if sweep and da < 0: da += 2 * math.pi
    if not sweep and da > 0: da -= 2 * math.pi
    mx, my = (x1 + x2) / 2 + cx * rx, (y1 + y2) / 2 + cy * ry; k = max(1, math.ceil(abs(da) / (math.pi / 2) - 1e-6)); h = da / k; f = 4 / 3 * math.tan(h / 4); o = []
    P = lambda a: (mx + rx * math.cos(a), my + ry * math.sin(a)); D = lambda a: (-rx * math.sin(a) * f, ry * math.cos(a) * f)
    for j in range(k):
        a, b = a1 + j * h, a1 + (j + 1) * h; p, q, u, v = P(a), P(b), D(a), D(b); o.append(((p[0] + u[0], p[1] + u[1]), (q[0] - v[0], q[1] - v[1]), q))
    return o
def tf(p, sx=1, sy=None, dx=0, dy=0, rot=0):
    sy = sx if sy is None else sy; c, s = math.cos(rot), math.sin(rot); return p.transform(sx * c, sx * s, -sy * s, sy * c, dx, dy)
def union(*ps): r = PP(); [r.addPath(p) for p in ps]; r.simplify(fix_winding=True, keep_starting_points=False); return r
def cut(a, *b):
    for q in b: a = op(a, q, PathOp.DIFFERENCE)
    return a
def fat(p, w, join=LineJoin.ROUND_JOIN): q = PP(p); q.stroke(w, LineCap.BUTT_CAP, join, 8); q.convertConicsToQuads(); q.simplify(fix_winding=True); return q
def grow(p, w): return union(p, fat(p, 2 * w))
def st(d, w, join=LineJoin.MITER_JOIN, cap=LineCap.BUTT_CAP): p = parse(d); p.stroke(w, cap, join, 8); p.convertConicsToQuads(); p.simplify(fix_winding=True); return p
def data(p, nd=2):
    f = lambda v: f"{round(v, nd):g}"; o = []
    for v, pts in p:
        k = {PathVerb.MOVE: "M", PathVerb.LINE: "L", PathVerb.QUAD: "Q", PathVerb.CUBIC: "C", PathVerb.CLOSE: "Z"}.get(v)
        if k is None: raise ValueError(v)
        o.append(k + " ".join(f"{f(x)} {f(y)}" for x, y in pts))
    return "".join(o)

# ---------- the original, as measured (units are pixels of the original artwork)
S_BIG = parse("M468.8 400.3H273.5A34.6 35.1 0 0 0 273.5 470.5H431.5A8 9.2 0 0 1 431.5 488.9H263L237.4 516.7H434A35.5 37.1 0 0 0 434 442.5H277A7 7 0 0 1 277 428.5H442.4Z")
SAHIL = [S_BIG,
  parse("M504.5 516.7L627.4 400.2L750.2 516.7H708L627.4 440.2L546.8 516.7Z"),
  parse("M799.7 400.3H831.7V442.2H981V400.3H1012.2V516.7H981V471H831.7V516.7H799.7Z"),
  parse("M1098.8 400.3H1130V457.3L1098.8 474.2ZM1098.8 494.4L1130 479.8V516.7H1098.8Z"),
  parse("M1213.9 400.3H1244.6L1213.9 414.2ZM1213.9 444L1244.8 431V490H1408.3L1437 516.7H1213.9Z")]
LAB = [parse("M708.6 547H720.3V584H771L782.6 594.6H708.6Z"),
  parse("M836.3 594.6L884 546.9L931.7 594.6H915.6L884 563L852.4 594.6Z"),
  parse("M991 547H1055.8A12.5 12.2 0 0 1 1068.3 559.2A13 13 0 0 1 1063.8 570.8A13 13 0 0 1 1068.3 582.4A12.5 12.2 0 0 1 1055.8 594.6H991ZM1001.7 557.3V565.6H1053.8A4.2 4.15 0 0 0 1053.8 557.3ZM1001.7 575.8V584.3H1053.8A4.2 4.25 0 0 0 1053.8 575.8Z")]
OFF = .5  # pixel centres to drawing coordinates
SAHIL = [tf(p, 1, 1, OFF, OFF) for p in SAHIL]; LAB = [tf(p, 1, 1, OFF, OFF) for p in LAB]; S_BIG = SAHIL[0]
def fitted():
    """Star and arc, fitted once from the original artwork; see brand/original-curves.json."""
    c = json.loads((Path(__file__).parent / "original-curves.json").read_text()); return parse(c["arc"]), parse(c["star"])
ARC, STAR = fitted()
k = 47.6 / 116.4; S_SMALL = tf(S_BIG, k, k, -237.9 * k, 547.5 - 400.8 * k); GAPBS = 56; SW = (468.8 - 237.4) * k
shift = -(GAPBS + SW) / 2  # the small line stays centred where it was
LABS = [tf(p, 1, 1, shift, 0) for p in LAB] + [tf(S_SMALL, 1, 1, 1068.8 + GAPBS + shift, 0)]
BOX = (237.4, 252.2, 1674.2 - 237.4, 594.6 - 252.2)

# ---------- one alphabet for the labs: cap height 100, the original's cuts and full-round turns
W = 20; h = W / 2; T, M, B = h, 50, 100 - h; r = 20
def wide_s(w): return cut(st(f"M{w} {T}H{h+r}A{r} {r} 0 0 0 {h+r} {M}H{w-h-r}A{r} {r} 0 0 1 {w-h-r} {B}H0", W), parse(f"M{w+1} -1L{w-W*.95} {W+1}H{w+20}V-1Z"), parse(f"M-1 101L{W*.95} {100-W-1}H-20V101Z"))
def g_A(w=122): return parse(f"M0 100L{w/2} 0L{w} 100H{w-24.5}L{w/2} 40L24.5 100Z"), w
def g_V(w=122): return parse(f"M0 0L{w/2} 100L{w} 0H{w-24.5}L{w/2} 60L24.5 0Z"), w
def g_B(w=104): b = w - h; return union(st(f"M{h} 0V100", W), st(f"M0 {T}H{b-r}A{r} {r} 0 0 1 {b-r} {M}H0", W), st(f"M0 {M}H{b-r}A{r} {r} 0 0 1 {b-r} {B}H0", W)), w
def g_D(w=108): b = w - h; R = 32; return st(f"M{h} {B}V{T}H{b-R}A{R} {R} 0 0 1 {b} {T+R}V{B-R}A{R} {R} 0 0 1 {b-R} {B}Z", W), w
def right(w, y0, y1): return parse(f"M{w+1} {y0-1}L{w-(y1-y0)*.95} {y1+1}H{w+20}V{y0-1}Z")
def g_E(w=96): return cut(union(st(f"M{h} 0V100", W), st(f"M0 {T}H{w}", W), st(f"M0 {M}H{w-14}", W), st(f"M0 {B}H{w}", W)), right(w, 0, W), parse(f"M{w+1} 101L{w-W*.95} {100-W-1}H{w+20}V101Z")), w
def g_F(w=94): return cut(union(st(f"M{h} 0V100", W), st(f"M0 {T}H{w}", W), st(f"M0 {M+3}H{w-14}", W)), right(w, 0, W)), w
def g_G(w=112): b = w - h; R = 32; return union(cut(st(f"M{w-4} {T}H{h+R}A{R} {R} 0 0 0 {h} {T+R}V{B-R}A{R} {R} 0 0 0 {h+R} {B}H{b}V{M+3}", W), right(w-4, 0, W)), st(f"M{w-46} {M+3}H{w}", W)), w
def g_H(w=106): return union(st(f"M{h} 0V100", W), st(f"M{w-h} 0V100", W), st(f"M0 {M}H{w}", W)), w
def g_I(w=W): return st(f"M{h} 0V100", W), w
def g_K(w=108): return union(st(f"M{h} 0V100", W), parse(f"M{W-2} 40H40L{w-29} 0H{w}L52 50L{w} 100H{w-29}L40 60H{W-2}Z")), w
def g_L(w=94): return cut(st(f"M{h} 0V{B}H{w}", W), parse(f"M{w+1} 101L{w-W*.95} {100-W-1}H{w+20}V101Z")), w
def g_M(w=128): return union(parse(f"M0 100V0H{W+5}L{w/2} 52L{w-W-5} 0H{w}V100H{w-W}V32L{w/2+5} 82H{w/2-5}L{W} 32V100Z")), w
def g_N(w=110): return parse(f"M0 100V0H{W+4}L{w-W} 69V0H{w}V100H{w-W-4}L{W} 31V100Z"), w
def g_O(w=116): b = w - h; R = 32; return st(f"M{h+R} {T}H{b-R}A{R} {R} 0 0 1 {b} {T+R}V{B-R}A{R} {R} 0 0 1 {b-R} {B}H{h+R}A{R} {R} 0 0 1 {h} {B-R}V{T+R}A{R} {R} 0 0 1 {h+R} {T}Z", W), w
def g_P(w=104): b = w - h; q = 24; return union(st(f"M{h} 0V100", W), st(f"M0 {T}H{b-q}A{q} {q} 0 0 1 {b-q} {T+2*q}H0", W)), w
def g_R(w=108): b = w - h; q = 23; return union(st(f"M{h} 0V100", W), st(f"M0 {T}H{b-q}A{q} {q} 0 0 1 {b-q} {T+2*q}H0", W), parse(f"M{w-58} 58H{w-31}L{w} 100H{w-27}Z")), w
def g_S(w=112): return wide_s(w), w
def g_T(w=104): return union(st(f"M0 {T}H{w}", W), st(f"M{w/2} 0V100", W)), w
def g_U(w=108): b = w - h; R = 32; return st(f"M{h} 0V{B-R}A{R} {R} 0 0 0 {h+R} {B}H{b-R}A{R} {R} 0 0 0 {b} {B-R}V0", W), w
def g_X(w=114): m = w / 2; q = 50 - 28 * 100 / (2 * (w - 28)); return parse(f"M0 0H28L{m} {q}L{w-28} 0H{w}L{m+14} 50L{w} 100H{w-28}L{m} {100-q}L28 100H0L{m-14} 50Z"), w
def g_Y(w=114): return parse(f"M0 0H27L{w/2} 40L{w-27} 0H{w}L{w/2+h} 62V100H{w/2-h}V62Z"), w
KERN = {'AA': 3, 'AV': -14, 'VA': -14, 'AY': -6, **{x: 8 for x in ("AT", "TA", "YN", "LT", "LY", "RY", "DY")}, **{x: 12 for x in ("RA", "AN", "NA", "LA", "PA", "AD", "DA", "FA", "MA", "AM", "AS", "SA", "AL", "AR", "LL", "KH", "AX", "TR", "OT", "VI", "TO", "RT", "ST", "TE", "ET")}}
def word(t, gap=23):
    x = 0; parts = []
    for i, c in enumerate(t):
        g, w = globals()["g_" + c](); parts.append(tf(g, 1, 1, x, 0)); x += w + (KERN.get(t[i:i + 2], gap) if i + 1 < len(t) else 0)
    return parts, x

# ---------- eight symbols on one 200-unit grid: line 22, gap 9, and the star of the parent logo
def star(cx, cy, s): return tf(STAR, s / 107, s / 107, cx - 1614 * s / 107, cy - 305.8 * s / 107)
LW, GP = 22, 9
def sym_asankh():
    a = parse("M4 186L84 34L164 186H134L84 91L34 186Z"); s = star(170, 40, 70)
    sweep = parse("M14 150C62 146 116 118 156 56C126 124 74 162 14 150Z"); return union(cut(a, grow(sweep, 8)), sweep, s)
def sym_proof():
    well = st("M2 84H30C66 84 62 182 100 182C138 182 134 84 170 84H198", LW, LineJoin.ROUND_JOIN); return union(well, star(101, 60, 92))
def sym_strata():
    c = parse("M94 14A90 90 0 0 1 94 194A90 90 0 0 1 94 14Z"); g = lambda d: st(d, 10, LineJoin.ROUND_JOIN)
    bands = [g("M-10 98C46 70 86 122 210 78"), g("M-10 134C46 106 92 156 210 112"), g("M-10 168C46 144 96 188 210 146")]; s = star(162, 38, 80)
    return union(cut(c, *bands, parse("M162 -10A48 48 0 0 1 162 86A48 48 0 0 1 162 -10Z")), s)
def sym_vital():
    l = parse("M4 22H32L114 186H86Z"); rr = parse("M196 22H168L86 186H114Z"); lower = parse("M4 22H32L114 186L114 220H60Z"); return union(l, cut(rr, grow(lower, GP)), star(101, 54, 86))
def sym_tensor():
    q = 52; o = []
    for i in range(3):
        for j in range(3):
            if (i, j) == (2, 0): continue
            x, y = 4 + i * 66, 12 + j * 66; o.append(parse(f"M{x} {y}H{x+q}V{y+q}H{x}Z"))
    return union(*o, star(164, 34, 70))
def sym_theorem():
    return union(parse("M2 36H118L92 62H2Z"), parse("M46 74H72V194H46Z"), star(158, 42, 80))
def sym_bodh():
    l = parse("M6 74L90 112V186L6 148Z"); rr = parse("M194 74L110 112V186L194 148Z"); return union(l, rr, star(101, 48, 84))
def sym_naad():
    r_ = 35; c1, c2 = (55, 78), (145, 150); d = (c2[0] - c1[0], c2[1] - c1[1]); n = math.hypot(*d); t = math.atan2(d[1], d[0]) - math.acos(2 * r_ / n); u = (math.cos(t), math.sin(t))
    p, q = (c1[0] + r_ * u[0], c1[1] + r_ * u[1]), (c2[0] - r_ * u[0], c2[1] - r_ * u[1])
    return union(st(f"M20 190V78A{r_} {r_} 0 0 1 {p[0]} {p[1]}L{q[0]} {q[1]}A{r_} {r_} 0 0 0 180 150V108", 25, LineJoin.ROUND_JOIN), star(178, 44, 80))
SYM = {"asankh-orbit": ("ASANKHORBIT", sym_asankh), "proof-gravity": ("PROOFGRAVITY", sym_proof), "strata-dynamo": ("STRATADYNAMO", sym_strata), "vital-parallax": ("VITALPARALLAX", sym_vital),
       "tensor-ignition": ("TENSORIGNITION", sym_tensor), "theorem-drive": ("THEOREMDRIVE", sym_theorem), "bodh-foundry": ("BODHFOUNDRY", sym_bodh), "naad-forge": ("NAADFORGE", sym_naad)}

# ---------- files
def svg(d, box, label, fill=None, bg=None, rx=0):
    x, y, w, hh = (round(v, 2) for v in box); r = f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{hh:g}"{f" rx={chr(34)}{rx}{chr(34)}" if rx else ""} fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:g} {y:g} {w:g} {hh:g}" role="img" aria-label="{label}">{r}<path fill="{fill}" d="{d}"/></svg>\n'
def fit(p, size=200, pad=0):
    x0, y0, x1, y1 = p.bounds; s = (size - 2 * pad) / max(x1 - x0, y1 - y0); return tf(p, s, s, size / 2 - s * (x0 + x1) / 2, size / 2 - s * (y0 + y1) / 2)
def box(p, m=0): x0, y0, x1, y1 = p.bounds; return (x0 - m, y0 - m, x1 - x0 + 2 * m, y1 - y0 + 2 * m)
def join(ps): r = PP(); [r.addPath(q) for q in ps]; return r
def png(src, dst, w): subprocess.run(["rsvg-convert", "-w", str(w), str(src), "-o", str(dst)], check=True)
def write(out, name, label, sym, wide, tall, small=None):
    out.mkdir(parents=True, exist_ok=True)
    for tone, ink in (("white", INK), ("black", NIGHT)):
        for kind, p in (("symbol", fit(sym)), ("logo", wide), ("logo-stacked", tall)):
            (out / f"{kind}-{tone}.svg").write_text(svg(data(p), (0, 0, 200, 200) if kind == "symbol" else box(p), label, ink))
    f = fit(small or sym, 512, 104); (out / "favicon.svg").write_text(svg(data(fit(small or sym, 512, 84)), (0, 0, 512, 512), label, INK, NIGHT, 112)); (out / "app-icon.svg").write_text(svg(data(f), (0, 0, 512, 512), label, INK, NIGHT))
    for px in (180, 192, 512, 1080): png(out / "app-icon.svg", out / f"icon-{px}.png", px)
    png(out / "favicon.svg", out / "favicon-48.png", 48)
    png(out / "logo-white.svg", out / "logo-white.png", 2400); png(out / "logo-black.svg", out / "logo-black.png", 2400)
def lab(id_):
    text, f = SYM[id_]; s = fit(f()); letters, w = word(text); L = join(letters)
    wide = join([s, tf(L, 1.06, 1.06, 252, 47)]); z = 560 / w * 1.55; tall = join([tf(s, 1.9, 1.9, 434 - 190, 0), tf(L, 868 / w, 868 / w, 0, 460)]); return s, wide, tall, L, w
def lab_symbol():
    """The S of SAHIL crossed by the arc and the star, the way the arc crosses the I and the L in the logo."""
    z, a = .47, -math.radians(20); c, d = math.cos(a), math.sin(a); p = lambda x, y: (z * (x * c - y * d), z * (x * d + y * c)); sx, sy = p(1061.2, 506.6); ex, ey = p(1592, 314.4); dx, dy = 288 - sx, 497 - sy
    arc_ = tf(ARC, z, z, dx, dy, a); q = 1.02; star_ = tf(STAR, q, q, ex + dx + 24 - 1614 * q, ey + dy - 6 - 305.8 * q); return union(cut(S_BIG, grow(arc_, 8)), arc_, star_)
def main():
    out = ROOT / "public" / "brand"; ps = SAHIL + LABS + [ARC, STAR]; full = join(ps)
    mark = lab_symbol()
    write(out / "sahil-labs", "sahil-labs", "Sahil Labs", mark, full, full)
    fam = {"sahil-labs": {"name": "Sahil Labs", "logo": data(full), "box": [round(v, 2) for v in box(full)], "parts": [data(p) for p in ps], "symbol": data(fit(mark))}}
    for id_ in SYM:
        s, wide, tall, L, w = lab(id_); name = {"asankh-orbit": "AsankhOrbit", "proof-gravity": "ProofGravity", "strata-dynamo": "StrataDynamo", "vital-parallax": "VitalParallax", "tensor-ignition": "TensorIgnition", "theorem-drive": "TheoremDrive", "bodh-foundry": "BodhFoundry", "naad-forge": "NaadForge"}[id_]
        write(out / id_, id_, name, s, wide, tall); fam[id_] = {"name": name, "logo": data(wide), "box": [round(v, 2) for v in box(wide)], "symbol": data(s)}
    import shutil; pub = ROOT / "public"; own = out / "sahil-labs"
    for id_ in SYM:
        for t, c in (("dark", "white"), ("light", "black")): shutil.copy(out / id_ / f"symbol-{c}.svg", pub / "logos" / f"{id_}-{t}.svg")
    for a, b in (("favicon.svg", "favicon.svg"), ("favicon-48.png", "favicon-48.png"), ("icon-180.png", "apple-touch-icon.png"), ("icon-192.png", "icon-192.png"), ("icon-512.png", "icon-512.png")): shutil.copy(own / a, pub / b)
    for a, b in (("logo-white", "wordmark-dark"), ("logo-black", "wordmark-light"), ("logo-white", "wordmark-mono-white"), ("logo-black", "wordmark-mono-black"), ("logo-white", "logo-horizontal-dark"), ("logo-black", "logo-horizontal-light"), ("logo-white", "logo-vertical-dark"), ("logo-black", "logo-vertical-light"), ("symbol-white", "symbol-dark"), ("symbol-black", "symbol-light"), ("symbol-white", "symbol-mono-white"), ("symbol-black", "symbol-mono-black"), ("app-icon", "app-icon"), ("app-icon", "social-profile")): shutil.copy(own / f"{a}.svg", out / f"{b}.svg")
    shutil.copy(own / "icon-1080.png", out / "social-profile.png")
    (ROOT / "kit" / "family.json").write_text(json.dumps(fam))
if __name__ == "__main__": main()
