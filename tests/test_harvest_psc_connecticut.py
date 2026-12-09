"""Offline tests for scopes/us-ct/harvest_psc.py: the Siting Council list and case page parsers on saved pages, key and plant matching,
and the contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ct", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_ct"
PLANTS = [{"id": "L100000402039", "name": "Kleen Energy Systems Project", "city": "Middletown", "county": "Middlesex", "owners": "", "statuses": {"operating"}, "plan": False},
          {"id": "L100000402413", "name": "Killingly energy center", "city": "Killingly", "county": "Windham", "owners": "", "statuses": {"cancelled"}, "plan": False}]


def rows():
    return {r["docket"]: r for r in h.parse_list((FX / "csc_list_sample.html").read_text(errors="ignore"))}


def test_list_parser_reads_petitions_and_dockets():
    r = rows()
    assert "CSC Petition 1719" in r and "CSC Petition 1716" in r and "CSC Docket 522" in r
    p = r["CSC Petition 1719"]
    assert p["utility"].startswith("SMART Technology Systems") and p["status"] == "Withdrawn" and p["decided"] == "2026-10-08"
    assert p["url"].endswith("/petition-nos-1701-1800/pe1719") and "trash-to-energy" in p["title"]
    d = r["CSC Docket 522"]
    assert d["pdfs"] and all(x["url"].startswith("https://") for x in d["pdfs"]) and "Findings" not in d["title"]


def test_key_filter_keeps_fuel_and_drops_solar_and_phones():
    r = rows()
    assert h.is_key(r["CSC Petition 1719"])
    assert not h.is_key(r["CSC Petition 1716"])  # solar only
    assert h.is_key({"title": "Bloom Energy petition for a 2.0-megawatt fuel cell facility in Colchester", "docket": "x"})
    assert not h.is_key({"title": "Cellco petition for a wireless telecommunications facility", "docket": "x"})


def test_case_page_lists_pdfs():
    docs = h.parse_case_page((FX / "csc_case_sample.html").read_text(errors="ignore"))
    assert len(docs) == 6 and docs[0]["url"].startswith("https://portal.ct.gov/-/media/csc/")
    assert h.pick_docs([{"label": "Figure 1", "url": "a.pdf"}, {"label": "Petition Narrative", "url": "b.pdf"}, {"label": "Decision and Order", "url": "c.pdf"}], 2)[0]["url"] == "c.pdf"


def test_since_uses_number_when_no_date():
    assert h.keep_since({"decided": "", "kind": "petition", "number": "1500"}, "2020-01-01")
    assert not h.keep_since({"decided": "", "kind": "petition", "number": "1100"}, "2020-01-01")
    assert not h.keep_since({"decided": "2018-01-01", "kind": "petition", "number": "1300"}, "2020-01-01")


def test_matching_and_contract(tmp_path):
    import build_state_brief as b
    recs = [{"docket": "CSC Docket 999", "title": "NTE Connecticut LLC application for the Killingly Energy Center, a 550 MW natural gas generating facility, Killingly",
             "utility": "NTE Connecticut LLC", "filed": "2026-01-02", "status": "Denied", "url": "https://portal.ct.gov/x", "town": "Killingly", "filings": [], "kind": "docket"},
            {"docket": "CSC Petition 1719", "title": "SMART petition for a 45-megawatt trash-to-energy electric generating facility Plainfield", "utility": "SMART", "filed": "2026-10-08",
             "status": "Withdrawn", "url": "https://portal.ct.gov/y", "town": "Plainfield", "filings": [], "kind": "petition"}]
    docs = [h.docket_record(r, tmp_path / "cache") for r in recs]
    by_plant, unmatched = h.write_outputs(tmp_path, "2020-01-01", docs, PLANTS, "2026-12-09")
    assert by_plant["L100000402413"] == ["CSC Docket 999"] and unmatched == ["CSC Petition 1719"]
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    for d in data["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
    assert {"dockets", "unmatched_generation", "by_plant"} <= set(data)
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert "L100000402413" in tasks and "Killingly" in tasks["L100000402413"][0][1]["task"]
