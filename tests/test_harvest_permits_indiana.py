"""Offline tests for scopes/us-in/harvest_permits.py: the IDEM Virtual File Cabinet rows, the permitted
sources workbook, the public notices page, document ranking and plant matching, and the contract test that
the facilities.json it writes loads in data_center_fleets. Saved sample answers, no network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-in", "harvest_permits")
FX = Path(__file__).parent / "fixtures" / "harvest_in"


def vfc_rows():
    rs = json.loads((FX / "vfc_search_drafts.json").read_text())["ResultSets"]["SearchResults"]
    names = [x["name"] for x in rs["fields"]]
    return [dict(zip(names, r)) for r in rs["rows"]]


def test_vfc_rows_become_facilities_by_source_id():
    rows = vfc_rows()
    assert len(rows) == 3
    d = h.doc_row(rows[0])
    assert d["sid"] == "039-00986" and d["ptype"] == "Draft" and d["date"] == "2026-12-10"
    assert d["url"].startswith("https://ecm.idem.in.gov/cs/idcplg?IdcService=GET_FILE")
    facs = h.vfc_facilities(rows, {})
    assert set(facs) == {"039-00986", "095-00048"}
    f = facs["039-00986"]
    assert f["county"] == "Elkhart" and f["activities"][0]["status"] == "pending"
    assert "name not on the permitted sources list" in f["name"]


def test_permitted_sources_workbook_has_space_padded_headers():
    facs = h.read_sources((FX / "permitted_sources_sample.xlsx").read_bytes())
    assert {"165-00001", "165-00022", "091-00195", "141-00642"} <= set(facs)
    assert facs["165-00001"]["county"].lower().startswith("vermillion")
    assert facs["165-00001"]["permits"] and facs["165-00001"]["source"] == "IDEM permitted sources"


def test_notices_page_keeps_air_rows_with_permit_numbers():
    notes = h.parse_notices((FX / "idem_notices.html").read_text())
    assert [n["facility"] for n in notes][:2] == ["RadiusDC", "ELSA LLC"]
    assert notes[0]["permit"] == "063-50614-00131" and notes[0]["county"] == "Hendricks"
    assert notes[0]["url"].startswith("https://www.in.gov/idem/files/notice_")
    facs = h.notice_facilities(notes)
    f = facs["notice-" + h.slug("RadiusDC")]
    assert f["permits"][0]["status"] == "at public comment" and f["links"][0]["number"] == "063-50614-00131"


def test_documents_ranked_main_permit_first_and_mail_last():
    docs = [{"file_name": "DOC84012345.pdf", "date": "2026-12-01", "size": 10},
            {"file_name": "50515d.pdf", "date": "2026-10-01", "size": 900},
            {"file_name": "50515hc.pdf", "date": "2026-11-01", "size": 800},
            {"file_name": "50515f.pdf", "date": "2026-09-01", "size": 700}]
    got = [d["file_name"] for d in h.rank_docs(docs)]
    assert got[0] == "50515d.pdf" and got.index("50515hc.pdf") > got.index("50515f.pdf") - 3
    assert got.index("DOC84012345.pdf") > got.index("50515hc.pdf")


def plant(pid, name, county, placeholder=False):
    return {"id": pid, "name": name, "city": "", "county": county, "statuses": {"operating"},
            "placeholder": placeholder, "name_words": h.words(name)}


def test_matching_hand_checked_ids_and_placeholders():
    facs = list(h.read_sources((FX / "permitted_sources_sample.xlsx").read_bytes()).values())
    maize = plant("L100001083815", "Project Maize power station", "La Porte")
    got = h.match(maize, facs)
    assert got and got[0][0]["sid"] == "091-00195" and got[0][1] == "checked by hand"
    ph = plant("L100001062193", "AES Indiana 2025 IRP power station 1", "", placeholder=True)
    assert h.match(ph, facs) == []
    assert h.PLACEHOLDER.search("Hoosier Energy 2023 IRP power station 3")
    assert h.PLACEHOLDER.search("Indiana Michigan Power Company IRP EGR Settlement power station")
    assert not h.PLACEHOLDER.search("Petersburg Generating Station")


def test_facilities_json_contract(tmp_path, monkeypatch):
    facs = h.vfc_facilities(vfc_rows(), h.read_sources((FX / "permitted_sources_sample.xlsx").read_bytes()))
    for f in facs.values():
        f.setdefault("docs", [])
    slim = [h.slim(f) for f in facs.values()]
    assert all(set(s) >= {"key", "name", "county", "activities", "permits", "docs"} for s in slim)
    json.dumps(slim)
    import data_center_fleets as dc
    monkeypatch.setattr(dc, "REPO_ROOT", tmp_path)
    out = tmp_path / "batches" / "us-in" / "harvest"
    out.mkdir(parents=True)
    dcsite = {**slim[0], "name": "Example Data Center LLC", "codes": ["7374"]}
    (out / "facilities.json").write_text(json.dumps({"matches": [], "unmatched": [dcsite], "matched": []}))
    got = dc.facilities_from_harvest({"tag": "us-in"})
    assert got is not None and any("Example Data Center" in json.dumps(g) for g in got)
