"""Offline tests for scopes/us-wv/harvest_local.py: date forms in West Virginia file names and link text, the link page
parser for each county site shape (Squarespace, Revize, WordPress, plain PHP), the text page reader's date, the findings
filter and the local_records.json contract. No network. Fixtures in tests/fixtures/harvest_local_west_virginia/ are saved
copies of the live pages (2026-12-08), trimmed to their agenda links."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-wv", "harvest_local")
FIX = Path(__file__).parent / "fixtures" / "harvest_local_west_virginia"


def rd(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


def body(id_, link):
    return {"id": id_, "name": id_, "county": "X", "reader": "linkpage", "link": link}


def test_date_of_forms():
    assert h.date_of("February 18th, 2025") == "2025-02-18" and h.date_of("August 26, 2026") == "2026-08-26"
    assert h.date_of("AGENDA_12-03-2026-revised.pdf") == "2026-12-03" and h.date_of("Special_Meeting_11.30.26.pdf") == "2026-11-30"
    assert h.date_of("26-1-13GCCMtgAgenda.pdf") == "2026-01-13" and h.date_of("260218-Agenda_001.pdf") == "2026-02-18"
    assert h.date_of("AGENDA December 10, 2026.pdf") == "2026-12-10" and h.date_of("nothing here") == ""


def test_tucker_squarespace_links():
    docs = h.parse_linkpage(rd("tucker_agendas.html"), "https://tuckercountycommission.com/agendas", body("tucker", r"agenda|minutes"))
    assert docs and docs[0]["url"] == "https://tuckercountycommission.com/s/260218-Agenda_001.pdf" and docs[0]["date"] == "2025-02-18"
    assert not any(d["url"].endswith(".xlsm") for d in docs)     # workbooks are not read
    assert all(d["kind"] == "agenda" for d in docs)


def test_monongalia_revize_links():
    docs = h.parse_linkpage(rd("monongalia_meetings.html"), "https://www.monongaliacounty.gov/commission/meeting_schedule/index.php",
                            body("monongalia", r"document_center/(Agenda|Minutes)"))
    assert len(docs) >= 20 and docs[0]["date"] == "2026-12-10" and "%20" in docs[0]["url"]
    assert any("WORK%20SESSION" in d["url"] for d in docs)


def test_mason_wordpress_drops_menu_files():
    docs = h.parse_linkpage(rd("mason_agenda.html"), "https://masoncountywv.gov/agenda/", body("mason", r"agenda|minutes|special[-_ ]meeting"))
    assert docs and all("homestead" not in d["url"] and "Legal" not in d["url"] for d in docs)
    assert any(d["date"] == "2026-12-03" for d in docs) and any(d["date"] == "2026-11-30" for d in docs)


def test_grant_relative_links():
    docs = h.parse_linkpage(rd("grant_agendas.html"), "https://www.grantcountywv.org/agencies/agendas/CommissionAgendas.php",
                            body("grant", r"agenda|minutes|mtg"))
    assert docs[0]["url"] == "https://www.grantcountywv.org/agencies/agendas/26-1-13GCCOrganizationalMtgAgenda.pdf" and docs[0]["date"] == "2026-01-13"


def test_text_page_reader_dates_the_page():
    class FakeNet:
        def page(self, url):
            return rd("wayne_agendas25.html")
    b = {"id": "wayne", "name": "Wayne County Commission", "county": "Wayne", "reader": "textpage",
         "pages": ["https://www.waynecountywv.org/agendas25.php"]}
    docs = h.list_textpage(FakeNet(), b, "2024-01-01")
    assert len(docs) == 1 and docs[0]["inline_text"] and docs[0]["kind"] == "agenda" and docs[0]["date"].startswith("202") and "jQuery" not in docs[0]["inline_text"]
    assert h.list_textpage(FakeNet(), b, "2027-01-01") == []


def test_findings_names_plants_and_leads():
    pats = {"L1": [r"\bfort martin\b"], "L2": []}
    f = h.findings("The Commission heard from Mon Power about the Fort Martin combined cycle plant of 1,200 MW. "
                   "A rezoning for the Ridgeline microgrid data center was tabled. The county paid the water bill for the courthouse annex.",
                   pats, ["L1", "L2"])
    assert f["named"] == ["L1"] and "Ridgeline" in f["leads"] and "Microgrid" in f["leads"] and f["nearby"] == ["L2"]
    assert any("rezon" in c for c in f["context"]) and len(f["sentences"]) == 2


def test_local_records_json_contract(tmp_path):
    plants = [{"id": "L1", "name": "Fort Martin power station", "county": "monongalia", "city": "Maidsville", "statuses": []},
              {"id": "L2", "name": "Wolf Summit Energy power station", "county": "harrison", "city": "", "statuses": []}]
    bodies = [{"id": "monongalia", "name": "Monongalia County Commission", "county": "Monongalia", "reader": "linkpage", "state": "1 read"}]
    rec = {"body": "monongalia", "url": "u", "title": "Agenda", "date": "2026-12-10", "kind": "agenda", "named": ["L1"], "leads": [],
           "nearby": [], "context": [], "sentences": ["Fort Martin combined cycle 1,200 MW."]}
    h.write_outputs(tmp_path, plants, bodies, [rec], "2024-01-01", "2026-12-08")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert data["by_plant"] == {"L1": [0], "L2": []}
    harrison = next(n for n in data["not_posted"] if n["county"] == "Harrison")
    assert harrison["plants"] == ["L2"] and harrison["contact"]
    md = (tmp_path / "local_records.md").read_text()
    assert "Fort Martin power station" in md and "Bodies a script did not read" in md


def test_not_posted_entries_say_what_to_do():
    assert all(n["why"] and n["contact"] and n["county"] for n in h.NOT_POSTED)
