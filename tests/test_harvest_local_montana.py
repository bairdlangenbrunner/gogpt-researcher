"""Offline tests for scopes/us-mt/harvest_local.py: the link page parser on a Yellowstone County agenda page, date forms, the
findings filter, the body list, the CivicClerk title filter and the local_records.json contract (proved by loading it through
build_state_brief.load_harvest). No network. Fixtures in tests/fixtures/harvest_mt/ are saved copies of the live page (2026-12-10),
trimmed."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-mt", "harvest_local")
FIX = Path(__file__).parent / "fixtures" / "harvest_mt"


def rd(name):
    return (FIX / name).read_text(encoding="utf-8")


def test_yellowstone_boccdocs_links_and_dates():
    body = next(b for b in h.BODIES if b["id"] == "yellowstone")
    docs = h.parse_linkpage(rd("bocc_agenda.html"), "https://www.yellowstonecountymt.gov/Commissioners/BOCC_Agenda.asp", body)
    assert docs and docs[0]["url"] == "https://www.yellowstonecountymt.gov/BOCCDocs/2026/BOCCREG/20261208_1635/Agenda.pdf"
    assert docs[0]["date"] == "2026-12-08" and {d["kind"] for d in docs} >= {"agenda"}
    assert not any("Complaint" in d["url"] for d in docs)                  # forms are not meeting records


def test_date_forms():
    assert h.date_of("City Council Agenda 12.8.2026") == "2026-12-08" or h.date_of("12-08-2026") == "2026-12-08"
    assert h.date_of("November-2026.pdf") == "" and h.date_of("December 9, 2026") == "2026-12-09"


def test_bodies_have_unique_ids_readers_and_the_not_posted_list():
    ids = [b["id"] for b in h.BODIES]
    assert len(ids) == len(set(ids)) and {"yellowstone", "laurel", "butte-silver-bow", "missoula"} <= set(ids)
    assert all(b["reader"] in h.LISTERS for b in h.BODIES)
    assert all(n["why"] and n["contact"] for n in h.NOT_POSTED) and any("Billings" in n["name"] for n in h.NOT_POSTED)


def test_findings_name_plants_leads_and_context():
    pats = {"L1": [r"\bbasin creek\b"]}
    text = ("The Commission discussed a special use permit for Quantica to build a data center campus near Broadview with on-site natural gas generation. "
            "Basin Creek Equity Partners asked for a tax abatement on the plant. Pay the invoices as listed.")
    f = h.findings(text, pats, ["L1", "L2"])
    assert f["named"] == ["L1"] and "Quantica Big Sky Campus" in f["leads"] and "Data center" in f["leads"]
    assert "special use" in f["context"] and "tax abatement" in f["context"] and len(f["sentences"]) == 2 and f["nearby"] == ["L2"]


def test_civicclerk_title_filter(monkeypatch):
    docs = [{"title": "City Council Meeting City Council Agenda", "date": "2026-12-08"}, {"title": "Library Board Agenda", "date": "2026-12-01"}]
    monkeypatch.setattr(h._ky, "list_civicclerk", lambda net, body, since, until: list(docs))
    out = h.list_civicclerk(None, next(b for b in h.BODIES if b["id"] == "laurel"), "2024-01-01")
    assert [d["title"] for d in out] == ["City Council Meeting City Council Agenda"]


def test_local_records_json_contract_loads_in_build_state_brief(tmp_path):
    plants = [{"id": "L1", "name": "Basin Creek Plant", "city": "", "county": "silver bow", "statuses": ["operating"]}]
    bodies = [{"id": "butte-silver-bow", "name": "Butte-Silver Bow", "county": "Silver Bow", "reader": "agendacenter", "index": "u", "listed": 1, "read": 1,
               "state": "1 documents listed since 2024-01-01, 1 read"}]
    rec = {"body": "butte-silver-bow", "url": "https://www.bsbmt.gov/AgendaCenter/ViewFile/Agenda/_12092026-5324", "title": "agenda", "date": "2026-12-09",
           "kind": "agenda", "item": "", "named": ["L1"], "leads": [], "nearby": [], "context": ["tax abatement"], "sentences": ["Basin Creek Equity Partners tax abatement."]}
    h.write_outputs(tmp_path, plants, bodies, [rec], "2024-01-01", "2026-12-10")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert data["by_plant"] == {"L1": [0]} and data["not_posted"][0]["county"] and "Billings" in (tmp_path / "local_records.md").read_text()
    (tmp_path / "psc_dockets.json").write_text(json.dumps({"dockets": []}))
    import build_state_brief as bsb
    items, _ = bsb.load_harvest(tmp_path)
    assert "L1" in items and "bsbmt.gov" in items["L1"][0][1]["task"]
