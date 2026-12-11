"""Offline tests for scopes/us-in/harvest_psc.py: the case search rows, the petitioner choice, the case page
caption, case classification, filing document choice, plant matching, and the contract test that the file it
writes loads in build_state_brief. Saved sample answers from the commission's companion service, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-in", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_in"


def js(n):
    return json.loads((FX / n).read_text())


def test_case_row_picks_the_petitioner_not_an_intervenor():
    row = js("iurc_search_46443.json")["data"][0]
    r = h.case_row(row, {})
    assert r["docket"] == "46443" and r["category"] == "Certificate of Need" and r["filed"] == "2026-07-20"
    assert r["utility"] == "Indiana Michigan Power Company"
    assert "Steel Dynamics Inc." in r["parties"]
    assert h.case_name({"iurc_docketnumber": "45557", "iurc_subdocketnumber": "TDSIC 10"}) == "45557 TDSIC 10"


def test_caption_from_case_page():
    assert h.parse_caption((FX / "iurc_case_page.html").read_text()).startswith("BA TELECOM, INC.")


def row(docket, category, title, service="Electric", utility="A Utility"):
    return {"docket": docket, "cause": docket.split()[0], "category": category, "title": title, "service": service, "utility": utility}


def test_classification():
    rock = row("46443", "Certificate of Need", "Petition of Indiana Michigan Power Company for a certificate to build a 1,520 MW natural gas combined cycle generating facility")
    assert h.classify(rock)[:2] == (True, True)
    wires = row("46000", "Other", "Petition for approval of a transmission line and substation rate adjustment")
    assert h.classify(wires)[1] is False
    conf = row("45654", "Other", "Petition of a utility for a determination that certain information contained in its report is confidential")
    assert h.classify(conf) == (False, False, [])
    irp = row("46489", "Integrated Resource Plan (IRP)", "Hoosier Energy 2026 integrated resource plan")
    assert h.classify(irp)[1] is True


def test_documents_chosen_petition_and_orders_first():
    fl = js("iurc_filings_46443.json")["data"]
    docs = h.filing_docs(fl, "filings")
    assert docs and docs[0]["url"].startswith("https://iurc.portal.in.gov/_entity/sharepointdocumentlocation/")
    assert docs[0]["name"].endswith(".pdf") and docs[0]["date"] == "2026-12-07"
    orders = [{"name": "Order.pdf", "url": "u", "description": "Order", "date": "2026-11-25", "filer": "", "tab": "orders", "row": 0, "filing": ""}]
    picked = h.pick_docs(docs + orders, 3)
    assert picked[0]["tab"] == "orders" and len(picked) <= 3
    assert all(not h.DOC_SKIP.search(f"{d['name']} {d['description']}") for d in picked)


def plant(pid, name, placeholder=False):
    return {"id": pid, "name": name, "city": "", "county": "", "statuses": {"announced"}, "placeholder": placeholder,
            "name_words": load_scope_module("us-in", "harvest_permits").words(name)}


def test_matching_known_case_name_and_placeholders():
    case = {**row("46443", "Certificate of Need", "Indiana Michigan Power certificate for the Rockport energy center"), "orders": [], "text_blob": ""}
    rockport = plant("L100000103895", "Rockport Plant")
    assert h.match_docket(rockport, case) == "on the hand-checked case list"
    cayuga = plant("L100000103880", "Cayuga Generating Station")
    assert h.match_docket(cayuga, case) is None
    egr = plant("L100001083480", "Indiana Michigan Power Company IRP EGR Settlement power station", placeholder=True)
    assert "placeholder" in h.match_docket(egr, {**case, "utility": "Indiana Michigan Power Company"})
    aes = plant("L100001062193", "AES Indiana 2025 IRP power station 1", placeholder=True)
    assert h.match_docket(aes, {**case, "utility": "Indiana Michigan Power Company"}) is None
    irp = {**row("46317", "Integrated Resource Plan (IRP)", "AES Indiana 2025 IRP", utility="Indianapolis Power & Light Company"), "orders": [], "text_blob": ""}
    assert h.match_docket(aes, irp)


def test_outputs_load_in_build_state_brief(tmp_path):
    plants = [plant("L100000103895", "Rockport Plant")]
    case = {**row("46443", "Certificate of Need", "Indiana Michigan Power certificate for the Rockport energy center", utility="Indiana Michigan Power Company"),
            "id": "a0029252", "filed": "2026-07-20", "status": "Pending", "url": "https://iurc.portal.in.gov/docketed-case-details/?id=a0029252",
            "orders": [], "documents": [], "key": True, "relevant": True, "facts": {}, "parties": [], "hearings": [], "matched": [], "filings_listed": 3,
            "latest_filing": "2026-12-07", "post": [], "public_comments": {"count": 0, "newest": ""}}
    by_plant, matched = h.match_all(plants, [case])
    assert by_plant["L100000103895"] == ["46443"] and "46443" in matched
    h.write_outputs(tmp_path, plants, [case], by_plant, matched, [{"name": "case search", "how": "all cases", "url": h.API}], "2026-12-10", 2021)
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert data["by_plant"]["L100000103895"] == ["46443"] and data["dockets"][0]["docket"] == "46443"
    assert "46443" in (tmp_path / "psc_dockets.md").read_text()
    import build_state_brief as b
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, d = b.load_harvest(tmp_path)
    assert isinstance(tasks, dict)
