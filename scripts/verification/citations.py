"""First verification: do the papers we cite exist as cited, and has any been corrected or retracted? Reads Crossref. python -m scripts.verification.citations"""
import html, json, re, sys, urllib.parse
from ..common import fetch, records
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", html.unescape(html.unescape(s)).lower().replace("&", "and")).strip()

def compare(r, m):
    out, t, want = [], norm(re.sub(r"<[^>]+>", "", " ".join(m.get("title") or []))), norm(r["title"]); a, b = set(t.split()), set(want.split())
    if not a or len(a & b) / max(1, len(b)) < .75: out.append(f"title differs: {' '.join(m.get('title') or [])[:90]}")
    years = {(m.get(k) or {}).get("date-parts", [[None]])[0][0] for k in ("issued", "published-online", "published-print", "published")}
    if int(r["date"][:4]) not in years: out.append(f"year differs: {sorted(y for y in years if y)}")
    fam = [norm(x.get("family", "")) for x in m.get("author", [])]; first = norm(re.sub(r"^(?:[A-ZÀ-Þ]\.[- ]?)+\s*", "", r["authors"][0]))
    if fam and first not in fam: out.append(f"first author {r['authors'][0]} is not listed")
    j = norm(" ".join(m.get("container-title") or []))
    if norm(r["publisher"]) not in j and j not in norm(r["publisher"]): out.append(f"journal differs: {j}")
    if not r["moreAuthors"] and fam and len(fam) != len(r["authors"]): out.append(f"{len(fam)} authors listed, {len(r['authors'])} shown")
    out += [f"NOTICE {u.get('type', 'update')}: {u.get('DOI', '')}" for u in m.get("updated-by") or []]
    return out

def run(get=fetch):
    bad, unread = {}, []
    for r in records("discoveries"):
        try:
            st, _, b = get("https://api.crossref.org/works/" + urllib.parse.quote(r["doi"], safe="/"))
            if st == 404: bad[r["id"]] = ["DOI is not registered with Crossref"]; continue
            if st != 200: raise OSError(f"HTTP {st}")
            p = compare(r, json.loads(b)["message"])
            if p: bad[r["id"]] = p
        except Exception as e: unread.append(f"{r['id']}: {type(e).__name__} {e}")
    return bad, unread

if __name__ == "__main__":
    bad, unread = run(); n = len(records("discoveries"))
    for k, v in bad.items(): print(k, *v, sep="\n  ")
    for x in unread: print("could not check", x)
    print(f"{n - len(bad) - len(unread)} of {n} citations confirmed with Crossref"); sys.exit(1 if bad else 2 if len(unread) == n else 0)
