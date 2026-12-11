"""Offline tests for scopes/us-nv/harvest_local.py: Legistar and PrimeGov meeting lists, Agenda Center pages, index page links, the
sentence finder and the --match-only round trip. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nv", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_nv"


def test_legistar_events_keep_commissions_only():
    ev = json.loads((FX / "legistar_events.json").read_text())
    rows = h.parse_legistar_events(ev, "2026-01-01")
    bodies = {r["body"] for r in rows}
    assert any("Commission" in b for b in bodies) and not any("Advisory" in b for b in bodies)
    assert all(r["files"] and r["files"][0].startswith("http") for r in rows)
    assert h.parse_legistar_events(ev, "2027-01-01") == [] and h.parse_legistar_events(None, "2026-01-01") == []


def test_primegov_meetings():
    pm = json.loads((FX / "primegov.json").read_text())
    rows = h.parse_primegov(pm, "https://reno.primegov.com", "2026-01-01")
    assert rows and rows[0]["files"][0].startswith("https://reno.primegov.com/Public/CompiledDocument?meetingTemplateId=")
    assert h.parse_primegov(pm, "https://reno.primegov.com", "2027-01-01") == []


def test_agenda_center_and_index_links():
    cats = h.parse_agenda_center_cats((FX / "agenda_center_home.html").read_text())
    assert cats == {2: "Board of Commissioners", 4: "Planning Commission", 8: "Notices of Possible Quorum"}
    assert {k: v for k, v in cats.items() if h.AC_BODY_RX.search(v)} == {2: "Board of Commissioners", 4: "Planning Commission"}
    rows = h.parse_agenda_center((FX / "agenda_center_rows.html").read_text(), "https://www.storeycounty.org", "2026-01-01", "Board of Commissioners")
    assert rows and rows[0]["files"][0].startswith("https://www.storeycounty.org/AgendaCenter/ViewFile/")
    links = h.parse_links('<a href="/files/2026-agenda.pdf">Agenda December 2026</a><a href="/files/2019-minutes.pdf">Minutes 2019</a>', "https://x.gov/agendas")
    assert [x["url"] for x in links] == ["https://x.gov/files/2026-agenda.pdf"]


def test_findings_and_match_only_round_trip(tmp_path):
    import build_state_brief as b
    pats = {"L100000401584": [r"silverhawk"]}
    text = ("The Planning Commission will hear a use permit for a data center campus. Applicant Fleet Data Centers proposes four natural gas turbines "
            "of 60 megawatts each at the Tahoe Reno Industrial Center. The Silverhawk generating station peaker project is on the consent list.")
    f = h.findings(text, pats)
    assert f["named"] == ["L100000401584"] and "Fleet Data" in f["leads"] and len(f["sentences"]) >= 2
    rec = h.make_record("storey", "2026-12-03", "Agenda", "https://www.storeycounty.org/AgendaCenter/ViewFile/Agenda/_12032026-1421", text, "read", pats)
    plants = [{"id": "L100000401584", "name": "Silverhawk power station", "county": "Clark"}]
    bodies = [{"id": "storey", "name": "Storey County", "state": "read"}]
    by_plant = h.write_outputs(tmp_path, bodies, [rec], plants, "2024-01-01", [], "2026-12-09")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant", "not_scripted"} and by_plant == {"L100000401584": [0]}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100000401584" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (h.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    bodies2, records2 = h.from_saved(saved, cache, pats)
    assert len(records2) == 1 and records2[0]["named"] == ["L100000401584"]
