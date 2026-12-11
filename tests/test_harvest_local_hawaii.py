"""Offline tests for scopes/us-hi/harvest_local.py: record findings with the Hawaii plants and leads, and the contract test that local_records.json
loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-hi", "harvest_local")
import njde_lib as lib  # noqa: E402


def plants():
    return [{"id": "L100000409249", "name": "Waiau power station", "owners": "", "city": "Pearl City", "county": "Honolulu", "status": ""}]


def test_findings_name_plants_and_leads():
    pats = lib.plant_patterns(plants(), h.PLANT_EXTRA)
    text = ("The commission heard JERA's proposal for an LNG plant at Kalaeloa. Hawaiian Electric described the Waiau power station repowering "
            "with six combustion turbines. The meeting adjourned.")
    f = lib.findings(text, pats, h.LEAD_TERMS)
    assert "L100000409249" in f["named"] and any("JERA" in x for x in f["leads"]) and len(f["sentences"]) == 2


def test_bodies_are_listed():
    assert {"maui-county", "hawaii-county", "kauai-county", "honolulu"} <= set(h.INDEX_PAGES)
    assert all(isinstance(v[1], list) and v[1] for v in h.INDEX_PAGES.values())
    assert h.NOT_SCRIPTED


def test_write_outputs_contract(tmp_path):
    import build_state_brief as b
    pats = lib.plant_patterns(plants(), h.PLANT_EXTRA)
    rec = lib.make_record("honolulu", "2026-11-12", "Council committee agenda", "https://www.honolulu.gov/a.pdf",
                          "A resolution on the Waiau power station combustion turbine repowering was read.", "read", pats, h.LEAD_TERMS)
    bodies = [{"id": "honolulu", "name": "Honolulu City Council", "county": "", "reader": "index", "index": "", "listed": 1, "read": 1, "state": "1 file"}]
    hv = tmp_path / "harvest"
    lib.write_local_outputs(hv, "Hawaii", bodies, [rec], plants(), "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    saved = json.loads((hv / "local_records.json").read_text())
    assert saved["by_plant"]["L100000409249"] == [0]
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100000409249" in tasks and "Honolulu City Council" in tasks["L100000409249"][0][1]["task"]
