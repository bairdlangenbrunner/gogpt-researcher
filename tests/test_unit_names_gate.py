"""The unit-names gate: a new unit is named 1, 2, 3 (September 2026 Editing
Manual, Unit Naming Guidelines), never with a description of its generators."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from state_gate import accepted_in_log, gate_unit_name_source, gate_unit_names, unit_name_source_strict  # noqa: E402


def plant(*names):
    return {"plant_name": "Alpha Data Center power station", "record_id": "us-xx:new:alpha",
            "units": [{"unit_name": n, "fields": {}} for n in names]}


def test_manual_names_pass():
    ok = ["1", "2", "1-1", "Phase 1", "1 IRP", "5R", "GT1", "CC1", "CT31-1", "Unit 1"]
    lanes = {"newplants": [plant(*ok)],
             "newunits": [{"record_id": "L1:new:gt2", "unit_name": "GT2", "fields": {"Unit name": "GT2"}}]}
    assert gate_unit_names(lanes) == []


def test_fleet_descriptions_fail():
    bad = ["49 generators, 3,000 kW", "CH3 generators", "Units 1 to 66", "Backup generators 3 MW",
           "Building 8", "Engines 1-20", "Installed, 7 generators, 3.0 MW"]
    out = gate_unit_names({"newplants": [plant(*bad)],
                           "newunits": [{"record_id": "L1:new:x", "unit_name": "Jet turbines 5 and 6"}]})
    assert len(out) == len(bad) + 1
    assert out[0][0].endswith("/unit[0]") and "name them 1, 2, 3" in out[0][1]


def test_made_up_labels_fail():
    """GAS1 at Scrubgrass and its siblings (Baird 2026-12-27)."""
    bad = ["GAS1", "NEW1", "EXP2", "PK1", "GEN-2024-017", "C01-1086", "AG1-123", "TC25-034", "J4005", "30INR0084",
           "EG1-36", "EG1-316", "EG02-EG49", "GEN-01A-26C", "G1-G272", "GT1-GT4"]
    out = gate_unit_names({"newplants": [plant(*bad)]})
    assert len(out) == len(bad), [b for i, b in enumerate(bad) if not any(f"unit[{i}]" in r for r, _ in out)]


def test_more_manual_names_pass():
    ok = ["2, timepoint 2", "Unit 1 timepoint 2", "7A", "CT-6", "2 IRP", "5-6", "Block 1", "CC01"]
    lanes = {"newplants": [plant(*ok)]}
    assert gate_unit_names(lanes) == [] and gate_unit_name_source(lanes) == []


def test_other_names_need_a_source():
    rec = {"record_id": "L1:new:eu1", "unit_name": "EU1", "fields": {}}
    assert gate_unit_names({"newunits": [rec]}) == []
    assert len(gate_unit_name_source({"newunits": [rec]})) == 1
    rec["unit_name_source"] = "State permit 12, page 4, calls the turbine EU1."
    assert gate_unit_name_source({"newunits": [rec]}) == []


def test_sourced_range_passes_only_at_a_tracked_plant():
    src = "The permit, Section C, lists engines P003 to P008."
    unit = {"record_id": "L1:new:p", "unit_name": "P003-P008", "fields": {}, "unit_name_source": src}
    assert gate_unit_names({"newunits": [unit]}) == []
    new = plant("P003-P008")
    new["units"][0]["unit_name_source"] = src
    assert len(gate_unit_names({"newplants": [new]})) == 1


def test_accepted_records_are_set_aside(tmp_path):
    (tmp_path / "review_log.jsonl").write_text(
        '{"record_id": "a", "decision": "hold"}\n{"record_id": "a", "decision": "accept"}\n'
        '{"record_id": "b", "decision": "accept"}\n{"record_id": "b", "decision": "hold"}\n')
    assert accepted_in_log(tmp_path) == {"a"}
    p = plant("House", "GAS1")
    assert gate_unit_names({"newplants": [p]}, {p["record_id"]}) == []


def test_source_gate_is_dated():
    assert not unit_name_source_strict({"newplants": {"generated": "2026-12-20"}})
    assert unit_name_source_strict({"newunits": {"generated": "2026-12-28T10:00:00"}})
