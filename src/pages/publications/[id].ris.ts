import type { APIRoute } from 'astro'; import { publications, slug, type Pub } from '../../lib/data'; import { ris } from '../../lib/cite';
export const getStaticPaths = () => publications.map((p) => ({ params: { id: slug(p.id) }, props: { p } }));
export const GET: APIRoute = ({ props }) => new Response(ris((props as { p: Pub }).p), { headers: { 'Content-Type': 'application/x-research-info-systems; charset=utf-8' } });
