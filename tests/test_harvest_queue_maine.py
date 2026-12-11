"""Offline test for scopes/us-me/read_isone_queue.py on a small workbook shaped like ISO New England's public queue sheet. No network."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

q = load_scope_module("us-me", "read_isone_queue")
HDR = ("STATUS", "CLUSTER", "REQUESTED", "QUEUE POSTION", "PROJECT TYPE", "SERVICE TYPE", "DOWNGRADE SELECTION", "GENERATING FACILITY TYPE", "FUEL TYPE",
       "NET/CHANGE SUMMER NR/NI MW", "NET/CHANGE SUMMER CNR/CNI MW", "REQUESTED NET SUMMER NR/NI MW", "REQUESTED NET WINTER NR/NI MW",
       "REQUESTED NET SUMMER CNR/CNI MW", "REQUESTED NET WINTER CNR/CNI MW", "COUNTY", "STATE", "LOAD ZONE", "INTERCONNECTION LOCATION")


def row(pos, typ, fuel, mw, county, state):
    return ("CEW", "CLUSTER2026", None, pos, typ, "CNR", "No", "X", fuel, 0, mw, mw, mw, mw, mw, county, state, state, "115 kV Example")


ROWS = [(), ("PROJECT INFORMATION",), HDR, row("C2026-L-001", "LG", "SUN", 150, "Oxford", "ME"), row("C2026-L-002", "LG", "NG", 300, "York", "ME"),
        row("C2026-L-003", "ETU", "N/A", 0, "Somerset", "ME"), row("C2026-L-004", "LG", "NG", 100, "Hartford", "CT")]


def test_maine_rows_and_needs_answer():
    entries = q.parse_queue(ROWS, "ME")
    assert [e["queue_position"] for e in entries] == ["C2026-L-001", "C2026-L-002", "C2026-L-003"]
    need = q.needs_answer(entries)
    assert [e["queue_position"] for e in need] == ["C2026-L-002"] and need[0]["mw_summer"] == 300


def test_no_header_gives_nothing():
    assert q.parse_queue([("a", "b")], "ME") == []
