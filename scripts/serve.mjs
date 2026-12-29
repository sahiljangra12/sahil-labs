// Serves dist the way GitHub Pages does: under /sahil-labs/, with directory pages, redirects to a trailing slash and 404.html.
import { createServer } from 'node:http'; import { createReadStream, existsSync, statSync } from 'node:fs'; import { extname, join, normalize } from 'node:path'; import { createGzip } from 'node:zlib';
const root = new URL('../dist/', import.meta.url).pathname, base = '/sahil-labs', port = Number(process.env.PORT || 4321);
const T = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2', '.xml': 'application/xml', '.txt': 'text/plain; charset=utf-8', '.csv': 'text/csv', '.ics': 'text/calendar', '.webmanifest': 'application/manifest+json' };
createServer((q, r) => {
  const p = decodeURIComponent(new URL(q.url, 'http://x').pathname); const send = (f, code = 200) => { const e = extname(f), zip = /html|css|js|json|svg|xml|txt|csv/.test(e) && /gzip/.test(q.headers['accept-encoding'] || ''); r.writeHead(code, { 'Content-Type': T[e] || 'application/octet-stream', 'Cache-Control': 'max-age=600', ...(zip ? { 'Content-Encoding': 'gzip' } : {}) }); const s = createReadStream(f); zip ? s.pipe(createGzip()).pipe(r) : s.pipe(r); };
  if (p === '/' || p === base) { r.writeHead(301, { Location: base + '/' }); return r.end(); }
  if (!p.startsWith(base + '/')) { r.writeHead(404); return r.end('Not found'); }
  const f = normalize(join(root, p.slice(base.length))); if (!f.startsWith(root)) { r.writeHead(400); return r.end(); }
  if (existsSync(f) && statSync(f).isDirectory()) { if (!p.endsWith('/')) { r.writeHead(301, { Location: p + '/' }); return r.end(); } if (existsSync(join(f, 'index.html'))) return send(join(f, 'index.html')); }
  else if (existsSync(f)) return send(f);
  send(join(root, '404.html'), 404);
}).listen(port, () => console.log(`http://localhost:${port}${base}/`));
