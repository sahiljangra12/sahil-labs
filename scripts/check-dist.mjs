// Runs after every build. Tightens the security policy of each page, then refuses to finish if the site leaks, breaks or points anywhere it should not.
import { createHash } from 'node:crypto'; import { existsSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs'; import { join, relative } from 'node:path';
const root = new URL('../dist/', import.meta.url).pathname, base = '/sahil-labs/', bad = []; const walk = (d) => readdirSync(d).flatMap((n) => { const p = join(d, n); return statSync(p).isDirectory() ? walk(p) : [p]; }); const files = walk(root), html = files.filter((f) => f.endsWith('.html'));
for (const f of html) { // inline scripts are allowed by their exact hash, never in general
  let t = readFileSync(f, 'utf8'); const h = [...t.matchAll(/<script(?![^>]*\ssrc=)([^>]*)>([\s\S]*?)<\/script>/g)].filter((m) => !/application\/(ld\+)?json/.test(m[1])).map((m) => `'sha256-${createHash('sha256').update(m[2]).digest('base64')}'`);
  t = t.replace("script-src 'self' 'unsafe-inline'", `script-src 'self' ${[...new Set(h)].join(' ')}`.trim()); writeFileSync(f, t);
}
if (files.some((f) => /(^|\/)CNAME$/.test(f))) bad.push('dist contains a CNAME file');
const priv = [/\bgh[pousr]_[A-Za-z0-9]{30,}/, /github_pat_/, /AKIA[0-9A-Z]{16}/, /-----BEGIN [A-Z ]*PRIVATE KEY/];
// Names that must never appear in public. Only their hashes are kept here.
const secret = new Set(['67b7b26de9f67946d808', 'ee8b0b1a6855e94df364', '136cef8c61f823c6cfc7', '55355b9a186fdf74911d', 'c5e812d4ee3ef2b34820', 'afd25bd7e0ae14ffb800', '752842ab06ecb3b88048']); const h20 = (w) => createHash('sha256').update(w).digest('hex').slice(0, 20), seen = new Map();
const names = (t) => { const w = t.toLowerCase().match(/[a-z][a-z0-9]*(?:-[a-z0-9]+)*/g) || [], all = new Set(w); w.forEach((x, i) => { if (w[i + 1]) all.add(x + '-' + w[i + 1]); }); for (const x of all) { if (!seen.has(x)) seen.set(x, secret.has(h20(x))); if (seen.get(x)) return true; } return false; };
const ids = new Map(), text = files.filter((f) => /\.(html|json|xml|txt|csv|ics|js|webmanifest|bib|ris)$/.test(f)); for (const f of text) { const t = readFileSync(f, 'utf8'); for (const p of priv) if (p.test(t)) bad.push(`${relative(root, f)} contains ${p}`); if (names(t)) bad.push(`${relative(root, f)} contains a private name`); if (/lorem ipsum|TODO|undefined<|NaN<|\[object Object\]/i.test(t) && f.endsWith('.html')) bad.push(`${relative(root, f)} has unfinished text`); }
const idsOf = (f) => { if (!ids.has(f)) ids.set(f, new Set([...readFileSync(f, 'utf8').matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]))); return ids.get(f); };
const titles = new Map(); for (const f of html) {
  const t = readFileSync(f, 'utf8'), n = relative(root, f), ti = t.match(/<title>([^<]*)/)[1]; if (titles.has(ti)) bad.push(`same title on ${n} and ${titles.get(ti)}`); titles.set(ti, n); if (!/<meta name="description" content="[^"]{20,}/.test(t)) bad.push(`${n} has no description`); if ((t.match(/<h1[\s>]/g) || []).length !== 1) bad.push(`${n} needs exactly one h1`); if (/unsafe-inline/.test(t.match(/script-src[^;]*/)[0])) bad.push(`${n} allows any inline script`);
  for (const [, u] of t.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
    if (/^(mailto:|data:)/.test(u)) continue; if (u.startsWith('#')) { if (!idsOf(f).has(u.slice(1))) bad.push(`${n}: no target for ${u}`); continue; }
    if (/^https:\/\//.test(u)) continue; if (!u.startsWith(base)) { bad.push(`${n}: ${u} leaves the site path`); continue; }
    const [p, h] = u.slice(base.length).split('#'), q = decodeURIComponent(p.split('?')[0]), g = join(root, q === '' || q.endsWith('/') ? q + 'index.html' : q); if (!existsSync(g)) bad.push(`${n}: ${u} does not exist`); else if (h && g.endsWith('.html') && !idsOf(g).has(h)) bad.push(`${n}: ${u} has no such section`);
  }
}
const mb = files.reduce((a, f) => a + statSync(f).size, 0) / 1e6; if (mb > 40) bad.push(`site is ${mb.toFixed(1)} MB`);
if (bad.length) { console.error([...new Set(bad)].slice(0, 60).join('\n')); process.exit(1); } console.log(`${html.length} pages, ${files.length} files, ${mb.toFixed(1)} MB: links, titles, privacy and security policy checked`);
