# Test report

December 29, 2026, version 1.0.1.

| Check | Result |
|---|---|
| Type check | 0 errors, 0 warnings |
| Unit tests | 23 of 23 |
| Pipeline tests | 50 of 50 |
| Browser tests on GitHub (Chromium, Firefox, WebKit, iPhone profile) | 88 of 88, run 52642539992 |
| Layout at 320, 375, 390, 430, 768, 1024, 1280, 1440 and 1920 px | No sideways scroll, clipped or overlapping text found |
| axe-core on 33 kinds of page, dark and light, phone and desktop | No violations |
| Records | 91 of 91 pass |
| Claims | 41 of 41 pass: 31 recomputed from raw data, 10 checked for consistency with the published result files |
| Citations | 6 of 6 confirmed with Crossref |
| Links | 219 answer, 0 broken, 5 refuse automated readers (LinkedIn, Instagram, three journal DOIs) |
| Known vulnerabilities in packages | 0 (`npm audit`) |

## Lighthouse

Run 52640420574, version 1.0.0, simulated devices on a local build. These are laboratory scores, not measurements from visitors.

| Page | Scores, phone and desktop | Largest paint, phone / desktop | Layout shift |
|---|---|---|---|
| Home | 100 in all four groups | 1.2 s / 0.3 s | 0 |
| StrataDynamo page | 100 in all four groups | 1.5 s / 0.3 s | 0 |
| Research | 100 in all four groups | 0.9 s / 0.2 s | 0.008 or less |
| Study SD-001 | 100 in all four groups | 0.9 s / 0.3 s | 0 |
| Charts and dashboards | 100 in all four groups | 1.2 s / 0.4 s | 0 |
| Calendar | 100 in all four groups | 1.1 s / 0.3 s | 0 |

## Failures on the way

Runs 52636251966, 52637034060 and 52638085201 failed their tests and published nothing. Causes: a Firefox notice counted as an error, and the opening running too slowly in WebKit on GitHub's machines. Both were fixed. One dependency proposal (TypeScript 7) failed because the Astro checker needs version 6; that upgrade is now held back.

## Not tested

Real phones and tablets, real screen readers used by a person, and heavy traffic. Automated checks find faults in numbers, links and code. They are not peer review.
