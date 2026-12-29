"""The shape every public record must have. One small checker, no outside library."""
import re, urllib.parse
DIV = {"asankh-orbit", "proof-gravity", "strata-dynamo", "vital-parallax", "tensor-ignition", "theorem-drive", "bodh-foundry", "naad-forge"}
STATUS = ["Operational", "Public preview", "In development", "Temporarily unavailable", "Planned", "Private", "Unverified"]
TYPES = ["Original research", "Replication study", "Working paper", "Preprint", "Technical report", "Published paper", "Interactive research", "Dataset release", "Research software", "Educational demonstration", "External research summary"]
S, L, D, U, DIVISION = "text", "list", "date", "url", "division"
SHAPES = {
    "divisions": dict(id=DIVISION, name=S, category=S, tagline=S, summary=S, mission=S, role=S, areas=L, capabilities=L, related=L, url=U, repository=U, founded=D),
    "research": dict(id=S, division=DIVISION, title=S, authors=L, question=S, abstract=S, finding=S, method=S, limitations=L, domain=S, topics=L, type=S, origin=S, status=S, reproducibility=S, date=D, version=S, dataSource=S, dataUrl=U, codeUrl=U, resultsUrl=U, url=U, license=S),
    "discoveries": dict(id=S, title=S, authors=L, institution=S, publisher=S, date=D, domain=S, evidence=S, doi=S, url=U, question=S, summary=S, limitations=L, access=S, origin=S, checked=D),
    "datasets": dict(id=S, division=DIVISION, title=S, description=S, source=S, sourceUrl=U, coverage=S, format=S, license=S, url=U, updated=D, version=S, kind=S),
    "software": dict(id=S, division=DIVISION, title=S, description=S, license=S, version=S, language=S, url=U, repository=U, maker=S, updated=D),
    "education": dict(id=S, division=DIVISION, title=S, kind=S, description=S, url=U, level=S), "media": dict(id=S, division=DIVISION, title=S, kind=S, description=S, url=U, date=D, license=S),
    "dashboards": dict(id=S, division=DIVISION, title=S, description=S, url=U, source=S, maker=S, checked=D)}
BAD = re.compile(r"<\s*/?\s*[a-z!]|javascript:|&#|\\u0000", re.I)

def strings(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for v in x.values(): yield from strings(v)
    elif isinstance(x, list):
        for v in x: yield from strings(v)

def url_ok(v):
    p = urllib.parse.urlsplit(v); return p.scheme == "https" and bool(p.hostname) and not p.username and "." in p.hostname and " " not in v

def check(kind, r):
    """Every problem with a record, as sentences. An empty list means it may be published."""
    out = []
    if r.get("approved") is not True: out.append("not marked approved")
    for k, t in SHAPES[kind].items():
        v = r.get(k)
        if v in (None, "", []): out.append(f"{k} is missing"); continue
        if t == L and not (isinstance(v, list) and all(isinstance(x, str) and x.strip() for x in v)): out.append(f"{k} must be a list of texts")
        elif t in (S, D, U, DIVISION) and not isinstance(v, str): out.append(f"{k} must be text")
        elif t == D and not re.fullmatch(r"\d{4}(-\d{2}(-\d{2})?)?", v): out.append(f"{k} is not a date: {v}")
        elif t == U and not url_ok(v): out.append(f"{k} is not a safe https address: {v}")
        elif t == DIVISION and v not in DIV: out.append(f"unknown division: {v}")
    out += [f"markup is not allowed: {s[:60]}" for s in strings(r) if BAD.search(s)]
    if kind == "research":
        if r.get("type") not in TYPES: out.append(f"unknown type: {r.get('type')}")
        if r.get("origin") != "Sahil Labs": out.append("work by others belongs in discoveries")
        if r.get("peerReviewed") and not r.get("doi"): out.append("called peer reviewed without a DOI")
        if not r.get("peerReviewed") and re.search(r"(?<!not )\bpeer[- ]reviewed", r.get("status", ""), re.I): out.append("status claims peer review")
    if kind == "discoveries" and r.get("origin") != "External": out.append("origin must be External")
    if kind in ("discoveries",) and not re.fullmatch(r"10\.\d{4,9}/\S+", r.get("doi") or ""): out.append("malformed DOI")
    return out
