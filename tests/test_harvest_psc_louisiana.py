"""Offline tests for scopes/us-la/harvest_psc.py: LPSC docket search JSON, the docket page, the filing list, file addresses, the New Orleans
council docket pages, and the contract test that psc_dockets.json loads in build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-la", "harvest_psc")
lib = load_scope_module("us-la", "la_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_la"


def test_dates_and_search_rows():
    assert h.date_of("/Date(1796191200000)/") == "2026-12-02" and h.date_of("") == ""
    rows = json.loads((FX / "docket_search.json").read_text())["Data"]
    assert rows[0]["MatterNumber"].startswith("U-") and h.since_us("2024-01-01") == "1/1/2024"


def test_docket_page_and_filings():
    p = h.parse_docket_page((FX / "docket_details.html").read_text())
    assert p["docket"] == "U-37964" and p["status"] == "Open" and p["opened"] == "06/16/2026"
    assert "Entergy Louisiana" in p["description"] and "Interruptible" in p["synopsis"] and p["companies"]
    f = h.parse_filings(json.loads((FX / "docket_documents.json").read_text()))
    assert f[0]["files"][0]["name"].endswith(".pdf") and f[0]["date"]
    assert h.view_url("SGcx+xjnvZI=") == "https://lpscpubvalence.lpsc.louisiana.gov/portal/PSC/ViewFile?fileId=SGcx%2BxjnvZI%3D"
    assert h.parse_filings(None) == []


def test_council_pages():
    idx = h.parse_council_index((FX / "council_index.html").read_text())
    assert idx[0][0] == "UD-26-01" and idx[0][2].startswith("https://council.nola.gov/committees/")
    body, pdfs = h.parse_council_page((FX / "council_page.html").read_text(), "https://council.nola.gov/x")
    assert isinstance(body, str) and all(p["url"].startswith("https://council.nola.gov/") for p in pdfs)


def test_psc_outputs_load_in_build_state_brief(tmp_path):
    import build_state_brief as b
    plants = [{"id": "L100001042995", "name": "Franklin Farms power station"}]
    pats = lib.plant_patterns(plants, lib.PLANT_EXTRA)
    cache = tmp_path / "psc"
    d = {"docket": "U-37999", "matter_id": 1, "url": "https://lpscpubvalence.lpsc.louisiana.gov/portal/PSC/DocketDetails?docketId=1",
         "utility": "Entergy Louisiana, LLC", "filed": "03/01/2026", "status": "Open",
         "title": "Application for certification of the Franklin Farms Power Station, a combined cycle generating facility", "terms": ["text: combined cycle"],
         "filings": [{"date": "2026-03-01", "description": "Application", "url": "https://x/ViewFile?fileId=1", "state": "read", "file": "app.txt"}]}
    (cache / "U-37999").mkdir(parents=True)
    (cache / "U-37999" / "app.txt").write_text("The facility will be two 1,200 MW combined cycle blocks with GE 7HA.03 turbines, in service 2029. "
                                                "Retirement of Louisiana 2 is planned for 2030.")
    rec = lib.docket_record(d, cache)
    by_plant, unmatched = lib.write_psc_outputs(tmp_path, "Louisiana", "2024-01-01", ["combined cycle"], [rec], plants, pats, "2026-12-10")
    saved = json.loads((tmp_path / "psc_dockets.json").read_text())
    assert by_plant == {"L100001042995": ["U-37999"]} and unmatched == [] and saved["dockets"][0]["facts"]["megawatts"]
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100001042995" in tasks and "U-37999" in str(tasks["L100001042995"])


def test_search_terms_and_seeds_are_set():
    assert "Entergy Louisiana" in h.COMPANIES and "Cleco Power" in h.COMPANIES and "data center" in h.TERMS and "I-37764" in h.SEEDS
