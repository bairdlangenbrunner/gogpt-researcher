"""Offline tests for scopes/us-ca/harvest_local.py: the Legistar filter (four terms at most), matter and attachment rows, CEQAnet result rows
and count, month windows, the search URL, reading attachments with a fake network and the output files. No network. Fixtures in
tests/fixtures/harvest_ca/ are saved copies of the live answers (2026-12-08)."""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-ca", "harvest_local")
FIX = Path(__file__).parent / "fixtures" / "harvest_ca"


def rd(name):
    return (FIX / name).read_text()


def jx(name):
    return json.loads(rd(name))


def test_odata_filter_shape():
    f = h.odata_filter("2026-06-01", ["data center", "it's"])
    assert f.startswith("MatterIntroDate ge datetime'2026-06-01T00:00:00' and (") and "substringof('data center',MatterTitle) eq true" in f
    assert "it''s" in f


def test_collect_legistar_chunks_terms_and_dedupes():
    class Fake:
        def __init__(self):
            self.urls = []

        def json(self, url, params=None):
            self.urls.append(params["$filter"])
            return jx("legistar_matters.json")

    f = Fake()
    out = h.collect_legistar(f, "santaclara", "2026-06-01", ["alamitos"], chunk=4)
    assert len(f.urls) == -(-(len(h.TERMS) + 1) // 4) and len({m["id"] for m in out}) == len(out) == 2


def test_matters_and_attachments():
    m = h.parse_matters(jx("legistar_matters.json"), "santaclara")
    assert m[0]["url"].startswith("https://santaclara.legistar.com/LegislationDetail.aspx?ID=") and m[0]["intro"].startswith("2026") and m[0]["file"]
    a = h.parse_attachments(jx("legistar_attachments.json"))
    assert a and a[0]["url"].startswith("https://santaclara.legistar1.com/")


def test_ceqa_rows_and_count():
    rows, found = h.parse_ceqa(rd("ceqa_results.html"))
    assert found == 181 and len(rows) == 4 and rows[0]["sch"] == "2026080691" and rows[0]["type"] == "FIN" and rows[0]["received"] == "2026-12-01"
    assert rows[0]["agency"] == "Sacramento Municipal Utility District" and rows[0]["url"] == "https://ceqanet.lci.ca.gov/2026080691"


def test_month_windows_and_url():
    w = list(h.month_windows("2026-10-15", "2026-12-08"))
    assert w[0] == (dt.date(2026, 10, 15), dt.date(2026, 10, 31)) and w[-1] == (dt.date(2026, 12, 1), dt.date(2026, 12, 8)) and len(w) == 3
    assert h.ceqa_url("Power", *w[0]) == "https://ceqanet.lci.ca.gov/Search?DevelopmentType=Power&StartRange=10%2F15%2F2026&EndRange=10%2F31%2F2026"


def test_collect_ceqa_keeps_power_titles_and_flags_capped_windows():
    class P:
        def __init__(self, t):
            self.text = t

    class Fake:
        def page(self, url):
            return P(rd("ceqa_results.html"))

    out, capped = h.collect_ceqa(Fake(), "2026-12-01", "2026-12-08", [], types=["Power"])
    assert capped == [] and all("title" in r and r["development_type"] == "Power" for r in out)
    assert all(h.TITLE_KEEP.search(r["title"] + " " + r["agency"]) for r in out)


def test_read_attachments_saves_text_and_logs(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "LOCAL", tmp_path / "local")
    logged = []
    monkeypatch.setattr(h, "save_text", lambda path, text, url, route: (Path(path).parent.mkdir(parents=True, exist_ok=True), Path(path).write_text(text), logged.append(url)))
    monkeypatch.setattr(h, "REPO", tmp_path)

    class P:
        text = "The data center would install 40 diesel generators of 3 MW each. " * 5

    class Fake:
        def json(self, url, params=None):
            return jx("legistar_attachments.json")

        def page(self, url):
            return P()

    ms = h.parse_matters(jx("legistar_matters.json"), "santaclara")
    h.read_attachments(Fake(), ms[:1], 1)
    assert ms[0]["attachments"] and logged and any("diesel generators" in s for a in ms[0]["attachments"] for s in (a.get("facts") or {}).get("engines", []))


def test_outputs(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "LOCAL", tmp_path / "local")
    ms = h.parse_matters(jx("legistar_matters.json"), "santaclara")
    rows, _ = h.parse_ceqa(rd("ceqa_results.html"))
    for r in rows:
        r["development_type"] = "Power"
    plants = [{"id": "L1", "name": "Pocket Substation", "terms": ["pocket substation"], "owner": "", "county": "", "city": "", "units": 1, "mw": 1}]
    h.write_outputs(ms, rows, ["Power 2026-01-01 to 2026-01-31: 150 found, 100 shown"], plants, tmp_path / "harvest", "2026-12-08", 3, True)
    md = (tmp_path / "harvest" / "local_records.md").read_text()
    assert "Pocket Substation" in md and "ceqanet.lci.ca.gov/2026080691" in md
    assert "split these by hand" in (tmp_path / "local" / "_ceqa.md").read_text()
    assert json.loads((tmp_path / "harvest" / "local_records.json").read_text())["complete"] is True


def test_shared_shape_records_and_by_plant():
    cc = load_scope_module("us-ca", "ca_common")
    plants = [{"id": "L9", "name": "Charcot Backup", "terms": ["charcot avenue backup generating facility"], "owner": "", "county": "", "city": "", "units": 1, "mw": 99.0}]
    matters = [{"client": "sanjose", "id": 1, "file": "26-100", "title": "Charcot Avenue Backup Generating Facility staff report", "name": "", "type": "Agenda Item",
                "status": "", "body": "Council", "intro": "2026-05-01", "agenda": "", "url": "https://sanjose.legistar.com/x", "attachments": []},
               {"client": "santaclara", "id": 2, "file": "26-5", "title": "Backup generators for the Vantage Data Walsh Avenue data center", "name": "", "type": "Report",
                "status": "", "body": "Council", "intro": "2026-06-01", "agenda": "", "url": "https://santaclara.legistar.com/y", "attachments": []}]
    ceqa = [{"sch": "2026", "type": "NOP", "agency": "City of Pittsburg", "received": "2026-06-01", "title": "AVAIO Pittsburg Backup Generating Facility",
             "url": "https://ceqanet.lci.ca.gov/2026", "development_type": "Power"}]
    bodies, records, by_plant = h.shared_shape(matters, ceqa, plants)
    assert [b["id"] for b in bodies] == ["sanjose", "santaclara", "ceqanet"]
    assert by_plant == {"L9": [0]}
    assert records[0]["named"] == ["L9"] and records[0]["kind"] == "agenda item" and records[0]["url"].endswith("/x")
    assert records[1]["leads"] == ["vantage-santa-clara"] and records[2]["leads"] == ["avaio-pittsburg"]
    assert all({"body", "date", "kind", "title", "url", "sentences", "named", "leads"} <= set(r) for r in records)
    assert cc.LEADS


def test_match_only_roundtrip_through_write_outputs(tmp_path, monkeypatch):
    monkeypatch.setattr(h, "LOCAL", tmp_path / "work_local")
    plants = [{"id": "L9", "name": "Charcot Backup", "terms": ["charcot avenue backup generating facility"], "owner": "", "county": "", "city": "", "units": 1, "mw": 99.0}]
    matters = [{"client": "sanjose", "id": 1, "file": "26-100", "title": "Charcot Avenue Backup Generating Facility", "name": "", "type": "Agenda Item", "status": "",
                "body": "Council", "intro": "2026-05-01", "agenda": "", "url": "https://sanjose.legistar.com/x", "attachments": []}]
    h.write_outputs(matters, [], [], plants, tmp_path, "2026-12-08", 3, True)
    first = json.loads((tmp_path / "local_records.json").read_text())
    h.write_outputs(first["legistar"], first["ceqa"], first["capped_windows"], plants, tmp_path, first["harvested"], first["calls"], first["complete"])
    again = json.loads((tmp_path / "local_records.json").read_text())
    assert again["by_plant"] == {"L9": [0]} and again["records"] == first["records"]
