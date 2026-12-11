"""Offline tests for scopes/us-la/harvest_permits.py: the EDMS agency interest and document JSON, the public notice table and its attachment
dialogs, the quarterly Air Permits Issued workbook, document ranking, the page-image reader (mocked), and the contract tests that the
harvest's facilities.json loads in data_center_fleets and its plant indexes are written. Saved samples, no network."""
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-la", "harvest_permits")
lib = load_scope_module("us-la", "la_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_la"


def test_ai_and_document_rows():
    ai = [h.slim_ai(r) for r in json.loads((FX / "ai_filter.json").read_text())["data"]]
    assert ai[0]["ai"] and "Franklin Farms" in ai[0]["name"] and ai[0]["parish"] == "Richland"
    docs = [h.slim_doc(r) for r in json.loads((FX / "doc_filter.json").read_text())["data"]]
    assert docs and docs[0]["url"] == f"https://edms.deq.louisiana.gov/app/doc/view?doc={docs[0]['id']}"
    assert docs[0]["date"] >= docs[-1]["date"]


def test_filter_body_matches_the_advanced_search_page():
    b = h.doc_filter("194203", types=("Permits",), rows=50, medias=("Air Quality",))
    assert b["filter"]["aiInformation"] == "194203" and b["refinerFilter"]["documentTypes"] == ["Permits"]
    assert b["refinerFilter"]["medias"] == ["Air Quality"] and b["rows"] == 50 and b["sort"] == "documentDate"


def test_notice_table_and_attachment_dialogs():
    html = (FX / "notices.html").read_text()
    rows = h.attach_notice_docs(html, h.parse_notices(html))
    assert len(rows) == 2 and rows[0]["ai"] == "251270" and rows[0]["permit"] == "0320-00227-V0"
    assert len(rows[0]["docs"]) == 3 and rows[0]["docs"][0].startswith("https://edms.deq.louisiana.gov/app/doc/view?doc=")
    assert h.parse_notices("<html>nothing</html>") == []


def test_quarterly_workbook_and_links():
    import openpyxl
    import datetime as dt
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["AI Number", "AI Name", "Parish", "Permit Type", "Permit Number", "Activity Number", "Issue Final Decision"])
    ws.append([250175, "Buc-ees Lafayette LLC", "Lafayette", "Minor Source", "1520-00462-00", "PER20260002", dt.datetime(2026, 7, 1)])
    ws.append([1093, "Air Liquide Large Industries US LP - Geismar Utility Services", "Ascension", "Authorization to Construct", "-", "PER20260001",
               dt.datetime(2026, 7, 6)])
    buf = io.BytesIO()
    wb.save(buf)
    rows = h.parse_issued_xlsx(buf.getvalue(), "3Q 2026")
    assert len(rows) == 2 and rows[1]["ai"] == "1093" and rows[1]["issued"] == "2026-07-06" and rows[0]["source"] == "3Q 2026"
    page = ('<a href="/assets/docs/Air/PermitsIssuedByCalendarQuarter/3Q_26.xlsx">July</a>'
            '<a href="/assets/docs/Air/Air_Permit_Applications/Permits-Issued-by-Calendar-Quarter/1Q_21.xlsx">old</a>'
            '<a href="/assets/docs/Air/PermitsIssuedByCalendarQuarter/3Q_26.xlsx">dup</a>')
    assert h.issued_links(page) == [("3Q 2026", "https://www.deq.louisiana.gov/assets/docs/Air/PermitsIssuedByCalendarQuarter/3Q_26.xlsx")]


def test_power_test_and_document_ranking():
    assert h.is_power("Entergy Louisiana LLC - Little Gypsy") and h.is_power("Meta Platforms Rayville") and not h.is_power("1 Stop Auto Shop")
    docs = [{"id": 1, "date": "2026-07-16", "subtype": "Final Permit", "pages": 8}, {"id": 2, "date": "2026-11-01", "subtype": "Application", "pages": 3},
            {"id": 3, "date": "2026-12-01", "subtype": "Request for Information", "pages": 1}, {"id": 4, "date": "2025-01-01", "subtype": "Final Permit", "pages": 90}]
    got = [d["id"] for d in h.pick_docs(docs, 2)]
    assert 3 not in got and set(got) == {2, 1}


