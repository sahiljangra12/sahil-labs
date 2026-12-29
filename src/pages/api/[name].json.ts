import type { APIRoute } from 'astro'; import { files } from '../../lib/api';
export const getStaticPaths = () => Object.keys(files).map((name) => ({ params: { name } }));
export const GET: APIRoute = ({ params }) => new Response(JSON.stringify(files[params.name!], null, 1) + '\n', { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
