"""Offline tests for scopes/us-al/harvest_local.py: the CivicClerk events call (Georgia's reader, imported) on a saved Mobile response, the sentence
finder with Alabama plant patterns, the --match-only round trip into build_state_brief, and the body list. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-al", "harvest_local")
lib = load_scope_module("us-al", "al_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_al"


def test_civicclerk_events_and_file_addresses():
    data = json.loads((FX / "civicclerk_events.json").read_text())
    rows = h._ga.parse_civicclerk(data, "mobileal")
    assert rows and rows[0]["files"][0]["url"].startswith("https://mobileal.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=")
    assert {f["kind"] for r in rows for f in r["files"]} <= {"agenda", "agenda packet", "minutes"}


def test_findings_and_match_only_round_trip(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000103776", "name": "Barry Steam Plant", "owners": "", "city": "Bucks", "county": "Mobile", "status": "operating"}]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    text = ("The Council will hear a rezoning for a data center campus. The applicant proposes ten natural gas turbines of 60 megawatts each on site. "
            "Alabama Power Plant Barry will add a combined cycle generating unit for the power plant expansion in Mobile County.")
    rec = lib.make_record("mobile-city", "2026-12-03", "Agenda", "https://mobileal.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=1,plainText=false)",
                          text, "read", pats, h.LEAD_TERMS)
    assert rec["named"] == ["L100000103776"] and len(rec["sentences"]) >= 2
    assert not lib.make_record("x", "2026-12-03", "Agenda", "https://x.test/a", "Barry Bruckmann applied for a dredge permit.", "read", pats, h.LEAD_TERMS)["named"]
    bodies = [{"id": "mobile-city", "name": "City of Mobile", "state": "read"}]
    by_plant = lib.write_local_outputs(tmp_path, "Alabama", bodies, [rec], plants, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant", "not_scripted"} and by_plant == {"L100000103776": [0]}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100000103776" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (lib.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    _, records2 = lib.from_saved(saved, cache, pats, h.LEAD_TERMS)
    assert len(records2) == 1 and records2[0]["named"] == ["L100000103776"]


def test_alabama_patterns_do_not_leak_into_georgia():
    ga = load_scope_module("us-ga", "ga_lib")
    assert lib.PLANT_EXTRA.get("L100000103776") and "L100000103776" not in ga.PLANT_EXTRA
    assert ga.doc_facts is not lib._ga.doc_facts  # the Alabama location test patches a private copy


def test_every_body_key_is_unique_and_walls_are_named():
    keys = list(h.CIVICCLERK) + list(h.INDEX_PAGES)
    assert len(keys) == len(set(keys)) and len(keys) >= 12
    assert any("Madison County" in k for k in h.NOT_SCRIPTED) and any("Jackson County" in k for k in h.NOT_SCRIPTED)
