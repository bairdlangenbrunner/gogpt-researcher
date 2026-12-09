"""Offline tests for scopes/us-de/harvest_permits.py: the DNREC notice feed parser on saved REST items, plant matching, and the contract test that
facilities.json loads in data_center_fleets.facilities_from_harvest and the harvest folder loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-de", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_de"


def notices():
    return [n for n in (h.parse_notice(i) for i in json.loads((FX / "notices.json").read_text())) if h.wanted(n)]


def test_parse_notice():
    ns = {n["number"]: n for n in notices()}
    n = ns["AQ20260397"]
    assert n["kind"] == "AQ" and n["published"] == "Oct. 14, 2026" and n["comments_due"] == "Nov. 13, 2026"
    assert "DaSTOR" in n["text"] and "2,280 kW" in n["text"] and n["permit"].startswith("APC-2027/0017")
    assert n["docs"] and n["docs"][0]["url"].startswith("https://docs.dnrec.delaware.gov/")
    assert h.is_power(n) and h.plant_of(n) == ""


def test_spanish_and_other_kinds_skipped():
    assert not h.wanted({"kind": "AQ", "number": "AQ20260397-ESPANOL"})
    assert not h.wanted({"kind": "WR", "number": "WR20260455"})
    assert h.wanted({"kind": "CCE", "number": "CCE20250425"})


def test_plant_match():
    n = {"title": "Permit application: Calpine Mid-Atlantic Generation, Edge Moor", "text": "Calpine requests a permit for the Edge Moor Power Plant unit 5 turbine."}
    assert h.plant_of(n) == "L100000103818"
    m = {"title": "Application: Hay Road", "text": "Calpine Hay Road power station duct burner."}
    assert h.plant_of(m) == "L100000401768"


def test_run_and_contracts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    ns = notices()
    ns.append({"number": "CCE20250425", "kind": "CCE", "title": "Coastal Zone Act status decision: Starwood Digital Ventures", "link": "https://dnrec.delaware.gov/public-notices/cce20250425/",
               "date": "2025-10-20", "published": "Oct. 20, 2025", "comments_due": "Jan. 12, 2026", "permit": "",
               "text": "Starwood Digital Ventures requests a status decision for a data center campus on 252 generators of 3 MW each in Delaware City, New Castle County, Delaware",
               "docs": [{"name": "status decision application", "url": "https://documents.dnrec.delaware.gov/Admin/Public-Notices/CCE20250425/status-decision-application.pdf"}]})
    ns.append({"number": "AQ20260100", "kind": "AQ", "title": "Calpine Hay Road", "link": "https://dnrec.delaware.gov/public-notices/aq20260100/", "date": "2026-02-01",
               "published": "Feb. 1, 2026", "comments_due": "Feb. 16, 2026", "permit": "APC-1/1", "text": "Calpine requests a permit for the Hay Road power station turbine upgrade", "docs": []})
    plants = [{"id": "L100000401768", "name": "Hay Road power station", "city": "Wilmington", "county": "New Castle", "status": "operating", "owners": ""}]
    echo = [{"name": "EXAMPLE ELECTRIC", "street": "1 MAIN", "city": "Dover", "county": "Kent", "status": "Operating", "naics": "221112", "ids": ["DE0000001"], "registry_id": ""}]
    hv = tmp_path / "batches" / "us-de" / "harvest"
    out = tmp_path / "permits"
    docs = lambda n, folder, limit: [{"name": "draft permit", "url": "https://docs.dnrec.delaware.gov/x/", "state": "read", "facts": {"sizes": ["2,280 kW"], "equipment": []}}]  # noqa: E731
    index = h.run(ns, echo, plants, out, hv, docs=2, max_doc_notices=5, stamp="2026-12-09", fetch_docs=docs)
    assert index["plants"]["L100000401768"]["notices"][-1] == "AQ20260100"
    assert "Notice AQ20260100" in (out / "L100000401768.md").read_text()
    assert "Starwood" in (out / "_unmatched.md").read_text() and "AQ20260397" in (out / "_notices.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-de"})
    assert sites is not None and any("Starwood" in s["name"] for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
