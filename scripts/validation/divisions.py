"""Is each lab's public website up, over HTTPS, and really that lab? python -m scripts.validation.divisions [--write]"""
import html, re, sys
from ..common import DATA, dump, fetch, load, records, today
SNAP = DATA / "snapshots/divisions.json"

def judge(d, status, final, body):
    """Status from what the server really sent. Pure, so it can be tested without a network."""
    t = html.unescape(body.decode("utf-8", "replace")) if body else ""; title = (re.search(r"<title[^>]*>([^<]*)", t) or [0, ""])[1]
    if status != 200: return "Temporarily unavailable", f"The website answered with code {status}"
    if not final.startswith("https://"): return "Unverified", "The website is not served over HTTPS"
    if not final.rstrip("/").endswith("/" + d["id"]): return "Unverified", "The address leads somewhere else"
    if d["name"].lower() not in title.lower(): return "Unverified", "The page does not identify itself as this lab"
    if 'name="viewport"' not in t: return "Public preview", "The page is not set up for phones"
    return "Operational", None

def survey(get=fetch):
    old = load(SNAP) if SNAP.exists() else {"divisions": {}}; out = {}
    for d in records("divisions"):
        try: s, n = judge(d, *get(d["url"]))
        except Exception as e: s, n = "Temporarily unavailable", f"No answer ({type(e).__name__})"
        was = old["divisions"].get(d["id"], {})
        # The date moves only when the result changes or a month has passed, so a quiet day never causes a new release.
        same = was.get("status") == s and was.get("note") == n and was.get("checked", "")[:7] == today()[:7]
        out[d["id"]] = {"status": s, "url": d["url"], "checked": was["checked"] if same else today(), **({"note": n} if n else {})}
    return {"schema": 1, "checked": max(v["checked"] for v in out.values()), "divisions": out}

if __name__ == "__main__":
    r = survey()
    for k, v in r["divisions"].items(): print(f"{v['status']:24} {k:16} {v['url']} {v.get('note', '')}")
    down = [k for k, v in r["divisions"].items() if v["status"] not in ("Operational", "Public preview")]
    if "--write" in sys.argv:
        if len(down) == len(r["divisions"]): print("Every lab failed at once, so the fault is probably on this side. Snapshot kept."); sys.exit(1)
        dump(SNAP, r)
    sys.exit(0 if "--write" in sys.argv else bool(down))
