"""Publication gate for the registry: shapes, duplicates, links between records and claim coverage. python -m scripts.validation.content"""
import re, sys
from ..common import CONTENT, DATA, load, records
from .schema import DIV, SHAPES, check

def key(t): return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()
def problems():
    out, all_ = [], {k: records(k) for k in SHAPES}
    for kind, rs in all_.items():
        ids, titles, urls = {}, {}, {}
        for r in rs:
            n = f"{kind}/{r.get('id')}"; out += [f"{n}: {p}" for p in check(kind, r)]
            for seen, v, what in ((ids, str(r.get("id")).lower(), "identifier"), (titles, key(r.get("title") or r.get("name") or ""), "title")):
                if v in seen: out.append(f"{n}: same {what} as {seen[v]}")
                seen[v] = n
            if kind in ("research", "discoveries", "media"):
                if r["url"] in urls and r["id"] != "PG-2026-EV1": out.append(f"{n}: same address as {urls[r['url']]}")
                urls[r["url"]] = n
        if kind != "divisions":
            for f, r in zip(sorted((CONTENT / kind).glob("*.json")), rs):
                if f.stem != r["id"].lower(): out.append(f"{f.name} holds the record {r['id']}")
    if {d["id"] for d in all_["divisions"]} != DIV: out.append("the registry does not hold exactly the known divisions")
    rid = {r["id"] for r in all_["research"]}; ev = load(DATA / "approved/evidence.json")["claims"]; charts = {p.stem for p in (DATA / "approved/charts").glob("*.json")}
    for r in all_["research"]:
        if not any(c["record"] == r["id"] for c in ev): out.append(f"research/{r['id']}: no checked claim")
        if r.get("chart") and r["chart"] not in charts: out.append(f"research/{r['id']}: chart {r['chart']} does not exist")
    out += [f"claim {c['id']} did not pass" for c in ev if not c["passed"]] + [f"claim {c['id']} belongs to no study" for c in ev if c["record"] not in rid]
    for kind in ("datasets", "discoveries"): out += [f"{kind}/{r['id']}: unknown study {x}" for r in all_[kind] for x in r.get("relatedResearch", []) if x not in rid]
    cal = load(CONTENT / "calendar/events.json")["events"]; seen = set()
    for e in cal:
        if e["id"] in seen: out.append(f"calendar: {e['id']} appears twice")
        seen.add(e["id"])
        if e["division"] not in DIV or not re.fullmatch(r"\d{4}-\d\d-\d\d", e["date"]) or e["precision"] not in ("day", "month") or not e["url"].startswith("https://sahillab.com/"): out.append(f"calendar: {e['id']} is malformed")
        if e["precision"] == "day" and e["status"] != "Released": out.append(f"calendar: {e['id']} has a fixed day but is not released")
    return out

if __name__ == "__main__":
    p = problems(); print("\n".join(p) or f"{sum(len(records(k)) for k in SHAPES)} records passed"); sys.exit(bool(p))
