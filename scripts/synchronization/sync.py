"""Read-only synchronization with the labs. python -m scripts.synchronization.sync [--write] [--report FILE]

1. checks that every lab answers       2. reads their public feeds and sitemaps    3. looks for pages we do not list yet
4. looks for changes to pages we do    5. recomputes every printed number          6. keeps the last good state if anything fails

New work is never published from here. It goes to data/review/queue.json, where a person decides."""
import json, re, sys, time
import xml.etree.ElementTree as ET
from ..common import DATA, digest, dump, fetch, load, now, records, repo_json, today
from ..validation import divisions as up
from ..validation.schema import BAD
from ..verification import recompute

STATE, QUEUE, HISTORY = DATA / "snapshots/sources.json", DATA / "review/queue.json", DATA / "snapshots/history.json"
SOURCES = load(DATA / "registry/sources.json")["sources"]
clean = lambda s, n=300: re.sub(r"\s+", " ", re.sub(r"[\x00-\x1f\x7f]", " ", str(s or ""))).strip()[:n]

def sitemap(body, base):
    if re.search(rb"<!(DOCTYPE|ENTITY)", body[:4000], re.I): raise ValueError("document type definitions are not accepted")
    r = ET.fromstring(body); return sorted({e.text.strip() for e in r.iter() if e.tag.endswith("}loc") and e.text and e.text.strip().startswith(base)})

def feed(kind, body):
    """Keeps a few approved fields from a public JSON file and drops everything else."""
    d = json.loads(body); items = d.get("items", []) if isinstance(d, dict) else []; out = []
    for i in items[:200]:
        if not isinstance(i, dict): continue
        r = {k: clean(i.get(k)) for k in ("id", "title", "summary", "url", "publishedAt", "version", "state") if i.get(k)}
        if r.get("title") and str(r.get("url", "")).startswith("https://sahillab.com/") and not any(BAD.search(v) for v in r.values()): out.append(r)
    return out

def collect(get=fetch):
    """What each source shows now. A source that fails is reported and keeps its old entry."""
    seen, failed = {}, {}
    for s in SOURCES:
        try:
            st, _, b = get(s["url"])
            if st != 200: raise OSError(f"HTTP {st}")
            v = sitemap(b, f"https://sahillab.com/{s['division']}/") if s["kind"] == "sitemap" else feed(s["kind"], b)
            if not v: raise ValueError("empty answer")
            seen[s["id"]] = [x for x in v if re.search(s["match"], x)] if s["kind"] == "sitemap" else v
        except Exception as e: failed[s["id"]] = f"{type(e).__name__}: {clean(e, 160)}"
    return seen, failed

def listed():
    u = {r["url"].lower() for k in ("research", "media", "datasets", "dashboards", "education", "software") for r in records(k)}; return u | {r["coverage"].lower() for r in records("discoveries") if r.get("coverage")}

def candidates(seen, old_queue):
    """Pages the labs publish and we do not list. Items already in the queue keep their first date and any decision."""
    known, prev, out = listed(), {q["url"]: q for q in old_queue}, {}
    for sid, items in seen.items():
        for x in items:
            url, title = (x, "") if isinstance(x, str) else (x["url"], x["title"])
            if url.lower() in known or url in out: continue
            out[url] = prev.get(url) or dict(url=url, title=title, source=sid, found=today(), decision="waiting", reason="Not in the registry. A person must check source, method, limits and license before it can be listed.")
            if title and not out[url].get("title"): out[url]["title"] = title
    return sorted(out.values(), key=lambda q: q["url"])

def run(write=False, get=fetch):
    t0 = time.time(); old = load(STATE) if STATE.exists() else {"sources": {}}; oldq = load(QUEUE)["items"] if QUEUE.exists() else []
    seen, failed = collect(get); merged = {**old["sources"], **seen}
    lost = [u for r in records("research") if r["id"] != "PG-2026-EV1" for s in SOURCES if s["division"] == r["division"] and s["kind"] == "sitemap" and s["id"] in seen for u in [r["url"]] if u.lower() not in {x.lower() for x in seen[s["id"]]}]
    queue = candidates(merged, oldq); divs = up.survey(get); claims, charts, unread = recompute.run(); wrong = [c["id"] for c in claims if not c["passed"]]
    rep = dict(started=now(), divisions={k: v["status"] for k, v in divs["divisions"].items()}, sourcesRead=len(seen), sourcesFailed=failed, waiting=[q["url"] for q in queue if q["decision"] == "waiting"], new=[q["url"] for q in queue if q["url"] not in {o["url"] for o in oldq}], missingPages=lost, claims=len(claims), claimsFailed=wrong, claimsUnread=unread)
    changed = []
    if write:
        def put(p, obj):
            if not (p.exists() and load(p) == obj): dump(p, obj); changed.append(str(p.relative_to(DATA)))
        if not all(v["status"] == "Temporarily unavailable" for v in divs["divisions"].values()): put(up.SNAP, divs)
        if seen: put(STATE, {"schema": 1, "sources": dict(sorted(merged.items()))}); put(QUEUE, {"schema": 1, "note": "Found automatically, not published. Decision is waiting, listed or declined.", "items": queue})
        if not wrong and not unread:
            ev = DATA / "approved/evidence.json"; e = load(ev)
            if e["claims"] != claims or e["verified"][:7] != today()[:7]: put(ev, dict(e, verified=today(), claims=claims))
            for k, c in charts.items(): put(DATA / f"approved/charts/{k}.json", c)
        if changed: h = load(HISTORY)["entries"] if HISTORY.exists() else []; dump(HISTORY, {"schema": 1, "entries": ([dict(at=rep["started"], changed=changed, digest=digest(merged)[:16], failedSources=sorted(failed), failedClaims=wrong)] + h)[:120]})
    rep.update(changed=changed, seconds=round(time.time() - t0, 1)); return rep

if __name__ == "__main__":
    r = run("--write" in sys.argv); print(json.dumps(r, indent=1, ensure_ascii=False))
    if "--report" in sys.argv: dump(sys.argv[sys.argv.index("--report") + 1], r)
    sys.exit(1 if r["claimsFailed"] or r["missingPages"] or r["sourcesRead"] == 0 else 0)
