"""Offline tests for the ERCOT reader in pull_queues.py: a small workbook cut from the real November 2026
Generator Interconnection Status report (tests/fixtures/ercot_gis_sample.xlsx), no network."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import pull_queues as q  # noqa: E402

FIXTURE = Path(__file__).parent / "fixtures" / "ercot_gis_sample.xlsx"
CFG = {"state": "TX", "name": "Texas", "markets": ["ERCOT"], "known": {}}

LISTING = """<tr><td class='labelOptional_ind'>RPT.00015933.0000000000000000.20261207.130252059.Co-located_Battery_Identification_Report_November_2026.xlsx</td><td><a href='/misdownload/servlets/mirDownload?mimic_duns=000000000&doclookupId=1307736201'>xlsx</a></td></tr>
<tr><td class='labelOptional_ind'>RPT.00015933.0000000000000000.20261102.141857563.GIS_Report_October2026.xlsx</td><td><a href='/misdownload/servlets/mirDownload?mimic_duns=000000000&doclookupId=1293955078'>xlsx</a></td></tr>
<tr><td class='labelOptional_ind'>RPT.00015933.0000000000000000.20261201.141857563.GIS_Report_November2026.xlsx</td><td><a href='/misdownload/servlets/mirDownload?mimic_duns=000000000&doclookupId=1305373207'>xlsx</a></td></tr>"""


@pytest.fixture(scope="module")
def data():
    return q.ercot_read(FIXTURE)


@pytest.fixture(scope="module")
def entries(data):
    return {e["queue_id"]: e for e in q.ercot_entries(data, CFG, "TX")}


def test_listing_picks_newest_gis_report():
    name, doc, day = q.ercot_latest(LISTING)
    assert (name, doc, day) == ("GIS_Report_November2026.xlsx", "1305373207", "20261201")
    with pytest.raises(RuntimeError):
        q.ercot_latest("<html>nothing</html>")


def test_read_tabs(data):
    assert len(data["large"]) == 9 and len(data["small"]) == 1
    assert len(data["inactive"]) == 3 and len(data["cancelled"]) == 3


def test_live_gas_request(entries):
    e = entries["18INR0009"]
    assert e["source"] == "ERCOT" and e["gas_oil"] and not e["fuel_unknown"]
    assert e["fuel"] == "Gas" and e["mw"] == 1173.5 and e["county"] == "Cherokee" and e["state"] == "TX"
    assert e["status"] == "Active" and e["in_service"] == "2028-10-30"
    assert e["owner"] == "FGE Power" and e["facility_type"] == "CC"
    assert "SS Completed" in e["stage"] and e["url"] == q.ERCOT_LIST


def test_non_fossil_rows_dropped(entries):
    assert all(e["fuel"] in ("Gas", "Oil") for e in entries.values())
    assert not any("Solar" in e["project_name"] and e["gas_oil"] for e in entries.values())


def test_oil_and_zero_capacity(entries):
    assert entries["26INR0396"]["fuel"] == "Oil" and entries["26INR0396"]["gas_oil"]
    z = entries["26INR0597"]
    assert z["mw"] is None and "net change" in z["note"]


def test_commissioning_status(entries):
    assert entries["21INR0012"]["status"].startswith("Synchronized 2024-07-10")


def test_commercial_operation_is_in_service(data):
    d = dict(data, commercial={"18INR0009"})
    es = {e["queue_id"]: e for e in q.ercot_entries(d, CFG, "TX")}
    assert es["18INR0009"]["status"] == "In Service"
    assert q.IN_SERVICE.search(es["18INR0009"]["status"])


def test_inactive_and_cancelled_are_withdrawn(entries):
    c = entries["29INR0305"]
    assert c["withdrawn"] == "2026-11-04" and c["mw"] == 109.8 and c["status"].startswith("Cancelled")
    i = entries["20INR0267"]
    assert i["withdrawn"] == "2021-04-17" and i["status"].startswith("Inactive")
    assert [e for e in q.needs_answer(list(entries.values())) if e["queue_id"] in ("29INR0305", "20INR0267")] == []


def test_live_tab_wins_over_inactive(data):
    d = dict(data, inactive=data["inactive"] + [{"INR": "18INR0009", "Project Name": "x", "Fuel": "Gas",
                                                  "County": "Cherokee", "MW **": 5, "Inactive Date": None}])
    es = [e for e in q.ercot_entries(d, CFG, "TX") if e["queue_id"] == "18INR0009"]
    assert len(es) == 1 and es[0]["status"] == "Active"


def test_other_state_keeps_nothing(data):
    assert q.ercot_entries(data, {"state": "AR"}, "AR") == []


def test_needs_answer(entries):
    keys = [q.entry_key(e) for e in q.needs_answer(list(entries.values()))]
    assert "ERCOT 18INR0009" in keys          # live, large
    assert "ERCOT 26INR0597" in keys          # size not shown
    assert "ERCOT 26INR0396" in keys          # oil, 132 MW
    assert "ERCOT 20INR0286" not in keys      # 21 MW, under the threshold
    assert "ERCOT 24INR0427" not in keys      # 11 MW
    assert "ERCOT 29INR0158" not in keys      # cancelled


def test_match_to_gem_plant(entries):
    plants = [{"id": "L1", "name": "Eagle Pines", "city": "", "county": "cherokee", "known": ["eagle pines"]},
              {"id": "L2", "name": "Elsewhere", "city": "", "county": "harris", "known": []}]
    by_plant, matched = q.match_all(plants, list(entries.values()))
    ids = [list(entries.values())[i]["queue_id"] for i in by_plant["L1"]]
    assert "18INR0009" in ids


def test_source_record_floor(data, entries):
    nrows = len(data["large"]) + len(data["small"])
    s = q.source_record("ERCOT", "ERCOT", q.ERCOT_LIST, "x", rows=nrows, state_rows=nrows,
                        entries=list(entries.values()), floor="ERCOT")
    assert s["short"] and "SHORT" in q.completeness_line(s)  # the fixture is far below a full report
    assert "ERCOT" in q.READERS
