# Automation

Times are New York time. GitHub applies daylight saving through the `timezone` setting. Stored times are UTC. GitHub may start a scheduled run late.

| Workflow | When | What |
|---|---|---|
| Test and publish | push to `main`, by hand | All tests in three browser engines, publish, then a page-by-page check of the live site |
| Scheduled checks, morning | daily 4:41 AM | Lab availability, public files, recalculation, citations, duplicates, gate. Publishes only if approved data changed |
| Scheduled checks, evening | daily 5:41 PM | Outside links, live site, age of records |
| added on Monday | | Review of the research directory |
| added on Wednesday | | Corrections and retractions |
| added on Friday | | Accessibility, speed, dependencies |
| added on Sunday | | Health report |
| added on the 1st | | Monthly review |

The planned 5, 6, 7 and 8 AM steps are one run, because each step needs the one before. Runs start before the hour to avoid GitHub's busiest minute.

Safeguards: least permissions per job, pinned actions, time limits, at most three tries per request, one run at a time. A commit made by the job does not start other workflows, so it cannot loop. The job asks for a release itself, and only for changes in `data/approved` or the lab status.
