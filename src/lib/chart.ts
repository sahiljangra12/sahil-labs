/** Draws every chart on the site as SVG text. The build uses it for the first paint, the browser reuses it at the real width. */
import { scaleLinear } from 'd3-scale';
export interface Series { name: string; points?: [number, number][]; values?: number[]; lo?: number[]; hi?: number[] }
export interface ChartData { id: string; record: string; type: 'line' | 'bars' | 'scatter' | 'histogram' | 'map'; title: string; unit: string; xLabel?: string; yLabel?: string; valueLabel?: string; series?: Series[]; groups?: string[]; points?: [string, number, number][]; mark?: string[]; bins?: [number, number, number][]; refs?: { x?: number; y?: number; label: string }[]; rows?: (string | number)[][]; columns?: string[]; coverage: string; source: string; license: string; method: string; limits: string; uncertainty: string }
const e = (s: unknown) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
export const num = (v: number, d = 1) => v.toLocaleString('en-US', { maximumFractionDigits: Math.abs(v) >= 1000 ? 0 : d });
const n1 = (v: number) => Math.round(v * 10) / 10;
export const isOther = (name: string) => name === 'All other regions';
export const H = 400;
export interface Frame { l: number; r: number; t: number; b: number; w: number; h: number; x: (v: number) => number; y: (v: number) => number }
/** On a narrow screen many bar labels cannot sit side by side, so they lean. */
export const tilted = (c: ChartData, w: number) => c.type === 'bars' && w < 560 && c.groups!.length > 5;
export function frame(c: ChartData, w: number): Frame & { yt: number[]; xt: number[] } {
  const small = w < 560, m = { l: small ? 44 : 54, r: small ? 12 : 20, t: 14, b: tilted(c, w) ? 92 : 50 };
  let xs: number[] = [], ys: number[] = [];
  if (c.type === 'line') { xs = c.series!.flatMap((s) => s.points!.map((p) => p[0])); ys = c.series!.flatMap((s) => s.points!.map((p) => p[1])); }
  if (c.type === 'scatter') { xs = c.points!.map((p) => p[1]); ys = c.points!.map((p) => p[2]); }
  if (c.type === 'bars') ys = c.series!.flatMap((s) => [...s.values!, ...(s.hi ?? [])]);
  if (c.type === 'histogram') { xs = c.bins!.flatMap((b) => [b[0], b[1]]); ys = c.bins!.map((b) => b[2]); }
  const y0 = c.type === 'scatter' ? 0 : Math.min(0, ...ys);
  const Y = scaleLinear().domain([y0, Math.max(...ys)]).nice(5).range([H - m.b, m.t]);
  const X = scaleLinear().domain(c.type === 'scatter' ? [0, Math.max(...xs) * 1.02] : [Math.min(...xs), Math.max(...xs)]).range([m.l, w - m.r]);
  return { l: m.l, r: m.r, t: m.t, b: m.b, w, h: H, x: (v) => X(v), y: (v) => Y(v), yt: Y.ticks(5), xt: xs.length ? X.ticks(small ? 4 : 8) : [] };
}
const bar = (x: number, y: number, w: number, y0: number) => { const h = Math.abs(y0 - y), r = Math.min(4, w / 2, h); return `M${n1(x)} ${n1(y0)}V${n1(y + r)}Q${n1(x)} ${n1(y)} ${n1(x + r)} ${n1(y)}H${n1(x + w - r)}Q${n1(x + w)} ${n1(y)} ${n1(x + w)} ${n1(y + r)}V${n1(y0)}Z`; };
const wrap = (s: string, n: number) => { const out: string[] = []; for (const w of s.split(' ')) { const l = out[out.length - 1]; if (l !== undefined && (l + ' ' + w).length <= n) out[out.length - 1] = l + ' ' + w; else out.push(w); } return out.slice(0, 2); };
export function draw(c: ChartData, w: number): string {
  const f = frame(c, w), base = f.y(0), out: string[] = [], year = c.xLabel === 'Year';
  for (const t of f.yt) out.push(`<line class="g${t === 0 ? ' z' : ''}" x1="${f.l}" x2="${w - f.r}" y1="${n1(f.y(t))}" y2="${n1(f.y(t))}"/><text class="t" x="${f.l - 8}" y="${n1(f.y(t) + 4)}" text-anchor="end">${num(t, 2)}</text>`);
  for (const t of f.xt) if (f.x(t) >= f.l - 1 && f.x(t) <= w - f.r + 1) out.push(`<text class="t" x="${n1(f.x(t))}" y="${H - f.b + 20}" text-anchor="middle">${year ? t : num(t, 2)}</text>`);
  if (c.xLabel && !tilted(c, w)) out.push(`<text class="a" x="${n1((f.l + w - f.r) / 2)}" y="${H - 6}" text-anchor="middle">${e(c.xLabel)}</text>`);
  const refs = (c.refs ?? []).map((r) => r.y !== undefined
    ? `<line class="ref" x1="${f.l}" x2="${w - f.r}" y1="${n1(f.y(r.y))}" y2="${n1(f.y(r.y))}"/>`
    : `<line class="ref" x1="${n1(f.x(r.x!))}" x2="${n1(f.x(r.x!))}" y1="${f.t}" y2="${H - f.b}"/>`).join('');
  if (c.type === 'line') {
    c.series!.forEach((s, i) => out.push(`<path class="l ${isOther(s.name) ? 'so' : `s${i + 1}`}" d="${s.points!.map((p, k) => `${k ? 'L' : 'M'}${n1(f.x(p[0]))} ${n1(f.y(p[1]))}`).join('')}"/>`)); out.push(refs);
    out.push(`<g class="hover" hidden><line class="cross" y1="${f.t}" y2="${H - f.b}"/>${c.series!.map((s, i) => `<circle class="${isOther(s.name) ? 'fo' : `f${i + 1}`}" r="4.5"/>`).join('')}</g>`);
  }
  if (c.type === 'bars') {
    const g = c.groups!.length, k = c.series!.length, gw = (w - f.l - f.r) / g, bw = Math.min(26, (gw * 0.72 - 2 * (k - 1)) / k), small = w < 560;
    c.groups!.forEach((name, i) => {
      const x0 = f.l + gw * i + (gw - (bw * k + 2 * (k - 1))) / 2;
      c.series!.forEach((s, j) => { const v = s.values![i]!, x = x0 + j * (bw + 2); out.push(`<path class="f${j + 1}" d="${bar(x, f.y(v), bw, base)}"/>`); if (s.lo) out.push(`<path class="w" d="M${n1(x + bw / 2)} ${n1(f.y(s.lo[i]!))}V${n1(f.y(s.hi![i]!))}"/>`); });
      if (tilted(c, w)) out.push(`<text class="t" transform="translate(${n1(f.l + gw * (i + 0.5) + 4)} ${H - f.b + 16}) rotate(-42)" text-anchor="end">${e(name)}</text>`); else { const lines = wrap(name, small ? Math.max(6, Math.floor(gw / 6.6)) : 16);
      out.push(lines.map((l, q) => `<text class="t" x="${n1(f.l + gw * (i + 0.5))}" y="${H - f.b + 18 + q * 13}" text-anchor="middle">${e(l.length > gw / 5.6 ? l.slice(0, Math.max(3, Math.floor(gw / 6.4))) + '.' : l)}</text>`).join('')); }
      out.push(`<rect class="hit" data-i="${i}" x="${n1(f.l + gw * i)}" y="${f.t}" width="${n1(gw)}" height="${H - f.b - f.t}"/>`);
    }); out.push(refs);
  }
  if (c.type === 'histogram') {
    c.bins!.forEach((b, i) => { const x = f.x(b[0]) + 1, bw = f.x(b[1]) - f.x(b[0]) - 2; if (b[2]) out.push(`<path class="f1" d="${bar(x, f.y(b[2]), bw, base)}"/>`); out.push(`<rect class="hit" data-i="${i}" x="${n1(x - 1)}" y="${f.t}" width="${n1(bw + 2)}" height="${H - f.b - f.t}"/>`); }); out.push(refs);
  }
  if (c.type === 'scatter') {
    const mk = new Set(c.mark ?? []);
    out.push(c.points!.map((p, i) => `<circle class="${mk.has(p[0]) ? 'f2 m' : 'f1 p'}" cx="${n1(f.x(p[1]))}" cy="${n1(f.y(p[2]))}" r="${mk.has(p[0]) ? 5.5 : 4}" data-i="${i}"/>`).join(''));
    out.push(c.points!.filter((p) => mk.has(p[0])).map((p) => { const right = f.x(p[1]) > w - 120; return `<text class="ml" x="${n1(f.x(p[1]) + (right ? -10 : 10))}" y="${n1(f.y(p[2]) + 4)}" text-anchor="${right ? 'end' : 'start'}">${e(p[0])}</text>`; }).join(''));
    out.push('<circle class="ring" r="8" hidden/>');
  }
  return `<svg class="plot" viewBox="0 0 ${w} ${H}" width="${w}" height="${H}" aria-hidden="true" focusable="false">${out.join('')}</svg>`;
}
/** The same numbers as rows, for the table under each chart and for the CSV file. */
export function table(c: ChartData): { head: string[]; rows: (string | number)[][] } {
  if (c.type === 'map') return { head: c.columns!, rows: c.rows! };
  if (c.type === 'scatter') return { head: ['Economy', c.xLabel!, c.yLabel!], rows: c.points! };
  if (c.type === 'histogram') return { head: ['From', 'To', c.yLabel!], rows: c.bins! };
  if (c.type === 'bars') { const iv = c.series!.some((s) => s.lo); return { head: [c.xLabel!, ...c.series!.flatMap((s) => (iv ? [s.name, `${s.name}, lower limit`, `${s.name}, upper limit`] : [s.name]))], rows: c.groups!.map((g, i) => [g, ...c.series!.flatMap((s) => (iv ? [s.values![i]!, s.lo![i]!, s.hi![i]!] : [s.values![i]!]))]) }; }
  const xs = [...new Set(c.series!.flatMap((s) => s.points!.map((p) => p[0])))].sort((a, b) => a - b), at = c.series!.map((s) => new Map(s.points!));
  return { head: [c.xLabel!, ...c.series!.map((s) => s.name)], rows: xs.map((x) => [x, ...at.map((m) => m.get(x) ?? '')]) };
}
const cell = (v: string | number) => { const s = String(v), q = typeof v === 'string' && /^[=+\-@\t\r]/.test(s) ? "'" + s : s; return /[",\n]/.test(q) ? `"${q.replace(/"/g, '""')}"` : q; };
export const csv = (c: ChartData) => { const t = table(c); return [`# ${c.title}. ${c.coverage}`, `# Unit: ${c.unit}`, `# Source: ${c.source}. License: ${c.license}`, t.head.map(cell).join(','), ...t.rows.map((r) => r.map(cell).join(','))].join('\n') + '\n'; };
