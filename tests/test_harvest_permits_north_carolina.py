"""Offline tests for scopes/us-nc/harvest_permits.py and the Laserfiche reader in scopes/us-nc/nc_lib.py: the DAQ lists, the notice feed and a records
search parsed from saved answers, plant matching by Facility ID and name, document choice, and the contract test that facilities.json loads in
data_center_fleets.facilities_from_harvest and the harvest folder loads in build_state_brief.load_harvest. No network."""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nc", "harvest_permits")
nc = sys.modules["nc_lib"]
FX = Path(__file__).parent / "fixtures" / "harvest_nc"

ACTIVE_HEAD = ["Facility Name", "Facility ID", "Facility Address Line 1", "Facility Address Line 2", "Facility City", "Facility State", "Facility Zip", "County",
               "Regional Office", "Latitude", "Longitude", "SIC", "Permit #", "Link to Latest Permit (if avail)", "Permit Class", "Issue Date", "Expiration Date"]
PENDING_HEAD = ["Facility (Applicant) Name", "Street (Site) Address", "City", "Zip Code", "County", "Latitude", "Longitude", "Standard Industrial Classification (SIC)",
                "Facility Existing Permit No.", "Facility Classification", "Permit Application No.", "Permit Application Schedule", "Permit Application Type",
                "Permit Review Engineer", "Permit Review Location", "Review Location URL", "  ", "Permit Application Received Date", "Current Status",
                "Final Status Date", "# Add Infos Requested", "Total Days Waiting for Add Info", "Last Add. Info. Requested Date", "Add. Info. Received Date",
                "Application Sent to EPA (start date)", "EPA Review (end date)", "Public Notice Published Date", "Public Hearing Date"]


