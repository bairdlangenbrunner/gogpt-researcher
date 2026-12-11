"""Offline tests for scopes/us-me/harvest_local.py: the plain document page reader, dates from addresses, findings, and the contract test
that local_records.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-me", "harvest_local")
L = h.L
PLANTS = [{"id": "L2", "name": "Androscoggin energy center", "city": "Jay", "county": "Franklin", "owners": "", "statuses": {"retired"}, "plan": False}]
PAGE = ('<a href="/wp-content/uploads/2025/10/Planning-Board-Agenda.pdf">Planning Board Agenda</a>'
        '<a href="https://www.jay-maine.org/wp-content/uploads/2024/07/Agenda-7-2024-1.pdf">July agenda</a>'
        '<a href="https://www.jay-maine.org/wp-content/uploads/2019/10/Old-Minutes-10-14-2019.pdf">Old minutes</a>'
        '<a href="https://www.jay-maine.org/wp-content/uploads/2025/10/Garbage-Routes.pdf">Garbage routes</a>')


def test_doc_dates_and_links():
    assert h.doc_date("https://x.org/wp-content/uploads/2025/10/Planning-Board-Agenda.pdf", "") == "2025-10-01"
    assert h.doc_date("https://x.org/a/2026-03-04-minutes.pdf", "") == "2026-03-04"
    assert h.doc_date("https://x.org/a/Minutes-10-14-2019.pdf", "") == "2019-10-14"
    rows = h.parse_doc_links(PAGE, "https://www.jay-maine.org/planning-board", "2024-01-01", "jay")
    assert [r["files"][0].rsplit("/", 1)[-1] for r in rows] == ["Planning-Board-Agenda.pdf", "Agenda-7-2024-1.pdf"]
    assert rows[0]["files"][0].startswith("https://www.jay-maine.org/wp-content/") and rows[0]["body"] == "jay"


def test_findings_name_plants_and_leads():
    pats = {"L2": [r"androscoggin energy|jgt2"]}
    f = L.findings("JGT2 Redevelopment presented a data center plan with two 3.25 MW standby generators at the former mill on Riley Road. The board tabled the item.", pats, h.LEAD_TERMS)
    assert f["named"] == ["L2"] and any("data cent" in x.lower() for x in f["leads"]) and len(f["sentences"]) == 1


def test_plant_patterns_cover_every_maine_plant():
    plants = L.load_plants("Maine")
    assert len(plants) == 6
    pats = h.plant_patterns(plants)
    assert set(pats) == {p["id"] for p in plants}


def test_local_records_json_loads_in_build_state_brief(tmp_path):
    import build_state_brief as b
    pats = {"L2": [r"androscoggin energy|jgt2"]}
    rec = L.make_record("jay", "2026-11-12", "Planning board agenda", "https://www.jay-maine.org/wp-content/uploads/2026/11/agenda.pdf",
                        "JGT2 Redevelopment asked the board about a 20 MW generator fleet for the data center at the mill.", "read", pats, h.LEAD_TERMS)
    body = {"id": "jay", "name": "Jay boards", "county": "", "reader": "documents", "index": "", "listed": 1, "read": 1, "state": "1 document"}
    by_plant = L.write_local(tmp_path, "Maine", [body], [rec], PLANTS, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    assert by_plant["L2"] == [0]
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert {"bodies", "records", "by_plant"} <= set(data)
    assert all({"body", "date", "kind", "title", "url", "named", "leads", "sentences"} <= set(r) for r in data["records"])
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert "Jay boards" in tasks["L2"][0][1]["task"]
