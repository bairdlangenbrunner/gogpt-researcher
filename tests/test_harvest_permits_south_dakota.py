"""Offline tests for scopes/us-sd/harvest_permits.py: the DANR registry, the Caspio notice feed and the ECHO parsers,
plant matching, and the contract test that the facilities.json it writes loads in data_center_fleets and build_state_brief.
Saved sample pages, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-sd", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_sd"


def registry():
    return h.parse_registry(json.loads((FX / "registry.json").read_text()))


def test_registry_rows():
    rows = registry()
    groton = [r for r in rows if r["afid"] == "SD0000004601300008"][0]
    assert groton["name"].startswith("Basin Electric Power Cooperative Groton")
    assert groton["county"] == "Brown" and groton["type"] == "Power Generation" and groton["category"] == "Title V"
    assert groton["lat"] and groton["lon"] < 0


def test_notice_feed_decodes_caspio_script():
    rows = h.parse_notices(h.decode_caspio((FX / "caspio_notices.js").read_text()))
    assert len(rows) == 2
    assert rows[0]["business"] == "Dakota Foundry" and rows[0]["location"] == "Webster"
    assert rows[0]["deadline"] == "2026-12-20"
    assert [x["label"] for x in rows[0]["links"]] == ["Public Notice", "Draft Permit", "Application Review"]
    assert rows[0]["links"][0]["url"].startswith("https://danr.sd.gov/")
    assert h.parse_notices("") == []


def test_echo_rows():
    rows = h.parse_echo(json.loads((FX / "echo_page.json").read_text()))
    assert len(rows) == 5 and rows[0]["afids"][0].startswith("SD00000046")
    assert h.parse_echo(None) == []


def test_matching_and_power_filter():
    rows = {r["afid"]: r for r in registry()}
    assert h.plant_of("x", "SD0000004601300008", rows["SD0000004601300008"]) == "L100000401739"
    # a grain elevator in the same town as a plant never matches the plant
    assert h.plant_of(rows["SD0000004601301077"]["name"], "SD0000004601301077", rows["SD0000004601301077"]) == ""
    assert h.is_power(rows["SD0000004609999999"]) and not h.is_power(rows["SD0000004601301077"])
    # a plant with no facility ID yet (Toronto) matches a power-like registry row by name once DANR lists one
    assert h.plant_of("MRES Toronto Power Plant", "", rows["SD0000004609999999"]) == "L100001025778"
    assert h.plant_of("Toronto Grain", "", rows["SD0000004601301077"]) == ""


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    plants = [{"id": "L100000401739", "name": "Groton generating station", "city": "Groton", "county": "Brown", "statuses": {"operating"}},
              {"id": "L100001025778", "name": "MRES Toronto Power Plant", "city": "Toronto", "county": "Deuel", "statuses": {"pre-construction"}}]
    notices = h.parse_notices(h.decode_caspio((FX / "caspio_notices.js").read_text()))
    echo = h.parse_echo(json.loads((FX / "echo_page.json").read_text()))

    def fake_docs(afid, folder):
        return [{"name": "permits", "url": f"https://apps.sd.gov/NR34AirQuality/ExportPDFs.ashx?AirFacilityID={afid}", "state": "read",
                 "facts": {"sizes": ["two combustion turbines of 787 million Btu per hour"], "equipment": []}}]
    hv = tmp_path / "batches" / "us-sd" / "harvest"
    out = tmp_path / "permits"
    index = h.run(registry(), notices, echo, plants, out, hv, docs_per=True, unmatched_docs=2, stamp="2026-12-08", fetch_docs=fake_docs)
    assert index["plants"]["L100000401739"]["facilities"] == ["SD0000004601300008"]
    assert (out / "L100000401739.md").read_text().count("Registry:") == 1
    assert "Example Data Center Campus" in (out / "_unmatched.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    # data_center_fleets reads it
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-sd"})
    assert sites is not None and any(s["name"].startswith("Example Data Center") for s in sites)
    # build_state_brief reads the harvest folder (a docket-free folder needs queues.json to exist)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
