"""The status timeline is a stack: every undated step in the database needs its own date
(Baird 2026-12-22, after Enchanted Rock El Paso and Elk Station ELK4)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import assemble_state as A
import state_gate as G

U = "G100001090747"
INDEX = {"mode": "update", "where": {"kind": "state", "name": "Texas"}}


def setup(tmp_path, steps):
    batch = tmp_path / "us-tx"
    (batch / "briefs").mkdir(parents=True)
    v = tmp_path / "validation.json"
    v.write_text(json.dumps({"timelines": {U: {"plant_id": "L1", "plant_name": "El Paso",
                                               "unit_name": "1", "steps": steps}}}))
    return batch, v


def step(status, year=None):
    return {"status": status, "substatus": "", "year": year, "period": ""}


def rec(**kw):
    return {"gem_unit_id": U, "gem_plant_id": "L1", "record_id": "r", "fields": {}, **kw}


def ms(status, year=2025):
    return {"status": status, "year": year, "period": "October", "sources": ["https://x.gov/a"]}


def run(tmp_path, recs, steps=(step("pre-construction"),), lane="updates"):
    batch, v = setup(tmp_path, list(steps))
    return G.gate_timeline(batch, INDEX, {lane: recs}, vpath=v)[0]


def test_newer_status_does_not_answer_the_undated_step(tmp_path):
    r = rec(fields={"Status": "construction"}, milestones=[ms("construction", 2026)], checks=[7])
    out = run(tmp_path, [r])
    assert len(out) == 1 and "pre-construction step" in out[0][1]


def test_status_detail_line_alone_does_not_answer(tmp_path):
    assert run(tmp_path, [rec(fields={"Status Detail": "October 2025: applied."}, checks=[7])])


def test_dated_step_answers(tmp_path):
    assert not run(tmp_path, [rec(milestones=[ms("pre-construction")], checks=[7])])


def test_plain_question_does_not_answer_but_a_named_step_does(tmp_path):
    q = {"finding": "No document found gives the date.", "recommendation": "Leave it blank.",
         "researcher_notes": "Searched the permit list. No date was found."}
    assert run(tmp_path / "a", [rec(checks=[7], **q)], lane="qa")
    assert not run(tmp_path / "b", [rec(checks=[7], timeline_step="pre-construction", **q)], lane="qa")


def test_construction_without_pre_construction_is_open(tmp_path):
    r = rec(fields={"Status": "construction"}, milestones=[ms("construction", 2026)])
    assert run(tmp_path, [r], steps=[step("announced", 2024)])


def test_report_without_timelines_fails(tmp_path):
    batch, v = setup(tmp_path, [])
    v.write_text("{}")
    assert G.gate_timeline(batch, INDEX, {}, vpath=v)[0]


def test_status_action_adds_on_top_and_keeps_the_older_row():
    s = A.status_change_action("unit 1 (G1)", "construction", "pre-construction")
    assert "Add a new construction row" in s and "Keep the pre-construction row" in s
    back = A.status_change_action("unit 1 (G1)", "pre-construction", "construction")
    assert back.startswith("Set Status of unit 1")
