"""harvest_lib.sentences: quotes that land in committed harvest files never carry an email address."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from harvest_lib import sentences  # noqa: E402


def test_email_removed_and_split_kept():
    out = sentences("Questions go to J. Smith at j.smith@county.va.us or Plan.Dept@city-x.org. The plant is 300 MW.")
    assert all("@" not in s for s in out)
    assert out[-1] == "The plant is 300 MW."
    assert " ".join(out).count("[email removed]") == 2


def test_hyphen_join_still_works():
    assert sentences("A combus-\ntion turbine. Next one.") == ["A combustion turbine.", "Next one."]
