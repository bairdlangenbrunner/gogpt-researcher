"""Offline tests for scopes/us-ne/harvest_psc.py (Nebraska Power Review Board): application titles, which applications count, page
sorting, the facts read from an application, plant matching and the saved-json round trip. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ne", "harvest_psc")
FX = Path(__file__).parent / "fixtures" / "harvest_ne"
T1 = "PRB-4061-G -- NPPD (1) (694 MW Nat Gas & Fuel Oil in Lancaster Co) Application"
T2 = "PRB-4021-4022-G (consolidated) --In re OPPD to Construct 675 MW in Cass - 225 MW in Sarpy"
T3 = "PRB-4089 -- NPPD (1) (27 miles 345 kV in Antelope & Holt Counties) Application"
T4 = "PRB-3740-G -- In re Grand Prairie Wind Order on OPPD's Petiton For Intervention"


def test_titles():
    a = h.parse_application_title(T1)
    assert (a["number"], a["utility"], a["mw"], a["fuel"], a["county"]) == ("PRB-4061-G", "NPPD", 694.0, "natural gas and fuel oil", "Lancaster")
    b = h.parse_application_title(T2)
    assert b["number"] == "PRB-4021-4022-G" and b["utility"] == "OPPD" and b["mws"] == [675.0, 225.0]


def test_only_thermal_generation_counts():
    ok = [h.is_gas_application(h.parse_application_title(t), t) for t in (T1, T2, T3, T4)]
    assert ok == [True, True, False, False]


def test_pages_sorted_into_applications_minutes_reports():
    pages = {"/agenda": (FX / "npr_agenda.html").read_text(), "/minutes-archive": (FX / "npr_minutes_archive.html").read_text(),
             "/": '<a href="/sites/default/files/doc/2026%20Load%20%26%20Capability%20Report%20%28FINAL%29.pdf">2026 Load and Capability Report</a>'
                  f'<a href="/sites/default/files/doc/{T1.replace(" ", "%20")}.pdf">{T1}</a>'}
    apps, minutes, reports, _ = h.parse_pages(pages)
    assert list(apps) == ["PRB-4061-G"]                       # the transmission applications on the agenda page are not generation
    assert any(m["date"] == "2026-10-21" for m in minutes.values())
    assert [r["year"] for r in reports.values()] == ["2026"]


def test_facts_and_matching():
    text = (FX / "prb_4061_text.txt").read_text()
    a = h.parse_application_title(T1)
    a.update({"title": T1, "url": "https://powerreview.nebraska.gov/x.pdf", "listed_on": "/agenda"})
    c = h.case_from_application(a, {"text": text})
    assert c["facts"] and c["docket"] == "PRB-4061-G"
    plants = [{"id": "L100001048166", "name": "Princeton Road Station", "city": "Hallam", "county": "Lancaster", "statuses": [], "name_words": h.words("Princeton Road Station")},
              {"id": "L100000407374", "name": "Turtle Creek power station", "city": "Springfield", "county": "Sarpy", "statuses": [], "name_words": h.words("Turtle Creek")}]
    by = h.match_all(plants, [c])
    assert by["L100001048166"] == ["PRB-4061-G"] and by["L100000407374"] == []
    d = h.case_from_application({**h.parse_application_title(T2), "title": T2, "url": "u", "listed_on": "wayback"}, None)
    assert h.match_all(plants, [d])["L100000407374"] == ["PRB-4021-4022-G"]     # 225 MW in Sarpy County is Turtle Creek


def test_write_and_match_only_round_trip(tmp_path):
    a = h.parse_application_title(T1)
    a.update({"title": T1, "url": "https://powerreview.nebraska.gov/x.pdf", "listed_on": "/agenda"})
    c = h.case_from_application(a, {"text": (FX / "prb_4061_text.txt").read_text()})
    plants = [{"id": "L100001048166", "name": "Princeton Road Station", "city": "Hallam", "county": "Lancaster", "statuses": [], "name_words": h.words("Princeton Road Station")}]
    by = h.match_all(plants, [c])
    h.write_outputs(tmp_path, plants, [c], by, [{"name": "n", "how": "read", "url": "u"}], "2026-12-10", 2023)
    data = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert data["dockets"][0]["matched"][0]["plant_id"] == "L100001048166" and "text_blob" not in data["dockets"][0]
    assert "PRB-4061-G" in (tmp_path / "psc_dockets.md").read_text()
    # build_state_brief.load_harvest reads the same file
    import build_state_brief as bsb
    items, _ = bsb.load_harvest(tmp_path)
    assert "L100001048166" in items and "PRB-4061-G" in items["L100001048166"][0][1]["task"]
