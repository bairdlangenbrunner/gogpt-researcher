"""Offline tests for scopes/us-az/harvest_permits.py: the ADEQ notice list and notice page, AZURITE tables, MegaSearch rows,
the Maricopa notice table and report links, the Pima notice text, the Pinal list and facility page, ECHO rows, plant name
matching, the power-like filter, folding of records and the facilities.json contract that build_state_brief.py --harvest
and data_center_fleets.py read. No network. Fixtures in tests/fixtures/harvest_az/ are saved copies of the live pages."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-az", "harvest_permits")
FIX = Path(__file__).parent / "fixtures" / "harvest_az"


def rd(name):
    return (FIX / name).read_text()


PLANTS = [{"id": "L1", "name": "Apache Generating Station", "terms": h.name_terms("Apache Generating Station"), "owner": "AEPCO",
           "county": "Cochise", "city": ""},
          {"id": "L2", "name": "Saguaro Power Plant", "terms": h.name_terms("Saguaro Power Plant"), "owner": "APS", "county": "Pinal", "city": ""}]


def test_iso_date_forms():
    assert h.iso_date("11/26/26") == "2026-11-26" and h.iso_date("12/02/2026") == "2026-12-02"
    assert h.iso_date("18-MAY-26") == "2026-05-18" and h.iso_date("Dec. 18, 2026") == "2026-12-18" and h.iso_date("") == ""


def test_adeq_notice_list_keeps_air_lines_only():
    rows = h.parse_adeq_notices(rd("adeq_notices.html"))
    assert len(rows) == 3 and all("Air Quality" in r["type"] for r in rows)
    assert rows[0]["url"].startswith("https://azdeq.gov/node/") and rows[0]["date"] == "2026-11-13"


def test_adeq_node_page():
    n = h.parse_adeq_node(rd("adeq_node.html"))
    assert n["permit_class"] == "Class II" and n["permit_no"] == "112144" and n["county"] == "Yuma"
    assert n["comment_ends"] == "2026-12-18" and n["comment_starts"] == "2026-11-18"
    assert [d["name"] for d in n["docs"]] == ["notice", "draft permit", "technical support document", "application"]


def test_azurite_tables():
    rows, total = h.parse_azurite(rd("ltf_classI.html"))
    assert total > 25 and len(rows) >= 20
    apache = next(r for r in rows if "Apache" in r["place"])
    assert apache["application_id"] == "97531" and apache["status"] == "Substantive Review phase"
    assert apache["activities"][0]["date"] == "2026-06-18" and "@" not in apache["staff"] and "email" not in apache["staff"]


def test_megasearch_rows_group_by_place():
    g = h.parse_mega(json.loads(rd("mega_apc.json")))
    assert g[3532]["name"] == "APACHE GENERATING STATION" and "GENERATOR-320 hp generator" in g[3532]["equipment"]
    assert h.parse_mega(None) == {}


def test_maricopa_notice_table_and_reports():
    rows = h.parse_maricopa_notices(rd("mc_notices.html"))
    assert rows[0]["permit_no"] == "P0015367" and rows[0]["ends"] == "2027-01-01" and rows[0]["name"] == "VHS of Arrowhead Inc"
    links = h.parse_report_links(rd("mc_reports.html"))
    assert links[0]["name"].startswith("All Apps Week of") and "View/" in links[0]["url"]


def test_pima_text():
    got = h.parse_pima(rd("pima_text.txt"))
    assert got == [{"section": "Air Quality Permit Renewal Public Notices", "permit_no": "1683", "name": "Sasol Chemicals (USA) LLC"}]
    assert h.parse_pima("Air Quality New Proposed Permit Public Notices None at this time. Public Comment Form") == []


def test_pinal_list_and_facility():
    items = h.parse_pinal_list(rd("pinal_list.html"))
    names = [i["name"] for i in items]
    assert "Arizona Public Service Saguaro Power Plant" in names and "Offices & Departments" not in names
    f = h.parse_pinal_facility(rd("pinal_facility.html"))
    assert f["permit_no"] == "V20692.R01" and f["operation"] == "Power Plant" and f["dates"]["expiration"] == "2026-10-03"
    assert len(f["docs"]) == 3 and f["docs"][0]["url"].endswith("/DocumentCenter/View/1834")


def test_echo_rows():
    e = h.parse_echo(json.loads(rd("echo.json")))
    assert e[0]["name"] == "APACHE GENERATING STATION" and abs(e[0]["lat"] - 32.0615) < 0.001 and h.parse_echo(None) == []


def test_name_terms_and_match():
    assert "apache" not in h.name_terms("Apache Generating Station")  # a single generic word is dropped
    assert "apache generating station" in h.name_terms("Apache Generating Station")
    f = h.new_fac("echo-1", "APACHE GENERATING STATION", "EPA ECHO")
    mp, ml, mo = h.match(f, PLANTS)
    assert [p["id"] for p in mp] == ["L1"]
    f2 = h.new_fac("pinal-1", "Saguaro Power Plant", "Pinal County permits", company="Arizona Public Service Company")
    mp, ml, mo = h.match(f2, PLANTS)
    assert [p["id"] for p in mp] == ["L2"] and "saguaro-aps" in ml and "Arizona Public Service" in mo


def test_power_like_filter():
    assert h.power_like(h.new_fac("a", "Vantage Data Center", "x"))
    assert not h.power_like(h.new_fac("b", "Durham Regional Landfill", "x"))
    assert h.power_like(h.new_fac("c", "Some Plant", "x", equipment=["GENERATOR-1000 kW engine"]))
    assert not h.power_like(h.new_fac("d", "Quarry", "x", equipment=["CRUSHING/SCREENING UNIT"]))
    assert h.power_like(h.new_fac("e", "X", "x", codes=["SIC 4911"]))


def test_fold_merges_same_name():
    facs = {}
    h.fold(facs, h.new_fac("k1", "Saguaro Power Plant", "Pinal County permits", permits=[{"number": "V1"}]))
    h.fold(facs, h.new_fac("k2", "Saguaro Power Plant", "EPA ECHO", lat=32.5, permits=[{"number": "V1"}, {"number": "V2"}]))
    assert len(facs) == 1 and facs["k1"]["lat"] == 32.5 and len(facs["k1"]["permits"]) == 2
    assert facs["k1"]["found_by"] == ["Pinal County permits", "EPA ECHO"]


def test_doc_facts():
    f = h.doc_facts("The facility has two (2) natural gas-fired combustion turbines rated at 50 MW each. "
                    "Each Caterpillar engine shall not operate more than 500 hours per year. The site is located in Pinal County.")
    assert f["counts"] and any("50 MW" in s for s in f["megawatts"]) and f["limits"]


def test_facilities_json_contract(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "WORK", tmp_path / "work")
    facs = {}
    h.fold(facs, h.new_fac("pinal-1", "Saguaro Power Plant", "Pinal County permits", company="Arizona Public Service Company"))
    h.fold(facs, h.new_fac("mc-1", "Skyline Data Center LLC", "Maricopa County notices"))
    h.fold(facs, h.new_fac("mc-2", "Mesa Bakery", "Maricopa County notices"))
    data = h.write_outputs(facs, PLANTS, [], tmp_path / "harvest", "2026-12-01", 5, True)
    for k in ("harvested", "matches", "leads", "owners", "unmatched", "matched"):
        assert k in data
    assert data["matches"]["L2"]["facilities"][0]["key"] == "pinal-1"
    assert [u["key"] for u in data["unmatched"]] == ["mc-1"]
    assert (tmp_path / "work" / "L2.md").exists() and (tmp_path / "work" / "_unmatched.md").read_text().count("Skyline") == 1
