"""Offline tests for scopes/us-ak/harvest_local.py on saved Legistar events and an Agenda Online search page. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ak", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_ak"


def test_legistar_events_keep_the_named_bodies_with_files():
    events = [
        {"EventBodyName": "Assembly", "EventDate": "2026-12-01T00:00:00", "EventAgendaFile": "https://kpb.legistar1.com/kpb/meetings/2026/12/a.pdf", "EventMinutesFile": None},
        {"EventBodyName": "Nikiski Fire Service Area Board", "EventDate": "2026-12-02T00:00:00", "EventAgendaFile": "https://kpb.legistar1.com/x.pdf", "EventMinutesFile": None},
        {"EventBodyName": "Planning Commission", "EventDate": "2026-11-16T00:00:00", "EventAgendaFile": None, "EventMinutesFile": None},
    ]
    rx = h.LEGISTAR_BODIES["kpb"][3]
    out = h.parse_legistar_events(events, rx)
    assert [m["body"] for m in out] == ["Assembly"] and out[0]["files"] == ["https://kpb.legistar1.com/kpb/meetings/2026/12/a.pdf"]


def test_agenda_online_results_and_file_addresses():
    meetings = h.parse_anchorage_results((FX / "anchorage_search_power_plant.html").read_text(errors="ignore"))
    assert len(meetings) == 18 and meetings[0]["ID"] and "AgendaUniqueName" in meetings[0]
    files = h.anchorage_files(next(m for m in meetings if m["IsAgendaAvailable"]))
    assert files[0].startswith("https://meetings.muni.org/AgendaOnline/Documents/DownloadFileBytes/") and "documentType=1" in files[0]
    assert h.packet_record({**meetings[0], "terms": ["power plant"]})["kind"] == "packet"


def test_findings_name_plants_and_leads_not_places():
    pats = h.plant_patterns()
    text = ("The assembly heard a request about the Beluga River Power Plant and a new 120 MW natural gas turbine at the site. "
            "Notice of a hearing at the Soldotna city hall on Tuesday. The STAK Energy Campus at Deadhorse asked for a rezoning for gas generation.")
    f = h.findings(text, pats)
    assert "L100000401777" in f["named"] and "L100000402004" not in f["named"] and "L100001084867" in f["named"]
    assert any("stak" in x.lower() for x in f["leads"]) and len(f["sentences"]) == 2


def test_output_loads_in_build_state_brief_and_rescans_from_cache(tmp_path):
    import build_state_brief as b
    pats = h.plant_patterns()
    text = "The commission discussed the Beluga River Power Plant and a 60 MW natural gas turbine replacement at the plant site."
    rec = h.make_record("kpb", "2026-12-01", "Assembly 2026-12-01", "https://kpb.legistar1.com/kpb/meetings/2026/12/a.pdf", text, "read", pats)
    plants = [{"id": "L100000401777", "name": "Beluga power station", "county": "Kenai Peninsula"}]
    bodies = [{"id": "kpb", "name": "Kenai Peninsula Borough assembly", "state": "read"}]
    by_plant = h.write_outputs(tmp_path, bodies, [rec], plants, "2024-01-01", [], "2026-12-09")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant"} and by_plant == {"L100000401777": [0]}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100000401777" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (h.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    bodies2, records2 = h.from_saved(saved, cache, pats)
    assert len(records2) == 1 and records2[0]["named"] == ["L100000401777"]
