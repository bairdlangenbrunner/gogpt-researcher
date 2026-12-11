"""Offline tests for scopes/us-co/harvest_psc.py: the Colorado PUC E-Filings proceeding list, proceeding page and filing page parsers, the
electric number test, plant matching, key-proceeding selection and the --match-only round trip. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-co", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_co"


def read(name):
    return (FX / name).read_bytes().decode("utf-8", "replace")


def test_proceeding_list_rows():
    rows = h.parse_proceeding_list(read("proceeding_list.html"))
    assert rows[0] == {"docket": "26A-0486E", "title": "Tri-State/White River Assoc. - Joint Transfer", "opened": "2026-12-04", "status": "Active"}
    assert rows[1]["docket"] == "26AL-0483E" and rows[1]["status"] == "Effective"
    assert h.parse_proceeding_list("") == [] and h.parse_proceeding_list("ORA-00909: invalid number of arguments") == []


def test_electric_numbers():
    assert h.is_electric_number("24A-0442E") and h.is_electric_number("25A-0044EG") and h.is_electric_number("26AL-0137E")
    assert not h.is_electric_number("24A-0001G") and not h.is_electric_number("24A-0001T") and not h.is_electric_number("")


def test_proceeding_page_and_filings():
    d = h.parse_docket_page(read("docket_24A-0442E.html"), "24A-0442E")
    assert d["title"] == "Public Service Company - 2024 JTS" and d["opened"] == "2024-10-15" and d["status"] == "Active"
    assert len(d["filings"]) == 6
    f0 = d["filings"][0]
    assert f0["kind"] == "filing" and f0["id"].startswith("G_") and f0["submitted"] == "2026-12-07" and f0["party"] == "Maura Coakley"
    assert "–" in f0["title"] and not f0["confidential"]
    dec = next(f for f in d["filings"] if f["kind"] == "decision")
    assert dec["id"] == "33361" and dec["url"].endswith("EFI_Search_UI.Show_Decision?p_dec=33361&p_session_id=")
    assert h.parse_docket_page("", "x")["filings"] == []


def test_filing_page_documents():
    docs = h.parse_filing_documents(read("filing_page.html"))
    assert docs[0]["id"] == "1079242" and docs[0]["name"].endswith(".pdf")
    assert docs[0]["url"] == "https://www.dora.state.co.us/pls/efi/efi.show_document?p_dms_document_id=1079242&p_session_id="


def test_key_selection_and_matching():
    assert h.is_key({"docket": "25A-0321E", "title": "Public Service Co - CPCN - 400 MW Ft St. Vrain 7&8 Project"})
    assert h.is_key({"docket": "26A-0333E", "title": "Black Hills Colorado - ERP/CEP 2026 Plan"})
    assert h.is_key({"docket": "24A-0442E", "title": ""})          # a seed
    assert not h.is_key({"docket": "26AL-0137E", "title": "Public Service Company - AL 2018 - Tariff 8 - Large Load"})
    assert not h.is_key({"docket": "24A-0131E", "title": "Public Service Company - CPCN Sandstone Switching Station kV"})
    plants = [{"id": "L100000402225", "name": "Fort St Vrain power station"}, {"id": "L100000103813", "name": "Rawhide Energy Station"}]
    d = {"docket": "25A-0321E", "title": "Public Service Co - CPCN - 400 MW Ft St. Vrain 7&8 Project", "filings": [], "text_blob": ""}
    by_plant, matched = h.match_all(plants, [d])
    assert by_plant["L100000402225"] == ["25A-0321E"] and by_plant["L100000103813"] == [] and matched == {"25A-0321E"}
    assert h.docket_record({"docket": "24A-0442E"}, Path("/nonexistent"))["url"].endswith("p_docket_id=24A-0442E")


def test_match_only_round_trip(tmp_path):
    hv = tmp_path / "hv"
    cache = tmp_path / "cache"
    (cache / "25A-0321E").mkdir(parents=True)
    (cache / "25A-0321E" / "d1.txt").write_text("The project adds two combustion turbines of 200 MW each at Fort St. Vrain, in service in 2027. "
                                                "Unit 7 uses a Siemens SGT-800 turbine, a model chosen after bidding.", encoding="utf-8")
    rec = {"docket": "25A-0321E", "title": "Public Service Co - CPCN - 400 MW Ft St. Vrain 7&8 Project", "opened": "2025-07-28", "status": "Active", "seed": "",
           "filings": [{"doctype": "Application", "title": "Application", "filed": "2025-07-28", "url": "https://x/doc", "state": "read", "text_file": "d1.txt"}]}
    d = h.docket_record(rec, cache)
    assert d["facts"]["megawatts"] and any("Siemens" in x for x in d["facts"]["equipment_maker_model"])
    plants = [{"id": "L100000402225", "name": "Fort St Vrain power station"}]
    by_plant, unmatched = h.write_outputs(hv, "2024-01-01", [d], plants, "2026-12-10")
    saved = json.loads((hv / "psc_dockets.json").read_text())
    assert saved["by_plant"]["L100000402225"] == ["25A-0321E"] and saved["unmatched_generation"] == [] and "text_blob" not in saved["dockets"][0]
    assert "25A-0321E" in (hv / "psc_dockets.md").read_text()
