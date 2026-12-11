"""Offline tests for scopes/us-la/harvest_local.py: the CivicClerk events call (mocked), meeting-file dates, the findings scan, and the
contract test that local_records.json loads in build_state_brief and rebuilds offline. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-la", "harvest_local")
lib = load_scope_module("us-la", "la_lib")


def test_civicclerk_events_page_and_stop():
    calls = []

    class R:
        status_code = 200

        def __init__(self, data):
            self.data = data

        def json(self):
            return self.data

    def fake(url):
        calls.append(url)
        ev = {"eventName": "Council", "categoryName": "Parish Council", "startDateTime": "2026-12-01T18:00:00Z",
              "publishedFiles": [{"name": "Agenda", "type": "Agenda", "fileId": 7}]}
        return R({"value": [ev] * 15} if len(calls) == 1 else {"value": [ev]})
    rows, err = h.read_civicclerk("ascensionparishla", "2024-01-01", "2026-12-10", 100, http=fake)
    assert err == "" and len(calls) == 2 and len(rows) == 16
    assert rows[0]["files"][0]["url"] == "https://ascensionparishla.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=7,plainText=false)"


def test_legistar_events_keep_those_with_files():
    class R:
        status_code = 200

        def json(self):
            return [{"EventDate": "2026-12-03T00:00:00", "EventBodyName": "Parish Council", "EventAgendaFile": "https://x/a.pdf", "EventMinutesFile": None},
                    {"EventDate": "2026-12-01T00:00:00", "EventBodyName": "Booking", "EventAgendaFile": None, "EventMinutesFile": None}]
    rows, err = h.read_legistar("stcharlesgov", "2024-01-01", "2026-12-10", 10, http=lambda u: R())
    assert err == "" and rows == [{"date": "2026-12-03", "body": "Parish Council", "files": [("https://x/a.pdf", "Agenda")]}]
    assert "stcharlesgov" in h.LEGISTAR


def test_board_agenda_dates_are_read_from_the_links():
    assert lib.link_date("09.23.26 - Board of Commerce and Industry Agenda", "x.pdf") == "2026-09-23"
    assert lib.link_date("", "CI-Agenda-PUBVer-DEC-3-2025.pdf") == "2025-12-03"
    assert lib.link_date("", "CI-Agenda-PUBVer-SEPT-23-2026_reduced.pdf") == "2026-09-23"


def test_findings_and_round_trip(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100001083551", "name": "Richland Parish power station", "owners": "", "city": "Rayville", "county": "Richland", "status": ""}]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    text = ("Industrial Tax Exemption Program application of Meta Platforms Technologies for the Hyperion data center in Richland Parish, "
            "including three combined cycle generating units supplied by Entergy Louisiana. The project investment is 10 billion dollars.")
    rec = lib.make_record("ci-board-itep", "2026-09-23", "Agenda", "https://admin.opportunitylouisiana.gov/wp-content/uploads/2026/09/a.pdf", text, "read",
                          pats, h.LEAD_TERMS)
    assert rec["named"] == ["L100001083551"] and {"Hyperion", "Meta Platforms"} <= set(rec["leads"])
    bodies = [{"id": "ci-board-itep", "name": "Board of Commerce and Industry", "state": "read"}]
    by_plant = lib.write_local_outputs(tmp_path, "Louisiana", bodies, [rec], plants, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert by_plant == {"L100001083551": [0]} and set(saved) >= {"bodies", "records", "by_plant", "not_scripted"}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert "L100001083551" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (lib.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    _, again = lib.from_saved(saved, cache, pats, h.LEAD_TERMS)
    assert len(again) == 1 and again[0]["named"] == ["L100001083551"]


def test_body_keys_are_unique_and_walls_are_named():
    keys = list(h.CIVICCLERK) + list(h.INDEX_PAGES)
    assert len(keys) == len(set(keys)) and "ci-board-itep" in keys
    assert any("Calcasieu" in k for k in h.NOT_SCRIPTED) and any("Richland" in k for k in h.NOT_SCRIPTED)
