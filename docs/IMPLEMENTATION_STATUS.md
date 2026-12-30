# Implementation status

Written on December 29, 2026 for version 1.0.1. The commit that is live is always shown at https://sahillab.com/sahil-labs/version.json.

| Part | State | Evidence |
|---|---|---|
| Repository and GitHub Pages site | DEPLOYED AND VERIFIED | Runs 52639160005 and 52642539992: tested, published, then every page read back over HTTPS |
| Identity and logo files | DEPLOYED AND VERIFIED | `public/brand`, built by `brand/build.py` |
| Opening animation | DEPLOYED AND VERIFIED | Four seconds, can be skipped, once per visit, hard limit 4.6 s, off for reduced motion |
| Home page, eight lab pages, directories, calendar, search | DEPLOYED AND VERIFIED | Browser tests in Chromium, Firefox, WebKit and an iPhone profile |
| Research, publication and discovery records | DEPLOYED AND VERIFIED | 91 records pass their schema; 41 claims checked |
| Charts, map and data downloads | DEPLOYED AND VERIFIED | Nine charts, each with a table and CSV |
| Morning check | IMPLEMENTED AND VERIFIED | Run 52640020555, started by hand |
| Evening check | IMPLEMENTED AND VERIFIED | Run 52640171524, started by hand |
| Quality, corrections, health report | IMPLEMENTED AND VERIFIED | Runs 52640420574, 52642537906, 52642551211, started by hand |
| Timed start of those checks | IMPLEMENTED BUT NOT VERIFIED | No timed run has happened yet. First due December 30, 4:41 AM New York time |
| Release started by the morning check | IMPLEMENTED BUT NOT VERIFIED | It happens only when public data changes, which has not occurred yet |
| Weekly directory and monthly reviews | IMPLEMENTED BUT NOT VERIFIED | Not run yet |
| Restore of an earlier version | IMPLEMENTED BUT NOT VERIFIED | Input `ref` of `site.yml`; not used yet |
| Outside expert review of the studies | NOT IMPLEMENTED | No study here has been peer reviewed, and every page says so |
| DOIs for our own studies | NOT IMPLEMENTED | None has been registered |
| Separate domain | PENDING EXTERNAL AUTHORIZATION | No CNAME, DNS record or domain was created |

## Labs

| Lab | Page here | Its own site |
|---|---|---|
| AsankhOrbit | https://sahillab.com/sahil-labs/labs/asankh-orbit/ | https://sahillab.com/asankh-orbit/ |
| BodhFoundry | https://sahillab.com/sahil-labs/labs/bodh-foundry/ | https://sahillab.com/bodh-foundry/ |
| NaadForge | https://sahillab.com/sahil-labs/labs/naad-forge/ | https://sahillab.com/naad-forge/ |
| ProofGravity | https://sahillab.com/sahil-labs/labs/proof-gravity/ | https://sahillab.com/proof-gravity/ |
| StrataDynamo | https://sahillab.com/sahil-labs/labs/strata-dynamo/ | https://sahillab.com/strata-dynamo/ |
| TensorIgnition | https://sahillab.com/sahil-labs/labs/tensor-ignition/ | https://sahillab.com/tensor-ignition/ |
| TheoremDrive | https://sahillab.com/sahil-labs/labs/theorem-drive/ | https://sahillab.com/theorem-drive/ |
| VitalParallax | https://sahillab.com/sahil-labs/labs/vital-parallax/ | https://sahillab.com/vital-parallax/ |

## Research

| Record | Title | Kind | Status |
|---|---|---|---|
| AO-2026-001 | Where people without electricity live now | Original research | Computed and rechecked. Not peer reviewed |
| AO-2026-002 | Richer countries live longer, but growth alone does not explain the gains | Original research | Computed and rechecked. Not peer reviewed |
| AO-2026-003 | What the world does not measure | Original research | Computed and rechecked. Not peer reviewed |
| PG-2026-EV1 | How often is the verification engine right? | Technical report | Computed and rechecked. Not peer reviewed |
| SD-001 | Averaging every map pixel equally exaggerates global warming | Original research | Computed and rechecked. Not peer reviewed |
| SD-002 | The poverty and heat link in Baltimore depends on how you draw the neighborhoods | Original research | Computed and rechecked. Not peer reviewed |
| SD-003 | Counting imports reshuffles the emissions table | Original research | Computed and rechecked. Not peer reviewed |
| TD-2026-01 | Does a preliminary variance test protect the two-sample t-test? An educational replication | Working paper | Computed and rechecked. Not peer reviewed |
| TD-2026-02 | When does adjusting for a pre-treatment variable increase bias? A crossover formula with numerical checks | Working paper | Computed and rechecked. Not peer reviewed |
| TD-2026-03 | How many digits survive polynomial least squares? A demonstration with exact answers | Technical report | Computed and rechecked. Not peer reviewed |
| TI-2026-001 | What does selecting features too early do to a score? | Replication study | Computed and rechecked. Not peer reviewed |
| TI-2026-002 | When does a simple model beat a complex one? | Original research | Computed and rechecked. Not peer reviewed |
| TI-2026-003 | How far does analysis in a browser go? | Technical report | Measured on one device. Not peer reviewed |
| VP-2026-001 | Countries that spend more live longer, but spending growth tells us little | Original research | Computed and rechecked. Expert review pending |
| VP-2026-002 | Why Japan has a higher death rate than Kenya | Original research | Computed and rechecked. Expert review pending |
| VP-2026-003 | How far ahead can flu forecasts see? | Original research | Computed and rechecked. Expert review pending |
| VP-2026-004 | Close to a clinic, far from care: access in Baltimore | Original research | Computed and rechecked. Expert review pending |
| VP-2026-005 | The health data the world does not have | Original research | Computed and rechecked. Expert review pending |

Publications: the 18 records above and seven software records. Discoveries by other researchers: six papers, confirmed with Crossref.

## Routes

138 pages are built: 136 public pages in the sitemap, the search page and the not-found page. The full list is https://sahillab.com/sahil-labs/sitemap.xml. Data files: `/api/*.json`, `/search-index.json`, `/version.json`, feeds, calendar files, CSV, BibTeX and RIS.

## Workflows

| Workflow | When | What |
|---|---|---|
| Test and publish (`site.yml`) | A push that changes the site, or by hand | Test, publish, read the live site |
| Scheduled checks (`operations.yml`) | Daily 4:41 AM and 5:41 PM New York time, or by hand | Read public sources, recompute claims, check links, labs, quality and freshness |

New results found in a lab wait in `data/review/queue.json`. They are not published until a person approves them.

## Running cost

$0. Public GitHub repository, GitHub Pages and GitHub Actions on public runners. No paid service, key or billing was added.

## Adding something later

See `MAINTENANCE.md`. A new study, dataset or tool is one JSON file in `content/`; a new lab also needs its logo in `public/logos`.
