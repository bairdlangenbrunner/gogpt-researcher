"""Offline tests for scopes/us-fl/harvest_local.py: the Legistar events call and its file addresses, the sentence finder, and the --match-only round trip into
build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-fl", "harvest_local")
lib = load_scope_module("us-fl", "fl_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_fl"


def test_legistar_events_and_file_addresses():
    data = json.loads((FX / "legistar_events.json").read_text())
    rows = h.parse_legistar(data)
    assert rows and rows[0]["files"][0]["url"].startswith("https://jaxcityc.legistar1.com/")
    assert {f["kind"] for r in rows for f in r["files"]} <= {"agenda", "minutes"} and h.parse_legistar(None) == []
    url = h.legistar_url("jaxcityc", "2024-01-01", "2026-12-10")
    assert url.startswith("https://webapi.legistar.com/v1/jaxcityc/events?$filter=") and "datetime%272024-01-01%27" in url


def test_legistar_error_is_reported():
    class R:
        status_code = 403
    rows, err = h.read_legistar("jaxcityc", "2024-01-01", "2026-12-10", 10, http=lambda u: R())
    assert rows == [] and "403" in err


def test_findings_and_match_only_round_trip(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100001088629", "name": "DeSoto DCIP Data Center power station", "owners": "", "city": "Arcadia", "county": "DeSoto", "status": "announced"}]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    text = ("The Board will hear a rezoning for the DCIP data center campus. The applicant proposes natural gas turbines of 60 megawatts each on site. "
            "The DeSoto DCIP data center power station will use gas from Florida Gas Transmission.")
    rec = lib.make_record("desoto-bocc", "2026-03-10", "Agenda", "https://www.desotobocc.com/AgendaCenter/ViewFile/Agenda/_03102026-1", text, "read", pats, h.LEAD_TERMS)
    assert rec["named"] == ["L100001088629"] and len(rec["sentences"]) >= 2
    bodies = [{"id": "desoto-bocc", "name": "DeSoto County", "state": "read"}]
    by_plant = lib.write_local_outputs(tmp_path, "Florida", bodies, [rec], plants, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant", "not_scripted"} and by_plant == {"L100001088629": [0]}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100001088629" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (lib.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text)
    _, records2 = lib.from_saved(saved, cache, pats, h.LEAD_TERMS)
    assert len(records2) == 1 and records2[0]["named"] == ["L100001088629"]


def test_every_body_key_is_unique_and_walls_are_named():
    keys = list(h.LEGISTAR) + list(h.CIVICCLERK) + list(h.INDEX_PAGES)
    assert len(keys) == len(set(keys)) and len(keys) >= 35
    assert any("Local air programs" in k for k in h.NOT_SCRIPTED)
