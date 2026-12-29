import { geoNaturalEarth1, geoPath } from 'd3-geo';
import { feature } from 'topojson-client';
import type { Topology, GeometryCollection } from 'topojson-specification';
import iso from 'i18n-iso-countries';
import world from 'world-atlas/countries-110m.json';
import type { ChartData } from './chart';
export function mapPaths(c: ChartData) {
  const t = world as unknown as Topology<{ countries: GeometryCollection<{ name: string }> }>, f = feature(t, t.objects.countries);
  f.features = f.features.filter((x) => x.properties.name !== 'Antarctica');
  const p = geoPath(geoNaturalEarth1().fitExtent([[2, 2], [898, 438]], f)).digits(1), by = new Map(c.rows!.map((r) => [r[0] as string, r]));
  return f.features.map((x) => { const a3 = x.properties.name === 'Kosovo' ? 'XKX' : iso.numericToAlpha3(String(x.id ?? '')) ?? '', r = by.get(a3); return { d: p(x) ?? '', n: r ? String(r[1]) : x.properties.name, v: r ? (r[2] as number) : null }; });
}
