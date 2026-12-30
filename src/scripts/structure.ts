/** The Sahil Labs structure: a square antiprism with one lab at each of its eight corners.
 *  Seen along its axis, the eight corners form a regular octagon, and the line through them in order is the S of the logo.
 *  The opening animation and the home page share this geometry. */
import brand from '../lib/brand.json';
export type V = [number, number, number];
const TILT = 0.62, K = brand.order.map((a) => Math.round((a - 22.5) / 45));
export const CORNERS: V[] = brand.order.map((a, i) => [Math.cos((a * Math.PI) / 180), -Math.sin((a * Math.PI) / 180), K[i]! % 2 ? -TILT : TILT]);
const at = (k: number) => K.indexOf(((k % 8) + 8) % 8);
export const EDGES: [number, number][] = Array.from({ length: 8 }, (_, k) => [[at(k), at(k + 1)], [at(k), at(k + 2)]] as [number, number][]).flat();
export const CHORDS: [number, number][] = CORNERS.flatMap((_, i) => CORNERS.slice(i + 1).map((__, j) => [i, i + 1 + j] as [number, number]));
export function turn([x, y, z]: V, yaw: number, pitch: number): V { const c = Math.cos(yaw), s = Math.sin(yaw), x1 = x * c + z * s, z1 = -x * s + z * c, p = Math.cos(pitch), q = Math.sin(pitch); return [x1, y * p - z1 * q, y * q + z1 * p]; }
/** Mild perspective that vanishes when the structure is lined up, so the octagon is exact. */
export const project = (v: V, r: number, flat = 0): [number, number, number] => { const k = 1 + (1 - flat) * v[2] * 0.16; return [v[0] * r * k, v[1] * r * k, v[2]]; };
const ease = (t: number) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2), out = (t: number) => 1 - (1 - t) ** 3, clamp = (t: number) => Math.max(0, Math.min(1, t)), seg = (t: number, a: number, b: number) => clamp((t - a) / (b - a));
const css = (n: string) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
/** Draws the S through the corners, up to share p of its length. */
function line(g: CanvasRenderingContext2D, pts: [number, number][], p: number) {
  const L = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i]![0], q[1] - pts[i]![1])); let left = L.reduce((a, b) => a + b, 0) * p; g.beginPath(); g.moveTo(...pts[0]!);
  for (let i = 0; i < L.length && left > 0; i++) { const f = Math.min(1, left / L[i]!), a = pts[i]!, b = pts[i + 1]!; g.lineTo(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); left -= L[i]!; } g.stroke();
}
function fit(c: HTMLCanvasElement) { const d = Math.min(2, devicePixelRatio || 1), w = c.clientWidth, h = c.clientHeight; if (c.width !== Math.round(w * d) || c.height !== Math.round(h * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } const g = c.getContext('2d')!; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, w, h); return { g, w, h }; }

