"""Offline tests for scopes/us-ak/harvest_psc.py: the RCA matter search, docket page and Documents tab parsers on saved pages, plant matching,
and the contract test that psc_dockets.json loads in build_state_brief.load_harvest and survives --match-only. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ak", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_ak"


def read(n):
    return (FX / n).read_text(errors="ignore")


def test_matter_search_page():
    rows = h.parse_matters(read("rca_matters_chugach.html"))
    assert len(rows) == 13 and rows[0]["docket"] == "U-26-031"
    assert rows[0]["filed"] == "2026-12-04" and rows[0]["closed"] == "" and rows[0]["utility_type"] == "Electric"
    assert rows[0]["url"].startswith("https://rca.alaska.gov/RCAWeb/Dockets/DocketDetails.aspx?id=")
    assert "Beluga River Unit" in rows[0]["title"]
    assert h.next_target(read("rca_matters_chugach.html")).endswith("matterGrid$_ctl1$_ctl1")
    assert "keywords=generation" in h.search_url("generation", "Chugach", "1/1/2024", h.ELECTRIC) and "entity=Chugach" in h.search_url("", "Chugach")


def test_docket_page_and_documents_tab():
    d = h.parse_docket(read("rca_docket_u26031.html"))
    assert d["docket"] == "U-26-031" and d["status"] == "Open" and d["filed"] == "2026-12-04"
    assert d["notice"] == "2026-12-09" and d["comment_deadline"] == "2026-12-23" and d["parties"].startswith("Chugach Electric")
    docs = h.parse_documents(read("rca_docs_u26031.html"))
    assert len(docs) == 10 and docs[0]["tracking"] == "TR2605007" and docs[0]["date"] == "2026-12-09"
    assert docs[0]["url"].startswith("https://rca.alaska.gov/RCAWeb/ViewFile.aspx?id=")
    first = h.pick_docs(docs, 3)
    assert len(first) <= 3 and not any("PUBLIC NOTICE" in x["label"] for x in first)  # notices are skipped


def test_facts_need_a_phrase_and_a_year():
    f = h.doc_facts("Dated this day of August, 2024. The plant will come online in 2030 with 131.2 MW. Three Solar Titan 350 turbines are proposed.")
    assert f["retirement"] == [] and f["in_service"] == []
    g = h.doc_facts("The Project will be placed in service in the first half of 2030 and will add 131 MW at the site.")
    assert g["in_service"] and g["megawatts"]


def test_keys_and_matching():
    assert h.is_key({"docket": "U-26-031", "title": "Petition - Approval of the Sale of its Beluga River Unit Working Interest (Chugach)"})
    assert h.is_key({"docket": "U-26-900", "title": "Application for a certificate for a new natural gas fired generation plant"})
    assert not h.is_key({"docket": "TA595-8", "title": "Tariff advice letter"})
    assert not h.is_key({"docket": "U-26-901", "title": "Application for a solar array certificate"})
    plants = [{"id": "L100000401777", "name": "Beluga power station", "owners": "chugach", "county": "Kenai Peninsula", "plan": False},
              {"id": "L100000402004", "name": "Soldotna power station", "owners": "homer", "county": "Kenai Peninsula", "plan": False}]
    dockets = [{"docket": "U-26-031", "title": "Sale of its Beluga River Unit Working Interest", "utility": "Chugach", "text_blob": ""},
               {"docket": "U-26-050", "title": "Soldotna Combustion Turbine plant retirement study", "utility": "Homer", "text_blob": ""},
               {"docket": "U-26-051", "title": "Customer service office in Soldotna", "utility": "Homer", "text_blob": ""}]
    by_plant, matched = h.match_all(plants, dockets)
    assert by_plant["L100000401777"] == ["U-26-031"] and by_plant["L100000402004"] == ["U-26-050"] and "U-26-051" not in matched


def test_output_loads_in_build_state_brief_and_match_only_round_trips(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000401777", "name": "Beluga power station", "owners": "chugach", "county": "Kenai Peninsula", "plan": False}]
    rec = {"docket": "U-26-031", "title": "Sale of its Beluga River Unit Working Interest", "utility": "Chugach", "filed": "2026-12-04", "status": "Open",
           "url": "https://rca.alaska.gov/RCAWeb/Dockets/DocketDetails.aspx?id=482ffdac-49e7-4ca3-ada8-70d5a1a65867", "seed": "test", "filings": []}
    rec2 = {"docket": "U-26-099", "title": "Gas combustion turbine plant for a data center", "utility": "Example Power", "filed": "2026-11-01", "status": "Open",
            "url": "https://rca.alaska.gov/RCAWeb/Dockets/DocketDetails.aspx?id=00000000-0000-0000-0000-000000000000", "filings": []}
    h.write_outputs(tmp_path, "2024-01-01", [h.docket_record(rec, tmp_path), h.docket_record(rec2, tmp_path)], plants, "2026-12-09")
    saved = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert isinstance(saved["dockets"], list) and saved["unmatched_generation"] == ["U-26-099"]
    for d in saved["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100000401777" in tasks and "U-26-031" in tasks["L100000401777"][0][1]["task"]
    assert b.render_harvest_brief(data)
    again = [h.docket_record(d, tmp_path) for d in h.from_saved(saved)]
    assert [d["docket"] for d in again] == ["U-26-031", "U-26-099"]
