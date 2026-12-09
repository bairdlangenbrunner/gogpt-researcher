"""Offline tests for scopes/us-id/harvest_local.py on saved agenda pages. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-id", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_id"


def read(n):
    return (FX / n).read_text(errors="ignore")


def test_agenda_center_rows():
    rows = h.parse_agenda_center(read("powercounty_agendacenter.html"), "https://www.powercounty.gov", "2026-01-01", "Commissioners")
    assert rows and rows[0]["files"][0].startswith("https://www.powercounty.gov/AgendaCenter/ViewFile/Agenda/_")
    assert h.parse_agenda_center(read("powercounty_agendacenter.html"), "https://x", "2099-01-01") == []


def test_index_links_keep_recent_agendas_only():
    links = h.parse_links(read("elmore_planning.html"), "https://elmorecounty.org/land-use-and-building-department/planning-zoning-agendas/")
    assert links and all("wp-content/uploads" in x["url"] for x in links)
    assert not any("Request-Form" in x["url"] for x in links)


def test_ada_file_browser():
    rows = h.parse_ada(read("ada_browse.html"), "BOCCAgendas", "2024-01-01")
    assert rows and all(r["files"][0].startswith("https://apps.adacounty.id.gov/AdaFileBrowse/Home/OpenDocument?papp=BOCCAgendas&doc=%5C20") for r in rows)
    assert all(r["title"].lower().endswith(".pdf") for r in rows)
    assert h.parse_ada("<html></html>", "BOCCAgendas", "2024-01-01") == []


def test_findings_and_match_only_round_trip(tmp_path):
    import build_state_brief as b
    pats = {"L100001083007": [r"peregrine"], "L100001047789": [r"power county (plant|generat)"]}
    text = read("agenda_text.txt")
    f = h.findings(text, pats)
    assert f["named"] == ["L100001083007"] and "Rhea" in f["leads"] and f["sentences"]
    assert h.findings("Power County commissioners met on weed control.", pats)["named"] == []
    rec = h.make_record("elmore-commission-agendas", "2026-08-07", "Agenda", "https://elmorecounty.org/wp-content/uploads/2026aug7.pdf", text, "read", pats)
    plants = [{"id": "L100001083007", "name": "Peregrine Energy Center", "county": "Elmore county"}]
    bodies = [{"id": "elmore-commission-agendas", "name": "Elmore County commissioner agendas", "state": "read"}]
    by_plant = h.write_outputs(tmp_path, bodies, [rec], plants, "2024-01-01", [], "2026-12-09")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant"} and by_plant == {"L100001083007": [0]}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100001083007" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (h.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    bodies2, records2 = h.from_saved(saved, cache, pats)
    assert len(records2) == 1 and records2[0]["named"] == ["L100001083007"]
