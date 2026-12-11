"""Offline tests for scopes/us-ga/pull_queues_georgia.py: the Georgia state test on Southern Power BI rows (including the misspelled county),
matching to GEM plants, the output the `queues` gate reads, and the settings file. Saved rows, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

q = load_scope_module("us-ga", "pull_queues_georgia")
FX = Path(__file__).parent / "fixtures" / "harvest_ga"


def test_georgia_rows_only_and_misspelled_county():
    ms = q.load_ms_module()
    tables = json.loads((FX / "southern_tables.json").read_text())
    entries = q.southern_entries(ms, tables)
    assert entries and all(e["state"] == "GA" for e in entries)
    assert not any("AL" == e["county"] for e in entries)
    surplus = [e for e in entries if e["stage"] == "Surplus"]
    assert surplus and surplus[0]["county"] == "Talbot"
    assert any(e["gas_oil"] for e in entries)


def test_settings_and_outputs(tmp_path):
    import pull_queues as pq
    cfg = q.SETTINGS
    assert cfg["state"] == "GA" and cfg["name"] == "Georgia" and set(cfg["markets"]) == {"Southern", "Georgia Transmission", "TVA"}
    plants = pq.load_plants(cfg["name"], cfg["known"])
    assert plants
    ms = q.load_ms_module()
    entries = q.southern_entries(ms, json.loads((FX / "southern_tables.json").read_text()))
    by_plant, matched = pq.match_all(plants, entries)
    sources = [pq.source_record("Southern", "Southern", q.SOUTHERN_PAGE, "test", rows=10, state_rows=len(entries), entries=entries),
               pq.source_record("Georgia Transmission", "Georgia Transmission", q.GTC_OASIS, "NO READER: test")]
    pq.write_outputs(tmp_path, "Georgia", plants, entries, by_plant, matched, sources, "2026-12-10")
    data = json.loads((tmp_path / "queues.json").read_text())
    assert {"entries", "sources", "needs_answer", "by_plant"} <= set(data) and (tmp_path / "queues.md").exists()
    import build_state_brief as b
    tasks, _ = b.load_harvest(tmp_path)
    assert isinstance(tasks, dict)
