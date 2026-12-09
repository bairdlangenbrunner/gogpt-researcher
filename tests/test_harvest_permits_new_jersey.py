"""Offline tests for scopes/us-nj/harvest_permits.py: the registry and ECHO parsers on saved answers, plant matching by program interest ID and
name, and the contract test that facilities.json loads in data_center_fleets.facilities_from_harvest and the harvest folder loads in
build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nj", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_nj"


def registry():
    rows = h.parse_registry(json.loads((FX / "registry.json").read_text()))
    rows.append({"pref": "99999", "site_id": 1, "name": "EXAMPLE DATA CENTER LLC", "address": "1 CAMPUS WAY", "city": "Vineland City", "zip": "08360",
                 "type": "Minor", "description": "", "naics": "518210", "sic": "7374", "lat": 39.4, "lon": -75.0})
    return rows


def test_parse_registry():
    rows = h.parse_registry(json.loads((FX / "registry.json").read_text()))
    by = {r["pref"]: r for r in rows}
    assert by["12200"]["name"] == "KEARNY GENERATING STATION" and by["12200"]["type"] == "Major" and by["12200"]["sic"] == "4911"
    assert by["12200"]["lat"] and by["12200"]["lon"]


def test_plant_of_uses_ids_then_name():
    by = {r["pref"]: r for r in registry()}
    assert h.plant_of(by["12200"]) == "L100000402215"
    assert h.plant_of(by["02488"]) == "L100000402212"
    assert h.plant_of(by["18068"]) == "L100000402217"
    assert h.plant_of(by["99999"]) == ""
    pump = next(r for r in registry() if "PUMPING" in r["name"])
    assert not h.is_power(pump) and h.plant_of(pump) == ""
    assert h.is_power(by["99999"])


def test_echo_parse():
    rows = h.parse_echo(json.loads((FX / "echo_page.json").read_text()))
    assert rows[0]["name"].startswith("PSE&G KEARNY") and rows[0]["ids"] == ["NJ0000003401712200"] and rows[0]["registry_id"] == "110006367528"
    assert h.echo_plant(rows[0]) == "L100000402215"


def test_run_and_contracts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    plants = [{"id": "L100000402215", "name": "PSEG Kearny generating station", "city": "Kearny", "county": "Hudson", "status": "operating", "owners": ""},
              {"id": "L100000402212", "name": "Bergen generating station", "city": "Ridgefield", "county": "Bergen", "status": "operating", "owners": ""}]
    echo = h.parse_echo(json.loads((FX / "echo_page.json").read_text()))
    hv = tmp_path / "batches" / "us-nj" / "harvest"
    out = tmp_path / "permits"
    index = h.run(registry(), echo, plants, out, hv, stamp="2026-12-09")
    assert index["plants"]["L100000402215"]["facilities"] == ["12200"]
    text = (out / "L100000402215.md").read_text()
    assert "program interest ID 12200" in text and "ECHO detailed facility report" in text
    assert "EXAMPLE DATA CENTER" in (out / "_unmatched.md").read_text()
    assert "No script can read" in (out / "_notices.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-nj"})
    assert sites is not None and any(s["name"].startswith("EXAMPLE DATA CENTER") for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
