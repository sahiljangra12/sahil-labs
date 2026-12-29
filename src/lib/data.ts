/** Reads the content registry at build time. Only records marked approved ever reach a page. */
export type Status = 'Operational' | 'Public preview' | 'In development' | 'Temporarily unavailable' | 'Planned' | 'Private' | 'Unverified';
interface Base { id: string; title: string; approved: boolean }
interface Named { id: string; approved: boolean }
export interface Division extends Named { order: number; name: string; category: string; tagline: string; summary: string; mission: string; role: string; areas: string[]; capabilities: string[]; related: string[]; accent: { dark: string; light: string }; url: string; repository: string; links: { label: string; url: string }[]; status: Status; founded: string }
export interface Research extends Base { division: string; authors: string[]; question: string; abstract: string; finding: string; method: string; limitations: string[]; domain: string; topics: string[]; type: string; origin: string; peerReviewed: boolean; status: string; reproducibility: string; date: string; version: string; doi: string | null; dataSource: string; dataUrl: string; codeUrl: string; resultsUrl: string; url: string; license: string; chart?: string; pdf?: string }
export interface Discovery extends Base { authors: string[]; moreAuthors: number; institution: string; publisher: string; date: string; domain: string; evidence: string; doi: string; url: string; pmid: string | null; openAccess: string | null; question: string; summary: string; limitations: string[]; access: string; relatedResearch: string[]; coverage: string | null; checked: string }
export interface Dataset extends Base { division: string; description: string; source: string; sourceUrl: string; coverage: string; format: string; license: string; url: string; downloadUrl: string | null; updated: string; updatePolicy: string; version: string; relatedResearch: string[]; kind: string; caution: string | null }
export interface Software extends Base { division: string; description: string; license: string; version: string; language: string; url: string; repository: string; reproduce: string[]; citation: boolean | null; maker: string; updated: string }
export interface Education extends Base { division: string; kind: string; description: string; url: string; level: string; updated: string }
export interface Media extends Base { division: string; kind: string; description: string; url: string; seconds: number | null; poster: string | null; sources: string[]; topic: string; captions: boolean; date: string; license: string }
export interface Dashboard extends Base { division: string; description: string; url: string; source: string; updatePolicy: string; maker: string; checked: string }
export interface CalEvent { id: string; title: string; division: string; category: string; date: string; precision: 'day' | 'month'; status: string; url: string; description: string }
export interface Claim { id: string; record: string; text: string; kind: 'recomputed' | 'consistency'; computed: number; stated: number; tolerance: number; unit: string; source: string; passed: boolean }

const pick = <T extends { approved?: boolean }>(m: Record<string, unknown>) => Object.values(m).map((x) => (x as { default: T }).default ?? (x as T)).filter((x) => x.approved);
const byDate = <T extends { date: string; id: string }>(a: T, b: T) => b.date.localeCompare(a.date) || a.id.localeCompare(b.id);
export const divisions = pick<Division>(import.meta.glob('../../content/divisions/*.json', { eager: true })).sort((a, b) => a.order - b.order);
const rank = ['SD-001', 'AO-2026-001', 'VP-2026-002', 'TI-2026-001', 'SD-002', 'TD-2026-01', 'VP-2026-004', 'SD-003', 'AO-2026-002', 'VP-2026-003', 'TD-2026-03', 'AO-2026-003', 'TI-2026-002', 'PG-2026-EV1', 'VP-2026-005', 'VP-2026-001', 'TD-2026-02', 'TI-2026-003'];
/** Newest first. On the same day, an editorial order that mixes the labs. */
export const research = pick<Research>(import.meta.glob('../../content/research/*.json', { eager: true })).sort((a, b) => b.date.localeCompare(a.date) || (rank.indexOf(a.id) + 99) % 99 - (rank.indexOf(b.id) + 99) % 99);
export const discoveries = pick<Discovery>(import.meta.glob('../../content/discoveries/*.json', { eager: true })).sort(byDate);
export const datasets = pick<Dataset>(import.meta.glob('../../content/datasets/*.json', { eager: true })).sort((a, b) => a.title.localeCompare(b.title));
export const software = pick<Software>(import.meta.glob('../../content/software/*.json', { eager: true })).sort((a, b) => a.title.localeCompare(b.title));
export const education = pick<Education>(import.meta.glob('../../content/education/*.json', { eager: true }));
const mo = ['Film', 'Short film', 'Interactive visual', 'Story'];
export const media = pick<Media>(import.meta.glob('../../content/media/*.json', { eager: true })).sort((a, b) => mo.indexOf(a.kind) - mo.indexOf(b.kind) || a.title.localeCompare(b.title));
export const dashboards = pick<Dashboard>(import.meta.glob('../../content/dashboards/*.json', { eager: true })).sort((a, b) => Number(a.maker.includes('independent')) - Number(b.maker.includes('independent')) || a.title.localeCompare(b.title));
import cal from '../../content/calendar/events.json';
import ev from '../../data/approved/evidence.json';
import st from '../../data/snapshots/divisions.json';
import corr from '../../content/corrections.json';
export const calendar = cal as { timezone: string; checked: string; note: string; events: CalEvent[] };
export const evidence = ev as { verified: string; note: string; claims: Claim[] };
export const corrections = corr as { note: string; entries: { date: string; page: string; url: string; what: string; why: string }[] };
/** Result of the last availability check. A lab that did not answer keeps its page here, without a visit button. */
export const live = st as { checked: string; divisions: Record<string, { status: Status; url: string; checked: string; note?: string }> };
export const charts = Object.fromEntries(Object.values(import.meta.glob('../../data/approved/charts/*.json', { eager: true })).map((x) => { const c = (x as { default: import('./chart').ChartData }).default; return [c.id, c]; }));

