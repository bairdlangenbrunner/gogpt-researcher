"""Offline tests for scopes/us-oh/harvest_local.py: dates from file names, the Fairfield County index and AgendaCenter
readers, the WordPress media reader (New Albany) with its fetch-ladder fallback shape, the Ohio lead and plant patterns, what a
document is searched for and the local_records.json contract that build_state_brief.py reads. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-oh", "harvest_local")
BODY = {"id": "test-body", "name": "Test County Commissioners", "county": "Fairfield", "reader": "pages", "site": "https://www.example.gov"}


def test_date_of():
    cases = {"01.06.26-meeting-minutes.pdf": "2026-01-06", "agenda-01.13.26.pdf": "2026-01-13", "Minutes for Tuesday, January 6, 2026": "2026-01-06",
             "26-1217-RFBA-Meeting-Packet.pdf": "", "/wp-content/uploads/2026/04/26-0420-PC-Meeting-Packet.pdf": "2026-04-01",
             "Mintues for January 20, 2026": "2026-01-20"}
    got = {k: h.date_of(k) for k in cases}
    assert got["01.06.26-meeting-minutes.pdf"] == "2026-01-06" and got["Minutes for Tuesday, January 6, 2026"] == "2026-01-06"
    assert got["/wp-content/uploads/2026/04/26-0420-PC-Meeting-Packet.pdf"] == "2026-04-01" and got["Mintues for January 20, 2026"] == "2026-01-20"


INDEX = """
<h2 id="meetings-2026">2026 Schedules, Agendas & Minutes</h2>
<ul><li><a href="pdf/01.05.26-Commissioners-Schedule.pdf">Weekly schedule for Monday, January 5, 2026 (PDF document, 120 KB)</a></li>
<li><a href="agenda/agenda-01.06.26.pdf">Agenda for Tuesday, January 6, 2026 (PDF document, 90 KB)</a></li>
<li><a href="pdf/01.06.26-meeting-minutes.pdf">Minutes for Tuesday, January 6, 2026 (PDF document, 200 KB)</a></li>
<li><a href="agenda/agenda-12.03.24.pdf">Agenda for Tuesday, December 3, 2024 (PDF document)</a></li>
<li><a href="/COMMISH/fchome.html">Commissioners Office</a></li></ul>
"""


def test_parse_links_on_a_commissioners_index():
    docs = h.parse_links(INDEX, "https://www.co.fairfield.oh.us/COMMISH/fc-2026-Meeting-Agenda-Minutes.html", BODY, "2025-01-01")
    got = [(d["date"], d["kind"], d["url"].rsplit("/", 1)[-1]) for d in docs]
    assert ("2026-01-06", "agenda", "agenda-01.06.26.pdf") in got and ("2026-01-06", "minutes", "01.06.26-meeting-minutes.pdf") in got
    assert not any(d["date"].startswith("2024") for d in docs) and not any(d["url"].endswith("fchome.html") for d in docs)
    assert docs[0]["url"].startswith("https://www.co.fairfield.oh.us/COMMISH/")


AC = """
<tr id="row1" class="catAgendaRow"><td><h3><a id="_12022026-101"></a><strong aria-label="Agenda for December 2, 2026">Dec 2, 2026</strong></h3>
 <p><a id="12022026-101" href="/AgendaCenter/ViewFile/Agenda/_12022026-101">Regular Meeting</a></p></td>
 <td class="minutes"><a href="/AgendaCenter/ViewFile/Minutes/_12022026-101" aria-label="Minutes"><img alt="Minutes"></a></td></tr>
