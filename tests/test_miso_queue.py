"""A new plant from a MISO queue request says so in Notes and cites pages a person can read (Baird 2026-12-24)."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for p in (ROOT, ROOT / "scripts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import miso_queue as mq  # noqa: E402
import repair_staged  # noqa: E402
from state_gate import gate_lead_only, gate_miso_queue  # noqa: E402

API, PAGE, FYI = mq.MISO_API, mq.MISO_PAGE, mq.fyi_url("J4110")
ERAS = "https://cdn.misoenergy.org/ERAS%20Interconnection%20Requests718481.pdf"


TS = "https://web.archive.org/web/20261224151827/"


def saver(url, words=(), max_age=7):
    return TS + url


def plant(url=API, qid="MISO J4110"):
    ok = {"url": url, "ok": True, "contains_value": True, "name_found": True, "note": "row"}
    return {"record_id": "us-la:new:x", "plant_name": "X power station", "fields": {}, "queue_ids": [qid],
            "refs": {"Location Data Source": [url]}, "verifications": [dict(ok)], "action": "Create it. Put MISO J4110 in Other IDs.",
            "researcher_notes": "A request.", "units": [{"unit_name": "1", "fields": {"Capacity (MW)": "400.0"}, "refs": {
                "Capacity Data Source": [url], "Turbine/Engine Technology Data Source": [url]}, "verifications": [dict(ok)],
                "milestones": [{"status": "announced", "year": 2025, "sources": [url]}]}]}


def test_queue_only_plant():
    r = plant()
    assert mq.problems(r)
    assert mq.apply(r, lambda n: 400.0, saver)
    assert r["fields"]["Notes"] == mq.ONLY_SOURCE + "\nMISO queue number J4110"
    u = r["units"][0]
    assert u["refs"]["Capacity Data Source"] == [API, PAGE, FYI, TS + API]
    assert u["refs"]["Turbine/Engine Technology Data Source"] == [API, PAGE, TS + API]
    assert u["milestones"][0]["sources"] == [API, PAGE, FYI, TS + API]
    assert {v["url"] for v in u["verifications"]} == {API, PAGE, FYI, TS + API}
    assert "Other IDs" not in r["action"] and "MISO queue number J4110" in r["action"]
    assert not mq.problems(r) and not gate_miso_queue({"newplants": [r]})
    assert not gate_lead_only({"newplants": [r]})
    again = copy.deepcopy(r)
    assert not mq.apply(again, lambda n: 400.0, saver) and again == r


def test_page_with_no_size_or_that_does_not_load():
    r = plant()
    mq.apply(r, lambda n: 0.0, saver)
    assert r["units"][0]["refs"]["Capacity Data Source"] == [API, PAGE, TS + API]
    assert FYI in r["refs"]["Location Data Source"]
    r = plant()
    mq.apply(r, lambda n: None, saver)
    assert FYI not in mq.links(r) and PAGE in mq.links(r)


def test_other_sources_get_the_number_alone():
    r = plant()
    r["refs"]["Owners Data Source"] = ["https://www.psc.nd.gov/a.pdf"]
    mq.apply(r, lambda n: 400.0, saver)
    assert r["fields"]["Notes"] == "MISO queue number J4110"
    r["queue_only"] = True
    assert any("do not say so" in p for p in mq.problems(r))


def test_expedited_request():
    r = plant(ERAS, "MISO E0063")
    mq.apply(r, lambda n: 510.0, saver)
    assert r["refs"]["Location Data Source"] == [ERAS, mq.fyi_url("E0063"), TS + ERAS]
    assert PAGE not in mq.links(r) and r["fields"]["Notes"].startswith(mq.ONLY_SOURCE)


def test_gate_asks_for_queue_ids():
    r = plant()
    del r["queue_ids"]
    assert "queue_ids" in gate_miso_queue({"newplants": [r]})[0][1]
    assert not mq.apply(r, lambda n: 400.0, saver)


def test_question_uses_its_own_number_only():
    q = {"plant_name": "MISO J4113", "refs": {"links": [API]}, "researcher_notes": "Not J3999."}
    assert mq.item_numbers(q) == ["J4113"]
    assert mq.item_numbers({"finding": "J3999 or J4113"}) == []


def test_repair_leaves_accepted_records(tmp_path, monkeypatch):
    monkeypatch.setattr(mq.apply_links, "__defaults__", (lambda n: 400.0,))
    monkeypatch.setattr(mq.apply, "__defaults__", (lambda n: 400.0, saver))
    p = tmp_path / "staged_newplants.json"
    p.write_text(json.dumps({"records": [plant()]}, indent=1))
    monkeypatch.setattr(repair_staged, "accepted_ids", lambda path: {"us-la:new:x"})
    assert repair_staged.miso_repair(p, True) == []
    monkeypatch.setattr(repair_staged, "accepted_ids", lambda path: set())
    assert repair_staged.miso_repair(p, True) == ["us-la:new:x"]
    assert repair_staged.miso_repair(p, True) == []


def test_lead_site_alone_is_still_flagged():
    assert gate_lead_only({"newplants": [plant(FYI)]})


def test_saved_copies_are_listed_and_never_a_second_source():
    r = plant()
    mq.apply(r, lambda n: 400.0, saver)
    assert mq.queue_only(r)
    assert f"queue file, saved December 24, 2026: {TS}{API} Search it for J4110." in r["researcher_notes"]
    assert f"page for J4110, saved December 24, 2026: {TS}{FYI}" in r["researcher_notes"]


def test_no_saved_copy_fails_the_gate_until_one_is_found():
    r = plant()
    mq.apply(r, lambda n: 400.0, lambda *a: None)
    assert any("no dated Wayback copy" in p for p in mq.problems(r))
    assert mq.apply(r, lambda n: 400.0, saver)
    assert not mq.problems(r)


def test_old_or_wrong_copies(monkeypatch):
    import url_verifier
    old, new = "https://web.archive.org/web/20200101000000/" + API, "https://web.archive.org/web/20990101000000/" + API
    monkeypatch.setattr(url_verifier, "_wayback_snapshots", lambda url, **k: [(old, "20200101000000")])
    monkeypatch.setattr(mq, "save_page", lambda url: new)
    monkeypatch.setattr(mq, "copy_names", lambda copy, words: True)
    monkeypatch.setattr(mq, "copies", mq.copies.__wrapped__)
    find = mq.saved_copy
    assert find(API, ("J4110",)) == new
    assert find(API, ("J4110",), None) == old
    monkeypatch.setattr(mq, "copy_names", lambda copy, words: copy == old)
    assert find(API, ("J4110",)) == old
    monkeypatch.setattr(mq, "copy_names", lambda copy, words: False)
    assert find(API, ("J4110",)) is None


def test_pjm_request_gets_its_notes_lines():
    page = "https://www.interconnection.fyi/project/pjm-c01-1192"
    rec = {"queue_ids": ["PJM C01-1192"], "fields": {}, "action": "Create the plant.", "refs": {"links": [page]}}
    assert len(mq.problems(rec)) == 2
    assert mq.apply(rec)
    assert rec["fields"]["Notes"] == ("Added from a PJM interconnection queue request. No source independent of the queue was "
                                      "found.\nPJM queue number C01-1192")
    assert '"PJM queue number C01-1192"' in rec["action"]
    assert mq.problems(rec) == [] and not mq.apply(rec)
    other = {"queue_ids": ["PJM C01-1192"], "refs": {"links": [page, "https://www.example.com/story"]}}
    mq.apply(other)
    assert other["fields"]["Notes"] == "PJM queue number C01-1192"


def test_other_operators_requests_get_their_notes_lines():
    rec = {"queue_ids": ["SPP GEN-2025-SR19", "SPP GEN-2025-SR22"], "fields": {}, "refs": {"links": ["https://opsportal.spp.org/Studies/GIActive"]},
           "action": "Create the plant. Put SPP GEN-2025-SR19 in Other IDs."}
    assert mq.apply(rec)
    assert rec["fields"]["Notes"] == ("Added from a Southwest Power Pool interconnection queue request. No source independent of the "
                                      "queue was found.\nSouthwest Power Pool queue number GEN-2025-SR19\nSouthwest Power Pool queue number GEN-2025-SR22")
    assert "Other IDs" not in rec["action"] and mq.problems(rec) == [] and not mq.apply(rec)
    texas = {"queue_ids": ["ERCOT 26INR0597"], "fields": {"Notes": "ERCOT IRN: 26INR0597\nTCEQ RN: RN1"}, "action": "Create it.",
             "refs": {"links": ["https://www.interconnection.fyi/project/ercot-26inr0597"]}}
    mq.apply(texas)
    assert texas["fields"]["Notes"] == ("Added from an ERCOT interconnection queue request. No source independent of the queue was found."
                                        "\nERCOT IRN: 26INR0597\n\nTCEQ RN: RN1")
    assert mq.operator_notes({"queue_ids": ["Georgia Transmission GI-224"]}) == ["Georgia Transmission queue number GI-224"]


def test_every_operators_request_list_counts_as_a_queue_link():
    for url in ("https://www.interconnection.fyi/project/ercot-28inr0530", "https://www.interconnection.fyi/project/pjm-c01-1590",
                "https://cleanview.co/power-projects/planned/natural-gas-power-plants/texas/28INR0530/wickson-creek-gas",
                "https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933", "https://www.ercot.com/misdownload/servlets/mirDownload?doclookupId=1",
                "https://opsportal.spp.org/Studies/GIActive", "https://www.oasis.oati.com/woa/docs/PNM/PNMdocs/matrix.pdf"):
        assert mq.is_any_queue_link(url), url
    for url in ("https://cleanview.co/data-centers/texas/1/some-campus", "https://interchange.puc.texas.gov/Documents/56455_14_1396204.PDF",
                "https://www.ercot.com/gridinfo/resource", ""):
        assert not mq.is_any_queue_link(url), url
