"""One review card per status step (Baird 2026-12-15)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]
from assemble_state import split_milestone_cards  # noqa: E402

ANN = {"status": "announced", "year": 2024, "period": "April", "sources": ["https://a.example/open-house.pdf"],
       "note": "open house"}
PRE = {"status": "pre-construction", "year": 2024, "period": "June", "sources": ["https://b.example/permit.pdf"]}


def status_rec(ms):
    return {"record_id": "P1:U1:status", "gem_plant_id": "P1", "gem_unit_id": "U1", "unit_name": "1",
            "fields": {"Status": "pre-construction"}, "current": {"Status": "announced"},
            "refs": {"Status Data Source": ["https://b.example/permit.pdf"]},
            "verifications": [{"url": "https://b.example/permit.pdf", "ok": True, "contains_value": True},
                              {"url": "https://a.example/open-house.pdf", "ok": True, "contains_value": True}],
            "milestones": [dict(m) for m in ms], "checks": [10]}


def by_id(recs):
    return {r["record_id"]: r for r in recs}


def test_other_step_gets_its_own_card():
    out, changes = split_milestone_cards([status_rec([ANN, PRE])])
    recs = by_id(out)
    assert [m["status"] for m in recs["P1:U1:status"]["milestones"]] == ["pre-construction"]
    ann = recs["P1:U1:milestone-announced"]
    assert ann["fields"] == {} and ann["milestones"][0]["period"] == "April"
    assert ann["tier"] == "high" and [v["url"] for v in ann["verifications"]] == ["https://a.example/open-house.pdf"]
    assert len(changes) == 1


def test_step_joins_existing_card_on_same_date():
    tl = {"record_id": "P1:U1:status-timeline", "gem_unit_id": "U1", "fields": {},
          "milestones": [{"status": "announced", "year": 2024, "period": "April", "sources": ["https://c.example/x"]}]}
    out, _ = split_milestone_cards([status_rec([ANN, PRE]), tl])
    recs = by_id(out)
    assert set(recs) == {"P1:U1:status", "P1:U1:status-timeline"}
    assert recs["P1:U1:status-timeline"]["milestones"][0]["sources"] == ["https://c.example/x",
                                                                          "https://a.example/open-house.pdf"]
    assert recs["P1:U1:status-timeline"]["checks"] == [10]


def test_duplicate_timeline_card_is_dropped_and_rerun_is_stable():
    tl = {"record_id": "P1:U1:status-timeline", "gem_unit_id": "U1", "fields": {}, "checks": [7],
          "milestones": [dict(PRE)]}
    out, _ = split_milestone_cards([status_rec([PRE]), tl])
    assert [r["record_id"] for r in out] == ["P1:U1:status"]
    assert out[0]["checks"] == [7, 10]
    again, changes = split_milestone_cards(out)
    assert changes == [] and again == out


def test_same_status_on_two_dates_is_stable():
    later = dict(PRE, year=2025)
    out, _ = split_milestone_cards([status_rec([PRE, later])])
    assert len(out) == 2
    again, changes = split_milestone_cards(out)
    assert changes == []


def test_adds_left_alone():
    add = {"record_id": "new:1", "fields": {"Status": "announced"}, "units": [{}], "milestones": [ANN, PRE]}
    out, changes = split_milestone_cards([add])
    assert changes == [] and out[0]["milestones"] == [ANN, PRE]
