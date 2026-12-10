"""Offline tests for scopes/us-mo/harvest_psc.py: the EFIS case search, docket sheet and filing page parsers, title reading, plant matching
and the contract test that psc_dockets.json loads in build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-mo", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_mo"


def cases():
    return h.parse_search(json.loads((FX / "efis_search.json").read_text()))


def test_case_search_rows():
    r = cases()
    assert [c["docket"] for c in r] == ["EO-2026-0189", "EO-2026-0188"]
    assert r[0]["case_id"] == "102971" and r[0]["filed"] == "2026-01-28" and r[0]["status"] == "Open" and "Evergy West" in r[0]["title"]
    assert h.parse_search(None) == [] and h.parse_search({"searchGridResultContent": ""}) == []


def test_docket_sheet_and_filing_page():
    sheet = h.parse_docket_sheet((FX / "efis_docket.html").read_text())
    assert len(sheet) == 6 and sheet[0]["filing_id"] == "651141" and sheet[0]["filed"] == "2026-08-14" and sheet[0]["doctype"] == "Order"
    assert sheet[0]["url"] == "https://efis.psc.mo.gov/Case/FilingDisplay/651141"
    atts = h.parse_filing((FX / "efis_filing.html").read_text())
    assert atts[0]["document_id"] == "887141" and atts[0]["security"] == "Public" and atts[0]["url"] == "https://efis.psc.mo.gov/Document/Display/887141"


def test_title_from_filing_text():
    t = "Missouri Public Service Commission In the Matter of Union Electric Company d/b/a Ameren Missouri for a Certificate of Convenience and Necessity to construct a 400 MW natural gas plant File No. EA-2027-0112 Dear"
    assert h.title_of(t).startswith("In the Matter of Union Electric Company") and "File No" not in h.title_of(t)
    assert h.title_of("") == ""


def test_matching_and_key_cases():
    plants = [{"id": "L100001042998", "name": "Mullin Creek Energy Center"}, {"id": "L100001047875", "name": "Big Hollow Energy Center"}]
    d = {"docket": "EA-2024-0292", "title": "In the Matter of Evergy Missouri West for a certificate to build the Mullin Creek Energy Center", "filings": [], "text_blob": ""}
    by_plant, matched = h.match_all(plants, [d])
    assert by_plant["L100001042998"] == ["EA-2024-0292"] and by_plant["L100001047875"] == [] and "EA-2024-0292" in matched
    assert h.is_key({"docket": "EO-2027-0098", "title": "anything"})
    assert h.is_key({"docket": "EA-2030-0001", "title": "Application for a certificate of convenience and necessity to construct a natural gas combustion turbine generating plant"})
    assert not h.is_key({"docket": "ER-2030-0001", "title": "Rate case for transmission wires"})


def test_json_loads_in_brief_builder(tmp_path):
    import build_state_brief as b
    pid, pat = "L100001047875", "Big Hollow"
    plants = [{"id": pid, "name": "Big Hollow Energy Center", "owners": "", "county": ""}]
    rec = {"docket": "EA-2030-0001", "case_id": "1", "title": f"Application for a certificate to build the {pat} gas plant", "filed": "2030-01-01", "status": "Open",
           "utility": "Test utility", "companies": ["Union Electric Company"], "filings": []}
    h.write_outputs(tmp_path, "2023-01-01", [h.docket_record(rec, tmp_path)], plants, "2026-12-10")
    saved = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert saved["by_plant"][pid] == ["EA-2030-0001"] and saved["dockets"][0]["docket"] == "EA-2030-0001" and {"by_plant", "unmatched_generation"} <= set(saved)
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert isinstance(tasks, dict)
