import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import clean_work  # noqa: E402
import harvest_lib  # noqa: E402


def _scope(tmp_path):
    work = tmp_path / "scopes" / "us-zz" / "work" / "local" / "town"
    work.mkdir(parents=True)
    (work / "a.pdf").write_bytes(b"%PDF-1 a")
    (work / "a.txt").write_text("text of a")
    (work / "b.pdf").write_bytes(b"%PDF-1 b")          # no text copy: kept
    (work / "c.pdf").write_bytes(b"%PDF-1 c")
    (work / "c.txt").write_text("text of c")
    hv = tmp_path / "batches" / "us-zz" / "harvest"
    hv.mkdir(parents=True)
    (hv / "local_records.json").write_text(json.dumps({
        "bodies": [{"id": "town", "name": "Town Board", "index": "https://town.example/agendas", "reader": "agendacenter"}],
        "records": [{"url": "https://town.example/c.pdf", "saved": "scopes/us-zz/work/local/town/c.txt"}]}))
    return work


def test_log_download_writes_the_ledger(tmp_path, monkeypatch):
    work = _scope(tmp_path)
    monkeypatch.setattr(harvest_lib, "REPO", tmp_path)
    harvest_lib.log_download(work / "a.pdf", "https://town.example/a.pdf", "harvest_local: plain request")
    harvest_lib.log_download(tmp_path / "elsewhere.pdf", "https://x", "")   # outside scopes/: ignored, no error
    rows = [json.loads(x) for x in (tmp_path / "scopes" / "us-zz" / "downloads.jsonl").read_text().splitlines()]
    assert rows == [{**rows[0], "url": "https://town.example/a.pdf", "path": "scopes/us-zz/work/local/town/a.pdf",
                     "bytes": 8, "route": "harvest_local: plain request"}]


def test_clean_keeps_text_writes_manifest_then_deletes(tmp_path, monkeypatch):
    work = _scope(tmp_path)
    monkeypatch.setattr(harvest_lib, "REPO", tmp_path)
    monkeypatch.setattr(clean_work, "REPO", tmp_path)
    harvest_lib.log_download(work / "a.pdf", "https://town.example/a.pdf", "harvest_local: plain request")
    clean_work.clean("us-zz", dry=False)
    assert not (work / "a.pdf").exists() and not (work / "c.pdf").exists()
    assert (work / "b.pdf").exists() and (work / "a.txt").exists() and (work / "c.txt").exists()
    man = next((tmp_path / "scopes" / "us-zz" / "cleanups").glob("*.jsonl.gz"))
    with gzip.open(man, "rt") as f:
        head, *rows = [json.loads(x) for x in f]
    assert head["files"] == 2 and head["with_url"] == 2
    by = {Path(r["path"]).name: r for r in rows}
    assert by["a.pdf"]["url"] == "https://town.example/a.pdf" and by["a.pdf"]["url_from"].endswith("downloads.jsonl")
    assert by["c.pdf"]["url"] == "https://town.example/c.pdf" and len(by["c.pdf"]["sha256"]) == 64
    assert "--only town" in by["c.pdf"]["route"] and "https://town.example/agendas" in by["c.pdf"]["route"]
    assert (man.with_suffix("").with_suffix(".md")).exists()


def test_dry_run_deletes_nothing(tmp_path, monkeypatch):
    work = _scope(tmp_path)
    monkeypatch.setattr(clean_work, "REPO", tmp_path)
    clean_work.clean("us-zz", dry=True)
    assert (work / "a.pdf").exists() and not (tmp_path / "scopes" / "us-zz" / "cleanups").exists()


def test_pdf_saved_without_an_ending_is_recognized(tmp_path):
    import clean_work as cw
    bare = tmp_path / "332462_Cover_Sheet"
    bare.write_bytes(b"%PDF-1.7 rest")
    html = tmp_path / "332462_Notice"
    html.write_bytes(b"<html>")
    assert cw.is_pdf(bare) and not cw.is_pdf(html)
    assert cw.text_copy(bare).name == "332462_Cover_Sheet.txt"
    assert cw.text_copy(tmp_path / "a.pdf").name == "a.txt"


