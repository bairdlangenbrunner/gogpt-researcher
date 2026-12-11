"""Offline tests for scopes/us-tn/tva_lib.py (shared TVA readers) and scopes/us-tn/harvest_psc.py: review list, detail, board and plan page parsers on
saved TVA pages, generation filtering, docket matching to GEM plants, and the contract test that psc_dockets.json loads in
build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

tva = load_scope_module("us-tn", "tva_lib")
h = load_scope_module("us-tn", "harvest_psc")
import njde_lib as lib  # noqa: E402

FX = Path(__file__).parent / "fixtures" / "harvest_tn"


def rev(slug):
    return tva.parse_nepa_detail((FX / f"nepa_{slug}.html").read_text(encoding="utf-8"), tva.NEPA_DETAIL + slug)


def test_list_and_detail():
    items = tva.parse_nepa_list((FX / "nepa_list.html").read_text(encoding="utf-8"))
    assert len(items) >= 10 and all(i["url"].startswith("https://www.tva.com") and i["slug"] for i in items)
    c = rev("cheatham-county-generation-site")
    assert c["title"] == "Cheatham County Generation Site" and "Cheatham" in c["location"]
    k = rev("kingston-fossil-plant-retirement")
    assert k["title"].startswith("Kingston") and tva.review_state(k) == ["TN"] and k["documents"]
    n = rev("new-caledonia-gas-plant")
    assert tva.review_state(n) == ["MS"]


def test_generation_filter():
    assert tva.is_generation(rev("cheatham-county-generation-site"))
    assert tva.is_generation(rev("allen-aeroderivative-combustion-turbine-project"))
    assert not tva.is_generation(rev("allen-ash-impoundment-closure"))


def test_board_and_irp_pages():
    b = tva.parse_board_page((FX / "board.html").read_text(encoding="utf-8"))
    assert any(m["date"] == "2026-08-20" for m in b["meetings"])
    files = tva.parse_board_meeting((FX / "board_meeting_20260521.html").read_text(encoding="utf-8"))
    assert files and all(f["url"].startswith("https://") for f in files)
    irp = tva.parse_irp_page((FX / "irp_final.html").read_text(encoding="utf-8"))
    kinds = " ".join(d["label"].lower() + " " + d["url"].lower() for d in irp)
    assert "vol-1" in kinds and "vol-2" in kinds


def test_match_and_contract(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100001025926", "name": "Cheatham County power plant", "owners": "", "city": "", "county": "Cheatham", "status": "shelved"},
              {"id": "L100000104184", "name": "Allen Fossil Plant", "owners": "", "city": "Memphis", "county": "Shelby", "status": "operating"}]
    pats = lib.plant_patterns(plants, {"L100001025926": [r"cheatham county"], "L100000104184": [r"\ballen\b"]})
    dockets = []
    for slug in ("cheatham-county-generation-site", "allen-aeroderivative-combustion-turbine-project", "new-caledonia-gas-plant"):
        d = tva.docket_from_review(rev(slug))
        d["seed"] = h.SEEDS.get(slug, "")
        dockets.append(lib.docket_record(d, tmp_path / "cache"))
    hv = tmp_path / "harvest"
    by_plant, unmatched = lib.write_psc_outputs(hv, h.LABEL, "2024-01-01", ["tva"], dockets, plants, pats, "2026-12-10", set(h.SEEDS.values()))
    assert by_plant["L100001025926"] == ["cheatham-county-generation-site"]
    assert by_plant["L100000104184"] == ["allen-aeroderivative-combustion-turbine-project"]
    assert "new-caledonia-gas-plant" in unmatched
    saved = json.loads((hv / "psc_dockets.json").read_text())
    for d in saved["dockets"]:
        assert {"docket", "utility", "filed", "title", "facts", "matched"} <= set(d)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100001025926" in tasks and "cheatham-county-generation-site" in tasks["L100001025926"][0][1]["task"]
    assert "new-caledonia-gas-plant" in b.render_harvest_brief(data)


def test_plant_extra_ids_exist_in_export():
    plants = {p["id"] for p in lib.load_plants("Tennessee")}
    assert set(h.PLANT_EXTRA) <= plants
