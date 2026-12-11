"""Offline tests for scopes/us-al/harvest_psc.py: the Alabama PSC Public Access readers (RSS feed, search results, docket and document pages),
the key-title filter, the docket build with an injected session, the TVA readers imported from the Tennessee scope, and the contract test that
psc_dockets.json loads in build_state_brief.load_harvest. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-al", "harvest_psc")
tva = load_scope_module("us-tn", "tva_lib", alias="tva_lib_loaded_for_us_al")
FX = Path(__file__).parent / "fixtures" / "harvest_al"
FXT = Path(__file__).parent / "fixtures" / "harvest_tn"


def test_rss_and_address():
    items = h.parse_rss((FX / "psc_rss.xml").read_text())
    assert len(items) == 6 and items[-1]["tracking"] == "TR2538001" and items[-1]["date"] == "2024-10-30" and items[-1]["kind"] == "Filing"
    assert items[0]["doc_id"] and items[0]["url"].startswith(h.BASE)
    u = h.rss_url(company="ALABAMA POWER", after="1/1/2024")
    assert "arg4=ALABAMA%20POWER%25|String" in u and "arg6=1/1/2024" in u and "arg3=|DBNull" in u
    assert "arg3=32953|String" in h.rss_url(docket="32953")
    assert h.parse_rss("") == []


def test_key_titles():
    assert h.is_key_title("REQUEST APPROVAL OF A CERTIFICATE OF CONVENIENCE AND NECESSITY FOR THE ACQUISITION OF LINDSAY HILL")
    assert h.is_key_title("ESTABLISHING A GENERIC PROCEEDING FOR CONTRACTS WITH LARGE LOAD DATA CENTER CUSTOMERS")
    assert not h.is_key_title("ENERGY COST RECOVERY RATE AS OF DECEMBER 2023 FOR ALABAMA POWER COMPANY")
    assert not h.is_key_title("MOTION FOR EXTENSION OF TIME TO FILE REBUTTAL TESTIMONY")


def test_search_docket_and_document_pages():
    count, items = h.parse_search_results((FX / "psc_results.html").read_text())
    assert count == 140 and len(items) == 3 and items[0]["docket"] == "32953" and items[0]["docket_guid"] and items[0]["doc_id"]
    d = h.parse_docket_details((FX / "psc_docket_details.html").read_text())
    assert d["docket"] == "32953" and d["opened"] == "9/9/2019" and d["status"] == "Open" and "CERTIFICATE OF CONVENIENCE" in d["description"]
    doc = h.parse_document_details((FX / "psc_document_details.html").read_text())
    assert doc["received"] == "2019-10-02" and doc["files"][0]["url"].endswith("ViewFile.aspx?Id=1c1fbb45-fb61-4632-b932-3e8e71af35bb")


def test_tva_readers_load_from_the_tennessee_scope():
    items = tva.parse_nepa_list((FXT / "nepa_list.html").read_text(encoding="utf-8"))
    assert len(items) >= 10
    rev = tva.parse_nepa_detail((FXT / "nepa_new-caledonia-gas-plant.html").read_text(encoding="utf-8"), tva.NEPA_DETAIL + "new-caledonia-gas-plant")
    assert tva.review_state(rev) == ["MS"]
    rec = tva.docket_from_review(rev)
    assert {"docket", "title", "filings"} <= set(rec)


def test_build_dockets_and_contract(tmp_path, monkeypatch):
    import build_state_brief as b
    al = h.lib
    items = h.parse_rss((FX / "psc_rss.xml").read_text())[-1:]
    pages = {"PSCDocumentDetailsPage": (FX / "psc_document_details.html").read_text(), "DocketDetailsPage": (FX / "psc_docket_details.html").read_text(),
             "portal": (FX / "psc_results.html").read_text()}

    def http(method, url, data=None):
        return next(v for k, v in pages.items() if k in url)
    pac = h.Pac(http=http, pause=0)
    text = "Alabama Power will acquire the Lindsay Hill generating station, a 895 MW combined cycle plant in Autauga County, in service by 2025."
    monkeypatch.setattr(h, "pdf_text", lambda url, path, session=None: (text, "read"))
    cache = tmp_path / "cache"
    cache.mkdir()
    dockets = h.build_dockets(pac, items, cache, "1/1/2024", 10, 3, 50)
    assert dockets[0]["docket"] == "32953" and dockets[0]["status"] == "Open" and dockets[0]["filings"][0]["state"] == "read"
    (cache / "32953").mkdir(exist_ok=True)
    (cache / "32953" / dockets[0]["filings"][0]["file"]).write_text(text)
    plants = [{"id": "L100000401621", "name": "Tenaska Lindsay Hill generating station", "owners": "", "city": "", "county": "Autauga", "status": "operating"}]
    pats = al.plant_patterns(plants, al.PLANT_EXTRA)
    recs = [al.docket_record(d, cache) for d in dockets]
    hv = tmp_path / "hv"
    by_plant, unmatched = al.write_psc_outputs(hv, "Alabama PSC dockets", "1/1/2024", ["t"], recs, plants, pats, "2026-12-10", set(h.SEEDS), None, "")
    assert by_plant["L100000401621"] == ["32953"] or unmatched == ["32953"]
    saved = json.loads((hv / "psc_dockets.json").read_text())
    assert {"dockets", "by_plant", "unmatched_generation"} <= set(saved)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
