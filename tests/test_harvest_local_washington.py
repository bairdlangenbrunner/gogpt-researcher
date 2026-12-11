"""Offline tests for scopes/us-wa/harvest_local.py: the CivicWeb folder walk and the agenda link finder on saved pages, record findings for GEM plants
and data center leads, and the contract test that local_records.json loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-wa", "harvest_local", "wa_harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_wa"


def test_civic_date_and_agenda_link():
    assert h.civic_date("Regular Council - 07 Apr 2026 - Minutes - Pdf") == "2026-04-07"
    assert h.civic_date("Agenda") == ""
    link = h.agenda_link((FX / "city_home.html").read_text(encoding="utf-8"), "https://www.pasco-wa.gov/")
    assert link == "https://www.pasco-wa.gov/868/City-Council-Meetings-Agendas"
    assert h.agenda_link('<a href="https://other.example/agenda">Agenda</a>', "https://www.pasco-wa.gov/") == ""


def test_civicweb_walk(monkeypatch):
    pages = {"https://q.civicweb.net/filepro/documents/91": (FX / "civicweb_folders.html").read_text(encoding="utf-8"),
             "https://q.civicweb.net/filepro/documents/76491": (FX / "civicweb_docs.html").read_text(encoding="utf-8")}

    def fake_get(url, timeout=0):
        t = pages.get(url, "")
        return SimpleNamespace(status="200" if t else "404", text=t)

    monkeypatch.setattr(h, "get", fake_get)
    links = h.civicweb_links("https://q.civicweb.net/filepro/documents/91", 2024)
    assert links and all("/document/" in x["url"] and "?" not in x["url"] for x in links)
    assert links == sorted(links, key=lambda x: x["date"], reverse=True)


def test_findings_and_contract(tmp_path):
    import build_state_brief as b
    lib = h.lib
    plants = [{"id": "L100000402244", "name": "Mint Farm generating station", "owners": "", "city": "Longview", "county": "Cowlitz", "status": "operating"}]
    pats = lib.plant_patterns(plants, h.PLANT_EXTRA)
    text = ("The commission heard a request from VoltaGrid to install 14 gas generators for prime power at the Vantage Data Centers campus in Quincy. "
            "Puget Sound Energy asked for a new engine at the Mint Farm generating station in Longview, a plant of 319 MW.")
    rec = lib.make_record("quincy-council", "2026-12-05", "Special Council Agenda", "https://q.civicweb.net/document/208276", text, "read", pats, h.LEAD_TERMS)
    assert "L100000402244" in rec["named"] and any("VoltaGrid" in x for x in rec["leads"]) and rec["sentences"]
    hv = tmp_path / "batches" / "us-wa" / "harvest"
    bodies = [{"id": "quincy-council", "name": "Quincy city council", "county": "", "reader": "civicweb", "index": "x", "listed": 1, "read": 1, "state": "1 file"}]
    lib.write_local_outputs(hv, "Washington", bodies, [rec], plants, "2024-01-01", [], h.NOT_SCRIPTED, "2026-12-10")
    data = json.loads((hv / "local_records.json").read_text())
    assert {"bodies", "records", "by_plant", "not_read", "not_scripted"} <= set(data) and data["by_plant"]["L100000402244"] == [0]
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, loaded = b.load_harvest(hv)
    assert isinstance(tasks, dict)
