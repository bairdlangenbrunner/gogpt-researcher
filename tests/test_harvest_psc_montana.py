"""Offline tests for scopes/us-mt/harvest_psc.py: the featured docket links on the commission home page, a rendered REDDI docket
page (docket number, title, filer, schedule and the filings table), the docket record keys the briefs read, plant matching and
the psc_dockets.json contract (proved by loading it through build_state_brief.load_harvest). No network. Fixtures in
tests/fixtures/harvest_mt/ are saved copies of the live pages (2026-12-10), trimmed."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-mt", "harvest_psc")
FIX = Path(__file__).parent / "fixtures" / "harvest_mt"
PLANTS = [{"id": "L1", "name": "NorthWestern Energy 2026 IRP power station 1", "owner": "", "city": "", "county": ""},
          {"id": "L2", "name": "Yellowstone County Generating Station", "owner": "", "city": "Laurel", "county": "yellowstone"},
          {"id": "L3", "name": "Dave Gates generating station", "owner": "", "city": "Anaconda", "county": "deer lodge"}]


def rd(name):
    return (FIX / name).read_text(encoding="utf-8")


def test_featured_docket_links_go_through_the_guest_entry():
    links = h.deep_links(rd("psc_home.html"))
    assert links and all(x["url"].startswith(h.GUEST + "?pzuiactionzzz=") for x in links)
    assert all(x["source_url"].startswith("https://reddi.mt.gov/prweb/?pzuiactionzzz=") and not x["source_url"].endswith("*") for x in links)
    assert len({x["url"] for x in links}) == len(links)


def test_docket_page_fields_and_filings():
    d = h.parse_docket(rd("irp_docket.html"))
    assert d["docket"] == "2026.04.026" and d["case"] == "DCKT-3626" and d["status"] == "Open"
    assert d["title"] == "NorthWestern Energy's 2026 Integrated Resource Plan" and d["on_behalf"] == "NorthWestern Energy"
    assert any("Listening Session" in s for s in d["schedule"])
    assert len(d["filings"]) == 4 and d["filings"][0]["filing"] == "FIL-39162" and d["filings"][0]["date"] == "12/07/2026"
    assert d["filings"][0]["filed_by"] == "Montana Public Service Commission"


def test_docket_record_keys_read_by_the_briefs():
    d = h.parse_docket(rd("irp_docket.html"))
    rec = h.docket_record({"label": "NWE 2026 Integrated Resource Plan", "url": "u"}, d)
    for k in ("docket", "filed", "utility", "title", "description", "url", "key", "relevant", "documents", "facts", "latest_filing"):
        assert k in rec
    assert rec["docket"] == "2026.04.026" and rec["filed"] == "2026-04-27" and rec["latest_filing"] == "2026-12-07" and rec["key"] is True
    assert rec["closed"] == ""            # an open docket has no closing date


def test_rate_case_is_not_relevant():
    d = h.parse_docket(rd("irp_docket.html"))
    d["title"], d["filings"] = "MDU Electric Rate Case", []
    rec = h.docket_record({"label": "MDU Electric Rate Case", "url": "u"}, d)
    assert rec["relevant"] is False and rec["key"] is False


def test_matching_the_plan_placeholders_and_named_plants():
    d = h.docket_record({"label": "plan", "url": "u"}, h.parse_docket(rd("irp_docket.html")))
    by_plant, matched = h.match_all(PLANTS, [d])
    assert by_plant["L1"] == ["2026.04.026"] and by_plant["L2"] == [] and matched == {"2026.04.026"}
    d2 = {"docket": "2099.01.001", "name": "NorthWestern Energy", "description": "Application to acquire the Dave Gates generating station", "documents": [], "key": True}
    assert h.match_docket(PLANTS[2], d2) and not h.match_docket(PLANTS[1], d2)


def test_psc_dockets_json_contract_loads_in_build_state_brief(tmp_path):
    d = h.docket_record({"label": "plan", "url": "u"}, h.parse_docket(rd("irp_docket.html")))
    other = dict(d, docket="2025.10.078", name="Public Service Commission", description="Data center resource adequacy investigation", key=True)
    by_plant, matched = h.match_all(PLANTS, [d, other])
    h.write_outputs(tmp_path, PLANTS, [d, other], by_plant, matched, [{"name": "s", "url": "u", "how": "h"}], "2026-12-10")
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert data["unmatched_generation"] == ["2025.10.078"] and data["by_plant"]["L1"] == ["2026.04.026"]
    md = (tmp_path / "psc_dockets.md").read_text()
    assert "2025.10.078" in md and "Yellowstone County Generating Station" in md and "nan" not in md
    import build_state_brief as bsb
    items, loaded = bsb.load_harvest(tmp_path)
    assert "L1" in items and "2026.04.026" in items["L1"][0][1]["task"]
    assert "2025.10.078" in bsb.render_harvest_brief(loaded)
