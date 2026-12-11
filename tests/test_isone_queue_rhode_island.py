"""Offline test for scopes/us-ri/isone_queue.py: the IRTT report parser on saved rows and the gas-or-oil filter. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

q = load_scope_module("us-ri", "isone_queue")
FX = Path(__file__).parent / "fixtures" / "harvest_ri"


def test_irtt_rows_and_filter(tmp_path):
    rows = q.parse_irtt((FX / "irtt_sample.html").read_text(errors="ignore"))
    by = {r["qp"]: r for r in rows}
    assert {"758", "489", "1163"} <= set(by)
    assert by["758"]["state"] == "RI" and by["758"]["fuel"] == "DFO NG" and by["758"]["status"] == "C"
    assert q.needs_answer(by["758"]) and not q.needs_answer(by["1163"])   # a battery is never listed as gas
    assert not q.needs_answer(by["489"])                                  # Clear River was withdrawn in 2019
    mine, live, built = q.write(rows, "RI", tmp_path, "2026-12-10")
    assert not live and [r["qp"] for r in built] == ["758"]
    data = json.loads((tmp_path / "isone_queue_ri.json").read_text())
    assert {"rows", "needs_answer", "recently_built_gas"} <= set(data)
