"""Shared helpers: polite read-only fetching, atomic writes, hashing."""
import gzip, hashlib, json, os, re, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT, DATA = ROOT / "content", ROOT / "data"
CACHE = ROOT / ".cache" / "sources"
UA = "sahil-labs-sync/1.0 (+https://github.com/sahiljangra12/sahil-labs)"
ALLOWED = {"sahillab.com", "learn.sahillab.com", "sahiljangra12.github.io", "raw.githubusercontent.com", "github.com", "api.crossref.org", "doi.org", "export.arxiv.org",
           "api.openalex.org", "www.ebi.ac.uk"}
MAX_BYTES = 8_000_000


class Refused(Exception):
    """The address is not one this project may read."""


def check_url(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme != "https" or p.username or p.port or p.hostname not in ALLOWED: raise Refused(url)
    return url


class SameRules(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check_url(newurl); return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(SameRules)


def fetch(url, tries=3, timeout=25, accept="*/*"):
    """GET with an allowlist, a size limit, a timeout and at most three tries. Returns (status, final_url, bytes)."""
    check_url(url)
    for n in range(tries):
        try:
            with OPENER.open(urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept}), timeout=timeout) as r:
                b = r.read(MAX_BYTES + 1)
                if len(b) > MAX_BYTES: raise ValueError(f"larger than {MAX_BYTES} bytes: {url}")
                return r.status, r.url, b
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and n + 1 < tries:
                time.sleep(min(30, int(e.headers.get("Retry-After") or 0) if (e.headers.get("Retry-After") or "").isdigit() else 2 ** (n + 1))); continue
            return e.code, url, b""
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if isinstance(getattr(e, "reason", None), Refused) or n + 1 == tries: raise
            time.sleep(2 ** (n + 1))


def repo_file(repo, path, ref="main"):
    """One file from a public division repository. SOURCES_DIR points at local clones for offline work."""
    if not re.fullmatch(r"[A-Za-z0-9._-]+", repo) or ".." in path: raise Refused(f"{repo}/{path}")
    local = os.environ.get("SOURCES_DIR")
    if local: return (Path(local) / repo / path).read_bytes()
    c = CACHE / repo / path
    if c.exists() and time.time() - c.stat().st_mtime < 3600: return c.read_bytes()
    st, _, b = fetch(f"https://raw.githubusercontent.com/sahiljangra12/{repo}/{ref}/{urllib.parse.quote(path)}")
    if st != 200: raise FileNotFoundError(f"{repo}/{path}: HTTP {st}")
    c.parent.mkdir(parents=True, exist_ok=True); c.write_bytes(b); return b


def repo_json(repo, path): return json.loads(repo_file(repo, path))
def repo_csv(repo, path):
    import csv, io
    b = repo_file(repo, path); return list(csv.DictReader(io.StringIO((gzip.decompress(b) if path.endswith(".gz") else b).decode("utf-8"))))


def load(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def dump(p, obj):
    """Write beside the target, then swap, so an interrupted run never leaves half a file."""
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True); t = p.with_name(p.name + ".tmp")
    t.write_text(json.dumps(obj, ensure_ascii=False, indent=1, allow_nan=False) + "\n", encoding="utf-8"); os.replace(t, p)
def digest(obj): return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
def now(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def today(): return now()[:10]
def records(kind): return [load(p) for p in sorted((CONTENT / kind).glob("*.json"))]
