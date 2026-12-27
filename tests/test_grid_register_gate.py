"""A new plant resting only on the GB transmission register is flagged (UK
rule, Dan O'Beirne 2026-12-23): a register row shows a grid agreement, not a
project. Built plants and plants with another source pass."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from state_gate import gate_grid_register_only  # noqa: E402

TEC = ("https://api.neso.energy/dataset/x/resource/y/download/"
       "tec-register-17-december-2026.csv")
MAP = "https://www.google.com/maps/search/?api=1&query=50.9,-1.5"


def plant(name, status, *urls):
    return {"plant_name": name, "record_id": name,
            "refs": {"Location Data Source": [MAP]},
            "units": [{"fields": {"Status": status},
                       "refs": {"Status Data Source": list(urls)}}]}


def test_register_only_unbuilt_plant_is_flagged():
    out = gate_grid_register_only({"newplants": [plant("Nursling", "announced", TEC)]})
    assert len(out) == 1 and "grid agreement" in out[0][1]


def test_built_or_otherwise_sourced_plants_pass():
    lanes = {"newplants": [
        plant("Plymouth Main", "operating", TEC),
        plant("Drakelow", "pre-construction", TEC, "https://www.gov.uk/government/publications/x"),
        plant("US queue add", "announced", "https://www.pjm.com/queue.xlsx"),
    ]}
    assert gate_grid_register_only(lanes) == []
