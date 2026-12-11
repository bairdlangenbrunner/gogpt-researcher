"""Offline tests for scopes/us-ga/harvest_psc.py: the FACTS docket header, the document list JSON, the attachment links, the filing
selection, key-docket detection, and the contract test that psc_dockets.json loads in build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ga", "harvest_psc")
lib = load_scope_module("us-ga", "ga_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_ga"


def test_docket_header_and_key_title():
    head = h.parse_docket_header((FX / "psc_docket_page.html").read_text())
    assert head["industry"] == "Electric" and head["status"] == "Open" and head["opened"] == "11/13/2024"
    assert "Certification" in head["title"] and h.is_electric_key(head)
    assert not h.is_electric_key({"title": "Dustcom Limited, Inc.", "industry": "GUFPA"})
    assert not h.is_electric_key({"title": "Certification of a pipeline", "industry": "Gas"})
    assert h.parse_docket_header("<html>nothing</html>") == {}


def test_document_list_and_attachments():
    docs = h.parse_doc_list(json.loads((FX / "psc_doc_list.json").read_text()))
    assert docs[0]["date"] >= docs[-1]["date"] and docs[0]["id"] == 229685 and docs[0]["filer"] == "Staff" and docs[0]["has_attachment"]
    atts = h.parse_attachments((FX / "psc_doc_page.html").read_text())
    assert atts == [{"url": "https://services.psc.ga.gov/api/v1/External/Public/Get/Document/DownloadFile/229456/110378",
                     "name": "dkt_56003_dsm_2026_q3.zip"}]
    assert h.parse_doc_list(None) == []


def test_filing_selection_puts_the_plan_and_orders_first():
    d = [{"id": 1, "date": "2026-12-09", "description": "Data Request from Commission Staff (STF-1)", "has_attachment": True},
         {"id": 2, "date": "2025-01-31", "description": "2025 Integrated Resource Plan PD", "has_attachment": True},
         {"id": 3, "date": "2025-02-01", "description": "Application for Leave to Intervene", "has_attachment": True},
         {"id": 4, "date": "2025-12-30", "description": "ORDER ON CERTIFICATION", "has_attachment": True},
         {"id": 5, "date": "2025-12-31", "description": "Letter", "has_attachment": False}]
    assert [x["id"] for x in h.select_filings(d, 5)] == [4, 2, 1]
    assert [x["id"] for x in h.select_filings(d, 1)] == [4]
    assert {"56002", "56003", "56298", "56310", "55378"} <= set(h.SEEDS)


def test_shared_files_load_in_build_state_brief(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000103850", "name": "Yates Steam Generating Plant", "owners": "", "city": "Whitesburg", "county": "Coweta",
               "status": "construction"}]
    pats = lib.plant_patterns(plants, h.PLANT_EXTRA)
    cache = tmp_path / "psc"
    (cache / "56298").mkdir(parents=True)
    (cache / "56298" / "1.txt").write_text("Georgia Power proposes Yates units 8, 9 and 10, three combined cycle units of 482 MW in service 2027. Plant Yates retirement 2038.")
    rec = {"docket": "56298", "title": "Georgia Power Company's all-source request for proposals and certification of generating resources",
           "industry": "Electric", "filed": "01/01/2025", "status": "Open", "url": "https://psc.ga.gov/search/facts-docket/?docketId=56298",
           "utility": "Georgia Power Company", "seed": "seed", "terms": ["seed"],
           "filings": [{"date": "2025-12-30", "description": "Order on certification of Yates units", "url": "https://psc.ga.gov/search/facts-document/?documentId=1",
                        "document_id": 1, "file": "1.txt"}]}
    rec = lib.docket_record(rec, cache)
    by_plant, unmatched = lib.write_psc_outputs(tmp_path, "Georgia PSC", "2023-01-01", h.TERMS, [rec], plants, pats, "2026-12-10", seeds=tuple(h.SEEDS))
    assert by_plant["L100000103850"] == ["56298"] and unmatched == []
    saved = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert saved["dockets"][0]["facts"]["megawatts"]
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100000103850" in tasks and "56298" in json.dumps(tasks["L100000103850"])
