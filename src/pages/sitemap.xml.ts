import { abs } from '../lib/data'; import { routes } from '../lib/routes';
export const GET = () => new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${routes.map((r) => `<url><loc>${abs(r)}</loc></url>`).join('')}</urlset>\n`, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
