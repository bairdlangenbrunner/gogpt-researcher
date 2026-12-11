"""Offline tests for scopes/us-hi/harvest_psc.py: the CDMS case page and Documents tab parsers on saved rendered pages, case link discovery, docket matching, and
the contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-hi", "harvest_psc")
import njde_lib as lib  # noqa: E402

FX = Path(__file__).parent / "fixtures" / "harvest_hi"


def test_parse_case_page():
    c = h.parse_case((FX / "cdms_case.html").read_text(errors="ignore"))
    assert c["docket"] == "2017-0352" and c["filed"] == "2017-10-06" and c["status"] == "Open"
    assert "COMPETITIVE BIDDING" in c["title"] and "Hawaiian Electric Company, Inc." in c["utility"]
    assert h.tab_param((FX / "cdms_case.html").read_text(errors="ignore")) == "tabset-a3299=3"


def test_parse_filings_tab():
    rows = h.parse_filings((FX / "cdms_case_filings.html").read_text(errors="ignore"))
    assert len(rows) == 10
    assert rows[0]["number"] == "F-156479" and rows[0]["date"] == "2017-11-15" and rows[0]["type"] == "Correspondence" and rows[0]["file_name"] == "00008FDF.PDF"


def test_case_links():
    html = '<a href="https://hpuc.my.site.com/cdms/s/puc-case/a2Gcs000001nJiTEAU/pc199643">Docket No. 2025-0211</a> <a href="https://hpuc.my.site.com/cdms/s/puc-case/a2Gcs000001nJiTEAU/pc199643">again</a>'
    ls = h.case_links(html)
    assert len(ls) == 1 and ls[0]["record_id"] == "a2Gcs000001nJiTEAU" and ls[0]["pc"] == "pc199643"
    assert h.WANT_TITLE.search("Application for approval of the Waiau Repowering Project")
    assert not h.WANT_TITLE.search("Complaint about a water bill")


def test_match_and_contract(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000409249", "name": "Waiau power station", "owners": "", "city": "Pearl City", "county": "Honolulu", "status": "operating"}]
    pats = lib.plant_patterns(plants, h.PLANT_EXTRA)
    dockets = [
        {"docket": "2025-0211", "title": "Application for approval of the Waiau Repowering Project and cost recovery", "utility": "Hawaiian Electric Company, Inc.", "filed": "2025-05-01",
         "status": "Closed", "terms": [], "url": "https://hpuc.my.site.com/cdms/s/puc-case/a2Gcs000001nJiTEAU/pc199643", "filings": [], "text_blob": ""},
        {"docket": "2024-0258", "title": "Integrated grid planning request for proposals for firm generation", "utility": "Hawaiian Electric Company, Inc.", "filed": "2024-09-01",
         "status": "Open", "terms": [], "url": "https://hpuc.my.site.com/cdms/s/puc-case/a2Gx/pc1", "seed": "IGP RFP", "filings": [], "text_blob": ""}]
    dockets = [lib.docket_record(d, tmp_path / "cache") for d in dockets]
    hv = tmp_path / "harvest"
    by_plant, unmatched = lib.write_psc_outputs(hv, "Hawaii Public Utilities Commission", "2017-01-01", ["seeds"], dockets, plants, pats, "2026-12-10", set(h.SEEDS))
    assert by_plant["L100000409249"] == ["2025-0211"] and unmatched == ["2024-0258"]
    saved = json.loads((hv / "psc_dockets.json").read_text())
    for d in saved["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100000409249" in tasks and "PSC docket 2025-0211" in tasks["L100000409249"][0][1]["task"]
    assert "2024-0258" in b.render_harvest_brief(data)
