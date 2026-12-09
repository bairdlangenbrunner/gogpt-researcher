"""Offline tests for scopes/us-sd/harvest_local.py on saved agenda pages. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-sd", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_sd"


def read(n):
    return (FX / n).read_text(errors="ignore")


def test_agenda_center_rows_and_categories():
    rows = h.parse_agenda_center(read("aberdeen_category.html"), "https://www.aberdeen.sd.us", "2025-01-01", "Aberdeen City Council Meeting")
    assert len(rows) == 3 and rows[0]["date"] == "2025-12-22"
    assert rows[0]["files"][0].startswith("https://www.aberdeen.sd.us/AgendaCenter/ViewFile/Agenda/_12222025-")
    assert h.parse_agenda_center(read("aberdeen_category.html"), "https://x", "2026-01-01") == []
    assert h.parse_agenda_center_cats(read("aberdeen_home.html")) == {8: "Aberdeen City Council Meeting", 2: "Planning Commission"}


def test_civicweb_folder_and_index_links():
    folders, docs = h.parse_civicweb_folder(read("civicweb_folder.html"), "https://watertown.civicweb.net")
    assert [f["label"] for f in folders] == ["2026", "2025"]
    assert docs[0]["date"] == "2026-12-07" and docs[0]["url"] == "https://watertown.civicweb.net/document/268653"
    links = h.parse_links(read("index_page.html"), "https://commission.minnehahacounty.gov/commission/meetingInfo/meetingInfo.php")
    assert [x["url"] for x in links] == ["https://commission.minnehahacounty.gov/commission/meetingInfo/agendas/2026/Agenda04-07-26Packet.pdf"]


def test_findings_and_match_only_round_trip(tmp_path, monkeypatch):
    import build_state_brief as b
    pats = {"L100000402140": [r"hub city"]}
    text = read("agenda_text.txt")
    f = h.findings(text, pats)
    assert f["named"] == ["L100000402140"] and len(f["sentences"]) == 2 and "Hub City" in f["leads"]
    rec = h.make_record("aberdeen", "2026-12-07", "Agenda", "https://www.aberdeen.sd.us/AgendaCenter/ViewFile/Agenda/_12072026-1502", text, "read", pats)
    plants = [{"id": "L100000402140", "name": "Aberdeen power station", "county": "Brown"}]
    bodies = [{"id": "aberdeen", "name": "Aberdeen city council", "state": "read"}]
    by_plant = h.write_outputs(tmp_path, bodies, [rec], plants, "2024-01-01", [], "2026-12-08")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant"} and by_plant == {"L100000402140": [0]}
    # the saved json loads in the brief builder, and a rescan from cached text keeps the record
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100000402140" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (h.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    bodies2, records2 = h.from_saved(saved, cache, pats)
    assert len(records2) == 1 and records2[0]["named"] == ["L100000402140"]