# ---- older agent folders: cited addresses, note lines, download scripts (2026-12-14) ----

def _old_batch(tmp_path):
    """batches/us-zz/work_scope/<task>/ the way an agent task leaves it, plus the batch's cited addresses."""
    import tarfile  # noqa: F401
    task = tmp_path / "batches" / "us-zz" / "work_scope" / "fix-dc"
    for sub in ("cited", "noted", "town", "other", "bare"):
        (task / sub).mkdir(parents=True)

    def doc(sub, name):
        (task / sub / name).write_bytes(b"%PDF-1 " + name.encode())
        (task / sub / name.replace(".pdf", ".txt")).write_text("text of " + name)
    doc("cited", "56455_87_1398664.pdf")      # its name is the last part of a cited address
    doc("cited", "agenda_778899.pdf")         # a long number in a checked address: cited, address unknown
    doc("noted", "packet_2026_05.pdf")        # address on a line of the agent's notes
    doc("town", "meeting_1.pdf")              # its folder's own download script
    doc("other", "meeting_2.pdf")             # only a script one level up that never names "other"
    doc("bare", "minutes_3.pdf")              # nothing at all
    (task / "BRIEF.md").write_text("# Brief: local records check\n")
    (task / "noted" / "notes.md").write_text("- saved packet_2026_05.pdf from https://city.example/files/packet_2026_05.pdf\n")
    (task / "town" / "dl.py").write_text("import subprocess\nsubprocess.run(['curl', '-o', 'x.pdf', 'https://town.example/a'])\n")
    (task / "town" / "jobs.json").write_text('[["1", "https://town.example/a"]]')
    (task / "fetch_all.sh").write_text("curl -sL https://county.example/agendas -o town/list.html\n")
    staging = tmp_path / "batches" / "us-zz" / "staging"
    staging.mkdir(parents=True)
    (staging / "staged_updates.json").write_text(json.dumps({"refs": ["https://interchange.example/Documents/56455_87_1398664.PDF"]}))
    shards = tmp_path / "batches" / "us-zz" / "shards" / "_state.parts"
    shards.mkdir(parents=True)
    (shards / "fix-dc.urls.jsonl").write_text(json.dumps({"url": "https://city.example/view?id=778899", "ok": True}) + "\n")
    return task


def _run(tmp_path, monkeypatch, dry=False):
    monkeypatch.setattr(clean_work, "REPO", tmp_path)
    clean_work.clean("us-zz", dry=dry)
    man = next((tmp_path / "scopes" / "us-zz" / "cleanups").glob("*.jsonl.gz"))
    with gzip.open(man, "rt") as f:
        head, *rows = [json.loads(x) for x in f]
    return head, {Path(r["path"]).name: r for r in rows}, man


def test_older_folder_rules(tmp_path, monkeypatch):
    task = _old_batch(tmp_path)
    head, by, man = _run(tmp_path, monkeypatch)
    # address from the cited name, address from a note line, uncited file traced to its folder's download script
    assert by["56455_87_1398664.pdf"]["url"].endswith("56455_87_1398664.PDF") and by["56455_87_1398664.pdf"]["cited"]
    assert by["packet_2026_05.pdf"]["url"] == "https://city.example/files/packet_2026_05.pdf"
    assert by["packet_2026_05.pdf"]["url_from"].endswith("notes.md")
    town = by["meeting_1.pdf"]
    assert town["url"] is None and town["cited"] is False
    assert town["made_by"] == ["batches/us-zz/work_scope/fix-dc/town/dl.py", "batches/us-zz/work_scope/fix-dc/fetch_all.sh",
                               "batches/us-zz/work_scope/fix-dc/BRIEF.md"]   # fetch_all.sh writes into town/
    assert town["provenance"] == head["provenance"]
    for gone in ("56455_87_1398664.pdf", "packet_2026_05.pdf", "meeting_1.pdf"):
        assert not next(task.rglob(gone), None)
    # kept: cited with no address, a script above that does not name the folder, nothing at all
    for kept in ("cited/agenda_778899.pdf", "other/meeting_2.pdf", "bare/minutes_3.pdf"):
        assert (task / kept).exists() and Path(kept).name not in by
    assert all((task / sub).glob("*.txt") for sub in ("cited", "noted", "town"))
    report = man.with_suffix("").with_suffix(".md").read_text()
    assert "agenda_778899.pdf" in report and "fix-dc.urls.jsonl" in report
    import tarfile
    with tarfile.open(man.parent / head["provenance"]) as tf:
        names = set(tf.getnames())
    assert {"batches/us-zz/work_scope/fix-dc/town/dl.py", "batches/us-zz/work_scope/fix-dc/town/jobs.json",
            "batches/us-zz/work_scope/fix-dc/BRIEF.md"} <= names
    assert not any(n.endswith(".pdf") or n.endswith("meeting_1.txt") for n in names)


