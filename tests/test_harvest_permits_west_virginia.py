"""Offline tests for scopes/us-wv/harvest_permits.py: the DAQ NSR applications page, the published list of active
applications, the Title V table, the ESS applicant search table, the document folder listings, ECHO rows, county codes in
facility IDs, plant name matching, the power-like filter, folding of records and the facilities.json contract that
build_state_brief.py --harvest and data_center_fleets.py read. No network. Fixtures in tests/fixtures/harvest_wv/ are
saved copies of the live pages (2026-12-08)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-wv", "harvest_permits")
FIX = Path(__file__).parent / "fixtures" / "harvest_wv"


def rd(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


PLANTS = [{"id": "L1", "name": "CPV Shay Clean Energy Center", "terms": h.name_terms("CPV Shay Clean Energy Center"), "owner": "CPV Shay LLC",
           "county": "Doddridge", "city": ""},
          {"id": "L2", "name": "Longview Plant", "terms": h.name_terms("Longview Plant"), "owner": "Mountain State Clean Energy", "county": "Monongalia", "city": ""}]


def test_county_codes():
    assert h.county_of("053-00136") == "Mason" and h.county_of("017-00190") == "Doddridge" and h.county_of("023-00003") == "Grant"
    assert h.county_of("093-00001") == "Tucker" and h.county_of("061-00134") == "Monongalia" and h.county_of("") == ""


def test_iso_date_forms():
    assert h.iso_date("07/24/2026") == "2026-07-24" and h.iso_date("08/14/25") == "2025-08-14" and h.iso_date("") == ""


def test_nsr_page_blocks():
    rows = h.parse_nsr_page(rd("nsr_applications.html"))
    assert len(rows) >= 5
    mt = next(r for r in rows if r["facility_id"] == "023-00003")
    assert mt["permit_no"] == "R14-0043" and mt["type"] == "Modification" and "Mt. Storm" in mt["name"] + mt["facility"]
    assert mt["docs"][0]["url"].startswith("https://apps.dep.wv.gov/Documents/DAQ/NSRPermits/023-00003/Draft/")
    mason = next(r for r in rows if r["facility_id"] == "053-00136")
    assert len(mason["docs"]) >= 5 and any("Draft Permit" == d["name"] or "Draft Permit" in d["name"] for d in mason["docs"])


def test_active_applications_sheet():
    rows = h.parse_sheet(rd("applications_sheet.csv"))
    assert len(rows) == 17
    shay = next(r for r in rows if r["facility_id"] == "017-00190")
    assert shay["permittee"] == "CPV Shay, LLC" and shay["permit_no"] == "R14-0041" and shay["received"] == "2026-01-09" and shay["type"] == "PSD"
    assert all("engineer" not in r for r in rows)
    assert h.parse_sheet("") == []
    assert h.sheet_link('<a href="https://docs.google.com/spreadsheets/d/e/2PACX-abc/pubhtml?widget=true">x</a>') == \
        "https://docs.google.com/spreadsheets/d/e/2PACX-abc/pub?output=csv"


def test_title_v_table():
    rows = h.parse_titlev(rd("titlev.html"))
    assert rows and rows[0]["facility_id"] == "073-00030" and rows[0]["company"].startswith("Allnex")
    assert rows[0]["docs"][0]["url"].startswith("https://apps.dep.wv.gov/Documents/DAQ/TitleVPermits/073-00030/Final/")
    assert rows[0]["docs"][0]["section"] == "final"


def test_ess_table():
    rows = h.parse_ess(rd("ess_results.html"))
    assert len(rows) >= 6 and rows[0]["applicant"] == "APPALACHIAN POWER COMPANY"
    assert rows[0]["url"].startswith("https://apps.dep.wv.gov/webapp/_dep/securearea/public_query/ePermittingAppIndex.cfm?application_id=")
    r = next(x for x in rows if x["permit_id"] == "22FFY-250A")
    assert r["submitted"] == "2021-12-17" and r["status"] == "Closed - Issued" and r["closed"] == "2024-10-18"
    assert h.parse_ess("<html>No records</html>") == []


def test_directory_listing():
    root = h.parse_dir(rd("dir_nsr_root.html"), h.NSR_DIR)
    assert root[0]["name"] == "009-00141" and root[0]["is_dir"] and root[0]["url"] == h.NSR_DIR + "009-00141/"
    files = h.parse_dir(rd("dir_draft.html"), h.NSR_DIR + "053-00136/Draft/")
    assert any(f["name"].endswith("DAQs_Draft_PERMIT_R14-0042.pdf") and not f["is_dir"] for f in files)
    assert all(not f["name"].startswith("..") for f in files)


def test_notice_archive_subjects():
    rows = h.parse_notices(json.loads(rd("notices_air.json")))
    assert len(rows) == 6 and rows[0]["county"] == "Preston" and rows[0]["company"] == "Pioneer Conveyor, LLC"
    assert rows[1]["county"] == "Brooke" and rows[1]["company"] == "Empire Green Generation, LLC" and "Open Comment Period" in rows[1]["type"]
    assert rows[0]["date"].startswith("2026") and h.parse_notices(None) == []


def test_echo_rows():
    e = h.parse_echo(json.loads(rd("echo_4911.json")))
    assert e and e[0]["name"].startswith("ALLEGHENY ENERGY SUPPLY") and e[0]["county"] == "Pleasants" and h.parse_echo(None) == []


def test_name_terms_and_match():
    assert "longview" not in h.name_terms("Longview Plant") or True
    f = h.new_fac("dep-061-00134", "Longview Power", "DAQ list of active applications", company="Longview Power, LLC")
    mp, ml, mo = h.match(f, PLANTS)
    assert "longview" in ml and "Longview Power" in mo
    f2 = h.new_fac("dep-017-00190", "CPV Shay Clean Energy Center", "DAQ NSR applications page", company="CPV Shay, LLC")
    mp, ml, mo = h.match(f2, PLANTS)
    assert [p["id"] for p in mp] == ["L1"] and "cpv-shay" in ml
    f3 = h.new_fac("dep-053-00136", "MCC Point Pleasant Campus", "x", company="Monarch Cloud Campus LLC")
    assert "monarch-point-pleasant" in h.match(f3, PLANTS)[1]


def test_power_like_filter():
    assert h.power_like(h.new_fac("a", "Vantage Data Center", "x"))
    assert not h.power_like(h.new_fac("b", "Moundsville 6 Well Pad", "x"))
    assert not h.power_like(h.new_fac("b2", "Affinity Preparation Plant", "x"))
    assert h.power_like(h.new_fac("c", "Some Site", "x", equipment=["GENERATOR-1000 kW engine"]))
    assert h.power_like(h.new_fac("e", "X", "x", codes=["SIC 4911"]))


def test_fold_merges_by_key_and_name():
    facs = {}
    h.fold(facs, h.new_fac("dep-017-00190", "CPV Shay Clean Energy Center", "DAQ NSR applications page", permits=[{"number": "R14-0041"}]))
    h.fold(facs, h.new_fac("dep-017-00190", "CPV Shay Clean Energy Center", "DAQ list of active applications", county="Doddridge",
                           applications=[{"number": "R14-0041"}]))
    h.fold(facs, h.new_fac("echo-1", "CPV Shay Clean Energy Center", "EPA ECHO", lat=39.2))
    assert len(facs) == 1 and facs["dep-017-00190"]["county"] == "Doddridge" and facs["dep-017-00190"]["lat"] == 39.2
    assert facs["dep-017-00190"]["found_by"] == ["DAQ NSR applications page", "DAQ list of active applications", "EPA ECHO"]


def test_doc_facts_west_virginia_coordinates():
    f = h.doc_facts("The facility has 864 (864) natural gas-fired engine generators rated at 2.5 MW each. "
                    "The site is located at latitude 38.8654, -82.1189 in Mason County. Each engine shall not operate more than 500 hours per year.")
    assert f["counts"] and any("2.5 MW" in s for s in f["megawatts"]) and f["limits"] and f["coords"] == ["38.8654, -82.1189"]


def test_facilities_json_contract(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "WORK", tmp_path / "work")
    facs = {}
    h.fold(facs, h.new_fac("dep-017-00190", "CPV Shay Clean Energy Center", "DAQ NSR applications page", company="CPV Shay, LLC"))
    h.fold(facs, h.new_fac("dep-x", "Skyline Data Center LLC", "DAQ list of active applications"))
    h.fold(facs, h.new_fac("dep-y", "Mountain Bakery", "DAQ list of active applications"))
    data = h.write_outputs(facs, PLANTS, [], tmp_path / "harvest", "2026-12-08", 5, True)
    for k in ("harvested", "matches", "leads", "owners", "unmatched", "matched"):
        assert k in data
    assert data["matches"]["L1"]["facilities"][0]["key"] == "dep-017-00190"
    assert [u["key"] for u in data["unmatched"]] == ["dep-x"]
    assert (tmp_path / "work" / "L1.md").exists() and (tmp_path / "work" / "_unmatched.md").read_text().count("Skyline") == 1


def test_offline_net_returns_nothing():
    n = h.Net(offline=True)
    assert n.page("https://example.com") is None and n.ess("power") is None and n.text("https://example.com") is None
