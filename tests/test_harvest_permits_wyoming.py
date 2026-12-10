"""Offline tests for scopes/us-wy/harvest_permits.py on saved Open Air, GovDelivery and Drive pages."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-wy", "harvest_permits")
FIX = Path(__file__).parent / "fixtures" / "harvest_wy"


def page(name):
    return (FIX / name).read_bytes().decode("cp1252", "replace")


def test_results_page_one_and_paging():
    p = page("results_p1.html")
    rows = h.parse_results(p)
    assert len(rows) == 25
    assert rows[0]["id"] == "F000135" and rows[0]["name"] == "Osage Power Plant"
    assert rows[0]["county"] == "Weston" and rows[0]["source"] == "t0:_idJsp42:0:_idJsp44"
    assert h.next_start(p) == "26"
    assert len(h.parse_results(page("results_p2.html"))) == 14
    assert h.next_start(page("results_p2.html")) == ""


def test_profile_and_nav():
    p = page("profile.html")
    prof = h.parse_profile(p)
    assert "664 MW" in prof["description"] and "\x00" not in prof["description"]
    assert prof["class"] == "Title V" and prof["status"] == "Not Yet Installed"
    assert prof["point"] == "41.02109, -104.82319" and prof["plss"] == "S7-T12N-R66W"
    nav = h.nav_sources(p)
    assert nav["Applications"] == "facilityProfile:11:_idJsp13" and nav["Permits"] == "facilityProfile:13:_idJsp13"


def test_applications():
    apps = h.parse_applications(page("applications.html"))
    assert apps[0]["number"] == "A0019999" and apps[0]["received"] == "2026-08-06"
    assert apps[0]["permits"] == ["P0041300"]


def test_permits_and_links():
    perms = h.parse_permits(page("permits.html"))
    assert [p["number"] for p in perms][0] == "P0040709"
    assert perms[0]["program"] == "NSR" and perms[0]["applications"][0] == "A0018916"
    kinds = [lk["kind"] for lk in perms[0]["links"]]
    assert "Analysis - PDF" in kinds
    assert all(lk["url"].startswith("https://openair.wyo.gov/filestore/") and ":443" not in lk["url"] for lk in perms[0]["links"])
    picked = h.pick_links(perms, 4)
    assert picked and all("comment" not in lk["kind"].lower() for lk in picked)


def test_rss_notices():
    items = h.parse_rss((FIX / "rss_air.xml").read_text())
    assert len(items) == 4
    first = items[0]
    assert first["facility_ids"] and first["applications"] and first["link"].startswith("https://content.govdelivery.com/")
    assert len(first["date"]) == 10


def test_drive_folders():
    d = h.parse_drive((FIX / "drive_isd.html").read_text())
    assert len(d) == 12 and d[0]["kind"] == "folder" and d[0]["id"]
    assert any("Laramie River Station" in x["title"] for x in d)
    assert h.isd_year("1975-03 Laramie River Station") == ("1975", "Laramie River Station")


def test_matching():
    plant = {"id": "L1", "name": "Cheyenne Power Hub", "county": "Laramie", "name_words": h.words("Cheyenne Power Hub")}
    f = h.new_fac({"id": "F032395", "name": "Cheyenne Power Hub", "county": "Laramie"})
    other = h.new_fac({"id": "F000135", "name": "Osage Power Plant", "county": "Weston"})
    assert [x[0]["key"] for x in h.match(plant, [f, other])] == ["F032395"]
    assert h.is_power(other) and not h.is_power(h.new_fac({"id": "F1", "name": "Smith Oil Well Battery"}))