export function opening(done: () => void) {
  const el = document.getElementById('intro')!, c = el.querySelector('canvas')!, tag = el.querySelector<HTMLElement>('.tagline')!, letters = brand.letters.map((d) => new Path2D(d)), star = new Path2D(brand.star), sym = new Path2D(brand.symbol), wstar = new Path2D(brand.wordStar), ww = brand.wordBox[2]!;
  try { sessionStorage.setItem('sl-intro', '1'); } catch { /* private mode */ }
  let t0 = 0, prev = 0, late = 0, ended = false, raf = 0;
  const end = (fast = false) => { if (ended) return; ended = true; cancelAnimationFrame(raf); el.classList.add('out'); if (fast) el.style.transitionDuration = '.2s'; document.documentElement.classList.remove('intro'); setTimeout(() => el.remove(), fast ? 220 : 560); ['keydown', 'wheel', 'touchmove'].forEach((n) => removeEventListener(n, skip)); done(); };
  const skip = () => end(true); el.querySelector('button')!.addEventListener('click', skip); ['keydown', 'wheel', 'touchmove'].forEach((n) => addEventListener(n, skip, { passive: true }));
  const tick = (now: number) => {
    t0 ||= now; if (prev && now - prev > 55) late++; prev = now; const lite = late > 3; /* a slow device gets the points and the S, without the fine lines */ const t = (now - t0) / 1000; if (document.hidden || t > 4.1) return end();
    const { g, w, h } = fit(c), R = Math.min(w * 0.3, h * 0.2, 170), cx = w / 2, cy = h * 0.41, a = ease(seg(t, 0.35, 1.9)), yaw = -2.5 * (1 - a), pitch = 1.05 * (1 - a), flat = seg(a, 0.7, 1), S = seg(t, 1.85, 2.55), solid = seg(t, 2.35, 2.7), r = R * (1 + 0.55 * (1 - a));
    const pts = CORNERS.map((v) => project(turn(v, yaw, pitch), r, flat)); g.save(); g.translate(cx, cy);
    // coordinates
    g.strokeStyle = '#94A3B8'; g.lineWidth = 1; g.globalAlpha = 0.16 * seg(t, 0, 0.5) * (1 - solid); const st = R / 2; if (!lite && solid < 1) for (let i = -8; i <= 8; i++) { g.beginPath(); g.moveTo(i * st, -h); g.lineTo(i * st, h); g.moveTo(-w, i * st); g.lineTo(w, i * st); g.globalAlpha *= 0.96; g.stroke(); }
    const net = (E: [number, number][], al: number) => { for (const [i, j] of E) { const p = pts[i]!, q = pts[j]!; g.globalAlpha = al * (0.45 + 0.3 * (p[2] + q[2])); g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(q[0], q[1]); g.stroke(); } };
    g.strokeStyle = '#5CD6FF'; if (!lite && solid < 1) net(CHORDS, 0.4 * seg(t, 1.1, 1.8) * (1 - solid)); g.strokeStyle = '#F8FAFC'; g.lineWidth = 1.2; if (solid < 1) net(EDGES, 0.9 * seg(t, 0.6, 1.3) * (1 - solid));
    g.fillStyle = '#F8FAFC'; pts.forEach((p, i) => { g.globalAlpha = seg(t, i * 0.05, 0.3 + i * 0.05) * (1 - solid); g.beginPath(); g.arc(p[0], p[1], 3.4 + p[2] * 1.4, 0, 7); g.fill(); });
    if (S > 0 && solid < 1) { g.globalAlpha = 1; g.strokeStyle = '#F8FAFC'; g.lineJoin = 'miter'; g.miterLimit = 8; g.lineCap = 'butt'; g.lineWidth = R * (0.03 + 0.27 * out(S)); line(g, pts.map((p) => [p[0], p[1]]), out(S)); }
    const k = R / 100; g.scale(k, k); g.fillStyle = '#F8FAFC'; if (solid >= 1) { g.globalAlpha = 1; g.fill(sym); }
    const sp = out(seg(t, 2.45, 2.8)); if (sp > 0) { g.save(); g.translate(105, -103); g.scale(sp, sp); g.rotate((1 - sp) * 0.8); g.translate(-105, 103); g.globalAlpha = sp; g.fillStyle = '#5CD6FF'; g.fill(star); g.restore(); }
    g.restore();
    const W = Math.min(w * 0.84, 760), q = W / ww; g.save(); g.translate(cx - (W - 52 * q) / 2, cy + R * 1.28 + 20); g.scale(q, q); letters.forEach((l, i) => { const z = out(seg(t, 2.6 + i * 0.05, 2.95 + i * 0.05)); g.globalAlpha = z; g.fillStyle = '#F8FAFC'; g.save(); g.translate(0, 26 * (1 - z)); g.fill(l); g.restore(); }); void wstar; g.restore();
    tag.style.top = `${cy + R * 1.28 + 20 + 100 * q + 28}px`; tag.style.opacity = String(seg(t, 3.1, 3.45)); raf = requestAnimationFrame(tick);
  };
  raf = requestAnimationFrame(tick); setTimeout(() => end(), 4600); // a slow or throttled browser must not keep visitors waiting
}

