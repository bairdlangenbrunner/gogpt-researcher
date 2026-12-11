"""Offline tests for scopes/us-co/harvest_permits.py: the CDPHE records (Hyland Public Access) row parser and facility grouping, the
public notice page and Drive folder parsers, ECHO, plant matching, and the contract test that the facilities.json it writes loads in
data_center_fleets and build_state_brief. Saved samples, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-co", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_co"


def rows():
    return h.parse_rows(json.loads((FX / "hyland_permits.json").read_text()))


def test_records_rows_and_grouping():
    r = rows()
    assert len(r) == 6 and r[0]["airs"] == "123-9DA6" and r[0]["date"] == "2026-11-18" and r[0]["permit"] == "16WE0530"
    assert r[0]["facility"] == "PAWNEE WASTE - PAWNEE WASTE E&P LANDFILL"          # the &amp; of the reply is unescaped
    assert h.doc_url(r[0]["token"]).startswith("https://oitco.hylandcloud.com/CDPHERMPublicAccess/api/Document/")
    g = h.group_facilities(r)
    ds = g["031-0041"]
    assert ds["name"] == "PUBLIC SERVICE CO - DENVER STEAM PLT" and ds["permits"] == ["95OPDE049"] and len(ds["docs"]) == 3
    assert h.parse_rows(None) == []


def test_power_and_plant_matching():
    assert h.is_power("PUBLIC SERVICE CO - DENVER STEAM PLT", "PUBLIC SERVICE CO - ELECTRIC GENERATION.")
    assert not h.is_power("PAWNEE WASTE - PAWNEE WASTE E&P LANDFILL", "PAWNEE WASTE, LLC")
    assert not h.is_power("BONANZA CREEK ENERGY - ANTELOPE SEC 19", "BONANZA CREEK ENERGY OPERATING COMPANY, LLC")
    assert h.is_power("QTS AURORA DATA CENTER", "")
    assert h.plant_of("PUBLIC SERVICE CO - FT ST VRAIN STATION", "") == "L100000402225"
    assert h.plant_of("RAWHIDE ENERGY STATION", "PLATTE RIVER POWER AUTHORITY") == "L100000103813"
    assert h.plant_of("BIV GENERATION COMPANY", "") == "L100000401524"
    assert h.plant_of("SOME GRAVEL PIT", "") == ""


def test_notices_and_drive_folder():
    n = h.parse_notices((FX / "notices.html").read_text())
    assert [x["facility"] for x in n][:3] == ["BIV Generation Company, LLC", "Avago Technologies", "Rocky Mountain Energy Center"]
    rm = n[2]
    assert rm["county"] == "Weld" and rm["address"].startswith("6211 Weld County Road 51") and rm["period"].startswith("Nov. 30, 2026")
    assert rm["folder"] == "1nwVOnI70DfdPeQwEmAFLM1V7T9mseYXs" and rm["url"].startswith("https://drive.google.com/drive/folders/")
    assert rm["notes"] and "disproportionately" in rm["notes"][0]
    page = (FX / "drive_folder.html").read_text()
    assert [x[0] for x in h.drive_files(page)][0] == "05OPWE279 Draft Permit.pdf" and len(h.drive_files(page)) == 5
    assert "Notice.pdf" in h.parse_drive_folder(page)
    assert h.parse_notices("") == []


def test_echo():
    e = h.parse_echo(json.loads((FX / "echo.json").read_text()))
    assert len(e) == 6 and e[1]["name"].startswith("ALTAGAS BRUSH") and e[1]["source_id"].startswith("CO0000") and e[1]["county"] == "Morgan"
    assert h.parse_echo(None) == []


def test_facilities_json_loads_in_downstream_scripts(tmp_path, monkeypatch):
    import build_state_brief as b
    import data_center_fleets as d
    plants = [{"id": "L100000401524", "name": "Brush generation facility", "city": "Brush", "county": "Morgan", "statuses": {"operating"}},
              {"id": "L100000402226", "name": "Rocky Mountain energy center", "city": "Keenesburg", "county": "Weld", "statuses": {"operating"}}]
    notices = h.parse_notices((FX / "notices.html").read_text())
    for n_ in notices:
        n_["file_names"], n_["files"] = [], []
    echo = h.parse_echo(json.loads((FX / "echo.json").read_text()))
    data = rows() + [dict(rows()[1], token="tok-qts", airs="005-9QTS", facility="QTS AURORA DATA CENTER", company="QUALITY TECHNOLOGY SERVICES, LLC",
                          permit="26AR0100", title="PRMT OP", handle="999")]

    def fake_docs(fac, folder, limit):
        return [{"name": "PRMT OP 95OPDE049", "url": h.doc_url("tok-" + fac["airs"]), "state": "read", "date": "2026-11-01",
                 "facts": {"sizes": ["two combustion turbines of 80 megawatts each"], "equipment": []}}]
    hv = tmp_path / "batches" / "us-co" / "harvest"
    out = tmp_path / "permits"
    index = h.run(data, notices, echo, plants, out, hv, doc_limit=2, unmatched_docs=3, stamp="2026-12-10", fetch_docs=fake_docs)
    assert index["plants"]["L100000402226"]["notices"] == 1 and index["plants"]["L100000401524"]["notices"] == 1
    assert "Rocky Mountain" in (out / "L100000402226.md").read_text()
    assert "QTS AURORA DATA CENTER" in (out / "_unmatched.md").read_text()
    assert "Rocky Mountain Energy Center" in (out / "_notices.md").read_text()
    fac = json.loads((hv / "facilities.json").read_text())
    assert {"unmatched", "matched"} <= set(fac)
    for f in fac["unmatched"] + fac["matched"]:
        assert {"name", "codes", "city", "county", "permits", "docs"} <= set(f)
        assert all("number" in p for p in f["permits"]) and all({"name", "url", "date"} <= set(x) for x in f["docs"])
    monkeypatch.setattr(d, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(d, "scope_permits", lambda tag, **kw: out)
    sites = d.facilities_from_harvest({"tag": "us-co"})
    assert sites is not None and any("QTS" in s["name"].upper() for s in sites)
    (hv / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data_ = b.load_harvest(hv)
    assert isinstance(tasks, dict)


def test_full_window_is_split(monkeypatch):
    import datetime as dt
    calls = []
    sample = json.loads((FX / "hyland_permits.json").read_text())

    def fake_post(body, tries=3):
        a, b = dt.date.fromisoformat(body["FromDate"]), dt.date.fromisoformat(body["ToDate"])
        calls.append((a, b))
        out = dict(sample)
        out["Truncated"] = (b - a).days > 10          # a window longer than ten days is too big for the service
        return out
    monkeypatch.setattr(h, "hyland_post", fake_post)
    failed = []
    got = h.list_window(dt.date(2023, 2, 1), dt.date(2023, 2, 28), "298", failed)
    assert failed == [] and len(calls) > 1
    assert all((b - a).days <= 10 for a, b in calls[-2:]) and got
