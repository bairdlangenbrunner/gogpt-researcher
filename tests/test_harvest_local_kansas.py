"""Offline tests for scopes/us-ks/harvest_local.py: Kansas date forms, the AgendaCenter rows (Cowley County), the Edgerton
link page, the findings filter and the local_records.json contract that build_state_brief.py --harvest reads. No network.
Fixtures in tests/fixtures/harvest_ks/ are saved copies of the live pages (2026-12-10), trimmed."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402
import build_state_brief as bsb  # noqa: E402

h = load_scope_module("us-ks", "harvest_local")
FIX = Path(__file__).parent / "fixtures" / "harvest_ks"


def rd(name):
    return (FIX / name).read_text(encoding="utf-8", errors="replace")


def body(id_):
    return next(b for b in h.BODIES if b["id"] == id_)


def test_date_forms_in_kansas_names():
    assert h.date_of("1.-Agenda-01.08.2026.pdf") == "2026-01-08" and h.date_of("Minutes-Draft-1.8.2026.pdf") == "2026-01-08"
    assert h.date_of("February 18th, 2025") == "2025-02-18" and h.date_of("Special_Meeting_11.30.26.pdf") == "2026-11-30"
    assert h.date_of("Final-Packet.pdf") == ""


def test_edgerton_link_page():
    docs = h.parse_linkpage(rd("edgerton_docs.html"), "https://edgertonks.org/city-council-docs/", body("edgerton"))
    assert len(docs) == 12 and docs[0]["url"] == "https://edgertonks.org/wp-content/uploads/1.-Agenda-01.08.2026.pdf"
    assert docs[0]["date"] == "2026-01-08" and docs[0]["kind"] == "agenda" and docs[1]["kind"] == "minutes"
    assert any(d["kind"] == "packet" and d["date"] == "" for d in docs)       # undated packets are kept for the reader to date
    assert not any("alendar" in d["url"] for d in docs)


def test_listing_filters_by_date_and_dedupes():
    class FakeNet:
        def page(self, url):
            return rd("edgerton_docs.html") + rd("edgerton_docs.html")

    docs = h.list_linkpage(FakeNet(), body("edgerton"), "2026-01-15")
    assert all(not d["date"] or d["date"] >= "2026-01-15" for d in docs) and len({d["url"] for d in docs}) == len(docs)
    assert h.list_linkpage(type("N", (), {"page": lambda self, u: None})(), body("edgerton"), "2024-01-01") is None


def test_agendacenter_rows_for_cowley():
    docs = h._az.parse_agendacenter(rd("agendacenter_cowley.html"), body("cowley"))
    assert docs and all(d["url"].startswith("https://www.cowleycountyks.gov/AgendaCenter/ViewFile/") for d in docs)
    assert all(d["date"] >= "2026-11-01" for d in docs) and {d["kind"] for d in docs} <= {"agenda", "minutes", "packet"}


def test_every_body_has_the_keys_the_loader_needs_and_not_posted_say_why():
    for b in h.BODIES:
        assert b["reader"] in h.LISTERS and (b.get("site") or b.get("pages")) and b["county"]
    for n in h.NOT_POSTED:
        assert n["why"] and n["contact"] and ("2026-12-10" in n["why"] or "tried" in n["why"])


def test_findings_name_plants_and_leads():
    plants = [{"id": "L100001043000", "name": "Chisholm Trail Energy Center", "city": "", "county": "Sumner", "statuses": []},
              {"id": "L100000401930", "name": "Emporia energy center", "city": "Emporia", "county": "Lyon", "statuses": []}]
    pats = h.plant_patterns(plants)
    import re
    assert re.search(pats["L100001043000"][0], "the Chisholm Trail plant", re.I) and re.search(pats["L100000401930"][0], "Emporia city", re.I)
    text = ("The Council reviewed a rezoning for the Edgerton Data Center at 31800 W 196th Street. The campus will run backup generators. "
            "Staff presented the street sweeper contract. The Evergy generating station near Edgerton will add 710 MW of natural gas capacity.")
    f = h.findings(text, pats, ["L100001043000", "L100000401930"])
    assert f["leads"] == ["Edgerton data center", "Evergy generation"] and f["named"] == []
    assert f["context"] == ["rezon"] or "rezoning" in " ".join(f["context"]) or f["context"]
    assert len(f["sentences"]) == 3 and f["nearby"] == ["L100000401930", "L100001043000"]
    g = h.findings("The city will pave Main Street.", pats, [])
    assert g["sentences"] == [] and g["named"] == []


def test_outputs_load_in_build_state_brief(tmp_path):
    plants = [{"id": "L100001043000", "name": "Chisholm Trail Energy Center", "city": "", "county": "Sumner", "statuses": ["construction"]}]
    rec = {**h.doc(body("edgerton"), "https://edgertonks.org/wp-content/uploads/1.-Agenda-01.08.2026.pdf", "Agenda", "2026-01-08"),
           "named": ["L100001043000"], "leads": ["Edgerton data center"], "nearby": [], "context": ["rezoning"],
           "sentences": ["The Council reviewed a rezoning for the Edgerton Data Center."], "state": "read", "saved": ""}
    info = {"id": "edgerton", "name": "City of Edgerton", "county": "Johnson", "reader": "linkpage", "index": "https://edgertonks.org/city-council-docs/",
            "listed": 12, "read": 12, "state": "12 documents listed, 12 read"}
    h.write_outputs(tmp_path, plants, [info], [rec], "2024-01-01", "2026-12-10")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert data["by_plant"]["L100001043000"] == [0] and any(n["county"] == "Sumner" and n["plants"] == ["L100001043000"] for n in data["not_posted"])
    md = (tmp_path / "local_records.md").read_text()
    assert "Edgerton data center" in md and "Sumner County Commission" in md
    (tmp_path / "psc_dockets.json").write_text(json.dumps({"dockets": [], "unmatched_generation": []}))
    tasks, loaded = bsb.load_harvest(tmp_path)
    assert "L100001043000" in tasks and "rezoning" in json.dumps(tasks["L100001043000"])
    assert "Bodies with no posted minutes" in bsb.render_harvest_brief(loaded)


def test_merge_previous_keeps_other_bodies(tmp_path):
    old = {"bodies": [{"id": "cowley", "name": "x", "county": "Cowley", "reader": "agendacenter"}], "records": [{"body": "cowley", "url": "u"}]}
    (tmp_path / "local_records.json").write_text(json.dumps(old))
    bodies, records = h.merge_previous(tmp_path / "local_records.json", [{"id": "edgerton"}], [{"body": "edgerton", "url": "v"}])
    assert [b["id"] for b in bodies] == ["cowley", "edgerton"] and len(records) == 2
