"""Offline tests for scopes/us-wy/harvest_local.py on saved agenda listings."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-wy", "harvest_local")
FIX = Path(__file__).parent / "fixtures" / "harvest_local_wy"
BODY = {"id": "converse-commission", "name": "Converse", "county": "Converse", "site": "https://www.conversecountywy.gov"}


def test_agendacenter_rows():
    docs = h.parse_agendacenter((FIX / "agendacenter.html").read_text(), BODY)
    assert docs
    first = docs[0]
    assert first["date"] == "2025-11-25" and first["url"].startswith("https://www.conversecountywy.gov/AgendaCenter/ViewFile/")
    assert {d["kind"] for d in docs} <= {"agenda", "minutes", "packet"}
    assert len({d["url"] for d in docs}) == len(docs)


def test_granicus_rss_and_date_window():
    body = {"id": "cheyenne-council", "name": "Cheyenne"}
    xml = (FIX / "granicus.xml").read_text()
    docs = h.parse_granicus_rss(xml, body, "agendas")
    assert len(docs) == 3 and all(d["url"].startswith("https://cheyenne.granicus.com/AgendaViewer.php") for d in docs)
    assert docs[0]["date"] and docs[0]["kind"] == "agenda"
    assert h.parse_granicus_rss(xml, body, "agendas", since="2999-01-01") == []


def test_legistar_events_and_items():
    body = {"id": "laramie-bocc", "name": "Laramie County"}
    events = json.loads((FIX / "events.json").read_text())
    docs = h.parse_legistar_events(events, body=body)
    assert all(d["kind"] in ("agenda", "minutes") and d["date"] for d in docs)
    items = json.loads((FIX / "items.json").read_text())
    items[0]["EventItemTitle"] = "Consideration of a conditional use permit for a data center power plant"
    got = h.parse_legistar_items(items, body, "2025-11-17", "https://webapi.legistar.com/v1/laramiecounty")
    assert got and got[0]["url"].startswith("https://webapi.legistar.com/v1/laramiecounty/Matters/19142/Attachments/")
    assert "data center" in got[0]["item"]


def test_dates_and_kinds():
    assert h.date_of("Agenda 11-25-2025") == "2025-11-25"
    assert h.date_of("Finance Committee - Dec 08, 2026") == "2026-12-08"
    assert h.date_of("nothing here") == ""
    assert h.kind_of("Staff Report") == "packet"


def test_findings_name_plant_and_lead():
    pats = {"GEM1": [r"\bCheyenne\W+(?:\w+\W+){0,2}Prairie\b"]}
    text = ("The commission heard a request for a conditional use permit for a 1,800 MW natural gas power plant at the Cheyenne Power Hub site. "
            "Staff discussed the Cheyenne Prairie Generating Station expansion. The board approved the minutes.")
    f = h.findings(text, pats, ["GEM1", "GEM2"])
    assert f["named"] == ["GEM1"] and "Cheyenne Power Hub" in f["leads"]
    assert f["nearby"] == ["GEM2"] and "conditional use" in f["context"]
    assert all("approved the minutes" not in s for s in f["sentences"])


def test_outputs_written(tmp_path):
    plants = [{"id": "G1", "name": "Cheyenne Prairie", "county": "Laramie"}]
    rec = {"body": "laramie-bocc", "url": "https://x/1", "title": "Agenda", "date": "2025-11-17", "kind": "agenda", "item": "",
           "named": ["G1"], "leads": [], "nearby": [], "context": [], "sentences": ["Cheyenne Prairie turbine."]}
    bodies = [{"id": "laramie-bocc", "name": "Laramie", "county": "Laramie", "reader": "legistar", "state": "1 listed"}]
    h.write_outputs(tmp_path, plants, bodies, [rec], "2024-01-01", "2025-12-01")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert data["by_plant"]["G1"] == [0] and data["not_posted"]
    assert "Cheyenne Prairie" in (tmp_path / "local_records.md").read_text()
