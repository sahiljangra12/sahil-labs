import { describe, expect, it } from 'vitest';
import { correct, near, search, searchLoose, highlight } from '../../src/scripts/search-core';
import { entries } from '../../src/lib/index-entries';
import { charts, claimsFor, discoveries, divisions, evidence, nb, publications, research, media } from '../../src/lib/data';
import { csv, draw, frame, table } from '../../src/lib/chart';
import { bibtex, plain, ris } from '../../src/lib/cite';
import { ics } from '../../src/lib/ics';
import { files } from '../../src/lib/api';
import { routes } from '../../src/lib/routes';
import fam from '../../kit/family.json';

describe('search', () => {
  const top = (q: string) => search(entries, q)[0]?.e;
  it('finds labs, studies, authors and topics', () => { expect(top('StrataDynamo')!.k).toBe('Lab'); expect(top('AO-2026-001')!.t).toContain('electricity'); expect(top('Spiegelhalter')!.k).toBe('External study'); expect(top('penguins')!.k).toBe('Dataset'); });
  it('forgives one slip in a longer word', () => { expect(top('elecricity')!.t).toContain('electricity'); expect(top('asnakhorbit')!.t).toBe('AsankhOrbit'); expect(search(entries, 'xqzvw')).toHaveLength(0); });
  it('needs every word and respects the filter', () => { expect(search(entries, 'baltimore penguins')).toHaveLength(0); expect(search(entries, 'heat', 'Dataset').every((h) => h.e.k === 'Dataset')).toBe(true); });
  it('measures one edit', () => { for (const [a, b] of [['heat', 'heta'], ['heat', 'hea'], ['heat', 'heats'], ['heat', 'hoat']]) expect(near(a!, b!)).toBe(true); expect(near('heat', 'cold')).toBe(false); });
  it('never lets text become markup', () => { expect(highlight('<img src=x onerror=1> heat', 'heat')).toBe('&lt;img src=x onerror=1&gt; <mark>heat</mark>'); });
  it('indexes public records only', () => { expect(entries.every((e) => e.u.startsWith('/') || e.u.startsWith('https://sahillab.com/'))).toBe(true); });
});
describe('charts', () => {
  const all = Object.values(charts).map((c) => c!);
  it('carry source, limits, method, uncertainty and units', () => { expect(all).toHaveLength(9); for (const c of all) for (const k of ['source', 'limits', 'method', 'uncertainty', 'unit', 'coverage', 'license'] as const) expect(c[k].length, `${c.id} ${k}`).toBeGreaterThan(3); });
  it('put every mark inside the frame at every width', () => { for (const c of all.filter((x) => x.type !== 'map')) for (const w of [280, 330, 500, 760, 1200]) { const s = draw(c, w); expect(s).not.toMatch(/NaN|undefined|Infinity/); const f = frame(c, w); for (const m of s.matchAll(/c([xy])="(-?[\d.]+)"/g)) { const v = Number(m[2]); expect(v).toBeGreaterThanOrEqual(m[1] === 'x' ? f.l - 1 : 0); expect(v).toBeLessThanOrEqual(m[1] === 'x' ? w : f.h); } } });
  it('start bars at zero', () => { for (const c of all.filter((x) => x.type === 'bars' || x.type === 'histogram')) expect(frame(c, 700).yt[0]).toBe(0); });
  it('give the same numbers as a table and as CSV', () => { for (const c of all) { const t = table(c); expect(csv(c).trim().split('\n').length).toBe(t.rows.length + 4); expect(t.rows.every((r) => r.length === t.head.length)).toBe(true); } });
  it('neutralise spreadsheet formulas', () => { const c = { ...all.find((x) => x.type === 'scatter')!, points: [['=1+1', 1, 2]] as [string, number, number][] }; expect(csv(c)).toContain("'=1+1,1,2"); });
});
describe('citations', () => {
  it('never dress a study up as peer reviewed', () => { for (const p of publications) { const t = plain(p) + bibtex(p) + ris(p); if (!p.software) { expect(plain(p)).toContain('Not peer reviewed'); expect(bibtex(p)).toContain('@techreport'); expect(ris(p)).toContain('TY  - RPRT'); } expect(t).not.toMatch(/\bdoi\b/i); expect(t).not.toMatch(/undefined|null|\?\./); } });
  it('balance their braces', () => { for (const p of publications) { const b = bibtex(p); expect(b.split('{').length).toBe(b.split('}').length); } });
});
describe('records', () => {
  it('keep outside work apart from ours', () => { expect(discoveries.every((d) => (d as unknown as { origin: string }).origin === 'External')).toBe(true); expect(research.every((r) => !r.peerReviewed && r.doi === null)).toBe(true); });
  it('have a passed claim for every study', () => { for (const r of research) expect(claimsFor(r.id).length, r.id).toBeGreaterThan(0); expect(evidence.claims.every((c) => c.passed)).toBe(true); });
  it('print the same numbers in the text and in the claims', () => { const num = (s: string) => (s.replace(/−/g, '-').match(/\d[\d,]*\.?\d*/g) ?? []).map((x) => Number(x.replace(/,/g, ''))); for (const r of research) { const known = new Set(claimsFor(r.id).flatMap((c) => [...num(c.text), Math.abs(c.stated), Number(c.computed.toFixed(2))]).concat([5, 1990, 2000, 2010, 2024, 7, 10, 1, 95, 14, 6, 400])); for (const n of num(r.finding)) expect(known.has(n), `${r.id}: ${n} in “${r.finding}”`).toBe(true); } });
  it('route every record', () => { expect(new Set(routes).size).toBe(routes.length); expect(routes.length).toBe(20 + 8 + research.length + discoveries.length + 9 + publications.length + 17 + 10 + 11 + media.length); });
  it('holds words together', () => { expect(nb('p-values rose 1.5 °C')).toBe('p-\u2060values rose 1.5\u00a0°C'); });
});
describe('calendar file', () => {
  const t = ics([{ id: 'a', title: 'A, b; c', date: '2027-02-01', precision: 'month', url: 'https://x.y/', description: 'é'.repeat(80), status: 'Planned' }, { id: 'b', title: 'B', date: '2026-12-31', precision: 'day', url: 'https://x.y/', description: 'd', status: 'Released' }]);
  it('follows RFC 5545', () => { expect(t.split('\r\n').every((l) => new TextEncoder().encode(l).length <= 75)).toBe(true); expect(t).toContain('SUMMARY:A\\, b\\; c'); expect(t).toContain('DTSTART;VALUE=DATE:20270201\r\nDTEND;VALUE=DATE:20270301'); expect(t).toContain('DTEND;VALUE=DATE:20270101'); expect(t).toContain('STATUS:TENTATIVE'); });
});
describe('public files', () => {
  it('are complete and serialisable', () => { expect(Object.keys(files).sort()).toEqual(['datasets', 'divisions', 'latest', 'public-status', 'publications', 'research']); expect((files.divisions as { count: number }).count).toBe(divisions.length); expect(JSON.stringify(files)).not.toMatch(/"approved"/); });
});
describe('logo', () => {
  const own = fam['sahil-labs'];
  it('is the Sahil Lab logo with one more letter: five, four, the arc and the star', () => { expect(own.parts).toHaveLength(11); for (const d of own.parts) expect(d).toMatch(/^M[-\d. MLQCZ]+Z$/); });
  it('uses the first letter of SAHIL, made smaller, as the last letter of LABS', () => { const cmd = (d: string) => d.replace(/[^MLQCZ]/g, ''); expect(cmd(own.parts[8]!)).toBe(cmd(own.parts[0]!)); });
  it('exists for every lab', () => { expect(Object.keys(fam).sort()).toEqual(['sahil-labs', ...divisions.map((d) => d.id)].sort()); });
});
describe('whole-site search', () => { const E = [{ t: 'Linear regression', k: 'Page', u: 'a/', d: '', g: '' }, { t: 'Baltimore clinics', k: 'Page', u: 'b/', d: '', g: '' }]; it('puts one slip right and leaves known words alone', () => { const V = new Set(['regression', 'linear']); expect(correct('regresion', V)).toBe('regression'); expect(correct('linear', V)).toBeNull(); expect(correct('zzqqxx', V)).toBeNull(); }); it('falls back to the closest pages', () => { const r = searchLoose(E, 'baltimore heat'); expect(r.partial).toBe(true); expect(r.hits[0]!.e.u).toBe('b/'); }); });
