"""Offline tests for scopes/us-al/harvest_permits.py: the ADEM eFile result and applications parsers, the notice, Jefferson County and Huntsville
parsers, county codes, plant matching, the paging loop of the eFile session, and the contract test that the facilities.json it writes loads in
data_center_fleets and build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-al", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_al"


def test_efile_result_rows():
    total, rows = h.parse_results((FX / "adem_results.html").read_text())
    assert total == 382 and len(rows) == 7
    r = rows[0]
    assert r["master"] == "547" and r["permit"] == "503-1001" and r["type"] == "T5PERM" and r["date"] == "2026-12-03" and r["county"] == "MOBILE"
    assert r["url"] == "https://lf.adem.alabama.gov/WebLink/ElectronicFile.aspx?docid=106044266&dbid=0"
    assert h.parse_results("<html></html>") == (0, [])
    assert h.county_code_of("503-1001") == "" and h.county_code_of("097-0010") == "MOBILE" and h.county_code_of("bad") == ""


def test_other_readers():
    apps = h.parse_applications((FX / "adem_applications.html").read_text())
    assert len(apps) == 6 and apps[-1]["master"] == "64500" and apps[-1]["county"] == "MADISON"
    notes = h.parse_notice_links((FX / "adem_notices.html").read_text())
    assert notes and all(n["url"].startswith("https://adem.alabama.gov/sites/default/files/") for n in notes)
    jf = h.parse_jcdh_facilities((FX / "jcdh_facilities.html").read_text())
    assert jf[0]["name"].startswith("PGP Operating") and jf[0]["fac"] == "3584" and jf[0]["city"] == "Hueytown"
    jn = h.parse_jcdh_notices((FX / "jcdh_notices.html").read_text())
    assert jn[0]["name"] == "National Fuel Production, LLC" and jn[0]["begin"] == "11/18/26" and len(jn[0]["links"]) == 3
    hs = h.parse_huntsville(json.loads((FX / "huntsville_layer.json").read_text()))
    assert hs[0]["objectid"] == 156 and hs[0]["id"] == "P418" and hs[0]["type"] == "SMOP"


def test_paging_stops_at_the_since_date():
    total, rows = h.parse_results((FX / "adem_results.html").read_text())
    pages = ["<form><input type='hidden' name='__VIEWSTATE' value='x'/></form>"]
    ef = h.Efile(http=lambda method, url, data: pages[0] if method == "GET" else (FX / "adem_results.html").read_text(), pause=0)
    got = ef.collect(since="2026-12-01", max_pages=5, name="ALABAMA POWER")
    assert got and all(r["date"] >= "2026-12-01" for r in got)


def test_matching_and_power_filter():
    plants = [{"id": "L100000103776", "name": "Barry Steam Plant", "owners": "", "city": "Bucks", "county": "Mobile", "status": "operating"},
              {"id": "L100000402211", "name": "McWilliams power station", "owners": "", "city": "Gantt", "county": "Covington", "status": "operating"}]
    assert "pattern" in h.match_facility(plants[0], {"name": "PLANT BARRY", "county": "MOBILE"})
    assert "owner and county" in h.match_facility(plants[0], {"name": "ALABAMA POWER COMPANY", "county": "MOBILE"})
    assert h.match_facility(plants[0], {"name": "ALABAMA POWER COMPANY", "county": "COVINGTON"}) == ""
    assert "owner and county" in h.match_facility(plants[1], {"name": "POWERSOUTH ENERGY COOPERATIVE", "county": "COVINGTON"})
    assert h.is_power("Vantage Data Centers AL1, LLC") and h.is_power("Meta Platforms Huntsville") and not h.is_power("Robinson Paving Company")


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    _, rows = h.parse_results((FX / "adem_results.html").read_text())
    rows.append({"id": "999", "url": h.LF.format(id="999"), "master": "64500", "name": "META PLATFORMS DATA CENTER", "permit": "089-0001",
                 "county": "MADISON", "date": "2026-11-20", "type": "PSDA", "file": "64500 089-0001 089 11-20-2026 PSDA ENGINES"})
    plants = [{"id": "L100000103776", "name": "Barry Steam Plant", "owners": "", "city": "Bucks", "county": "Mobile", "status": "operating"}]
    apps = h.parse_applications((FX / "adem_applications.html").read_text())
    hsv = h.parse_huntsville(json.loads((FX / "huntsville_layer.json").read_text()))
    hsv.append({"objectid": 9, "type": "Minor", "id": "P441", "name": "DC Blox, LLC", "address": "333 Diamond Dr NW"})
    text = "The application proposes 40 diesel-fired emergency generators of 2.5 MW each. Caterpillar 3516 engines."
    hv = tmp_path / "batches" / "us-al" / "harvest"
    out = tmp_path / "permits"
    by_plant, leads = h.run(plants, rows, apps, [], {"notices": [], "facilities": []}, hsv, out, hv, "2023-01-01", "2026-12-10",
                            fetch=lambda url, path: (text, "read"))
    assert [f["id"] for f, _ in by_plant["L100000103776"]] == ["547"] and any(f["id"] == "64500" for f in leads)
    assert "547" in (out / "L100000103776.md").read_text() and "META PLATFORMS" in (out / "_unmatched.md").read_text()
    assert "DC Blox" in (out / "_applications.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    meta = next(f for f in fac["unmatched"] if f["name"].startswith("META"))
    assert meta["county"] == "Madison" and meta["docs"][0]["url"].startswith("https://lf.adem.alabama.gov/")
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-al"})
    assert sites is not None and any(s["name"].startswith("META") for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
