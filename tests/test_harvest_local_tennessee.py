"""Offline tests for scopes/us-tn/harvest_local.py: Legistar events and Agenda Center parsers, record findings for Tennessee plants and
leads, and the contract test that local_records.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-tn", "harvest_local")
import njde_lib as lib  # noqa: E402

AC = ('<table><tr class="catAgendaRow"><td><a href="/AgendaCenter/ViewFile/Agenda/_12082026-455">Regular Meeting December 8 2026</a>'
      '<a href="/AgendaCenter/ViewFile/Minutes/_11102026-440">Minutes</a></td></tr>'
      '<tr class="catAgendaRow"><td><a href="/AgendaCenter/ViewFile/Agenda/_01152022-90">Old meeting</a></td></tr></table>')
EVENTS = [{"EventDate": "2026-11-18T00:00:00", "EventBodyName": "Metropolitan Planning Commission", "EventAgendaFile": "https://x/a.pdf",
           "EventMinutesFile": None, "EventAgendaStatusName": "Final"},
          {"EventDate": "2026-11-19T00:00:00", "EventBodyName": "Metropolitan Council", "EventAgendaFile": "https://x/b.pdf",
           "EventAgendaStatusName": "Cancelled"},
          {"EventDate": "2023-01-01T00:00:00", "EventBodyName": "Metropolitan Council", "EventAgendaFile": "https://x/c.pdf"}]


def test_agenda_center_and_legistar():
    rows = h.parse_agenda_center(AC, "https://www.shelbycountytn.gov", "2024-01-01", "Commission")
    assert len(rows) == 1 and rows[0]["date"] == "2026-12-08" and len(rows[0]["files"]) == 2
    ev = h.parse_legistar_events(EVENTS, "2024-01-01")
    assert len(ev) == 1 and ev[0]["files"] == ["https://x/a.pdf"] and ev[0]["date"] == "2026-11-18"
    cats = h.parse_agenda_center_cats('<h2>County Commission</h2><div id="category-panel-12"></div>')
    assert cats == {12: "County Commission"}


def test_findings_name_plants_and_leads():
    plants = [{"id": "L100001025926", "name": "Cheatham County power plant", "owners": "", "city": "", "county": "Cheatham", "status": "shelved"}]
    pats = h.plant_patterns(plants)
    text = ("The commission discussed the Cheatham County Generation Site proposed by TVA near Ashland City. "
            "A rezoning for a data center campus with on-site gas turbines was tabled. The meeting adjourned.")
    f = h.findings(text, pats)
    assert f["named"] == ["L100001025926"] and any("data center" in x.lower() for x in f["leads"]) and len(f["sentences"]) >= 2


def test_write_outputs_contract(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100001025926", "name": "Cheatham County power plant", "owners": "", "city": "", "county": "Cheatham", "status": "shelved"}]
    pats = h.plant_patterns(plants)
    rec = h.make_record("cheatham", "2026-12-01", "Commission agenda", "https://www.cheathamcountytn.gov/a.pdf",
                        "A letter about the Cheatham County Generation Site was received by the commission.", "read", pats)
    bodies = [{"id": "cheatham", "name": "Cheatham County commission", "county": "", "reader": "index", "listed": 1, "read": 1, "state": "1 file"}]
    hv = tmp_path / "harvest"
    by_plant = h.write_outputs(hv, bodies, [rec], plants, "2024-01-01", [], "2026-12-10")
    assert by_plant["L100001025926"] == [0]
    saved = json.loads((hv / "local_records.json").read_text())
    assert {"bodies", "records", "by_plant"} <= set(saved) and saved["not_scripted"]
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100001025926" in tasks
    bodies2, records2 = h.from_saved(saved, tmp_path / "cache", pats)
    assert len(records2) == 1 and records2[0]["named"] == ["L100001025926"]
