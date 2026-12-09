"""Gate `batteries`: GOGPT does not track storage, so no record is about a battery (Baird 2026-12-09)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import state_gate  # noqa: E402


def ids(lanes):
    return [rid for rid, _ in state_gate.gate_batteries(lanes)]


def test_battery_questions_adds_and_watch_items_fail():
    lanes = {
        "qa": [{"record_id": "q1", "question": "Does the 75 MW, 300 MWh battery at Grayson belong in GEM?"},
               {"record_id": "q2", "question": "Should the planned BESS be tracked or ignored?"}],
        "newplants": [{"record_id": "n1", "plant_name": "Frontier Energy Storage Project", "fields": {}}],
        "monitor": [{"record_id": "m1", "candidate_name": "Tracy battery", "monitor_reason": "A 40 megawatt battery is planned."}],
    }
    assert ids(lanes) == ["q1", "q2", "n1", "m1"]


def test_gas_records_that_mention_a_battery_pass():
    lanes = {
        "qa": [{"record_id": "q1", "question": "Where exactly is the Griffin gas plant site?",
                "finding": "The site also holds a battery.", "recommendation": "If it is only a battery, leave this plant as it is."}],
        "newplants": [{"record_id": "n1", "plant_name": "Myall Pryor Data Center power station",
                       "fields": {"Other Name(s)": "PRY Data Storage Facility", "Fuel": "fossil gas: natural gas"},
                       "researcher_notes": "The release also lists 400 MW of battery storage."}],
        "monitor": [{"record_id": "m1", "candidate_name": "Leavenworth thermal and storage hybrid",
                     "monitor_reason": "Three requests pair a battery with a combustion turbine."},
                    {"record_id": "m2", "candidate_name": "Salt cavern gas storage plant", "monitor_reason": "No generating unit named yet."}],
    }
    assert ids(lanes) == []
