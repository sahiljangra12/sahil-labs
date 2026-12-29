import type { APIRoute } from 'astro'; import { publications, slug, type Pub } from '../../lib/data'; import { bibtex } from '../../lib/cite';
export const getStaticPaths = () => publications.map((p) => ({ params: { id: slug(p.id) }, props: { p } }));
export const GET: APIRoute = ({ props }) => new Response(bibtex((props as { p: Pub }).p), { headers: { 'Content-Type': 'application/x-bibtex; charset=utf-8' } });