export const division = (id: string) => divisions.find((d) => d.id === id)!;
export const statusOf = (id: string): Status => live.divisions[id]?.status ?? 'Unverified';
export const isUp = (id: string) => ['Operational', 'Public preview'].includes(statusOf(id));
export const claimsFor = (id: string) => evidence.claims.filter((c) => c.record === id);
/** Keeps p-value, t-test and a number with its unit on one line. For display only, never for citations. */
export const nb = (s: string) => s.replace(/\b([pt])-(?=value|test)/g, '$1-\u2060').replace(/ (°C|million|percent)/g, '\u00a0$1').replace(/(\d)–(?=\d)/g, '$1–\u2060');
export const slug = (id: string) => id.toLowerCase();
const B = import.meta.env.BASE_URL.replace(/\/$/, '');
export const u = (p = '/') => B + (p.startsWith('/') ? p : '/' + p);
export const abs = (p = '/') => new URL(u(p), import.meta.env.SITE).href;
export const day = (d: string) => { const [y, m, n] = d.split('-').map(Number); return new Intl.DateTimeFormat('en-US', { timeZone: 'UTC', year: 'numeric', month: 'long', ...(n ? { day: 'numeric' } : {}) } as const).format(Date.UTC(y!, (m || 1) - 1, n || 1)); };
export const mins = (s: number) => (s < 60 ? `${s} seconds` : `${Math.floor(s / 60)} min ${s % 60 ? `${s % 60} s` : ''}`.trim());

/** Everything that can be cited: studies, reports and released software. */
export interface Pub { id: string; title: string; authors: string[]; date: string; type: string; division: string; url: string; status: string; version: string; doi: string | null; abstract: string; pdf?: string; code?: string; data?: string; research?: Research; software?: Software }
export const publications: Pub[] = [
  ...research.map((r): Pub => ({ id: r.id, title: r.title, authors: r.authors, date: r.date, type: r.type === 'Original research' ? 'Research brief' : r.type, division: r.division, url: r.url, status: r.status, version: r.version, doi: r.doi, abstract: r.abstract, pdf: r.pdf, code: r.codeUrl, data: r.dataUrl, research: r })),
  ...software.filter((s) => s.citation).map((s): Pub => ({ id: s.id, title: s.title, authors: ['Sahil Lab'], date: s.updated, type: 'Software release', division: s.division, url: s.url, status: 'Released software. Not a peer-reviewed publication', version: s.version, doi: null, abstract: s.description, code: s.repository, software: s })),
].sort((a, b) => ['Working paper', 'Technical report', 'Replication study', 'Research brief', 'Software release'].indexOf(a.type) - ['Working paper', 'Technical report', 'Replication study', 'Research brief', 'Software release'].indexOf(b.type) || a.id.localeCompare(b.id));
