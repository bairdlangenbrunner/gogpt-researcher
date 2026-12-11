"""Offline tests for scopes/us-ri/harvest_permits.py and ri_lib.py: the DEM operating permit, preconstruction, notice, Major Source
Listing and ePlover parsers on saved pages, plant matching (two plants can share a facility), and the contract test that the
facilities.json it writes loads in data_center_fleets and build_state_brief. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ri", "harvest_permits")
R = h.R
FX = Path(__file__).parent / "fixtures" / "harvest_ri"
PLANTS = [
    {"id": "L100000402155", "name": "Ocean State power station", "city": "Harrisville", "county": "Providence", "owners": "", "statuses": {"operating"}, "plan": False},
    {"id": "L100000401591", "name": "Ocean State power station II", "city": "Harrisville", "county": "Providence", "owners": "", "statuses": {"operating"}, "plan": False},
    {"id": "L100000401898", "name": "Manchester Street power station", "city": "Providence", "county": "Providence", "owners": "", "statuses": {"operating"}, "plan": False},
]


def rd(n):
    return (FX / n).read_text(errors="ignore")


def test_operating_permits_table():
    rows = {r["number"]: r for r in R.parse_operating_permits(rd("dem_operating_sample.html"))}
    osp = rows["RI-15-12"]
    assert osp["name"] == "Ocean State Power" and osp["type"] == "Power Plant" and osp["issued"] == "2001-04-13" and osp["renewed"] == "2012-12-20"
    assert osp["url"] == "https://dem.ri.gov/programs/benviron/air/opperms/osp.pdf"
    assert rows["RI-xx-xx"]["url"] == "" and rows["RI-xx-xx"]["issued_note"] == "Permit not yet issued"
    assert rows["RI-22-13"]["name"].startswith("Dominion Energy Manchester Street")


def test_preconstruction_year_page_and_index():
    rows = R.parse_precon_year(rd("dem_precon_year_sample.html"))
    assert rows[0]["company"] == "Landmark Medical Center" and rows[0]["town"] == "Woonsocket" and rows[0]["approval"] == "GPEG-273"
    assert rows[0]["issued"] == "2016-09-26" and "1214 HP emergency generator" in rows[0]["description"] and rows[0]["url"].endswith("gpeg273.pdf")
    idx = R.parse_precon_index('<a href="/programs/benviron/air/preperms/mjrlist.pdf">x</a><a href="/programs/air/preconstruction-permits/preperms-2016.php">y</a>')
    assert idx["years"][2016].endswith("preperms-2016.php") and idx["major_list"].endswith("mjrlist.pdf")


def test_major_list_and_notices_and_plover():
    major = {m["number"]: m for m in R.parse_major_list(rd("mjrlist_sample.txt"))}
    assert major["RI-PSD-1"]["company"] == "Ocean State Power" and major["RI-PSD-1"]["issued"] == "1988-12-13"
    n = R.parse_oar_notices(rd("dem_oar_notices_sample.html"))
    assert n[0]["posted"] == "2026-12" and n[0]["url"].startswith("https://dem.ri.gov/sites/")
    hits = R.parse_plover_results(rd("plover_results_sample.html"))
    assert hits[0] == {"id": "895", "name": "OCEAN STATE POWER", "street": "1575 SHERMAN FARM RD", "city": "BURRILLVILLE"}
    fac = R.parse_plover_facility(rd("plover_facility_sample.html"))
    assert fac["name"] == "OCEAN STATE POWER" and fac["programs"][0]["program"] == "Emissions Inventory"


def test_two_plants_share_one_facility():
    rules = h.L.resolve_rules(PLANTS, h.RULES)
    assert sorted(h.plants_of(rules, "Ocean State Power")) == ["L100000401591", "L100000402155"]
    assert h.plants_of(rules, "Ocean State Power Dam") == []
    assert h.plants_of(rules, "Dominion Energy Manchester Street, Inc.") == ["L100000401898"]


def fake_op(row, folder):
    return [{"name": f"Operating permit {row['number']}", "url": row["url"], "date": row["renewed"], "state": "read",
             "facts": {"sizes": ["254 MW"], "equipment": ["two combustion turbines"]}}] if row["url"] else []


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    operating = R.parse_operating_permits(rd("dem_operating_sample.html"))
    major = R.parse_major_list(rd("mjrlist_sample.txt"))
    precon = [dict(r, year=2016) for r in R.parse_precon_year(rd("dem_precon_year_sample.html"))]
    precon.append({"company": "Example Data Center LLC", "town": "Cranston", "approval": "2999", "issued": "2016-05-01", "year": 2016, "url": "", "description": "Installation of four 2000 kW emergency generators."})
    hits = [{"id": "895", "name": "OCEAN STATE POWER", "street": "1575 SHERMAN FARM RD", "city": "BURRILLVILLE", "power": True,
             "info": {"programs": [{"program": "Pre-Construction", "project": "PCMIN-OCEANSTATE 21", "status": "Complete", "permit": "RI PSD 1"}]}}]
    echo = [{"name": "Manchester Street Station", "street": "300 Manchester St", "city": "Providence", "county": "Providence", "status": "Operating", "naics": "221112", "afids": [], "lat": None, "lon": None}]
    hv = tmp_path / "batches" / "us-ri" / "harvest"
    out = tmp_path / "permits"
    by_plant = h.run(operating, major, precon, R.parse_oar_notices(rd("dem_oar_notices_sample.html")), [], hits, echo, PLANTS, out, hv, stamp="2026-12-10",
                     fetch_op=fake_op, fetch_pc=lambda r, f: [])
    assert len(by_plant["L100000402155"]["op"]) == 1 and len(by_plant["L100000401591"]["op"]) == 1 and len(by_plant["L100000401898"]["echo"]) == 1
    text = (out / "L100000402155.md").read_text()
    assert "RI-15-12" in text and "PCMIN-OCEANSTATE 21" in text and "RI-PSD-1" in text
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac) and fac["matched"]
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    assert any(u["name"] == "Example Data Center LLC" for u in fac["unmatched"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-ri"})
    assert sites is not None and any(s["name"].startswith("Example Data Center") for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
