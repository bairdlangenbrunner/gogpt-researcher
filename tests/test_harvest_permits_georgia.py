"""Offline tests for scopes/us-ga/harvest_permits.py: the EPD Air Permit Search parsers (facility list, result rows), the weekly public advisory
parser, the paMMYY-N address pattern, county codes, the equipment lines of a permit and narrative, plant matching, and the contract test that the
facilities.json it writes loads in data_center_fleets and build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ga", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_ga"


def test_facility_list_and_result_rows():
    page = (FX / "epd_search_qts.html").read_text()
    facs = h.parse_facility_list(page)
    assert {"id": "113-00073", "name": "QTS Fayetteville I, LLC"} in facs and len(facs) == 3
    total, rows = h.parse_results(page)
    assert total >= 3 and len(rows) >= 3
    r = rows[0]
    assert r["fid"] == "113-00073" and r["sic"] == "7374" and r["issued"] == "2024-10-17" and r["op"] == "29366" and r["narrative"] == "29366"
    assert h.permit_url(r["op"]) == "https://air.gaepd.org/Permits/View/OP-29366"
    assert h.narrative_url(r["narrative"]).endswith("/ON-29366")
    assert h.parse_results("<html></html>") == (0, []) and h.parse_facility_list("") == []


def test_county_codes_follow_the_federal_numbers():
    assert len(h.COUNTY_NAMES) == 159 and len(h.COUNTY_CODES) == 159
    got = {fid: h.county_of(fid) for fid in ("097-00102", "113-00073", "149-00001", "297-00040", "103-00012", "121-00969", "217-00080",
                                            "207-00042", "263-00013", "015-00011", "077-00001", "205-00044", "089-00001")}
    assert got == {"097-00102": "Douglas", "113-00073": "Fayette", "149-00001": "Heard", "297-00040": "Walton", "103-00012": "Effingham",
                   "121-00969": "Fulton", "217-00080": "Newton", "207-00042": "Monroe", "263-00013": "Talbot", "015-00011": "Bartow",
                   "077-00001": "Coweta", "205-00044": "Mitchell", "089-00001": "DeKalb"}
    assert h.county_of("bad") == ""


def test_public_advisory_applications():
    apps = h.parse_advisory((FX / "epd_advisory.txt").read_text())
    by = {a["facility"]: a for a in apps}
    assert by["Richmond Hill Facility"]["application"] == "29975" and by["Richmond Hill Facility"]["county"] == "Bryan"
    assert "nickel refinery" in by["Richmond Hill Facility"]["reason"]
    assert by["Golden Peanut Co., LLC"]["county"] == "Terrell"
    tv = [a for a in apps if "Title V" in a["section"]]
    assert any(a["facility"].startswith("Chaparral Robalo") and a["notice_type"] == "Proposed Permit" for a in tv)
    assert h.parse_advisory("None") == []


def test_notice_address_pattern():
    urls = dict(h.advisory_urls("2026-11-01", None))
    assert urls["pa1126-1"] == "https://epd.georgia.gov/document/document/pa1126-1/download"
    assert "pa1226-2a" in urls and "pa0126-1" not in urls


def test_equipment_lines_from_a_permit_and_narrative():
    f = h.doc_facts((FX / "epd_narrative_qts.txt").read_text() + (FX / "epd_permit_qts.txt").read_text())
    assert any("Caterpillar" in x for x in f["maker_model"])
    assert any("diesel-fired emergency generators" in x for x in f["project"] + f["equipment"])
    assert any("MWe" in x for x in f["sizes"]) and any("EG001 through EG235" in x for x in f["counts"] + f["equipment"])


def test_matching_and_power_filter():
    plants = [{"id": "L100001083307", "name": "QTS Fayetteville I Data Center power station", "owners": "", "city": "Fayetteville",
               "county": "Fayette", "status": "construction"},
              {"id": "L100000402160", "name": "Talbot County Energy power station", "owners": "", "city": "Box Springs", "county": "Talbot",
               "status": "operating"}]
    assert h.match_facility(plants[0], "113-00073", "QTS Fayetteville I, LLC") == "facility ID checked by hand"
    assert "pattern" in h.match_facility(plants[1], "999-00001", "Talbot Energy Facility II")
    assert h.match_facility(plants[1], "113-00073", "QTS Fayetteville I, LLC") == ""
    assert h.is_power("Vantage Data Centers GA2, LLC") and h.is_power("Some Plant", "7374") and not h.is_power("Robinson Paving Company - Asphalt Plant")


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    page = (FX / "epd_search_qts.html").read_text()
    _, rows = h.parse_results(page)
    groups = h.group_permits(rows)
    plants = [{"id": "L100000402160", "name": "Talbot County Energy power station", "owners": "", "city": "Box Springs", "county": "Talbot",
               "status": "operating"}]
    names = {f["id"]: f["name"] for f in h.parse_facility_list(page)}
    apps = h.parse_advisory((FX / "epd_advisory.txt").read_text())
    for a in apps:
        a.update({"advisory": "pa0126-1", "url": "https://epd.georgia.gov/document/document/pa0126-1/download"})
    text = (FX / "epd_narrative_qts.txt").read_text()

    def fake_fetch(url, path):
        return text, "read"
    hv = tmp_path / "batches" / "us-ga" / "harvest"
    out = tmp_path / "permits"
    index = h.run(plants, groups, apps, names, out, hv, "2023-01-01", "2026-12-10", fetch=fake_fetch)
    assert index["plants"]["L100000402160"]["facilities"] == ["263-00013"] and "113-00073" in index["unmatched"]
    assert "263-00013" in (out / "L100000402160.md").read_text()
    assert "QTS Fayetteville I" in (out / "_unmatched.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    qts = next(f for f in fac["unmatched"] if f["name"].startswith("QTS"))
    assert qts["codes"] == ["7374"] and qts["county"] == "Fayette" and qts["docs"][0]["url"].startswith("https://air.gaepd.org/Permits/View/")
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-ga"})
    assert sites is not None and any(s["name"].startswith("QTS") and s["permits"] for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)


def test_refused_addresses_switch_to_fallback_routes(tmp_path, monkeypatch):
    """Three refused addresses in a row stop the live-site back-off; the notice then comes from the fallback route. No network."""
    class R:
        status_code = 403
        content = b"challenge"
    calls = []
    monkeypatch.setattr(h.SESSION, "get", lambda url, timeout=0: calls.append(url) or R())
    monkeypatch.setattr(h.time, "sleep", lambda s: None)
    monkeypatch.setattr(h, "_refused_in_row", 0)
    assert [h.get_notice(f"u{i}")[0] for i in range(3)] == [403, 403, 403]
    assert h.get_notice("u4") == (403, None) and len(calls) == 3  # no fourth request
    monkeypatch.setattr(h, "chrome_copy", lambda url: (0, None))
    monkeypatch.setattr(h, "wayback_copy", lambda url: (b"%PDF-1.4 x", "https://web.archive.org/web/2023/" + url))
    st, data, route, snap = h.get_notice_fallback("u5")
    assert (st, route) == (200, "wayback") and data.startswith(b"%PDF") and snap.endswith("u5")
    monkeypatch.setattr(h, "chrome_copy", lambda url: (200, b"%PDF-1.4 y"))
    assert h.get_notice_fallback("u6")[2] == "chrome"
    # a 404 still counts as "no such notice" and resets the run
    R.status_code = 404
    monkeypatch.setattr(h, "_refused_in_row", 2)
    assert h.get_notice("u7") == (404, None) and h._refused_in_row == 0
    monkeypatch.setattr(h, "chrome_copy", lambda url: (404, None))
    monkeypatch.setattr(h, "wayback_copy", lambda url: (None, None))
    assert h.get_notice_fallback("u8")[:2] == (404, None)
