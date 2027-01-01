import copy, json, os, urllib.error
from datetime import date, datetime, timezone
import pytest
from scripts import common
from scripts.common import DATA, Refused, check_url, load, records, repo_file
from scripts.synchronization import plan, summary, sync
from scripts.validation import content, divisions, freshness, links
from scripts.validation.schema import check
from scripts.verification import citations, recompute

page = lambda name: f'<html><head><meta name="viewport" content="x"><title>{name}: site</title></head></html>'.encode()
smap = lambda div, *urls: ('<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>").encode()

def world(broken=(), extra=()):
    """A pretend internet with all labs up."""
    R = records("research") + records("media"); N = {d["id"]: d["name"] for d in records("divisions")}
    def get(u, **k):
        if any(b in u for b in broken): raise urllib.error.URLError("no route")
        d = u.split("sahillab.com/")[1].split("/")[0]
        if u.endswith("sitemap.xml"): return 200, u, smap(d, *[r["url"] for r in R if f"/{d}/" in r["url"]], f"https://sahillab.com/{d}/", *[e for e in extra if f"/{d}/" in e])
        if u.endswith(".json"): return 200, u, json.dumps({"items": [{"id": "x", "title": "T", "url": R[0]["url"], "secret": "no"}]}).encode()
        return 200, u, page(N[d])
    return get

@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    """Runs the job on a copy of the data, with the recalculation replaced by the approved result."""
    import shutil; d = tmp_path / "data"; shutil.copytree(DATA, d); ev = load(DATA / "approved/evidence.json")
    for m in (sync, divisions): monkeypatch.setattr(m, "DATA", d)
    monkeypatch.setattr(divisions, "SNAP", d / "snapshots/divisions.json"); monkeypatch.setattr(sync, "STATE", d / "snapshots/sources.json"); monkeypatch.setattr(sync, "QUEUE", d / "review/queue.json"); monkeypatch.setattr(sync, "HISTORY", d / "snapshots/history.json")
    monkeypatch.setattr(recompute, "run", lambda: (copy.deepcopy(ev["claims"]), {}, {})); return d

class TestGate:
    def test_all_public_records_pass(self): assert content.problems() == []
    @pytest.mark.parametrize("change, word", [({"title": ""}, "title"), ({"url": "http://sahillab.com/x"}, "https"), ({"url": "javascript:alert(1)"}, "https"), ({"abstract": "<script>x</script>"}, "markup"), ({"division": "other"}, "division"), ({"approved": False}, "approved"), ({"date": "soon"}, "date"), ({"peerReviewed": True}, "DOI"), ({"status": "Peer reviewed"}, "peer review"), ({"origin": "External"}, "discoveries"), ({"type": "Journal article"}, "type")])
    def test_bad_study_is_stopped(self, change, word): assert any(word.lower() in p.lower() for p in check("research", {**records("research")[0], **change}))
    def test_malformed_doi(self): assert check("discoveries", {**records("discoveries")[0], "doi": "doi:abc"})
    def test_duplicates(self, monkeypatch):
        real = content.records; r = real("research"); monkeypatch.setattr(content, "records", lambda k: r + [r[0]] if k == "research" else real(k)); assert any("same identifier" in p for p in content.problems())

class TestReading:
    @pytest.mark.parametrize("u", ["http://sahillab.com/", "https://evil.example/", "file:///etc/passwd", "https://sahillab.com:8443/", "https://u:p@sahillab.com/", "https://sahillab.com.evil.example/"])
    def test_only_listed_hosts(self, u):
        with pytest.raises(Refused): check_url(u)
    def test_no_path_tricks(self):
        with pytest.raises(Refused): repo_file("asankh-orbit", "../../secrets")
    def test_feed_keeps_approved_fields_only(self):
        b = json.dumps({"items": [{"title": "A", "url": "https://sahillab.com/a/", "html": "<b>x</b>", "token": "t"}, {"title": "<script>1</script>", "url": "https://sahillab.com/b/"}, {"title": "C", "url": "https://evil.example/"}, "junk"]}).encode(); assert sync.feed("research", b) == [{"title": "A", "url": "https://sahillab.com/a/"}]
    def test_xml_tricks_are_refused(self):
        with pytest.raises(ValueError): sync.sitemap(b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "b">]><urlset/>', "https://sahillab.com/")

class TestDivisions:
    d = {"id": "proof-gravity", "name": "ProofGravity", "url": "https://sahillab.com/proof-gravity/"}
    @pytest.mark.parametrize("st, final, body, want", [(200, "https://sahillab.com/proof-gravity/", page("ProofGravity"), "Operational"), (404, "", b"", "Temporarily unavailable"), (200, "https://sahillab.com/proof-gravity/", page("Parked domain"), "Unverified"), (200, "https://sahillab.com/", page("ProofGravity"), "Unverified"), (200, "http://sahillab.com/proof-gravity/", page("ProofGravity"), "Unverified"), (200, "https://sahillab.com/proof-gravity/", b"<title>ProofGravity</title>", "Public preview")])
    def test_status(self, st, final, body, want): assert divisions.judge(self.d, st, final, body)[0] == want

class TestSync:
    def test_first_run_then_nothing(self, sandbox):
        a = sync.run(True, world()); assert a["sourcesFailed"] == {} and a["waiting"] == [] and a["missingPages"] == []; b = sync.run(True, world()); assert b["changed"] == [], "a second run on the same day must change nothing"
    def test_new_work_waits_for_a_person(self, sandbox):
        u = "https://sahillab.com/strata-dynamo/research/sd-made-up-for-this-test/"; r = sync.run(True, world(extra=[u])); assert r["new"] == [u]; q = load(sandbox / "review/queue.json")["items"]; assert q[0]["decision"] == "waiting" and q[0]["reason"]; assert not any("sd-made-up-for-this-test" in x["url"] for x in records("research")); assert sync.run(True, world(extra=[u]))["new"] == []
    def test_one_lab_down(self, sandbox):
        sync.run(True, world()); before = load(sandbox / "snapshots/sources.json"); r = sync.run(True, world(broken=["/vital-parallax/"])); assert r["divisions"]["vital-parallax"] == "Temporarily unavailable" and r["divisions"]["asankh-orbit"] == "Operational"; assert load(sandbox / "snapshots/sources.json") == before and "vital-parallax-sitemap" in r["sourcesFailed"]
    def test_total_outage_keeps_everything(self, sandbox):
        sync.run(True, world()); snap = {p: p.read_bytes() for p in sandbox.rglob("*.json")}; r = sync.run(True, world(broken=["sahillab.com"])); assert r["changed"] == [] and all(p.read_bytes() == b for p, b in snap.items())
    def test_failed_number_is_not_written(self, sandbox, monkeypatch):
        c = load(DATA / "approved/evidence.json")["claims"]; c[0] = {**c[0], "computed": 1, "passed": False}; monkeypatch.setattr(recompute, "run", lambda: (c, {}, {})); r = sync.run(True, world()); assert r["claimsFailed"] == [c[0]["id"]]; assert load(sandbox / "approved/evidence.json") == load(DATA / "approved/evidence.json"); assert c[0]["id"] in summary.text(r)
    def test_removed_study_is_reported(self, sandbox):
        g = world(); gone = lambda u, **k: (200, u, smap("strata-dynamo", "https://sahillab.com/strata-dynamo/research/sd-001/")) if "strata-dynamo/sitemap" in u else g(u); assert len(sync.run(False, gone)["missingPages"]) == 2
    def test_interrupted_write_leaves_the_old_file(self, tmp_path, monkeypatch):
        p = tmp_path / "a.json"; common.dump(p, {"v": 1}); monkeypatch.setattr(os, "replace", lambda *a: (_ for _ in ()).throw(KeyboardInterrupt()))
        with pytest.raises(KeyboardInterrupt): common.dump(p, {"v": 2})
        assert load(p) == {"v": 1}

class TestScience:
    def test_a_wrong_number_fails(self):
        recompute.CLAIMS.clear(); recompute.claim("X", "t", "recomputed", 5.2, 5, .1, "s"); assert not recompute.CLAIMS[0]["passed"]; recompute.CLAIMS.clear()
    def test_one_unreadable_lab_does_not_stop_the_rest(self, monkeypatch):
        monkeypatch.setattr(recompute, "PARTS", {"bad": lambda: 1 / 0, "good": lambda: recompute.claim("Y", "t", "recomputed", 1, 1, 0, "s")}); c, _, f = recompute.run(); assert len(c) == 1 and "bad" in f
    def test_rank_correlation_with_ties(self): assert recompute.spearman([1, 2, 2, 4], [1, 3, 2, 4]) == pytest.approx(.9486833)

class TestCitations:
    def paper(self, **k):
        r = records("discoveries")[0]; r = next(x for x in records("discoveries") if x["id"] == "ambroise-2002"); return r, {"title": [r["title"]], "issued": {"date-parts": [[2002, 4, 30]]}, "author": [{"family": "Ambroise"}, {"family": "McLachlan"}], "container-title": [r["publisher"]], **k}
    def test_match(self): assert citations.compare(*self.paper()) == []
    @pytest.mark.parametrize("k, word", [({"title": ["Another paper entirely"]}, "title"), ({"issued": {"date-parts": [[1999]]}}, "year"), ({"author": [{"family": "Smith"}]}, "author"), ({"container-title": ["Nature"]}, "journal"), ({"updated-by": [{"type": "retraction", "DOI": "10.1/x"}]}, "retraction")])
    def test_mismatch(self, k, word): assert any(word in p for p in citations.compare(*self.paper(**k)))
    def test_service_down_is_not_a_mismatch(self):
        def down(u): raise TimeoutError
        bad, unread = citations.run(down); assert bad == {} and len(unread) == 6

class TestSchedule:
    at = lambda self, *a: datetime(*a, tzinfo=timezone.utc)
    def test_days_follow_new_york(self):
        assert plan.plan("", "41 17 * * *", self.at(2027, 1, 1, 22, 41)) == ["site", "evening", "quality", "monthly"]; assert "health-report" in plan.plan("", "41 17 * * *", self.at(2027, 7, 4, 21, 41)); assert plan.plan("", "41 4 * * *", self.at(2027, 3, 14, 8, 41)) == ["morning"]; assert plan.plan("corrections", "", self.at(2027, 1, 1, 0, 0)) == ["site", "corrections"]
    def test_late_evening_is_still_the_same_new_york_day(self): assert "weekly-directory" in plan.plan("", "41 17 * * *", self.at(2027, 1, 5, 3, 0))
    def test_freshness(self): assert freshness.old(date(2026, 12, 30)) == [] and len(freshness.old(date(2027, 12, 30))) == 3
    def test_link_verdicts(self): assert [links.verdict(c) for c in (200, 404, 999, "TimeoutError", 503)] == ["ok", "broken", "refused", "unclear", "unclear"]


def test_a_correct_width_in_the_wrong_place_fails(monkeypatch):
    """SD-002 once passed because only the width of its interval was compared. Moving both ends by the same amount must fail."""
    import csv, os, pytest
    from scripts.verification import recompute as V
    if not os.environ.get("SOURCES_DIR"): pytest.skip("needs local copies of the division repositories")
    real = V.repo_csv
    def moved(repo, path): return [dict(r, rho_poverty_heat=float(r["rho_poverty_heat"]) + .03) for r in real(repo, path)] if path.endswith("SD-002-draws.csv") else real(repo, path)
    ends = lambda: {c["text"]: c["passed"] for c in V.run()[0] if c["record"] == "SD-002" and "middle 95%" in c["text"]}
    assert len(ends()) == 2 and all(ends().values())
    monkeypatch.setattr(V, "repo_csv", moved); assert not any(ends().values())
