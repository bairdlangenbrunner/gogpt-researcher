"""Offline tests for scopes/us-de/harvest_local.py: record findings with the Delaware plants and leads, and the contract test that local_records.json
loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-de", "harvest_local")
import njde_lib as lib  # noqa: E402


def plants():
    return [{"id": "L100000103818", "name": "Edge Moor Power Plant", "owners": "", "city": "Wilmington", "county": "New Castle", "status": ""}]


def test_findings_name_plants_and_leads():
    pats = lib.plant_patterns(plants(), h.PLANT_EXTRA)
    text = ("Council discussed Starwood's Project Washington data center and its 252 backup generators in Delaware City. "
            "Calpine asked about the Edge Moor power plant turbine permit. The meeting adjourned.")
    f = lib.findings(text, pats, h.LEAD_TERMS)
    assert f["named"] == ["L100000103818"] and any("Starwood" in x for x in f["leads"]) and len(f["sentences"]) == 2


def test_bodies_are_listed():
    assert "dover" in h.INDEX_PAGES and "new-castle-county" in h.INDEX_PAGES
    assert all(isinstance(v[1], list) and v[1] for v in h.INDEX_PAGES.values())
    assert h.NOT_SCRIPTED


def test_write_outputs_contract(tmp_path):
    import build_state_brief as b
    pats = lib.plant_patterns(plants(), h.PLANT_EXTRA)
    rec = lib.make_record("new-castle-county", "2026-11-12", "Council agenda", "https://www.newcastlede.gov/a.pdf",
                          "A resolution on the Edge Moor power plant natural gas turbine was read.", "read", pats, h.LEAD_TERMS)
    bodies = [{"id": "new-castle-county", "name": "New Castle County council", "county": "", "reader": "index", "index": "", "listed": 1, "read": 1, "state": "1 file"}]
    hv = tmp_path / "harvest"
    lib.write_local_outputs(hv, "Delaware", bodies, [rec], plants(), "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-09")
    saved = json.loads((hv / "local_records.json").read_text())
    assert saved["by_plant"]["L100000103818"] == [0]
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100000103818" in tasks and "New Castle County council" in tasks["L100000103818"][0][1]["task"]