"""


def test_parse_agendacenter_fayette_style():
    docs = h.parse_agendacenter(AC, {**BODY, "site": "https://www.fayette-co-oh.com", "reader": "agendacenter"})
    assert [(d["date"], d["kind"]) for d in docs] == [("2026-12-02", "agenda"), ("2026-12-02", "minutes")]
    assert docs[0]["url"] == "https://www.fayette-co-oh.com/AgendaCenter/ViewFile/Agenda/_12022026-101"


class FakeNet:
    def __init__(self, pages):
        self.pages = pages

    def json(self, url, params=None):
        page = (params or {}).get("page", 1)
        return self.pages.get(page, [])


def test_wpmedia_reader_keeps_meeting_papers_only():
    media = [{"title": {"rendered": "26-0420 PC Meeting Packet"}, "source_url": "https://newalbanyohio.org/wp-content/uploads/2026/04/26-0420-PC-Meeting-Packet.pdf", "date": "2026-04-16T09:00:00"},
             {"title": {"rendered": "Pickleball court flyer"}, "source_url": "https://newalbanyohio.org/wp-content/uploads/2026/04/flyer.pdf", "date": "2026-04-17T09:00:00"}]
    body = {"id": "new-albany", "name": "City of New Albany", "county": "Licking", "reader": "wpmedia", "site": "https://newalbanyohio.org"}
    docs = h.list_wpmedia(FakeNet({1: media}), body, "2025-01-01", "2026-12-10")
    assert len(docs) == 1 and docs[0]["url"].endswith("26-0420-PC-Meeting-Packet.pdf") and docs[0]["date"] == "2026-04-16"


TEXT = """CALL TO ORDER. Approval of the minutes of the prior meeting.
The Planning Commission heard a request to rezone 109 acres at Clover Valley Road for a natural gas power plant to serve a data center for Will-Power OH.
A presentation on the PowerConneX New Albany 3 energy center was given by staff, including a 430 megawatt generating station.
Approval to purchase a generator for the village garage.
The council approved road paving on Main Street."""


def test_findings_name_plants_and_leads():
    plants = [{"id": "L100001083725", "name_words": {"powerconnex", "albany"}}, {"id": "L100001083753", "name_words": {"neo"}}]
    pats = h.plant_patterns(plants)
    f = h.findings(TEXT, pats, ["L100001083753"])
    assert "L100001083725" in f["named"] and "Will-Power OH (NEO, Meta)" in f["leads"]
    assert not any("garage" in s or "paving" in s for s in f["sentences"])
    assert h.findings("Road paving and a new generator for the jail.", pats, ["L1"]) == {"named": [], "leads": [], "nearby": [], "context": [], "sentences": []}


def test_every_ohio_plant_has_a_pattern_and_bodies_are_unique():
    ps = h.load_plants()
    assert len(ps) == 49 and len(h.plant_patterns(ps)) == 49
    ids = [b["id"] for b in h.BODIES]
    assert len(ids) == len(set(ids)) and {"new-albany", "jerome-township", "fayette-county"} <= set(ids)
    assert all(n.get("why") and n.get("name") for n in h.NOT_POSTED)


def test_write_outputs(tmp_path):
    plants = [{"id": "L100001083753", "name": "Neo Power Generation Facility", "county": "Licking"},
              {"id": "L100001083721", "name": "CPV Walker Energy Center", "county": "Fayette"}]
    rec = {**h.doc(BODY, "https://www.example.gov/a.pdf", "Agenda", "2026-11-03"), **h.findings(TEXT, {"L100001083753": [r"will-power"]}, ["L100001083721"])}
    bodies = [{"id": "test-body", "name": "Test County Commissioners", "county": "Fairfield", "reader": "pages", "state": "3 documents listed since 2024-01-01, 3 read"}]
    h.write_outputs(tmp_path, plants, bodies, [rec], "2024-01-01", "2026-12-10")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert data["by_plant"]["L100001083753"] == [0] and data["by_plant"]["L100001083721"] == []
    assert any(n["county"] == "Licking" and n["plants"] == ["L100001083753"] for n in data["not_posted"])
    md = (tmp_path / "local_records.md").read_text()
    assert "Neo Power Generation Facility (L100001083753)" in md


def test_pasted_double_address_is_cut():
    page = '<a href="https://www.jerometownship.org/wp-content/uploads/2025/06/062625-MM-Annual-Meeting-DRAFT.pdfhttps://www.jerometownship.org/wp-content/uploads/2025/06/062625-MM-Annual-Meeting-DRAFT.pdf">Minutes June 26, 2025</a>'
    docs = h.parse_links(page, "https://www.jerometownship.org/minutes/", BODY, "2025-01-01")
    assert [d["url"] for d in docs] == ["https://www.jerometownship.org/wp-content/uploads/2025/06/062625-MM-Annual-Meeting-DRAFT.pdf"]
