"""Offline tests for scopes/us-pa/harvest_permits.py: the Pennsylvania Bulletin issue index and air notices, the DEP eFACTS facility
search, facility page, authorization search and page count, the Allegheny County Health Department page and notice text, the
Philadelphia Air Management Services page, ECHO rows, county codes in permit numbers, plant name matching, and the facilities.json
contract that build_state_brief.py --harvest and data_center_fleets.py read. No network. Fixtures in tests/fixtures/harvest_pa/ are
saved copies of the live pages (2026-12-10)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-pa", "harvest_permits")
FIX = Path(__file__).parent / "fixtures" / "harvest_pa"


def rd(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


PLANTS = [{"id": "L1", "name": "Homer City Generating Station", "terms": h.name_terms("Homer City Generating Station"), "owner": "Homer City Redevelopment",
           "county": "Indiana", "city": "Homer City"},
          {"id": "L2", "name": "Hunlock Power Station", "terms": h.name_terms("Hunlock Power Station"), "owner": "Talen", "county": "Luzerne", "city": "Hunlock"}]


def test_county_codes_and_permit_forms():
    assert h.county_of("32-00055") == "Indiana" and h.county_of("") == ""
    assert h.facility_base("PA-32-00055A") == "32-00055" and h.facility_base("09-0243B") == "09-00243"
    assert h.facility_base("80-0833693-1") in ("", None)


def test_iso_date_forms():
    assert h.iso_date("March 7, 2025") == "2025-03-07" and h.iso_date("") == ""


def test_bulletin_index_and_air_notices():
    date, docs = h.parse_bulletin_index(rd("bulletin_index_56_48.html"))
    assert date == "2026-11-28" and ("1747.html", "Applications, actions and special notices") in docs
    recs = h.parse_bulletin_air(rd("bulletin_dep_56_48.html"), "https://example.test/1747.html", date)
    assert len(recs) == 11
    r = next(x for x in recs if x["permit"] == "41-00041B")
    assert r["company"].startswith("Arxada") and r["county"] == "Lycoming" and r["received"] == "2026-06-05" and r["issue_date"] == date
    assert len(h.parse_bulletin_air(rd("bulletin_dep_56_42.html"))) == 9 and len(h.parse_bulletin_air(rd("bulletin_dep_56_46.html"))) == 7
    assert h.parse_bulletin_air("<html><body><p>No air notices this week</p></body></html>") == []


def test_efacts_tables():
    facs = h.parse_efacts_facilities(rd("efacts_facility_search.html"))
    assert len(facs) == 6 and facs[0]["facility_id"] == "865247" and facs[0]["county"] == "Indiana"
    assert h.parse_efacts_page_count(rd("efacts_facility_search.html")) == (1, 1)
    auths = h.parse_efacts_facility_auths(rd("efacts_single_facility.html"))
    assert len(auths) == 5 and auths[0]["permit_no"] == "PA0005037" and auths[0]["received"] == "1997-12-22"
    sr = h.parse_efacts_auth_search(rd("efacts_auth_search.html"))
    assert len(sr) == 12 and sr[0]["type"] == "Major Facility Operating Permit" and sr[0]["status"] == "Withdrawn"


def test_allegheny_county_page_and_notice():
    page = h.parse_achd_page(rd("achd_notices_page.html"))
    assert page[0]["number"] == "281" and page[0]["date"] == "2026-11-14" and page[0]["url"].endswith(".pdf")
    notice = h.parse_achd_notice(rd("achd_notice_281.txt"))
    assert len(notice) == 21 and notice[0]["permit"] == "0011-I002a" and "BLAWNOX" in notice[0]["company"]
    assert all(n["section"] for n in notice)


def test_philadelphia_page():
    docs = h.parse_ams_page(rd("ams_notices_page.html"))
    assert docs and docs[0]["url"].startswith("https://www.phila.gov/media/") and docs[0]["date"] == "2026-05-14"


def test_echo_rows():
    rows = h.parse_echo(json.loads(rd("echo_pa_4911.json")))
    assert len(rows) == 6 and rows[0]["name"].startswith("ALLEGHENY ENERGY SUPPLY") and rows[0]["county"] == "Allegheny"


def test_name_terms_and_match():
    assert "homer city" in h.name_terms("Homer City Generating Station")
    fac = h.new_fac("p1", "Homer City Generation LP", "Pennsylvania Bulletin air quality notice", county="Indiana")
    mp, ml, mo = h.match(fac, PLANTS)
    assert [p["id"] for p in mp] == ["L1"]


def test_doc_facts_coordinates():
    f = h.doc_facts("The site is located at latitude 40.5120, -79.1690 in Indiana County. Four natural gas-fired turbines rated at 400 MW each.")
    assert any("400 MW" in s for s in f["megawatts"]) and f["counts"] is not None and f["location"]


def test_facilities_json_contract(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "WORK", tmp_path / "work")
    facs = {}
    h.fold(facs, h.new_fac("p-32-00055", "Homer City Generation LP", "Pennsylvania Bulletin air quality notice", company="Homer City Redevelopment"))
    h.fold(facs, h.new_fac("p-x", "Skyline Data Center LLC", "Pennsylvania Bulletin air quality notice"))
    h.fold(facs, h.new_fac("p-y", "Mountain Bakery", "Pennsylvania Bulletin air quality notice"))
    data = h.write_outputs(facs, PLANTS, tmp_path / "harvest", "2026-12-10", 5, True)
    for k in ("harvested", "matches", "leads", "owners", "unmatched", "matched"):
        assert k in data
    assert data["matches"]["L1"]["facilities"][0]["key"] == "p-32-00055"
    assert "p-x" in [u["key"] for u in data["unmatched"]]
    assert (tmp_path / "work" / "L1.md").exists()


def test_offline_net_returns_nothing():
    n = h.Net(offline=True)
    assert n.page("https://example.com") is None


def test_permit_documents_listing_and_collect():
    docs = h.parse_permit_docs(rd("permit_documents_listing.html"))
    assert len(docs) == 17 and docs[0]["permit"] == "06-03069" and docs[0]["base"] == "06-03069" and "%5B06-03069%5D" in docs[0]["url"]
    assert docs[0]["date"] == "2026-12-09" and docs[0]["version"] == 1

    class FakeNet:
        def page(self, url):
            return rd("permit_documents_listing.html")
    facs = {}
    h.fold(facs, h.new_fac("b1", "Home Plant LP", "Pennsylvania Bulletin air quality notice", permits=[{"number": "06-03069", "type": "plan approval", "status": "notice", "step": ""}],
                           equipment=["2 combustion turbines"]))
    plants = [{"id": "L9", "name": "Home Plant", "terms": h.name_terms("Home Plant"), "owner": "", "county": "Berks", "city": ""}]
    assert h.collect_permit_docs(FakeNet(), facs, plants) >= 1
    assert facs["b1"]["docs"][0]["url"].endswith("_Issued_v1.pdf")
