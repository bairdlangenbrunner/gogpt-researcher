"""Offline tests for scopes/us-tn/harvest_permits.py and tdec_lib.py: the TDEC data viewer parsers on saved real pages (report page, a Kingston
search reply) and a permit page rebuilt from observed text, plant matching, the notice page parsers, and the contract test that facilities.json
loads in data_center_fleets.facilities_from_harvest and the harvest folder loads in build_state_brief.load_harvest. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-tn", "harvest_permits")
t = load_scope_module("us-tn", "tdec_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_tn"


def rd(name):
    return (FX / name).read_text(encoding="utf-8")


def test_report_rows_and_search():
    rows = t.parse_report_rows(rd("tdec_report.html"))
    assert len(rows) >= 10 and rows[0]["facility_id"] == "14-0016" and rows[0]["permit_id"]
    kin = t.parse_report_rows(rd("tdec_search_kingston.html"))
    assert any(r["permit_no"] == "981915" or r["permit_id"] == "98595" for r in kin)
    assert all("TENNESSEE VALLEY" in r["permittee"].upper() or "TVA" in r["permittee"].upper() for r in kin)


def test_permit_page():
    p = t.parse_permit_page(rd("tdec_permit_page.html"))
    assert p["permit_id"] and p["permittee"] and p["issued"] and p["documents"]
    assert all(d["url"].endswith(d["file_id"]) for d in p["documents"])


def test_match_and_power_like():
    cfg = h.PLANTS["L100001047059"]
    row = {"permittee": "Tennessee Valley Authority (TVA) - Kingston Fossil Plant", "facility": "", "county": "Roane", "category": "T5"}
    assert h.match_row(row, "L100001047059", cfg)
    other = dict(row, permittee="Kingston Dry Cleaners", county="Knox")
    assert not h.match_row(other, "L100001047059", cfg)
    assert h.power_like(row)
    assert not h.power_like({"permittee": "Acme Pumping Co", "category": "SM"})


def test_notice_parsers():
    page = ('<a href="/content/dam/tn/environment/air/documents/publicnotices/apc_ppo-kingston-fossil-pn-20261001.pdf">Kingston Fossil Plant</a>'
            '<a href="/content/dam/tn/environment/air/other.pdf">Other</a>')
    n = h.parse_tdec_notices(page)
    assert len(n) == 1 and n[0]["date"] == "2026-10-01" and n[0]["name"].lower().startswith("kingston")
    local = h.parse_local_notices('<a href="/DocumentCenter/View/123/Public-Notice-Draft-Permit-Colossus">Public Notice Draft Permit xAI Colossus</a>',
                                  "https://www.shelbytnhealth.com/310/Air")
    assert local and local[0]["url"].startswith("https://www.shelbytnhealth.com/DocumentCenter/View/123")


def test_run_and_contracts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    plants = [{"id": "L100001047059", "name": "Kingston Energy Complex", "city": "Kingston", "county": "Roane", "status": "operating", "owners": ""},
              {"id": "L100001047326", "name": "Colossus 1 power station", "city": "Memphis", "county": "Shelby", "status": "operating", "owners": ""}]
    rows = t.parse_report_rows(rd("tdec_search_kingston.html"))
    pdata = {r["permit_id"]: t.parse_permit_page(rd("tdec_permit_page.html")) for r in rows[:1]}
    hv = tmp_path / "batches" / "us-tn" / "harvest"
    out = tmp_path / "permits"
    notices = {"Shelby County Health Department": [{"date": "", "label": "Public notice", "url": "https://www.shelbytnhealth.com/DocumentCenter/View/1"}]}
    by_plant, unmatched = h.write_outputs(rows, pdata, notices, plants, out, hv, "2026-12-10")
    assert by_plant["L100001047059"] and not by_plant["L100001047326"]
    assert "Kingston" in (out / "L100001047059.md").read_text()
    assert "Shelby County Health Department" in (out / "L100001047326.md").read_text()
    assert "Public notice" in (out / "_notices.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-tn"})
    assert sites is not None
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
