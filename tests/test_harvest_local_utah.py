"""Offline tests for scopes/us-ut/harvest_local.py: the statewide Public Notice Website search answer and notice
page, the AgendaCenter listing, finding sentences with plant and lead names, and the local_records.json contract.
No network. Fixtures in tests/fixtures/harvest_local_utah/ are saved answers from 2026-12-01."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ut", "harvest_local")
FIX = Path(__file__).parent / "fixtures" / "harvest_local_utah"
PLANTS = [{"id": "L1", "name": "Novva Utah Data Center power station", "county": "Utah", "statuses": []}]


def test_parse_pmn_results_rows_and_attachments():
    rows = h.parse_pmn_results((FIX / "pmn_results.html").read_text())
    assert len(rows) == 4
    r = rows[0]
    assert r["id"].isdigit() and r["date"].startswith("2026-12") and r["entity"] and r["body"]
    withfile = next(x for x in rows if x["files"])
    assert withfile["files"][0]["url"].startswith("https://www.utah.gov/pmn/files/")
    assert h.next_rows((FIX / "pmn_results.html").read_text()) == [25]


def test_notice_text_is_the_agenda_block():
    t = h.parse_notice_text((FIX / "pmn_notice.html").read_text())
    assert "Data Center" in t and "Description/Agenda" not in t


def test_agendacenter_listing():
    docs = h.parse_agendacenter((FIX / "agendacenter.html").read_text(), h.BODIES[1])
    assert docs and all(d["url"].startswith("https://www.cedarcityut.gov/AgendaCenter/ViewFile/") and d["date"] for d in docs)


def test_findings_names_plants_and_leads_without_substring_traps():
    pats = h.plant_patterns(PLANTS)
    f = h.findings("The council reviewed the Novva data center and a surveyor report. Aligned Data Centers asked about natural gas generators.",
                   pats, ["L1"])
    assert "novva" in f["leads"] and "aligned" in f["leads"] and "veyo" not in f["leads"]
    assert f["sentences"]
    assert h.findings("Clay Tolbert is the City Surveyor and attended the meeting.", pats, [])["leads"] == []


def test_pmn_county_blank_gives_no_nearby_plants():
    f = h.findings("A data center rezoning is on the agenda.", {}, [])
    assert f["nearby"] == []


def test_write_outputs_contract(tmp_path):
    rec = {"body": "pmn", "url": "u", "title": "t", "date": "2026-12-09", "kind": "agenda", "item": "", "named": ["L1"], "leads": ["qts"],
           "nearby": [], "context": ["rezon"], "sentences": ["QTS asked for a rezone."], "entity": "Tooele", "public_body": "Planning Commission"}
    bodies = [{"id": "pmn", "name": "pmn", "county": "", "reader": "pmn", "state": "1 documents listed"}]
    h.write_outputs(tmp_path, PLANTS, bodies, [rec], "2025-01-01", "2026-12-01")
    d = json.loads((tmp_path / "local_records.json").read_text())
    assert d["by_plant"] == {"L1": [0]} and d["records"][0]["leads"] == ["qts"] and d["not_posted"]
    assert "Millard" in (tmp_path / "local_records.md").read_text()
