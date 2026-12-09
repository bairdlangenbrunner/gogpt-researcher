"""Offline tests for scopes/us-mn/harvest_local.py: the AgendaCenter parser on saved Becker rows, the body and wall lists, what a
document is searched for, the output files, --match-only, and the merge of an earlier run. No network."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-mn", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_mn"
BODY = {"id": "becker", "name": "City of Becker (Amazon data center, Sherburne County)", "county": "Sherburne", "reader": "agendacenter",
        "site": "https://www.ci.becker.mn.us", "index": "https://www.ci.becker.mn.us/AgendaCenter"}
TEXT = ("The council received an update that Amazon Data Services plans about 250 diesel backup generators of 2.5 MW each at the Becker campus. "
        "The board approved the minutes and adjourned for the evening.")


def test_agendacenter_rows():
    docs = h.parse_agendacenter((FX / "becker_agendacenter.html").read_text(), BODY)
    assert docs and all(d["url"].startswith("https://www.ci.becker.mn.us/AgendaCenter/ViewFile/") for d in docs)
    assert all(len(d["date"]) == 10 for d in docs)


def test_findings_names_leads_and_power_sentences():
    f = h.findings(TEXT, h.plant_patterns([]), ["L1"])
    assert len(f["sentences"]) == 1 and "Amazon" in f["sentences"][0] and f["nearby"] == ["L1"]
    assert h.findings("The board approved the minutes and adjourned for the evening.", {}, ["L1"])["sentences"] == []


def test_bodies_and_walls_are_complete():
    ids = [b["id"] for b in h.BODIES]
    assert len(ids) == len(set(ids)) and set(h.LISTERS) >= {b["reader"] for b in h.BODIES if b["reader"] not in h.PORTALS}
    assert {"becker", "monticello", "hermantown", "farmington", "dakota-county"} <= set(ids)
    assert all(n.get("why") and n.get("contact") and n.get("county") for n in h.NOT_POSTED)
    assert all(h.re.compile(rx) for rx in h.LEADS.values())
    walled = " ".join(n["name"] for n in h.NOT_POSTED)
    assert "Rosemount" in walled and "Faribault" in walled


def test_write_outputs_and_match_only(tmp_path, monkeypatch):
    plants = [{"id": "L100000000001", "name": "Test Plant", "city": "", "county": "Sherburne", "statuses": ["operating"]}]
    bodies = [{**{k: BODY[k] for k in ("id", "name", "county", "reader")}, "state": "read, 1 documents"}]
    rec = {**h.doc(BODY, "https://www.ci.becker.mn.us/a.pdf", "Agenda", "2026-11-03"), **h.findings(TEXT, {}, [])}
    h.write_outputs(tmp_path, plants, bodies, [rec], "2024-01-01", "2026-12-09")
    data = json.loads((tmp_path / "local_records.json").read_text())
    assert set(data) == {"generated", "since", "bodies", "records", "by_plant", "not_posted"}
    assert data["by_plant"] == {"L100000000001": []} and len(data["not_posted"]) == len(h.NOT_POSTED)
    import build_state_brief as b
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, d = b.load_harvest(tmp_path)
    assert isinstance(tasks, dict)
    # --match-only reads the saved listing and the saved text of each document
    work = tmp_path / "work"
    work.mkdir()
    txt = work / "a.txt"
    txt.write_text(TEXT)
    monkeypatch.setattr(h, "REPO", tmp_path)
    doc = {**h.doc(BODY, "https://www.ci.becker.mn.us/a.pdf", "Agenda", "2026-11-03"), "saved": "work/a.txt"}
    (work / "_listing.json").write_text(json.dumps({"bodies": bodies, "docs": [doc], "since": "2024-01-01"}))

    class A:
        batch, since = str(tmp_path / "out"), "2024-01-01"
    (tmp_path / "out").mkdir()
    h.match_only(A, work, plants, {}, {"Sherburne": ["L100000000001"]}, "2026-12-09")
    again = json.loads((tmp_path / "out" / "local_records.json").read_text())
    assert len(again["records"]) == 1 and "Amazon" in again["records"][0]["sentences"][0]


def test_merge_previous_keeps_other_bodies(tmp_path):
    ids = [b["id"] for b in h.BODIES][:3]
    old = {"bodies": [{"id": i, "state": "old"} for i in ids], "records": [{"body": i, "url": "u" + i} for i in ids]}
    f = tmp_path / "local_records.json"
    f.write_text(json.dumps(old))
    bodies, recs = h.merge_previous(f, [{"id": ids[1], "state": "new"}], [{"body": ids[1], "url": "new"}], {ids[1]})
    assert [b["id"] for b in bodies] == ids and {b["id"]: b["state"] for b in bodies}[ids[1]] == "new"
    assert sorted(r["url"] for r in recs) == sorted(["u" + ids[0], "u" + ids[2], "new"])
