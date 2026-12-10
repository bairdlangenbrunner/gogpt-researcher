"""Offline tests for scopes/us-va/harvest_local.py: dates from file names, one parser per platform (AgendaCenter,
CivicClerk, Granicus RSS, eSCRIBE, BoardDocs, EnerGov, Accela, Hanover eTRAKiT), what a document is searched for, the
output files, and the body and wall lists. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-va", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_local_virginia"
BODY = {"id": "test-body", "name": "Test County Board", "county": "Cumberland", "reader": "agendacenter",
        "site": "https://www.example.gov", "base": "https://aca.example.gov", "index": "https://go.boarddocs.com/va/x/Board.nsf/Public"}


class FakeNet:
    """Answers net.json(url, params) from a table keyed by a substring of the URL, one answer per call."""
    def __init__(self, answers):
        self.answers = [list(a) for a in answers]

    def json(self, url, params=None):
        for key, queue in self.answers:
            if key in url and queue:
                return queue.pop(0)
        return None


def jx(name):
    return json.loads((FX / name).read_text())


def tx(name):
    return (FX / name).read_text()


def test_date_of():
    cases = {"Meeting Agenda 11-10-2026": "2026-11-10", "_11102026-784": "2026-11-10", "Board Packet October 7, 2026": "2026-10-07",
             "Board of County Supervisors Meeting - Dec 01, 2026": "2026-12-01", "plain name.pdf": ""}
    assert {k: h.date_of(k) for k in cases} == cases


def test_county_names_normalize():
    assert h.norm_va_county("Chesterfield County") == "Chesterfield"
    assert h.norm_va_county("City of Richmond") == "Richmond" and h.norm_va_county("Chesapeake City") == "Chesapeake"


def test_agendacenter_rows_give_agenda_and_minutes():
    docs = h.parse_agendacenter(tx("agendacenter_search.html"), BODY)
    assert [(d["date"], d["kind"]) for d in docs] == [("2026-11-10", "agenda"), ("2026-10-20", "agenda"), ("2026-10-20", "minutes")]
    assert docs[0]["url"] == "https://www.example.gov/AgendaCenter/ViewFile/Agenda/_11102026-784"
    assert docs[0]["title"].startswith("Board of Supervisors Regular Monthly Meeting")


def test_civicclerk_follows_next_link_and_builds_file_addresses():
    body = {"id": "chesterfield", "name": "Chesterfield", "county": "Chesterfield", "api": "https://x.api.civicclerk.com/v1"}
    page1, page2 = jx("civicclerk_events.json"), jx("civicclerk_events_page2.json")
    net = FakeNet([("/Events?page=2", [page2]), ("/Events", [page1])])
    docs = h.list_civicclerk(net, body, "2019-01-01", "2026-12-31")
    assert len(docs) == 6 and docs[-1]["date"] == "2026-03-10" and docs[-1]["kind"] == "packet"
    assert docs[0]["url"].startswith("https://x.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=")
    assert {d["kind"] for d in docs} >= {"agenda", "minutes"}


def test_granicus_rss_titles_dates_and_board_filter():
    docs = h.parse_granicus_rss(tx("granicus_rss.xml"), BODY, "agendas", "2026-01-01", "2026-12-31")
    assert docs and all(d["kind"] == "agenda" and d["date"].startswith("2026-") for d in docs)
    assert docs[0]["url"] == "https://pwcgov.granicus.com/AgendaViewer.php?view_id=23&event_id=3473"
    assert docs[0]["date"] == "2026-12-01"
    assert h.parse_granicus_rss(tx("granicus_rss.xml"), {**BODY, "boards": "zzz nothing"}, "agendas") == []
    assert h.parse_granicus_rss(tx("granicus_rss.xml"), BODY, "agendas", "2030-01-01") == []


def test_escribe_files_by_meeting_and_date_window():
    body = {**BODY, "id": "loudoun", "site": "https://pub-loudoun.escribemeetings.com"}
    docs = h.parse_escribe(jx("escribe_calendar.json"), body, "2026-01-01", "2026-12-31")
    assert len(docs) == 6 * 2 and docs[0]["date"] == "2026-09-09"
    assert docs[1]["url"] == "https://pub-loudoun.escribemeetings.com/FileStream.ashx?DocumentId=692"
    assert h.parse_escribe(jx("escribe_calendar.json"), body, "2026-10-01", "2026-12-31")[0]["date"] == "2026-11-10"
    only = h.parse_escribe(jx("escribe_calendar.json"), {**body, "boards": "Finance"}, "2026-01-01", "2026-12-31")
    assert {d["date"] for d in only} == {"2026-11-10"}


def test_boarddocs_items_and_public_files():
    items = h.parse_boarddocs_items(tx("boarddocs_agenda.html"))
    assert len(set(items)) == 3 and items[0] == ("DYEKQA52F118", "1.1 Invocation")
    files = h.parse_boarddocs_files(tx("boarddocs_files.html"), BODY)
    assert files == [("https://go.boarddocs.com/va/coa/Board.nsf/files/ABC123/$file/Solar%20Ordinance%20Draft.pdf", "Solar Ordinance Draft.pdf")]


def test_boarddocs_meeting_list_uses_a_plain_user_agent():
    meetings = jx("boarddocs_meetings.json")
    assert meetings[0]["numberdate"] and h.bd_headers(BODY)["User-Agent"] == h.BOARDDOCS_UA
    assert "Chrome/124" in h.BOARDDOCS_UA and "Safari" in h.BOARDDOCS_UA and "Mozilla/5.0 (Macintosh; Intel" not in h.BOARDDOCS_UA


def test_energov_keeps_only_rows_that_hold_the_term():
    body = {**BODY, "site": "https://example-energov.tylerhost.net/apps/selfservice"}
    docs = h.parse_energov(jx("energov_search.json"), body, "data center", 3)
    assert len(docs) == 1 and docs[0]["keep"] and "Atlas Data Center Campus" in docs[0]["title"]
    assert docs[0]["date"] == "2026-05-04" and "Backup generators" in docs[0]["text"] and "/#/plan/" in docs[0]["url"]
    assert h.parse_energov(jx("energov_search.json"), body, "solar", 1) == []
    assert h.parse_energov(None, body, "x", 1) == []


def test_accela_rows_and_single_record_page():
    rows = h.parse_accela(tx("accela_results.html"), BODY, "solar", 1)
    assert len(rows) == 1 and "Solar Farm Special Use Permit" in rows[0]["text"] and rows[0]["keep"]
    one = h.parse_accela(tx("accela_detail.html"), BODY, "battery", 1)
    assert len(one) == 1 and "gas turbines" in one[0]["text"] and "var x" not in one[0]["text"]
    assert h.parse_accela("<html>no results</html>", BODY, "x", 1) == []


def test_etrakit_rows():
    rows = h.parse_etrakit(tx("etrakit_results.html"), BODY, "doswell")
    assert len(rows) == 2 and rows[0]["text"].startswith("00-30000024 | DOSWELL LIMITED PARTNERSHIP")
    assert "CONV:" not in rows[0]["text"]


TEXT = ("Item 7. Request by Chesterfield Energy Reliability Center LLC for a conditional use permit for a natural gas "
        "fired generating facility. The county also heard a report about parking lot striping and the budget.")


def test_findings_names_leads_and_power_sentences():
    f = h.findings(TEXT, h.plant_patterns([]), ["L1"])
    assert "Chesterfield Energy Reliability Center" in f["leads"] and len(f["sentences"]) == 1 and f["nearby"] == ["L1"]
    assert h.findings("The board approved the minutes and adjourned for the evening.", {}, ["L1"])["sentences"] == []


def test_write_outputs(tmp_path):
    plants = [{"id": "L100000000001", "name": "Test Plant", "city": "", "county": "Cumberland", "statuses": ["operating"]}]
    bodies = [{**{k: BODY[k] for k in ("id", "name", "county", "reader")}, "state": "read, 1 documents"}]
    rec = {**h.doc(BODY, "https://www.example.gov/a.pdf", "Agenda", "2026-11-03"), **h.findings(TEXT, {}, [])}
    h.write_outputs(tmp_path, plants, bodies, [rec], "2024-01-01", "2026-11-25")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert set(data) == {"generated", "since", "bodies", "records", "by_plant", "not_posted"}
    assert data["by_plant"] == {"L100000000001": []} and len(data["not_posted"]) == len(h.NOT_POSTED)
    md = (tmp_path / "local_records.md").read_text()
    assert "Chesterfield Energy Reliability Center" in md and "Who to ask" in md


def test_bodies_and_walls_are_complete():
    ids = [b["id"] for b in h.BODIES]
    assert len(ids) == len(set(ids)) and set(h.LISTERS) >= {b["reader"] for b in h.BODIES if b["reader"] not in h.PORTALS}
    assert {"cumberland", "chesterfield", "loudoun-landmark", "accomack", "loudoun"} <= set(ids)
    assert all(n.get("why") and n.get("contact") and n.get("county") for n in h.NOT_POSTED)
    assert all(h.re.compile(rx) for rx in h.LEADS.values())


def test_municode_meetings_rows():
    docs = h.parse_municode(tx("municode_meetings.html"), BODY)
    assert [d["date"] for d in docs] == ["2026-12-03"] * 3
    assert all(d["url"].endswith(".pdf") for d in docs) and "Planning Commission Regular Meeting agenda" in docs[0]["title"]
    assert h.parse_municode("<html></html>", BODY) == []


def test_meeting_page_files_take_the_page_date():
    body = {**BODY, "link_rx": r"/media/\d+", "page_date": True}
    docs = h.parse_links(tx("strasburg_meeting.html"), "https://strasburgva.com/towncouncil/meeting/x", body, "2024-01-01")
    assert len(docs) == 1 and docs[0]["url"] == "https://strasburgva.com/media/25701" and docs[0]["date"] == "2026-11-10"
    assert h.parse_links(tx("strasburg_meeting.html"), "https://strasburgva.com/x", BODY, "2024-01-01") == []


def test_strasburg_follow_pattern_picks_meeting_pages_only():
    body = next(b for b in h.BODIES if b["id"] == "strasburg")
    links = h.page_links(tx("strasburg_recent.html"), "https://strasburgva.com/meetings/recent", body["follow"][0])
    paths = [h.urllib.parse.urlsplit(u).path for u in links]
    assert len(paths) == 3 and all("/meeting/" in p for p in paths)


def test_relative_links_resolve_against_base_tag():
    docs = h.parse_links(tx("greensville_bos.html"), "https://www.greensvillecountyva.gov/agendas___minutes/board_of_supervisors.php", BODY, "2024-01-01")
    assert len(docs) == 1 and docs[0]["url"].startswith("https://www.example-county.gov/Documents%20Center/Agenda")


def test_accela_pager_and_header_row():
    t = tx("accela_results_paged.html")
    assert h.accela_next_page(t, 2).endswith("gdvPermitList$ctl13$ctl03")
    assert h.accela_next_page(t, 3).endswith("ctl13$ctl04") and h.accela_next_page(t, 9) == ""
    rows = h.parse_accela(t, BODY, "rezoning", 1)
    assert len(rows) == 1 and "Rezoning RZ-2026-1" in rows[0]["text"]


def test_energov_request_sends_none_ids():
    crit = {"PermitCriteria": {"PermitTypeId": None, "Keyword": "x"}, "ProjectCriteria": {"ProjectStatusId": None}}
    r = h.energov_request(crit, "data center", 2)
    assert r["Keyword"] == "data center" and r["SearchModule"] == 2 and r["PermitCriteria"]["PermitTypeId"] == "none"
    assert h.energov_request(crit, "x", 11)["ProjectCriteria"]["ProjectStatusId"] == "none"
    assert "PermitCriteria" in h.energov_request(crit, "x", 1) and h.energov_request(crit, "x", 1)["PermitCriteria"]["PermitTypeId"] is None


class FakeResp:
    status_code = 200

    def __init__(self, text):
        self.text = text


class FakeSession:
    def __init__(self, pages):
        self.pages, self.posts = pages, []

    def get(self, url, **kw):
        return FakeResp("<html></html>")

    def post(self, url, data=None, **kw):
        self.posts.append(dict(data))
        return FakeResp(self.pages[min(len(self.posts) - 1, len(self.pages) - 1)])


def test_etrakit_reads_every_result_page():
    p1 = tx("etrakit_results.html")
    p2 = p1.replace("00-30000024", "00-30000099").replace("00-30000025", "00-30000098")
    p1 = p1 + "<span>page 1 of 2</span>"
    p2 = p2 + "<span>page 2 of 2</span>"

    class N:
        s = FakeSession([p1, p2])
    body = {**BODY, "base": "https://etrakit.example.gov"}
    docs = h.list_etrakit(N, body, "2024-01-01", "2026-12-01", terms=("doswell",))
    assert len(docs) == 3 and N.s.posts[1]["__EVENTARGUMENT"].endswith("Page;Next") and body["note"] == ""


def test_merge_previous_keeps_other_bodies(tmp_path):
    ids = [b["id"] for b in h.BODIES][:3]
    old = {"bodies": [{"id": i, "state": "old"} for i in ids], "records": [{"body": i, "url": "u" + i} for i in ids]}
    f = tmp_path / "local_records.json"
    f.write_text(json.dumps(old))
    bodies, recs = h.merge_previous(f, [{"id": ids[1], "state": "new"}], [{"body": ids[1], "url": "new"}], {ids[1]})
    assert [b["id"] for b in bodies] == ids and {b["id"]: b["state"] for b in bodies}[ids[1]] == "new"
    assert sorted(r["url"] for r in recs) == sorted(["u" + ids[0], "u" + ids[2], "new"])
    assert h.merge_previous(tmp_path / "none.json", [{"id": "a"}], [], {"a"}) == ([{"id": "a"}], [])
