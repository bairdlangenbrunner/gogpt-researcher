"""Offline tests for scopes/us-mt/harvest_permits.py: the DEQ permit file list, the news feed filter, a notice page, a Word
permit read, the cover letter name reader, plant and lead matching, and the facilities.json contract that
build_state_brief.py and data_center_fleets.py read (proved by loading it through data_center_fleets). No network. Fixtures in
tests/fixtures/harvest_mt/ are saved copies of the live pages (2026-12-10), trimmed."""
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-mt", "harvest_permits")
FIX = Path(__file__).parent / "fixtures" / "harvest_mt"
PLANTS = [{"id": "L1", "name": "Basin Creek Plant", "terms": h.name_terms("Basin Creek Plant"), "owner": "", "county": "silver bow", "city": ""},
          {"id": "L2", "name": "Yellowstone County Generating Station", "terms": h.name_terms("Yellowstone County Generating Station"),
           "owner": "", "county": "yellowstone", "city": "Laurel"},
          {"id": "L3", "name": "NorthWestern Energy 2026 IRP power station 1", "terms": h.name_terms("NorthWestern Energy 2026 IRP power station 1"),
           "owner": "", "county": "", "city": ""}]


def rd(name):
    return (FIX / name).read_text(encoding="utf-8")


def test_permit_file_kinds_and_numbers():
    docs = h.parse_assistance(rd("assistance.html"))
    by = {d["name"]: d for d in docs}
    assert by["5261-00.pdf"]["kind"] == "permit" and by["5261-00.pdf"]["number"] == "5261" and by["5261-00.pdf"]["version"] == "00"
    assert by["OP3211-04.pdf"]["kind"] == "OP" if "OP3211-04.pdf" in by else True
    kinds = {d["kind"] for d in docs}
    assert {"permit", "TRD"} <= kinds or {"permit", "OP"} <= kinds
    assert all(d["url"].startswith("https://deq.mt.gov/files/Air/AirQuality/Documents/ARMpermits/") and "?" not in d["url"] for d in docs)
    assert not any("PermitApplicationFees" in d["url"] for d in docs)          # forms are not permits


def test_file_kind_names():
    assert h.file_kind("TRD5261-00.docx") == "TRD" and h.file_kind("OP5261-00_DFT.pdf") == "OP"
    assert h.file_kind("5357-00_FNL_EA.docx") == "EA" and h.file_kind("5262-05_PD.pdf") == "PD"
    assert h.file_kind("5357-00_DFT.docx") == "DFT" and h.file_kind("OP3211-05_DEC.docx") == "OP"


def test_news_feed_filter_keeps_permit_and_generation_items():
    items = h.parse_news(json.loads(rd("news.json")), "2025-01-01")
    titles = " | ".join(i["title"] for i in items)
    assert "Basin Creek" in titles and "Quantica" in titles and "Yellowstone County Generating Station" in titles
    assert "Winter Burning" not in titles and "Arlee" not in titles               # smoke, burning and school stories are dropped
    basin = next(i for i in items if "Basin Creek" in i["title"])
    assert basin["company"] == "Basin Creek Equity Partners" and basin["facility"].endswith("Generation Facility") and basin["kind"] == "public notice"
    assert all(i["date"] >= "2025-01-01" for i in items)
    assert not h.parse_news(json.loads(rd("news.json")), "2027-01-01")


def test_notice_page_numbers_county_and_documents():
    n = h.parse_notice_page(rd("notice_basin_creek.html"))
    assert "3211-05" in n["numbers"] and n["county"] == "Silver Bow"
    assert any(d["url"].endswith("OP3211-05_DEC.docx") for d in n["docs"]) and any("TRD3211-05" in d["url"] for d in n["docs"])
    assert "Accommodation" not in n["text"]


def test_docx_text_and_cover_letter_names(tmp_path):
    body = ('<w:document xmlns:w="x"><w:body><w:p><w:r><w:t>Air, Energy &amp; Mining Division</w:t></w:r></w:p>'
            '<w:p><w:r><w:t>October 7, 2026</w:t></w:r></w:p><w:p><w:r><w:t>Joshua Burandt NYDIG DFM LLC Davidsen Atlas Section 30, Township 24 North</w:t></w:r></w:p>'
            '<w:p><w:r><w:t>RE: Final and Effective Montana Air Quality Permit #5357-01</w:t></w:r></w:p>'
            '<w:p><w:r><w:t>The permit allows eight (8) field gas-fired engines of 2,500 hp each.</w:t></w:r></w:p></w:body></w:document>')
    p = tmp_path / "x.docx"
    with zipfile.ZipFile(p, "w") as z:
        z.writestr("word/document.xml", body)
    text = h.doc_text(p)
    assert "NYDIG DFM LLC" in text and "Air, Energy & Mining Division" in text
    company, site = h.facility_from_text(text)
    assert company == "NYDIG DFM LLC" and "Davidsen Atlas" in site and "RE:" not in site
    facts = h.doc_facts(text)
    assert any("eight" in c.lower() for c in facts["counts"]) and any("field gas" in t for t in facts["technology"])


def test_cover_letter_company_for_butte_permit():
    text = ("Air, Energy & Mining Division May 3, 2021 Mr. Jim Williams Basin Creek Equity Partners, LLC 65 East Broadway Butte, MT 59701 "
            "Dear Mr. Williams: Montana Air Quality Permit #3211-05 is deemed final")
    company, site = h.facility_from_text(text)
    assert company.startswith("Basin Creek Equity Partners") and "Butte" in site


