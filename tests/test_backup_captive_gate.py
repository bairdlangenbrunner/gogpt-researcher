"""Gate backup-captive: Backup Power yes needs the unit itself captive with type data center."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.argv = ["state_gate"]
import state_gate as g  # noqa: E402


def run(lanes, ready):
    g._units_captive_dc_in_db = lambda uids: ready
    return {rid for rid, _ in g.gate_backup_captive(lanes)}


def test_new_unit_needs_captive_fields():
    lanes = {"newunits": [{"record_id": "a", "fields": {"Backup Power": "yes"}},
                          {"record_id": "b", "fields": {"Backup Power": "yes", "Captive industry type": "data center",
                                                        "Captive industry use": "power"}}]}
    assert run(lanes, set()) == {"a"}


def test_new_plant_units_inherit_plant_fields():
    lanes = {"newplants": [{"record_id": "p", "fields": {"Captive industry type": "data center",
                                                         "Captive industry use": "power"},
                            "units": [{"fields": {"Backup Power": "yes"}}]}]}
    assert run(lanes, set()) == set()


def test_existing_unit_passes_only_when_database_has_unit_flag():
    lanes = {"updates": [{"record_id": "x", "gem_unit_id": "G1", "fields": {"Backup Power": "yes"}},
                         {"record_id": "y", "gem_unit_id": "G2", "fields": {"Backup Power": "yes"}}]}
    assert run(lanes, {"G2"}) == {"x"}
    assert run(lanes, None) == {"x", "y"}