def test_bundle_leaves_out_files_that_may_hold_a_secret(tmp_path, monkeypatch):
    task = _old_batch(tmp_path)
    (task / "town" / "dl.py").write_text("import requests\nCOOKIE = 'abc'\ncookie = 'x'\nrequests.get('https://town.example/a')\n")
    head, by, man = _run(tmp_path, monkeypatch)
    assert head["not_bundled_may_hold_secret"] == ["batches/us-zz/work_scope/fix-dc/town/dl.py"]
    assert "may hold a cookie" in man.with_suffix("").with_suffix(".md").read_text()


def test_ledger_covers_agent_and_sweep_folders(tmp_path):
    import download_log
    for rel, scope in (("batches/us-zz-dc/work_scope/t/a.pdf", "us-zz"), ("work/sweep_zz/b.pdf", "us-zz"),
                       ("scopes/us-zz/work/c.pdf", "us-zz")):
        f = tmp_path / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"%PDF-1")
        download_log.log_download(f, "https://x.example/" + f.name, "test", repo=tmp_path)
    download_log.log_download(tmp_path / "elsewhere.pdf", "https://x", "", repo=tmp_path)
    rows = [json.loads(x) for x in (tmp_path / "scopes" / "us-zz" / "downloads.jsonl").read_text().splitlines()]
    assert [r["path"] for r in rows] == ["batches/us-zz-dc/work_scope/t/a.pdf", "work/sweep_zz/b.pdf", "scopes/us-zz/work/c.pdf"]
    assert all(len(r["sha256"]) == 64 for r in rows)


def test_fetch_save_url_writes_file_text_copy_and_ledger(tmp_path, monkeypatch):
    import download_log
    import fetch
    monkeypatch.setattr(download_log, "REPO", tmp_path)
    page = fetch.Page(status="200", text="the words", content_type="application/pdf", is_pdf=True,
                      raw=b"%PDF-1 body", raw_len=11, final_url="https://x.example/doc.pdf")
    monkeypatch.setattr(fetch, "fetch_page", lambda url, timeout=60, **k: page)
    dest = tmp_path / "batches" / "us-zz" / "work_scope" / "task" / "doc.pdf"
    fetch.save_url("https://x.example/doc", dest, "task: council packets")
    assert dest.read_bytes() == b"%PDF-1 body" and dest.with_suffix(".txt").read_text() == "the words"
    rows = [json.loads(x) for x in (tmp_path / "scopes" / "us-zz" / "downloads.jsonl").read_text().splitlines()]
    assert [r["path"] for r in rows] == ["batches/us-zz/work_scope/task/doc.pdf", "batches/us-zz/work_scope/task/doc.txt"]
    assert rows[0]["url"] == "https://x.example/doc.pdf" and rows[0]["route"] == "task: council packets"
    monkeypatch.setattr(fetch, "fetch_page", lambda url, timeout=60, **k: fetch.Page(status="404", text=""))
    import pytest
    with pytest.raises(fetch.FetchError):
        fetch.save_url("https://x.example/gone", tmp_path / "batches" / "us-zz" / "work_scope" / "task" / "gone.pdf")
