"""Offline tests for scopes/us-oh/harvest_psc.py and oh_dis.py: the Docketing Information System purpose and case list pages,
a case record with its filings, a document record with its viewer address, the F5 rejection page, case number padding, the
relevance filter, plant matching from case titles and the psc_dockets.json contract that build_state_brief.py reads. No
network. Fixtures in tests/fixtures/harvest_oh/ are saved copies of the live pages (2026-12-10)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-oh", "harvest_psc")
dis = load_scope_module("us-oh", "oh_dis")
FIX = Path(__file__).parent / "fixtures" / "harvest_oh"


def rd(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


def test_case_number_forms():
    assert h.norm_docket("26-361-el-bgn") == "26-0361-EL-BGN" and h.norm_docket("26-0361-EL-BGN") == "26-0361-EL-BGN"
    assert h.year_of("26-0361-EL-BGN") == 2026 and h.year_of("99-1-EL-BGN") == 1999 and h.year_of("") == 0
    assert h.purpose_of("26-0361-EL-BGN") == "BGN" and h.purpose_of("junk") == ""
    assert dis.case_serial("23-0045-EL-BGN") == "23-0045"


def test_wall_detection():
    assert dis.is_wall("<html><head><title>Request Rejected</title></head></html>", 200)
    assert not dis.is_wall(rd("dis_c45.html"), 200)


def test_purpose_page_status_rows():
    assert h.parse_status_links(rd("dis_bgn.html")) == [("AR", 34), ("CL", 32), ("OPEN", 114), ("VOID", 14)]
    assert h.parse_purpose_counts(rd("dis_bgn.html")) == {"BGN": 14}


def test_case_list_page():
    rows = h.parse_case_list(rd("dis_bgn_open.html"))
    assert len(rows) == 10
    pcx = next(r for r in rows if r["docket"] == "26-0361-EL-BGN")
    assert pcx["title"] == "PowerConneX, Inc." and pcx["opened"] == "2026-04-10" and pcx["closed"] == ""
    assert any(r["docket"] == "25-0227-EL-BGN" and "Bluegrass" in r["title"] for r in rows)


def test_case_record_and_filings():
    rec = h.parse_case_record(rd("dis_c45.html"))
    assert rec["title"].startswith("Clear Mountain Energy Center") and rec["total"] >= 1
    f = rec["filings"][0]
    assert f["doc_id"] == "d950b79e-6cdc-4109-b1b4-bf4dece26a3a" and f["date"] == "2026-08-04" and f["pages"] == 284


def test_document_record():
    doc = h.parse_document_record(rd("dis_document.html"))
    assert doc["cmid"].startswith("A1001001A") and doc["filed"] == "2026-08-04" and doc["pages"] == 284 and doc["doc_type"] == "NO-Notice"
    assert h.parse_document_record("<html></html>")["cmid"] == ""


def test_classify_generation_and_wires_cases():
    gen = {"docket": "26-0361-EL-BGN", "title": "PowerConneX, Inc."}
    assert h.classify(gen)[1] is True
    solar = {"docket": "26-0500-EL-BGN", "title": "Sunny Meadows Solar Project"}
    assert h.classify(solar)[1] is False
    wires = {"docket": "26-0900-EL-BLN", "title": "AEP Ohio Transmission Company 138 kV transmission line rebuild"}
    assert h.classify(wires)[1] is False
    tariff = {"docket": "24-0508-EL-AIR", "title": "In the Matter of AEP Ohio data center tariff for large load customers"}
    assert h.classify(tariff)[1] is True


def plants():
    return [{"id": "L100001083725", "name": "PowerConneX New Albany 3 Energy Center", "city": "", "county": "Licking", "statuses": ["pre-construction"],
             "name_words": h.words("PowerConneX New Albany 3 Energy Center")},
            {"id": "L100001046658", "name": "Bluegrass power station", "city": "", "county": "Fayette", "statuses": ["pre-construction"],
             "name_words": h.words("Bluegrass power station")}]


def test_matching_by_known_case_and_title():
    ds = [{"docket": "26-0361-EL-BGN", "title": "PowerConneX, Inc."}, {"docket": "25-0227-EL-BGN", "title": "Bluegrass Power Generation LLC"},
          {"docket": "26-0999-EL-BGN", "title": "Unrelated Solar LLC"}]
    by_plant, matched = h.match_all(plants(), ds)
    assert by_plant["L100001083725"] == ["26-0361-EL-BGN"] and by_plant["L100001046658"] == ["25-0227-EL-BGN"]
    assert matched == {"26-0361-EL-BGN", "25-0227-EL-BGN"} and ds[2]["matched"] == []


def test_psc_known_covers_every_ohio_plant():
    ids = {p["id"] for p in h.load_plants()}
    assert len(ids) == 49 and ids <= set(h.PSC_KNOWN)


def test_json_contract(tmp_path):
    ds = [{"docket": "26-0361-EL-BGN", "title": "PowerConneX, Inc.", "opened": "2026-04-10", "closed": "", "key": True, "url": "x",
           "facts": {"megawatts": ["a 430 MW plant"]}, "documents": []}]
    ps = plants()
    by_plant, matched = h.match_all(ps, ds)
    h.write_outputs(tmp_path, ps, ds, by_plant, matched, [], "2026-12-10", 2023)
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    d = data["dockets"][0]
    assert d["utility"] == "PowerConneX, Inc." and d["filed"] == "2026-04-10" and d["matched"][0]["plant_id"] == "L100001083725"
    assert "unmatched_generation" in data and (tmp_path / "psc_dockets.md").exists()
