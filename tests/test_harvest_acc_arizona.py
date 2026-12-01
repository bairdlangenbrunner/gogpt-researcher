"""Offline tests for scopes/us-az/harvest_acc.py: search and docket parsing, the relevance and key rules, document
picking, plant name matching, fact sentences and the psc_dockets.json contract that build_state_brief.py --harvest
reads. No network. Fixtures in tests/fixtures/acc_arizona/ are trimmed copies of the ACC eDocket JSON answers."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-az", "harvest_acc")
FIX = Path(__file__).parent / "fixtures" / "acc_arizona"
ROWS = h.parse_search(json.loads((FIX / "search.json").read_text()))
DOCKET = h.parse_docket(json.loads((FIX / "docket_30177.json").read_text()))
PLANTS = [{"id": "L1", "name": "Mariposa Energy Park", "terms": h.name_terms("Mariposa Energy Park"), "statuses": []},
          {"id": "L2", "name": "Springerville Generating Station", "terms": h.name_terms("Springerville Generating Station"), "statuses": []}]
BY = {r["docket"]: r for r in ROWS}


def test_parse_search_and_dates():
    assert len(ROWS) == 5 and ROWS[0]["docket"] == "L-21424A-26-0431-00271" and ROWS[0]["docket_id"]
    assert h.parse_search({}) == [] and h.parse_search(None) == []
    assert h.date_of("2026-10-15T00:00:00") == "2026-10-15" and h.date_of("10/5/2026") == "2026-10-05" and h.date_of("") == ""
    assert h.docket_year("E-01345A-16-0131") == 2016 and h.docket_year("nonsense") == 0


def test_parse_docket_lists_documents_newest_first():
    docs = DOCKET["documents"]
    assert docs and all(d["image"] for d in docs)
    assert [d["date"] for d in docs] == sorted((d["date"] for d in docs), reverse=True)


def test_name_terms_drop_generic_endings_and_placeholders():
    assert "springerville" in h.name_terms("Springerville Generating Station")
    assert h.name_terms("APS 2025 IRP power station 1") == []


def test_siting_case_is_key_and_names_plant():
    rel, key, reasons, mp, ml = h.classify(BY["L-21418A-26-0282-00265"], PLANTS)
    assert rel and key and [p["id"] for p in mp] == ["L1"]
    rel, key, reasons, mp, ml = h.classify(BY["L-21424A-26-0431-00271"], PLANTS)
    assert rel and key and "Steele Energy Center" in ml


def test_wires_wind_solar_and_other_services_are_not_key():
    row = {"docket": "E-01345A-26-0001", "title": "application for a 230 kV transmission line and substation", "utility": "Arizona Public Service Co"}
    rel, key, *_ = h.classify(row, PLANTS)
    assert rel and not key
    row = {"docket": "E-01345A-26-0002", "title": "solar photovoltaic net metering tariff", "utility": "Arizona Public Service Co"}
    assert not h.classify(row, PLANTS)[1]
    row = {"docket": "T-01051B-26-0003", "title": "local exchange telephone service", "utility": "Example Telecom"}
    assert not h.classify(row, PLANTS)[0]


def test_seed_docket_is_always_key():
    row = {"docket": "E-99999A-25-0058", "title": "in the matter of something", "utility": ""}
    assert h.classify(row, PLANTS)[:2] == (True, True)


def test_doc_kind_and_pick_docs():
    assert h.doc_kind("Returned Certified Mail") == ""
    assert h.doc_kind("Application for a Certificate of Environmental Compatibility") == "application"
    assert h.doc_kind("Direct Testimony of Jane Doe") == "testimony"
    assert h.doc_kind("Decision No. 80000") == "decision"
    docs = [{"name": "Direct Testimony of A", "date": "2026-02-01", "image": "2"},
            {"name": "Application for a Certificate of Environmental Compatibility", "date": "2026-01-01", "image": "1"},
            {"name": "Notice of Hearing", "date": "2026-03-01", "image": "3"},
            {"name": "Exhibit A to the application", "date": "2026-01-02", "image": "4"}]
    got = h.pick_docs(docs, 3)
    assert [d["image"] for d in got] == ["1", "4", "2"] or [d["image"] for d in got][0] == "1"
    assert "3" not in [d["image"] for d in got]


def test_doc_facts_reads_size_technology_and_location():
    text = ("The Project will consist of two natural gas-fired combustion turbines with a nominal capacity of 400 MW. "
            "The facility is located in Pinal County, Arizona, near the town of Eloy. "
            "Commercial operation is expected in 2029. The applicant is Example Power LLC.")
    f = h.doc_facts(text)
    assert any("400 MW" in s for s in f["megawatts"])
    assert any("combustion turbine" in t for t in f["technology"])
    assert f["location"] and f["in_service"]


def test_is_pdf():
    assert h.is_pdf(b"%PDF-1.7 x") and not h.is_pdf(b"<html>")


def test_output_contract(tmp_path):
    rel, key, reasons, mp, ml = h.classify(BY["L-21418A-26-0282-00265"], PLANTS)
    row = {"docket": "L-21418A-26-0282-00265", "docket_id": 1, "utility": "x", "title": "t", "filed": "2026-01-01", "status": "Open",
           "url": "u", "relevant": rel, "key": key, "reasons": reasons, "leads": ml, "documents": [], "facts": {},
           "matched": [{"plant_id": p["id"], "plant": p["name"], "how": "name"} for p in mp]}
    data = h.write_outputs(tmp_path, [row], True, 3, "2026-12-01")
    for k in ("generated", "from_year", "sources", "dockets", "unmatched_generation"):
        assert k in data
    assert json.loads((tmp_path / "psc_dockets.json").read_text())["dockets"][0]["matched"][0]["plant_id"] == "L1"
    assert (tmp_path / "psc_dockets.md").read_text().startswith("# Arizona Corporation Commission")
