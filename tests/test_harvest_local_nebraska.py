"""Offline tests for scopes/us-ne/harvest_local.py: CivicPlus Agenda Center pages, utility board index pages (OPPD, LES, NMPP Energy,
NPPD month pages), wrapped addresses, the sentence finder and the --match-only round trip. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ne", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_ne"


def test_agenda_center():
    cats = h.parse_agenda_center_cats((FX / "agenda_center_home.html").read_text())
    assert cats == {4: "Sarpy County Visitors Committee"} and not h.AC_BODY_RX.search(cats[4])
    rows = h.parse_agenda_center((FX / "agenda_center_rows.html").read_text(), "https://www.sarpy.gov", "2026-01-01", "Committee")
    assert rows and rows[0]["files"][0].startswith("https://www.sarpy.gov/AgendaCenter/ViewFile/Agenda/")
    assert h.parse_agenda_center((FX / "agenda_center_rows.html").read_text(), "https://www.sarpy.gov", "2027-01-01") == []
    assert h.AC_BODY_RX.search("City Council") and not h.AC_BODY_RX.search("Library Board")


def test_utility_index_pages():
    oppd = h.parse_links((FX / "oppd_committee.html").read_text(), "https://www.oppd.com/about/leadership/committee-meeting-agendas/")
    assert any("/media/" in x["url"] and "new-generation" in x["url"] for x in oppd)
    les = h.parse_links((FX / "les_board.html").read_text(), "https://www.les.com/company/board")
    assert les and all(x["url"].startswith("https://www.les.com/") for x in les)
    nmpp = h.parse_links((FX / "nmpp_board.html").read_text(), "https://www.nmppenergy.org/about/board-meetings")
    assert nmpp and all("/index.php/" not in x["url"] for x in nmpp)       # wrapped addresses are unwrapped
    assert h.unwrap("https://www.nmppenergy.org/index%2Ephp/https%3A//www.nmppenergy.org/sites/default/files/public-files/a.pdf") == \
        "https://www.nmppenergy.org/sites/default/files/public-files/a.pdf"
    nppd = h.parse_links((FX / "nppd_month.html").read_text(), "https://www.nppd.com/monthly-board-presentations/september-2026")
    assert any("FileDownload.aspx?Filename=Board/2026/" in x["url"] for x in nppd)


def test_nppd_subpages_newest_first():
    idx = ('<a href="/monthly-board-presentations/june-2026">June 2026</a><a href="/monthly-board-presentations/november-2026">November 2026</a>'
           '<a href="/monthly-board-presentations/december-2025">December 2025</a><a href="/about">About</a>')
    urls = h.parse_subpages(idx, "https://www.nppd.com/monthly-board-presentations", h.SUBPAGE_RX["nppd-board"])
    assert [u.rsplit("/", 1)[-1] for u in urls] == ["november-2026", "june-2026", "december-2025"]


def test_findings_and_match_only_round_trip(tmp_path, monkeypatch):
    pats = {"L100001048166": [r"princeton road"]}
    text = ("The Board approved a natural gas and fuel oil generating station at Princeton Road of 694 MW. Parking lot repairs were also discussed. "
            "Staff said Tenaska had asked about a Gage County data center needing 1,000 MW of generation.")
    f = h.findings(text, pats)
    assert f["named"] == ["L100001048166"] and "Tenaska" in f["leads"] and len(f["sentences"]) == 2
    rec = h.make_record("oppd-board", "2026-11-20", "Board agenda", "https://www.oppd.com/media/1/a.pdf", text, "read", pats)
    plants = [{"id": "L100001048166", "name": "Princeton Road Station", "county": "Lancaster"}]
    bodies = [{"id": "oppd-board", "name": "OPPD board", "state": "1 file read"}]
    by = h.write_outputs(tmp_path, bodies, [rec], plants, "2024-01-01", [], "2026-12-10")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert by["L100001048166"] == [0] and data["by_plant"]["L100001048166"] == [0] and data["not_posted"]
    assert "Princeton Road Station" in (tmp_path / "local_records.md").read_text()
    # build_state_brief.load_harvest reads the same shape
    import build_state_brief as bsb
    (tmp_path / "queues.json").write_text("{}")
    items, _ = bsb.load_harvest(tmp_path)
    assert "L100001048166" in items and "A local record is a lead" in items["L100001048166"][0][1]["task"]
