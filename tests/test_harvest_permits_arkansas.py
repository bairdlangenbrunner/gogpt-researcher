"""Offline tests for scopes/us-ar/harvest_permits.py: the DEQ Permit Data System, applications,
draft list and SEEK notice parsers, and plant matching. Saved sample pages, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ar", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_ar"


def test_pds_rows():
    html = (FX / "pds_sample.html").read_text()
    rows = h.parse_pds(html)
    assert h.total_found(html) == 231
    assert len(rows) == 20
    tv = [r for r in rows if r["permit"] == "0279-AOP-R0"][0]
    assert tv["afin"] == "26-00077" and tv["media"] == "Air" and tv["type"] == "Title V" and tv["status"] == "Voided"
    assert tv["pdf"] == "https://adeq.state.ar.us/downloads/WebDatabases/PermitsOnline/Air/0279-AOP-R0.pdf"
    assert tv["county"] == "GARLAND" and "ALUMINUM" in tv["sic"]


def test_applications_rows():
    rows = h.parse_apps((FX / "apps_sample.html").read_text())
    assert len(rows) == 4
    r = rows[0]
    assert r["afin"] == "30-00011" and r["facility"] == "Entergy Arkansas/Lk Catherine"
    assert r["county"] == "Hot Spring" and r["naics"] == "221112"
    assert r["permit"] == "1717-AOP-R1" and r["request"] == "Significant Modification"
    assert r["received"] == "09/07/2000" and r["final"] == "05/08/2001" and r["psd"] == "No" and r["status"] == "Issued"
    assert "Nox" in r["description"]


def test_draft_rows():
    rows = h.parse_drafts((FX / "draft_sample.html").read_text())
    assert len(rows) >= 2
    r = rows[0]
    assert r["afin"] == "14-00040" and r["date"] == "11/13/2026"
    assert r["permits"][0].endswith("/AirDrafts/0982-AOP-R12.pdf") and len(r["permits"]) == 2
    assert "Title V Renewal" in r["description"] and r["submission"] == "HQH-65AJ-PGVW7"


def test_seek_notices():
    rows = h.parse_seek(json.loads((FX / "seek_notices.json").read_text()))
    assert len(rows) == 3
    assert rows[0]["applicant"] == "TEXAS EASTERN TRANSMISSION, LP" and rows[0]["county"] == "Lonoke"
    assert rows[0]["air"] is False and rows[0]["end"] == "2026-12-11"
    assert h.parse_seek(None) == []


def test_matching_and_power_filter():
    r = {"facility": "Entergy Arkansas/Lk Catherine", "description": "", "naics": "221112", "sic": ""}
    assert h.matches("L100000401910", r)
    assert not h.matches("L100000401718", r)
    assert h.matches("L100000401717", {"facility": "AECC - Harry L. Oswald Generating Station", "description": ""})
    assert h.is_power(r) and not h.is_power({"facility": "Piggly Wiggly", "naics": "44611", "sic": "5912"})
    assert not h.matches("L100001063430", r)  # IRP placeholders have no site and no name pattern


def test_newest_permit_per_base():
    rows = [{"permit": "1717-AOP-R9", "pdf": "u9"}, {"permit": "1717-AOP-R10", "pdf": "u10"},
            {"permit": "0263-AOP-R17", "pdf": "v17"}, {"permit": "0001-A", "pdf": ""}]
    got = [r["pdf"] for r in h.newest_permits(rows, 5)]
    assert "u10" in got and "u9" not in got and "v17" in got


def test_doc_facts():
    text = "The facility will operate one combustion turbine rated at 446 MW.\nModel: General Electric 7FA.03.\n"
    f = h.doc_facts(text)
    assert any("446 MW" in x for x in f["sizes"])


def test_unmatched_list_keeps_air_rows_only():
    assert h.is_air({"source": "PDS", "media": "Air-Incinerator"}) and h.is_air({"source": "applications"})
    assert not h.is_air({"source": "PDS", "media": "Haz Waste EPAID"})
