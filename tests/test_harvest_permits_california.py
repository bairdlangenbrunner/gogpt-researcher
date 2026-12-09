"""Offline tests for scopes/us-ca/harvest_permits.py: the Bay Area script tables (list rows, Recent Permit Applications rows, notice
documents, table ids on the page), South Coast FIND answers, San Joaquin Valley DataTables answers and notice cards, the Sacramento
notices page, ECHO rows, plant name matching, folding and the facilities.json contract that build_state_brief.py --harvest and
data_center_fleets.py read. No network. Fixtures in tests/fixtures/harvest_ca/ are saved copies of the live answers (2026-12-08)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ca", "harvest_permits")
cc = load_scope_module("us-ca", "ca_common")
FIX = Path(__file__).parent / "fixtures" / "harvest_ca"


def rd(name):
    return (FIX / name).read_text()


def jx(name):
    return json.loads(rd(name))


def test_bay_table_ids_found_on_page():
    tabs = h.bay_tables(rd("bay_page.html"))
    assert tabs and tabs[0][0].startswith("Public Notices - Permit Applications") and tabs[0][1] == "d124cc30-cb97-4454-8d3c-f7c4ad7d9d1b"
    assert tabs[0][2].startswith("{EEE55BD5") and tabs[0][3].lstrip("-").isdigit()


def test_bay_notice_rows():
    rows = h.parse_bay_rows(jx("bay_notices.json"), "Public Notices - Permit Applications - 2026")
    assert rows[0]["plant_number"].startswith("FID") and rows[0]["date"] == "2026-12-04" and rows[0]["notice_url"].startswith("https://www.baaqmd.gov/en/Permits/")
    assert rows[0]["status"] == "on public notice" and "<" not in rows[0]["description"]


def test_bay_recent_application_rows():
    rows = h.parse_bay_rows(jx("bay_recent_apps.json"))
    r = rows[0]
    assert r["application"] and r["application_name"] and r["table"] == "Recent Permit Applications" and "(" not in r["name"] and r["date"].startswith("2026")


def test_bay_notice_documents():
    docs = h.parse_bay_notice(jx("bay_notice_docs.json"))
    assert docs and docs[0]["url"].startswith("https://www.baaqmd.gov/~/media/files/engineering/public-notices/") and "Evaluation" in docs[0]["name"]
    assert "&amp;" not in docs[0]["url"]


def test_find_search_detail_and_equipment():
    hits = h.parse_find_search(rd("find_search.html"))
    assert hits[0]["id"] == "115394" and hits[0]["name"] == "AES ALAMITOS, LLC" and hits[0]["status"] == "ACTIVE"
    d = h.parse_find_detail(rd("find_detail.html"))
    assert d["sic"] == "4911" and d["address"].startswith("690 N STUDEBAKER RD") and d["status"] == "Active"
    eq = h.parse_find_equipment(rd("find_equip.html"))
    assert len(eq) >= 3 and eq[0]["application"] == "339161" and eq[0]["permit"] == "F14812" and eq[0]["issued"] == "1998-07-09" and eq[0]["type"] == "Basic"


def test_sjv_facilities_documents_and_notices():
    fac = h.parse_sjv_facilities(jx("sjv_fac4911.json"))
    assert fac[0]["id"] == "C-10146" and fac[0]["sic"] == "4911" and fac[0]["city"] == "HANFORD"
    perms = h.parse_sjv_permits(jx("sjv_docs.json"))
    assert perms[0]["id"] == "N-10238-1-2" and "ENCHANTED ROCK" in perms[0]["equipment"] and perms[0]["status"] == "Permit to Operate"
    cards = h.parse_sjv_notices(rd("sjv_notices.html"))
    assert len(cards) == 4 and all(c["date"].startswith("2026") and c["text"] for c in cards)
    assert any(c["facility_ids"] and "NOTICE IS HEREBY GIVEN" in c["text"] for c in cards)


def test_sac_notices_by_category():
    rows = h.parse_sac_notices(rd("sac_notices.html"))
    assert len(rows) == 6 and rows[-1]["category"] == "Permit Applications" and "Application 28330" in rows[-1]["title"]
    assert rows[0]["url"].startswith("https://www.airquality.org/About-Us/News-Notices/News-Notices-Details?UniqueID=") and rows[0]["category"] == "BACT Determinations"


def test_echo_rows():
    rows = h.parse_echo(jx("echo.json"))
    assert len(rows) == 3 and rows[0]["name"] == "AES ALAMITOS STATION, LLC" and rows[0]["city"] == "LONG BEACH"


def test_fold_merges_by_key_and_keeps_both_sources():
    facs = {}
    a = h.new_fac("k1", "Plant A", "Bay Area Air District", hint="")
    b = h.new_fac("k1", "Plant A", "Bay Area Air District", hint="engines", city="San Jose")
    b["applications"].append({"number": "1"})
    h.fold(facs, a)
    h.fold(facs, b)
    assert len(facs) == 1 and facs["k1"]["hint"] == "engines" and facs["k1"]["city"] == "San Jose" and facs["k1"]["applications"] == [{"number": "1"}]


def test_outputs_and_contract(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "PERMITS", tmp_path / "permits")
    plants = [{"id": "L1", "name": "Mariposa Energy Project", "terms": cc.name_terms("Mariposa Energy Project"), "owner": "", "county": "", "city": "", "units": 4, "mw": 200}]
    facs = {}
    h.fold(facs, h.new_fac("bay-1", "Mariposa Energy, LLC", "Bay Area Air District", hint="NOx Catalyst Upgrade"))
    h.fold(facs, h.new_fac("bay-2", "Amazon SSJ1 Milpitas 332", "Bay Area Air District", hint="Emergency Standby Diesel Engines"))
    h.fold(facs, h.new_fac("bay-3", "Joe's Bakery", "Bay Area Air District", hint="Oven"))
    h.fold(facs, h.new_fac("bay-4", "Laurelwood Data Center", "Bay Area Air District"))
    data = h.write_outputs(facs, plants, tmp_path / "harvest", "2026-12-08", 9, True)
    assert "L1" in data["matches"] and data["leads"]["laurelwood"] == ["bay-4"]
    assert [u["name"] for u in data["unmatched"]] == ["Amazon SSJ1 Milpitas 332"]
    on_disk = json.loads((tmp_path / "harvest" / "facilities.json").read_text())
    assert set(on_disk) >= {"harvested", "complete", "matches", "leads", "unmatched", "matched", "calls"}
    assert (tmp_path / "permits" / "L1.md").exists() and "Amazon SSJ1" in (tmp_path / "permits" / "_unmatched.md").read_text()
    for f in on_disk["matched"] + on_disk["unmatched"]:
        assert {"key", "name", "source", "permits", "applications", "docs", "equipment"} <= set(f)


def test_find_search_keeps_every_facility_on_the_page():
    html = ("<div><span>182345</span> Facility Name <b>CORESITE REAL ESTATE 900 N ALAMEDA</b> Facility Address: 900 N ALAMEDA ST, LOS ANGELES, CA 90012 Status: Active</div>"
            "<div><span>190001</span> Facility Name <b>CORESITE REAL ESTATE 624 S GRAND</b> Facility Address: 624 S GRAND AVE, LOS ANGELES, CA 90017 Status: Active</div>")
    hits = h.parse_find_search(html)
    assert [x["id"] for x in hits] == ["182345", "190001"]
