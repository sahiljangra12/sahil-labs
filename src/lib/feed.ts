import { abs, media, research, slug } from './data';
export const x = (s: string) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;' })[c]!);
export const items = [...research.map((r) => ({ t: r.title, u: abs(`/research/${slug(r.id)}/`), d: r.finding, date: r.date, by: r.authors.join(', ') })), ...media.map((m) => ({ t: m.title, u: abs(`/films/${m.id}/`), d: m.description, date: m.date, by: 'NaadForge' }))].sort((a, b) => b.date.localeCompare(a.date)).slice(0, 40);
