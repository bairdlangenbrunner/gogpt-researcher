"""Offline tests for scopes/us-mo/harvest_permits.py: the Department of Natural Resources issued and pending air permit list parsers, the public
notice list, the permit page document link, EPA ECHO, plant matching (one site serving two plants), and the contract test that the facilities.json
it writes loads in data_center_fleets and build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-mo", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_mo"


def issued():
    return h.parse_list((FX / "dnr_issued.html").read_text(), "issued")


def test_issued_and_pending_lists():
    rows = issued()
    assert len(rows) == 6 and rows[0]["site"] == "007-0053" and rows[0]["number"] == "OP092026-001" and rows[0]["date"] == "2026-09-15"
    assert rows[0]["type"].startswith("Operating Permit") and rows[0]["page"].startswith("https://dnr.mo.gov/air/business-industry/air-permits/")
    pend = h.parse_list((FX / "dnr_pending.html").read_text(), "pending")
    assert pend[0]["number"] == "2026-06-032" and pend[0]["site"] == "147-0052" and pend[0]["page"].startswith("https://dnr.mo.gov/document-search/")
    assert h.parse_list("", "issued") == []


def test_notices_and_permit_page_link():
    n = h.parse_notices((FX / "dnr_notices.html").read_text())
    assert n and n[0]["air"] and "Mullin Creek" in n[0]["title"] and n[0]["county"] == "Nodaway" and n[0]["url"].startswith("https://dnr.mo.gov/calendar/event/")
    link = h.parse_pdf_link((FX / "dnr_permit_page.html").read_text())
    assert link.startswith("https://dnr.mo.gov/sites/dnr/files/vfc/2026/07/main/") and link.endswith(".pdf")
    assert h.parse_pdf_link("<html></html>") in ("", None)


def test_echo():
    echo = h.parse_echo(json.loads((FX / "echo.json").read_text()))
    assert echo[0]["source_id"].startswith("MO000") and echo[0]["county"] and h.parse_echo(None) == []


def test_matching_by_site_and_name():
    assert h.plants_of({"site": "007-0053", "facility": "Ameren Missouri-Audrain"}) == ["L100000402335"]
    assert h.plants_of({"site": "", "facility": "White Cloud Generating LLC-Barnard"}) == ["L100001088958"]
    both = h.plants_of({"site": "189-0010", "facility": "Ameren Missouri-Meramec"})
    assert len(both) == 2
    assert h.plants_of({"site": "999-0001", "facility": "Audrain County Concrete-Mexico"}) == []
    assert h.is_power("Amazon Data Center-New Florence") and not h.is_power("Audrain County Concrete-Mexico")


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    plants = [{"id": "L100000402335", "name": "Audrain Energy Center", "city": "Vandalia", "county": "Audrain", "statuses": {"operating"}},
              {"id": "L100001088958", "name": "White Cloud Acres power station", "city": "Barnard", "county": "Nodaway", "statuses": {"pre-construction"}}]
    rows = issued() + h.parse_list((FX / "dnr_pending.html").read_text(), "pending")
    rows.append({"kind": "pending", "facility": "Project Spade Data Center-New Florence", "number": "2026-07-034", "site": "139-0056", "city": "New Florence",
                 "county": "Montgomery", "type": "Construction Permit: Minor", "date": "2026-07-20", "page": "https://dnr.mo.gov/document-search/project-spade"})

    def fake_docs(row, folder):
        return {"name": f"{row['type']} {row['number']} ({row['kind']})", "url": "https://dnr.mo.gov/sites/dnr/files/vfc/2026/07/main/x.pdf", "state": "read", "date": row["date"],
                "facts": {"sizes": ["twelve simple-cycle turbines of 50 MW each"], "equipment": []}}
    hv, out = tmp_path / "batches" / "us-mo" / "harvest", tmp_path / "permits"
    echo = h.parse_echo(json.loads((FX / "echo.json").read_text()))
    index = h.run(rows, h.parse_notices((FX / "dnr_notices.html").read_text()), echo, plants, out, hv, docs_fn=fake_docs, doc_limit=2, unmatched_docs=2, stamp="2026-12-10")
    assert index["plants"]["L100000402335"]["sites"] == ["007-0053"] and index["plants"]["L100001088958"]["sites"] == ["147-0052"]
    assert "Project Spade" in (out / "_unmatched.md").read_text() and "Mullin Creek" in (out / "_notices.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-mo"})
    assert sites is not None and any("Spade" in s["name"] for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
