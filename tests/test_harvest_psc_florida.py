"""Offline tests for scopes/us-fl/harvest_psc.py: the docket number list, the docket header, the filing list, filing selection, key-title detection, the
siting page links, and the contract test that psc_dockets.json loads in build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-fl", "harvest_psc")
lib = load_scope_module("us-fl", "fl_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_fl"


def test_numbers_and_header():
    assert h.parse_numbers(json.loads((FX / "psc_numbers.json").read_text())) == ["20260086", "20260087", "20260088"] and h.parse_numbers(None) == []
    head = h.parse_header(json.loads((FX / "psc_header.json").read_text()))
    assert "St. Johns River Power Park" in head["title"] and h.parse_header({}) == {} and h.parse_header({"result": {"result": {"docketEventDetails": []}}}) == {}
    assert h.is_key(head["title"]) and h.is_key("Petition for determination of need for a new plant, by Seminole Electric Cooperative.")
    assert not h.is_key("Application for staff-assisted rate case in Highlands County, by Buttonwood Bay Utilities.")
    assert not h.is_key("Petition for approval of large load tariff, by Some Water Company water utility.")


def test_filings_and_selection():
    fl = h.parse_filings(json.loads((FX / "psc_filings.json").read_text()))
    assert fl and fl[0]["date"] >= fl[-1]["date"] and fl[0]["files"][0].startswith("https://www.floridapsc.com/pscfiles/library/filings/")
    d = [{"id": "1", "date": "2026-12-09", "description": "Notice of appearance", "files": ["u1"]},
         {"id": "2", "date": "2026-06-04", "description": "Petition for determination of need", "files": ["u2"]},
         {"id": "3", "date": "2026-09-09", "description": "Final Order approving determination of need", "files": ["u3"]},
         {"id": "4", "date": "2026-09-10", "description": "Hearing Exhibits", "files": []}]
    assert [x["id"] for x in h.select_filings(d, 5)] == ["3", "2"] and h.parse_filings(None) == []


def test_siting_links():
    page = (FX / "siting_in_process.html").read_text()
    links = h.siting_links(page)
    assert links and links[0][1].startswith("https://publicfiles.dep.state.fl.us/Siting/Outgoing/")
    assert "Applications in Process" in h.siting_text(page) or h.siting_text(page)


def test_shared_files_load_in_build_state_brief(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100001048250", "name": "JEA Power Island power station", "owners": "", "city": "Jacksonville", "county": "Duval", "status": "pre-construction"}]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    cache = tmp_path / "psc"
    (cache / "20260087").mkdir(parents=True)
    (cache / "20260087" / "1.txt").write_text("JEA proposes a 675 MW combined cycle unit at the St. Johns River Power Park site in service 2031. Northside units retire 2032.")
    rec = {"docket": "20260087", "title": "Petition for determination of need for a new combined cycle generating unit at St. Johns River Power Park Unit 3, by JEA.",
           "industry": "electric", "filed": "2026-06-04", "status": "open", "url": "https://www.floridapsc.com/ClerkOffice/DocketFiling?docketNo=20260087",
           "utility": "JEA", "seed": "seed", "terms": ["seed"],
           "filings": [{"date": "2026-09-09", "description": "Final order", "url": "https://www.floridapsc.com/pscfiles/library/filings/2026/06239-2026/06239-2026.pdf",
                        "document_id": "06239-2026", "file": "1.txt"}]}
    rec = lib.docket_record(rec, cache)
    by_plant, unmatched = lib.write_psc_outputs(tmp_path, "Florida PSC", "2023-01-01", h.TERMS, [rec], plants, pats, "2026-12-10", seeds=tuple(h.SEEDS))
    assert by_plant["L100001048250"] == ["20260087"] and unmatched == []
    saved = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert saved["dockets"][0]["facts"]["megawatts"]
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100001048250" in tasks and "20260087" in json.dumps(tasks["L100001048250"])
