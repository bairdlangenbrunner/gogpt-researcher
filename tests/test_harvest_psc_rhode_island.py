"""Offline tests for scopes/us-ri/harvest_psc.py and the ri_lib docket parsers: the Commission docket menu, the Siting Board list and
a Siting Board docket page on saved pages, key and plant matching, and the contract test that psc_dockets.json loads in
build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ri", "harvest_psc")
R = h.R
FX = Path(__file__).parent / "fixtures" / "harvest_ri"
PLANTS = [{"id": "L100000401898", "name": "Manchester Street power station", "city": "Providence", "county": "Providence", "owners": "", "statuses": {"operating"}, "plan": False},
          {"id": "L100000402327", "name": "Tiverton power plant", "city": "Tiverton", "county": "Newport", "owners": "", "statuses": {"operating"}, "plan": False}]


def rd(n):
    return (FX / n).read_text(errors="ignore")


def puc():
    return {r["number"]: dict(r, filed=h.date_in(r["title"]), status="") for r in R.parse_puc_docket_list(rd("puc_docket_list_sample.html"))}


def test_docket_menu_rows():
    r = puc()
    assert r["26-46-NG"]["utility"].startswith("The Narragansett Electric") and r["26-46-NG"]["url"] == "https://ripuc.ri.gov/Docket-26-46-NG"
    assert r["26-26-NG"]["filed"] == "2026-06-30" and r["26-26-NG"]["docket"] == "RIPUC 26-26-NG"


def test_key_filter_and_matching():
    r = puc()
    assert h.is_key(r["26-46-NG"]) and not h.is_key(r["26-33-GEN"])
    rules = h.plant_rules(PLANTS)
    assert h.match_docket(PLANTS[0], r["26-46-NG"], rules)
    assert not h.match_docket(PLANTS[1], r["26-46-NG"], rules)
    assert not h.is_key({"title": "Rate reconciliation filing", "utility": "Pascoag", "docket": "x"})
    assert h.is_key({"title": "Power purchase agreement for a 20 MW natural gas plant", "utility": "x", "docket": "x"})


def test_efsb_list_and_docket_page():
    rows = {r["number"]: r for r in R.parse_efsb_list(rd("efsb_list_sample.html"))}
    assert rows["SB-2026-02"]["status"] == "Open" and rows["SB-2026-02"]["url"] == "https://ripuc.ri.gov/Docket-SB-2026-02"
    assert rows["SB-2021-01"]["url"] == "https://ripuc.ri.gov/efsb/2021_SB_01.html" and "Revolution Wind" in rows["SB-2021-01"]["title"]
    d = R.parse_efsb_docket(rd("efsb_docket_sample.html"))
    assert d["heading"] == "SB-2026-02" and "208 MW" in d["title"] and len(d["documents"]) >= 5
    assert all(x["url"].startswith("https://ripuc.ri.gov/") for x in d["documents"])
    assert h.doc_priority({"label": "Order No. 178", "url": "a.pdf"}) < h.doc_priority({"label": "Figure", "url": "b.pdf"})
    assert h.keep_since({"docket": "EFSB SB-2015-06", "number": "SB-2015-06"}, "2020-01-01") and not h.keep_since({"docket": "EFSB SB-2005-06", "number": "SB-2005-06"}, "2020-01-01")


def test_contract(tmp_path):
    import build_state_brief as b
    recs = []
    for r in puc().values():
        recs.append(dict(r, filings=[]))
    out = h.L.write_psc(tmp_path, "Rhode Island dockets", "2020-01-01", recs, PLANTS, "2026-12-10",
                        lambda p, d: h.match_docket(p, d, h.plant_rules(PLANTS)), h.is_key)
    by_plant, unmatched = out
    assert by_plant["L100000401898"] == ["RIPUC 26-46-NG"]
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert {"dockets", "by_plant", "unmatched_generation"} <= set(data)
    assert all({"docket", "utility", "title", "matched"} <= set(d) for d in data["dockets"])
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert isinstance(tasks, dict)
