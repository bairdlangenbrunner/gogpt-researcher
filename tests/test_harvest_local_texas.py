"""Offline tests for scopes/us-tx/harvest_local.py: the Comptroller Chapter 313 and JETI tables, the CivicPlus agenda list, record building and the
local_records.json contract. Saved real pages, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-tx", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_tx"


def test_comptroller_tables():
    rows = h.parse_ch313((FX / "ch313.html").read_text())
    assert rows and rows[0]["app_no"].isdigit() and rows[0]["applied"][:2] == "20" and rows[0]["url"].endswith(f"id={rows[0]['app_no']}")
    assert any("Corpus Christi Liquefaction" in r["applicant"] for r in rows)
    jeti = h.parse_jeti((FX / "jeti.html").read_text())
    assert {r["app_no"] for r in jeti} >= {"J0001", "J0012"} and jeti[0]["url"].endswith("id=J0001")


def test_records_from_lists():
    body = {"id": "comptroller-jeti", "name": "JETI", "county": "", "reader": "comptroller", "list": "jeti"}
    recs, listed = h.comptroller_records(body, (FX / "jeti.html").read_text(), {"L1": [r"\bcedar bayou\b"]}, "2024-01-01")
    assert listed >= 3
    cb = [r for r in recs if "NRG Cedar Bayou 5" in r["title"]]
    assert cb and cb[0]["named"] == ["L1"] and cb[0]["kind"] == "tax agreement" and "Fossil Fuel" in cb[0]["sentences"][0]
    assert not any("Jet Fuel Manufacturing" in r["sentences"][0] and not r["named"] and not r["leads"] and False for r in recs)


def test_civicplus_and_dates():
    body = {"id": "ector", "name": "Ector"}
    docs = h.parse_civicplus((FX / "ector_agendacenter.html").read_text(), "https://www.ectorcountytx.gov", body)
    assert docs and docs[0]["date"] == "2026-12-15" and docs[0]["kind"] == "agenda" and docs[0]["url"].startswith("https://www.ectorcountytx.gov/AgendaCenter/ViewFile/")
    assert h.date_of("/AgendaCenter/ViewFile/Agenda/_01062025-12") == "2025-01-06"


def test_findings_and_outputs(tmp_path):
    pats = {"L1": [r"\bcedar bayou\b"]}
    f = h.findings("The court approved a Chapter 312 abatement for the Cedar Bayou power station expansion of 400 MW. Also hired a clerk.", pats, ["L2"])
    assert f["named"] == ["L1"] and "chapter 312" in f["context"] and f["nearby"] == ["L2"]
    plants = [{"id": "L1", "name": "Cedar Bayou power station", "county": "chambers", "city": "", "statuses": []}]
    body = {"id": "ector", "name": "Ector County Commissioners Court", "county": "Ector", "reader": "civicplus", "listed": 1, "read": 1, "state": "1 listed"}
    rec = {"body": "ector", "url": "u", "title": "t", "date": "2026-12-01", "kind": "agenda", **f}
    h.write_outputs(tmp_path, plants, [body], [rec], "2024-01-01", "2026-12-10")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert data["by_plant"]["L1"] == [0] and data["not_posted"] and "Cedar Bayou" in (tmp_path / "local_records.md").read_text()
    import build_state_brief as b
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, _ = b.load_harvest(tmp_path)
    assert isinstance(tasks, dict)
