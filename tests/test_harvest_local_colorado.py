"""Offline tests for scopes/us-co/harvest_local.py: Legistar and PrimeGov meeting lists, Agenda Center pages, index page links, the
sentence finder and the --match-only round trip. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-co", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_co"


def test_legistar_events_keep_commissions_only():
    ev = json.loads((FX / "legistar_events.json").read_text())
    rows = h.parse_legistar_events(ev, "2022-01-01")
    assert rows and all("Commissioners" in r["body"] for r in rows)
    assert all(r["files"] and r["files"][0].startswith("http") for r in rows)
    assert h.parse_legistar_events(ev, "2030-01-01") == [] and h.parse_legistar_events(None, "2022-01-01") == []


def test_primegov_meetings():
    pm = json.loads((FX / "primegov.json").read_text())
    rows = h.parse_primegov(pm, "https://longmont.primegov.com", "2000-01-01")
    assert rows and rows[0]["files"][0].startswith("https://longmont.primegov.com/Public/CompiledDocument?meetingTemplateId=")
    assert h.parse_primegov(pm, "https://longmont.primegov.com", "2100-01-01") == []


def test_civicclerk_events():
    data = json.loads((FX / "civicclerk_events.json").read_text())
    rows = h.parse_civicclerk(data, "puebloco")
    assert rows and rows[0]["files"][0].startswith("https://puebloco.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=")
    assert all(r["date"] and r["body"] for r in rows) and h.parse_civicclerk(None, "puebloco") == []
    assert h.civicclerk_url("puebloco", 15, "2026-06-01", "2026-12-10").endswith("%24skip=15") or "skip=15" in h.civicclerk_url("puebloco", 15, "2026-06-01", "2026-12-10")


def test_agenda_center_and_index_links():
    cats = h.parse_agenda_center_cats((FX / "agenda_center_home.html").read_text())
    assert cats[3] == "City Council" and cats[8] == "Planning Commission" and 13 in cats
    assert {k for k, v in cats.items() if h.AC_BODY_RX.search(v)} == {3, 4, 8}
    rows = h.parse_agenda_center((FX / "agenda_center_rows.html").read_text(), "https://www.brightonco.gov", "2025-01-01", "City Council")
    assert rows and rows[0]["files"][0].startswith("https://www.brightonco.gov/AgendaCenter/ViewFile/Agenda/") and rows[0]["date"] == "2025-12-16"
    assert any("Minutes" in f for f in rows[0]["files"])
    assert h.parse_agenda_center((FX / "agenda_center_rows.html").read_text(), "https://www.brightonco.gov", "2030-01-01") == []
    links = h.parse_links('<a href="/files/2026-agenda.pdf">Agenda December 2026</a><a href="/files/2019-minutes.pdf">Minutes 2019</a>', "https://x.gov/agendas")
    assert [x["url"] for x in links] == ["https://x.gov/files/2026-agenda.pdf"]


def test_findings_and_match_only_round_trip(tmp_path):
    import build_state_brief as b
    pats = {"L100000402225": [r"f(or)?t\.? st\.? vrain"]}
    text = ("The Board of County Commissioners will hear a use by special review for a data center campus. The applicant proposes four natural gas turbines "
            "of 60 megawatts each near Keenesburg. The Fort St Vrain 7 and 8 units of Xcel Energy are on the consent list.")
    f = h.findings(text, pats)
    assert f["named"] == ["L100000402225"] and f["sentences"] and "Keenesburg" in " ".join(f["leads"])
    rec = h.make_record("adcogov", "2026-12-03", "Agenda", "https://adcogov.legistar1.com/adcogov/meetings/2026/12/x.pdf", text, "read", pats)
    plants = [{"id": "L100000402225", "name": "Fort St Vrain power station", "county": "Weld"}]
    bodies = [{"id": "adcogov", "name": "Adams County", "state": "read"}]
    by_plant = h.write_outputs(tmp_path, bodies, [rec], plants, "2024-01-01", [], "2026-12-10")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant", "not_scripted"} and by_plant == {"L100000402225": [0]}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100000402225" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (h.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    bodies2, records2 = h.from_saved(saved, cache, pats)
    assert len(records2) == 1 and records2[0]["named"] == ["L100000402225"]
