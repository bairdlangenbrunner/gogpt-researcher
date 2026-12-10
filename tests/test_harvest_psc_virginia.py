"""Offline tests for scopes/us-va/harvest_psc.py: case filtering, plant and lead name matching, the document
keyword rule, SCC download addresses ('!' and '#' escaped), the %PDF fallback and the psc_dockets.json
contract that build_state_brief.py --harvest reads. No network. Fixtures in tests/fixtures/psc_virginia/ are
trimmed copies of the SCC Breeze answers."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-va", "harvest_psc")
FIX = Path(__file__).parent / "fixtures" / "psc_virginia"
CASES = json.loads((FIX / "cases.json").read_text())
DOCS = json.loads((FIX / "documents_147203.json").read_text())
PLANTS = [
    {"id": "L1", "name": "Chesterfield Energy Reliability Center", "terms": h.name_terms("Chesterfield Energy Reliability Center"), "statuses": []},
    {"id": "L2", "name": "Expedition Generating Station", "terms": h.name_terms("Expedition Generating Station"), "statuses": []},
    {"id": "L3", "name": "Dominion Energy VA and NC 2025 IRP power station 1", "terms": h.name_terms("Dominion Energy VA and NC 2025 IRP power station 1"), "statuses": []},
]
BY = {c["Case_Number"]: c for c in CASES}


def test_doc_url_escapes_bang_and_hash():
    assert h.doc_url("8f6q01!.PDF").endswith("/docketsearch/DOCS/8f6q01%21.PDF")
    assert h.doc_url("8#p101!.PDF").endswith("/DOCS/8%23p101%21.PDF")


def test_parse_odata_and_dates():
    assert h.parse_odata('"false"') == [] and h.parse_odata("not json") == []
    assert h.parse_odata('[{"a": 1}]') == [{"a": 1}]
    assert h.us_date("09/16/2026") == "2026-09-16" and h.us_date("2026-10-15T00:00:00.000") == "2026-10-15"
    assert h.case_year("PUR-2026-00151") == 2026 and h.case_year("PUE-2026-00151") == 0
    assert h.utility_of("Tallmadge Power, LLC - For a Certificate") == "Tallmadge Power, LLC"


def test_case_filtering():
    got = {n: h.classify(c, PLANTS)[:2] for n, c in BY.items()}
    assert got["PUR-2026-00151"] == (True, True)      # certificate for a generating facility
    assert got["PUR-2026-00102"] == (True, True)      # Expedition, a plant name and an owner
    assert got["PUR-2025-00037"] == (True, True)      # hand list
    assert got["PUR-2023-00160"][1] is False          # solar certificate only: listed, not read
    assert got["PUR-2021-00097"][1] is False          # fuel factor filing
    assert got["PUR-2021-00205"][1] is False
    assert h.classify({"Case_Number": "PUR-2022-00051", "Case_Caption": "Appalachian Power Company - 2022 filing"}, PLANTS)[1]


def test_name_matching():
    assert h.name_terms("Dominion Energy VA and NC 2025 IRP power station 1") == []
    assert "chesterfield energy reliability center" in h.name_terms("Chesterfield Energy Reliability Center")
    assert "expedition" in h.name_terms("Expedition Generating Station")
    assert "chesterfield" in h.name_terms("Chesterfield power station")
    _, _, _, mp, ml = h.classify(BY["PUR-2026-00102"], PLANTS)
    assert [p["id"] for p in mp] == ["L2"] and "Expedition" in ml
    assert not h.term_in("tall", "tallmadge power")
    _, _, _, mp2, ml2 = h.classify(BY["PUR-2026-00151"], PLANTS)
    assert mp2 == [] and "Tallmadge" in ml2


def test_document_keyword_rule():
    assert h.doc_kind("Virginia Electric and Power Company - Direct Testimony of A Witness") == "testimony"
    assert h.doc_kind("Hearing Examiner's Report - 11/20/2026") == "report"
    assert h.doc_kind("Final Order - 11/17/2026") == "order"
    assert h.doc_kind("Order for Notice and Hearing - 11/17/2026") == ""
    assert h.doc_kind("Tallmadge Power, LLC - Notice of Appearance of Counsel") == ""
    assert h.doc_kind("Company - Response to Staff Data Request 1-2 on Unit 3 capacity") == "data_request"
    assert h.doc_kind("Company - Response to Data Request on tax matters") == ""
    picked = h.pick_docs(DOCS, 12)
    names = [d["Document_Name"] for d in picked]
    assert picked and {d["kind"] for d in picked} <= {"application", "testimony"} and picked[0]["kind"] == "application"
    assert not any("Confidential Version" in n or "Protective" in n or "Comments" in n for n in names)
    assert len(h.pick_docs(DOCS, 3)) == 3


def test_facts_from_application_text():
    f = h.doc_facts((FIX / "application_sample.txt").read_text())
    assert any("376.6 MW" in x for x in f["megawatts"])
    assert any("SGT-800" in x for x in f["equipment_maker_model"])
    assert "simple-cycle" in f["technology"] and any("December 2028" in x for x in f["in_service"])
    assert any("Shenandoah County" in x for x in f["location"])
    assert not any("Document Control" in x for x in f["owner"] + f["location"])


class FakeResp:
    def __init__(self, body, ctype, status=200):
        self.status_code, self.content, self.headers = status, body, {"content-type": ctype}

    def iter_content(self, n):
        yield self.content


def test_html_answer_falls_back_to_wayback(tmp_path, monkeypatch):
    scc = h.Scc()
    seen = []

    def fake_get(url, **kw):
        seen.append(url)
        return FakeResp(b"%PDF-1.4 fake", "application/pdf") if "web.archive.org" in url else FakeResp(b"<html>404</html>", "text/html")
    monkeypatch.setattr(scc.s, "get", fake_get)
    monkeypatch.setattr(h, "wayback_url", lambda u: "https://web.archive.org/web/2026id_/" + u)
    dest = tmp_path / "a.pdf"
    ok, addr = scc.download("8#p101!.PDF", dest, 10_000_000)
    assert ok and "web.archive.org" in addr and dest.read_bytes().startswith(b"%PDF")
    assert seen[0].endswith("8%23p101%21.PDF")
    reported = []
    monkeypatch.setattr(h, "report_failure", lambda *a: reported.append(a))
    monkeypatch.setattr(h, "wayback_url", lambda u: "")
    ok, _ = scc.download("x.PDF", tmp_path / "b.pdf", 10_000_000)
    assert not ok and reported and not (tmp_path / "b.pdf").exists()


def test_fulltext_parse():
    d = json.loads((FIX / "fulltext_tallmadge.json").read_text())
    hits = h.parse_fulltext(d)
    assert hits[0]["case"] == "PUR-2026-00151" and hits[0]["date"] == "2026-09-16" and d["Total"] >= len(hits)


def test_output_contract(tmp_path):
    dockets = h.build_dockets(CASES, PLANTS)
    by = {d["docket"]: d for d in dockets}
    assert "PUR-2021-00097" not in by or by["PUR-2021-00097"]["key"] is False
    d = by["PUR-2026-00102"]
    d["documents"] = [{"doc_id": "1", "title": "Application", "kind": "application", "date": "2026-07-01",
                       "url": h.doc_url("8a!.PDF"), "read": True, "facts": {"megawatts": ["611 MW"]}}]
    d["facts"] = {"megawatts": ["611 MW"]}
    by_plant, matched = h.match_all(PLANTS, dockets)
    assert by_plant["L2"] == ["PUR-2026-00102"] and by_plant["L1"] == []
    h.write_outputs(tmp_path, PLANTS, dockets, by_plant, matched, [{"name": "n", "url": "u", "how": "h"}],
                    "2026-11-25", 2021, {"tallmadge": {"total": 14, "cases": {"PUR-2026-00151": 5}, "hits": []}})
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert {"dockets", "by_plant", "unmatched_generation", "sources", "generated"} <= set(data)
    row = next(x for x in data["dockets"] if x["docket"] == "PUR-2026-00102")
    assert [m["plant_id"] for m in row["matched"]] == ["L2"]
    assert row["facts"]["megawatts"] == ["611 MW"] and row["filed"] and row["utility"]
    assert "PUR-2026-00151" in data["unmatched_generation"]
    assert not any(k.startswith("_") for x in data["dockets"] for k in x)
    assert (tmp_path / "psc_dockets.md").read_text().startswith("# State Corporation Commission")
