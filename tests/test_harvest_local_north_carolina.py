"""Offline tests for scopes/us-nc/harvest_local.py and the CivicClerk and Legistar readers in scopes/us-nc/nc_lib.py: event lists turned into file links,
record findings for plants and leads, and the contract test that local_records.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nc", "harvest_local")
nc = sys.modules["nc_lib"]
lib = sys.modules["njde_lib"]
FX = Path(__file__).parent / "fixtures" / "harvest_nc"


def test_civicclerk_and_legistar_files():
    events = json.loads((FX / "civicclerk_events.json").read_text())["value"]
    files = nc.civicclerk_files("rowancountync", events)
    assert files and files[0]["kind"] == "agenda" and files[0]["date"].startswith("2026-")
    assert files[0]["url"] == "https://rowancountync.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=1487,plainText=false)"
    ev = [{"EventBodyName": "Board of Commissioners", "EventDate": "2026-12-07T00:00:00", "EventAgendaFile": "https://wake.legistar1.com/wake/a.pdf",
           "EventMinutesFile": None, "EventAgendaPacketFile": "https://wake.legistar1.com/wake/p.pdf"}]
    lf = nc.legistar_files(ev)
    assert [x["kind"] for x in lf] == ["agenda", "packet"] and lf[0]["date"] == "2026-12-07"


def test_bodies_do_not_clash_with_other_scopes():
    # every body key is unique inside this scope and the shared modules are loaded under their own names
    keys = list(h.CIVICCLERK) + list(h.LEGISTAR) + list(h.INDEX_PAGES)
    assert len(keys) == len(set(keys)) and "person" not in keys
    assert h.PERSON[3]["Board of Commissioners"] == 37783 and h.NOT_SCRIPTED


def test_findings_name_plants_and_leads():
    plants = [{"id": "L100000104073", "name": "Buck Steam Station", "owners": "", "city": "Spencer", "county": "Rowan", "status": ""},
              {"id": "L100001083380", "name": "Google Lenoir Data Center power station", "owners": "", "city": "Lenoir", "county": "Caldwell", "status": ""}]
    pats = lib.plant_patterns(plants, h.PLANT_EXTRA)
    text = ("The board heard a request from Duke Energy about the Buck combined cycle station near Dukeville Road. "
            "A rezoning for the Tapaha Dynamics data center on Hickory Boulevard lists 20 diesel backup generators of 2.5 MW each. The board adjourned.")
    f = lib.findings(text, pats, h.LEAD_TERMS)
    assert f["named"] == ["L100000104073", "L100001083380"] and any("data cent" in x.lower() for x in f["leads"]) and len(f["sentences"]) == 2


def test_write_outputs_contract(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000104073", "name": "Buck Steam Station", "owners": "", "city": "Spencer", "county": "Rowan", "status": ""}]
    pats = lib.plant_patterns(plants, h.PLANT_EXTRA)
    rec = lib.make_record("rowan", "2026-12-07", "Board of Commissioners Regular Meeting Agenda Packet", "https://rowancountync.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=1492,plainText=false)",
                          "Duke Energy reported on the Buck combined cycle station and its 850 MW expansion.", "read", pats, h.LEAD_TERMS)
    bodies = [{"id": "rowan", "name": "Rowan County commissioners", "county": "", "reader": "civicclerk", "index": "", "listed": 1, "read": 1, "state": "1 file"}]
    hv = tmp_path / "harvest"
    by_plant = lib.write_local_outputs(hv, "North Carolina", bodies, [rec], plants, "2025-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    assert by_plant["L100000104073"] == [0]
    saved = json.loads((hv / "local_records.json").read_text())
    assert {"bodies", "records", "by_plant"} <= set(saved)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100000104073" in tasks and "Rowan County commissioners" in tasks["L100000104073"][0][1]["task"]
    bodies2, records2 = lib.from_saved(saved, tmp_path / "cache", pats, h.LEAD_TERMS)
    assert len(records2) == 1 and records2[0]["named"] == ["L100000104073"]
