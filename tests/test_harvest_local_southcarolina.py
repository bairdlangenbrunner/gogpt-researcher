"""Offline tests for scopes/us-sc/harvest_local.py: the CivicClerk events JSON, the bodies lists and the contract test that local_records.json
loads in build_state_brief. Saved samples, no network."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-sc", "harvest_local")
lib = load_scope_module("us-sc", "sc_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_sc"


def test_civicclerk_parse_and_urls():
    rows = h.parse_civicclerk(json.loads((FX / "civicclerk_events.json").read_text()), "georgetowncosc")
    assert rows and all(r["files"] for r in rows)
    f = rows[0]["files"][0]
    assert f["url"].startswith("https://georgetowncosc.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=") and rows[0]["date"][:2] == "20"
    assert "startDateTime ge" in h.civicclerk_url("georgetowncosc", 0, "2025-01-01", "2026-12-10").replace("%20", " ")


def test_bodies_are_defined_and_distinct():
    assert len(h.CIVICCLERK) >= 9 and len(h.INDEX_PAGES) >= 10
    assert not set(h.CIVICCLERK) & set(h.INDEX_PAGES)
    assert any("Lexington" in k for k in h.NOT_SCRIPTED)


def test_contract_local_records_load_in_build_state_brief():
    import build_state_brief as b
    plants = [p for p in lib.load_plants("South Carolina") if "IRP power station" not in p["name"]]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    text = "The council heard a request from Santee Cooper about the Winyah Generating Station and two new combustion turbines of 53 MW each."
    rec = lib.make_record("georgetown-county", "2026-05-12", "County Council agenda packet", "https://georgetowncosc.api.civicclerk.com/v1/x", text, "read", pats,
                          h.LEAD_TERMS)
    assert rec["sentences"] and rec["named"]
    body = {"id": "georgetown-county", "name": "Georgetown County Council", "county": "", "reader": "civicclerk", "index": "https://georgetowncosc.portal.civicclerk.com/",
            "listed": 1, "read": 1, "state": "1 meeting"}
    with tempfile.TemporaryDirectory() as t:
        hv = Path(t) / "harvest"
        lib.write_psc_outputs(hv, "South Carolina PSC", "2024-01-01", [], [], plants, pats, "2026-12-10")  # load_harvest wants a psc file beside the local one
        by_plant = lib.write_local_outputs(hv, "South Carolina", [body], [rec], plants, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
        assert by_plant["L100000104182"]  # Winyah Generating Station
        loaded = b.load_harvest(hv)
        assert "L100000104182" in str(loaded[1]["local"])
