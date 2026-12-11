"""Offline tests for scopes/us-me/harvest_permits.py: the DEP license list, comment page and folder parsers on saved pages, plant matching,
and the contract test that the facilities.json it writes loads in data_center_fleets and build_state_brief. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-me", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_me"
PLANTS = [
    {"id": "L1", "name": "Westbrook energy center power plant", "city": "Westbrook", "county": "Cumberland", "owners": "", "statuses": {"operating"}, "plan": False},
    {"id": "L2", "name": "Androscoggin energy center", "city": "Jay", "county": "Franklin", "owners": "", "statuses": {"retired"}, "plan": False},
    {"id": "L3", "name": "Rumford power station", "city": "Rumford", "county": "Oxford", "owners": "", "statuses": {"operating"}, "plan": False},
]
TV = (FX / "tv_page_sample.html").read_text(errors="ignore")
MINOR = (FX / "minor_page_sample.html").read_text(errors="ignore")


def rows():
    return h.parse_license_list(TV, "titlev") + h.parse_license_list(MINOR, "minor")


def test_license_list_parsers():
    tv = h.parse_license_list(TV, "titlev")
    assert len(tv) == 12 and h.page_count(TV) == 9 and h.page_count(MINOR) == 15
    r = tv[0]
    assert r["facility"] == "Woodland Pulp LLC" and r["town"] == "Baileyville" and r["county"] == "Washington"
    assert r["url"].startswith("https://www.maine.gov/dep/ftp/AIR/licenses/titlev/") and len(r["date"]) == 10
    m = h.parse_license_list(MINOR, "minor")
    assert len(m) == 15 and m[-1]["facility"] == "York Hospital" and m[-1]["kind"] == "minor"
    assert h.iso_date("October 21, 2011") == "2011-10-21" and h.iso_date("") == ""


def test_group_and_power_flag():
    fake = [{"facility": "Rumford Power LLC", "county": "Oxford", "town": "Rumford", "number": "A-1", "url": "u1", "date": "2020-01-01", "kind": "titlev"},
            {"facility": "Rumford Power LLC (formerly Rumford Cogen)", "county": "Oxford", "town": "Rumford", "number": "A-2", "url": "u2", "date": "2024-01-01", "kind": "titlev"},
            {"facility": "York Hospital", "county": "York", "town": "York", "number": "A-3", "url": "u3", "date": "2020-01-01", "kind": "minor"}]
    fs = {f["key"]: f for f in h.group_facilities(fake)}
    assert len(fs) == 2 and fs["rumford power llc"]["licenses"][0]["number"] == "A-2"
    assert h.is_power(fs["rumford power llc"]) and not h.is_power(fs["york hospital"])


def test_matching_rules():
    rules = h.L.resolve_rules(PLANTS, h.RULES)
    assert h.L.plant_of(rules, "Westbrook Energy Center, LLC") == "L1"
    assert h.L.plant_of(rules, "JGT2 Redevelopment LLC") == "L2"
    assert h.L.plant_of(rules, "Rumford Power LLC") == "L3"
    assert h.L.plant_of(rules, "ND Paper Inc. (formerly Rumford Paper Company)") == ""


def test_comment_projects_and_folder_parsers():
    page = '<div id="page-body"><a href="http://www.maine.gov/dep/air/permits/comment.html?id=1">Draft Part 70 Renewal for Example Power LLC</a><a href="/dep/projects.html">Major Projects</a></div>'
    assert h.parse_comment_page(page) == [{"title": "Draft Part 70 Renewal for Example Power LLC", "url": "http://www.maine.gov/dep/air/permits/comment.html?id=1"}]
    proj = h.parse_projects('<div id="page-body"><a href="land/projects/jay-data/index.html">JGT2 Redevelopment, LLC, Data Center, Jay</a></div>')
    assert proj[0]["url"] == "https://www.maine.gov/dep/land/projects/jay-data/index.html"
    idx = '<a href="?C=N;O=D">Name</a><a href="/dep/ftp/">Parent</a><a href="jay-data/">jay-data/</a><a href="twin-energy/">twin-energy/</a>'
    assert h.parse_folder_index(idx) == ["jay-data/", "twin-energy/"]


def fake_docs(fac, folder, limit):
    r = fac["licenses"][0]
    return [{"name": f"license {r['number']}", "url": r["url"], "date": r["date"], "state": "read", "facts": {"sizes": ["3.25 MW generator"], "equipment": ["Diesel generator"]}}]


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    fake = [{"facility": "Westbrook Energy Center, LLC", "county": "Cumberland", "town": "Westbrook", "number": "A-9-71-A-N", "url": "https://www.maine.gov/dep/ftp/AIR/licenses/titlev/a9.pdf",
             "date": "2025-02-03", "kind": "titlev"},
            {"facility": "Example Data Center Campus LLC", "county": "York", "town": "Sanford", "number": "A-5-71-A-N", "url": "https://www.maine.gov/dep/ftp/AIR/licenses/ch115/a5.pdf",
             "date": "2026-01-03", "kind": "minor"}]
    echo = [{"name": "WESTBROOK ENERGY CENTER, LLC", "street": "1 Example Rd", "city": "Westbrook", "county": "Cumberland", "status": "Operating", "naics": "221112", "afids": [], "lat": None, "lon": None}]
    hv = tmp_path / "batches" / "us-me" / "harvest"
    out = tmp_path / "permits"
    notices = [{"title": "Draft air license for Westbrook Energy Center, LLC", "url": "http://www.maine.gov/dep/air/permits/comment.html?id=2"}]
    by_plant = h.run(h.group_facilities(fake), notices, [{"title": "Jay data center", "url": "x"}], ["jay-data/"], echo, PLANTS, out, hv, docs_per=2, unmatched_docs=1, stamp="2026-12-10", fetch_docs=fake_docs)
    assert len(by_plant["L1"]["facs"]) == 1 and len(by_plant["L1"]["echo"]) == 1 and len(by_plant["L1"]["notices"]) == 1
    assert "A-9-71-A-N" in (out / "L1.md").read_text()
    assert "No facility on the DEP" in (out / "L2.md").read_text()
    assert "Example Data Center Campus" in (out / "_unmatched.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac) and len(fac["matched"]) == 1 and len(fac["unmatched"]) == 1
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-me"})
    assert sites is not None and any(s["name"].startswith("Example Data Center") for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
