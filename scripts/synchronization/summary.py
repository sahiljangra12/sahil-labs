"""Turns a sync report into a short summary for the run page."""
import json, sys
def text(r):
    up = sum(v in ("Operational", "Public preview") for v in r["divisions"].values()); out = ["## Daily check", f"- Labs answering: {up} of {len(r['divisions'])}", f"- Sources read: {r['sourcesRead']}, failed: {len(r['sourcesFailed'])}", f"- Numbers recomputed: {r['claims'] - len(r['claimsFailed'])} of {r['claims']} agree", f"- Pages waiting for a person: {len(r['waiting'])}, new today: {len(r['new'])}", f"- Files changed: {', '.join(r['changed']) or 'none'}"]
    out += [f"- {k}: {v}" for k, v in r["divisions"].items() if v != "Operational"] + [f"- Source {k}: {v}" for k, v in r["sourcesFailed"].items()] + [f"- Failed claim: {c}" for c in r["claimsFailed"]] + [f"- Study data not readable, {k}: {v}" for k, v in r["claimsUnread"].items()] + [f"- Listed study no longer on the lab's site: {u}" for u in r["missingPages"]] + [f"- New page: {u}" for u in r["new"][:20]]
    return "\n".join(out)
if __name__ == "__main__":
    try: print(text(json.load(open(sys.argv[1]))))
    except (OSError, ValueError, KeyError) as e: print(f"## Daily check\n- No report was written ({type(e).__name__}). See the log.")
