"""Offline tests for scopes/us-nc/harvest_psc.py and the NCUC reader in scopes/us-nc/nc_lib.py: the docket search, docket page and Documents tab parsed
from saved pages, filing choice, plant matching, and the contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nc", "harvest_psc")
nc = sys.modules["nc_lib"]
lib = sys.modules["njde_lib"]
FX = Path(__file__).parent / "fixtures" / "harvest_nc"


def test_parse_search_detail_and_documents():
    rows = nc.parse_docket_results((FX / "ncuc_search.html").read_text())
    assert [r["docket"] for r in rows][:2] == ["E-2 Sub 1349", "E-2 Sub 1349A"]
    assert rows[0]["id"] == "6bd42c37-f16e-4d70-8c14-ebe91ee5aa8c" and rows[0]["filed"] == "2024-08-21" and "1,360 MW" in rows[0]["title"]
    d = nc.parse_docket_detail((FX / "ncuc_detail.html").read_text())
    assert d["docket"] == "E-2 Sub 1349" and d["opened"] == "2024-08-21" and d["status"] == "Open" and "Person County" in d["title"]
    docs = nc.parse_docket_docs((FX / "ncuc_docs.html").read_text())
    assert len(docs) == 4 and docs[0]["kind"] == "Order" and docs[0]["date"] == "2026-10-27"
    assert docs[0]["files"][0]["url"].startswith("https://starw1.ncuc.gov/NCUC/ViewFile.aspx?Id=") and docs[0]["document_id"]


def test_docket_helpers():
    assert h.base_docket("E-2 Sub 1349A") == "E-2 Sub 1349" and h.base_docket("E-100 Sub 207") == "E-100 Sub 207"
    assert h.utility_of("E-7 Sub 1297") == "Duke Energy Carolinas" and h.utility_of("EC-67 Sub 58").startswith("Duke Energy Progress")
    assert h.is_generation("Application for CPCN for 850 MW Natural Gas-Fired Combustion Turbine Electric Generating Facility")
    assert h.is_generation("Application for CPCN for 860MW Located at 749 Blewett Falls Road")
    assert h.seed_text("E-2 Sub 1349", "x") == h.SEEDS["E-2 Sub 1349"] and h.seed_text("E-7 Sub 1", "Application for CPCN for 850MW") and not h.seed_text("E-7 Sub 2", "Tariff")
    assert not h.is_generation("Consumer Statement of Position") and not h.is_generation("Application to issue securities")
    docs = [{"kind": "Filing", "description": "DEP Exhibit 2 to Application - CONFIDENTIAL", "date": "2026-10-16", "document_id": "a", "files": [{"id": "1"}]},
            {"kind": "Filing", "description": "DEP Application for Ongoing Review", "date": "2026-10-16", "document_id": "b", "files": [{"id": "2"}]},
            {"kind": "Order", "description": "Order Granting Certificate", "date": "2025-10-16", "document_id": "c", "files": [{"id": "3"}]},
            {"kind": "Filing", "description": "SACE Post Hearing Brief", "date": "2025-09-01", "document_id": "d", "files": [{"id": "4"}]},
            {"kind": "Filing", "description": "Notice of Appearance", "date": "2025-07-01", "document_id": "e", "files": []}]
    got = [d["document_id"] for d in h.pick_docs(docs, 3)]
    assert "a" not in got and got[0] == "c" and "e" not in got


def test_run_outputs_and_contract(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000104086", "name": "Roxboro Steam Plant", "owners": "", "city": "Roxboro", "county": "Person", "status": "operating"},
              {"id": "L100000104073", "name": "Buck Steam Station", "owners": "", "city": "Spencer", "county": "Rowan", "status": "operating"}]
    pats = lib.plant_patterns(plants, h.PLANT_EXTRA)
    cache = tmp_path / "psc"
    folder = cache / lib.slug("E-2 Sub 1349")
    folder.mkdir(parents=True)
    (folder / "f1.txt").write_text("Duke Energy Progress requests a certificate for a 1,360 MW combined cycle facility at the Roxboro Steam Electric Plant. "
                                   "Commercial operation is expected in December 2028. The units use two General Electric 7HA.02 turbines.")
    rec = {"docket": "E-2 Sub 1349", "docket_id": "x", "utility": "Duke Energy Progress", "filed": "2024-08-21", "title": "Joint Application for CPCN for 1,360 MW Combined Cycle in Person County",
           "status": "Open", "url": "https://starw1.ncuc.gov/NCUC/PSC/DocketDetails.aspx?DocketId=x", "terms": ["seed"], "terms_hold_plant_name": False, "seed": h.SEEDS["E-2 Sub 1349"],
           "filings": [{"description": "Application", "date": "2024-08-21", "id": "f1", "url": "https://starw1.ncuc.gov/NCUC/ViewFile.aspx?Id=f1", "file": "f1.txt", "state": "read"}]}
    other = {"docket": "E-7 Sub 1330", "docket_id": "y", "utility": "Duke Energy Carolinas", "filed": "2025-07-17", "title": "Application for CPCN for 850MW Located at 1555 Dukeville Road, Salisbury, NC in Rowan County",
             "status": "Open", "url": "https://starw1.ncuc.gov/NCUC/PSC/DocketDetails.aspx?DocketId=y", "terms": ["seed"], "terms_hold_plant_name": False,
             "seed": h.seed_text("E-7 Sub 9999", "Application for CPCN for 850MW Located at 1555 Dukeville Road, Salisbury, NC in Rowan County"), "filings": []}
    stranger = {"docket": "E-2 Sub 1420", "docket_id": "z", "utility": "Duke Energy Progress", "filed": "2026-12-03",
                "title": "Application for CPCN to Construct a 255MW Natural Gas-Fueled Simple Cycle Combustion Turbine in Richmond County", "status": "", "url": "u",
                "terms": ["seed"], "terms_hold_plant_name": False, "seed": "x", "filings": []}
    dockets = [lib.docket_record(rec, cache), other, stranger]
    hv = tmp_path / "harvest"
    by_plant, unmatched = lib.write_psc_outputs(hv, "North Carolina Utilities Commission", "2023-01-01", ["seed"], dockets, plants, pats, "2026-12-10", set(h.SEEDS.values()))
    assert by_plant["L100000104086"] == ["E-2 Sub 1349"] and by_plant["L100000104073"] == ["E-7 Sub 1330"] and unmatched == ["E-2 Sub 1420"]
    saved = json.loads((hv / "psc_dockets.json").read_text())
    assert {"dockets", "by_plant", "unmatched_generation"} <= set(saved)
    d0 = next(d for d in saved["dockets"] if d["docket"] == "E-2 Sub 1349")
    assert any("1,360 MW" in x for x in d0["facts"]["megawatts"]) and d0["matched"][0]["plant_id"] == "L100000104086"
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100000104086" in tasks and "E-2 Sub 1349" in tasks["L100000104086"][0][1]["task"]
    assert "E-2 Sub 1420" in b.render_harvest_brief(data)
