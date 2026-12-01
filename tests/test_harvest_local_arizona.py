"""Offline tests for scopes/us-az/harvest_local.py, on saved AgendaCenter and Legistar responses."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

H = load_scope_module("us-az", "harvest_local")
FIX = Path(__file__).parent / "fixtures" / "harvest_local_arizona"
BODY = {"id": "pinal", "name": "Pinal County", "site": "https://www.pinal.gov", "county": "Pinal", "reader": "agendacenter"}


def test_parse_agendacenter_rows():
    docs = H.parse_agendacenter((FIX / "agendacenter_pinal.html").read_text(), BODY)
    assert docs and all(d["url"].startswith("https://www.pinal.gov/AgendaCenter/ViewFile/") for d in docs)
    assert all(len(d["date"]) == 10 and d["date"][:2] == "20" for d in docs)
    assert {d["kind"] for d in docs} <= {"agenda", "minutes", "packet"}


def test_date_and_kind():
    assert H.date_of("Agenda_11182026.pdf") == "2026-11-18"
    assert H.date_of("Board meeting January 8, 2025") == "2025-01-08"
    assert H.kind_of("Staff Report") == "packet" and H.kind_of("Meeting Minutes") == "minutes"


class FakeNet:
    def __init__(self):
        self.calls = []

    def json(self, url, params=None):
        self.calls.append(url)
        if url.endswith("/Events"):
            return json.loads((FIX / "mesa_events.json").read_text())
        return json.loads((FIX / "mesa_items.json").read_text())


def test_list_legistar_keeps_files_and_relevant_items():
    body = {"id": "mesa", "name": "City of Mesa", "client": "mesa", "body_ids": [138]}
    docs = H.list_legistar(FakeNet(), body, "2026-10-01", "2026-12-01")
    assert docs and all(d["body"] == "mesa" for d in docs)
    assert any(d["kind"] in ("agenda", "minutes") for d in docs)


def test_findings_names_lead_and_plant():
    plants = [{"id": "G1", "name": "Redhawk Power Plant", "county": "Maricopa"}]
    pats = H.plant_patterns(plants)
    text = ("The commission heard the rezoning for Project Baccara, a 702 MW data center campus with aeroderivative turbines. "
            "Staff also noted the Redhawk plant interconnection. Nothing else was discussed at length on the consent agenda.")
    f = H.findings(text, pats, ["G1", "G2"])
    assert f["leads"] == ["Project Baccara"] and f["named"] == ["G1"] and f["sentences"]
    assert "rezon" in f["context"]


def test_not_posted_each_has_reason_and_contact():
    assert H.NOT_POSTED and all(n["why"] and n["contact"] and n["county"] for n in H.NOT_POSTED)


def test_write_outputs(tmp_path):
    plants = [{"id": "G1", "name": "Redhawk Power Plant", "county": "Maricopa"}]
    rec = {"body": "pinal", "url": "https://www.pinal.gov/x", "title": "t", "date": "2026-01-01", "kind": "agenda", "item": "",
           "named": ["G1"], "leads": [], "nearby": [], "context": [], "sentences": ["Redhawk is a power plant."]}
    bodies = [{"id": "pinal", "name": "Pinal County", "county": "Pinal", "reader": "agendacenter", "state": "1 listed"}]
    H.write_outputs(tmp_path, plants, bodies, [rec], "2024-01-01", "2026-12-01")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert data["by_plant"]["G1"] == [0] and data["not_posted"]
    assert "Redhawk" in (tmp_path / "local_records.md").read_text()
