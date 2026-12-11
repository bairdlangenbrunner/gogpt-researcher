"""Offline tests for scopes/us-mo/harvest_local.py: Legistar, CivicClerk and Agenda Center meeting lists, index page links, the sentence finder and
the --match-only round trip. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-mo", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_mo"


def test_legistar_events_keep_councils_and_planning_only():
    ev = json.loads((FX / "legistar_events.json").read_text())
    rows = h.parse_legistar_events(ev, "2026-01-01")
    bodies = {r["body"] for r in rows}
    assert "Council" in bodies and not any("Police" in b for b in bodies)
    assert all(r["files"] and r["files"][0].startswith("http") for r in rows)
    assert h.parse_legistar_events(ev, "2027-06-01") == [] and h.parse_legistar_events(None, "2026-01-01") == []


def test_civicclerk_meetings_skip_cancelled_and_committees():
    ev = json.loads((FX / "civicclerk_events.json").read_text())
    rows = h.parse_civicclerk(ev, "https://springfieldmo.api.civicclerk.com", "2026-01-01")
    assert rows and all(r["body"] == "City Council" and "CANCELED" not in r["title"] for r in rows)
    assert rows[0]["files"][0].startswith("https://springfieldmo.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=")
    assert h.parse_civicclerk(ev, "https://x", "2027-06-01") == [] and h.parse_civicclerk(None, "https://x", "2026-01-01") == []


def test_agenda_center_and_index_links():
    cats = h.parse_agenda_center_cats((FX / "agenda_center_home.html").read_text())
    assert cats[1] == "SCCMO County Council" and cats[11] == "SCCMO Planning & Zoning Commission" and cats[23] == "SCCMO Port Authority Board"
    kept = {k for k, v in cats.items() if h.AC_BODY_RX.search(v)}
    assert {1, 11, 23} <= kept and 13 not in kept
    rows = h.parse_agenda_center((FX / "agenda_center_rows.html").read_text(), "https://www.sccmo.org", "2026-01-01", "SCCMO County Council")
    assert rows and rows[0]["files"][0].startswith("https://www.sccmo.org/AgendaCenter/ViewFile/")
    links = h.parse_links('<a href="/files/2026-agenda.pdf">Agenda December 2026</a><a href="/files/2019-minutes.pdf">Minutes 2019</a>'
                          '<a href="/files/files.php?id=46876">Brief Agenda for 12/10/26</a>', "https://x.gov/agendas")
    assert [x["url"] for x in links] == ["https://x.gov/files/2026-agenda.pdf", "https://x.gov/files/files.php?id=46876"]


def test_findings_and_match_only_round_trip(tmp_path):
    import build_state_brief as b
    pats = {"L100001088958": [r"white cloud"]}
    text = ("The Planning Commission will hear a conditional use permit for a data center campus. Applicant Project Spade proposes four natural gas turbines "
            "of 60 megawatts each near New Florence. The White Cloud Acres generating station project is on the consent list.")
    f = h.findings(text, pats)
    assert f["named"] == ["L100001088958"] and len(f["sentences"]) >= 2
    rec = h.make_record("stcharles", "2026-12-03", "Agenda", "https://www.sccmo.org/AgendaCenter/ViewFile/Agenda/_12032026-1421", text, "read", pats)
    plants = [{"id": "L100001088958", "name": "White Cloud Acres power station", "county": "Nodaway"}]
    bodies = [{"id": "stcharles", "name": "St. Charles County", "state": "read"}]
    by_plant = h.write_outputs(tmp_path, bodies, [rec], plants, "2024-01-01", [], "2026-12-10")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant", "not_scripted"} and by_plant == {"L100001088958": [0]}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100001088958" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (h.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    bodies2, records2 = h.from_saved(saved, cache, pats)
    assert len(records2) == 1 and records2[0]["named"] == ["L100001088958"]
