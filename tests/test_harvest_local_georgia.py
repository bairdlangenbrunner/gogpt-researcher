"""Offline tests for scopes/us-ga/harvest_local.py: the CivicClerk events call and its file addresses, paging, the sentence finder, and the
--match-only round trip into build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ga", "harvest_local")
lib = load_scope_module("us-ga", "ga_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_ga"


def test_civicclerk_events_and_file_addresses():
    data = json.loads((FX / "civicclerk_events.json").read_text())
    rows = h.parse_civicclerk(data, "douglascountyga")
    assert rows and rows[0]["files"][0]["url"].startswith("https://douglascountyga.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=")
    assert {f["kind"] for r in rows for f in r["files"]} <= {"agenda", "agenda packet", "minutes"}
    assert len(rows) <= len(data["value"]) and h.parse_civicclerk(None, "x") == []
    url = h.civicclerk_url("douglascountyga", 15, "2024-01-01", "2026-12-10")
    assert "%24" not in url and "$filter=" in url and "$skip=15" in url and "le%202026-12-10T23" in url.replace("+", "%20")


def test_civicclerk_paging_stops_at_the_end():
    data = json.loads((FX / "civicclerk_events.json").read_text())
    calls = []

    class R:
        status_code = 200

        def __init__(self, d):
            self.d = d

        def json(self):
            return self.d

    def fake(u):
        calls.append(u)
        return R({"value": data["value"] * 5} if len(calls) == 1 else {"value": data["value"]})
    rows, err = h.read_civicclerk("douglascountyga", "2024-01-01", "2026-12-10", 100, http=fake)
    assert err == "" and len(calls) == 2 and rows

    def bad(u):
        r = R({})
        r.status_code = 403
        return r
    rows, err = h.read_civicclerk("douglascountyga", "2024-01-01", "2026-12-10", 10, http=bad)
    assert rows == [] and "403" in err


def test_findings_and_match_only_round_trip(tmp_path):
    import build_state_brief as b
    pats = lib.plant_patterns([{"id": "L100000103850", "name": "Yates Steam Generating Plant", "owners": "", "city": "", "county": "Coweta", "status": ""}],
                              lib.PLANT_EXTRA)
    text = ("The Board will hear a rezoning for a data center campus. The applicant proposes twelve natural gas turbines of 60 megawatts each on site. "
            "Georgia Power Plant Yates will add generating units for the power plant expansion in Coweta County.")
    rec = lib.make_record("coweta-bocc", "2026-12-03", "Agenda", "https://cowetacoga.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=1,plainText=false)",
                          text, "read", pats, h.LEAD_TERMS)
    assert rec["named"] == ["L100000103850"] and len(rec["sentences"]) >= 2
    plants = [{"id": "L100000103850", "name": "Yates Steam Generating Plant"}]
    bodies = [{"id": "coweta-bocc", "name": "Coweta County", "state": "read"}]
    by_plant = lib.write_local_outputs(tmp_path, "Georgia", bodies, [rec], plants, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant", "not_scripted"} and by_plant == {"L100000103850": [0]}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100000103850" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (lib.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    _, records2 = lib.from_saved(saved, cache, pats, h.LEAD_TERMS)
    assert len(records2) == 1 and records2[0]["named"] == ["L100000103850"]


def test_every_body_key_is_unique_and_walls_are_named():
    keys = list(h.CIVICCLERK) + list(h.INDEX_PAGES)
    assert len(keys) == len(set(keys)) and len(keys) >= 40
    assert any("Clayton" in k for k in h.NOT_SCRIPTED) and any("Bartow" in k for k in h.NOT_SCRIPTED)
