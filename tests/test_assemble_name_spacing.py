"""A name that differs from the export only by spacing or case is a change, not a match
(Alaska, 2026-12-09: the Hank Nikkels double space fix was dropped)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from assemble_state import values_equal, verdict_for  # noqa: E402


def test_name_spacing_is_a_change():
    assert verdict_for("Plant name", "Hank Nikkels  power plant 1", "Hank Nikkels power plant 1") == "change"
    assert not values_equal("Unit name", "gt1", "GT1")
    assert values_equal("Plant name", " Beluga power station ", "Beluga power station")


def test_other_text_still_loose():
    assert values_equal("City", "North  Pole", "north pole")
