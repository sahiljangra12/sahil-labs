import { draw, frame, isOther, num, table, type ChartData } from '../lib/chart';
const e = (s: unknown) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
function place(box: HTMLElement, tip: HTMLElement, x: number, y: number) { tip.hidden = false; const w = tip.offsetWidth, h = tip.offsetHeight; tip.style.left = `${Math.max(4, Math.min(box.clientWidth - w - 4, x + 14 + w > box.clientWidth ? x - w - 14 : x + 14))}px`; tip.style.top = `${Math.max(4, Math.min(box.clientHeight - h - 4, y - h / 2))}px`; }
document.querySelectorAll<HTMLElement>('[data-chart]').forEach((fig) => {
  if (fig.dataset.ready) return; fig.dataset.ready = '1';
  const c = JSON.parse(document.querySelector(`script[data-for="${fig.dataset.chart}"]`)!.textContent!) as ChartData, box = fig.querySelector<HTMLElement>('.canvas')!, tip = box.querySelector<HTMLElement>('.tip')!, t = table(c);
  let f = frame(c, 760), w = 0, at = -1;
  const render = () => { const n = Math.max(280, Math.round(box.clientWidth)); if (n === w) return; w = n; f = frame(c, w); box.querySelector('.plot')!.outerHTML = draw(c, w); hide(); };
  const hide = () => { tip.hidden = true; at = -1; box.querySelector('.hover')?.setAttribute('hidden', ''); box.querySelector('.ring')?.setAttribute('hidden', ''); box.querySelectorAll('.hit.on').forEach((x) => x.classList.remove('on')); };
  const count = c.type === 'line' ? t.rows.length : c.type === 'scatter' ? c.points!.length : c.type === 'bars' ? c.groups!.length : c.bins!.length;
  const order = c.type === 'scatter' ? c.points!.map((_, i) => i).sort((a, b) => c.points![a]![1] - c.points![b]![1]) : null;
  const show = (i: number) => {
    at = i;
    if (c.type === 'line') {
      const r = t.rows[i]!, x = f.x(r[0] as number), g = box.querySelector('.hover')!; g.removeAttribute('hidden'); const l = g.querySelector('line')!; l.setAttribute('x1', String(x)); l.setAttribute('x2', String(x));
      g.querySelectorAll('circle').forEach((k, j) => { const v = r[j + 1]; k.toggleAttribute('hidden', v === ''); if (v !== '') { k.setAttribute('cx', String(x)); k.setAttribute('cy', String(f.y(v as number))); } });
      tip.innerHTML = `<b>${e(c.xLabel === 'Year' ? r[0] : `${c.xLabel} ${r[0]}`)}</b>` + c.series!.map((s, j) => `<span><em>${e(s.name)}</em>${r[j + 1] === '' ? 'no value' : num(r[j + 1] as number, 2)}</span>`).join(''); place(box, tip, x, f.t + 70);
    } else if (c.type === 'scatter') {
      const p = c.points![i]!, x = f.x(p[1]), y = f.y(p[2]), r = box.querySelector('.ring')!; r.removeAttribute('hidden'); r.setAttribute('cx', String(x)); r.setAttribute('cy', String(y));
      tip.innerHTML = `<b>${e(p[0])}</b><span><em>65 and over</em>${num(p[1])}%</span><span><em>Deaths per 1,000</em>${num(p[2])}</span>`; place(box, tip, x, y);
    } else {
      box.querySelectorAll('.hit').forEach((h) => h.classList.toggle('on', Number((h as SVGElement).dataset.i) === i)); const x = c.type === 'bars' ? f.l + ((w - f.l - f.r) / c.groups!.length) * (i + 0.5) : f.x((c.bins![i]![0] + c.bins![i]![1]) / 2);
      tip.innerHTML = c.type === 'bars' ? `<b>${e(c.groups![i])}</b>` + c.series!.map((s) => `<span><em>${e(s.name)}</em>${num(s.values![i]!, 2)}</span>`).join('') : `<b>${num(c.bins![i]![0], 2)} to ${num(c.bins![i]![1], 2)}</b><span><em>${e(c.yLabel)}</em>${num(c.bins![i]![2])}</span>`; place(box, tip, x, f.t + 60);
    }
  };
  const move = (ev: PointerEvent) => {
    const b = box.getBoundingClientRect(), x = ev.clientX - b.left, y = ev.clientY - b.top; let best = -1, d = Infinity;
    if (c.type === 'line') t.rows.forEach((r, i) => { const q = Math.abs(f.x(r[0] as number) - x); if (q < d) { d = q; best = i; } });
    else if (c.type === 'scatter') { c.points!.forEach((p, i) => { const q = (f.x(p[1]) - x) ** 2 + (f.y(p[2]) - y) ** 2; if (q < d) { d = q; best = i; } }); if (d > 900) best = -1; }
    else if (c.type === 'bars') best = Math.floor((x - f.l) / ((w - f.l - f.r) / c.groups!.length)); else best = c.bins!.findIndex((q) => x >= f.x(q[0]) && x < f.x(q[1]));
    if (best < 0 || best >= count) hide(); else if (best !== at) show(best);
  };
  box.addEventListener('pointermove', move); box.addEventListener('pointerdown', move); box.addEventListener('pointerleave', (ev) => { if (ev.pointerType === 'mouse') hide(); });
  box.tabIndex = 0; box.setAttribute('aria-roledescription', 'chart, use left and right arrow keys to read values'); const live = document.createElement('p'); live.className = 'sr'; live.setAttribute('role', 'status'); box.after(live);
  let pos = -1; box.addEventListener('keydown', (ev) => { const s = { ArrowRight: 1, ArrowLeft: -1 }[ev.key]; if (ev.key === 'Escape') { hide(); pos = -1; } if (!s) return; ev.preventDefault(); pos = pos < 0 ? (s > 0 ? 0 : count - 1) : Math.max(0, Math.min(count - 1, pos + s)); show(order ? order[pos]! : pos); live.textContent = tip.innerText.replace(/\n+/g, ', '); }); box.addEventListener('blur', () => { hide(); pos = -1; });
  void isOther; new ResizeObserver(render).observe(box); render();
});
document.querySelectorAll<HTMLElement>('[data-map]').forEach((fig) => {
  if (fig.dataset.ready) return; fig.dataset.ready = '1'; const box = fig.querySelector<HTMLElement>('.canvas')!, tip = box.querySelector<HTMLElement>('.tip')!; let on: Element | null = null;
  const off = () => { on?.classList.remove('on'); on = null; tip.hidden = true; };
  const mv = (ev: PointerEvent) => { const p = (ev.target as Element).closest('path[data-n]') as SVGPathElement | null; if (!p) return off(); if (p !== on) { on?.classList.remove('on'); on = p; p.classList.add('on'); p.parentNode!.append(p); tip.innerHTML = `<b>${e(p.dataset.n)}</b><span>${p.dataset.v ? `${p.dataset.v} years` : 'No value'}</span>`; } const b = box.getBoundingClientRect(); place(box, tip, ev.clientX - b.left, ev.clientY - b.top); };
  box.addEventListener('pointermove', mv); box.addEventListener('pointerdown', mv); box.addEventListener('pointerleave', (ev) => { if (ev.pointerType === 'mouse') off(); });
});
