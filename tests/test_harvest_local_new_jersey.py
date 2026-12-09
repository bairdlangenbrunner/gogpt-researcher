"""Offline tests for the shared local record readers (scopes/us-nj/njde_lib.py) and scopes/us-nj/harvest_local.py: index link parsing, record
findings, and the contract test that local_records.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-nj", "harvest_local")
import njde_lib as lib  # noqa: E402

INDEX = """<html><body>
<a href="/AgendaCenter/ViewFile/Agenda/_12112026-1278">Agenda December 11 2026</a>
<a href="/AgendaCenter/ViewFile/Agenda/_01152022-900">Agenda 2022</a>
<a href="/DocumentCenter/View/55/Minutes-2026-11-20.pdf">Minutes 11/20/2026</a>
<a href="/AgendaCenter/Archive">Agenda archive</a>
<a href="https://other.example.com/x.pdf">Elsewhere</a>
</body></html>"""


def test_parse_links_and_sub_index():
    links = lib.parse_links(INDEX, "https://www.millvillenj.gov/agendacenter", 2024)
    urls = [x["url"] for x in links]
    assert "https://www.millvillenj.gov/AgendaCenter/ViewFile/Agenda/_12112026-1278" in urls
    assert not any("_01152022" in u for u in urls)
    assert lib.sub_index_links(INDEX, "https://www.millvillenj.gov/agendacenter") == ["https://www.millvillenj.gov/AgendaCenter/Archive"]


def test_findings_name_plants_and_leads():
    plants = [{"id": "L100000402217", "name": "PSEG Sewaren generating station", "owners": "", "city": "Sewaren", "county": "Middlesex", "status": ""}]
    pats = lib.plant_patterns(plants, h.PLANT_EXTRA)
    text = ("The planning board heard the application of DataOne for 32 natural gas engines of 2.5 MW each at the Vineland data center site. "
            "A letter from PSEG about the Sewaren generating station combined cycle project was received. The board adjourned.")
    f = lib.findings(text, pats, h.LEAD_TERMS)
    assert f["named"] == ["L100000402217"] and any("DataOne" in x for x in f["leads"]) and len(f["sentences"]) == 2


def test_write_outputs_contract(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100000402217", "name": "PSEG Sewaren generating station", "owners": "", "city": "", "county": "", "status": ""}]
    pats = lib.plant_patterns(plants, h.PLANT_EXTRA)
    rec = lib.make_record("vineland-planning", "2026-12-01", "Agenda", "https://www.vinelandcity.org/a.pdf",
                          "A letter about the Sewaren generating station combined cycle plant arrived at the board.", "read", pats, h.LEAD_TERMS)
    bodies = [{"id": "vineland-planning", "name": "Vineland planning board", "county": "", "reader": "index", "index": "", "listed": 1, "read": 1, "state": "1 file"}]
    hv = tmp_path / "harvest"
    by_plant = lib.write_local_outputs(hv, "New Jersey", bodies, [rec], plants, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-09")
    assert by_plant["L100000402217"] == [0]
    saved = json.loads((hv / "local_records.json").read_text())
    assert {"bodies", "records", "by_plant"} <= set(saved)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert "L100000402217" in tasks and "Vineland planning board" in tasks["L100000402217"][0][1]["task"]
    # match-only path: rescan from the saved record sentences
    bodies2, records2 = lib.from_saved(saved, tmp_path / "cache", pats, h.LEAD_TERMS)
    assert len(records2) == 1 and records2[0]["named"] == ["L100000402217"]
