"""Offline tests for scopes/us-ri/harvest_local.py: the Agenda Center rows, the Providence Legistar event rows, findings, and the contract
test that local_records.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ri", "harvest_local")
L = h.L
FX = Path(__file__).parent / "fixtures" / "harvest_ri"
PLANTS = [{"id": "L100000401604", "name": "Rhode Island State energy center", "city": "Johnston", "county": "Providence", "owners": "", "statuses": {"operating"}, "plan": False}]


def test_agenda_center_rows():
    rows = L.parse_agenda_center((FX / "agenda_center_sample.html").read_text(errors="ignore"), "https://www.johnstonri.gov", "2000-01-01", "Board")
    assert rows and rows[0]["files"][0].startswith("https://www.johnstonri.gov/AgendaCenter/ViewFile/Agenda/_")


def test_legistar_rows():
    rows = [{"EventDate": "2026-03-05T00:00:00", "EventBodyName": "City Council", "EventAgendaFile": "https://providenceri.legistar.com/View.ashx?M=A&ID=1", "EventMinutesFile": None, "EventInSiteURL": "https://x/y"},
            {"EventDate": "2023-03-05T00:00:00", "EventBodyName": "City Council", "EventAgendaFile": "https://z", "EventMinutesFile": None},
            {"EventDate": "2026-03-06T00:00:00", "EventBodyName": "Parks Commission", "EventAgendaFile": "https://q", "EventMinutesFile": None},
            {"EventDate": "2026-03-07T00:00:00", "EventBodyName": "City Council", "EventAgendaFile": None, "EventMinutesFile": None}]
    out = h.R.legistar_events(rows, "2024-01-01")
    assert len(out) == 1 and out[0]["date"] == "2026-03-05" and out[0]["files"] == ["https://providenceri.legistar.com/View.ashx?M=A&ID=1"]


def test_findings_name_plants_and_leads():
    pats = {"L100000401604": [r"rhode island state energy"]}
    f = L.findings("The council heard a request for a 30 MW backup generator fleet at a proposed data center. Rhode Island State Energy Center asked about tax treaty terms.", pats, h.LEAD_TERMS)
    assert f["named"] == ["L100000401604"] and any("data cent" in x.lower() for x in f["leads"])


def test_local_records_json_loads_in_build_state_brief(tmp_path):
    import build_state_brief as b
    pats = {"L100000401604": [r"rhode island state energy"]}
    rec = L.make_record("johnston", "2026-03-04", "Town Council agenda", "https://www.johnstonri.gov/AgendaCenter/ViewFile/Agenda/_03042026-1",
                        "Rhode Island State Energy Center asked the council about a 20 MW expansion and a data center load.", "read", pats, h.LEAD_TERMS)
    body = {"id": "johnston", "name": "Johnston boards", "county": "", "reader": "meetings", "index": "", "listed": 1, "read": 1, "state": "1 meeting"}
    by_plant = L.write_local(tmp_path, "Rhode Island", [body], [rec], PLANTS, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    assert by_plant["L100000401604"] == [0]
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert "Johnston boards" in tasks["L100000401604"][0][1]["task"]
