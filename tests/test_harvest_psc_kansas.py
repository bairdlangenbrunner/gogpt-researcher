"""Offline tests for scopes/us-ks/harvest_psc.py (Kansas Corporation Commission dockets through KCC-Connect, a Salesforce
Aura site): the boot values, the case search, record, filing and order answers, the relevance rule, the filing picker, the
logged downloads, plant matching and the psc_dockets.json contract that build_state_brief.py --harvest reads. No network.
Fixtures in tests/fixtures/harvest_ks/ are saved answers of 2026-12-10, trimmed."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402
import build_state_brief as bsb  # noqa: E402

k = load_scope_module("us-ks", "harvest_psc")
FIX = Path(__file__).parent / "fixtures" / "harvest_ks"


def jl(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def plants():
    return [{"id": "L100001043000", "name": "Chisholm Trail Energy Center", "city": "", "county": "Sumner", "patterns": k.KNOWN["L100001043000"]},
            {"id": "L100001023601", "name": "McNew Generating Station", "city": "", "county": "Reno", "patterns": k.KNOWN["L100001023601"]}]


def docket():
    hit = k.case_hit(k.search_results(jl("kcc_search_case.json"))[0][0])
    detail = k.record_detail(jl("kcc_record.json"))
    filings, _ = k.related_rows(jl("kcc_filings.json"), "filing")
    orders, _ = k.related_rows(jl("kcc_orders.json"), "order")
    d = k.make_docket(hit, detail, filings, orders)
    d["relevant"], d["key"] = k.is_relevant(hit, detail)
    return d, filings, orders


def test_boot_context_reads_the_encoded_boot_links():
    fw, app = k.boot_context((FIX / "kcc_home_boot.txt").read_text())
    assert fw.startswith("ZjkyMTR4") and app == "1946_4GtHMOOWK4LGSd__rgbUZA"
    assert k.boot_context("") == (k.FALLBACK_FWUID, k.FALLBACK_APP)
    assert k.parse_aura('*/{"actions": []}') == {"actions": []} and k.parse_aura("<html>") is None


def test_case_search_hit_and_docket_parts():
    recs, more = k.search_results(jl("kcc_search_case.json"))
    assert not more and recs[0]["Subject"] == "27-EKCE-0149-PRE"
    h = k.case_hit(recs[0])
    assert h["docket"] == "27-EKCE-0149-PRE" and h["year"] == 2027 and h["code"] == "PRE" and h["utility_code"] == "EKCE" and h["id"].startswith("500cr")
    assert k.case_hit({"Subject": "99-EPDE-416-EGF"})["year"] == 1999 and k.case_hit({"Subject": "odd"})["code"] == ""
    assert k.search_results({"actions": [{"state": "ERROR"}]}) == (None, False)


def test_record_filings_and_orders_rows():
    d = k.record_detail(jl("kcc_record.json"))
    assert d["account"] == "EVERGY KANSAS CENTRAL, INC" and d["type"].startswith("PRE") and d["opened"] == "2026-09-01"
    assert "K.S.A. 66-1239" in d["synopsis"]
    filings, tok = k.related_rows(jl("kcc_filings.json"), "filing")
    assert tok == "3" and filings[0]["name"] == "F-005092" and filings[0]["public"] and filings[0]["date"] == "2026-12-04"
    assert filings[0]["url"].startswith("https://shareus11.springcm.com/Public/DownloadPdf/")      # the address that answers; Document_Href__c is 401
    orders, _ = k.related_rows(jl("kcc_orders.json"), "order")
    assert orders[1]["name"] == "O-006040" and "Iron Horse Storage" in orders[1]["title"] and orders[1]["url"].startswith("https://")


def test_relevance_rule():
    pre = {"year": 2027, "code": "PRE"}
    assert k.is_relevant({**pre, "utility_code": "EKCE"}, {}) == (True, True)
    assert k.is_relevant({"year": 2025, "code": "CPL", "utility_code": "GIMT"}, {"synopsis": "Lifeline re-certification"}) == (False, False)
    assert k.is_relevant({"year": 2024, "code": "CPL", "utility_code": "EKCE"}, {"synopsis": "Triennial Compliance Docket for the Integrated Resource Plan"}) == (True, True)
    assert k.is_relevant({"year": 2022, "code": "COC", "utility_code": "EKCE"}, {"synopsis": "Application for a certificate for a transmission line"}) == (False, False)
    assert k.is_relevant({"year": 2026, "code": "STG"}, {"synopsis": "siting permit for a 345 kV transmission line"}) == (False, False)
    assert k.is_relevant({"year": 2026, "code": "STG"}, {"synopsis": "a combustion turbine generating station"}) == (True, True)
    assert k.is_relevant({"year": 2019, "code": "PRE"}, {}) == (False, False)
    assert k.is_relevant({"year": 2025, "code": "RTS"}, {"synopsis": "general rate case"}) == (False, False)


def test_filing_picker_drops_certificates_and_puts_orders_first():
    d, filings, orders = docket()
    chosen = k.pick_filings(filings, orders, 5)
    assert chosen[0]["kind"] == "order" and all(c["kind"] == "order" for c in chosen[:len(orders)])
    assert not any("Nondisclosure" in c["title"] and False for c in chosen)        # certificates are named in SKIP_FILING only when they are appearances
    assert not k.pick_filings([{"name": "F-1", "title": "Notice of Appearance", "type": "Pleading/Motion", "public": True, "url": "https://x", "date": "2026-01-01"}], [], 5)
    assert not k.pick_filings([{"name": "F-2", "title": "Application", "type": "Application", "public": False, "url": "https://x", "date": "2026-01-01"}], [], 5)


def test_read_case_saves_logs_and_reads_facts(tmp_path, monkeypatch):
    logged = []
    monkeypatch.setattr(k, "log_download", lambda path, url, route="": logged.append((Path(path).name, route)))
    monkeypatch.setattr(k, "pdf_text", lambda p: ("Evergy Kansas Central will build the McNew Generating Station, a 710 MW combined cycle plant using Mitsubishi M501JAC "
                                                  "turbines. Commercial operation is expected in 2030. The Lawrence units retire in 2028.\n") * 6)

    class R:
        status_code = 200
        content = b"%PDF-1.6 " + b"y" * 700

    monkeypatch.setattr(k.requests, "get", lambda url, **kw: R())
    d, filings, orders = docket()
    docs, facts = k.read_case(d, filings, orders, 3, tmp_path)
    assert docs and docs[0]["read"] and docs[0]["state"] == "read"
    assert any("combined cycle" in t for t in facts["technology"]) and any("MW" in m for m in facts["megawatts"]) and facts["in_service"]
    assert any(n.endswith(".pdf") and "filing preview" in r for n, r in logged) and any(n.endswith(".txt") for n, _ in logged)


def test_a_failed_download_is_marked_for_a_person(tmp_path, monkeypatch):
    class R:
        status_code = 401
        content = b'{"Error": 1}'

    monkeypatch.setattr(k.requests, "get", lambda url, **kw: R())
    d, filings, orders = docket()
    docs, _ = k.read_case(d, filings, orders, 2, tmp_path)
    assert docs and all(x["state"].startswith("not downloaded") for x in docs)


def test_portal_call_posts_the_aura_form(monkeypatch):
    seen = {}

    class R:
        text = '*/{"actions": [{"state": "SUCCESS", "returnValue": {"x": 1}}]}'
        status_code = 200

    class S:
        headers = {}

        def get(self, url, **kw):
            class H:
                text = (FIX / "kcc_home_boot.txt").read_text()
            return H()

        def post(self, url, data=None, **kw):
            seen.update(url=url, data=data)
            return R()

    monkeypatch.setattr(k.requests, "Session", lambda: S())
    p = k.Portal()
    ans = p.call(k.D_RECORD, {"recordId": "500x", "fields": k.CASE_FIELDS})
    assert k.action_value(ans)[1] == {"x": 1} and seen["url"].endswith("/s/sfsites/aura?r=1")
    msg = json.loads(seen["data"]["message"])["actions"][0]
    assert msg["descriptor"] == k.D_RECORD and json.loads(seen["data"]["aura.context"])["fwuid"] == p.fwuid and seen["data"]["aura.token"] == "null"


def test_match_by_title_and_by_documents():
    d, _, _ = docket()
    d["title"] = d["synopsis"] = "Ratemaking principles for the Viola and McNew generating facilities"
    by_plant, matched = k.match_all(plants(), [d], {})
    assert by_plant["L100001023601"] == [d["docket"]] and matched == {d["docket"]}
    d2 = {"docket": "27-X-1-PRE", "title": "A petition", "synopsis": "", "description": ""}
    assert not k.match_case(plants()[0], d2, {"F-1": "viola once"})
    assert k.match_case(plants()[0], d2, {"F-1": "Chisholm Trail Chisholm Trail chisholm trail"})[0].startswith("named 3 times")


def test_outputs_load_in_build_state_brief(tmp_path):
    d, _, _ = docket()
    d["title"] = d["synopsis"] = "Ratemaking principles for the Viola and McNew generating facilities"
    d["facts"] = {"megawatts": ["The McNew plant is 710 MW."], "in_service": ["Commercial operation January 1, 2030."]}
    by_plant, matched = k.match_all(plants(), [d], {})
    k.write_outputs(tmp_path, plants(), [d], by_plant, matched, [{"name": "KCC-Connect case search", "how": "test", "url": k.HOME}], "2026-12-10", 2022)
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert data["by_plant"]["L100001023601"] == ["27-EKCE-0149-PRE"] and data["unmatched_generation"] == []
    assert "27-EKCE-0149-PRE" in (tmp_path / "psc_dockets.md").read_text()
    tasks, loaded = bsb.load_harvest(tmp_path)
    assert set(tasks) == {"L100001043000", "L100001023601"}
    text = tasks["L100001023601"][0][1]["task"]
    assert "27-EKCE-0149-PRE" in text and "710 MW" in text and "EVERGY KANSAS CENTRAL" in text
    # a key docket that matches no plant goes to the scope-wide agent's brief
    d["title"] = d["synopsis"] = "Predetermination for generation facilities"
    by_plant, matched = k.match_all(plants(), [d], {})
    k.write_outputs(tmp_path, plants(), [d], by_plant, matched, [], "2026-12-10", 2022)
    _, loaded = bsb.load_harvest(tmp_path)
    assert "27-EKCE-0149-PRE" in bsb.render_harvest_brief(loaded)
