"""Offline tests for scopes/us-sd/harvest_psc.py: the PUC year index and docket page parsers on saved pages, plant matching,
and the contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-sd", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_sd"


def test_year_index_hand_edited_pages():
    rows = h.parse_year_index((FX / "puc_year_2025.html").read_text(errors="ignore"), 2025)
    assert len(rows) == 41
    r = {x["docket"]: x for x in rows}
    assert r["EL25-001"]["filed"] == "2025-01-17" and r["EL25-001"]["status"].startswith("Closed")
    assert r["EL25-001"]["utility"].startswith("Northern States Power")
    assert r["EL25-028"]["url"] == "https://puc.sd.gov/Dockets/Electric/2025/EL25-028.aspx"
    rows26 = h.parse_year_index((FX / "puc_year_2026.html").read_text(errors="ignore"), 2026)
    assert len(rows26) == 36 and {x["docket"]: x for x in rows26}["EL26-031"]["status"] == "Pending"


def test_docket_page():
    url = "https://puc.sd.gov/Dockets/Electric/2026/EL26-031.aspx"
    d = h.parse_docket((FX / "puc_docket_el26_031.html").read_text(errors="ignore"), url)
    assert d["docket"] == "EL26-031" and "Hub City Energy Park" in d["title"]
    assert d["filed"] == "2026-10-02" and d["intervention"] == "2026-12-01" and d["status"] == "Pending"
    urls = [x["url"] for x in d["documents"]]
    assert "https://puc.sd.gov/commission/dockets/electric/2026/EL26-031/Application.pdf" in urls
    assert not any("/conf/" in u for u in urls)
    first = h.pick_docs(d["documents"], 3)
    assert first[0]["url"].endswith("Application.pdf") and len(first) == 3
    assert not any("Exh" in x["url"] for x in first)


def test_facts_need_a_phrase_and_a_year():
    f = h.doc_facts("Dated this day of August, 2024. The plant will come online in 2030 with 131.2 MW. Three Solar Titan 350 turbines are proposed.")
    assert f["retirement"] == [] and f["in_service"] == []  # the sentence has no 2020s year with the phrase in one line
    g = h.doc_facts("The Project will be placed in service in the first half of 2030 and will add 131 MW at the site.")
    assert g["in_service"] and g["megawatts"]


def test_keys_and_matching():
    assert h.is_key({"docket": "EL26-031", "title": "Energy Conversion Facility Permit to Construct the Hub City Energy Park Natural Gas Generation Facility"})
    assert not h.is_key({"docket": "EL26-035", "title": "Customer Information Brochure Update"})
    assert not h.is_key({"docket": "EL25-099", "title": "Energy Conversion Facility Permit for a wind farm"})
    plants = [{"id": "L100000402140", "name": "Aberdeen power station", "owners": "northwestern energy group inc [100%]", "county": "Brown", "plan": False},
              {"id": "L100001047907", "name": "NorthWestern Energy 2024 IRP power station 1", "owners": "northwestern energy group inc [100%]", "county": "", "plan": True},
              {"id": "L100001025778", "name": "MRES Toronto Power Plant", "owners": "", "county": "Deuel County", "plan": False}]
    dockets = [{"docket": "EL26-031", "title": "NorthWestern Hub City Energy Park Natural Gas Generation Facility near Aberdeen", "utility": "NorthWestern Energy", "text_blob": ""},
               {"docket": "TEN-YEAR-PLAN-NorthWestern_Energy-2026", "title": "NorthWestern Energy Ten-Year Plan, 2026", "utility": "NorthWestern Energy", "text_blob": ""},
               {"docket": "EL24-021", "title": "Western Minnesota Municipal Power Agency regarding Its Notification of Intent to Apply for a Permit for an Energy Conversion Facility",
                "utility": "Western Minnesota Municipal Power Agency", "text_blob": ""}]
    by_plant, matched = h.match_all(plants, dockets)
    assert by_plant["L100000402140"] == ["EL26-031"]
    assert by_plant["L100001047907"] == ["TEN-YEAR-PLAN-NorthWestern_Energy-2026"]
    assert by_plant["L100001025778"] == ["EL24-021"]


def test_output_loads_in_build_state_brief_and_match_only_round_trips(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000402140", "name": "Aberdeen power station", "owners": "northwestern", "county": "Brown", "plan": False}]
    rec = {"docket": "EL26-031", "title": "Hub City Energy Park Natural Gas Generation Facility", "utility": "NorthWestern Energy", "filed": "2026-10-02",
           "status": "Pending", "url": "https://puc.sd.gov/Dockets/Electric/2026/EL26-031.aspx", "seed": "test", "filings": []}
    rec2 = {"docket": "EL26-099", "title": "Gas combustion turbine plant for a data center", "utility": "Example Power", "filed": "2026-11-01",
            "status": "Pending", "url": "https://puc.sd.gov/Dockets/Electric/2026/EL26-099.aspx", "filings": []}
    h.write_outputs(tmp_path, "2024-01-01", [h.docket_record(rec, tmp_path), h.docket_record(rec2, tmp_path)], plants, "2026-12-08")
    saved = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert isinstance(saved["dockets"], list) and "unmatched_generation" in saved and saved["unmatched_generation"] == ["EL26-099"]
    for d in saved["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100000402140" in tasks and "EL26-031" in tasks["L100000402140"][0][1]["task"]
    assert b.render_harvest_brief(data)  # the scope-wide brief of items that match no plant renders
    again = [h.docket_record(d, tmp_path) for d in h.from_saved(saved)]
    assert [d["docket"] for d in again] == ["EL26-031", "EL26-099"]
