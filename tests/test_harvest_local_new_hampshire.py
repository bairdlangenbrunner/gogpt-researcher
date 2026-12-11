"""Offline tests for scopes/us-nh/harvest_local.py: the Agenda Center rows and categories (parsers shared with Connecticut and Massachusetts, run
on the saved Connecticut sample page), the category filter, findings, and the contract test that local_records.json loads in build_state_brief.
No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nh", "harvest_local")
L = h.NE
FX = Path(__file__).parent / "fixtures" / "harvest_ct"
PLANTS = [{"id": "L100000401986", "name": "Granite Ridge power station", "city": "Londonderry", "county": "Rockingham", "owners": "", "statuses": {"operating"}, "plan": False}]


def test_agenda_center_rows_and_categories():
    rows = L.parse_agenda_center((FX / "agenda_center_sample.html").read_text(errors="ignore"), "https://www.londonderrynh.gov", "2000-01-01", "Planning Board")
    assert rows and rows[0]["files"][0].startswith("https://www.londonderrynh.gov/AgendaCenter/ViewFile/Agenda/_")
    assert isinstance(L.parse_agenda_center_cats((FX / "agenda_center_cats_sample.html").read_text(errors="ignore")), dict)


def test_category_filter():
    assert h.CATEGORY_RX.search("Planning Board") and h.CATEGORY_RX.search("Select Board") and not h.CATEGORY_RX.search("Cemetery Trustees")
    assert set(h.AGENDA_CENTERS) == {"londonderry", "newington", "merrimack", "bow", "hampton"}


def test_findings_name_plants_and_leads():
    pats = {"L100000401986": [r"granite ridge"]}
    f = L.findings("The board heard a request for a 60 MW backup generator fleet at the proposed Bow data center. Granite Ridge asked about turbine noise.", pats, h.LEAD_TERMS)
    assert f["named"] == ["L100000401986"] and any("data cent" in x.lower() for x in f["leads"])


def test_local_records_json_loads_in_build_state_brief(tmp_path):
    import build_state_brief as b
    pats = {"L100000401986": [r"granite ridge"]}
    rec = L.make_record("londonderry", "2026-03-04", "Planning Board agenda", "https://www.londonderrynh.gov/AgendaCenter/ViewFile/Agenda/_03042026-1",
                        "Granite Ridge asked the board about its turbine permit and a 20 MW project.", "read", pats, h.LEAD_TERMS)
    body = {"id": "londonderry", "name": "Londonderry boards", "county": "", "reader": "meetings", "index": "", "listed": 1, "read": 1, "state": "1 meeting"}
    by_plant = L.write_local(tmp_path, "New Hampshire", [body], [rec], PLANTS, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    assert by_plant["L100000401986"] == [0]
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert {"bodies", "records", "by_plant"} <= set(data)
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert "Londonderry boards" in tasks["L100000401986"][0][1]["task"]
