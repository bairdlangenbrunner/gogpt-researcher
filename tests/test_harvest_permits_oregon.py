"""Offline tests for scopes/us-or/harvest_permits.py: the Your DEQ Online permit and notice parsers on saved JSON, the legacy air permit page, plant matching
(owner and city loose matches), and the contract test that the facilities.json it writes loads in data_center_fleets and build_state_brief. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-or", "harvest_permits")
L = load_scope_module("us-or", "or_lib")
FX = Path(__file__).parent / "fixtures" / "harvest_or"


def permits():
    return L.parse_permits(json.loads((FX / "ydo_permits.json").read_text())["list"])


def test_permit_rows():
    rows = {r["number"]: r for r in permits()}
    r = rows["25-0059-ST-01"]
    assert r["name"].startswith("Amazon Data Services") and r["type"] == "ACDP - Standard ACDP" and r["product"] == "air-nei"
    assert r["issued"].startswith("20") and r["rid"] and r["review"].startswith("https://ordeq-edms-public.govonlinesaas.com/pub/pub-rcd/permits/review/")
    assert L.parse_permits([{"product": "water", "permitNumber": "1"}]) == []
    assert L.parse_permits(None) == []


def test_notices_keep_dates_and_county():
    rows = L.parse_notices(json.loads((FX / "ydo_notices.json").read_text())["list"])
    assert len(rows) == 3 and rows[0]["business"] and rows[0]["deadline"][:2] == "20"
    assert rows[0]["county"] == "Benton" and h.air_notice(rows[0]) is True


def test_attachments_pick_the_permit_first():
    atts = L.parse_attachments([{"rid": 1, "name": "Cover letter", "fileName": "letter.pdf", "fileType": "application/pdf"},
                                {"rid": 2, "name": "Standard ACDP Permit", "fileName": "permit.pdf", "fileType": "application/pdf"},
                                {"rid": 3, "name": "Map", "fileName": "map.png", "fileType": "image/png"}])
    assert [a["rid"] for a in atts] == [1, 2]
    assert L.pick_attachments(atts, 1)[0]["rid"] == 2


def test_plant_matching():
    plants = {p["id"]: p for p in [{"id": k} for k in L.PLANTS]}
    assert len(L.PLANTS) == 10 and plants
    pw = {"name": "Port Westward Generating Plant", "number": "x", "city": "Clatskanie"}
    assert L.plant_of(pw) == "L100000402208"
    assert L.plant_of({"name": "Port Westward Unit 2", "number": "y"}) == "L100000409261"
    assert L.plant_of({"name": "Louisiana-Pacific Sawmill", "number": "z"}) == ""
    loose = L.loose_plants({"name": "Portland General Electric Company", "city": "Boardman", "type": "TV - Title V Permit"})
    assert {"L100000402206", "L100000402207"} <= set(loose)
    assert L.is_power({"name": "Amazon Data Services, Inc.", "type": "ACDP - Standard ACDP"})


def test_legacy_rows():
    rows = h.parse_legacy((FX / "legacy_pge.html").read_text(errors="ignore"))
    assert rows and rows[0]["url"].lower().endswith(".pdf") and rows[0]["source"][:2].isdigit()
    assert h.parse_legacy("<html></html>") == []


def test_efsc_list_and_project():
    page = ('<h2>Facilities Under Review</h2><a href="/energy/facilities/Pages/CGS.aspx">Carty Generating Station</a>'
            '<a href="/energy/facilities/Pages/EFSC-Project-Updates.aspx">Updates</a><h2>Facility Siting in Oregon</h2>')
    rows = h.parse_efsc_list(page)
    assert rows == [{"name": "Carty Generating Station", "url": "https://www.oregon.gov/energy/facilities/Pages/CGS.aspx"}]
    p = h.parse_efsc_project("<p>Under Review</p><p>The proposed energy facility would be a 450 megawatt natural gas combined cycle power plant near Boardman.</p>")
    assert "450 megawatt" in p["summary"] and p["gas_lines"]


def test_echo_rows():
    rows = h.parse_echo({"Results": {"Facilities": [{"AIRName": "PGE BOARDMAN", "AIRCity": "BOARDMAN", "AIRCounty": "MORROW", "AIRIDs": "OR000001 OR000002"}]}})
    assert rows[0]["afids"] == ["OR000001", "OR000002"] and rows[0]["city"] == "Boardman"
    assert h.parse_echo(None) == []


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    recs = permits()
    plants = [{"id": k, "name": v.get("name", k), "city": "", "county": "", "statuses": {"operating"}} for k, v in L.PLANTS.items()]

    def fake_docs(ydo, f, folder, limit):
        return [{"name": "permit", "url": f"https://example.org/{f['number']}.pdf", "date": "2026-01-01", "state": "read",
                 "facts": {"sizes": ["100 generators of 2,500 kW"], "equipment": []}}]
    hv = tmp_path / "batches" / "us-or" / "harvest"
    out = tmp_path / "permits"
    h.run(recs, [], [], [], plants, out, hv, ydo=None, docs_limit=1, unmatched_docs=2, stamp="2026-12-10", fetch_docs=fake_docs)
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    assert any("Amazon" in f["name"] for f in fac["unmatched"] + fac["matched"])
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    assert "Amazon" in (out / "_unmatched.md").read_text()
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-or"})
    assert sites is not None and any("Amazon" in s["name"] for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
