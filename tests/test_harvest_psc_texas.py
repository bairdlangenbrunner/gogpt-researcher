"""Offline tests for scopes/us-tx/harvest_psc.py: the Interchange case list, filing list and document list parsers, classification, matching,
and the psc_dockets.json contract build_state_brief.py --harvest reads. Saved real pages, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

p = load_scope_module("us-tx", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_tx"


def test_case_list_filings_documents():
    cases = p.parse_case_list((FX / "puc_case_list.html").read_text())
    by = {c["docket"]: c for c in cases}
    assert by["55826"]["name"].startswith("TEXAS ENERGY FUND IN-ERCOT") and by["55826"]["filings"] == 51
    filings = p.parse_filings((FX / "puc_filings_56896.html").read_text())
    assert filings[0]["item"] == "1" and filings[0]["date"] == "2024-07-31" and filings[0]["documents_url"].endswith("itemNumber=1")
    docs = p.parse_documents((FX / "puc_documents_56896_2.html").read_text())
    assert [d["kind"] for d in docs] == ["ZIP", "PDF"] and docs[1]["url"].endswith("56896_2_1417473.PDF")


def test_classify_and_rank():
    tef = {"docket": "55826", "name": "TEXAS ENERGY FUND IN-ERCOT GENERATION LOAN PROGRAM", "description": ""}
    rel, key, why = p.classify(tef)
    assert rel and key and why
    wires = {"docket": "58000", "name": "APPLICATION OF X FOR AUTHORITY TO CHANGE RATES AND TRANSMISSION LINE", "description": ""}
    assert not p.classify(wires)[1]
    solar = {"docket": "58001", "name": "APPLICATION FOR A SOLAR GENERATION FACILITY", "description": ""}
    assert p.classify(solar)[0] and not p.classify(solar)[1]
    filings = p.parse_filings((FX / "puc_filings_56896.html").read_text())
    picked = p.pick_filings(filings, 3)
    assert len(picked) <= 3 and all(not p.DOC_SKIP.search(f["description"] + f["type"] + f["party"]) for f in picked)


def test_match_and_contract(tmp_path, monkeypatch):
    plants = [{"id": "L1", "name": "Rayburn Energy Station", "city": "", "county": "Grayson", "owner": "", "statuses": ["pre-construction"],
               "name_words": p.words("Rayburn Energy Station")}]
    d = {"docket": "59999", "name": "APPLICATION OF RAYBURN COUNTRY ELECTRIC COOPERATIVE FOR A GENERATING FACILITY", "description": "", "utility": "RAYBURN",
         "key": True, "relevant": True, "filing_descriptions": [], "documents": [], "facts": {}, "text_blob": ""}
    by_plant, matched = p.match_all(plants, [d])
    assert by_plant["L1"] == ["59999"] and "59999" in matched
    out = tmp_path / "harvest"
    p.write_outputs(out, plants, [d], by_plant, matched, [{"name": "n", "how": "h", "url": "u"}], "2026-12-10", 2021)
    data = json.loads((out / "psc_dockets.json").read_text())
    assert data["by_plant"]["L1"] == ["59999"] and data["dockets"][0]["docket"] == "59999"
    assert "Rayburn" in (out / "psc_dockets.md").read_text()
    (out / "queues.json").write_text(json.dumps({"entries": []}))
    import build_state_brief as b
    tasks, _ = b.load_harvest(out)
    assert isinstance(tasks, dict)


def test_run_read_case(tmp_path):
    pages = {"filings": (FX / "puc_filings_56896.html").read_text(), "docs": (FX / "puc_documents_56896_2.html").read_text()}

    def responder(url, params):
        if "/search/filings/" in url:
            return pages["filings"]
        if "/search/documents/" in url:
            return pages["docs"]
        return None   # downloads fail: the case still records the documents as not read

    psc = p.PUC(responder=responder)
    d = {"docket": "56896", "name": "TEF", "description": "", "utility": "PUC"}
    p.read_case(psc, d, 2, 10_000_000, read_docs=True, work=tmp_path)
    assert d["filed"] == "2024-07-31" and d["activities_listed"] > 5 and d["documents"]
    assert all(not x["read"] for x in d["documents"])
