# Maintenance

**List a new study.** Copy a file in `content/research/`, fill every field, add its claims to `scripts/verification/recompute.py`, then run `npm run science`, `python -m scripts.verification.recompute` and `npm run validate`. The page, search, feeds, citations, sitemap and lab page follow by themselves.

**Other records.** One JSON file each in `content/datasets`, `software`, `education`, `media`, `dashboards` or `discoveries`.

**Correction.** Fix the record, raise its `version`, and add an entry to `content/corrections.json` with `date`, `page` (the identifier), `url`, `what` and `why`.

**Calendar.** `content/calendar/events.json`. Use `precision: "month"` for plans. A fixed day is accepted only for released items.

**Add a lab.** Add `content/divisions/<id>.json`, two logos in `public/logos/`, a preview in `public/images/labs/`, the id in `scripts/validation/schema.py`, and its sitemap in `data/registry/sources.json`. Menus, filters and pages adapt. The home page structure shows the founding eight; to include more, extend `brand.order` and the geometry in `src/scripts/structure.ts`.

**Every month.** Read the run summary, clear the review queue, confirm the calendar and set its `checked` date, merge Dependabot updates after the tests pass.