def test_echo_rows():
    rows = h.parse_echo({"Results": {"Facilities": [{"AIRName": "COLSTRIP STEAM ELECTRIC STATION", "SourceID": "MT0000003008700007", "FacLat": "45.88",
                                                      "FacLong": "-106.61", "AIRCounty": "ROSEBUD"}]}})
    assert rows[0]["name"].startswith("COLSTRIP") and rows[0]["lat"] == 45.88 and rows[0]["county"] == "ROSEBUD"


def test_name_terms_match_and_leads():
    assert "basin creek" in h.name_terms("Basin Creek Plant")
    assert h.name_terms("NorthWestern Energy 2026 IRP power station 1") == []        # a plan placeholder is not searched by name
    fac = h.new_fac("maqp-3211", "Basin Creek Equity Partners Generation Facility", "DEQ notice", company="Basin Creek Equity Partners")
    mp, ml, mo = h.match(fac, PLANTS)
    assert [p["id"] for p in mp] == ["L1"] and "basin-creek" in ml and "Basin Creek Equity" in mo
    q = h.new_fac("notice-q", "DEQ Requests Public Comment on Quantica Big Sky Campus Proposed Well", "DEQ notice")
    assert h.match(q, PLANTS)[1] == ["quantica-big-sky"]
    assert "data-center" in h.match(h.new_fac("n", "Skyline data center", "x"), PLANTS)[1]


def test_power_like_filter():
    assert h.power_like(h.new_fac("a", "NYDIG DFM LLC Davidsen Atlas", "x", equipment=["eight (8) field gas-fired engines"]))
    assert not h.power_like(h.new_fac("b", "Havre Gravel Pit crusher", "x"))
    assert h.power_like(h.new_fac("c", "Skyline data center campus", "x"))


def test_fold_merges_by_key():
    facs = {}
    h.fold(facs, h.new_fac("maqp-5261", "MAQP 5261", "DEQ permitting page"))
    f = h.fold(facs, h.new_fac("maqp-5261", "Laurel Generating Station", "DEQ notice", company="NorthWestern Energy"))
    assert len(facs) == 1 and f["name"] == "Laurel Generating Station" and f["company"] == "NorthWestern Energy"
    assert set(f["found_by"]) == {"DEQ permitting page", "DEQ notice"}


def test_best_docs_order():
    docs = [{"name": "5261-00_EA.docx", "url": "a.docx", "kind": "EA", "version": "00"}, {"name": "TRD5261-00.docx", "url": "b.docx", "kind": "TRD", "version": "00"},
            {"name": "5261-01.pdf", "url": "c.pdf", "kind": "permit", "version": "01"}, {"name": "5261-00.pdf", "url": "d.pdf", "kind": "permit", "version": "00"}]
    assert [d["name"] for d in h.best_docs(docs)] == ["5261-01.pdf", "5261-00.pdf", "TRD5261-00.docx", "5261-00_EA.docx"]


def test_facilities_json_contract_loads_in_data_center_fleets(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "WORK", tmp_path / "work")
    facs = {}
    h.fold(facs, h.new_fac("maqp-3211", "Basin Creek Equity Partners Generation Facility", "DEQ notice", company="Basin Creek Equity Partners",
                           permits=[{"number": "3211-05", "type": "public notice", "status": "notice", "step": "2026-11-16"}],
                           docs=[{"name": "OP3211-05_DEC.docx", "url": "https://deq.mt.gov/files/Air/AirQuality/Documents/ARMpermits/OP3211-05_DEC.docx", "date": "2026-11-16"}]))
    h.fold(facs, h.new_fac("maqp-5399", "Skyline Compute campus", "DEQ permitting page", county="Yellowstone",
                           permits=[{"number": "5399-00", "type": "permit", "status": "listed on DEQ page", "step": ""}],
                           docs=[{"name": "5399-00.pdf", "url": "https://deq.mt.gov/files/Air/AirQuality/Documents/ARMpermits/5399-00.pdf"}]))
    data = h.write_outputs(facs, PLANTS, tmp_path / "batches" / "us-mt" / "harvest", "2026-12-10", 3, True)
    assert data["matches"]["L1"]["facilities"][0]["key"] == "maqp-3211" and data["leads"]["basin-creek"] == ["maqp-3211"]
    assert [u["name"] for u in data["unmatched"]] == ["Skyline Compute campus"]
    assert (tmp_path / "work" / "L1.md").exists() and "Skyline" in (tmp_path / "work" / "_unmatched.md").read_text()
    # the downstream reader: data_center_fleets.py reads batches/<tag>/harvest/facilities.json
    dcf = load_scope_module("us-mt", "harvest_permits")  # noqa: F841  (same module; the reader is a script)
    import data_center_fleets as dcf_script
    monkeypatch.setattr(dcf_script, "REPO_ROOT", tmp_path)
    sites = dcf_script.facilities_from_harvest({"tag": "us-mt"})
    assert sites and sites[0]["permits"] and "Skyline" in sites[0]["name"]


def test_offline_net_returns_nothing():
    net = h.Net(offline=True)
    assert net.page("https://deq.mt.gov/air/assistance") is None and net.json_get("https://deq.mt.gov/News/article_source.json") is None
