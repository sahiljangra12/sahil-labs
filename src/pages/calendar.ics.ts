import { calendar } from '../lib/data'; import { ics } from '../lib/ics';
export const GET = () => new Response(ics(calendar.events), { headers: { 'Content-Type': 'text/calendar; charset=utf-8' } });
