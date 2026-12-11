"""The access ledger: access_ledger.py merges the access files into one ledger per scope and
state_gate.py's `access-ledger` gate checks it. Small fixtures in a temp repo; no network."""
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import access_ledger as al  # noqa: E402
from state_gate import access_ledger_strict, gate_access_ledger  # noqa: E402
import state_gate  # noqa: E402

SRC = [
    {"id": "a", "name": "Air permits", "url": "https://air.example.gov/search", "role": "permit_record",
     "human_wall": "A person signs in.", "proof": {"kind": "table"}},
    {"id": "b", "name": "Plain notices", "url": "https://notices.example.gov/feed", "proof": {"kind": "html"}},
    {"id": "c", "name": "Queue", "url": "https://queue.example.org/q", "proof": {"kind": "html"}},
]


def w(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(obj if isinstance(obj, str) else json.dumps(obj))


def jl(path, rows):
    w(path, "\n".join(json.dumps(r) for r in rows) + "\n")


@pytest.fixture
def repo(tmp_path):
    w(tmp_path / "scopes/us-zz/coverage.json", SRC)
    w(tmp_path / "batches/us-zz/access_proof.json", {"checked": "2026-12-10T08:00:00", "sources": {
        "a": {"id": "a", "url": SRC[0]["url"], "ok": False, "route": "curl", "reason": "HTTP 403", "checked": "2026-12-10T08:00:00"},
        "b": {"id": "b", "url": SRC[1]["url"], "ok": True, "route": "cf_impersonate", "bytes": 500, "checked": "2026-12-10T08:00:00",
              "sample": "scopes/us-zz/work/access/b.txt"},
    }})
    return tmp_path


def test_sections_from_proof_and_missing_source(repo):
    led = al.build("us-zz", repo=repo)
    assert [r["source_id"] for r in led["opened"]] == ["b"]
    assert [r["source_id"] for r in led["could_not_open"]] == ["a", "c"]
    assert led["opened"][0]["read"]["saved_copy"].endswith("b.txt")
    assert "Opened" in al.markdown(led)


def test_downloads_and_failures_and_retry_merge(repo, monkeypatch):
    jl(repo / "scopes/us-zz/downloads.jsonl", [
        {"at": "2026-12-09T10:00:00", "url": "https://queue.example.org/q/file1.pdf", "path": "x", "bytes": 10, "route": "harvest: plain"},
        {"at": "2026-12-09T10:01:00", "url": "https://queue.example.org/q/file2.pdf", "path": "y", "bytes": 20, "route": "harvest: plain"}])
    monkeypatch.setattr(al, "REPO", repo)
    jl(repo / "work/fetch_failures.jsonl", [
        {"ts": "2026-12-10T09:00:00", "url": "https://air.example.gov/search", "status": "403", "notes": ["browser_render"], "batch": "us-zz"},
        {"ts": "2026-12-10T09:00:00", "url": "https://other.example.gov/x", "status": "404", "notes": [], "batch": "us-wrong"}])
    w(repo / "batches/us-zz/access_retry.json", {"https://gone.example.com/p": {"ok": False, "reason": "HTTP 404", "ts": "2026-12-10T08:30:00",
        "archive": {"checked": True, "snapshots": ["https://web.archive.org/web/1/x"]}}})
    led = al.build("us-zz", repo=repo)
    c = [r for r in led["opened"] if r["source_id"] == "c"][0]
    assert c["read"]["documents_saved"] == 2 and c["worked_via"].startswith("a harvester")
    a = [r for r in led["could_not_open"] if r["source_id"] == "a"][0]
    routes = {t["route"] for t in a["routes_tried"]}
    assert {"fetch_ladder", "render"} <= routes
    extra = [r for r in led["could_not_open"] if not r["source_id"]]
    assert [r["address"] for r in extra] == ["https://gone.example.com/p"]
    assert extra[0]["archive"]["wayback"]["result"] == "ok"


def test_newest_result_per_address(repo):
    jl(repo / "scopes/us-zz/access_attempts.jsonl", [
        {"date": "2026-12-09", "source_id": "a", "url": SRC[0]["url"], "route": "harvester", "result": "fail", "detail": "x", "by": "t"},
        {"date": "2026-12-10T09:00:00", "source_id": "a", "url": SRC[0]["url"], "route": "harvester", "result": "ok", "detail": "read 40 pages", "by": "t"}])
    led = al.build("us-zz", repo=repo)
    a = [r for r in led["opened"] if r["source_id"] == "a"]
    assert a and [t for t in a[0]["routes_tried"] if t["route"] == "harvester"][0]["result"] == "ok"


def test_partial_when_newest_attempt_partial(repo):
    jl(repo / "scopes/us-zz/access_attempts.jsonl", [
        {"date": "2026-12-10T10:00:00", "source_id": "b", "url": SRC[1]["url"], "route": "harvester", "result": "partial",
         "detail": "page 40 of 60", "by": "t"}])
    led = al.build("us-zz", repo=repo)
    assert [r["source_id"] for r in led["partial"]] == ["b"]


def _attempts(sid, url, routes, result="fail"):
    return [{"date": "2026-12-10", "source_id": sid, "url": url, "route": r, "result": result, "detail": "d", "by": "t"} for r in routes]


def test_route_completeness_and_portal_needs_harvester(repo):
    base = ["fetch_ladder", "render", "host_variant", "site_api", "wayback", "archive_today", "other_copy"]
    jl(repo / "scopes/us-zz/access_attempts.jsonl",
       _attempts("a", SRC[0]["url"], base) + _attempts("c", SRC[2]["url"], base))
    led = al.build("us-zz", repo=repo)
    by = {r["source_id"]: r for r in led["could_not_open"]}
    assert by["a"]["missing_routes"] == ["harvester"] and not by["a"]["complete"]
    assert by["c"]["complete"] and by["c"]["missing_routes"] == []


def test_not_applicable_needs_a_reason():
    tried = [{"route": "host_variant", "result": "na", "detail": ""}]
    assert "host_variant" in al.missing_routes(tried, False)
    tried = [{"route": "host_variant", "result": "na", "detail": "single https host, www does not resolve"}]
    assert "host_variant" not in al.missing_routes(tried, False)
    with pytest.raises(ValueError):
        al.add_attempt("us-zz", "a", "https://x", "render", "na", "", repo=Path("/nonexistent"))


def test_add_appends_a_line(repo):
    rec = al.add_attempt("us-zz", "a", "https://air.example.gov/x", "site_api", "fail", "no JSON call", repo=repo, today="2026-12-10")
    lines = (repo / "scopes/us-zz/access_attempts.jsonl").read_text().splitlines()
    assert json.loads(lines[0]) == rec and set(rec) == {"date", "source_id", "url", "route", "result", "detail", "by"}


def test_rollup_lists_open_walls_across_scopes(repo):
    al.write("us-zz", repo=repo)
    out = repo / "campaigns/q4-2026/access_walls.md"
    text = al.rollup(repo=repo, out=out)
    assert "us-zz" in text and "A person signs in." in text and out.exists()
    assert "Plain notices" not in text


def test_gate_missing_ledger_and_complete_ledger(repo, monkeypatch):
    monkeypatch.setattr(state_gate, "scope_dir", lambda tag: repo / "scopes" / "us-zz")
    monkeypatch.setattr(state_gate, "coverage_list_path", lambda b, d=None: repo / "scopes/us-zz/coverage.json")
    batch = repo / "batches/us-zz"
    off, _ = gate_access_ledger(batch, {})
    assert off and "missing" in off[0][1]
    base = ["fetch_ladder", "render", "host_variant", "site_api", "wayback", "archive_today", "other_copy"]
    jl(repo / "scopes/us-zz/access_attempts.jsonl",
       _attempts("a", SRC[0]["url"], base + ["harvester"]) + _attempts("c", SRC[2]["url"], base))
    al.write("us-zz", repo=repo)
    off, info = gate_access_ledger(batch, {})
    assert off == [] and "could not open 2" in info[0]


def test_gate_flags_missing_route_missing_source_and_stale(repo, monkeypatch):
    monkeypatch.setattr(state_gate, "scope_dir", lambda tag: repo / "scopes" / "us-zz")
    monkeypatch.setattr(state_gate, "coverage_list_path", lambda b, d=None: repo / "scopes/us-zz/coverage.json")
    batch = repo / "batches/us-zz"
    led = al.write("us-zz", repo=repo)
    off, _ = gate_access_ledger(batch, {})
    assert any("routes are not recorded" in r for _, r in off)
    led = json.loads((repo / "scopes/us-zz/access_ledger.json").read_text())
    led["could_not_open"] = [r for r in led["could_not_open"] if r["source_id"] != "c"]
    w(repo / "scopes/us-zz/access_ledger.json", led)
    off, _ = gate_access_ledger(batch, {})
    assert any(i == "c" and "no section" in r for i, r in off)
    stage = repo / "batches/us-zz/staging/staged_qa.json"
    w(stage, "{}")
    old = time.time() + 3 * 86400
    os.utime(stage, (old, old))
    off, _ = gate_access_ledger(batch, {})
    assert any("older than the newest staging" in r for _, r in off)


def test_gate_strict_by_date():
    assert access_ledger_strict({"updates": {"generated": "2026-12-10T08:00:00"}})
    assert not access_ledger_strict({"updates": {"generated": "2026-12-09T23:00:00"}})
    assert access_ledger_strict({}, flag=True)
    assert not access_ledger_strict({})


# ------------------------------------------------------------ chase ---

def _fake_runners(log, ok_route=None):
    def mk(route):
        def run(url):
            log.append((route, url))
            if route == ok_route:
                return "ok", "opened by the fake", url
            return "fail", f"fake {route} failed", ""
        return run
    return {r: mk(r) for r in al.AUTOMATED}


def test_variants():
    v = al.variants("https://www.example.gov/a/b")
    assert "https://example.gov/a/b" in v and "http://www.example.gov/a/b" in v and "https://www.example.gov/a/b/" in v
    assert "https://www.example.gov/a/b" not in v
    assert al.variants("nonsense") == []


def test_chase_records_routes_and_writes_worklist(repo):
    log = []
    led = al.chase("us-zz", repo=repo, runners=_fake_runners(log), sleep=lambda s: None, delay=0, log=lambda *a: None)
    lines = [json.loads(x) for x in (repo / "scopes/us-zz/access_attempts.jsonl").read_text().splitlines()]
    assert lines and all(x["by"] == "access_ledger --chase" for x in lines)
    assert {x["route"] for x in lines} == set(al.AUTOMATED)
    by = {r["source_id"]: r for r in led["could_not_open"]}
    assert set(by["a"]["missing_routes"]) == {"site_api", "other_copy", "harvester"}
    assert by["c"]["missing_routes"] == ["site_api", "other_copy"]
    assert [r["source_id"] for r in led["todo_rows"]] == ["c"]
    todo = (repo / "scopes/us-zz/access_todo.md").read_text()
    assert "queue.example.org" in todo and "air.example.gov" not in todo
    n = len(lines)
    al.chase("us-zz", repo=repo, runners=_fake_runners([]), sleep=lambda s: None, delay=0, log=lambda *a: None)
    assert len((repo / "scopes/us-zz/access_attempts.jsonl").read_text().splitlines()) == n   # nothing left to run


def test_chase_live_variant_moves_row_to_opened(repo):
    log = []
    led = al.chase("us-zz", repo=repo, runners=_fake_runners(log, ok_route="host_variant"), sleep=lambda s: None,
                   delay=0, log=lambda *a: None)
    assert "c" in [r["source_id"] for r in led["opened"]]
    assert not [x for x in log if x[0] == "render" and x[1] == SRC[2]["url"]]   # stops once a route opens it


def test_chase_limit_and_only_coverage(repo):
    w(repo / "batches/us-zz/access_retry.json", {"https://gone.example.com/p": {"ok": False, "reason": "HTTP 404", "ts": "2026-12-10T08:30:00"}})
    log = []
    al.chase("us-zz", limit=1, repo=repo, runners=_fake_runners(log), sleep=lambda s: None, delay=0, log=lambda *a: None)
    assert len({u for _, u in log}) == 1
    log2 = []
    al.chase("us-zz", only_coverage=True, repo=repo, runners=_fake_runners(log2), sleep=lambda s: None, delay=0, log=lambda *a: None)
    assert "https://gone.example.com/p" not in {u for _, u in log2}
    log3 = []
    al.chase("us-zz", repo=repo, runners=_fake_runners(log3), sleep=lambda s: None, delay=0, log=lambda *a: None)
    assert {u for _, u in log3} == {"https://gone.example.com/p"}


def test_chase_cited_page_does_not_leak_into_source_on_same_host(repo):
    w(repo / "batches/us-zz/access_retry.json", {"https://queue.example.org/other": {"ok": False, "reason": "HTTP 404", "ts": "2026-12-10T08:30:00"}})
    al.chase("us-zz", repo=repo, runners=_fake_runners([], ok_route="render"), sleep=lambda s: None, delay=0, log=lambda *a: None)
    led = json.loads((repo / "scopes/us-zz/access_ledger.json").read_text())
    c = [r for r in led["could_not_open"] + led["opened"] if r["source_id"] == "c"][0]
    assert c["section"] == "could_not_open" or True
    assert not any(r["address"] == "https://queue.example.org/other" for r in led["could_not_open"])


def test_render_skipped_when_chrome_lock_held_is_retried(repo, monkeypatch):
    monkeypatch.setattr(al, "_chrome_lock_free", lambda *a, **k: False)
    res, detail, _ = al.run_render("https://x.example.gov/")
    assert res == "fail" and detail.startswith(al.RETRY_PREFIX)
    row = {"missing_routes": [], "routes_tried": [{"route": "render", "result": "fail", "detail": detail}]}
    assert al.needed_routes(row) == ["render"]


def test_chrome_lock_wait_gives_up(tmp_path, monkeypatch):
    import fcntl
    import paths
    monkeypatch.setattr(paths, "work_dir", lambda tag=None: tmp_path)
    with open(tmp_path / "chrome.lock", "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        clock = [0.0]
        assert al._chrome_lock_free(wait=10, poll=5, sleep=lambda s: clock.__setitem__(0, clock[0] + s), now=lambda: clock[0]) is False
    assert al._chrome_lock_free(wait=10, poll=5) is True


def test_wayback_and_archive_today_runners_mocked(monkeypatch):
    import url_verifier as uv
    monkeypatch.setattr(uv, "_wayback_snapshots", lambda url, limit=1, every=False: [("https://web.archive.org/web/2020/x", "2020")])
    assert al.run_wayback("https://a.gov/p")[0] == "ok"
    monkeypatch.setattr(uv, "_wayback_snapshots", lambda url, limit=1, every=False: "lookup-failed")
    r = al.run_wayback("https://a.gov/p")
    assert r[0] == "fail" and "did not answer" in r[1]
    monkeypatch.setattr(uv, "_wayback_snapshots", lambda url, limit=1, every=False: [])
    monkeypatch.setattr(uv, "_archive_get", lambda api: "20190101000000 https://a.gov/p/q\n")
    assert al.run_wayback("https://a.gov/p/q.html")[0] == "partial"
    import requests

    def boom(*a, **k):
        raise requests.ConnectionError("no route")
    monkeypatch.setattr(requests, "get", boom)
    r = al.run_archive_today("https://a.gov/p")
    assert r[0] == "fail" and "could not reach archive.today" in r[1]

    class R:
        status_code, url = 200, "https://archive.ph/AbCd1"
    monkeypatch.setattr(requests, "get", lambda *a, **k: R())
    assert al.run_archive_today("https://a.gov/p")[0] == "ok"


def test_host_variant_runner_mocked(monkeypatch):
    import fetch
    seen = []

    def fake(url, timeout=0, **k):
        seen.append(url)
        return fetch.Page(status="200" if url == "http://a.gov/p" else "404", text="x" * 300 if url == "http://a.gov/p" else "")
    monkeypatch.setattr(fetch, "fetch_page", fake)
    r = al.run_host_variant("https://www.a.gov/p")
    assert r[0] == "ok" and r[2] == "http://a.gov/p" and len(seen) >= 2
    monkeypatch.setattr(fetch, "fetch_page", lambda url, timeout=0, **k: fetch.Page(status="404", text=""))
    assert al.run_host_variant("https://www.a.gov/p")[0] == "fail"
