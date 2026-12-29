"""The supervised Claude in Chrome apply (docs/sops/database-browser-edits.md):
browser_apply.py queues accepted edits only and records a save only when the page
matches, and the guard hook allows changes in a supervised session and refuses them otherwise."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "scripts", ROOT / ".claude" / "hooks"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import browser_apply  # noqa: E402
from guard_browser_db import decide  # noqa: E402

LINK = "https://example.com/plan.pdf"


def rec(rid, pid, col, value, current="", **extra):
    r = {"record_id": rid, "gem_plant_id": pid, "gem_unit_id": rid.split(":")[1],
         "plant_name": f"Plant {pid}", "unit_name": "GT1", "fields": {col: value},
         "current": {col: current}, "refs": {f"{col} Data Source": [LINK]},
         "action": f"Set {col}."}
    r.update(extra)
    return r


@pytest.fixture
def batch(tmp_path, monkeypatch):
    staging = tmp_path / "batches" / "us-xx" / "staging"
    staging.mkdir(parents=True)
    updates = [rec("L1:G1:status", "L1", "Status", "retired", "operating"),
               rec("L1:G2:status", "L1", "Status", "retired", "operating"),
               rec("L2:G3:capacity", "L2", "Capacity (MW)", "300", "250")]
    (staging / "staged_updates.json").write_text(json.dumps({"records": updates}))
    (staging / "staged_entity.json").write_text(json.dumps({"records": [
        {"record_id": "L2:entity:acme", "gem_plant_id": "L2", "entity_name": "Acme Power",
         "role": "owner", "lookup_result": "No match in GEM."}]}))
    log = [{"record_id": "L1:G1:status", "decision": "accept"},
           {"record_id": "L1:G2:status", "decision": "reject"},
           {"record_id": "L2:G3:capacity", "decision": "accept"}]
    (staging / "review_log.jsonl").write_text("\n".join(json.dumps(x) for x in log) + "\n")
    monkeypatch.setattr(browser_apply, "repo_root", lambda: tmp_path)
    monkeypatch.setattr(browser_apply, "work_dir", lambda: tmp_path / "work")
    return staging


def test_queue_keeps_accepted_edits(batch):
    q = browser_apply.build_queue("us-xx")
    ids = [e["record_id"] for p in q["plants"] for e in p["edits"]]
    assert ids == ["L1:G1:status", "L2:G3:capacity"]
    plants = {p["gem_plant_id"]: p for p in q["plants"]}
    assert plants["L1"]["edit_url"] == "https://gem-project-db.herokuapp.com/projects/edit/1"


def test_queue_refuses_an_unreviewed_batch(batch):
    (batch / "review_log.jsonl").unlink()
    with pytest.raises(SystemExit):
        browser_apply.build_queue("us-xx")


def test_record_logs_a_matching_save_and_the_queue_drops_it(batch):
    readback = {"Status": "retired", "Status Data Source": f"https://old.example\n{LINK}"}
    assert browser_apply.record("us-xx", "L1:G1:status", readback) == []
    applied = json.loads((batch / "applied_in_db.json").read_text())["records"]
    assert applied[0]["applied"]["by"] == "claude-in-chrome"
    ids = [e["record_id"] for p in browser_apply.build_queue("us-xx")["plants"] for e in p["edits"]]
    assert "L1:G1:status" not in ids


def test_record_refuses_a_mismatch_and_a_missing_link(batch):
    problems = browser_apply.record("us-xx", "L1:G1:status",
                                    {"Status": "operating", "Status Data Source": "https://old.example"})
    assert len(problems) == 2
    assert not (batch / "applied_in_db.json").exists()


def test_practice_records_stay_out_of_the_live_log(batch, tmp_path):
    readback = {"Status": "retired", "Status Data Source": LINK}
    assert browser_apply.record("us-xx", "L1:G1:status", readback, practice=True) == []
    assert not (batch / "applied_in_db.json").exists()
    assert (tmp_path / "work" / "browser_apply_practice_us-xx_log.json").exists()
    live = [e["record_id"] for p in browser_apply.build_queue("us-xx")["plants"] for e in p["edits"]]
    assert "L1:G1:status" in live


def ev(tool, mode="default", **args):
    return {"tool_name": f"mcp__claude-in-chrome__{tool}", "tool_input": args,
            "permission_mode": mode}


def test_guard_allows_changes_when_supervised_and_refuses_them_otherwise():
    assert decide(ev("computer", action="left_click"))[0] == "allow"
    assert decide(ev("computer", action="key"))[0] == "allow"
    for mode in ("bypassPermissions", "auto", "dontAsk"):
        assert decide(ev("computer", mode, action="left_click"))[0] == "deny"
        assert decide(ev("form_input", mode))[0] == "deny"
    assert decide(ev("some_new_tool"))[0] == "ask"


def test_guard_lets_reading_and_filling_through():
    assert decide(ev("computer", "bypassPermissions", action="screenshot"))[0] == "allow"
    assert decide(ev("read_page"))[0] == "allow"
    assert decide(ev("form_input"))[0] == "allow"
    assert decide(ev("navigate", url="https://gem-project-db.herokuapp.com/projects/edit/1"))[0] == "allow"


def test_guard_refuses_scripts_batches_and_delete_pages():
    for tool in ("javascript_tool", "browser_batch", "shortcuts_execute", "upload_image"):
        assert decide(ev(tool))[0] == "deny"
    assert decide(ev("navigate", url="https://gem-project-db.herokuapp.com/units/9/delete"))[0] == "deny"
    assert decide({"tool_name": "Bash", "tool_input": {}}) is None


def test_found_no_match_is_still_a_missing_entity():
    from build_review_package import entity_to_create
    assert entity_to_create({"lookup_result": "entity_lookup --pg found no match on 2026-10-30. New entity."})


def test_queue_says_which_owners_to_create(batch):
    rows = json.loads((batch / "staged_updates.json").read_text())
    rec = next(r for r in rows["records"] if r["record_id"] == "L2:G3:capacity")
    rec["fields"]["Owner(s)"] = "Acme Power LLC [60%]; Bolt Corp [40%]"
    (batch / "staged_updates.json").write_text(json.dumps(rows))
    (batch.parent / "owner_check.json").write_text(json.dumps({"checked": "2026-12-28T10:00:00-05:00", "names": {
        "Acme Power LLC": {"act": "create", "name": "Acme Power", "type": "LLC", "etype": "legal entity"}}}))
    q = browser_apply.build_queue("us-xx")
    owners = {p["gem_plant_id"]: p["owners"] for p in q["plants"]}
    assert owners["L1"] == {} and owners["L2"]["Acme Power LLC"]["act"] == "create"
    assert owners["L2"]["Bolt Corp"]["act"] == "not checked" and q["meta"]["owners_to_create"] == 2


def test_lookup_shown_hides_a_no_match():
    from build_review_package import lookup_shown
    assert lookup_shown("entity_lookup --pg found no match for Digital Grand Avenue on 2026-10-30. New entity.") == ""
    assert lookup_shown("no match") == ""
    assert lookup_shown("not run, blind mode") == ""
    keep = "Entity appears on 28 units. Reuse existing entity ID; do NOT create a new one."
    assert lookup_shown(keep) == keep


STEP = {"milestones": [{"status": "construction", "year": 2025, "period": "May", "sources": [LINK]}],
        "fields": {}, "refs": {}, "current": {}}


def add_update(batch, record):
    p = batch / "staged_updates.json"
    data = json.loads(p.read_text())
    data["records"].append(record)
    p.write_text(json.dumps(data))
    with (batch / "review_log.jsonl").open("a") as f:
        f.write(json.dumps({"record_id": record["record_id"], "decision": "accept"}) + "\n")


def test_a_dated_step_is_queued_and_never_passes_an_empty_readback(batch):
    add_update(batch, rec("L1:G1:status-timeline", "L1", "x", "y", **STEP))
    q = browser_apply.build_queue("us-xx")
    item = next(e for p in q["plants"] for e in p["edits"] if e["record_id"] == "L1:G1:status-timeline")
    assert item["milestones"] == STEP["milestones"]
    assert len(browser_apply.record("us-xx", "L1:G1:status-timeline", {})) == 2
    wrong = {"Milestone: construction": "May 2024", "Milestone: construction Data Source": LINK}
    assert len(browser_apply.record("us-xx", "L1:G1:status-timeline", wrong)) == 1
    assert not (batch / "applied_in_db.json").exists()
    right = {"Milestone: construction": "May 2025", "Milestone: construction Data Source": LINK}
    assert browser_apply.record("us-xx", "L1:G1:status-timeline", right) == []


def test_a_year_only_step_matches_with_or_without_the_pages_note():
    r = {"milestones": [{"status": "announced", "year": 2024, "period_note": "only the year is given", "sources": []}]}
    assert browser_apply.readback_problems(r, {"Milestone: announced": "2024"}) == []
    assert browser_apply.readback_problems(
        r, {"Milestone: announced": "2024 (no month, quarter or half found: only the year is given)"}) == []
    assert browser_apply.readback_problems(r, {"Milestone: announced": "2023"})


def test_readback_checks_new_plant_units_whole_links_and_numbers():
    r = {"fields": {"Capacity (MW)": "300"}, "refs": {"Capacity Data Source": [LINK]},
         "units": [{"unit_name": "1", "fields": {"Status": "announced"}}]}
    ok = {"Capacity (MW)": 300.0, "Capacity Data Source": f"https://a.example {LINK}", "units": {"1": {"Status": "announced"}}}
    assert browser_apply.readback_problems(r, ok) == []
    assert browser_apply.readback_problems(r, {**ok, "units": {}}) == ["unit 1: not read back from the page"]
    # a longer address that starts with the staged one is a different link
    assert browser_apply.readback_problems(r, {**ok, "Capacity Data Source": LINK + "?page=2"})
    assert browser_apply.readback_problems({}, {})


def reply(database="live"):
    good = {"record_id": "L1:G1:status", "readback": {"Status": "retired", "Status Data Source": LINK}}
    bad = {"record_id": "L2:G3:capacity", "readback": {"Capacity (MW)": "250", "Capacity (MW) Data Source": LINK}}
    unknown = {"record_id": "L9:G9:status", "readback": {"Status": "retired"}}
    return (f"RUN: {database}, 3 plants\n\n```json\n{json.dumps(good)}\n{json.dumps(bad, indent=1)}\n```\n"
            f"[{json.dumps(unknown)}]\nSkipped the owner of Plant L2.\n\nDONE\n")


def test_record_run_records_what_matches_and_reports_the_rest(batch):
    out = browser_apply.record_run(reply())
    assert out["recorded"] == [("L1:G1:status", "us-xx")]
    assert set(out["problems"]) == {"L2:G3:capacity", "L9:G9:status"}
    assert out["notes"] == "RUN: live, 3 plants\nSkipped the owner of Plant L2." and not out["broken"]
    assert [r["record_id"] for r in json.loads((batch / "applied_in_db.json").read_text())["records"]] == ["L1:G1:status"]
    again = browser_apply.record_run(reply())
    assert again["already"] == ["L1:G1:status"] and not again["recorded"]


def test_record_run_names_accepted_edits_the_reply_left_out_and_broken_readbacks(batch):
    add_update(batch, rec("L1:G1:status-timeline", "L1", "x", "y", **STEP))
    out = browser_apply.record_run(reply() + '{"record_id": "L1:G1:status-timeline", "readback": {"Mile')
    assert out["left"] == [("Plant L1", "L1:G1:status-timeline")]
    assert out["broken"] == 1


def test_record_run_records_an_edit_shared_by_two_batches_in_both(batch):
    import shutil
    shutil.copytree(batch.parent, batch.parent.parent / "us-xx-dc")
    assert browser_apply.record_run(reply())["recorded"] == [("L1:G1:status", "us-xx"), ("L1:G1:status", "us-xx-dc")]


def run_main(monkeypatch, text, *flags):
    import io
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))
    monkeypatch.setattr(sys, "argv", ["browser_apply.py", "record-run", "--reply", "-", *flags])
    with pytest.raises(SystemExit) as e:
        browser_apply.main()
    return e.value.code


def test_record_run_takes_the_database_from_the_run_line_and_refuses_a_guess(batch, tmp_path, monkeypatch):
    assert "not the live one" in run_main(monkeypatch, reply("practice"), "--live")
    assert "no RUN line" in run_main(monkeypatch, reply().replace("RUN:", "Ran"))
    assert not (batch / "applied_in_db.json").exists()
    assert run_main(monkeypatch, reply("practice")) == 1
    assert not (batch / "applied_in_db.json").exists()
    assert (tmp_path / "work" / "browser_apply_practice_us-xx_log.json").exists()


def test_accepted_validation_answer_is_an_edit(tmp_path, monkeypatch):
    rec = {"record_id": "L1:G1:qa-1", "gem_plant_id": "L1", "gem_unit_id": "G1", "concern_type": "validation",
           "proposed_value": {"Milestone: pre-construction": "2023, October"}, "refs": {"links": ["https://a.org/x"]},
           "recommendation": "Date the step."}
    question = {"record_id": "L1:G1:qa-2", "concern_type": "validation", "refs": {"links": ["https://a.org/x"]}}
    monkeypatch.setattr(browser_apply, "load_decisions", lambda s: {})
    monkeypatch.setattr(browser_apply, "load_lanes", lambda s: {"qa": [rec, question]})
    monkeypatch.setattr(browser_apply, "decision_of", lambda r, d: "accept")
    (lane, got), = browser_apply.accepted_records(tmp_path)
    assert lane == "qa" and got["action"] == "Date the step."
    ok = {"Milestone: pre-construction": "October 2023", "Milestone: pre-construction Data Source": "https://a.org/x"}
    assert browser_apply.readback_problems(got, ok) == []
    assert browser_apply.readback_problems(got, {**ok, "Milestone: pre-construction": "October 2022"})


def test_a_practice_run_records_a_change_with_no_call_yet_and_a_live_run_asks_for_the_import(batch):
    p = batch / "staged_updates.json"
    data = json.loads(p.read_text())
    data["records"].append(rec("L3:G5:status", "L3", "Status", "retired", "operating"))
    p.write_text(json.dumps(data))
    text = 'RUN: practice, 1 plant\n' + json.dumps({"record_id": "L3:G5:status", "readback": {"Status": "retired", "Status Data Source": LINK}}) + "\nDONE\n"
    assert browser_apply.record_run(text, practice=True)["recorded"] == [("L3:G5:status", "us-xx")]
    live = browser_apply.record_run(text.replace("practice", "live"))
    assert "import_log.py" in live["problems"]["L3:G5:status"][0] and not live["recorded"]


FIX = {"plant_id": "L1", "unit_id": "G1", "item": "Please supply a date", "field": "Milestone: construction",
       "value": "May 2024", "link": LINK, "quote": "construction began in May 2024"}


def test_validation_fixes_are_saved_once_and_uncleared_plants_named(batch):
    text = reply() + json.dumps({"validation_fix": FIX}) + "\nVALIDATION: L1, before 3, left 1\n"
    out = browser_apply.record_run(text)
    browser_apply.record_run(text)
    saved = json.loads((batch / "chrome_validation_fixes.json").read_text())["records"]
    assert len(saved) == 1 and saved[0]["link"] == LINK
    assert ("Plant L1", "1 of 3 items left") in out["validation"]
    assert any(n == "Plant L2" and "no VALIDATION line" in why for n, why in out["validation"])
    assert "Check these" in browser_apply.run_report(out, False)


def test_the_closing_check_reads_each_plant_and_sets_coal_items_apart(monkeypatch):
    e = {"unit_id": "G1", "unit_name": "1", "section": "Milestone Timeline", "item": "Unit 1 - Milestone Timeline", "message": "Please supply a date"}
    rows = [("L1", "A", []), ("L2", "B", [dict(e, kind="exception")])]
    monkeypatch.setattr(browser_apply.validation_report, "check_plants", lambda ids: rows)
    ok, text = browser_apply.validation_check(["L1", "L2"])
    assert ok and text.startswith("VALIDATION CHECK: 2 of 2 plants read no errors")
    rows.append(("L3", "C", [dict(e, kind="fix")]))
    ok, text = browser_apply.validation_check(["L1", "L2", "L3"])
    assert not ok and "2 of 3 plants" in text and "C (L3): 1 left" in text
