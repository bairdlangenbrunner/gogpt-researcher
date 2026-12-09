"""Offline tests for scopes/us-mn/harvest_permits.py: the MPCA What's in My Neighborhood parsers, the public notice list and page,
the Environmental Quality Board rows, plant matching, and the contract test that the facilities.json it writes loads in
data_center_fleets and build_state_brief. Saved sample answers, no network and no Chrome."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-mn", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_mn"


def js(n):
    return json.loads((FX / n).read_text())


def test_sites_and_null_strings():
    rows = h.parse_sites(js("wimn_sites_black_dog.json"))
    assert len(rows) == 19
    r = [x for x in rows if x["site_id"] == "146921"][0]
    assert r["owner"] == "" and r["city"] == "Burnsville" and r["county"] == "Dakota"
    assert any(h.matches("L100000103997", s) for s in rows)


def test_activities_actions_documents():
    air, other = h.parse_activities(js("wimn_activities_2351.json"))
    assert air["permit_id"] == "03700003" and air["sic"] == "4911"
    assert other
    acts = h.parse_actions(js("wimn_permit_actions_2351.json"))
    assert acts and acts == sorted(acts, key=lambda a: a["date"], reverse=True)
    docs = h.parse_documents(js("wimn_documents_2351.json"))
    assert docs and all(d["id"] for d in docs)
    pick = h.air_permit_docs(docs, 2)
    assert len(pick) <= 2 and all(d["date"] >= "1998" for d in pick)
    assert h.permit_number("03700003-103-AQPERMIT.PDF") == "03700003-103"
    assert h.doc_url("5").endswith("documentId=5")


def test_notice_list_and_page():
    items = h.parse_notice_list((FX / "notices_list.html").read_text())
    air = [i for i in items if i["air"]]
    assert len(air) >= 20 and all(i["url"].startswith("https://comment.pca.state.mn.us/") for i in air)
    assert "terms" not in [i["slug"] for i in items]
    page = h.parse_notice_page((FX / "notice_page_mankato.html").read_text())
    assert len(page["docs"]) == 3 and page["docs"][0]["url"].startswith("https://comment.pca.state.mn.us/")
    assert page["what"]


def test_eqb_rows():
    rows = h.parse_eqb(js("eqb_search_data_center.json"))
    assert rows and rows[0]["title"] and rows[0]["url"].startswith("https://webapp.pca.state.mn.us/eqb-search/project-detail/")


def test_equipment_facts():
    text = "The facility has a 200 MW combustion turbine and a 2500 kW diesel fired emergency generator.\nPart 70 Reissuance, effective date: May 1, 2020."
    f = h.doc_facts(text)
    assert f["equipment_sizes"] and f["permit_type_and_dates"]


def test_run_and_contract(tmp_path, monkeypatch):
    sites = js("wimn_sites_black_dog.json")
    dc = {"data": [{"siteId": "999001", "siteName": "Example Data Center Campus", "ownerName": "Example Cloud LLC", "cityName": "FARMINGTON",
                    "countyName": "Dakota", "addressLine1": "1 Main St", "addressLine2": "null", "industrialClassification": "Data Processing, Web Hosting",
                    "activeSite": "Y", "lat": "44.6", "long": "-93.1"}]}
    acts = js("wimn_activities_2351.json")
    perm = js("wimn_permit_actions_2351.json")
    docs = js("wimn_documents_2351.json")
    notices = (FX / "notices_list.html").read_text()

    def responder(url):
        if "/wimn/sites/activities" in url:
            if "999001" in url:
                return {"data": [{"activityTypeCode": "AQ", "activityId": "05300777", "primarySicCode": "7374", "primarySicName": "Data Processing", "active": "Y",
                                  "activityName": "Example"}]}
            return acts
        if "sites/permit-actions" in url:
            return perm
        if "sites/documents" in url:
            return docs if "999001" not in url else {"data": []}
        if "/wimn/sites?" in url:
            return dc if ("cityName=Farmington" in url) else sites if "black+dog" in url else {"data": []}
        if url.endswith("/projects"):
            return notices
        if "eqb-submittal" in url:
            return js("eqb_search_data_center.json") if "data+center" in url else []
        if "echodata" in url:
            return {"Results": {"Facilities": []}}
        return None

    net = h.Net(responder=responder)
    plants = [{"id": "L100000103997", "name": "Black Dog Generating Station", "city": "Burnsville", "county": "Dakota", "statuses": {"operating"}}]

    class A:
        no_docs, docs, max_unmatched = True, 1, 10
        no_statewide = False
    out = tmp_path / "permits"
    out.mkdir()
    hv = tmp_path / "batches" / "us-mn" / "harvest"
    hv.mkdir(parents=True)
    monkeypatch.setattr(h, "OWNER_TERMS", [])
    monkeypatch.setattr(h, "DC_TERMS", [])
    monkeypatch.setattr(h, "CITIES", ["Farmington"])
    index = h.run(net, plants, A, out, hv, "2026-12-09")
    assert index["plants"]["L100000103997"]["sites"]
    assert "Example Data Center Campus" in (out / "_unmatched.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    import build_state_brief as b
    import data_center_fleets as d
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    sites_out = d.facilities_from_harvest({"tag": "us-mn"})
    assert sites_out and any(s["name"].startswith("Example Data Center") for s in sites_out)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
