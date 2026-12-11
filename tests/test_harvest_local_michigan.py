"""Offline tests for scopes/us-mi/harvest_local.py (and its mi_lib.py): the CivicClerk, eScribe and Legistar readers on saved answers, paging,
file dates, an index page, the sentence finder, and the --match-only round trip into build_state_brief. It also proves the October
harvests' output files (psc_dockets.json, facilities.json) still load in the readers the briefs and data_center_fleets use. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-mi", "harvest_local")
lib = load_scope_module("us-mi", "mi_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_mi"


class R:
    def __init__(self, d, code=200, text=None):
        self.d, self.status_code = d, code
        self.text = text if text is not None else json.dumps(d)

    def json(self):
        return self.d


def test_civicclerk_events_and_file_addresses():
    data = json.loads((FX / "civicclerk_events.json").read_text())
    rows = h.parse_civicclerk(data, "stclaircomi")
    assert rows and rows[0]["files"][0]["url"].startswith("https://stclaircomi.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=")
    assert h.parse_civicclerk(None, "x") == []
    assert "$filter=" in h.civicclerk_url("stclaircomi", 15, "2024-01-01", "2026-12-10")


def test_escribe_meetings_and_files():
    data = json.loads((FX / "escribe_calendar.json").read_text())
    rows = h.parse_escribe(data, "pub-livingston.escribemeetings.com")
    assert rows and all(f["url"].startswith("https://pub-livingston.escribemeetings.com/FileStream.ashx?DocumentId=") for r in rows for f in r["files"])
    assert rows[0]["date"][:4] == "2026" and "/" not in rows[0]["date"]
    seen = []

    def fake(body):
        seen.append(body["calendarStartDate"][:4])
        return R(data)
    got, err = h.read_escribe("pub-livingston.escribemeetings.com", "2025-06-01", "2026-12-10", 50, http=fake)
    assert err == "" and seen == ["2026", "2025"] and got == sorted(got, key=lambda x: x["date"], reverse=True)
    got, err = h.read_escribe("x", "2026-01-01", "2026-12-10", 5, http=lambda b: R({}, 403))
    assert got == [] and "403" in err


def test_legistar_events_paging_and_denial():
    data = json.loads((FX / "legistar_events.json").read_text())
    rows = h.parse_legistar(data)
    assert rows and rows[0]["files"][0]["kind"] == "agenda" and rows[0]["files"][0]["url"].startswith("https://geneseecountymi.legistar1.com/")
    assert "datetime%272026-01-01%27" in h.legistar_url("geneseecountymi", 0, "2026-01-01", "2026-12-10")
    calls = []

    def fake(u):
        calls.append(u)
        return R(data * 30 if len(calls) == 1 else data)
    got, err = h.read_legistar("geneseecountymi", "2026-01-01", "2026-12-10", 500, http=fake)
    assert err == "" and len(calls) == 2 and got
    denied = R(None, 200, "<HTML><TITLE>Access Denied</TITLE>")
    got, err = h.read_legistar("nosuchclient", "2026-01-01", "2026-12-10", 5, http=lambda u: denied)
    assert got == [] and "not JSON" in err


def test_link_dates_prefer_the_file_name_over_the_upload_folder():
    assert lib.link_date("Agenda", "https://x/wp-content/uploads/2026/12/12102026-public-agenda.docx") == "2026-12-10"
    assert lib.link_date("12-7-26", "https://x/wp-content/uploads/2026/12/12-7-26.pdf") == "2026-12-07"
    assert lib.link_date("", "https://x/a/PC%20Agenda%2012-03-2026.docx?t=2026") == "2026-12-03"
    assert lib.link_date("", "https://x/a/Special-Meeting-January-28-2026-Agenda.pdf") == ""


def test_index_page_links_keep_agendas_and_minutes():
    html = (FX / "milan_agenda_index.html").read_text()
    links = lib.parse_links(html, "https://milantownship.org/agenda-and-minutes/", 2025)
    assert len(links) >= 5 and all(x["url"].startswith("https://milantownship.org/wp-content/uploads/") for x in links)
    assert {lib.kind_of(x["label"], x["url"]) for x in links} >= {"agenda", "minutes"}


def test_findings_and_match_only_round_trip(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100001082478", "name": "Handy Township power station", "owners": "", "city": "Fowlerville", "county": "Livingston", "status": ""}]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    text = ("The Board will hear a request about the DTE Livingston County Project. DTE proposes a combined cycle natural gas plant of 1,400 megawatts "
            "in Handy Township, Livingston County. A data center campus in the township plans backup generators.")
    rec = lib.make_record("livingston-co", "2026-12-07", "Planning agenda",
                          "https://pub-livingston.escribemeetings.com/FileStream.ashx?DocumentId=33600", text, "read", pats, h.LEAD_TERMS)
    assert rec["named"] == ["L100001082478"] and len(rec["sentences"]) >= 2
    bodies = [{"id": "livingston-co", "name": "Livingston County", "state": "read"}]
    by_plant = lib.write_local_outputs(tmp_path, "Michigan", bodies, [rec], plants, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant", "not_scripted"} and by_plant == {"L100001082478": [0]}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert "L100001082478" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (lib.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    _, records2 = lib.from_saved(saved, cache, pats, h.LEAD_TERMS)
    assert len(records2) == 1 and records2[0]["named"] == ["L100001082478"]


def test_plant_patterns_cover_the_in_development_plants_and_keys_are_unique():
    for pid in ("L100001083332", "L100001083333", "L100001082478", "L100001088928", "L100000407415", "L100000407414"):
        assert lib.PLANT_EXTRA[pid]
    keys = list(h.CIVICCLERK) + list(h.ESCRIBE) + list(h.LEGISTAR) + list(h.INDEX_PAGES)
    assert len(keys) == len(set(keys)) and len(keys) >= 20
    assert any("China" in k for k in h.NOT_SCRIPTED) and "thetford-twp" in h.INDEX_PAGES


def test_october_harvest_outputs_load_in_the_shared_readers(tmp_path, monkeypatch):
    """psc_dockets.json (scopes/us-mi/harvest_psc.py) loads in build_state_brief.load_harvest; facilities.json (harvest_permits.py) loads in
    data_center_fleets.facilities_from_harvest."""
    import build_state_brief as b
    import data_center_fleets as dc
    (tmp_path / "psc_dockets.json").write_text((FX / "psc_dockets_small.json").read_text())
    tasks, data = b.load_harvest(tmp_path)
    assert tasks and all(isinstance(v, list) for v in tasks.values())
    batch = tmp_path / "batches" / "us-xx" / "harvest"
    batch.mkdir(parents=True)
    (batch / "facilities.json").write_text((FX / "facilities_small.json").read_text())
    monkeypatch.setattr(dc, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(dc, "names_with_data_center_codes", lambda tag: set())
    out = dc.facilities_from_harvest({"tag": "us-xx"})
    assert out is not None and isinstance(out, list)
