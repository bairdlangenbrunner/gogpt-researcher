"""Offline tests for scopes/us-in/harvest_local.py: meeting dates, the CivicPlus AgendaCenter listing, what a
document says about a plant or a data center, the body and wall lists, and the contract test that the files it
writes load in build_state_brief. No network. Names of people are placeholders."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-in", "harvest_local")
BODY = {"id": "porter-county", "name": "Porter County", "county": "Porter", "reader": "agendacenter", "site": "https://www.portercountyin.gov"}

LISTING = (
    '<table><tr id="row2267"><td><h4><a href="/AgendaCenter/ViewFile/Agenda/_12082026-2267" aria-describedby="h4Commissioners">'
    'Board of Commissioners Dec 8, 2026</a></h4></td>'
    '<td><a href="/AgendaCenter/ViewFile/Agenda/_12082026-2267">Agenda</a> '
    '<a href="/AgendaCenter/ViewFile/Minutes/_12082026-2267">Minutes</a> '
    '<a href="/AgendaCenter/ViewFile/Agenda/_12082026-2267?packet=true">Packet</a></td>'
    '<td id="_12082026-2267"></td></tr></table>')

TEXT = ("The Council heard a request for a tax abatement from Lavender Fields Holdings LLC for a data center campus in Michigan City. "
        "The generating station near the river will add 66 diesel backup generators. "
        "The council approved the minutes of the last meeting. "
        "A statement of benefits for an economic revitalization area was filed by Amazon Data Services.")


def test_dates_from_file_names_and_titles():
    assert h.date_of("/AgendaCenter/ViewFile/Agenda/_12082026-2267") == "2026-12-08"
    assert h.date_of("Agenda-9-2-2026.pdf") == "2026-09-02"
    assert h.date_of("https://laporteco.in.gov/wp-content/uploads/2026/05/Agenda-5-20-2026.pdf") == "2026-05-20"
    assert h.date_of("Approved 6.15.2026 Commissioners Meeting minutes") == "2026-06-15"
    assert h.date_of("no date here") == ""


def test_agendacenter_listing_gives_agenda_and_minutes_links():
    docs = h.parse_agendacenter(LISTING, BODY)
    assert {d["kind"] for d in docs} >= {"agenda", "minutes"}
    assert all(d["date"] == "2026-12-08" and d["url"].startswith("https://www.portercountyin.gov/AgendaCenter/ViewFile/") for d in docs)


def test_findings_name_leads_and_context_words():
    f = h.findings(TEXT, {}, ["L100000000001"])
    assert "Lavender Fields (Project Maize)" in f["leads"] and "Amazon Data Services" in f["leads"]
    assert any("diesel backup generators" in s for s in f["sentences"])
    assert not any("approved the minutes" in s for s in f["sentences"])
    assert "tax abatement" in f["context"] and f["nearby"] == ["L100000000001"]


def test_plant_names_need_a_plant_word():
    plants = [{"id": "L100000103893", "name": "Petersburg Generating Station", "city": "", "county": "Pike", "statuses": {"construction"},
               "placeholder": False, "name_words": {"petersburg"}}]
    pats = h.plant_patterns(plants)
    f = h.findings("The Petersburg generating station will convert two units to natural gas. The city of Petersburg held a parade.", pats, [])
    assert f["named"] == ["L100000103893"] and len(f["sentences"]) == 1


def test_bodies_and_walls_are_complete():
    ids = [b["id"] for b in h.BODIES]
    assert len(ids) == len(set(ids)) and len(ids) >= 30
    assert {"porter-county", "la-porte-county", "boone-county", "st-joseph-county", "allen-county"} <= set(ids)
    assert all(b["reader"] in h.LISTERS for b in h.BODIES)
    assert all(n.get("why") and n.get("county") for n in h.NOT_POSTED)
    assert all(h.re.compile(rx) for rx in h.LEADS.values())
    assert "Hendricks" in " ".join(n["county"] for n in h.NOT_POSTED) and "Marion" in " ".join(n["county"] for n in h.NOT_POSTED)


def test_write_outputs_load_in_build_state_brief(tmp_path):
    plants = [{"id": "L100000000001", "name": "Test Plant", "city": "", "county": "Porter", "statuses": ["operating"]}]
    bodies = [{**{k: BODY[k] for k in ("id", "name", "county", "reader")}, "index": BODY["site"], "state": "read, 1 documents"}]
    rec = {**h.doc(BODY, "https://www.portercountyin.gov/AgendaCenter/ViewFile/Agenda/_12082026-2267", "Agenda", "2026-12-08"), **h.findings(TEXT, {}, [])}
    h.write_outputs(tmp_path, plants, bodies, [rec], "2024-01-01", "2026-12-10")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert set(data) == {"generated", "since", "bodies", "records", "by_plant", "not_posted"}
    assert data["by_plant"] == {"L100000000001": []} and len(data["not_posted"]) == len(h.NOT_POSTED)
    md = (tmp_path / "local_records.md").read_text()
    assert "Indiana local planning" in md and "Lavender Fields" in md
    import build_state_brief as b
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, d = b.load_harvest(tmp_path)
    assert isinstance(tasks, dict)