def write_lists(tmp):
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["All Active Air Permits in North Carolina"])
    ws.append(ACTIVE_HEAD)
    rows = [("Duke Energy Progress, LLC - Roxboro Steam Electric Plant", "7300029", "1700 Dunnaway Road", None, "Semora", "NC", "27343", "Person", "Raleigh", 36.48, -78.9, "4911",
             "01001T60", "https://edocs.deq.nc.gov/x", "Title V", dt.datetime(2024, 12, 19), dt.datetime(2029, 2, 28)),
            ("Amazon Data Services, Inc. - Energy Way Tech Campus", "7700104", "1761 Airport Road", None, "Hamlet", "NC", "28345", "Richmond", "Fayetteville", 34.9, -79.7, "7374",
             "10894R00", "", "Title V", dt.datetime(2026, 8, 28), dt.datetime(2034, 7, 31)),
            ("Rockingham County Landfill", "7900174", "1 Road", None, "Reidsville", "NC", "27320", "Rockingham", "Winston", 36.3, -79.6, "4953", "10200T06", "", "Title V", None, None),
            ("Westside Elementary School", "1100001", "2 Road", None, "Town", "NC", "27000", "Wake", "Raleigh", 35.0, -78.0, "8211", "00001R01", "", "Small", None, None)]
    for r in rows:
        ws.append(list(r))
    wb.save(tmp / "active.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(PENDING_HEAD)
    ws.append(["Duke Energy Progress, LLC - Roxboro Steam Electric Plant", "1700 Dunnaway Road", "Semora", "27343", "Person", "36.48", "-78.9", "4911", "01001T60", "Title V",
               "7300029.26B", "Title IV", "Modification", "Eng", "Raleigh", "", "", dt.datetime(2026, 10, 26), "In progress", None, None, 0, None, None, None, None, None, None])
    ws.append(["Fayetteville NetZero Data Center LLC", "Main St", "Fayetteville", "28301", "Cumberland", "35", "-78", "7374", "", "Synthetic Minor", "2600300.26A", "State",
               "New", "Eng", "Fayetteville", "", "", dt.datetime(2026, 11, 2), "Waiting for information", None, None, 0, None, None, None, None, None, None])
    wb.save(tmp / "pending.xlsx")
    return tmp / "active.xlsx", tmp / "pending.xlsx"


def test_parse_lists(tmp_path):
    a, p = write_lists(tmp_path)
    active, pending = h.parse_active(a), h.parse_pending(p)
    by = {f["id"]: f for f in active}
    assert by["7300029"]["permit"] == "01001T60" and by["7300029"]["issued"] == "2024-12-19" and by["7300029"]["county"] == "Person"
    assert pending[0]["id"] == "7300029" and pending[0]["number"] == "7300029.26B" and pending[0]["received"] == "2026-10-26"
    assert pending[1]["name"].startswith("Fayetteville NetZero") and pending[1]["id"] == "2600300"


def test_parse_notices_and_records_search():
    notes = h.parse_notices((FX / "notices.html").read_text())
    assert len(notes) == 3 and notes[0]["url"].startswith("https://www.deq.nc.gov/news/events/") and "EPA Comment Period" in notes[0]["title"]
    lf = nc.Laserfiche()
    res = json.loads((FX / "lf_search.json").read_text())["data"]["results"]
    docs = [nc.lf_doc(r, lf) for r in res]
    assert docs[0]["facility_id"] == "2300396" and docs[0]["date"] == "2019-03-25" and docs[0]["url"].endswith("&dbid=0&repo=AirQuality")
    assert "ElectronicFile.aspx?docid=" in docs[0]["url"]


def test_matching_and_document_choice():
    a = {"id": "7300029", "name": "Duke Energy Progress, LLC - Roxboro Steam Electric Plant", "sic": "4911"}
    assert h.plant_of(a) == "L100000104086"
    assert h.plant_of({"id": "1400204", "name": "Tapaha Dynamics, LLC", "sic": "7374"}) == "L100001083380"
    assert h.plant_of({"id": "1100001", "name": "Westside Elementary School", "sic": "8211"}) == ""
    assert h.is_dc({"name": "Microsoft Corporation, CLT10", "sic": "7374"}) and not h.is_power({"name": "Westside Elementary School", "sic": "8211"})
    docs = [{"type": "Permit Final Signed (PDF)", "date": "2022-01-01"}, {"type": "Permit Final Signed (PDF)", "date": "2024-01-01"},
            {"type": "Permit Final Signed (PDF)", "date": "2025-01-01"}, {"type": "Acknowledgement", "date": "2025-02-01"},
            {"type": "Permit Application", "date": "2025-03-01"}, {"type": "Public Notice", "date": "2025-04-01"}]
    got = h.choose_docs(docs, 4)
    assert [d["date"] for d in got] == ["2025-01-01", "2024-01-01", "2025-03-01", "2025-04-01"]


def test_run_and_contracts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    a, p = write_lists(tmp_path)
    active, pending = h.parse_active(a), h.parse_pending(p)
    plants = [{"id": "L100000104086", "name": "Roxboro Steam Plant", "city": "Roxboro", "county": "Person", "status": "operating", "owners": ""},
              {"id": "L100001080717", "name": "Fayetteville NetZero Data Center power station", "city": "Fayetteville", "county": "", "status": "announced", "owners": ""}]
    rec_by = {"7300029": {"docs": [{"type": "Permit Final Signed (PDF)", "name": "AQ_F_7300029_20241219_PRMT_Permit_T60", "date": "2024-12-19", "entry_id": 5,
                                    "url": "https://edocs.deq.nc.gov/AirQuality/ElectronicFile.aspx?docid=5&dbid=0&repo=AirQuality"}],
                          "read": [{"type": "Permit Final Signed (PDF)", "name": "t60", "date": "2024-12-19", "state": "read",
                                    "url": "https://edocs.deq.nc.gov/AirQuality/ElectronicFile.aspx?docid=5&dbid=0&repo=AirQuality",
                                    "facts": {"equipment": ["ES-EmGen2 one diesel emergency generator (2,943 horsepower)"], "sizes": []}}]}}
    hits = [{"id": "3300999", "name": "Example Data Center LLC", "county": "Edgecombe", "city": "Tarboro", "sic": "", "docs": []}]
    hv = tmp_path / "batches" / "us-nc" / "harvest"
    out = tmp_path / "permits"
    index = h.run(active, pending, h.parse_notices((FX / "notices.html").read_text()), plants, rec_by, hits, out, hv, stamp="2026-12-10")
    assert index["plants"]["L100000104086"]["facilities"] == ["7300029"] and index["plants"]["L100000104086"]["applications"] == ["7300029.26B"]
    assert index["plants"]["L100001080717"]["facilities"] == ["2600300"]  # a new site known only by its application
    text = (out / "L100000104086.md").read_text()
    assert "Facility ID 7300029" in text and "Application under review 7300029.26B" in text and "2,943 horsepower" in text
    un = (out / "_unmatched.md").read_text()
    assert "Amazon Data Services" in un and "Example Data Center LLC" in un and "Westside Elementary" not in un
    assert "EPA Comment Period" in (out / "_notices.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs", "srn"} <= set(f)
        assert all("number" in x for x in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-nc"})
    assert sites is not None and any(s["name"].startswith("Amazon Data Services") for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
