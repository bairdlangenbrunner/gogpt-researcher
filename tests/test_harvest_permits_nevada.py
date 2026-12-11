"""Offline tests for scopes/us-nv/harvest_permits.py: the NDEP OnBase search parser, the Clark County Title V, authority to construct and
public participation parsers, the Northern Nevada Public Health notices, the NDEP notice list and ECHO, plant matching, and the contract test
that the facilities.json it writes loads in data_center_fleets and build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nv", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_nv"


def ndep(name):
    return h.group_ndep(h.parse_ndep(json.loads((FX / name).read_text())))


def test_ndep_search_rows_and_grouping():
    rows = h.parse_ndep(json.loads((FX / "ndep_search.json").read_text()))
    assert rows[0]["fid"] == "A0029" and rows[0]["permit"] == "AP49110194" and rows[0]["category"].startswith("PERMIT")
    assert rows[0]["token"] and h.ndep_doc_url(rows[0]["token"]).startswith("https://ndep-onbase.nv.gov/api/Document/")
    g = ndep("ndep_search.json")
    assert g[("A0029", "AP49110194")]["name"] == "TRACY GENERATING STATION" and g[("A0029", "AP49110194")]["docs"]
    assert h.parse_ndep(None) == []


def test_ndep_permit_number_sweep_lists_data_centers():
    g = ndep("ndep_sweep_7374.json")
    names = {v["name"] for v in g.values()}
    assert "AMAZON DATA CENTER - TRIC" in names and "NOVVA RENO LLC" in names
    assert all(h.is_power(v["name"], v["company"]) for v in g.values())
    assert h.plant_of("SOUTH VALLEY TECHNOLOGY PARK", "SV RNO PROPERTY OWNER 1, LLC", fid="A2745") == "L100001090335"
    assert h.plant_of("PERU RIDGE TECHNOLOGY PARK", "", fid="A2622") == "L100001090338"


def test_clark_county_parsers():
    tv = h.parse_title_v((FX / "clark_title_v.html").read_text())
    by = {t["id"]: t for t in tv}
    assert {"00007", "00533", "01584"} <= set(by)
    assert by["00533"]["links"][0]["url"].startswith("https://www.clarkcountynv.gov/") and by["00533"]["links"][0]["url"].endswith(".pdf")
    assert h.plant_of(by["01584"]["facility"], by["01584"]["company"], sid="01584") == "L100000401584"
    assert h.plant_of("CertainTeed Gypsum", "", sid="00004") == ""
    atos = h.parse_atos((FX / "clark_atos.html").read_text())
    assert atos and atos[0]["id"].isdigit() and atos[0]["issued"].count("/") == 2
    pi = h.parse_publicinput((FX / "clark_publicinput.html").read_text(), "https://esengage.clarkcountynv.gov/V7662")
    assert pi[0]["source_id"] == "18345" and pi[0]["source"].startswith("Green Valley") and pi[0]["url"].startswith("https://esengage.clarkcountynv.gov/")


def test_washoe_ndep_notices_and_echo():
    n = h.parse_nnph((FX / "nnph_outreach.html").read_text())
    assert n and n[0]["links"]["NPA"].endswith("_NPA.pdf") and n[0]["year"] == "2026"
    posts = h.parse_ndep_notices((FX / "ndep_posts.html").read_text())
    assert posts[0]["bapc"] and "A0583" in posts[0]["text"] and posts[0]["url"].startswith("https://ndep.nv.gov/posts/")
    assert not posts[1]["bapc"]
    echo = h.parse_echo(json.loads((FX / "echo.json").read_text()))
    assert echo[0]["source_id"].startswith("NV0000") and echo[0]["county"] == "Churchill" and h.parse_echo(None) == []


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    plants = [{"id": "L100000402275", "name": "Tracy power station", "city": "McCarran", "county": "Storey", "statuses": {"operating"}},
              {"id": "L100000401584", "name": "Silverhawk power station", "city": "Las Vegas", "county": "Clark", "statuses": {"operating"}}]
    tv = h.parse_title_v((FX / "clark_title_v.html").read_text())
    atos = h.parse_atos((FX / "clark_atos.html").read_text())
    posts = h.parse_ndep_notices((FX / "ndep_posts.html").read_text())
    echo = h.parse_echo(json.loads((FX / "echo.json").read_text()))
    by_plant = {"L100000402275": ndep("ndep_search.json")}
    by_plant["L100000402275"] = {k: v for k, v in by_plant["L100000402275"].items() if v["fid"] == "A0029"}

    def fake_docs(fac, folder, limit):
        return [{"name": "PERMIT: AP49110194", "url": h.ndep_doc_url("tok-" + fac["fid"]), "state": "read", "date": "",
                 "facts": {"sizes": ["two combustion turbines of 80 megawatts each"], "equipment": []}}]
    hv = tmp_path / "batches" / "us-nv" / "harvest"
    out = tmp_path / "permits"
    index = h.run(by_plant, ndep("ndep_sweep_7374.json"), tv, atos, [], posts, h.parse_nnph((FX / "nnph_outreach.html").read_text()), echo, plants, out, hv,
                  doc_limit=2, unmatched_docs=2, stamp="2026-12-09", fetch_docs=fake_docs, notice_state="read live")
    assert index["plants"]["L100000402275"]["ndep"] == ["A0029/AP49110194"] and index["plants"]["L100000401584"]["clark_title_v"] == ["01584"]
    assert "Tracy" in (out / "L100000402275.md").read_text() or "TRACY" in (out / "L100000402275.md").read_text()
    assert "AMAZON DATA CENTER - TRIC" in (out / "_unmatched.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-nv"})
    assert sites is not None and any("AMAZON" in s["name"].upper() for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
