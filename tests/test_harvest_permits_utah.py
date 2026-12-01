"""Offline tests for scopes/us-ut/harvest_permits.py: the DAQ register recipe (hidden fields, dated tab, JSON rows),
site ID and DocViewer link parsing, name matching that keeps hospitals out, the engine facts in an approval order, and
the facilities.json contract that build_state_brief.py --harvest and data_center_fleets.py read. No network.
Fixtures in tests/fixtures/harvest_ut/ are trimmed copies of the register's answers (2026-12-01) and two pages of the
Joule Site 1 approval order."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ut", "harvest_permits")
FIX = Path(__file__).parent / "fixtures" / "harvest_ut"
TABS = {t: h.parse_report((FIX / f"{t}.json").read_text()) for t, _ in h.TABS if (FIX / f"{t}.json").exists()}
FACS = h.build_facilities(TABS)
PLANTS = [
    {"id": "L1", "name": "Joule Capital power station", "county": "Millard", "statuses": ["pre-construction"], "name_words": h.words("Joule Capital power station"), "owners": ["JOULE Capital Partners LLC"], "city": "Delta"},
    {"id": "L2", "name": "Gadsby power station", "county": "Salt Lake", "statuses": ["operating"], "name_words": h.words("Gadsby power station"), "owners": ["PacifiCorp"], "city": ""},
    {"id": "L3", "name": "Intermountain power station", "county": "Millard", "statuses": ["operating"], "name_words": h.words("Intermountain power station"), "owners": [], "city": ""},
]


def test_hidden_fields_unescape_the_quoted_date():
    page = (FIX / "AOsIssuedAll.html").read_text(encoding="utf-8", errors="replace")
    assert h.hidden(page, "reportType") == "aosissued"
    assert h.hidden(page, "startDate") == '"07/01/1900"'
    assert len(h.hidden(page, "_csrf")) > 20
    assert h.hidden(page, "nothing") == ""


def test_parse_report_shapes():
    assert h.parse_report("not json") == [] and h.parse_report('{"data": "x"}') == []
    assert h.parse_report('{"data": [{"a": 1}, 3]}') == [{"a": 1}]
    assert len(TABS["AOsIssuedAll"]) == 14


def test_site_id_and_links():
    assert h.split_name("Joule Capital Partners, LLC- Site #1 Data Center(Site ID: 16281)") == ("Joule Capital Partners, LLC- Site #1 Data Center", "16281")
    assert h.split_name("ATK Launch Systems - Promontory") == ("ATK Launch Systems - Promontory", "")
    links = h.pdf_links("<a target='_blank' href='DocViewer?IntDocID=160548&contentType=application/pdf'>View Approval Order</a><br/>"
                        "<a target='_blank' href='DocViewer?IntDocID=159872&contentType=application/pdf'>View Project File</a>")
    assert links[0] == ("View Approval Order", "160548", f"{h.HOST}/DocViewer?IntDocID=160548&contentType=application/pdf")
    assert links[1][1] == "159872"


def test_facilities_keep_site_and_documents():
    f = FACS["16281"]
    assert f["company"].startswith("Joule") and f["county"] == "Millard" and f["city"] == "Fillmore"
    assert f["permits"][0]["step"] == "2026-01-22" and f["permits"][0]["type"] == "approval order issued"
    assert [d["number"] for d in f["docs"]][:2] == ["160548", "159872"]
    assert f["dc_row"]


def test_power_filter_drops_hospitals_and_plating():
    names = {f["name"]: h.is_power(f) for f in FACS.values()}
    assert any(v for n, v in names.items() if "Joule" in n)
    assert not any(v for n, v in names.items() if "Hospital" in n or "Plating" in n or "Panels" in n)


def test_plant_matching_by_site_id_and_name():
    flist = list(FACS.values())
    joule = h.match(PLANTS[0], flist)
    assert {f["reg"] for f, _ in joule} >= {"16281"}
    assert all("site ID" in how or "hand-checked" in how for _, how in joule)
    assert [f["reg"] for f, _ in h.match(PLANTS[1], flist)] == ["10355"]
    # Intermountain hospitals and concrete are not the power station
    assert all("health" not in f["name"].lower() and "concrete" not in f["name"].lower() for f, _ in h.match(PLANTS[2], flist))


def test_leads_find_aligned_and_data_centers():
    flist = list(FACS.values())
    aligned = h.match_lead(next(ld for ld in h.LEADS if ld["key"] == "aligned"), flist)
    assert aligned and all("Aligned" in f["name"] for f in aligned)


def test_owner_match_needs_county_for_pacificorp():
    f = {"name": "PacifiCorp - Gadsby", "company": "PacifiCorp", "county": "Salt Lake"}
    assert h.owner_match("PacifiCorp", f, ["Salt Lake"])
    assert not h.owner_match("PacifiCorp", f, ["Emery"])


def test_order_facts_read_engine_counts_and_hp():
    text = h.pdf_text(FIX / "order_sample.pdf")
    fa = h.doc_facts(text)
    assert fa["orders"] == ["DAQE-AN162810001-26"]
    joined = " ".join(fa["units_total"])
    assert "69 units" in joined and "3,392 hp" in joined and "shaft" in joined
    assert any("natural gas" in x.lower() for x in fa["fuel"])


def test_slim_and_facilities_contract(tmp_path):
    f = FACS["16281"]
    s = h.slim(f)
    for k in ("name", "srn", "ai", "permits", "applications", "docs", "codes", "dc_row"):
        assert k in s
    assert s["srn"] == "16281" and s["docs"][0]["url"].startswith(h.HOST)
    json.dumps(s)


def test_offline_net_reads_saved_tabs(tmp_path):
    net = h.Net(tmp_path, offline=FIX)
    rows, how = net.tab("NOI_Pub_H")
    assert len(rows) == 6 and how == "saved sample"
    assert net.tab("OPS_OutForEPA")[0] == []
    assert net.doc("https://x") is None


def test_rows_without_site_id_fold_into_the_named_site():
    facs = {}
    a = h.fac_from_row({"masterAiName": "Gadsby Power Plant", "county": "Salt Lake", "opIssuedDate": "2026-10-01"}, "OPS_Issued", "operating permit issued")
    b = h.fac_from_row({"masterAiName": "Gadsby Power Plant(Site ID: 10355)", "county": "Salt Lake", "aoIssuedDate": "2026-01-08"}, "AOsIssuedAll", "approval order issued")
    h.merge_into(facs, a)
    h.merge_into(facs, b)
    assert list(facs) == ["10355"] and len(facs["10355"]["permits"]) == 2