def test_plant_matching_uses_the_hand_checked_patterns():
    plants = [{"id": "L100001042995", "name": "Franklin Farms power station"}]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    assert h.match_plant("L100001042995", {"name": "Entergy Louisiana LLC - Franklin Farms Power Station", "alt_names": []}, pats)
    assert not h.match_plant("L100001042995", {"name": "Franklin City of", "alt_names": []}, pats)
    assert not lib.PLACEHOLDER.search("Little Gypsy power station") and lib.PLACEHOLDER.search("Cleco Power 2025 IRP power station 1")


def test_read_scan_with_mocked_viewer(tmp_path, monkeypatch):
    class R:
        def __init__(self, text="", content=b"", code=200):
            self.text, self.content, self.status_code = text, content, code

    class S:
        headers = {}

        def get(self, url, timeout=0):
            if "doc/view" in url:
                return R(text='{"documentToken":"abc-123"}')
            return R(content=b"x" * 5000 if "pageID=0" in url or "pageID=1" in url else b"x" * 100)

    monkeypatch.setattr(h.requests, "Session", lambda: S())
    monkeypatch.setattr(h.shutil, "which", lambda x: "/usr/bin/tesseract")

    class P:
        stdout = "Two natural gas turbines of 60 MW each."
    monkeypatch.setattr(h.subprocess, "run", lambda *a, **k: P())
    monkeypatch.setattr(h, "log_download", lambda *a, **k: None)
    text, state = h.read_scan(15445395, 8, tmp_path, max_pages=5)
    assert text.count("[page") == 2 and "60 MW" in text and "2 of 8" in state
    assert (tmp_path / "15445395.txt").exists() and not list(tmp_path.glob("ldeq_*"))
    again, state2 = h.read_scan(15445395, 8, tmp_path)
    assert again == text and "saved" in state2


def test_build_writes_indexes_and_facilities_that_data_center_fleets_reads(tmp_path, monkeypatch):
    import data_center_fleets as dcf
    plants = [{"id": "L100001042995", "name": "Franklin Farms power station", "status": "construction", "city": "Holly Ridge", "county": "Richland"}]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    ai = [h.slim_ai(r) for r in json.loads((FX / "ai_filter.json").read_text())["data"]]
    docs = [h.slim_doc(r) for r in json.loads((FX / "doc_filter.json").read_text())["data"]]
    dc = {"ai": "249874", "name": "Richland Parish Data Center", "alt_names": [], "alt_ids": [], "address": "Rayville, LA 71269", "mailing": "",
          "type": "", "region": "", "parish": "Richland", "city": "Rayville", "lat": None, "lon": None, "terms": ["data center"]}
    raw = {"harvested": "2026-12-10T10:00:00-0500", "ai_by_plant": {"L100001042995": ai[:1]}, "docs": {ai[0]["ai"]: docs, "249874": docs[:1]},
           "notices": [], "issued": [{"ai": "249874", "name": "Richland Parish Data Center", "parish": "Richland", "type": "Authorization to Construct",
                                      "permit": "2480-00012-00", "activity": "PER20260003", "issued": "2026-10-01", "source": "3Q 2026"}],
           "sweep": {"249874": dc}, "read": {}}
    out, hv = tmp_path / "permits", tmp_path / "batches" / "us-la" / "harvest"
    out.mkdir(parents=True)
    hv.mkdir(parents=True)
    idx = h.build(raw, plants, pats, out, hv, "2026-12-10")
    assert idx["plants"]["L100001042995"]["facilities"] == 1
    for f in ("L100001042995.md", "_unmatched.md", "_notices.md", "_issued_power.md", "index.json"):
        assert (out / f).exists()
    assert "Richland Parish Data Center" in (out / "_unmatched.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert set(fac) >= {"matched", "unmatched"} and fac["unmatched"][0]["name"] == "Richland Parish Data Center"
    assert fac["unmatched"][0]["permits"][0]["number"] == "2480-00012-00"
    monkeypatch.setattr(dcf, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(dcf, "names_with_data_center_codes", lambda tag: set())
    cands = dcf.facilities_from_harvest({"tag": "us-la"})
    assert [c["name"] for c in cands] == ["Richland Parish Data Center"]
    assert "2480-00012-00" in cands[0]["permits"] and cands[0]["city"] == "Rayville"
    # an offline rebuild gives the same plant index
    idx2 = h.build(json.loads(json.dumps(raw)), plants, pats, out, hv, "2026-12-11")
    assert idx2["plants"] == idx["plants"]
