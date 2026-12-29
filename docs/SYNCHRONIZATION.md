# Synchronization

`data/registry/sources.json` lists the public files the job may read. `scripts/common.py` lists the hosts. Anything else is refused, redirects included.

- Only title, summary, address, date, version and state are kept. Markup, scripts and unknown fields are dropped.
- XML with document type definitions is refused. Files over 8 MB are refused.
- New pages go to `data/review/queue.json` with the decision `waiting`. **They are never published from there.** To list one, write its record in `content/` and set the decision to `listed`. To pass, set `declined`.
- A source that fails keeps its last good entry. If every lab fails at once, nothing is changed.
- `data/snapshots/history.json` keeps the last 120 changes.

The labs' repositories need no change and get none.
