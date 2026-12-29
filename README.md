# Sahil Labs

**Research. Intelligence. Discovery.** The website of an independent research initiative with eight divisions.

**Live:** https://sahillab.com/sahil-labs/ (https://sahiljangra12.github.io/sahil-labs/ redirects there)

The site lists and explains the public work of [AsankhOrbit](https://github.com/sahiljangra12/asankh-orbit), [ProofGravity](https://github.com/sahiljangra12/proof-gravity), [StrataDynamo](https://github.com/sahiljangra12/strata-dynamo), [VitalParallax](https://github.com/sahiljangra12/vital-parallax), [TensorIgnition](https://github.com/sahiljangra12/tensor-ignition), [TheoremDrive](https://github.com/sahiljangra12/theorem-drive), [BodhFoundry](https://github.com/sahiljangra12/bodh-foundry) and [NaadForge](https://github.com/sahiljangra12/naad-forge). It is static, has no server, no tracking and no running cost. It reads the labs' public files and never writes to them.

## Commands

You need Node 22.18 or later and Python 3.12 or later.

| Task | Command |
|---|---|
| Install | `npm ci && pip install -r requirements.txt` |
| Develop | `npm run dev`, then open http://localhost:4321/sahil-labs/ |
| Build and check every page | `npm run build` |
| Preview the build as GitHub Pages serves it | `npm run preview` |
| Read the labs' public files (dry run) | `npm run sync` (add `-- --write` to save) |
| Are the labs' websites up? | `npm run divisions` |
| Recompute every printed number | `npm run science` |
| Compare citations with Crossref | `npm run citations` |
| Check all records | `npm run validate` |
| Build the search index | `npm run search-index` |
| Run every test | `npx playwright install && npm test` |
| Measure speed | `node scripts/lighthouse.mjs` (needs Chrome) |
| Publish | push to `main`, or run **Test and publish** under Actions |
| Restore an older version | run **Test and publish** with its commit in the `ref` box |

`SOURCES_DIR=/path/to/clones` makes the science checks read local copies of the lab repositories.

## Where things are

`content/` holds every public record. `data/approved/` holds recomputed claims and chart data. `src/` is the site. `scripts/` is the pipeline. `brand/` draws the logo from geometry. `docs/` explains the rest: start with [ARCHITECTURE](docs/ARCHITECTURE.md), [MAINTENANCE](docs/MAINTENANCE.md) and [KNOWN_LIMITATIONS](docs/KNOWN_LIMITATIONS.md).

Studies listed here are not peer reviewed unless a page says so. Code: MIT. Text and metadata: CC BY 4.0. Names and logos: all rights reserved. See [LICENSE](LICENSE).
