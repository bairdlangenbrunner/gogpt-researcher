"""Offline tests for scopes/us-id/harvest_permits.py: the DEQ issued-permits table, the LEIA folder listing, the notice posts and the ECHO
parsers, plant matching, and the contract test that the facilities.json it writes loads in data_center_fleets and build_state_brief.
Saved sample pages, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-id", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_id"


def issued():
    return h.parse_issued((FX / "issued_table.html").read_text())


def test_issued_rows():
    rows = {r["number"]: r for r in issued()}
    q = rows["P-2026.0025"]
    assert q["permittee"].startswith("QLEVR Data Centers") and q["type"] == "Air - PTC" and q["folders"] == ["5705"]
    assert h.iso(q["effective"]) == "2026-11-12"
    assert rows["T1-2019.0036"]["expiration"] == "2025 February 27"
    direct = [r for r in rows.values() if r["direct"]]
    assert direct and all("/document/download/" in u for r in direct for u in r["direct"])


def test_air_filter_and_matching():
    air = [h.facility(r) for r in issued() if h.AIR_TYPES.match(r["type"])]
    assert not any("Rock Crusher" in f["type"] for f in air)
    by = {f["number"]: f for f in air}
    assert h.plant_of("x", "P-2025.0035", by["P-2025.0035"]) == "L100000402007"
    assert h.plant_of("Rathdrum Power, LLC, Rathdrum", "P-2014.0014", by["P-2014.0014"]) == "L100000401736"
    assert h.is_power(by["P-2026.0025"]) and h.city_of("Idaho Power Co - Bennett Mountain, Mountain Home, Idaho") == ("Mountain Home", "Elmore")
    assert h.plant_of("Louisiana-Pacific Corp. Bonners Ferry", "", by.get("P-030105")) == ""


def test_leia_folder_listing():
    docs = h.parse_folder(json.loads((FX / "leia_folder_5705.json").read_text()))
    assert len(docs) == 3 and docs[0]["id"] == 25563
    pick = h.pick_doc_list(docs, 2)
    assert "Permit" in pick[0]["title"] and "Letter" not in pick[0]["title"]
    assert not any("Letter" in d["title"] for d in pick)
    assert h.doc_url(25563).endswith("/api/document/download/25563")


def test_notices_keep_air_permits_only():
    posts = [{"id": 1, "date": "2026-10-01T09:00:00", "link": "https://www.deq.idaho.gov/a/", "title": {"rendered": "DEQ seeks comment on draft permit to construct for Example Power"}},
             {"id": 2, "date": "2026-10-02T09:00:00", "link": "https://www.deq.idaho.gov/b/", "title": {"rendered": "DEQ encourages ongoing air quality improvement efforts"}},
             {"id": 3, "date": "2026-10-03T09:00:00", "link": "https://www.deq.idaho.gov/c/", "title": {"rendered": "DEQ seeks comment on draft reuse permit for city of Filer"}}]
    rows = h.parse_notices(posts)
    assert len(rows) == 1 and rows[0]["links"][0]["url"].endswith("/a/") and rows[0]["date"] == "2026-10-01"
    assert h.parse_notices(None) == []


def test_echo_rows():
    rows = h.parse_echo(json.loads((FX / "echo_page.json").read_text()))
    assert rows and rows[0]["afids"][0].startswith("ID0000")
    assert h.parse_echo(None) == []


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    plants = [{"id": "L100000402007", "name": "Bennett Mountain power station", "city": "Mountain Home", "county": "Elmore", "statuses": {"operating"}}]
    echo = h.parse_echo(json.loads((FX / "echo_page.json").read_text()))

    def fake_docs(fac, folder):
        return [{"name": "permit", "url": f"https://www2.deq.idaho.gov/admin/LEIA/api/document/download/{fac['number']}", "state": "read",
                 "facts": {"sizes": ["nine engines of 18 MW"], "equipment": []}}]
    hv = tmp_path / "batches" / "us-id" / "harvest"
    out = tmp_path / "permits"
    index = h.run(issued(), [], echo, plants, out, hv, docs_per=True, unmatched_docs=3, stamp="2026-12-09", fetch_docs=fake_docs)
    assert index["plants"]["L100000402007"]["facilities"][0] == "P-2025.0035" or "P-2025.0035" in index["plants"]["L100000402007"]["facilities"]
    assert "QLEVR Data Centers" in (out / "_unmatched.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-id"})
    assert sites is not None and any("QLEVR" in s["name"] for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(hv)
    assert isinstance(tasks, dict)
