"""Offline tests for the shared Agenda Center parsers in scopes/us-ma/ne_lib.py and scopes/us-ma/harvest_local.py: meeting rows and category
lists on saved pages, findings, and the contract test that local_records.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ma", "harvest_local")
L = h.L
FX = Path(__file__).parent / "fixtures" / "harvest_ma"
PLANTS = [{"id": "L100000402039", "name": "Kleen Energy Systems Project", "city": "Middletown", "county": "Middlesex", "owners": "", "statuses": {"operating"}, "plan": False}]


def test_agenda_center_rows_and_categories():
    rows = L.parse_agenda_center((FX / "agenda_center_sample.html").read_text(errors="ignore"), "https://www.townofblackstone.org", "2000-01-01", "Board")
    assert len(rows) == 5 and rows[0]["files"][0].startswith("https://www.townofblackstone.org/AgendaCenter/ViewFile/Agenda/_")
    assert all(len(r["date"]) == 10 and r["body"] == "Board" for r in rows)
    assert L.parse_agenda_center((FX / "agenda_center_sample.html").read_text(errors="ignore"), "https://www.townofblackstone.org", "2999-01-01") == []
    cats = L.parse_agenda_center_cats((FX / "agenda_center_cats_sample.html").read_text(errors="ignore"))
    assert isinstance(cats, dict)


def test_findings_name_plants_and_leads():
    pats = {"L100000402039": [r"kleen"]}
    f = L.findings("The commission heard a request about a 20 MW backup generator fleet at a proposed data center on Main Street. Kleen Energy asked about turbine noise.", pats, h.LEAD_TERMS)
    assert f["named"] == ["L100000402039"] and any("data cent" in x.lower() for x in f["leads"]) and len(f["sentences"]) == 2


def test_local_records_json_loads_in_build_state_brief(tmp_path):
    import build_state_brief as b
    pats = {"L100000402039": [r"kleen"]}
    rec = L.make_record("blackstone", "2026-03-04", "Planning and Zoning agenda", "https://www.townofblackstone.org/AgendaCenter/ViewFile/Agenda/_03042026-1", "Kleen Energy asked the board about its turbine permit and a 20 MW project.", "read", pats, h.LEAD_TERMS)
    body = {"id": "blackstone", "name": "Blackstone boards", "county": "", "reader": "meetings", "index": "", "listed": 1, "read": 1, "state": "1 meeting"}
    by_plant = L.write_local(tmp_path, "Massachusetts", [body], [rec], PLANTS, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-09")
    assert by_plant["L100000402039"] == [0]
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert {"bodies", "records", "by_plant"} <= set(data)
    assert all({"body", "date", "kind", "title", "url", "named", "leads", "sentences"} <= set(r) for r in data["records"])
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert "Blackstone boards" in tasks["L100000402039"][0][1]["task"]
