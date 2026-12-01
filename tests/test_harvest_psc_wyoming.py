"""Offline tests for scopes/us-wy/harvest_psc.py on saved pages from the Docket Management System."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-wy", "harvest_psc")
FIX = Path(__file__).parent / "fixtures" / "harvest_psc_wy"


def page(name):
    return (FIX / name).read_text(errors="replace")


def test_results_rows():
    rows = h.parse_results(page("results.html"))
    assert len(rows) == 8
    assert rows[0]["record"] == "18279" and rows[0]["company"].startswith("Cheyenne Light")
    assert rows[0]["target"].endswith("dgDockets$ctl02$lnkDcktId")
    assert rows[1]["case_type"].startswith("Certificate of Public Convenience")


def test_detail_page():
    d = h.parse_detail(page("detail.html"))
    assert d["record"] == "18279" and d["docket_type"] == "E-Electric" and d["short"] == "CLFP TCAM"
    assert d["status"] == "Open" and d["caption"].startswith("IN THE MATTER OF THE APPLICATION OF CHEYENNE LIGHT")
    assert d["companies"] == [{"docket_number": "20003-281-EM-26", "company": "Cheyenne Light, Fuel and Power Co.", "filed": "2026-10-30"}]
    assert [(o["number"], o["issued"]) for o in d["orders"]] == [("31989", "2026-11-23"), ("31988", "2026-11-23")]
    assert d["orders"][0]["attachments"][0]["target"].endswith("rptAttachments$ctl00$OpenFile")
    assert d["attachments"][0]["name"] == "Application" and d["attachments"][0]["type"] == "APP"
    assert d["attachments"][0]["button"].endswith("gvDocketAttachments$ctl02$OpenFile")
    assert any(a["type"] == "CON" for a in d["attachments"])


def test_hidden_fields_and_attachment_name():
    f = h.hidden_fields(page("detail.html"))
    assert f.get("__VIEWSTATE") == "VS123"
    assert h.load_attachment_name(page("attachment_answer.html")).endswith("_Application.pdf")


def test_generation_filter_and_picks():
    d = h.parse_detail(page("detail.html"))
    assert not h.is_generation(d)
    gen = {"caption": "APPLICATION FOR A CERTIFICATE OF PUBLIC CONVENIENCE AND NECESSITY TO CONSTRUCT A 200 MW NATURAL GAS-FIRED GENERATING FACILITY", "short": "CPCN"}
    assert h.is_generation(gen)
    line = {"caption": "CPCN TO CONSTRUCT TWO NEW 230 KV TRANSMISSION LINES", "short": "Application for CPCN"}
    assert not h.is_generation(line)
    picked = h.pick_attachments(d["attachments"], 3)
    assert picked and all(not a["confidential"] and a["type"] not in ("CON", "COV", "PUN", "PETC") for a in picked)
    assert picked[0]["name"] == "Application"
