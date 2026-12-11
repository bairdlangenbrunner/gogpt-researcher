"""Offline tests for scopes/us-tx/harvest_permits.py: the Central Registry open data rows, the TCEQ pending lists, Records Online result links,
plant matching, and the contract test that the facilities.json it writes loads in data_center_fleets and build_state_brief. Saved real answers,
no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-tx", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_tx"


def test_registry_rows():
    rows = h.parse_registry(json.loads((FX / "registry_cedar_bayou.json").read_text()), "Coastal and East Texas")
    assert rows and all(r["rn"].startswith("RN") for r in rows)
    assert {r["program"] for r in rows} <= {"AIRNSR", "AIROP"}
    f = h.registry_fac(rows[0])
    assert f["rn"] == rows[0]["rn"] and f["permits"] and "crpub" in f["links"][0]["url"]
    assert "customer affiliated" in f["permits"][0]["step"] or "not shown" in f["permits"][0]["step"]


def test_pending_lists():
    rows = h.parse_pending((FX / "pending_datatable.html").read_text())
    air = [r for r in rows if h.PENDING_TYPE.search(r["kind"])]
    assert len(air) == 5 and all(r["numbers"] for r in air)
    sweeny = [r for r in rows if "Sweeny" in r["place"]]
    assert sweeny and sweeny[0]["county"] == "Brazoria" and "PSDTX1566" in sweeny[0]["numbers"]
    tv = h.parse_pending((FX / "titlev_pending.html").read_text())
    assert tv and tv[0]["list"] == "titlev" and any(r["applicant"] == "Acme Brick Company" for r in tv)


def test_records_results_and_urls():
    page = ('<table><tr><td><a href="/cs/idcplg?IdcService=TCEQ_EXTERNAL_SEARCH_GET_FILE&Rendition=Web&dID=10261261">Registration to use a standard permit</a></td>'
            '<td>RN110744737</td><td>03/11/2025</td></tr><tr><td><a href="/cs/idcplg?x=1&dID=10261261">again</a></td></tr></table>')
    docs = h.parse_records_results(page)
    assert len(docs) == 1 and docs[0]["date"] == "2025-03-11" and docs[0]["url"].endswith("dID=10261261")
    assert "RN100825371" in h.records_search_url("RN100825371") or "RN100825371" in h.records_search_url("RN100825371").replace("%3C", "<")


def test_names_and_matching():
    assert h.name_terms("Cedar Bayou power station") == ["cedar bayou power station", "cedar bayou"]
    assert h.name_terms("Georgia Power IRP CC power station 4") == []
    assert h.title_county("AndersonCounty") == "Anderson" and h.title_county("Hays County") == "Hays" and h.title_county("nan") == ""
    plants = [{"id": "L1", "name": "Cedar Bayou power station", "terms": h.name_terms("Cedar Bayou power station"), "county": "chambers"}]
    f = h.new_fac("rn-1", "CEDAR BAYOU ELECTRIC GENERATING STATION", "test", county="Chambers", company="NRG Texas Power LLC")
    mp, ml, mo = h.match(f, plants)
    assert mp and "NRG" in mo
    assert "county" in h.how_match(f, plants[0]) and "name only" not in h.how_match(f, plants[0])
    assert h.power_like(f) and not h.power_like(h.new_fac("x", "HEB 00770 EGUS Walmart Supercenter", "t"))
    lead = h.new_fac("rn-2", "Stargate Abilene campus", "t")
    assert "stargate-abilene" in h.match(lead, plants)[1]


def test_run_and_contract(tmp_path, monkeypatch):
    reg = json.loads((FX / "registry_cedar_bayou.json").read_text())
    pending = (FX / "pending_datatable.html").read_text()

    def responder(kind, url, params):
        if kind == "json" and "data.texas.gov" in url:
            return reg if url.endswith("tzyg-j7q4.json") and params["$offset"] == 0 else []
        if kind == "json" and "echodata" in url:
            return {"Results": {"Facilities": []}}
        if kind == "page" and "permit-datatables" in url:
            return pending
        if kind == "page":
            return None
        return None

    net = h.Net(responder=responder)
    plants = [{"id": "L100000402144", "name": "Cedar Bayou power station", "terms": h.name_terms("Cedar Bayou power station"), "owner": "NRG", "county": "chambers",
               "city": "Baytown", "statuses": ["operating"]}]

    class A:
        since = "2024-01-01"
        no_docs, dry_run, limit = True, False, 0
    work = tmp_path / "permits"
    hv = tmp_path / "batches" / "us-tx" / "harvest"
    data = h.run(net, plants, A, work, hv, "2026-12-10")
    assert data["matches"]["L100000402144"]
    assert (work / "L100000402144.md").read_text().count("RN") >= 1
    assert "RN" in (work / "_rn_table.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"])
    # a data center site that matches no plant lands in unmatched and loads in data_center_fleets
    fac["unmatched"].append({"name": "Example Cloud Data Center", "codes": ["NAICS 518210"], "city": "Abilene", "county": "Taylor",
                             "permits": [{"number": "199999", "type": "x", "status": "pending", "step": ""}], "docs": [], "applications": []})
    (hv / "facilities.json").write_text(json.dumps(fac))
    import build_state_brief as b
    import data_center_fleets as d
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    sites = d.facilities_from_harvest({"tag": "us-tx"})
    assert sites and any(s["name"].startswith("Example Cloud Data Center") for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(hv)
    assert isinstance(tasks, dict)
