"""Offline tests for scopes/us-pa/harvest_psc.py: the Public Utility Commission document search results table, grouping rows into
dockets, docket classification, document ranking, document facts, plant matching and the psc_dockets.json contract that
build_state_brief.py --harvest reads. No network. The fixture in tests/fixtures/harvest_pa/ is a saved copy of the live results
page (2026-12-10)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-pa", "harvest_psc")
FIX = Path(__file__).parent / "fixtures" / "harvest_pa"


def rd(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


PLANTS = [{"id": "L100000104145", "name": "Homer City Generating Station", "city": "Homer City", "county": "Indiana",
           "statuses": ["construction"], "name_words": h.words("Homer City Generating Station")},
          {"id": "L1", "name": "Hunlock Power Station", "city": "Hunlock", "county": "Luzerne", "statuses": ["operating"],
           "name_words": h.words("Hunlock Power Station")}]


def test_results_table():
    rows, total, last = h.parse_results(rd("puc_document_search.html"))
    assert len(rows) == 11 and total == 11 and last == 1
    r = rows[0]
    assert r["docket"] == "P-2026-3065185" and r["url"] == "https://www.puc.pa.gov/pcdocs/1963588.pdf" and r["posted"] == "2026-12-09"
    assert r["utility"].startswith("PPL ELECTRIC") and r["utility_type"] == "Electric" and r["docket_url"].endswith("/docket/P-2026-3065185")
    assert h.parse_results("<html>nothing</html>") == ([], 0, 1)


def test_group_rows_and_classify():
    rows, _t, _l = h.parse_results(rd("puc_document_search.html"))
    dockets = h.group_rows(rows)
    assert "P-2026-3065185" in dockets and len(dockets) < len(rows) + 1
    d = dockets["P-2026-3065185"]
    assert d["filed"] <= d["latest_filing"] and d["documents"] and d["title"].startswith("PPL")
    relevant, key, reasons = h.classify(d)
    assert relevant and key and reasons
    wires = {"docket": "A-2026-1", "utility": "Aqua Pennsylvania", "utility_type": "Water", "case_type": "Application",
             "documents": [{"title": "Application for water main extension", "url": "https://x/a.pdf", "kind": "Application", "date": "2026-01-01"}]}
    assert h.classify(wires)[:2] == (False, False)
    truck = {"docket": "A-2026-2", "utility": "GENERATIONAL RUN TRUCKING LLC", "utility_type": "Motor Carrier", "case_type": "Application",
             "documents": [{"title": "Compliance filing", "url": "https://x/b.pdf", "kind": "Compliance", "date": "2026-01-01"}]}
    assert h.classify(truck)[:2] == (False, False)


def test_pick_docs_skips_procedural_filings():
    docs = [{"title": "Certificate of service", "kind": "Certificate of Service", "date": "2026-12-01", "url": "https://x/1.pdf"},
            {"title": "Petition for approval of large load tariff", "kind": "Petition", "date": "2026-10-01", "url": "https://x/2.pdf"},
            {"title": "Opinion and order", "kind": "Order", "date": "2026-11-01", "url": "https://x/3.pdf"},
            {"title": "Workbook", "kind": "Other", "date": "2026-11-02", "url": "https://x/4.xlsx"}]
    picked = h.pick_docs(docs, 5)
    assert sorted(d["url"] for d in picked) == ["https://x/2.pdf", "https://x/3.pdf"]


def test_doc_facts():
    f = h.doc_facts("The customer will build a 600 MW natural gas-fired combined cycle plant. Commercial operation is planned for 2028. "
                    "The site is located in Indiana County, Pennsylvania. Two GE 7HA.02 turbines will be installed.")
    assert f["technology"] and f["megawatts"] and f["in_service"] and f["location"]


def test_matching():
    d = {"docket": "P-2026-9", "utility": "Homer City Redevelopment", "description": "petition for a certificate", "orders": []}
    assert h.match_docket(PLANTS[0], d) and not h.match_docket(PLANTS[1], d)
    by_plant, matched = h.match_all(PLANTS, [d])
    assert by_plant["L100000104145"] == ["P-2026-9"] and "P-2026-9" in matched and d["matched"][0]["plant_id"] == "L100000104145"


def test_psc_dockets_json_contract(tmp_path):
    d = {"docket": "P-2026-3065185", "utility": "PPL Electric", "title": "PPL Electric: data center tariff", "filed": "2026-12-01", "latest_filing": "2026-12-09",
         "documents": [], "orders": [], "facts": {}, "key": True, "relevant": True, "url": "https://www.puc.pa.gov/docket/P-2026-3065185", "case_type": "Petition"}
    by_plant, matched = h.match_all(PLANTS, [d])
    un = h.write_outputs(tmp_path, PLANTS, [d], by_plant, matched, [{"name": "x", "url": "u", "how": "y"}], "2026-12-10", "2025-01-01")
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert data["dockets"][0]["docket"] == "P-2026-3065185" and data["unmatched_generation"] == ["P-2026-3065185"] and len(un) == 1
    assert (tmp_path / "psc_dockets.md").exists()
