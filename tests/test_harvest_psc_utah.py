"""Offline tests for scopes/us-ut/harvest_psc.py: parsing the PSC's WordPress docket posts (caption in the first
heading, table of dated filings with pscdocs links), docket classification, filing pick order and the
psc_dockets.json contract. No network. Fixture tests/fixtures/psc_utah/posts.json is a trimmed copy of the
REST answer from psc.utah.gov (2026-12-01)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ut", "harvest_psc")
POSTS = json.loads((Path(__file__).parent / "fixtures" / "psc_utah" / "posts.json").read_text())
PLANTS = [{"id": "L1", "name": "Gadsby", "terms": h.name_terms("Gadsby"), "statuses": []}]


def d(docket, title):
    return {"docket": docket, "title": title, "filed": "2026-11-01", "url": "u", "filings": []}


def test_parse_post_caption_and_filings():
    recs = [h.parse_post(p) for p in POSTS]
    assert all(r and h.DOCKET_NO.search("Docket No: " + r["docket"]) for r in recs)
    r = next(r for r in recs if r["filings"])
    assert r["title"] and not r["title"].startswith("Docket")
    assert r["filings"][0]["url"].startswith("https://pscdocs.utah.gov/electric/")
    assert r["filings"][0]["date"][:2] == "20"


def test_parse_post_without_docket_number_is_skipped():
    assert h.parse_post({"title": {"rendered": "Notice of hearing"}, "content": {"rendered": ""}}) is None


def test_us_date_and_year():
    assert h.us_date("November 25, 2026") == "2026-11-25"
    assert h.us_date("11/25/2026") == "2026-11-25"
    assert h.docket_year("26-035-50") == 2026


def test_classify_generation_and_housekeeping():
    ppa = h.classify(d("26-035-50", "Application of Rocky Mountain Power for Approval of a Power Purchase Agreement with Kennecott"), PLANTS)
    assert ppa[0] and ppa[1]
    dsm = h.classify(d("26-035-51", "Request of Rocky Mountain Power for Approval of its 2027 Strategic Communications and Outreach Action Plan"), PLANTS)
    assert not dsm[1]
    gas = h.classify(d("23-057-02", "Dominion Energy Utah's Integrated Resource Plan (IRP) for Plan Year 2023"), PLANTS)
    assert not gas[0]
    named = h.classify(d("26-035-90", "Gadsby Power Plant Retirement"), PLANTS)
    assert named[3] == ["L1"]
    lead = h.classify(d("26-999-01", "West Valley Generation Project amendment"), PLANTS)
    assert "west-valley" in lead[4]


def test_pick_docs_orders_orders_first_and_keeps_pdfs_only():
    f = [{"date": "2026-01-01", "title": "Direct Testimony of A", "url": "https://x/a.pdf"},
         {"date": "2026-02-01", "title": "Order Approving Agreement", "url": "https://x/b.pdf"},
         {"date": "2026-03-01", "title": "Notice of Hearing", "url": "https://x/c.html"}]
    got = h.pick_docs(f, 5)
    assert [x["kind"] for x in got] == ["order", "testimony"]


def test_doc_facts_reads_megawatts_and_maker():
    t = "The Project will consist of two Siemens SGT-800 combustion turbines totaling 150 MW located in Millard County. " * 2
    f = h.doc_facts(t)
    assert f["megawatts"] and f["equipment_maker_model"]


def test_build_dockets_and_outputs(tmp_path):
    posts = POSTS
    dockets = h.build_dockets(posts, PLANTS, 2026)
    assert all("docket" in x and "_plants" in x for x in dockets)
    by_plant, matched = h.match_all(PLANTS, dockets)
    h.write_outputs(tmp_path, PLANTS, dockets, by_plant, matched, [{"name": "n", "url": "u", "how": "h"}], "2026-12-01", 2026)
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert {"dockets", "by_plant", "unmatched_generation", "sources", "fulltext"} <= set(data)
    assert all("filings" not in x for x in data["dockets"])
    assert (tmp_path / "psc_dockets.md").exists()
