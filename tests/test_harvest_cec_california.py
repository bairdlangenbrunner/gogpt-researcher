"""Offline tests for scopes/us-ca/harvest_cec.py and ca_common.py: the Power Plant Listing, a case page, the docket log (and the
"No project selected" answer for a missing docket), engine facts, the docket scan with a fake network, and the output files.
No network. Fixtures in tests/fixtures/harvest_ca/ are saved copies of the live pages (2026-12-08)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ca", "harvest_cec")
cc = load_scope_module("us-ca", "ca_common")
FIX = Path(__file__).parent / "fixtures" / "harvest_ca"


def rd(name):
    return (FIX / name).read_text()


def test_listing_links_and_technologies():
    rows = h.parse_listing(rd("cec_listing.html"))
    assert len(rows) == 12 and rows[0]["title"] == "Alamitos Energy Center" and rows[0]["technology"] == "combined-cycle"
    assert rows[0]["url"] == "https://www.energy.ca.gov/powerplant/combined-cycle/alamitos-energy-center"


def test_case_page_fields():
    c = h.parse_case(rd("cec_case.html"))
    assert c["docket"] == "24-SPPE-01" and c["capacity_mw"] == 92.0 and c["status"] == "Exempted"
    assert c["type"] == "Small Power Plant Exemption" and c["technology"] == "Backup Generating System" and c["location"].startswith("Pittsburg")
    assert "thirty-seven (37) 3-megawatt" in c["description"]


def test_docket_log_rows_and_missing_docket():
    title, rows = h.parse_docket_log(rd("cec_docketlog.html"))
    assert title.startswith("AVAIO Pittsburg") and len(rows) == 6
    assert rows[0]["tn"] == "270828" and rows[0]["date"] == "2026-06-18" and rows[0]["url"].startswith("https://efiling.energy.ca.gov/GetDocument.aspx?tn=")
    assert rows[1]["pages"] == 3
    assert h.parse_docket_log(rd("cec_docketlog_none.html")) == ("", [])


def test_engine_facts():
    f = h.facts_of("The PBGF would consist of 37 diesel generators of 3 MW each. The site is flat. Caterpillar 3516 engines are used. Fuel is renewable diesel.")
    assert any("37 diesel generators" in s for s in f["engines"]) and f["fuel"]


def test_scan_stops_after_three_misses():
    class Fake:
        calls = 0

        class P:
            def __init__(self, text):
                self.text = text

        def page(self, url, timeout=90):
            self.calls += 1
            d = url.rsplit("=", 1)[1]
            return self.P(rd("cec_docketlog.html")) if d == "26-SPPE-01" else self.P(rd("cec_docketlog_none.html"))

    f = Fake()
    found = h.scan_dockets(f, 26, 26, {"26-SPPE-02"}, kinds=("SPPE",))
    assert [x["docket"] for x in found] == ["26-SPPE-01"]
    assert f.calls == 4          # one hit, then three misses


def test_outputs_and_contract(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "CEC", tmp_path / "cec")
    case = {**h.parse_listing(rd("cec_listing.html"))[0], **h.parse_case(rd("cec_case.html"))}
    case["title"] = "AVAIO Pittsburg Backup Generating Facility"
    plants = [{"id": "L1", "name": "Alamitos energy center", "terms": ["alamitos"], "owner": "", "county": "", "city": "", "units": 4, "mw": 1793}]
    data = h.write_outputs([case], plants, [{"docket": "26-SPPE-09", "title": "New site", "filings": []}], tmp_path / "harvest", "2026-12-08", 5, True)
    assert data["cases"][0]["leads"] == ["avaio-pittsburg"] and data["new_dockets"][0]["docket"] == "26-SPPE-09"
    assert json.loads((tmp_path / "harvest" / "cec.json").read_text())["harvested"] == "2026-12-08"
    assert "24-SPPE-01" in (tmp_path / "cec" / "_cases.md").read_text()
    (tmp_path / "harvest" / "facilities.json").write_text(json.dumps({"matches": {}}))
    h.merge_into_facilities(tmp_path / "harvest", data)
    assert json.loads((tmp_path / "harvest" / "facilities.json").read_text())["cec"][0]["docket"] == "24-SPPE-01"


def test_common_dates_names_and_leads():
    assert cc.iso_date("12/4/2026") == "2026-12-04" and cc.iso_date("11/26/26") == "2026-11-26" and cc.iso_date("Dec. 18, 2026") == "2026-12-18"
    assert cc.iso_date("2026-06-18T00:00:00") == "2026-06-18" and cc.iso_date("") == ""
    assert "alamitos" in cc.name_terms("Alamitos energy center")
    assert cc.name_terms("Delano energy center") == ["delano energy center"]       # a generic one-word core is not a search term
    mp, ml = cc.match({"name": "Charcot Avenue Backup Generating Facility", "company": "Prologis", "hint": ""},
                      [{"id": "L1", "name": "x", "terms": ["alamitos"]}])
    assert mp == [] and ml == ["charcot"]
    assert cc.power_like({"name": "Amazon SSJ1 Milpitas 332", "equipment": []}) and not cc.power_like({"name": "Joe's Bakery", "equipment": []})


def _plants():
    return [{"id": "L9", "name": "Charcot Backup", "terms": ["charcot avenue backup generating facility"], "owner": "", "county": "", "city": "", "units": 1, "mw": 99.0}]


def test_match_only_writes_contract_psc_dockets(tmp_path):
    import shutil
    cec = tmp_path / "cec"
    (cec / "docs").mkdir(parents=True)
    shutil.copy(FIX / "cec_saved_case.json", cec / "26-SPPE-03.json")
    shutil.copytree(FIX / "cec_docs" / "26-SPPE-03", cec / "docs" / "26-SPPE-03")
    out = tmp_path / "harvest"
    out.mkdir()
    (out / "cec.json").write_text(json.dumps({"harvested": "2026-12-08", "complete": True, "calls": 5, "new_dockets": [
        {"docket": "26-SPPE-09", "title": "Example Data Center Backup Generating Facility"}]}))
    cases, by_plant, unmatched = h.match_only(out, _plants(), cec)
    assert len(cases) == 1 and by_plant["L9"] == ["26-SPPE-03"] and unmatched == ["26-SPPE-09"]
    d = json.loads((out / "psc_dockets.json").read_text())
    assert d["unmatched_generation"] == ["26-SPPE-09"] and d["by_plant"]["L9"] == ["26-SPPE-03"]
    a = d["dockets"][0]
    assert a["docket"] == "26-SPPE-03" and a["utility"] == "Prologis, L.P." and a["filed"] == "2026-10-26" and a["url"].startswith("https://www.energy.ca.gov/")
    assert a["matched"][0]["plant_id"] == "L9"
    assert any("42 large generators" in x for x in a["facts"]["megawatts"])
    assert any("2028" in x for x in a["facts"]["in_service"]) and any("2030" in x for x in a["facts"]["retirement"])
    assert json.loads((out / "cec.json").read_text())["new_dockets"][0]["docket"] == "26-SPPE-09"
    assert "26-SPPE-09" in (out / "psc_dockets.md").read_text()
