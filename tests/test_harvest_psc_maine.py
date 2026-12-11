"""Offline tests for scopes/us-me/harvest_psc.py: the CQM case list, case page and filing page parsers on saved pages, key and plant
matching, and the contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-me", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_me"
PLANTS = [{"id": "L1", "name": "Westbrook energy center power plant", "city": "Westbrook", "county": "Cumberland", "owners": "", "statuses": {"operating"}, "plan": False},
          {"id": "L2", "name": "Androscoggin energy center", "city": "Jay", "county": "Franklin", "owners": "", "statuses": {"retired"}, "plan": False}]


def test_case_list_parser_and_postback_fields():
    page = (FX / "cms_list_sample.html").read_text(errors="ignore")
    rows = h.parse_case_list(page)
    assert len(rows) == 6 and rows[0]["docket"] == "2026-00357" and rows[0]["filed"] == "2026-12-09" and rows[0]["industry"] == "Water"
    assert rows[0]["url"].endswith("CaseNumber=2026-00357")
    assert h.has_next(page) and h.hidden_fields(page)["__VIEWSTATE"] == "abc"
    assert h.us_date("5/29/2024") == "2024-05-29" and h.us_date("") == ""


def test_case_page_and_filing_page():
    c = h.parse_case_page((FX / "cms_case_sample.html").read_text(errors="ignore"), "2024-00123")
    assert c["title"].startswith("REQUEST FOR ADVISORY RULING OF CHAPTER 324") and c["utility"] == "NEXTGRID POTOMAC" and c["filed"] == "2024-05-29"
    assert len(c["filings"]) == 4 and c["filings"][0]["item"] == 10 and c["filings"][0]["url"].endswith("FilingSeq=127421&CaseNumber=2024-00123")
    docs = h.parse_filing_page((FX / "cms_filing_sample.html").read_text(errors="ignore"))
    assert [d["ext"] for d in docs] == ["pdf", "docx"] and docs[0]["title"].startswith("CMP Request for Protective Order")


def test_key_filter_keeps_generation_and_data_centers_and_drops_water():
    assert h.is_key({"docket": "2026-00142", "title": "x"})  # seed
    assert h.is_key({"docket": "2026-1", "title": "Request for approval of a power purchase agreement for a 20 MW biomass generating facility", "industry": "Electric"})
    assert h.is_key({"docket": "2026-2", "title": "Informal investigation regarding development of large data centers", "industry": "Electric"})
    assert not h.is_key({"docket": "2026-3", "title": "Request for approval of rate change pertaining to Southwest Harbor Water District", "industry": "Water"})
    assert not h.is_key({"docket": "2026-4", "title": "Designation as an eligible telecommunications carrier", "industry": "Communications"})


def test_matching_and_contract(tmp_path):
    import build_state_brief as b
    recs = [{"docket": "2026-00500", "title": "JGT2 Redevelopment request for approval of a data center service agreement, Jay", "utility": "CENTRAL MAINE POWER COMPANY", "filed": "2026-11-01",
             "status": "Open", "url": "https://mpuc-cms.maine.gov/x", "filings": [{"label": "item 1", "url": "https://mpuc-cms.maine.gov/f", "state": "filing listed"}]},
            {"docket": "2026-00142", "title": "Informal investigation regarding large data centers", "utility": "PUBLIC UTILITIES COM-O", "filed": "2026-05-27", "status": "Open",
             "url": "https://mpuc-cms.maine.gov/y", "filings": []}]
    docs = [h.docket_record(r) for r in recs]
    by_plant, unmatched = h.write_outputs(tmp_path, "2025-01-01", docs, PLANTS, "2026-12-10")
    assert by_plant["L2"] == ["2026-00500"] and unmatched == ["2026-00142"]
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    for d in data["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
    assert (tmp_path / "psc_dockets.md").exists()
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert "L2" in tasks
