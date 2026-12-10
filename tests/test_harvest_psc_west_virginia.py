"""Offline tests for scopes/us-wv/harvest_psc.py: the formal case list, the case activity list, case classification,
document ranking, document facts, plant matching and the psc_dockets.json contract that build_state_brief.py --harvest
reads. No network. Fixtures in tests/fixtures/harvest_wv/ are saved copies of the live pages (2026-12-08), with the
names of members of the public taken out of the activity summaries."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-wv", "harvest_psc")
FIX = Path(__file__).parent / "fixtures" / "harvest_wv"


def rd(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


PLANTS = [{"id": "L100000104250", "name": "Fort Martin power station", "city": "Maidsville", "county": "Monongalia",
           "statuses": ["pre-construction"], "name_words": h.words("Fort Martin power station")},
          {"id": "L100000402402", "name": "Wolf Summit Energy power station", "city": "Clarksburg", "county": "Harrison",
           "statuses": ["construction"], "name_words": h.words("Wolf Summit Energy power station")}]


def test_case_list_one_case():
    rows, total, pages = h.parse_case_list(rd("psc_one_case.html"))
    assert total == 1 and pages == 1 and len(rows) == 1
    r = rows[0]
    assert r["docket"] == "26-0108-E-CN" and r["case_id"] == "85785" and r["filed"] == "2026-02-13" and r["closed"] == ""
    assert r["name"].startswith("Monongahela Power Company") and "combined cycle gas plant" in r["description"]
    assert r["url"].endswith("tblCaseActivitiesList.cfm?CaseID=85785")


def test_case_list_page_with_paging():
    rows, total, pages = h.parse_case_list(rd("psc_case_list.html"))
    assert total == 63 and pages == 3 and len(rows) >= 20
    assert rows[0]["docket"] == "00-0284-E-CN" and rows[0]["filed"] == "2000-02-18" and rows[0]["closed"] == "2000-06-01"
    assert all(r["case_id"].isdigit() for r in rows)


def test_activity_list():
    acts, total, pages = h.parse_activities(rd("psc_activities.html"))
    assert total == 259 and pages == 11 and len(acts) == 25
    first = acts[0]
    assert first["docket"] == "26-0108-E-CN" and first["date"] == "2026-12-07" and first["type"] == "Incoming Document"
    assert first["document"] == "https://www.psc.state.wv.us/scripts/WebDocket/ViewDocument.cfm?CaseActivityID=675653&NotType=WebDocket"
    proc = next(a for a in acts if a["type"] == "Process")
    assert proc["document"] == "" and proc["summary"]
    assert "Petition for Reconsideration" in next(a for a in acts if a["date"] == "2026-11-30" and a["document"])["summary"]
    assert not any(n in json.dumps(acts) for n in ("Powers", "Goins", "Clough", "Ashley", "Cummins"))


def test_classify():
    gen = {"docket": "26-0108-E-CN", "name": "Monongahela Power Company", "description": "certificate of public convenience and necessity "
           "to construct a 1200 MW combined cycle gas plant"}
    rel, key, why = h.classify(gen)
    assert rel and key and "on the hand-checked list" in why
    line = {"docket": "24-0501-E-CN", "name": "Potomac Edison", "description": "construct a 138 kV transmission line and substation"}
    assert h.classify(line)[1] is False
    solar = {"docket": "25-0100-E-SCS", "name": "Sun Co", "description": "siting certificate for a solar generating facility with battery storage"}
    assert h.classify(solar)[1] is False
    water = {"docket": "25-0200-W-CN", "name": "Water Co", "description": "construct water plant"}
    assert h.classify(water)[0] is False


def test_year_of():
    assert h.year_of("26-0108-E-CN") == 2026 and h.year_of("00-0284-E-CN") == 2000 and h.year_of("junk") == 0


def test_pick_docs_ranks_orders_and_skips_letters():
    acts, _, _ = h.parse_activities(rd("psc_activities.html"))
    picked = h.pick_docs(acts, 5)
    assert picked and all(a["document"] for a in picked)
    assert not any("Letter of" in a["summary"] for a in picked)
    synthetic = [{"docket": "x", "date": "2026-01-01", "type": "Incoming Document", "summary": "Application for a certificate", "activity_id": "1", "document": "u1"},
                 {"docket": "x", "date": "2026-11-17", "type": "Commission Order", "summary": "Final Order", "activity_id": "2", "document": "u2"},
                 {"docket": "x", "date": "2026-12-01", "type": "Incoming Document", "summary": "Letter of Protest filed by a member of the public.", "activity_id": "3", "document": "u3"}]
    assert [a["activity_id"] for a in h.pick_docs(synthetic, 5)] == ["2", "1"]
    synthetic.append({"docket": "x", "date": "2025-10-01", "type": "Incoming Document", "summary": "New case filing received.", "activity_id": "4", "document": "u4"})
    assert h.pick_docs(synthetic, 5)[0]["activity_id"] == "4"


def test_doc_facts():
    f = h.doc_facts("The Company proposes a natural gas-fired combined cycle plant of approximately 1,200 MW at the Fort Martin Power Station "
                    "in Monongalia County, West Virginia. The plant is expected to be in service by December 2031. "
                    "The turbines are General Electric 7HA.02 units. Latitude 39.7117, -79.9267.")
    assert f["technology"] and any("1,200 MW" in s for s in f["megawatts"]) and f["in_service"] and f["equipment_maker_model"]
    assert f["coords"] == ["39.7117, -79.9267"]


def test_match_plants():
    d = {"docket": "26-0108-E-CN", "name": "Monongahela Power Company and The Potomac Edison Company",
         "description": "combined cycle gas plant at its existing Ft. Martin Power Station", "orders": [], "text_blob": ""}
    by_plant, matched = h.match_all(PLANTS, [d])
    assert by_plant["L100000104250"] == ["26-0108-E-CN"] and by_plant["L100000402402"] == [] and matched == {"26-0108-E-CN"}
    other = {"docket": "25-0999-E-CS", "name": "Wolf Summit Energy LLC", "description": "siting certificate for Wolf Summit Energy", "orders": [], "text_blob": ""}
    by_plant, _ = h.match_all(PLANTS, [other])
    assert by_plant["L100000402402"] == ["25-0999-E-CS"]


def test_psc_dockets_json_contract(tmp_path):
    d = {"docket": "26-0108-E-CN", "case_id": "85785", "filed": "2026-02-13", "closed": "", "name": "Monongahela Power Company",
         "description": "combined cycle gas plant at Fort Martin", "url": "u", "relevant": True, "key": True, "reasons": [],
         "documents": [], "facts": {}, "orders": [], "text_blob": ""}
    by_plant, matched = h.match_all(PLANTS, [d])
    h.write_outputs(tmp_path, PLANTS, [d], by_plant, matched, [{"name": "s", "url": "u", "how": "h"}], "2026-12-08", 2021)
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert data["dockets"][0]["docket"] == "26-0108-E-CN" and data["by_plant"]["L100000104250"] == ["26-0108-E-CN"]
    assert "text_blob" not in data["dockets"][0] and "Fort Martin" in (tmp_path / "psc_dockets.md").read_text()
