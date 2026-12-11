"""Offline tests for scopes/us-ma/harvest_permits.py: the mass.gov operating permit list and fact sheet parsers on saved pages, plant matching, and
the contract test that the facilities.json it writes loads in data_center_fleets and build_state_brief. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ma", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_ma"
PLANTS = [
    {"id": "L100000401528", "name": "Berkshire power station", "city": "Agawam", "county": "Hampden", "owners": "", "statuses": {"operating"}, "plan": False},
    {"id": "L100000401704", "name": "ANP Bellingham Energy Project", "city": "Bellingham", "county": "Norfolk", "owners": "", "statuses": {"operating"}, "plan": False},
]


def operating():
    return h.parse_downloads((FX / "operating_list_sample.html").read_text(errors="ignore"))


def test_download_list():
    rows = {r["title"]: r for r in operating()}
    b = rows["Agawam: Berkshire Power Co. LLC"]
    assert b["town"] == "Agawam" and b["company"] == "Berkshire Power Co. LLC" and b["kind"] == "permit"
    assert b["url"] == "https://www.mass.gov/doc/agawam-berkshire-power-co-llc/download"
    kinds = {r["kind"] for r in rows.values()}
    assert {"draft", "public notice", "permit"} <= kinds
    sheets = h.parse_downloads((FX / "fact_sheets_sample.html").read_text(errors="ignore"))
    assert len(sheets) == 3 and sheets[0]["town"] and sheets[0]["url"].startswith("https://www.mass.gov/doc/")


def test_matching_is_by_town_and_company():
    rules = {p["id"]: {"rx": h.RULES[p["name"]], "city": ""} for p in PLANTS}
    assert h.L.plant_of(rules, "Agawam: Berkshire Power Co. LLC") == "L100000401528"
    assert h.L.plant_of(rules, "Agawam: Tennessee Gas Pipeline Co. LLC - Station 261") == ""
    assert h.L.plant_of(rules, "Bellingham: Bellingham Power Generation, LLC - Draft") == "L100000401704"
    assert h.L.plant_of(rules, "Pittsfield: Interprint Inc.") == ""


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d

    def fake_docs(entries, folder, limit):
        return [{"name": f"{e['kind']}: {e['title']}", "url": e["url"], "date": "", "state": "read",
                 "facts": {"sizes": ["rated at 272 MW net"], "equipment": ["ABB GT24 combustion turbine"]}, "text": "Transmittal No. X271234 permit"} for e in entries[:limit]]
    lists = {"operating": operating() + [{"title": "Windsor: Example Data Center Campus", "town": "Windsor", "company": "Example Data Center Campus", "kind": "permit",
                                          "url": "https://www.mass.gov/doc/windsor-example-data-center-campus/download"}],
             "fact_sheets": h.parse_downloads((FX / "fact_sheets_sample.html").read_text(errors="ignore"))}
    echo = [{"name": "Berkshire Power Co LLC", "street": "1 Power Dr", "city": "Agawam", "county": "Hampden", "status": "Operating", "naics": "221112", "afids": [], "lat": None, "lon": None}]
    hv = tmp_path / "batches" / "us-ma" / "harvest"
    out = tmp_path / "permits"
    by_plant = h.run(lists, echo, PLANTS, out, hv, docs_per=3, unmatched_docs=1, stamp="2026-12-09", fetch_docs=fake_docs)
    assert len(by_plant["L100000401528"]["entries"]) == 1 and len(by_plant["L100000401704"]["entries"]) >= 2
    assert "ABB GT24" in (out / "L100000401528.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac) and fac["matched"]
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    assert any(p["number"] == "X271234" for f in fac["matched"] for p in f["permits"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-ma"})
    assert sites is not None and any(s["name"].startswith("Example Data Center") for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
