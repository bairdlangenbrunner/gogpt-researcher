"""Offline tests for scopes/us-nv/harvest_psc.py: the PUCN OnBase search parser, docket grouping, title reading and plant matching,
and the contract test that psc_dockets.json loads in build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nv", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_nv"


def rows():
    return h.parse_rows(json.loads((FX / "puc_search.json").read_text()))


def test_rows_and_grouping():
    r = rows()
    assert len(r) == 3 and r[0]["docket"] == "26-06016" and r[0]["code"] == "EPA" and r[0]["industry"] == "UEL"
    assert r[0]["doctype"] == "ORIGINAL FILING" and r[0]["filed"] == "2026-06-17" and r[0]["company"] == "NXF"
    groups = h.group_dockets(r)
    g = groups["26-06016"]
    assert g["code"] == "EPA" and {f["doctype"] for f in g["filings"]} >= {"ORIGINAL FILING", "ORDER"} and all(f["url"].startswith("https://puc-onbase.nv.gov/api/Document/") for f in g["filings"])
    assert h.is_key({**g, "docket": "26-06016"})


def test_title_from_filing_text():
    t = (FX / "filing_26-06016.txt").read_text()
    title = h.title_of("RECEIVED FROM: STATE OF NEVADA " + t)
    assert title.startswith("Application of Nexus Fulcrum LLC Under the Utility Environmental Protection Act")
    assert "510 MW" in title and "Dear" not in title
    assert h.title_of("") == ""


def test_matching():
    plants = [{"id": "L100001084862", "name": "Nexus Fulcrum Power Plant"}, {"id": "L100000401584", "name": "Silverhawk power station"}]
    d = {"docket": "26-06016", "title": "Application of Nexus Fulcrum LLC under the Utility Environmental Protection Act to construct a 510 MW gas plant",
         "filings": [], "code": "EPA", "industry": "UEL", "text_blob": ""}
    by_plant, matched = h.match_all(plants, [d])
    assert by_plant["L100001084862"] == ["26-06016"] and by_plant["L100000401584"] == [] and "26-06016" in matched


def test_json_loads_in_brief_builder(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100001084862", "name": "Nexus Fulcrum Power Plant"}]
    groups = h.group_dockets(rows())
    d = h.docket_record({"docket": "26-06016", **groups["26-06016"], "title": "Application of Nexus Fulcrum LLC to construct a 510 MW natural gas plant"}, tmp_path)
    h.write_outputs(tmp_path, "2026-06-01", [d], plants, "2026-12-09")
    saved = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert saved["by_plant"]["L100001084862"] == ["26-06016"] and saved["dockets"][0]["docket"] == "26-06016"
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100001084862" in tasks
