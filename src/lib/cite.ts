import type { Pub } from './data';
const year = (p: Pub) => p.date.slice(0, 4);
const M = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];
const esc = (s: string) => s.replace(/([&%$#_{}])/g, '\\$1');
/** Plain citation. A web study is never dressed up as a journal article. */
export const plain = (p: Pub) => `${p.authors.join(', ')} (${year(p)}). ${p.title.replace(/[.]$/, '')}${/[?!]$/.test(p.title) ? '' : '.'} ${p.type}${p.software ? `, version ${p.version}` : ` ${p.id}, version ${p.version}`}. Sahil Labs.${p.software ? '' : ' Not peer reviewed.'} ${p.url}`;
export const bibtex = (p: Pub) => `@${p.software ? 'software' : 'techreport'}{${p.id},\n  title = {${esc(p.title)}},\n  author = {${p.authors.map((a) => `{${esc(a)}}`).join(' and ')}},\n${p.software ? '  publisher' : '  institution'} = {Sahil Labs},\n${p.software ? `  version = {${esc(p.version)}},\n` : `  type = {${p.type}, not peer reviewed},\n  number = {${p.id}},\n`}  year = {${year(p)}},\n  month = ${M[Number(p.date.slice(5, 7)) - 1]},\n  url = {${p.url}}\n}\n`;
export const ris = (p: Pub) => [`TY  - ${p.software ? 'COMP' : 'RPRT'}`, `TI  - ${p.title}`, ...p.authors.map((a) => `AU  - ${a}`), `PY  - ${year(p)}`, `DA  - ${p.date.replace(/-/g, '/')}`, 'PB  - Sahil Labs', ...(p.software ? [`ET  - ${p.version}`] : [`M3  - ${p.type}, not peer reviewed`, `SN  - ${p.id}`]), `UR  - ${p.url}`, 'ER  - ', ''].join('\r\n');