export function hero(host: HTMLElement) {
  const c = host.querySelector('canvas')!, nodes = [...host.querySelectorAll<HTMLElement>('.node')], cap = host.querySelector<HTMLElement>('.cap')!, line_ = host.querySelector<HTMLButtonElement>('[data-line]')!, pause = host.querySelector<HTMLButtonElement>('[data-pause]')!, stage = host.querySelector<HTMLElement>('.stage')!, idle = cap.innerHTML;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches; /* at this tilt no two corners come closer than 0.31 of the radius in a whole turn, so no logo covers another */ let yaw = 0.6, pitch = 0.82, lined = 0, goal = 0, run = !still, seen = true, raf = 0, last = 0, hot = -1, drag: [number, number, number] | null = null, vy = 0;
  let ink = '', ice = '', mute = ''; const colors = () => { ink = css('--ink'); ice = css('--link'); mute = css('--mute'); }; colors();
  const rel = nodes.map((n) => (n.dataset.related ?? '').split(' ').map((id) => nodes.findIndex((m) => m.dataset.id === id)).filter((i) => i >= 0));
  const paint = () => {
    const { g, w, h } = fit(c), R = Math.min(w, h) * 0.388, e = ease(lined), near = Math.round(yaw / (2 * Math.PI)) * 2 * Math.PI, y = yaw + (near - yaw) * e, p = pitch * (1 - e), pts = CORNERS.map((v) => project(turn(v, y, p), R, e)); g.translate(w / 2, h / 2);
    g.lineWidth = 1; g.strokeStyle = mute; for (const [i, j] of CHORDS) { const a = pts[i]!, b = pts[j]!; g.globalAlpha = 0.13 * (1 - e * 0.6); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
    g.strokeStyle = ink; for (const [i, j] of EDGES) { const a = pts[i]!, b = pts[j]!; g.globalAlpha = (0.34 + 0.22 * (a[2] + b[2])) * (1 - e * 0.75); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
    if (hot >= 0) { g.strokeStyle = ice; g.lineWidth = 2.5; g.globalAlpha = 0.95; for (const j of rel[hot]!) { g.beginPath(); g.moveTo(pts[hot]![0], pts[hot]![1]); g.lineTo(pts[j]![0], pts[j]![1]); g.stroke(); } }
    if (e > 0.6) { const s = seg(e, 0.6, 1); g.globalAlpha = 0.95; g.strokeStyle = ink; g.lineJoin = 'miter'; g.miterLimit = 8; g.lineWidth = R * 0.09 * s; line(g, pts.map((q) => [q[0], q[1]]), s); }
    nodes.forEach((n, i) => { const q = pts[i]!, d = q[2] / 1.2; n.style.transform = `translate(-50%, -50%) translate(${(w / 2 + q[0]).toFixed(1)}px, ${(h / 2 + q[1]).toFixed(1)}px) scale(${(0.94 + 0.16 * d * (1 - e)).toFixed(3)})`; n.style.zIndex = String(Math.round(10 + d * 8)); n.style.opacity = hot >= 0 && hot !== i && !rel[hot]!.includes(i) ? '.38' : '1'; });
  };
  const busy = () => run || drag || Math.abs(goal - lined) > 0.001 || Math.abs(vy) > 0.0004;
  let late = 0;
  const tick = (t: number) => { const real = (t - (last || t)) / 1000, dt = Math.min(0.05, real); last = t; late = real > 0.07 ? late + 1 : Math.max(0, late - 0.25); if (late > 24 && run) { run = false; late = 0; label(); } /* too slow to look smooth: hold still, the visitor can restart it */ if (run && !drag && hot < 0 && goal === 0) yaw += dt * 0.16; if (!drag) { yaw += vy; vy *= 0.94; } lined += Math.sign(goal - lined) * Math.min(Math.abs(goal - lined), Math.min(0.3, real) / 1.1); paint(); raf = seen && !document.hidden && busy() ? requestAnimationFrame(tick) : 0; };
  const wake = () => { if (!raf && seen && !document.hidden) { last = 0; raf = requestAnimationFrame(tick); } };
  const label = () => { pause.setAttribute('aria-label', run ? 'Pause the rotation' : 'Start the rotation'); pause.classList.toggle('off', !run); line_.textContent = goal ? 'Turn it again' : 'Line it up'; line_.setAttribute('aria-pressed', String(!!goal)); };
  const caption = (j: number) => { const i = j < 0 ? nodes.indexOf(document.activeElement as HTMLElement) : j; hot = i; cap.innerHTML = i < 0 ? (goal ? 'Lined up, the eight corners spell our S.' : idle) : ''; if (i >= 0) { const b = document.createElement('b'); b.textContent = nodes[i]!.dataset.name!; cap.append(b, ` ${nodes[i]!.dataset.cat}`); } wake(); };
  nodes.forEach((n, i) => { n.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') caption(i); }); n.addEventListener('pointerleave', () => caption(-1)); n.addEventListener('focus', () => caption(i)); n.addEventListener('blur', () => { setTimeout(() => caption(-1)); }); n.addEventListener('dragstart', (e) => e.preventDefault()); });
  let moved = 0;
  stage.addEventListener('pointerdown', (e) => { if (e.button) return; drag = [e.clientX, e.clientY, e.pointerId]; moved = 0; vy = 0; wake(); });
  addEventListener('pointermove', (e) => { if (!drag || drag[2] !== e.pointerId) return; const dx = e.clientX - drag[0], dy = e.clientY - drag[1]; moved += Math.abs(dx) + Math.abs(dy); if (moved > 6 && goal) { goal = 0; label(); } vy = dx * 0.0016; yaw += dx * 0.008; if (e.pointerType === 'mouse') pitch = Math.max(-1.2, Math.min(1.2, pitch + dy * 0.006)); drag = [e.clientX, e.clientY, e.pointerId]; wake(); });
  const drop = () => { drag = null; if (still) vy = 0; wake(); }; addEventListener('pointerup', drop); addEventListener('pointercancel', drop);
  stage.addEventListener('click', (e) => { if (moved > 8 && (e as MouseEvent).detail > 0) { e.preventDefault(); e.stopPropagation(); } moved = 0; }, true);
  line_.addEventListener('click', () => { goal = goal ? 0 : 1; if (still) lined = goal; label(); caption(-1); }); pause.addEventListener('click', () => { run = !run; vy = 0; label(); wake(); });
  new IntersectionObserver(([e]) => { seen = e!.isIntersecting; wake(); }).observe(host); document.addEventListener('visibilitychange', wake); new ResizeObserver(() => { paint(); wake(); }).observe(c); addEventListener('sl-theme', () => { colors(); paint(); });
  label(); paint(); host.classList.add('ready'); wake();
}
