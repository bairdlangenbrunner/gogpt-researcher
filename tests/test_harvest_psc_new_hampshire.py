"""Offline tests for scopes/us-nh/harvest_psc.py and the PUC Virtual File Room parsers in nh_lib.py: the docket book, a docket page, the
generation filter, plant matching and the contract test that psc_dockets.json loads in build_state_brief. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nh", "harvest_psc")
H = h.H
FX = Path(__file__).parent / "fixtures" / "harvest_nh"
PLANTS = [{"id": "L100000401928", "name": "Essential Power Newington station", "city": "Newington", "county": "Rockingham", "owners": "", "statuses": {"operating"}, "plan": False}]


def test_docket_book_rows():
    rows = H.parse_docket_book((FX / "puc_docketbook_2026.html").read_text(encoding="utf-8"), 2026)
    assert len(rows) == 70
    sec = next(r for r in rows if r["docket"] == "SEC 26-005")
    assert "Essential Power Newington" in sec["description"] and not sec["closed"] and sec["url"].endswith("DocketNumber=SEC%2026-005")
    assert next(r for r in rows if r["docket"] == "DW 26-004")["closed"] is True


def test_docket_page_filings():
    page = H.parse_docket_page((FX / "puc_docket_sec26005.html").read_text(encoding="utf-8"))
    assert len(page["filings"]) >= 15 and "Essential Power Newington" in page["title"]
    petition = next(f for f in page["filings"] if f["label"] == "Petition")
    assert petition["date"] == "2026-02-09" and petition["url"].endswith("DocumentId=a76c2a03-826a-4cce-a106-ae9cbc9ddf79")
    assert any(not f["url"] for f in page["filings"])  # the confidential entry has no link
    picked = h.pick_filings(page["filings"], 3)
    assert len(picked) == 3 and all(f["url"] for f in picked)


def test_key_filter():
    rows = H.parse_docket_book((FX / "puc_docketbook_2026.html").read_text(encoding="utf-8"), 2026)
    keys = {r["docket"] for r in rows if h.is_key(r)}
    assert "SEC 26-005" in keys and "DW 26-004" not in keys and "DE 26-002" not in keys


def test_matching_and_contract(tmp_path):
    import build_state_brief as b
    recs = [{"docket": "SEC 26-005", "petitioner": "Nautilus Generation, LLC and Vistra Operations Company LLC",
             "description": "Joint Petition for Approval of the Transfer of Ownership of Essential Power Newington, LLC", "closed": False, "filed": "2026-02-09",
             "url": "https://www.puc.nh.gov/VirtualFileRoom/Docket.aspx?DocketNumber=SEC%2026-005", "filings": []},
            {"docket": "DE 99-001", "petitioner": "Example Power LLC", "description": "Petition for a 60 MW generating facility", "closed": False, "filed": "2026-03-01",
             "url": "https://www.puc.nh.gov/x", "filings": []}]
    docs = [h.docket_record(r, tmp_path / "cache") for r in recs]
    by_plant, unmatched = h.write_outputs(tmp_path, "2022", docs, PLANTS, "2026-12-10")
    assert by_plant["L100000401928"] == ["SEC 26-005"] and unmatched == ["DE 99-001"]
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    for d in data["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
    assert {"dockets", "unmatched_generation", "by_plant"} <= set(data)
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert "L100000401928" in tasks and "Essential Power Newington" in tasks["L100000401928"][0][1]["task"]
