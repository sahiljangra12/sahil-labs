import { highlight, search, type Entry } from './search-core';
const $ = <T extends Element>(s: string, r: ParentNode = document) => r.querySelector<T>(s);
const root = document.documentElement, base = document.body.dataset.base!;

// Appearance
const tb = $<HTMLButtonElement>('[data-theme-toggle]')!;
const label = () => { const l = root.dataset.theme === 'light'; tb.setAttribute('aria-label', `Switch to ${l ? 'dark' : 'light'} appearance`); $<HTMLMetaElement>('meta[name=theme-color]')!.content = l ? '#F8FAFC' : '#05070A'; };
label(); tb.addEventListener('click', () => { root.dataset.theme = root.dataset.theme === 'light' ? 'dark' : 'light'; try { localStorage.setItem('sl-theme', root.dataset.theme); } catch { /* private mode */ } label(); dispatchEvent(new Event('sl-theme')); });

// Menus: close on Escape, on a click outside and when focus moves on
const menus = [...document.querySelectorAll<HTMLDetailsElement>('.nav details')];
document.addEventListener('click', (e) => menus.forEach((m) => { if (!m.contains(e.target as Node)) m.open = false; }));
menus.forEach((m) => {
  m.addEventListener('keydown', (e) => {
    const links = [...m.querySelectorAll<HTMLAnchorElement>('.menu a')], i = links.indexOf(document.activeElement as HTMLAnchorElement);
    if (e.key === 'Escape' && m.open) { m.open = false; m.querySelector('summary')!.focus(); }
    if (e.key === 'ArrowDown') { e.preventDefault(); m.open = true; (links[i + 1] ?? links[0])!.focus(); }
    if (e.key === 'ArrowUp' && m.open) { e.preventDefault(); (links[i - 1] ?? links[links.length - 1])!.focus(); }
  });
  m.addEventListener('focusout', (e) => { if (e.relatedTarget && !m.contains(e.relatedTarget as Node)) m.open = false; });
});
const drawer = $<HTMLDialogElement>('#drawer')!;
$('[data-drawer]')!.addEventListener('click', () => { drawer.showModal(); document.body.style.overflow = 'hidden'; });
drawer.addEventListener('close', () => { document.body.style.overflow = ''; });
document.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', () => b.closest('dialog')!.close()));
matchMedia('(min-width: 1024px)').addEventListener('change', (e) => { if (e.matches && drawer.open) drawer.close(); });

// Search box
const dlg = $<HTMLDialogElement>('#find')!, inp = $<HTMLInputElement>('#find-q')!, box = $<HTMLElement>('#find-hits')!, say = $<HTMLElement>('#find-n')!;
let idx: Entry[] | null = null, sel = -1;
export const loadIndex = async () => (idx ??= (await (await fetch(`${base}search-index.json`)).json()) as Entry[]);
const links = () => [...box.querySelectorAll<HTMLAnchorElement>('a')];
const pick = (n: number) => { const l = links(); sel = l.length ? (n + l.length) % l.length : -1; l.forEach((a, i) => a.setAttribute('aria-selected', String(i === sel))); if (sel >= 0) { inp.setAttribute('aria-activedescendant', l[sel]!.id); l[sel]!.scrollIntoView({ block: 'nearest' }); } else inp.removeAttribute('aria-activedescendant'); };
async function show() {
  const q = inp.value.trim(); let all: Entry[];
  try { all = await loadIndex(); } catch { box.innerHTML = '<p style="padding:14px">The search index could not be loaded. Check your connection and try again.</p>'; return; }
  if (q !== inp.value.trim()) return;
  const hits = q ? search(all, q).slice(0, 8) : all.filter((e) => e.k === 'Lab').map((e) => ({ e, s: 0 }));
  box.innerHTML = hits.length ? hits.map(({ e }, i) => `<a role="option" id="fh${i}" aria-selected="false" tabindex="-1" href="${e.u}"><b>${highlight(e.t, q)}</b><small>${highlight(e.k + (e.l && e.k !== 'Lab' ? ', ' + e.l : ''), '')}</small></a>`).join('') + (q ? `<a role="option" id="fhall" aria-selected="false" tabindex="-1" href="${base}search/?q=${encodeURIComponent(q)}"><b>See all results</b></a>` : '') : `<p style="padding:14px">Nothing matches “${highlight(q, '')}”. Try a topic such as heat, forecasting or t-test.</p>`;
  inp.setAttribute('aria-expanded', String(hits.length > 0)); say.textContent = q ? `${hits.length ? hits.length + ' suggestions' : 'No results'}` : ''; sel = -1; inp.removeAttribute('aria-activedescendant');
}
const open = () => { if (drawer.open) drawer.close(); if (!dlg.open) dlg.showModal(); inp.select(); void show(); };
document.querySelectorAll('[data-find]').forEach((a) => a.addEventListener('click', (e) => { if ((e as MouseEvent).metaKey || (e as MouseEvent).ctrlKey) return; e.preventDefault(); open(); }));
addEventListener('keydown', (e) => { const t = e.target as HTMLElement, typing = t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName); if ((e.key === '/' && !typing && !e.metaKey && !e.ctrlKey) || (e.key.toLowerCase() === 'k' && (e.metaKey || e.ctrlKey))) { e.preventDefault(); open(); } });
inp.addEventListener('input', () => void show());
inp.addEventListener('keydown', (e) => { if (e.key === 'ArrowDown') { e.preventDefault(); pick(sel + 1); } if (e.key === 'ArrowUp') { e.preventDefault(); pick(sel - 1); } if (e.key === 'Enter' && sel >= 0) { e.preventDefault(); links()[sel]!.click(); } });
dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
