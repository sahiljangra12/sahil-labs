"""Follows every outside link in dist. python -m scripts.validation.links [--report FILE]"""
import concurrent.futures as cf, re, sys, html, time, urllib.error, urllib.request
from ..common import ROOT, UA, dump, now
def targets():
    out = {}
    for f in (ROOT / "dist").rglob("*.html"):
        for u in re.findall(r'<a\s[^>]*?href="(https://[^"]+)"', f.read_text(encoding="utf-8")): out.setdefault(html.unescape(u).split("#")[0], str(f.relative_to(ROOT / "dist")))
    return out
def probe(u):
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; " + UA + ")", "Accept": "text/html,*/*"}), timeout=30) as r: return u, r.status, r.url
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and n < 2: time.sleep(4 * (n + 1)); continue
            return u, e.code, u
        except Exception as e:
            if n < 2: time.sleep(3 * (n + 1)); continue
            return u, type(e).__name__, u
def verdict(code):  # some sites refuse programs but open for people, which is not a broken link
    return "ok" if isinstance(code, int) and code < 400 else "refused" if code in (401, 403, 405, 406, 429, 999) else "broken" if code in (404, 410) else "unclear"
if __name__ == "__main__":
    t = targets(); res = {"ok": [], "refused": [], "broken": [], "unclear": []}
    with cf.ThreadPoolExecutor(6) as ex:
        for u, c, final in ex.map(probe, t): res[verdict(c)].append(dict(url=u, code=c, page=t[u]))
    for k in ("refused", "unclear", "broken"):
        for x in res[k]: print(k, x["code"], x["url"], "on", x["page"])
    print({k: len(v) for k, v in res.items()})
    if "--report" in sys.argv: dump(sys.argv[sys.argv.index("--report") + 1], dict(at=now(), **{k: v if k != "ok" else len(v) for k, v in res.items()}))
    sys.exit(bool(res["broken"]))
