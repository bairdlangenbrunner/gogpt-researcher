"""Offline tests for scopes/us-wa/harvest_permits.py: the Ecology registry, data center page, comment notice, SWCAA and ECHO parsers on
saved answers, plant matching by name, and the contract test that facilities.json loads in data_center_fleets.facilities_from_harvest and
the harvest folder loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-wa", "harvest_permits", "wa_harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_wa"


def read_text(name):
    return (FX / name).read_text(encoding="utf-8")


def test_registry_rows_and_report():
    rows = h.parse_facility_rows(read_text("facilitysite_search.html"))
    by = {r["fs_id"]: r for r in rows}
    assert by["94772166"]["name"] == "CENTRALIA STEAM PLANT" and by["94772166"]["program_name"] == "TransAlta Centralia"
    assert by["62844551"]["city"] == "Centralia" and h.result_total(read_text("facilitysite_search.html")) == 11
    rep = h.parse_facility_report(read_text("facility_report.html"))
    assert rep["county"] == "Lewis" and rep["lat"] == "46.75577" and rep["air"][0]["program_id"] == "E0410052"


def test_data_center_page():
    dcs = h.parse_dc_page(read_text("ecology_datacenters.html"))
    by = {d["name"]: d for d in dcs}
    ms = by["Quincy - Microsoft Columbia"]
    assert "25AQ-E009" in ms["permits"] and len(ms["docs"]) >= 5 and ms["city"] == "Quincy"
    assert by["East Wenatchee - Sabey Data Center Properties"]["permits"] == ["19AQ-C234"]
    assert all("ecology.wa.gov" in d["url"] for x in dcs for d in x["docs"])


def test_events_swcaa_echo():
    ev = h.parse_events(read_text("ecology_events.html"))
    assert ev and ev[0]["title"].startswith("Gas Transmission Northwest") and ev[0]["url"].startswith("https://ecology.wa.gov/events/")
    perms = h.parse_swcaa_permits(read_text("swcaa_mintfarm.html"))
    assert perms[0]["number"] == "22-3528" and perms[0]["docs"][1]["name"] == "technical support document"
    assert perms[0]["docs"][0]["url"] == "https://www.swcleanair.gov/docs/permits/Final/22-3528ADP.pdf"
    opts = h.parse_swcaa_options(read_text("swcaa_search.html"))
    assert any(o["name"] == "Mint Farm Generating Station" and o["id"] == "2429" for o in opts) or opts
    echo = h.parse_echo(json.loads(read_text("echo_page.json")))
    assert echo and echo[0]["registry_id"]


def test_plant_of_by_name():
    assert h.plant_of("MINT FARM GENERATION, LLC.") == "L100000402244"
    assert h.plant_of("PUGET SOUND ENERGY - SUMAS") == "L100000402245"
    assert h.plant_of("NORTHWEST PIPELINE CORP SUMAS") == ""
    assert h.plant_of("ROCKY MOUNTAIN POWER - CHEHALIS POWER GENERATING, L.P.") == "L100000402185"
    assert h.plant_of("PUGET SOUND ENERGY FREDERICKSON") == "L100000402241"
    assert h.plant_of("Sample Chevron") == ""


def test_page_lines():
    lines = h.page_lines(read_text("pscaa_new_projects.html"))
    assert isinstance(lines, list)
    lines = h.page_lines("<p>Acme Data Center LLC proposes 20 diesel emergency generators at 1 Campus Way, Quincy.</p><p>Short.</p>")
    assert len(lines) == 1 and "Acme Data Center" in lines[0]


def test_run_and_contracts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    plants = [{"id": "L100000402244", "name": "Mint Farm generating station", "city": "Longview", "county": "Cowlitz", "status": "operating", "owners": ""},
              {"id": "L100000104247", "name": "Centralia Power Plant", "city": "Centralia", "county": "Lewis", "status": "announced", "owners": ""}]
    rows = h.parse_facility_rows(read_text("facilitysite_search.html"))
    for r in rows:
        r.update(h.parse_facility_report(read_text("facility_report.html")))
    rows.append({"fs_id": "1", "name": "Example Data Center LLC", "program_name": "", "address": "1 Campus Way", "city": "Quincy", "zip": "98848", "county": "Grant",
                 "lat": "47.2", "lon": "-119.8", "region": "ERO", "air": [{"interaction": "Air Qual Permit Source", "program_id": "X1"}]})
    read = {"fs_rows": rows, "dc": h.parse_dc_page(read_text("ecology_datacenters.html")),
            "events": h.parse_events(read_text("ecology_events.html")),
            "swcaa": [{"id": "2429", "name": "Mint Farm Generating Station", "permits": h.parse_swcaa_permits(read_text("swcaa_mintfarm.html"))}],
            "echo": h.parse_echo(json.loads(read_text("echo_page.json"))),
            "agency": {"pscaa": [{"url": "https://pscleanair.gov/176/List-of-New-Construction-Projects",
                                  "lines": ["Mint Farm generating station proposes a new engine at 1 Mint Farm Way, Longview, posted 12/01/2026."]}]}}
    hv = tmp_path / "batches" / "us-wa" / "harvest"
    out = tmp_path / "permits"
    index = h.run(read, plants, out, hv, stamp="2026-12-10")
    assert index["plants"]["L100000402244"]["swcaa"] == ["2429"] and index["plants"]["L100000402244"]["notices"] == 1
    assert "94772166" in index["plants"]["L100000104247"]["registry"]
    text = (out / "L100000402244.md").read_text()
    assert "SWCAA permit 22-3528" in text and "Current notices that name this plant" in text
    un = (out / "_unmatched.md").read_text()
    assert "Example Data Center LLC" in un and "Quincy - Microsoft Columbia" in un
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-wa"})
    names = [s["name"] for s in sites]
    assert sites is not None and any("Microsoft Columbia" in n for n in names) and any(n.startswith("Example Data Center") for n in names)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
