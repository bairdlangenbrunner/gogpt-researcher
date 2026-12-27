import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_review_package import capacity_pointer_text, notes_with_pointer, page_link  # noqa: E402
from state_gate import gate_capacity_pointer  # noqa: E402

PTR = [{"what": "fuel heat input", "value": "392 MW", "url": "https://example.org/permit.pdf", "page": 3,
        "quote": "Feuerungswärmeleistung von insgesamt 392 MW",
        "translation": "rated thermal input of 392 MW in total"}]


def test_page_link_only_on_pdf():
    assert page_link("https://x.org/a.pdf", 3) == "https://x.org/a.pdf#page=3"
    assert page_link("https://x.org/a.html", 3) == "https://x.org/a.html"
    assert page_link("https://x.org/a.pdf#page=2", 3) == "https://x.org/a.pdf#page=2"


def test_text_and_notes():
    t = capacity_pointer_text({"capacity_pointer": PTR})
    assert t.startswith("Where to find the capacity in the sources.")
    assert "page 3" in t and "permit.pdf#page=3" in t and "in English" in t
    assert capacity_pointer_text({}) == ""
    n = notes_with_pointer({"researcher_notes": "A note.", "capacity_pointer": PTR})
    assert n.startswith("A note.") and "392 MW" in n
    assert notes_with_pointer({"researcher_notes": "A note."}) == "A note."


def test_gate_flags_blank_capacity_without_pointer():
    lanes = {"newplants": [
        {"record_id": "x:new:a", "units": [{"unit_name": "Gen", "fields": {"Status": "announced"}}]},
        {"record_id": "x:new:b", "units": [{"unit_name": "Gen", "fields": {}, "capacity_pointer": PTR}]},
        {"record_id": "x:new:c", "units": [{"unit_name": "Gen", "fields": {"Capacity (MW)": "60"}}]},
    ], "newunits": [{"record_id": "x:u", "unit_name": "U", "fields": {}}]}
    flagged = {rid for rid, _ in gate_capacity_pointer(lanes)}
    assert flagged == {"x:new:a", "x:u"}


def test_single_pointer_without_list_is_read():
    from build_review_package import capacity_pointer_text
    rec = {"capacity_pointer": {"what": "engine count", "value": "105 engines",
                                "url": "https://example.org/a.pdf", "page": 2, "quote": "105 generators"}}
    assert "105 engines" in capacity_pointer_text(rec)
    assert "a.pdf#page=2" in capacity_pointer_text(rec)
