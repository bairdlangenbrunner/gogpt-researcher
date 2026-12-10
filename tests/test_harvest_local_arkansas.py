"""Offline tests for scopes/us-ar/harvest_local.py: Legistar event and item parsing, index page link
reading and the sentence search. Saved sample pages, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ar", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_ar"


def test_legistar_events():
    events = json.loads((FX / "legistar_events.json").read_text())
    got = h.parse_legistar_events(events, "2026-01-01")
    assert got and got[0]["date"] >= got[-1]["date"]
    assert got[0]["agenda"].startswith("https://legistar.granicus.com/Jonesboro/")
    assert h.parse_legistar_events(events, "2030-01-01") == []
    assert h.parse_legistar_events(None, "2026-01-01") == []


def test_event_items():
    titles = h.parse_event_items(json.loads((FX / "legistar_items.json").read_text()))
    assert titles and titles[0].startswith("CALL TO ORDER")


def test_index_links_drop_mailto_and_old_years():
    html = (FX / "conway_meetings.html").read_text()
    links = h.parse_links(html, "https://conwayarkansas.gov/meetings/")
    urls = [x["url"] for x in links]
    assert all(u.startswith("https://media.conwayarkansas.gov/") for u in urls)
    assert not any("2019" in u for u in urls)
    assert any(u.endswith("January-13-2026-City-Council-Agenda.pdf") for u in urls)


def test_sentence_search():
    text = ("The council heard a request to rezone 760 acres in Pulaski County for the AVAIO data center campus. "
            "Approval of the minutes of the last meeting was moved by Alderman Smith and seconded. "
            "Entergy Arkansas will build a 150 MW substation to serve the campus.")
    hits = h.search_text(text, ["Jefferson"])
    terms = [x["term"] for x in hits]
    assert "AVAIO" in terms
    assert not any("minutes of the last meeting" in x["sentence"] for x in hits)


def test_saved_dict_shape_becomes_contract(tmp_path):
    import json
    saved = json.loads((FX / "local_saved_old.json").read_text())
    pats = {"L100000401910": [r"lake catherine"]}
    bodies, records = h.from_saved(saved, tmp_path, pats)
    assert [b["id"] for b in bodies] == ["jonesboro", "conway-meetings"] and all({"id", "name", "state"} <= set(b) for b in bodies)
    assert len(records) == 3
    lake = [r for r in records if r["named"] == ["L100000401910"]]
    assert len(lake) == 1 and lake[0]["body"] == "jonesboro" and lake[0]["date"] == "2026-09-01" and lake[0]["url"].endswith("1_A.pdf")
    avaio = [r for r in records if "Avaio" in r["leads"] or "AVAIO" in r["leads"]]
    assert avaio and not avaio[0]["named"]


def test_write_outputs_contract_and_roundtrip(tmp_path):
    import json
    saved = json.loads((FX / "local_saved_old.json").read_text())
    pats = {"L100000401910": [r"lake catherine"]}
    bodies, records = h.from_saved(saved, tmp_path, pats)
    plants = [{"id": "L100000401910", "name": "Lake Catherine power station", "county": "Hot Spring"}]
    by_plant = h.write_outputs(tmp_path, bodies, records, plants, "2024-01-01", [], "2026-12-08")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert isinstance(data["bodies"], list) and isinstance(data["records"], list)
    assert [data["records"][i]["url"] for i in data["by_plant"]["L100000401910"]] == ["https://legistar.granicus.com/Jonesboro/meetings/1_A.pdf"] and by_plant == data["by_plant"]
    assert {"body", "date", "kind", "title", "url", "sentences"} <= set(data["records"][0])
    b2, r2 = h.from_saved(data, tmp_path, pats)
    assert len(r2) == len(records)
    assert "Lake Catherine" in (tmp_path / "local_records.md").read_text()
