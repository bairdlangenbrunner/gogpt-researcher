"""Offline tests for scopes/us-nh/harvest_permits.py and nh_lib.py: the NHDES news feed and notice page parsers, the NHEnviro site and permit
parsers, plant matching, and the contract test that the facilities.json it writes loads in data_center_fleets and build_state_brief. No network.
Fixtures in tests/fixtures/harvest_nh/ are saved copies of the live data calls (2026-12-10)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nh", "harvest_permits")
H = h.H
FX = Path(__file__).parent / "fixtures" / "harvest_nh"
PLANTS = [
    {"id": "L100000401928", "name": "Essential Power Newington station", "city": "Newington", "county": "Rockingham", "owners": "", "statuses": {"operating"}, "plan": False},
    {"id": "L100000401986", "name": "Granite Ridge power station", "city": "Londonderry", "county": "Rockingham", "owners": "", "statuses": {"operating"}, "plan": False},
    {"id": "L100000407407", "name": "Newington power station", "city": "Newington", "county": "Rockingham", "owners": "", "statuses": {"operating"}, "plan": False},
]


def rd(name):
    return (FX / name).read_text(encoding="utf-8", errors="replace")


def test_news_feed_rows():
    rows = H.parse_news(rd("des_news_air.json"))
    assert len(rows) == 7
    sea = next(r for r in rows if "Seabrook" in r["title"])
    assert sea["posted"] == "2026-10-02" and sea["url"].startswith("https://www.des.nh.gov/news-and-media/") and sea["category"] == "Air"
    assert H.parse_news("not json") == []


def test_notice_page_facts():
    p = H.parse_notice_page(rd("des_notice_burgess.html"))
    assert p["rule"] == "Env-A 622.02" and p["interest_id"] == "3300790137" and p["posted"] == "2026-11-05"
    assert p["applicant"].startswith("Burgess Biopower") and any("75" in s for s in p["sizes"]) and any("boiler" in s for s in p["equipment"])


def test_nhenviro_parsers():
    sites = H.parse_sites(rd("nhenviro_search.json"))
    assert [s["name"] for s in sites][0] == "PSNH Schiller Station" and sites[0]["city"] == "PORTSMOUTH"
    perms = H.parse_permits(rd("nhenviro_permits.json"))
    assert perms[0]["number"] == "AoT-0127" and perms[0]["effective"] == "2010-05-28" and perms[0]["status"] == "Expired"
    assert H.parse_sites("") == [] and H.parse_permits("<html>") == []
    body = H.search_body("Granite Ridge")["insertUpdateList"][0]
    assert body["searchTerm"] == "Granite Ridge" and body["latitudeMin"] == "42.69"
    assert "queryParams=%7B%22filter%22" in H.wsl_params([{"id": "1"}])


def test_plant_matching_rules():
    rules = h.NE.resolve_rules(PLANTS, H.RULES)
    assert h.NE.plant_of(rules, "GRANITE RIDGE ENERGY, LLC", "Londonderry") == "L100000401986"
    assert h.NE.plant_of(rules, "GSP NEWINGTON LLC", "Newington") == "L100000407407"
    assert h.NE.plant_of(rules, "NEWINGTON ENERGY", "Newington") == "L100000401928"
    assert h.NE.plant_of(rules, "ACLARA METERS LLC", "Somersworth") == ""


def test_run_writes_files_and_contract(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    notices = H.parse_news(rd("des_news_air.json"))
    pages = {n["url"]: H.parse_notice_page(rd("des_notice_burgess.html")) for n in notices if "Burgess" in n["title"]}
    sites = [{"site_id": "1", "name": "Granite Ridge Energy", "city": "LONDONDERRY", "point": "", "permits": [{"number": "AoT-1", "category": "AoT", "status": "Active", "effective": "2020-01-01", "expires": ""}]}]
    echo = [{"name": "Example Data Center Campus", "street": "1 Example Rd", "city": "Nashua", "county": "Hillsborough", "status": "Operating", "naics": "518210", "afids": [], "lat": None, "lon": None},
            {"name": "GRANITE RIDGE ENERGY, LLC", "street": "100 Pillsbury Rd", "city": "Londonderry", "county": "Rockingham", "status": "Operating", "naics": "221112", "afids": [], "lat": None, "lon": None}]
    hv = tmp_path / "batches" / "us-nh" / "harvest"
    out = tmp_path / "permits"
    by_plant = h.run(notices, pages, sites, echo, PLANTS, out, hv, stamp="2026-12-10")
    assert len(by_plant["L100000401986"]["sites"]) == 1 and len(by_plant["L100000401986"]["echo"]) == 1
    assert "AoT-1" in (out / "L100000401986.md").read_text()
    assert "No public notice or NHEnviro air file matched" in (out / "L100000401928.md").read_text()
    assert "Burgess" in (out / "_unmatched.md").read_text() and (out / "index.json").exists()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac) and fac["unmatched"]
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites_dc = d.facilities_from_harvest({"tag": "us-nh"})
    assert sites_dc is not None and any(s["name"].startswith("Example Data Center") for s in sites_dc)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(hv)
    assert isinstance(tasks, dict)
