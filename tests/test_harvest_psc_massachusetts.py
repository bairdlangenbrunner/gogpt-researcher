"""Offline tests for scopes/us-ma/harvest_psc.py: the DPU Fileroom docket list parser on a saved sample, the key filter, plant matching, and the
contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ma", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_ma"
PLANTS = [{"id": "L100000401945", "name": "Mystic generating station", "city": "Charlestown", "county": "Middlesex", "owners": "", "statuses": {"retired"}, "plan": False},
          {"id": "L100000401939", "name": "Exelon West Medway II power station", "city": "Medway", "county": "Norfolk", "owners": "", "statuses": {"operating"}, "plan": False}]


def dockets():
    return h.parse_dockets(json.loads((FX / "dpu_getall_sample.json").read_text()))


def test_docket_ids_and_fields():
    d = {x["docket"]: x for x in dockets()}
    assert {"EFSB 25-05", "EFSB 25-08", "EFSB 26-02", "D.P.U. 10-70"} == set(d)
    e = d["EFSB 25-08"]
    assert e["utility"] == "Hillman Energy Center LLC" and e["filed"] == "2025-04-01" and "Tewksbury" in e["title"] and e["kind"] == "efsb"
    assert e["url"].startswith("https://eeaonline.eea.state.ma.us/dpu/fileroom/dockets/docket/")
    assert h.docket_id("24-152") == "D.P.U. 24-152" and h.docket_id("efsb24-2") == "EFSB 24-02" and h.year_of("24-152") == 2024


def test_key_filter_drops_gas_distribution_and_keeps_siting():
    d = {x["docket"]: x for x in dockets()}
    assert not h.is_key(d["D.P.U. 10-70"])
    assert not h.is_key({"title": "Revenue Decoupling Adjustment Factors", "kind": "dpu", "docket": "x"})
    assert h.is_key({"title": "Petition for approval of a 300 MW natural gas combined cycle generating facility", "kind": "dpu", "docket": "x"})
    assert h.is_key({"title": "Petition for a zoning exemption for a data center", "kind": "efsb", "docket": "x"})


def test_matching_and_contract(tmp_path):
    import build_state_brief as b
    ds = dockets() + [{"docket": "D.P.U. 22-18", "title": "Petition of Exelon West Medway II for approval of its generating facility under G.L. c. 164", "utility": "West Medway II LLC", "kind": "dpu",
                       "filed": "2022-03-01", "status": "open", "url": "https://eeaonline.eea.state.ma.us/dpu/fileroom/dockets/docket/1"}]
    by_plant, unmatched = h.write_outputs(tmp_path, "2020-01-01", [dict(d, filings=[], facts={}) for d in ds], PLANTS, "2026-12-09")
    assert by_plant["L100000401945"] == ["EFSB 25-05"]
    assert by_plant["L100000401939"] == ["D.P.U. 22-18"] and "EFSB 26-02" in unmatched
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    for d in data["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
    assert {"dockets", "unmatched_generation", "by_plant"} <= set(data)
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert "L100000401945" in tasks and "EFSB 25-05" in tasks["L100000401945"][0][1]["task"]
