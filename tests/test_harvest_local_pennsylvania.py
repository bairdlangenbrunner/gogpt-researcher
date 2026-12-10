"""Offline tests for scopes/us-pa/harvest_local.py: date forms in Pennsylvania file names and link text, the link page parser for the
county site shapes (Beaver County and Indiana County), the Legistar calendar rows (Lackawanna), the Agenda Center rows (Luzerne), the
findings filter and the local_records.json contract. No network. Fixtures in tests/fixtures/harvest_pa/ are saved copies of the
live pages (2026-12-10), trimmed to their agenda links."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-pa", "harvest_local")
FIX = Path(__file__).parent / "fixtures" / "harvest_pa"


def rd(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


def body(id_, link=r"agenda|minutes"):
    return {"id": id_, "name": id_, "county": "X", "reader": "linkpage", "link": link, "site": "https://example.test"}


def test_date_of_forms():
    assert h.date_of("October-28-2026-Minutes.pdf") == "2026-10-28" and h.date_of("PUBLIC MEETING AGENDA - 11/19/2026") == "2026-11-19"
    assert h.date_of("102226-AGENDA.pdf") == "2026-10-22" and h.date_of("260218-Agenda.pdf") == "2026-02-18" and h.date_of("nothing here") == ""


def test_beaver_links():
    docs = h.parse_linkpage(rd("beaver_agendas.html"), "https://www.beavercountypa.gov/departments/board-of-commissioners/agendas", body("beaver"))
    assert docs and docs[0]["url"].startswith("https://www.beavercountypa.gov/getmedia/") and docs[0]["date"] == "2026-11-19"
    assert any(d["date"] == "2026-10-22" for d in docs) and all(d["kind"] == "agenda" for d in docs)


def test_indiana_links():
    docs = h.parse_linkpage(rd("indiana_meetings.html"), "https://www.indianacountypa.gov/departments/commissioners/meetings-and-more/", body("indiana"))
    assert docs[0]["url"].endswith("October-28-2026-Minutes.pdf") and docs[0]["date"] == "2026-10-28" and docs[0]["kind"] == "minutes"


def test_legistar_calendar_rows():
    docs = h.parse_legistar(rd("legistar_calendar.html"), "https://lackawanna.legistar.com/Calendar.aspx", {"id": "lackawanna", "name": "Lackawanna"})
    assert len(docs) == 2 and docs[0]["date"] == "2026-12-02" and docs[0]["kind"] == "agenda" and "View.ashx?M=A" in docs[0]["url"]
    assert not any("M=IC" in d["url"] for d in docs)


def test_agendacenter_rows():
    docs = h._az.parse_agendacenter(rd("agendacenter_page.html"), {"id": "luzerne", "site": "https://www.luzernecounty.org", "name": "Luzerne"})
    assert docs[0]["url"] == "https://www.luzernecounty.org/AgendaCenter/ViewFile/Agenda/_11182026-5035" and docs[0]["date"] == "2026-11-18"


def test_findings_names_plants_and_leads():
    pats = {"L1": [r"\bhomer city\b"], "L2": []}
    f = h.findings("The Commissioners heard about the Homer City redevelopment, a 4,500 MW gas fired power plant campus. "
                   "A rezoning for the Zediker data center was tabled. The county paid the water bill for the courthouse annex.",
                   pats, ["L1", "L2"])
    assert f["named"] == ["L1"] and "Zediker" in f["leads"] and f["nearby"] == ["L2"]
    assert any("rezon" in c for c in f["context"]) and len(f["sentences"]) == 2
    assert "battery" not in h.STRONG.pattern


def test_local_records_json_contract(tmp_path):
    plants = [{"id": "L1", "name": "Homer City Generating Station", "county": "indiana", "city": "Homer City", "statuses": []},
              {"id": "L2", "name": "Project Hummingbird power station", "county": "greene", "city": "", "statuses": []}]
    bodies = [{"id": "indiana", "name": "Indiana County Commissioners", "county": "Indiana", "reader": "linkpage", "state": "1 read"}]
    rec = {"body": "indiana", "url": "u", "title": "Minutes", "date": "2026-10-28", "kind": "minutes", "named": ["L1"], "leads": [],
           "nearby": [], "context": [], "sentences": ["Homer City gas fired power plant 4,500 MW."]}
    h.write_outputs(tmp_path, plants, bodies, [rec], "2025-01-01", "2026-12-10")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert data["by_plant"] == {"L1": [0], "L2": []}
    greene = next(n for n in data["not_posted"] if n["county"] == "Greene")
    assert greene["plants"] == ["L2"] and greene["contact"]
    md = (tmp_path / "local_records.md").read_text()
    assert "Homer City Generating Station" in md and "Bodies a script did not read" in md


def test_not_posted_entries_say_what_to_do():
    assert all(n["why"] and n["contact"] and n["county"] for n in h.NOT_POSTED)


def test_generic_plant_names_need_a_second_word():
    plants = [{"id": "L1", "name": "Lackawanna energy center", "county": "lackawanna", "city": "", "statuses": []},
              {"id": "L2", "name": "Homer City Generating Station", "county": "indiana", "city": "", "statuses": []}]
    pats = h.pa_patterns(plants)
    f = h.findings("The Lackawanna County Commissioners approved a 20 MW power plant grant. Homer City will build 4,500 MW of gas fired generation.", pats, [])
    assert f["named"] == ["L2"]
    f = h.findings("The Lackawanna Energy Center filed a 20 MW power plant application.", pats, [])
    assert f["named"] == ["L1"]
