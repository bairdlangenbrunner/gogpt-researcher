"""Offline tests for scopes/us-wa/harvest_psc.py: the UTC docket list and filing list parsers, the EFSEC facility list and document search
parsers on saved pages, docket records, plant matching, and the contract test that psc_dockets.json loads in build_state_brief.load_harvest.
No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-wa", "harvest_psc", "wa_harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_wa"


def read_text(name):
    return (FX / name).read_text(encoding="utf-8")


def test_utc_list_and_docsets():
    rows = h.parse_utc_list(read_text("utc_list.html"))
    assert rows and rows[0]["number"] == "260901" and rows[0]["industry"] == "Electric" and rows[0]["url"].endswith("/casedocket/2026/260901")
    info = h.parse_docsets(read_text("utc_docsets.html"), "2026", "260901")
    assert info["prefix"] == "UE" and info["meta"]["Company"] == "Avista Corporation"
    assert info["docs"][0]["date"] == "2026-12-09" and info["docs"][0]["files"][0]["url"].startswith("https://apiproxy.utc.wa.gov/cases/GetDocument?docID=")
    rec = h.utc_record(rows[0], info, {"Avista"}, h.SEEDS)
    assert rec["docket"] == "UE-260901" and rec["filed"] == "2026-10-30" and rec["status"] == "Pending"


def test_efsec_facilities_and_documents():
    fac = h.parse_efsec_facilities(read_text("efsec_facilities.html"))
    assert any(f["name"] == "Carriger Solar" and f["nid"] == "109" for f in fac)
    docs = h.parse_efsec_docs(read_text("efsec_docs_111.html"))
    assert docs["total"] == 47 and docs["rows"][0]["facility"] == "Chehalis Generation Facility" and docs["rows"][0]["type"] == "Notice"
    rec = h.efsec_record({"nid": "111", "slug": "chehalis-generation-facility", "name": "Chehalis Generation Facility",
                          "url": "https://efsec.wa.gov/facilities/chehalis-generation-facility"}, docs["rows"])
    assert rec["docket"] == "EFSEC Chehalis Generation Facility" and rec["status"] == "Operational" and rec["filed"] == "2026-11-25"


def test_match_and_contract(tmp_path):
    import build_state_brief as b
    njde = h.lib
    plants = [{"id": "L100000402185", "name": "Chehalis generating facility", "owners": "", "city": "Chehalis", "county": "Lewis", "status": "operating"},
              {"id": "L100000402244", "name": "Mint Farm generating station", "owners": "", "city": "Longview", "county": "Cowlitz", "status": "operating"}]
    pats = njde.plant_patterns(plants, h.PLANT_EXTRA)
    docs = h.parse_efsec_docs(read_text("efsec_docs_111.html"))
    efsec = h.efsec_record({"nid": "111", "slug": "chehalis-generation-facility", "name": "Chehalis Generation Facility", "url": "https://efsec.wa.gov/x"}, docs["rows"])
    rows = h.parse_utc_list(read_text("utc_list.html"))
    utc = h.utc_record(rows[0], h.parse_docsets(read_text("utc_docsets.html"), "2026", "260901"), {"Avista"}, h.SEEDS)
    cache = tmp_path / "psc"
    dockets = [njde.docket_record(h.docket_view(x, []), cache) for x in (efsec, utc)]
    hv = tmp_path / "batches" / "us-wa" / "harvest"
    by_plant, unmatched = njde.write_psc_outputs(hv, "Washington UTC and EFSEC", "2022-01-01", ["Chehalis"], dockets, plants, pats, "2026-12-10")
    assert by_plant["L100000402185"] == ["EFSEC Chehalis Generation Facility"]
    data = json.loads((hv / "psc_dockets.json").read_text())
    assert {"dockets", "by_plant", "unmatched_generation"} <= set(data)
    for d in data["dockets"]:
        assert {"docket", "utility", "filed", "title", "matched", "filings"} <= set(d)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, loaded = b.load_harvest(hv)
    assert isinstance(tasks, dict)
