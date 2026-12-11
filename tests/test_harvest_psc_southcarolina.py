"""Offline tests for scopes/us-sc/harvest_psc.py: the DMS docket header, the Matters and Orders tables, attachment links, filing selection,
key-docket detection, and the contract test that psc_dockets.json loads in build_state_brief. Saved samples, no network."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-sc", "harvest_psc")
lib = load_scope_module("us-sc", "sc_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_sc"
PAGE = (FX / "dms_docket_2025-250-E.html").read_text()


def test_docket_header_and_key_title():
    head = h.parse_docket_header(PAGE)
    assert head["docket"] == "2025-250-E" and head["industry"] == "Electric" and head["status"] == "Open"
    assert "Combined Cycle" in head["title"] and h.is_electric_key(head)
    assert not h.is_electric_key({"title": "Application of Palmetto Movers for a Class E certificate", "industry": "Transportation"})
    assert not h.is_electric_key({"title": "Certificate for a water system", "industry": "Water and Sewer"})
    assert h.parse_docket_header("<html>nothing</html>") == {}


def test_matters_and_attachments():
    ms = h.parse_matters(PAGE)
    assert len(ms) > 20 and all(m["date"] for m in ms)
    withatt = [m for m in ms if m["attachments"]]
    assert withatt and withatt[0]["attachments"][0]["url"].startswith("https://dms.psc.sc.gov/Attachments/Matter/")
    assert any("Duke Energy" in m["filer"] for m in ms)
    assert h.parse_matters(None) == []


def test_orders_table():
    orders = h.parse_orders(PAGE)
    assert orders and orders[0]["description"].startswith("Order ")
    assert all(a["url"].startswith("https://dms.psc.sc.gov/Attachments/Order/") for o in orders for a in o["attachments"])


def test_filing_selection_puts_the_plan_and_orders_first():
    att = [{"url": "u", "name": "x"}]
    d = [{"id": "1", "date": "2026-12-09", "type": "Discovery", "description": "Data Request response", "attachments": att},
         {"id": "2", "date": "2025-01-31", "type": "Application", "description": "2026 Integrated Resource Plan", "attachments": att},
         {"id": "3", "date": "2025-02-01", "type": "Notice of Appearance", "description": "Notice of Appearance", "attachments": att},
         {"id": "4", "date": "2025-12-30", "type": "Order", "description": "Order granting certificate", "attachments": att},
         {"id": "5", "date": "2025-12-31", "type": "Letter", "description": "Letter", "attachments": []}]
    assert [x["id"] for x in h.select_filings(d, 5)] == [4, 2, 1] or [x["id"] for x in h.select_filings(d, 5)] == ["4", "2", "1"]
    assert [x["id"] for x in h.select_filings(d, 1)] == ["4"]


def test_seed_resolution_and_index():
    cache = {"119564": {"docket": "2025-323-E", "title": "Joint Application of Santee Cooper for a Certificate ... Combined Cycle Generating Plant", "industry": "Electric",
                        "opened": "December 24, 2025", "status": "Open"},
             "119565": {"docket": "2025-324-T", "title": "Application for a taxi certificate", "industry": "Transportation", "opened": "x", "status": "Open"},
             "119566": {}}
    assert h.resolve_seeds(cache) == {"2025-323-E": "119564"}
    idx = h.index_entries(cache)
    assert [e["docket"] for e in idx] == ["2025-323-E"] and idx[0]["url"].endswith("/Detail/119564")


def test_contract_psc_dockets_load_in_build_state_brief():
    import build_state_brief as b
    plants = [p for p in lib.load_plants("South Carolina") if "IRP power station" not in p["name"]]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    head = h.parse_docket_header(PAGE)
    ms = h.parse_matters(PAGE)
    rec = {"docket": head["docket"], "title": head["title"], "industry": head["industry"], "filed": head["opened"], "status": head["status"],
           "url": "https://dms.psc.sc.gov/Web/Dockets/Detail/119473", "utility": "Duke Energy Carolinas", "documents": len(ms), "terms": ["seed"],
           "filings": [{"date": m["date"], "description": m["description"][:200], "url": m["attachments"][0]["url"], "document_id": m["id"], "filer": m["filer"]}
                       for m in ms if m["attachments"]][:5]}
    rec["filings"][0]["description"] = "DEC update on the Anderson Natural Gas Plant Project air permit"
    with tempfile.TemporaryDirectory() as t:
        hv = Path(t) / "harvest"
        by_plant, unmatched = lib.write_psc_outputs(hv, "South Carolina PSC", "2023-01-01", h.TERMS, [rec], plants, pats, "2026-12-10", seeds=("2025-250-E",))
        assert by_plant["L100001047688"] == ["2025-250-E"]  # Anderson Natural Gas Plant Project
        loaded = b.load_harvest(hv)
        assert "L100001047688" in loaded[0] and "psc" in loaded[1]
        assert json.loads((hv / "psc_dockets.json").read_text())["dockets"][0]["docket"] == "2025-250-E"
