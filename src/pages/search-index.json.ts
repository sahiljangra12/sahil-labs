import { entries } from '../lib/index-entries';
export const GET = () => new Response(JSON.stringify(entries), { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
