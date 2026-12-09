"""Offline tests for scopes/us-ar/harvest_psc.py: the action search, docket page and document page
parsers on saved Arkansas Public Service Commission pages. No network."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ar", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_ar"


def test_action_search():
    rows = h.parse_action_search((FX / "apsc_action_search.html").read_text())
    assert len(rows) >= 2
    assert rows[0]["docket"] == "06-120-U" and rows[0]["action"] == "17" and rows[0]["date"] == "2008-12-09"
    assert "combined cycle" in rows[0]["description"]
    assert rows[1]["date"] == "2016-10-25"


def test_docket_page():
    d = h.parse_docket((FX / "apsc_docket.html").read_text())
    assert d["style"].startswith("IN THE MATTER OF THE APPLICATION OF OKLAHOMA GAS AND ELECTRIC")
    assert d["open"] is True
    assert {"party": "Oklahoma Gas and Electric Company", "role": "Initiating Party"} in d["parties"]
    assert d["actions"][0]["action"] == "1" and d["actions"][0]["date"] == "2026-11-13"
    assert "combined cycle" in d["actions"][0]["description"]
    assert h.POWER_STYLE.search(d["style"])


def test_document_page():
    urls = h.parse_documents((FX / "apsc_documents.html").read_text())
    assert urls == ["https://apps.apsc.arkansas.gov/olsv2/viewdoc/pdfview.asp?document=26-082-U_1_1.pdf"]


def test_us_date_and_facts():
    assert h.us_date("12/9/2008") == "2008-12-09" and h.us_date("") == ""
    text = "The Company proposes a 754 MW combined cycle plant near Redfield in Jefferson County. It will be in service by 2029."
    f = h.filing_facts(text)
    assert f["size_and_maker"] and f["dates"] and f["location"]


def _plants():
    return [{"id": "L100001048210", "name": "Jefferson Power Station", "owners": "entergy arkansas llc [100%]", "county": "Jefferson", "plan": False},
            {"id": "L100000401910", "name": "Lake Catherine power station", "owners": "entergy arkansas llc [100%]", "county": "Hot Spring", "plan": False},
            {"id": "L100001063430", "name": "Entergy Arkansas 2024 IRP power station 1", "owners": "entergy arkansas llc [100%]", "county": "", "plan": True}]


def test_saved_dict_shape_becomes_contract_list(tmp_path):
    import json
    saved = json.loads((FX / "psc_saved_old.json").read_text())
    folder = tmp_path / "25-047-U"
    folder.mkdir()
    (folder / "25-047-U_1_1.txt").write_text((FX / "filing_25-047-U_1_1.txt").read_text())
    dockets = [h.docket_record(d, tmp_path) for d in h.from_saved(saved)]
    by = {d["docket"]: d for d in dockets}
    a = by["25-047-U"]
    assert a["utility"] == "Entergy Arkansas, LLC" and a["filed"] == "2025-07-07" and a["title"].startswith("IN THE MATTER")
    assert a["url"].startswith("https://apps.apsc.arkansas.gov/") and "text_blob" in a
    assert any("754 MW" in x for x in a["facts"]["megawatts"])
    assert any("2029" in x for x in a["facts"]["in_service"])
    assert any("retire" in x.lower() and "2027" in x for x in a["facts"]["retirement"])
    by_plant, matched = h.match_all(_plants(), dockets)
    assert by_plant["L100001048210"] == ["25-047-U"] and by_plant["L100000401910"] == []
    assert a["matched"][0]["plant_id"] == "L100001048210" and "docket style" in a["matched"][0]["how"]
    assert by["25-066-U"]["matched"] == [] and by["22-005-U"]["matched"] == []
    assert h.is_key(by["25-066-U"]) and not h.is_key(by["22-005-U"])


def test_write_outputs_shape_and_match_only_roundtrip(tmp_path):
    import json
    saved = json.loads((FX / "psc_saved_old.json").read_text())
    dockets = [h.docket_record(d, tmp_path) for d in h.from_saved(saved)]
    hv = tmp_path / "harvest"
    by_plant, unmatched = h.write_outputs(hv, "2022-01-01", ["Jefferson Power Station"], dockets, _plants(), "2026-12-08")
    assert unmatched == ["25-066-U"]
    out = json.loads((hv / "psc_dockets.json").read_text())
    assert isinstance(out["dockets"], list) and out["unmatched_generation"] == ["25-066-U"] and out["by_plant"]["L100001048210"] == ["25-047-U"]
    assert all("text_blob" not in d and {"docket", "utility", "filed", "title", "url", "facts", "matched"} <= set(d) for d in out["dockets"])
    # the list shape reads back (a second --match-only run)
    again = [h.docket_record(d, tmp_path) for d in h.from_saved(out)]
    assert [d["docket"] for d in again] == [d["docket"] for d in dockets]
    assert "25-066-U" in (hv / "psc_dockets.md").read_text()


def test_plan_placeholder_matches_resource_plan_docket_by_owner():
    d = {"docket": "24-999-U", "title": "IN THE MATTER OF ENTERGY ARKANSAS, LLC'S 2024 INTEGRATED RESOURCE PLAN", "utility": "Entergy Arkansas, LLC", "recent": [], "terms": []}
    plants = _plants()
    assert h.match_docket(plants[2], d)
    assert h.match_docket(plants[0], d) is None
