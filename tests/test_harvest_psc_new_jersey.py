"""Offline tests for scopes/us-nj/harvest_psc.py: the BPU keyword result and case page parsers on saved pages, docket matching, and the
contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nj", "harvest_psc")
import njde_lib as lib  # noqa: E402

FX = Path(__file__).parent / "fixtures" / "harvest_nj"


def test_keyword_results():
    rows = h.parse_doc_results((FX / "bpu_keyword_results.html").read_text(errors="ignore"))
    assert len(rows) == 9
    r = rows[0]
    assert r["case_id"] == "2114623" and r["document_id"] == "1445279" and r["date"] == "2026-10-19"
    assert "DATA CENTER FAIR SHARE ACT" in r["title"] and r["folder"] == "NOTICES"


def test_case_page():
    c = h.parse_case((FX / "bpu_case.html").read_text(errors="ignore"))
    assert c["docket"] == "EO26080463-" and c["opened"] == "2026-08-10" and c["status"] == "UNDER REVIEW"
    assert c["title"].startswith("IN THE MATTER OF THE IMPLEMENTATION OF THE DATA CENTER FAIR SHARE ACT")
    assert len(c["docs"]) == 6 and c["docs"][0]["document_id"].isdigit()


def test_facts_and_link_date():
    f = lib.doc_facts("The Sewaren 7 unit will be retired in 2028 after the 540 MW combined cycle enters commercial operation in 2029.")
    assert f["megawatts"] and f["retirement"] and f["in_service"]
    assert lib.link_date("", "https://x/AgendaCenter/ViewFile/Agenda/_12112026-1278") == "2026-12-11"


def test_match_and_contract(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000402217", "name": "PSEG Sewaren generating station", "owners": "", "city": "Sewaren", "county": "Middlesex", "status": "operating"},
              {"id": "L100000402215", "name": "PSEG Kearny generating station", "owners": "", "city": "Kearny", "county": "Hudson", "status": "operating"}]
    pats = lib.plant_patterns(plants, h.PLANT_EXTRA)
    dockets = [
        {"docket": "EO26010001", "title": "IN THE MATTER OF THE PETITION OF PSEG FOSSIL FOR THE SEWAREN GENERATING STATION COMBINED CYCLE REPOWERING",
         "utility": "PSEG", "filed": "2026-01-02", "status": "OPEN", "terms": ["Sewaren"], "url": "https://publicaccess.bpu.state.nj.us/CaseSummary.aspx?case_id=1",
         "filings": [{"description": "Petition", "date": "2026-01-02", "url": "https://publicaccess.bpu.state.nj.us/DocumentHandler.ashx?document_id=1", "file": ""}], "text_blob": ""},
        {"docket": "QO25060358", "title": "IN THE MATTER OF NEW JERSEY'S RENEWED INVESTIGATION SURROUNDING RESOURCE ADEQUACY", "utility": "", "filed": "2025-06-01",
         "status": "OPEN", "terms": [], "url": "https://publicaccess.bpu.state.nj.us/CaseSummary.aspx?case_id=2", "filings": [], "text_blob": ""}]
    dockets = [lib.docket_record(d, tmp_path / "cache") for d in dockets]
    hv = tmp_path / "harvest"
    by_plant, unmatched = lib.write_psc_outputs(hv, "New Jersey Board of Public Utilities", "2022-01-01", ["Sewaren"], dockets, plants, pats, "2026-12-09")
    assert by_plant["L100000402217"] == ["EO26010001"] and by_plant["L100000402215"] == []
    assert unmatched == ["QO25060358"]
    saved = json.loads((hv / "psc_dockets.json").read_text())
    assert isinstance(saved["dockets"], list) and "unmatched_generation" in saved
    for d in saved["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
        assert all({"plant_id", "how"} <= set(m) for m in d["matched"])
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100000402217" in tasks and "PSC docket EO26010001" in tasks["L100000402217"][0][1]["task"]
    assert "QO25060358" in b.render_harvest_brief(data)
