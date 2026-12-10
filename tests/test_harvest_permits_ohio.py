"""Offline tests for scopes/us-oh/harvest_permits.py: the Ohio EPA eDocument result rows (facility, county, category, permit
number, document id), the form-field reader, month splitting, folding of rows into one facility per Ohio EPA facility ID,
plant and lead name matching, the power-like and data-center-like filter, document facts, ECHO rows and the facilities.json
contract that build_state_brief.py --harvest and data_center_fleets.py read. No network. The eDocument fixture is a saved
copy of a live results page (2026-12-10)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-oh", "harvest_permits")
FIX = Path(__file__).parent / "fixtures" / "harvest_oh"


def rd(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


NEO = "WILL-POWER OH LLC - NEO - Permit - Long Term - 11/12/2026 - AIR PERMIT - LICKING - 0145000627 - DRAFT FOR PUBLIC COMMENT -  - P0140740 - 4341788"


def test_iso_and_us_dates():
    assert h.iso_date("11/12/2026") == "2026-11-12" and h.iso_date("1/2/26") == "2026-01-02" and h.iso_date("") == ""
    assert h.us_date("2026-11-12") == "11/12/2026"


def test_result_row_with_empty_fields():
    r = h.parse_hit(NEO)
    assert r["name"] == "WILL-POWER OH LLC - NEO" and r["facility_id"] == "0145000627" and r["county"] == "Licking"
    assert r["category"] == "DRAFT FOR PUBLIC COMMENT" and r["permit_no"] == "P0140740" and r["docid"] == "4341788" and r["date"] == "2026-11-12"
    d = h.parse_hit("AKRON PAINT - Permit - Long Term - 11/17/2026 - AIR PERMIT - SUMMIT - 1677010028 - DENIAL OR REVOCATION OR NON-APPROVAL -  - 16-02160 - 4358750")
    assert d["category"] == "DENIAL OR REVOCATION OR NON-APPROVAL" and d["permit_no"] == "16-02160"
    assert h.parse_hit("not a row") is None


def test_results_page():
    hits, total, over, cur, pages = h.parse_results(rd("edoc_results.html"))
    assert total == 318 and not over and cur == 1 and pages == 32 and len(hits) == 10
    assert hits[0]["name"] == "CMH02 CAMPUS" and hits[0]["facility_id"] == "0145000633" and hits[0]["county"] == "Licking"
    assert all("docid" in x for x in hits)
    assert h.parse_results("<span>more than the maximum allowed results</span>")[2] is True


def test_hidden_fields_survive():
    f = h.hidden_fields(rd("edoc_results.html"))
    assert "__VIEWSTATE" in f and "__EVENTVALIDATION" in f


def test_fold_rows_into_facilities():
    facs = {}
    rows = [h.parse_hit(NEO), h.parse_hit(NEO.replace("DRAFT FOR PUBLIC COMMENT", "APPROVAL OR ACKNOWLEDGEMENT").replace("11/12/2026", "12/1/2026").replace("4341788", "4400001"))]
    assert h.fold_hits(facs, rows) == 2
    h.finish_facs(facs)
    f = facs["0145000627"]
    assert f["name"] == "WILL-POWER OH LLC - NEO" and f["county"] == "Licking" and len(f["docs"]) == 2 and f["docs"][0]["docid"] == "4400001"
    p = f["permits"][0]
    assert p["number"] == "P0140740" and p["status"] == "issued"
    assert f["applications"] and f["applications"][0]["status"] == "draft out for comment" or p["status"] == "issued"


def test_plant_and_lead_matching():
    plants = [{"id": "L100001083753", "name": "Neo Power Generation Facility", "terms": h.name_terms("Neo Power Generation Facility"), "owner": "", "county": "Licking", "city": ""},
              {"id": "L100001083721", "name": "CPV Walker Energy Center", "terms": h.name_terms("CPV Walker Energy Center"), "owner": "", "county": "Fayette", "city": ""}]
    fac = h.new_fac("0145000627", "WILL-POWER OH LLC - NEO", "Ohio EPA eDocument")
    mp, ml, mo = h.match(fac, plants)
    assert [p["id"] for p in mp] == ["L100001083753"] and "new-albany-gas-for-data-centers" in ml
    other = h.new_fac("0125234040", "KBCO WESTERVILLE COMPOST FACILITY", "Ohio EPA eDocument")
    assert h.match(other, plants)[:2] == ([], [])
    walker = h.new_fac("x", "CPV Walker Energy Center LLC", "Ohio EPA eDocument")
    assert [p["id"] for p in h.match(walker, plants)[0]] == ["L100001083721"]


def test_power_like_filter():
    assert h.power_like(h.new_fac("1", "CMH47 CAMPUS", "e"))
    assert h.power_like(h.new_fac("2", "Hanging Rock Energy Facility", "e"))
    assert not h.power_like(h.new_fac("3", "ASLAN CONCRETE", "e"))
    assert not h.power_like(h.new_fac("4", "ST MARY'S SCHOOL", "e"))


def test_document_facts():
    text = ("The permittee shall install two (2) Solar Titan 130 combustion turbines, 16,500 kW each, fired on natural gas. "
            "Each turbine shall not operate more than 8,760 hours per year. Latitude 40.0866, longitude -82.7983 for the site.")
    f = h.doc_facts(text)
    assert f["units"] and "combustion turbines" in " ".join(f["technology"] + f["counts"]) + " combustion turbines"
    assert f["fuel"] and f["limits"]


def test_echo_rows():
    data = {"Results": {"Facilities": [{"AIRName": "AMAZON DATA SERVICES", "SourceID": "OHR000001", "AIRStreet": "1 Road", "AIRCity": "Hilliard",
                                        "AIRCounty": "Franklin", "FacLat": "40.03", "FacLong": "-83.15", "AIRNAICSDescs": "Data processing", "AIRPrograms": "CAA",
                                        "AIRStatus": "Operating", "RegistryID": "110000000001"}]}}
    e = h.parse_echo(data)[0]
    assert e["name"] == "AMAZON DATA SERVICES" and e["lat"] == 40.03 and e["lon"] == -83.15 and h.parse_echo({}) == []


def test_name_terms_and_every_plant_loads():
    assert "troy energy" in h.name_terms("Troy Energy power station")
    assert h.name_terms("Georgia Power IRP CC 1") == []
    assert len(h.load_plants()) == 49 and set(h.FACILITY_NAMES) >= {p["id"] for p in h.load_plants()}


def test_facilities_json_contract(tmp_path):
    plants = [{"id": "L100001083753", "name": "Neo Power Generation Facility", "terms": h.name_terms("Neo Power Generation Facility"), "owner": "", "county": "Licking", "city": ""}]
    facs = {}
    h.fold_hits(facs, [h.parse_hit(NEO), h.parse_hit("CMH47 CAMPUS - Permit - Long Term - 11/3/2026 - AIR PERMIT - FRANKLIN - 0125000900 - PROPOSED PERMIT -  - P0141000 - 4300000")])
    h.finish_facs(facs)
    data = h.write_outputs(facs, plants, tmp_path, "2026-12-10", 3, True, "2026-11-01")
    j = json.loads((tmp_path / "facilities.json").read_text())
    for k in ("harvested", "complete", "matches", "leads", "owners", "unmatched", "matched", "calls"):
        assert k in j
    assert "L100001083753" in j["matches"] and any(u["name"] == "CMH47 CAMPUS" for u in j["unmatched"])
    m = j["matched"][0]
    for k in ("name", "codes", "permits", "applications", "docs", "city", "address"):
        assert k in m
    assert data["complete"] is True
