"""Offline tests for scopes/us-ct/harvest_permits.py: the DEEP Title V page and public notice parsers on saved pages, plant matching, and
the contract test that the facilities.json it writes loads in data_center_fleets and build_state_brief. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ct", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_ct"
PLANTS = [
    {"id": "L100000402039", "name": "Kleen Energy Systems Project", "city": "Middletown", "county": "Middlesex", "owners": "", "statuses": {"operating"}, "plan": False},
    {"id": "L100000402042", "name": "Lake Road generating plant (CT)", "city": "Dayville", "county": "Windham", "owners": "", "statuses": {"operating"}, "plan": False},
    {"id": "L100000407451", "name": "GenConn Middletown power station", "city": "Middletown", "county": "Middlesex", "owners": "", "statuses": {"operating"}, "plan": False},
]


def facs():
    return h.parse_title_v((FX / "title_v_sample.html").read_text(errors="ignore"))


def test_title_v_page():
    f = {x["anchor"]: x for x in facs()}
    assert set(f) == {"Kleen", "LakeRoad", "Hampford"}
    k = f["Kleen"]
    assert k["name"] == "Kleen Energy Systems, LLC" and k["city"] == "Middletown"
    assert k["title_v"][0]["number"] == "104-0150-TV" and k["title_v"][0]["date"] == "2026-06-16"
    assert k["title_v"][0]["url"].startswith("https://portal.ct.gov/-/media/deep/air/permits/titlev/kleen_energy/")
    assert len(k["nsr"]) >= 2 and k["nsr"][0]["description"] == "Siemens Turbine #1" and k["nsr"][0]["date"] == "2026-03-13"
    assert f["Hampford"]["title_v"] and not f["Hampford"]["nsr"] or f["Hampford"]["title_v"]


def test_notices():
    rows = h.parse_notices((FX / "deep_notices_sample.html").read_text(errors="ignore"))
    assert len(rows) == 4
    assert rows[0]["title"] == "Ball and Socket Arts, Cheshire" and rows[0]["posted"] == "2026-12-07"
    assert rows[0]["url"].startswith("https://portal.ct.gov/deep/public-notices/")


def test_matching_rules_name_the_title_v_facility_not_the_town():
    rules = h.L.resolve_rules(PLANTS, h.RULES)
    assert h.L.plant_of(rules, "Kleen Energy Systems, LLC") == "L100000402039"
    assert h.L.plant_of(rules, "Lake Road Generating Company, LLC") == "L100000402042"
    assert h.L.plant_of(rules, "Hampford Research, Inc.") == ""
    assert h.L.plant_of(rules, "Middletown Power, LLC") == ""  # only plants in the list are matched; GenConn has no Title V entry


def fake_docs(fac, folder, limit):
    return [{"name": f"Title V permit {fac['title_v'][0]['number']}" if fac["title_v"] else "permit", "url": (fac["title_v"] or [{"url": "https://portal.ct.gov/x.pdf"}])[0]["url"],
             "date": "2026-06-16", "state": "read", "facts": {"sizes": ["2,425 MMBtu/hr (gas)"], "equipment": ["Siemens SGT6-5000F Combustion Turbine No.1"]}}]


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    notices = h.parse_notices((FX / "deep_notices_sample.html").read_text(errors="ignore"))
    echo = [{"name": "Example Data Center Campus", "street": "1 Example Rd", "city": "Windsor", "county": "Hartford", "status": "Operating", "naics": "518210", "afids": [], "lat": None, "lon": None},
            {"name": "Kleen Energy Systems LLC", "street": "100 Prospect Rd", "city": "Middletown", "county": "Middlesex", "status": "Operating", "naics": "221112", "afids": [], "lat": None, "lon": None}]
    hv = tmp_path / "batches" / "us-ct" / "harvest"
    out = tmp_path / "permits"
    by_plant = h.run(facs(), notices, echo, PLANTS, out, hv, docs_per=2, unmatched_docs=1, stamp="2026-12-09", fetch_docs=fake_docs)
    assert len(by_plant["L100000402039"]["facs"]) == 1 and len(by_plant["L100000402039"]["echo"]) == 1
    text = (out / "L100000402039.md").read_text()
    assert "104-0150-TV" in text and "Siemens Turbine #1" in text
    assert "No Title V permit is posted" in (out / "L100000407451.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac) and len(fac["matched"]) == 2
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-ct"})
    assert sites is not None and any(s["name"].startswith("Example Data Center") for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
