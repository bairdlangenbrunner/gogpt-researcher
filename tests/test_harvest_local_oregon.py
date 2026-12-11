"""Offline tests for scopes/us-or/harvest_local.py on saved agenda pages: CivicPlus agenda centers, CivicWeb folder trees, finding plants and leads in text,
and the contract test that local_records.json loads in build_state_brief.load_harvest. No network."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from paths import load_scope_module  # noqa: E402

h = load_scope_module("us-or", "harvest_local")
FX = Path(__file__).parent / "fixtures" / "harvest_or"


def read(n):
    return (FX / n).read_text(errors="ignore")


def test_agenda_center_rows():
    rows = h.parse_agenda_center(read("crook_agendacenter.html"), "https://www.co.crook.or.us", "2024-01-01", "Crook County")
    assert rows and rows[0]["files"][0].startswith("https://www.co.crook.or.us/AgendaCenter/ViewFile/Agenda/_")
    assert h.parse_agenda_center(read("crook_agendacenter.html"), "https://x", "2099-01-01") == []


def test_civicweb_year_folder_lists_meeting_folders():
    folders, docs = h.parse_civicweb_folder(read("civicweb_year.html"), "https://hillsboro-oregon.civicweb.net")
    meetings = [f for f in folders if re.search(r"\d{1,2} [A-Z][a-z]{2} 20\d\d", f["label"])]
    assert meetings and all("/filepro/documents/" in f["url"] for f in meetings)


def test_registered_sources():
    assert set(h.CIVICWEB_TREES) == {"hillsboro-planning"} and "crook-county" in h.AGENDA_CENTERS
    assert not any("legistar" in v[1] for v in h.INDEX_PAGES.values())
    assert any("Legistar" in why for why in h.NOT_SCRIPTED.values())


def test_findings_and_match_only_round_trip(tmp_path):
    import build_state_brief as b
    pats = {"L100000402206": [r"carty"], "L100000402207": [r"coyote springs"]}
    text = read("agenda_text.txt")
    f = h.findings(text, pats)
    assert f["named"] == [] and "Stack Infrastructure" in f["leads"] and f["sentences"]
    assert h.findings("The Carty Generating Station expansion hearing is set for May.", pats)["named"] == ["L100000402206"]
    text2 = "Morrow County planning commission reviewed the Carty Generating Station site certificate amendment."
    rec = h.make_record("morrow-planning", "2026-08-07", "Agenda", "https://www.co.morrow.or.us/pc/agenda0807.pdf", text2, "read", pats)
    plants = [{"id": "L100000402206", "name": "Carty generating station", "county": "Morrow county"}]
    bodies = [{"id": "morrow-planning", "name": "Morrow County planning commission", "state": "read"}]
    by_plant = h.write_outputs(tmp_path, bodies, [rec], plants, "2024-01-01", [], "2026-12-10")
    saved = json.loads((tmp_path / "local_records.json").read_text())
    assert set(saved) >= {"bodies", "records", "by_plant"} and by_plant == {"L100000402206": [0]}
    (tmp_path / "queues.json").write_text(json.dumps({"entries": []}))
    tasks, data = b.load_harvest(tmp_path)
    assert "L100000402206" in tasks
    cache = tmp_path / "cache"
    cache.mkdir()
    (cache / (h.slug(rec["url"].split("://")[-1]) + ".txt")).write_text(text2)
    bodies2, records2 = h.from_saved(saved, cache, pats)
    assert len(records2) == 1 and records2[0]["named"] == ["L100000402206"]
