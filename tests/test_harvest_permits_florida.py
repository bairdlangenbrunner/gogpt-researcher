"""Offline tests for scopes/us-fl/harvest_permits.py: the APDS county list and facility parser, the draft and proposed stage, plant matching, the
equipment lines of a permit text, and the contract test that facilities.json loads in data_center_fleets and build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-fl", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_fl"
PAGE = (FX / "apds_sample.html").read_text()
PLANTS = [{"id": "L100000402027", "name": "Greenland energy center", "owners": "", "city": "Jacksonville", "county": "Duval", "status": "operating"},
          {"id": "L100000402028", "name": "J D Kennedy power station", "owners": "", "city": "Jacksonville", "county": "Duval", "status": "operating"}]


def test_county_options():
    form = "<select><option value='0'>All Counties</option><option value='1'>Alachua</option><option value='16'>Duval</option></select>"
    form = form.replace("<option value='0'>All Counties</option>", "<option value='0'>All Counties</option>")
    assert h.parse_counties(form) == {"Alachua": "1", "Duval": "16"}


def test_facility_blocks_and_versions():
    facs = h.parse_facilities(PAGE)
    assert [f["id"] for f in facs] == ["0310047", "0310561", "0950128"]
    k = facs[0]
    assert k["site"] == "KENNEDY GENERATING STATION" and k["county"] == "DUVAL" and k["sic"] == "49" and k["title_v"] == "Yes"
    pr = k["projects"][0]
    assert pr["number"].endswith("-AV") and pr["type"] == "AV"
    v, stage = h.newest(pr)
    assert stage == "final" and h.when(v) >= "2022-01-01" and v["zip"].startswith("https://arm-permit2k.dep.state.fl.us/adh/prod/pdf_permit_zip_files/")
    assert h.parse_facilities("<html></html>") == [] and h.us_date("06/15/2022") == "2022-06-15" and h.us_date("") == ""
    assert facs[2]["sic"] == "73"


def test_draft_only_project_is_an_application():
    proj = {"number": "0310561-014-AC", "name": "NEW UNIT", "type": "AC",
            "versions": [{"activity": "", "issued": "", "posted": "11/02/2026", "status": "Draft", "zip": "https://arm-permit2k.dep.state.fl.us/x.D_pdf.zip"}]}
    v, stage = h.newest(proj)
    assert stage == "draft" and h.when(v) == "2026-11-02"
    f = {"id": "0310561", "site": "X", "owner": "Y", "city": "JAX", "county": "DUVAL", "sic": "49", "title_v": "Yes", "projects": [proj]}
    c = h.contract_facility(f, [])
    assert c["applications"] == [{"number": "0310561-014-AC", "type": "AC", "received": "2026-11-02"}]


def test_equipment_lines_from_a_permit():
    text = ("The project consists of the construction of two new simple cycle combustion turbines. Each unit is a General Electric 7FA rated at 1,850 MMBtu per hour.\n"
            "The facility is located in Jacksonville, Duval County. Four emergency generators of 2,000 kW each will be installed.")
    f = h.facts_of(text)
    assert f["project"] and f["counts"] and f["sizes"] and f["maker_model"] and f["location"]


def test_matching_and_power_filter():
    pats = h.lib.plant_patterns(PLANTS, h.lib.PLANT_EXTRA)
    facs = {f["id"]: f for f in h.parse_facilities(PAGE)}
    assert [p["id"] for p, _ in h.facility_matches(PLANTS, pats, facs["0310561"])] == ["L100000402027"]
    assert [p["id"] for p, _ in h.facility_matches(PLANTS, pats, facs["0310047"])] == ["L100000402028"]
    assert h.facility_matches(PLANTS, pats, facs["0950128"]) == []
    assert h.is_power(facs["0950128"]) and not h.is_power({"site": "Trail Ridge Landfill", "owner": "X", "sic": "49"})


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    facs = {f["id"]: f for f in h.parse_facilities(PAGE)}
    text = "The project is the construction of twelve emergency generators of 2,500 kW each. Located in Orlando, Orange County."

    def fake_fetch(url, path):
        path.write_bytes(b"not a zip")
        return True
    monkeypatch.setattr(h, "zip_to_text", lambda p, folder: [("permit.pdf", text)])
    hv = tmp_path / "batches" / "us-fl" / "harvest"
    out = tmp_path / "permits"
    index = h.run(PLANTS, facs, out, hv, "2000-01-01", "2026-12-10", fetch=fake_fetch)
    assert index["plants"]["L100000402027"]["facilities"] == ["0310561"] and "0950128" in index["unmatched"]
    assert "0310561" in (out / "L100000402027.md").read_text() and "CORESITE" in (out / "_unmatched.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    cs = next(f for f in fac["unmatched"] if f["name"].startswith("CORESITE"))
    assert cs["codes"] == ["73", "7374"] and cs["county"] == "Orange" and cs["docs"][0]["url"].startswith("https://arm-permit2k.dep.state.fl.us/")
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-fl"})
    assert sites is not None and any(s["name"].startswith("CORESITE") and s["permits"] for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
