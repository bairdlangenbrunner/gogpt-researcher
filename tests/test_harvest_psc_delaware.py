"""Offline tests for scopes/us-de/harvest_psc.py: the DelaFile first page, GetDockets answer and docket sheet parsers on saved pages, docket matching,
and the contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-de", "harvest_psc")
import njde_lib as lib  # noqa: E402

FX = Path(__file__).parent / "fixtures" / "harvest_de"


def test_first_page():
    rows = h.parse_first_page((FX / "docket_results.html").read_text(errors="ignore"))
    assert len(rows) == 7
    r = rows[0]
    assert r["docket"] == "23-1113" and r["matter_id"] == "46111280-b13d-426c-8fcc-0c083d1b44bc" and r["filed"] == "2023-08-22"
    assert "GERMAN GENERATION UNIT" in r["caption"] and r["utility"] == "Renewable" and r["status"] == "Closed"


def test_get_dockets_answer():
    xml = ("<NewDataSet><Dockets><MatterID>abc</MatterID><MatterNo>25-0484</MatterNo><DocketCaption>COMPLIANCE FILING IN THE MATTER OF THE APPLICATION OF "
           "DELMARVA POWER &amp; LIGHT COMPANY FOR APPROVAL OF QUALIFIED FUEL CELL PROVIDER PROJECT TARIFF\t\t\n</DocketCaption><FilingDate>05/21/2025</FilingDate>"
           "<DocketStatus>Closed</DocketStatus><UtilityDesc>Electric</UtilityDesc><CompanyName>Delmarva Power (Electric)</CompanyName>"
           "<DocketName>Tariff Changes</DocketName></Dockets></NewDataSet>")
    rows = h.parse_page_xml(json.dumps({"d": xml}))
    assert rows[0]["docket"] == "25-0484" and rows[0]["filed"] == "2025-05-21" and "FUEL CELL" in rows[0]["caption"] and rows[0]["company"] == "Delmarva Power (Electric)"
    assert h.parse_page_xml("not json") == []


def test_docket_sheet():
    docs = h.parse_sheet((FX / "docket_sheet.html").read_text(errors="ignore"))
    assert docs and docs[0]["type"] == "Staff Memorandum" and docs[0]["date"] == "2023-08-24" and len(docs[0]["guid"]) == 36
    assert h.WANT_CAPTION.search("IN THE MATTER OF DELMARVA POWER'S FUEL CELL TARIFF")
    assert not h.WANT_CAPTION.search("IN THE MATTER OF A FORMAL COMPLAINT OF A CUSTOMER")


def test_match_and_contract(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000103818", "name": "Edge Moor Power Plant", "owners": "", "city": "Wilmington", "county": "New Castle", "status": "operating"}]
    pats = lib.plant_patterns(plants, h.PLANT_EXTRA)
    dockets = [
        {"docket": "26-0100", "title": "IN THE MATTER OF CALPINE EDGE MOOR GENERATING STATION RETIREMENT NOTICE", "utility": "Calpine", "filed": "2026-02-01",
         "status": "Assigned", "terms": [], "url": "https://delafile.delaware.gov/x", "filings": [], "text_blob": ""},
        {"docket": "25-0484", "title": "FUEL CELL PROVIDER PROJECT TARIFF", "utility": "Delmarva Power (Electric)", "filed": "2025-05-21", "status": "Closed", "terms": [],
         "url": "https://delafile.delaware.gov/y", "seed": "Bloom fuel cell tariff", "filings": [], "text_blob": ""}]
    dockets = [lib.docket_record(d, tmp_path / "cache") for d in dockets]
    hv = tmp_path / "harvest"
    by_plant, unmatched = lib.write_psc_outputs(hv, "Delaware Public Service Commission", "2024-01-01", ["utility type Electric"], dockets, plants, pats, "2026-12-09", set(h.SEEDS))
    assert by_plant["L100000103818"] == ["26-0100"] and unmatched == ["25-0484"]
    saved = json.loads((hv / "psc_dockets.json").read_text())
    for d in saved["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100000103818" in tasks and "PSC docket 26-0100" in tasks["L100000103818"][0][1]["task"]
    assert "25-0484" in b.render_harvest_brief(data)
