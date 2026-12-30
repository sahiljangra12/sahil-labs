"""Fits the arc and the star of the original Sahil Lab artwork with cubic curves. Run once: python brand/fit_original.py ORIGINAL.png"""
import sys, json, numpy as np
from pathlib import Path
from PIL import Image
from skimage import measure
a = np.array(Image.open(sys.argv[1]).convert("RGBA")).astype(float); L = a[..., :3].mean(2) * a[..., 3] / 255
cs = [c[:, ::-1] + .5 for c in measure.find_contours(L, 127)]
def pick(x0, x1): return next(c for c in cs if abs(c[:, 0].min() - x0) < 3 and abs(c[:, 0].max() - x1) < 3)
def cubic(P, p0=None, p3=None):
    p0 = P[0] if p0 is None else np.array(p0); p3 = P[-1] if p3 is None else np.array(p3); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = d / d[-1]
    for _ in range(30):
        b = np.stack([(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3], 1); q, *_ = np.linalg.lstsq(b[:, 1:3], P - np.outer(b[:, 0], p0) - np.outer(b[:, 3], p3), rcond=None)
        C = np.stack([p0, *q, p3]); f = b @ C; d1 = 3 * ((1 - t) ** 2)[:, None] * (C[1] - C[0]) + 6 * (t * (1 - t))[:, None] * (C[2] - C[1]) + 3 * (t * t)[:, None] * (C[3] - C[2]); t = np.clip(t + ((P - f) * d1).sum(1) / (d1 ** 2).sum(1), 0, 1)
    return C, np.abs(np.hypot(*(P - f).T)).max()
S = lambda C: "C" + " ".join(f"{v:.2f}" for q in C[1:] for v in q)
c = pick(1062, 1589); lo = c[:, 0].argmin(); c = np.roll(c[:-1], -lo, 0); hi = c[:, 0].argmax(); A, B = c[:hi + 1], np.vstack([c[hi:], c[:1]]); tip = (1061.2, 506.6); end = (1592, 314.4)
u, e1 = cubic(A, tip, end); v, e2 = cubic(B, end, tip); arc = f"M{tip[0]} {tip[1]}{S(u)}{S(v)}Z"
c = pick(1557, 1674)[:-1]; tips = [(1627.8, 250.8), (1676, 299.7), (1598.9, 361.4), (1555.4, 308.9)]; ix = [np.hypot(*(c - t).T).argmin() for t in tips]; d = f"M{tips[0][0]} {tips[0][1]}"; err = []
for i in range(4):
    a_, b_ = ix[i], ix[(i + 1) % 4]; fwd = np.vstack([c[a_:], c[:b_ + 1]]) if b_ < a_ else c[a_:b_ + 1]; bwd = np.vstack([c[b_:], c[:a_ + 1]])[::-1] if a_ < b_ else c[b_:a_ + 1][::-1]; P = min((fwd, bwd), key=len)
    ctr = np.array([1614, 306]); m = np.hypot(*(P - ctr).T).argmin()
    q = np.hypot(*(P - P[m]).T); i0 = max(j for j in range(m) if q[j] > 7); i1 = min(j for j in range(m, len(P)) if q[j] > 7)  # the small round between two rays
    C1, e = cubic(P[:i0 + 1], tips[i], None); C2, f = cubic(P[i1:], None, tips[(i + 1) % 4]); u1 = C1[3] - C1[2]; u2 = C2[1] - C2[0]; u1 /= np.hypot(*u1); u2 /= np.hypot(*u2)
    g = np.hypot(*(C2[0] - C1[3])); err += [e, f]; d += S(C1) + S([None, C1[3] + u1 * g * .42, C2[0] - u2 * g * .42, C2[0]]) + S(C2)
print("largest distance from the original, px:", round(e1, 2), round(e2, 2), [round(float(e), 2) for e in err])
Path(__file__).with_name("original-curves.json").write_text(json.dumps({"arc": arc, "star": d + "Z"}, indent=1))
