"""Offline tests for scopes/us-ne/harvest_permits.py: the OnBase row parser (the facility is in the column headed Program ID), the
facility number rules, ECHO name mapping, the notice list, the permit header, the sweep splitting a cut-off window, and an offline
run that writes facilities.json and loads it in data_center_fleets. Saved samples, no network."""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ne", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_ne"


def rows():
    return h.parse_rows(json.loads((FX / "onbase_air.json").read_text()))


def test_rows_use_program_id_as_facility():
    rs = rows()
    assert rs and all(r["fnum"] and r["date"] for r in rs)
    first = rs[0]
    assert len(first["fnum"]) == 9 and first["fnum"][3] == " "      # "067 00036"
    assert first["pid"].isdigit()                                   # the DWEE record number
    assert {r["type"] for r in rs} <= {"DEQ Issued Permit", "DEQ Application", "DEQ Draft Permit"}


def test_fnum_rules():
    assert h.norm_fnum("AIR 055-03501") == "055 03501"
    assert h.norm_fnum("067 00036") == "067 00036"
    assert h.norm_fnum("06700036") == "067 00036"
    assert h.fnum_of_source_id("NE0000003101300022") == "013 00022"
    assert h.fnum_of_source_id("") == ""


def test_echo_page_and_matching():
    echo = h.parse_echo(json.loads((FX / "echo_page.json").read_text()))
    assert echo[0]["fnum"] == "153 00196" and echo[0]["county"] == "Sarpy"
    assert h.plant_of(echo[0]["name"], echo[0]["fnum"]) == "L100000407374"        # Turtle Creek, Sarpy County code
    assert h.plant_of("OPPD TURTLE CREEK STATION", "055 00001") == ""             # wrong county code
    assert h.is_power("OPPD TURTLE CREEK STATION") and not h.is_power("Dari Processing")
    assert h.is_power("Prime Data Center Omaha")


def test_notices_air_section_only():
    n = h.parse_notices((FX / "dwee_public_notices.html").read_text())
    assert [x["city"] for x in n][:2] == ["Beatrice", "Wood River"]
    assert n[0]["url"].startswith("https://dwee.nebraska.gov/news-events/public-notices/") and n[0]["ends"] == "Jan 11, 2027"


def test_permit_header():
    hd = h.parse_permit_header((FX / "permit_text.txt").read_text())
    assert hd["holder"].startswith("Dari Processing") and "Seward County" in hd["location"]
    assert hd["permit_number"] == "CP25-011" and hd["class"] == "MINOR"


def test_sweep_halves_a_cut_off_window():
    calls = []

    def fake(a, b):
        calls.append((a, b))
        full = (b - a).days >= 15
        return {"Truncated": full, "DisplayColumns": [], "Data": [] if full else [{"ID": f"t{a}", "DisplayColumnValues": []}]}
    out = h.sweep(dt.date(2026, 1, 1), dt.date(2026, 1, 31), fake)
    assert len(calls) > 1 and len(out) >= 2
    assert list(h.month_windows(dt.date(2026, 1, 15), dt.date(2026, 3, 2)))[0] == (dt.date(2026, 1, 15), dt.date(2026, 1, 31))


def test_offline_run_writes_the_shared_shapes(tmp_path, monkeypatch):
    rs = rows()
    # make the first facility a Turtle Creek row so the plant matches
    for r in rs:
        r["fnum"] = "153 00196"
    echo = h.parse_echo(json.loads((FX / "echo_page.json").read_text()))
    plants = [{"id": "L100000407374", "name": "Turtle Creek power station", "city": "Springfield", "county": "Sarpy", "statuses": {"construction"}}]

    def stub(f, folder, limit):
        return [{"name": "DEQ Issued Permit CONSTRUCTION", "url": "https://ecmp.nebraska.gov/PublicAccess/api/Document/x/?ViewerMode=PDF", "state": "read",
                 "date": "2026-11-12", "header": {"holder": "OPPD"}, "facts": {"sizes": ["225 MW"]}}]
    notices = h.parse_notices((FX / "dwee_public_notices.html").read_text())
    out, hv = tmp_path / "permits", tmp_path / "batches" / "us-ne" / "harvest"
    idx = h.run(rs, echo, notices, plants, out, hv, fetch_docs=stub)
    assert idx["plants"]["L100000407374"]["facilities"] == ["153 00196"]
    assert "225 MW" in (out / "L100000407374.md").read_text()
    data = json.loads((hv / "facilities.json").read_text())
    assert data["matched"][0]["ne_facility"] == "153 00196" and data["matched"][0]["docs"]
    assert {"key", "name", "permits", "docs", "activities", "codes"} <= set(data["matched"][0])
    # the data center reader loads the same file
    dcf = load_scope_module("us-ne", "harvest_permits") and __import__("data_center_fleets")
    monkeypatch.setattr(dcf, "REPO_ROOT", tmp_path)
    assert dcf.facilities_from_harvest({"tag": "us-ne"}) is not None
