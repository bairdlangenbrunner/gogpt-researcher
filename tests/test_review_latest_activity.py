"""A Latest Activity edit is major on the review page only when it bites (Dan O'Beirne 2026-12-21): it moves, or within
six months will move, an in-development unit to shelved or cancelled (inferred), or it undoes an inferred status."""
from datetime import date

from review_app.review_data import latest_activity_bite

TODAY = date(2026, 12, 21)


def la(y, m, d):
    return f"Year: {y}, Month: {m}, Day: {d}"


def test_a_recent_date_on_a_unit_in_development_does_not_bite():
    assert latest_activity_bite("pre-construction", "", la(2025, 8, 25), TODAY) == ""


def test_a_date_already_past_two_years_bites():
    assert "should now be shelved (inferred)" in latest_activity_bite("announced", "", la(2024, 2, 21), TODAY)


def test_a_date_reaching_two_years_within_six_months_bites():
    assert "reaches the two-year mark in March 2027" in latest_activity_bite("construction", "", la(2025, 3, 10), TODAY)


def test_a_new_date_that_rescues_a_unit_past_the_mark_bites():
    out = latest_activity_bite("announced", la(2023, 1, 5), la(2026, 6, 1), TODAY)
    assert "Without this date the unit is already past the two-year mark" in out


def test_a_new_date_that_moves_a_mark_due_soon_bites():
    out = latest_activity_bite("announced", la(2025, 2, 1), la(2026, 6, 1), TODAY)
    assert "becomes shelved (inferred) in February 2027" in out


def test_a_newer_report_undoes_an_inferred_status():
    assert "undoes that status" in latest_activity_bite("shelved - inferred 2 y", la(2022, 1, 1), la(2026, 5, 1), TODAY)
    assert latest_activity_bite("shelved – inferred 2 y", "", la(2024, 1, 31), TODAY) == ""


def test_other_statuses_never_bite():
    assert latest_activity_bite("operating", "", la(2020, 1, 1), TODAY) == ""
    assert latest_activity_bite("cancelled - inferred 4 y", "", la(2014, 5, 20), TODAY) == ""
