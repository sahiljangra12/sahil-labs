import { charts, dashboards, datasets, discoveries, division, divisions, education, media, publications, research, slug, software, u } from './data';
import type { Entry } from '../scripts/search-core';
const L = (id: string) => division(id).name;
/** The whole search index. It is built from approved records only, so nothing private can be found. */
export const entries: Entry[] = [
  ...divisions.map((d) => ({ t: d.name, k: 'Lab', u: u(`/labs/${d.id}/`), d: d.summary, g: [d.category, ...d.areas].join(', '), l: d.name })),
  ...research.map((r) => ({ t: r.title, k: 'Research', u: u(`/research/${slug(r.id)}/`), d: r.finding, g: [r.id, r.domain, ...r.topics].join(', '), l: L(r.division), a: r.authors.join(', ') })),
  ...discoveries.map((d) => ({ t: d.title, k: 'External study', u: u(`/discoveries/${d.id}/`), d: d.summary, g: [d.domain, d.publisher].join(', '), a: d.authors.join(', ') })),
  ...publications.filter((p) => p.type !== 'Research brief' && !p.software).map((p) => ({ t: p.title, k: 'Publication', u: u(`/publications/${slug(p.id)}/`), d: `${p.type}. Citation, BibTeX, RIS and files.`, g: [p.id, p.type, ...(p.research?.topics ?? [])].join(', '), l: L(p.division), a: p.authors.join(', ') })),
  ...datasets.map((d) => ({ t: d.title, k: 'Dataset', u: u(`/datasets/${d.id}/`), d: d.description, g: [d.source, d.coverage].join(', '), l: L(d.division) })),
  ...software.map((s) => ({ t: s.title, k: 'Software', u: u(`/software/${s.id}/`), d: s.description, g: s.language, l: L(s.division) })),
  ...Object.values(charts).map((c) => ({ t: c!.title, k: 'Chart', u: u(`/intelligence/${c!.id}/`), d: `${c!.coverage}.`, g: [c!.source, c!.record].join(', ') })),
  ...dashboards.map((d) => ({ t: d.title, k: 'Dashboard', u: d.url, d: d.description, g: d.source, l: L(d.division) })),
  ...education.map((e) => ({ t: e.title, k: 'Learning', u: u(`/learn/${e.id}/`), d: e.description, g: [e.kind, e.level].join(', '), l: L(e.division) })),
  ...media.map((m) => ({ t: m.title, k: 'Film or visual', u: u(`/films/${m.id}/`), d: m.description, g: [m.kind, m.topic, ...m.sources].join(', '), l: 'NaadForge' })),
  ...([['About Sahil Labs', '/about/', 'Why Sahil Labs exists and how it works.'], ['Founder', '/founder/', 'Sahil, founder of Sahil Labs.'], ['Methodology', '/methodology/', 'How results are checked before they appear.'], ['Scientific integrity', '/scientific-integrity/', 'Commitments and status labels.'], ['Corrections', '/corrections/', 'Corrections log and how to report an error.'], ['Research calendar', '/calendar/', 'Released work and plans for 2027.'], ['Contact', '/contact/', 'Email and issue tracker.'], ['Privacy', '/privacy/', 'No tracking, no cookies.'], ['Accessibility', '/accessibility/', 'Keyboard, contrast, motion and known gaps.']] as const).map(([t, p, d]) => ({ t, k: 'Page', u: u(p), d, g: '' })),
];
