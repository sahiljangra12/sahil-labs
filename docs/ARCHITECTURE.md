# Architecture

Static first. Astro turns records into plain HTML, and small scripts add search, filters, charts, the calendar and the opening.

```
labs' public files ──► scripts/synchronization ──► data/review/queue.json   (waits for a person)
                  └──► scripts/verification ─────► data/approved/           (claims, chart data)
content/ (records written by hand) ─► gate ─► Astro build ─► checks ─► GitHub Pages
```

- **Addresses.** Real files for every page, so reload, Back and sharing work. Base path `/sahil-labs/`. The canonical host is `sahillab.com`, because the account's own domain answers for all project pages. There is no CNAME file here and there must not be one: the build fails if one appears.
- **No framework in the browser.** The brief suggested React and Three.js. Plain TypeScript does the same work in far less code, so neither is used. D3 supplies scales and map projection only.
- **Charts** come from one function, `src/lib/chart.ts`. The build uses it for the first paint and the browser reuses it at the real width.
- **Search** is a JSON index and `src/scripts/search-core.ts`. Nothing leaves the device.
- **Adding labs.** Lists, menus, filters, pages, feeds and search are built from `content/divisions/`. The home page views are listed in `src/pages/index.astro`, so a ninth lab also needs a picture and a line there, and a logo in `brand/family.py`.

## Shared design

`kit/` is the source of the frame every site shares: `labs.css` (tokens, type, buttons, header, menu, footer), `Header.astro`, `Footer.astro`, `LabsRow.astro`, `Mark.astro`, `Brand.astro`, the fonts and `family.json`. Each lab keeps a copy in `src/family/`, so the sites still build and run on their own. Nothing is loaded from another site.
