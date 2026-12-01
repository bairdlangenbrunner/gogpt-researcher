"""Offline tests for scopes/us-va/harvest_permits.py on trimmed sample pages saved from the 2026-11-24 probe."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-va", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_va"


def rd(n):
    return (FX / n).read_text(encoding="utf-8")


def plant(name, county="", pid="L1"):
    return {"id": pid, "name": name, "city": "", "county": county, "statuses": ["operating"], "name_words": h.words(name),
            "other_names": [], "owners": [], "lat": None, "lon": None}


def test_data_center_table():
    rows = h.parse_issued_table(rd("dc.html"))
    assert len(rows) == 18
    ms = [r for r in rows if r["number"] == "21527-7"][0]
    assert ms["reg"] == "21527" and ms["date"] == "2024-04-24" and ms["program"] == "Article 1 - Title V"
    assert ms["county"] == "Mecklenburg" and ms["office"] == "Piedmont" and "showpublisheddocument/25642" in ms["url"]
    assert any(r["number"] == "74172-3" for r in rows)


def test_title_v_table_has_no_program_column():
    rows = h.parse_issued_table(rd("tv.html"))
    vt = [r for r in rows if r["name"] == "Virginia Tech"][0]
    assert vt["program"] == "" and vt["county"] == "Montgomery" and vt["office"] == "Blue Ridge" and vt["date"] == "2022-08-01"
    assert all(r["url"] for r in rows)


def test_xlsx_link_read_from_air_page():
    assert h.find_xlsx_link(rd("air.html")).endswith("/home/showpublisheddocument/5205/639310407100039404")
    assert h.find_link(rd("air.html"), r"title v").endswith("issued-title-v-permits")


def test_xlsx_rows():
    as_of, rows = h.parse_xlsx((FX / "active.xlsx").read_bytes())
    assert as_of == "2026-11-23"
    van = [r for r in rows if r["name"].startswith("Vantage")][0]
    assert van["reg"] and van["received"] and van["sic"] == "7374" and "-" in van["app"]
    assert len(rows) == 11


def test_project_page_documents():
    title, docs = h.parse_project_page(rd("cerc.html"))
    assert len(docs) == 3 and docs[0]["date"].endswith("2023") and "showpublisheddocument/19802" in docs[0]["url"]
    assert title


def test_notices_and_interstitial():
    ns = h.parse_notices(rd("notices.html"))
    assert len(ns) == 3 and ns[0]["start"] == "2026-11-02" and ns[0]["url"].startswith("https://www.deq.virginia.gov/Home/Components")
    assert h.is_interstitial(rd("event.html"))
    assert not h.is_interstitial(rd("notices.html"))


def test_permit_transparency_rows():
    rows = h.pv_rows(json.loads(rd("pv_all.json")))
    assert rows and rows[0]["application"] and rows[0]["received"] == "2023-05-25"
    facs = {}
    h.pv_into(facs, rows, "test")
    assert any(f["reg"] and f["applications"] for f in facs.values())


def test_echo_and_rblc():
    j = json.loads(rd("echo_4911.json"))
    facs = h.echo_facilities(j["Results"]["Facilities"])
    assert len(facs) == 3 and all(f["codes"] for f in facs.values())
    r = h.rblc_facilities(json.loads(rd("rblc_turbine.json"))["results"])
    assert r[0]["facility"] == "Hypothetical Power Station"


def test_unit_facts_remington():
    text = ("Twenty Four (24) Caterpillar 3,448 bhp / Gen 1 - Gen 24 G3520H natural gas engine 2,485 ekW (each unit)")
    out = h.unit_facts(text.replace("Twenty Four (24)", "(24)"))
    assert out and "59.6 MW" in out[0]
    assert h.reg_of("74172-3") == "74172" and h.reg_of("Remington") == ""


def test_name_matching_known_and_words():
    facs = {}
    for f in h.issued_facilities(h.parse_issued_table(rd("dc.html")), "data center table", []).values():
        h.merge_into(facs, f)
    fl = list(facs.values())
    rem = h.match(plant("Remington Data Center"), fl)
    assert rem and all(f["reg"] == "74172" for f, _ in rem)
    assert not h.match(plant("Zzyzx Power Plant"), fl)
    assert h.match_lead({"names": [r"microsoft"], "reg": []}, fl)


def test_html_instead_of_pdf_falls_back_to_wayback(tmp_path, monkeypatch):
    net = h.Net(offline=False)
    html = h.Resp(b"<html>Please try again</html>", url="u")
    pdf = h.Resp(b"%PDF-1.4 saved copy", url="w")
    calls = []

    def fake_doc(url, quiet=False):
        calls.append(url)
        return pdf if url.startswith("https://web.archive.org") else html

    monkeypatch.setattr(net, "doc", fake_doc)
    monkeypatch.setattr(h, "wayback_url", lambda u: "https://web.archive.org/web/2026/" + u)
    monkeypatch.setattr(h, "report_failure", lambda *a, **k: None)
    path = tmp_path / "docs" / "74172" / "p.pdf"
    state = h.download(net, "https://www.deq.virginia.gov/home/showpublisheddocument/1/2", path)
    assert "Wayback" in state and path.read_bytes().startswith(b"%PDF") and len(calls) == 2
    assert h.is_doc(pdf) and not h.is_doc(html)


def test_html_with_no_saved_copy(tmp_path, monkeypatch):
    net = h.Net(offline=False)
    monkeypatch.setattr(net, "doc", lambda url, quiet=False: h.Resp(b"<html></html>"))
    monkeypatch.setattr(h, "wayback_url", lambda u: "")
    monkeypatch.setattr(h, "report_failure", lambda *a, **k: None)
    state = h.download(net, "https://www.deq.virginia.gov/x", tmp_path / "a.pdf")
    assert "not a document" in state and not (tmp_path / "a.pdf").exists()


def test_project_title_skips_site_banner():
    page = ('<html><head><title>Expedition Generating Station | Virginia DEQ</title></head><body>'
            '<h1>Virginia DEQ</h1><h1 class="t"><span>Expedition Generating Station</span></h1></body></html>')
    title, docs = h.parse_project_page(page)
    assert title == "Expedition Generating Station"
    title, _ = h.parse_project_page('<html><head><title>Powerhouse 95 | Virginia DEQ</title></head><body><h1>Virginia DEQ</h1></body></html>')
    assert title == "Powerhouse 95"
