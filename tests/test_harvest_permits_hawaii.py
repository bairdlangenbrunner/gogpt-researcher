"""Offline tests for scopes/us-hi/harvest_permits.py: the Clean Air Branch notices table and the Wayback list of Administrative Records on saved pages, the
Environmental Notice entry reader, plant matching, and the contract test that facilities.json loads in data_center_fleets.facilities_from_harvest and the
harvest folder loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-hi", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_hi"


def test_parse_notices_table():
    ns = h.parse_notices((FX / "public_notices.html").read_text(errors="ignore"))
    assert [n["number"] for n in ns] == ["0934-01-CT", "0586-01-CT", "0754-01-CT"]
    n = ns[0]
    assert n["comments_due"] == "11/27/2026" and "Kalaheo" in n["text"] and n["docs"][0]["url"].endswith("0934-01-CT-Admin-Record.pdf")
    assert not h.is_power(n)  # a crushing plant is not power


def test_parse_cdx_keeps_recent_admin_records():
    rows = json.loads((FX / "cdx_admin_records.json").read_text())
    recs = h.parse_cdx(rows, 2024)
    assert recs and all(int(r["year"]) >= 2024 and r["url"].startswith("https://") for r in recs)
    assert any(r["number"] for r in recs)
    assert all("SIP" not in r["url"] for r in recs)
    n = h.admin_notice(recs[0])
    assert n["archived"] and n["docs"][0]["url"] == recs[0]["url"]


def test_ten_urls_and_entries():
    import datetime as dt
    urls = h.ten_urls("2026-11-01", dt.date(2026, 12, 10))
    assert [u[0] for u in urls] == ["2026-11-08", "2026-11-23", "2026-12-08"]
    assert urls[0][1].endswith("2026-11-08-TEN.pdf")
    text = ("Applicant: Hawaiian Electric Company. The draft environmental assessment describes six simple-cycle combustion turbines totaling 253 MW at the Waiau "
            "power station in Pearl City, Oahu, replacing steam units.\n\nThe school repairs a roof and replaces classroom windows for the department.")
    ents = h.parse_ten(text, "2026-12-08", urls[2][1])
    assert len(ents) == 1 and h.plant_of(ents[0]) == "L100000409249" and ents[0]["kind"] == "TEN"


def test_plant_match():
    n = {"title": "Draft permit Kahe", "text": "Hawaiian Electric requests a covered source permit change for Kahe units 1 to 6."}
    assert h.plant_of(n) == "L100000409250"
    j = {"title": "JERA Energy America notice", "text": "JERA proposes a 500 MW gas turbine plant at Kalaeloa."}
    assert h.plant_of(j) == "L100001083293"
    assert h.plant_of({"title": "Crusher", "text": "Ludwig Construction crushing plant Keaau"}) == ""


def test_run_and_contracts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    ns = h.parse_notices((FX / "public_notices.html").read_text(errors="ignore"))
    ns.append({"number": "0912-01-C", "kind": "CSP", "title": "Draft CSP 0912-01-C Pacific Digital data center", "link": "https://health.hawaii.gov/cab/files/2025/11/0912-01-C-Admin-Record.pdf",
               "date": "2025-11-01", "published": "2025-11", "comments_due": "12/01/2025", "permit": "0912-01-C",
               "text": "Pacific Digital data center, 12 diesel engine generators of 3,000 kW each, Located At: 91-1 Example Road, Kapolei, Island of Oahu",
               "docs": [{"name": "Administrative Record", "url": "https://health.hawaii.gov/cab/files/2025/11/0912-01-C-Admin-Record.pdf"}]})
    ns.append({"number": "0100-01-C", "kind": "CSP", "title": "Waiau", "link": h.NOTICES, "date": "", "published": "", "comments_due": "11/01/2026", "permit": "0100-01-C",
               "text": "Hawaiian Electric Waiau power station turbine permit change", "docs": []})
    plants = [{"id": "L100000409249", "name": "Waiau power station", "city": "Pearl City", "county": "Honolulu", "status": "operating", "owners": ""}]
    echo = [{"name": "EXAMPLE ELECTRIC", "street": "1 MAIN", "city": "Kapolei", "county": "Honolulu", "status": "Operating", "naics": "221112", "ids": ["HI0000001"], "registry_id": ""}]
    hv = tmp_path / "batches" / "us-hi" / "harvest"
    out = tmp_path / "permits"
    docs = lambda n, folder, limit: [{"name": "draft permit", "url": "https://health.hawaii.gov/x.pdf", "state": "read", "facts": {"sizes": ["3,000 kW"], "equipment": []}}]  # noqa: E731
    index = h.run(ns, echo, plants, out, hv, docs=2, max_doc_notices=5, stamp="2026-12-10", fetch_docs=docs)
    assert index["plants"]["L100000409249"]["notices"] == ["0100-01-C"]
    assert "CSP 0100-01-C" in (out / "L100000409249.md").read_text()
    assert "0912-01-C" in (out / "_unmatched.md").read_text() and "0934-01-CT" in (out / "_notices.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-hi"})
    assert sites is not None and any("data center" in json.dumps(s).lower() or "Pacific" in s["name"] for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
