"""Record numbers in Notes reach the update brief (Baird 2026-12-09)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build_state_brief as b  # noqa: E402


def nums(text):
    return [n for n, _ in b.notes_numbers(text)]


def test_texas_and_ercot_numbers():
    assert nums("RN112380662 / permit 183009 / NSR project 405081. ERCOT IRN: 26INR0408") == \
        ["RN112380662", "26INR0408", "183009", "405081"]


def test_case_registration_and_application_ids():
    assert "25-0584-EL-BGN" in nums("Case No. 25-0584-EL-BGN AL2025: total nameplate")
    assert nums("air registration 74262, most recently amended (permit 74262-4).") == ["74262", "74262-4"]
    assert nums("Application ID: 09-0261A was approved") == ["09-0261A"]


def test_years_links_and_plain_words_left_out():
    assert nums("permit application filed in 2025, see https://example.gov/permit/12345") == []
    assert nums("The case, though, is unclear. The project is 300 MW.") == []


def test_block_lists_each_number_once_across_units():
    rows = [{"Notes": "RN112104302"}, {"Notes": "RN112104302; permit 181815"}]
    block = "\n".join(b.notes_numbers_block(rows))
    assert block.count("`RN112104302`") == 1 and "`181815`" in block
    assert b.notes_numbers_block([{"Notes": ""}]) == []
