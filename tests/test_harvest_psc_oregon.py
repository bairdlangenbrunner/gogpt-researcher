"""Offline tests for scopes/us-or/harvest_psc.py: the eDockets list and docket page parsers on saved pages, document choice, plant matching,
and the contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-or", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_or"


def test_docket_list():
    rows = h.parse_docket_list((FX / "puc_lc_list.html").read_text(errors="ignore"))
    r = {x["docket"]: x for x in rows}
    assert "LC 85" in r and "[PDF]" not in r["LC 85"]["docket"]
    assert r["LC 85"]["url"].startswith("https://apps.puc.state.or.us/edockets/docket.asp?DocketID=") and r["LC 85"]["filed"].startswith("20")
    assert h.parse_docket_list("<html></html>") == []


def test_docket_page_and_document_choice():
    d = h.parse_docket((FX / "puc_lc85.html").read_text(errors="ignore"), "https://apps.puc.state.or.us/edockets/docket.asp?DocketID=24492")
    assert d["documents"] and all(x["pdf"].startswith("https://edocs.puc.state.or.us/efdocs/") for x in d["documents"])
    assert all(x["date"] for x in d["documents"][:5])
    pick = h.pick_docs(d["documents"], 2)
    assert len(pick) == 2
    ranks = [h.doc_priority(x) for x in d["documents"]]
    assert min(ranks) == h.doc_priority(pick[0])


def test_facts_need_a_phrase_and_a_year():
    f = h.doc_facts("Dated this day of August, 2024. The plant will come online in 2030 with 131.2 MW.")
    assert f["retirement"] == [] and f["in_service"] == []
    g = h.doc_facts("The Project will be placed in service in the first half of 2029 and will add 122 MW at the site.")
    assert g["in_service"] and g["megawatts"]


def test_keys_and_matching():
    assert h.is_key({"docket": "LC 88", "title": "PORTLAND GENERAL ELECTRIC COMPANY 2026 INTEGRATED RESOURCE PLAN AND CLEAN ENERGY PLAN"})
    assert h.is_key({"docket": "UM 2274", "title": "PORTLAND GENERAL ELECTRIC COMPANY Request for Waiver of the Competitive Bidding Rules for the Carty Generating Station"})
    assert not h.is_key({"docket": "UM 2400", "title": "NORTHWEST NATURAL Residential Rate Design Workshop"})
    plants = [{"id": "L100000402206", "name": "Carty generating station", "owners": "portland general electric co [100%]", "county": "Morrow", "plan": False},
              {"id": "L100000401679", "name": "Klamath cogeneration plant", "owners": "avangrid renewables llc [100%]", "county": "Klamath", "plan": False}]
    dockets = [{"docket": "UM 2274", "title": "PORTLAND GENERAL ELECTRIC COMPANY Request for Waiver for the Carty Generating Station", "utility": "PORTLAND GENERAL ELECTRIC COMPANY", "text_blob": ""},
               {"docket": "LC 85", "title": "PACIFICORP 2025 INTEGRATED RESOURCE PLAN", "utility": "PACIFICORP", "text_blob": ""}]
    by_plant, matched = h.match_all(plants, dockets)
    assert by_plant["L100000402206"] == ["UM 2274"] and by_plant["L100000401679"] == []


def test_psc_json_loads_in_build_state_brief(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000402206", "name": "Carty generating station", "owners": "portland general electric co [100%]", "county": "Morrow", "plan": False}]
    dockets = [{"docket": "UM 2274", "title": "PORTLAND GENERAL ELECTRIC COMPANY Request for Waiver for the Carty Generating Station", "utility": "PORTLAND GENERAL ELECTRIC COMPANY",
                "filed": "2025-03-11", "status": "", "url": "https://apps.puc.state.or.us/edockets/docket.asp?DocketID=23612", "seed": "", "text_blob": "",
                "facts": {"megawatts": ["450 MW"]}, "filings": [{"label": "APPLICATION", "url": "https://edocs.puc.state.or.us/efdocs/HAA/um2274haa.pdf", "state": "read"}]}]
    h.write_outputs(tmp_path, "2024-01-01", dockets, plants, "2026-12-10")
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert isinstance(data["dockets"], list) and "unmatched_generation" in data and data["by_plant"]["L100000402206"] == ["UM 2274"]
    d0 = data["dockets"][0]
    assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d0) and d0["matched"][0]["plant_id"] == "L100000402206"
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, hdata = b.load_harvest(tmp_path)
    assert isinstance(tasks, dict)
