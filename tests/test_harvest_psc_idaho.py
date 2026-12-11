"""Offline tests for scopes/us-id/harvest_psc.py: the IPUC case list and case page parsers on saved pages, document choice, plant matching,
and the contract test that psc_dockets.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-id", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_id"


def test_case_list():
    rows = h.parse_case_list((FX / "ipuc_case_list.html").read_text())
    r = {x["docket"]: x for x in rows}
    assert len(rows) == 4 and "SOUTH HILLS AND PEREGRINE" in r["IPC-E-26-04"]["title"]
    assert r["IPC-E-26-04"]["url"] == "https://puc.idaho.gov/Case/Details/7719" and r["IPC-E-26-04"]["utility"] == "IDAHO POWER COMPANY"
    assert h.case_year("IPC-E-26-04") == 26 and h.case_year("junk") == 0


def test_case_page():
    d = h.parse_case((FX / "ipuc_case_7719.html").read_text(), "https://puc.idaho.gov/Case/Details/7719")
    assert d["docket"] == "IPC-E-26-04" and d["filed"] == "2026-03-11" and d["status"] == "Notice Received"
    labels = [x["label"] for x in d["documents"]]
    assert "APPLICATION - REDACTED.PDF" in labels
    app = [x for x in d["documents"] if x["label"].startswith("APPLICATION")][0]
    assert app["url"] == "https://lf-puc.idaho.gov/WebLink/DocView.aspx?dbid=0&id=156095"
    assert app["download"] == "https://lf-puc.idaho.gov/WebLink/ElectronicFile.aspx?docid=156095&dbid=0" and app["section"] == "Case Files"
    first = h.pick_docs(d["documents"], 4)
    assert first[0]["label"].startswith("APPLICATION") and len(first) == 4
    assert not any(x["section"] in ("Public Comments", "Intervenor") for x in first)
    assert not any("COMMENTS_" in x["label"] for x in first)


def test_facts_need_a_phrase_and_a_year():
    f = h.doc_facts("Dated this day of August, 2024. The plant will come online in 2030 with 131.2 MW. Three Solar Titan 350 turbines are proposed.")
    assert f["retirement"] == [] and f["in_service"] == []
    g = h.doc_facts("The Project will be placed in service in the first half of 2029 and will add 122 MW at the site.")
    assert g["in_service"] and g["megawatts"]


def test_keys_and_matching():
    assert h.is_key({"docket": "IPC-E-26-04", "title": "APPLICATION FOR CERTIFICATES OF PUBLIC CONVENIENCE AND NECESSITY FOR THE SOUTH HILLS AND PEREGRINE POWER PLANTS"})
    assert not h.is_key({"docket": "IPC-E-26-27", "title": "Application for Modifications to the Companys Interconnection Rules for Customer Distributed Energy Resources"})
    assert not h.is_key({"docket": "IPC-E-26-20", "title": "APPLICATION FOR APPROVAL OF A POWER PURCHASE AGREEMENT WITH BLUEBIRD SOLAR PROJECT AND STORAGE"})
    plants = [{"id": "L100001083007", "name": "Peregrine Energy Center", "owners": "idaho power co [100%]", "county": "Elmore county", "plan": False},
              {"id": "L100001064649", "name": "Idaho Power 2025 IRP power stations", "owners": "idaho power co [100%]", "county": "", "plan": True},
              {"id": "L100000401736", "name": "Rathdrum power station", "owners": "avista corp [100%]", "county": "Kootenai", "plan": False}]
    dockets = [{"docket": "IPC-E-26-04", "title": "IDAHO POWER COMPANY -- CERTIFICATES FOR THE SOUTH HILLS AND PEREGRINE POWER PLANTS", "utility": "IDAHO POWER COMPANY", "text_blob": ""},
               {"docket": "IPC-E-25-23", "title": "IDAHO POWER COMPANY -- 2025 INTEGRATED RESOURCE PLAN", "utility": "IDAHO POWER COMPANY", "text_blob": ""},
               {"docket": "AVU-E-24-13", "title": "AVISTA -- 2025 ELECTRIC INTEGRATED RESOURCE PLAN (IRP)", "utility": "AVISTA UTILITIES, INC", "text_blob": ""}]
    by_plant, matched = h.match_all(plants, dockets)
    assert by_plant["L100001083007"] == ["IPC-E-26-04"]
    assert by_plant["L100001064649"] == ["IPC-E-25-23"]
    assert by_plant["L100000401736"] == []


def test_psc_json_loads_in_build_state_brief(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100001083007", "name": "Peregrine Energy Center", "owners": "idaho power co [100%]", "county": "Elmore county", "plan": False}]
    dockets = [{"docket": "IPC-E-26-04", "title": "IDAHO POWER COMPANY -- CERTIFICATES FOR THE SOUTH HILLS AND PEREGRINE POWER PLANTS", "utility": "IDAHO POWER COMPANY",
                "filed": "2026-03-11", "status": "Notice Received", "url": "https://puc.idaho.gov/Case/Details/7719", "seed": "", "text_blob": "",
                "facts": {"megawatts": ["430 MW"]}, "filings": [{"label": "APPLICATION", "url": "https://lf-puc.idaho.gov/WebLink/DocView.aspx?dbid=0&id=156095", "state": "read"}]}]
    h.write_outputs(tmp_path, "2024-01-01", dockets, plants, "2026-12-09")
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert isinstance(data["dockets"], list) and "unmatched_generation" in data and data["by_plant"]["L100001083007"] == ["IPC-E-26-04"]
    d0 = data["dockets"][0]
    assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d0) and d0["matched"][0]["plant_id"] == "L100001083007"
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, hdata = b.load_harvest(tmp_path)
    assert isinstance(tasks, dict)
