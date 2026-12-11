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
