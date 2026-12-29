import type { APIRoute } from 'astro'; import { charts } from '../../lib/data'; import { csv, type ChartData } from '../../lib/chart';
export const getStaticPaths = () => Object.values(charts).map((c) => ({ params: { id: c!.id }, props: { c } }));
export const GET: APIRoute = ({ props }) => new Response(csv((props as { c: ChartData }).c), { headers: { 'Content-Type': 'text/csv; charset=utf-8' } });
