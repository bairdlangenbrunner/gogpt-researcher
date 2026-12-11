"""Offline tests for scopes/us-mn/harvest_psc.py: the eFiling docket list and document table parsers on saved answers, plant
matching, --match-only, and the contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network, no Chrome."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-mn", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_mn"

PLANTS = [{"id": "L100000401987", "name": "Cambridge Station", "owners": "great river energy", "county": "Isanti", "plan": False},
          {"id": "L100001047834", "name": "Lyon power station", "owners": "xcel energy", "county": "Lyon", "plan": False},
          {"id": "L100000407865", "name": "Xcel IRP", "owners": "xcel energy", "county": "", "plan": True}]


def test_docket_list():
    rows = h.parse_dockets(json.loads((FX / "efiling_dockets_gs.json").read_text()))
    assert rows[0]["docket"] == "ET2/GS-22-122" and rows[0]["simple"] == "22-122" and rows[0]["type"] == "GS"
    assert rows[0]["companies"] == ["Great River Energy"] and "Cambridge 2" in rows[0]["title"]


def test_document_rows_skip_trade_secret():
    rows = h.parse_doc_rows((FX / "efiling_documents_rows.html").read_text())
    assert len(rows) == 4 and rows[0]["id"] == "20257-221343-01"
    assert rows[0]["url"].endswith("/download?contentSequence=0") and rows[0]["date"] == "2025-07-23" and rows[0]["type_code"] == "PR"
    assert h.docs_url("22-122").startswith("https://efiling.web.commerce.state.mn.us/documents?")


def test_filing_facts():
    facts = h.doc_facts((FX / "lyon_filing.txt").read_text())
    assert facts["megawatts"]


def test_matching_and_outputs(tmp_path):
    folder = tmp_path / "cache"
    (folder / "ET2_GS-22-122").mkdir(parents=True)
    (folder / "ET2_GS-22-122" / "20223-1-01.txt").write_text("Great River Energy proposes a 170 MW natural gas simple cycle combustion turbine at Cambridge 2. In service in 2024.\n")
    rec = {"docket": "ET2/GS-22-122", "simple": "22-122", "type": "GS", "title": "Application of Great River Energy for a Minor Alteration to its 170 MW Natural Gas Simple Cycle Combustion Turbine at its Cambridge 2 Peaking Plant Site in Isanti County",
           "companies": ["Great River Energy"], "terms": ["Cambridge"], "power": True, "first_filed": "2022-03-11", "last_filed": "2022-09-01",
           "action_count": 1, "recent": [], "url": h.docs_url("22-122"),
           "filings": [{"action": "20223-1-01", "document_id": "20223-1-01", "date": "2022-03-11", "description": "Initial Filing", "url": "u", "state": "read"}]}
    plan = {"docket": "E002/RP-24-67", "simple": "24-67", "type": "RP", "title": "2024-2040 Integrated Resource Plan.", "companies": ["Northern States Power Company"],
            "terms": [], "power": True, "first_filed": "2024-01-26", "last_filed": "2026-11-01", "action_count": 3, "recent": [], "url": h.docs_url("24-67")}
    other = {"docket": "E999/GS-26-9", "simple": "26-9", "type": "GS", "title": "Application for a combined cycle generating station in Examples County", "companies": ["Example Power"],
             "terms": [], "power": True, "first_filed": "2026-01-01", "last_filed": "2026-02-01", "action_count": 1, "recent": [], "url": h.docs_url("26-9")}
    dockets = [h.docket_record(r, folder) for r in (rec, plan, other)]
    assert dockets[0]["facts"]["megawatts"] and dockets[0]["utility"] == "Great River Energy"
    hv = tmp_path / "harvest"
    by_plant, unmatched = h.write_outputs(hv, "2022-01-01", ["x"], dockets, PLANTS, "2026-12-09")
    assert by_plant["L100000401987"] == ["ET2/GS-22-122"] and by_plant["L100000407865"] == ["E002/RP-24-67"]
    assert unmatched == ["E999/GS-26-9"]
    saved = json.loads((hv / "psc_dockets.json").read_text())
    assert isinstance(saved["dockets"], list) and saved["unmatched_generation"] == ["E999/GS-26-9"]
    for d in saved["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
        assert all({"plant_id", "how"} <= set(m) for m in d["matched"])
    import build_state_brief as b
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100000401987" in tasks and "ET2/GS-22-122" in tasks["L100000401987"][0][1]["task"]
    assert b.render_harvest_brief(data)
    again = [h.docket_record(d, folder) for d in h.from_saved(saved)]
    assert [d["docket"] for d in again] == ["ET2/GS-22-122", "E002/RP-24-67", "E999/GS-26-9"]
    assert again[0]["facts"]["megawatts"]


def test_run_with_responder(tmp_path, monkeypatch):
    dockets = json.loads((FX / "efiling_dockets_gs.json").read_text())
    rows = (FX / "efiling_documents_rows.html").read_text()

    def responder(url):
        if "/api/dockets" in url:
            return dockets if "docketTypeCodes=GS" in url or "description=Cambridge" in url else {"totalResults": 0, "content": []}
        if "/documents?" in url:
            return rows
        return None
    monkeypatch.setattr(h, "SEEDS", {})
    monkeypatch.setattr(h, "TYPES", ["GS"])
    monkeypatch.setattr(h, "YEARS", [2022])
    monkeypatch.setattr(h, "CONTENT_TERMS", [])
    net = h.Net(responder=responder)

    class A:
        since, docs, no_docs, only_seeds, dockets = "2022-01-01", 2, True, False, None
    hv = tmp_path / "hv"
    h.run(net, PLANTS, A, ["Cambridge"], tmp_path / "cache", hv)
    saved = json.loads((hv / "psc_dockets.json").read_text())
    assert [d["docket"] for d in saved["dockets"]] == ["ET2/GS-22-122"]
    assert saved["by_plant"]["L100000401987"] == ["ET2/GS-22-122"]
