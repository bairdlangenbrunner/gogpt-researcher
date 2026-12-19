import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import clean_work  # noqa: E402
import drive_store as ds  # noqa: E402


class FakeDrive:
    """Stands in for gws: keeps uploaded bytes by id and answers create, list and get."""

    def __init__(self):
        self.files, self.n, self.corrupt = {}, 0, False

    def __call__(self, args, *, write=False, timeout=300):
        params = json.loads(args[args.index("--params") + 1])
        verb = args[2]
        if verb == "create":
            assert write, "a create must use the write profile"
            body = json.loads(args[args.index("--json") + 1])
            self.n += 1
            fid = f"id{self.n}"
            data = Path(args[args.index("--upload") + 1]).read_bytes() if "--upload" in args else None
            if data is not None and self.corrupt:
                data = data + b"x"
            self.files[fid] = {"name": body["name"], "parent": body["parents"][0], "data": data}
            import hashlib
            return {"id": fid, "md5Checksum": hashlib.md5(data).hexdigest() if data is not None else None,
                    "size": str(len(data or b""))}
        if verb == "list":
            return {"files": [{"id": i, "name": f["name"]} for i, f in self.files.items()
                              if f"name = '{f['name']}'" in params["q"] and f"'{f['parent']}' in parents" in params["q"]]}
        if verb == "get":
            f = self.files[params["fileId"]]
            if params.get("alt") == "media":
                Path(args[args.index("-o") + 1]).write_bytes(f["data"])
                return {"status": "success"}
            import hashlib
            return {"id": params["fileId"], "md5Checksum": hashlib.md5(f["data"]).hexdigest(), "size": str(len(f["data"]))}
        raise AssertionError(args)


def _scope(tmp_path, monkeypatch):
    work = tmp_path / "batches" / "us-zz" / "work_scope" / "task"
    work.mkdir(parents=True)
    (work / "a.pdf").write_bytes(b"%PDF-1 a")
    (work / "a.txt").write_text("text of a")
    (work / "b.pdf").write_bytes(b"%PDF-1 b")
    (work / "notes.json").write_text("{}")
    (tmp_path / "scopes" / "us-zz").mkdir(parents=True)
    drive = FakeDrive()
    monkeypatch.setattr(ds, "REPO", tmp_path)
    monkeypatch.setattr(clean_work, "REPO", tmp_path)
    monkeypatch.setattr(ds, "gws", drive)
    return work, drive, ds.Folders(store="root", cache=None)


def test_push_evict_pull_round_trip(tmp_path, monkeypatch):
    work, drive, folders = _scope(tmp_path, monkeypatch)
    out = ds.push("us-zz", folders=folders)
    assert out["uploaded"] == 2 and not out["failed"]
    files, rest = ds.read_index("us-zz")
    assert set(files) == {"batches/us-zz/work_scope/task/a.pdf", "batches/us-zz/work_scope/task/b.pdf"}
    assert rest["files"] == 2 and rest["parts"]                    # a.txt and notes.json, in the archive
    assert ds.push("us-zz", folders=folders)["uploaded"] == 0      # a second run uploads nothing

    ev = ds.evict("us-zz")
    assert ev["deleted"] == 2 and ev["no_text"] == 1
    assert not (work / "a.pdf").exists() and (work / "a.txt").exists()   # text copies stay

    (work / "notes.json").unlink()
    got = ds.pull("us-zz", with_rest=True)
    assert got["got"] == 2 and (work / "b.pdf").read_bytes() == b"%PDF-1 b"
    assert (work / "notes.json").read_text() == "{}"


def test_evict_keeps_a_file_changed_since_upload_and_one_never_uploaded(tmp_path, monkeypatch):
    work, drive, folders = _scope(tmp_path, monkeypatch)
    ds.push("us-zz", folders=folders, with_rest=False)
    (work / "a.pdf").write_bytes(b"%PDF-1 A")                      # same size, different bytes
    (work / "c.pdf").write_bytes(b"%PDF-1 c")                      # saved after the push
    ev = ds.evict("us-zz")
    assert ev["deleted"] == 1 and ev["changed"] == 1
    assert (work / "a.pdf").exists() and (work / "c.pdf").exists() and not (work / "b.pdf").exists()


def test_a_copy_drive_stored_wrongly_is_never_indexed(tmp_path, monkeypatch):
    work, drive, folders = _scope(tmp_path, monkeypatch)
    drive.corrupt = True
    monkeypatch.setattr(ds.time, "sleep", lambda s: None)
    out = ds.push("us-zz", folders=folders, with_rest=False)
    assert out["uploaded"] == 0 and len(out["failed"]) == 2
    assert ds.read_index("us-zz")[0] == {}
    assert ds.evict("us-zz")["deleted"] == 0 and (work / "a.pdf").exists()
