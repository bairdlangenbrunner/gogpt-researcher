"""Notes has no Data Source column: a staged Notes line keeps its evidence under
"links" (Texas merge, 2026-12-11)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_review_package as brp  # noqa: E402
import state_gate as g  # noqa: E402


def test_notes_pairs_with_links():
    assert brp.ref_col_for("Notes") == "links"
    assert brp.ref_col_for("Employment Notes") == "Employment Notes Data Source"


def test_notes_line_with_links_is_no_orphan():
    rec = {"record_id": "us-tx:x", "fields": {"Notes": "RN112127360"},
           "refs": {"links": ["https://data.texas.gov/resource/x.json"]}}
    lanes = {"updates": [rec]}
    assert not [o for o in g.gate_orphans(lanes) if o[0] == "us-tx:x"]


def test_notes_line_with_no_link_is_an_orphan():
    rec = {"record_id": "us-tx:y", "fields": {"Notes": "RN112127360"}, "refs": {}}
    assert [o for o in g.gate_orphans({"updates": [rec]}) if o[0] == "us-tx:y"]
