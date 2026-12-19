"""Keep a scope's downloaded documents on the GEM shared drive instead of this disk.

The download caches (scopes/<tag>/work/, batches/<tag>*/work_scope/, work/sweep_<tag>/) fill the
disk: PDFs alone were 76 GB on 2026-12-18. This script copies a scope's caches into one Google
Drive folder, checks every copy, and then removes the local PDFs. Anyone with access to that
folder can bring a scope back with `pull` and carry on from where a session stopped.

    python scripts/drive_store.py status --scope us-tx
    python scripts/drive_store.py push   --scope us-tx [--dry-run] [--workers 4] [--no-rest]
    python scripts/drive_store.py evict  --scope us-tx [--dry-run]
    python scripts/drive_store.py pull   --scope us-tx [--match TEXT] [--rest]
    python scripts/drive_store.py verify --scope us-tx [--sample 20]

What goes where on Drive (the folder mirrors the repo's own paths):
    every PDF          one Drive file each, at the same path as in the repo
    every other file   text copies, harvest JSON, saved pages and logs, packed into one archive per
                       scope at scopes/<tag>/_rest/<stamp>/rest.tar.gz.NNN (200 MB parts). A shared
                       drive holds 500,000 items, and the repo has over 100,000 text copies, so they
                       are not uploaded one by one.

What stays here: everything except the PDFs. Text copies stay on this disk and are also in the
archive. `evict` deletes a local PDF only when the index shows Drive stored the same bytes (Drive's
own MD5 matched at upload) and the local file still has the recorded sha256.

The index is scopes/<tag>/drive_store.jsonl, committed. One line per uploaded file (path, size,
sha256, md5, Drive file id) and one per archive. The newest line for a path wins.

Google access: uploads go through the gws-gem-write profile, downloads through gws-gem (read-only).
STANDING AUTHORIZATION (Baird 2026-12-18): this script may create folders and files inside the
store folder below without a per-run OK. It never edits, moves, trashes or deletes anything on
Drive, and it writes nowhere else. Every other work Drive write still needs explicit permission.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

from clean_work import cache_roots, is_pdf  # noqa: E402

# The "gogpt-researcher" folder on the GEM shared drive. Not a secret: the folder is permission-gated.
STORE = os.environ.get("GOGPT_DRIVE_STORE", "1GWfGMQmecvsHNIvnRJUCwbMtJGQzYMxm")
WRITE_PROFILE = Path(os.environ.get("GWS_GEM_WRITE_CONFIG_DIR", Path.home() / ".config" / "gws-gem-write"))
READ_PROFILE = Path(os.environ.get("GWS_GEM_CONFIG_DIR", Path.home() / ".config" / "gws-gem"))
FOLDER_MIME = "application/vnd.google-apps.folder"
PART_BYTES = 200_000_000
FOLDER_CACHE = REPO / "work" / "drive_store_folders.json"      # gitignored; rebuilt from Drive if missing

_lock = threading.Lock()
_folder_lock = threading.Lock()


class StoreError(Exception):
    pass


# ------------------------------------------------------------------- gws ---

def _env(write: bool) -> dict:
    prof = WRITE_PROFILE if write else READ_PROFILE
    if not prof.is_dir():
        raise StoreError(f"gws profile {prof} not found; set up {'gws-gem-write' if write else 'gws-gem'} first")
    if not shutil.which("gws"):
        raise StoreError("gws CLI not on PATH")
    env = dict(os.environ)
    env["GOOGLE_WORKSPACE_CLI_CONFIG_DIR"] = str(prof)
    env["GOOGLE_WORKSPACE_CLI_KEYRING_BACKEND"] = "file"
    return env


def gws(args: list[str], *, write: bool = False, timeout: int = 300) -> dict:
    """One gws call, parsed. Raises StoreError with the last lines of output on failure."""
    try:
        p = subprocess.run(["gws"] + args, env=_env(write), capture_output=True, text=True, timeout=timeout, cwd=REPO)
    except subprocess.TimeoutExpired:
        raise StoreError(f"gws {' '.join(args[:3])} timed out after {timeout}s") from None
    out = p.stdout.strip()
    start = out.find("{")
    if p.returncode != 0 or start < 0:
        tail = " | ".join((p.stderr or out).strip().splitlines()[-3:]) or "no output"
        if "401" in tail or "invalid_grant" in tail:
            raise StoreError("the gws login has expired; ask Baird to run the login in his own shell, then retry")
        raise StoreError(f"gws {' '.join(args[:3])} failed: {tail[:300]}")
    d = json.loads(out[start:])
    if isinstance(d.get("error"), dict):
        raise StoreError(f"gws {' '.join(args[:3])}: {str(d['error'])[:300]}")
    return d


def _q(name: str) -> str:
    return name.replace("\\", "\\\\").replace("'", "\\'")


def find_child(parent: str, name: str, folder: bool = False) -> dict | None:
    q = f"name = '{_q(name)}' and '{parent}' in parents and trashed = false"
    if folder:
        q += f" and mimeType = '{FOLDER_MIME}'"
    d = gws(["drive", "files", "list", "--params", json.dumps({
        "q": q, "supportsAllDrives": True, "includeItemsFromAllDrives": True,
        "fields": "files(id,name,md5Checksum,size)", "pageSize": 10})])
    files = d.get("files") or []
    return files[0] if files else None


# --------------------------------------------------------------- folders ---

class Folders:
    """Drive folder ids by repo-relative path. Finds a folder before creating it, so two scopes
    (or two people) share the same tree. Ids are cached in work/drive_store_folders.json."""

    def __init__(self, store: str = STORE, cache: Path | None = FOLDER_CACHE):
        self.store, self.cache = store, cache
        self.ids: dict[str, str] = {"": store}
        if cache and cache.exists():
            try:
                saved = json.loads(cache.read_text())
                if saved.get("store") == store:
                    self.ids.update(saved.get("ids") or {})
            except (OSError, ValueError):
                pass

    def _save(self) -> None:
        if self.cache:
            self.cache.parent.mkdir(parents=True, exist_ok=True)
            self.cache.write_text(json.dumps({"store": self.store, "ids": self.ids}))

    def get(self, rel_dir: str, create: bool = True) -> str | None:
        rel_dir = rel_dir.strip("/")
        if rel_dir in ("", "."):
            return self.store
        with _folder_lock:
            if rel_dir in self.ids:
                return self.ids[rel_dir]
            done = ""
            for part in rel_dir.split("/"):
                here = f"{done}/{part}".strip("/")
                if here not in self.ids:
                    parent = self.ids[done]
                    found = find_child(parent, part, folder=True)
                    if not found and not create:
                        return None
                    if not found:
                        found = gws(["drive", "files", "create", "--params", json.dumps({"supportsAllDrives": True, "fields": "id"}),
                                     "--json", json.dumps({"name": part, "mimeType": FOLDER_MIME, "parents": [parent]})], write=True)
                    self.ids[here] = found["id"]
                    self._save()
                done = here
            return self.ids[rel_dir]


# ----------------------------------------------------------------- index ---

def index_path(tag: str) -> Path:
    return REPO / "scopes" / tag / "drive_store.jsonl"


def read_index(tag: str) -> tuple[dict[str, dict], dict | None]:
    """(files by repo-relative path, newest archive record)."""
    files: dict[str, dict] = {}
    rest = None
    p = index_path(tag)
    if p.exists():
        for line in p.read_text().splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("kind") == "file":
                files[r["path"]] = r
            elif r.get("kind") == "rest":
                rest = r
    return files, rest


def append_index(tag: str, rec: dict) -> None:
    with _lock:
        p = index_path(tag)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a") as f:
            f.write(json.dumps(rec) + "\n")


def hashes(p: Path) -> tuple[str, str]:
    """(sha256, md5) in one read."""
    s, m = hashlib.sha256(), hashlib.md5()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            s.update(chunk)
            m.update(chunk)
    return s.hexdigest(), m.hexdigest()


def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


# ---------------------------------------------------------------- upload ---

def upload(path: Path, parent: str, name: str, md5: str, mime: str | None = None, tries: int = 3) -> dict:
    """Upload one file into a Drive folder and return {id, md5Checksum, size}. Drive's MD5 must
    equal the local one. After a failed try it looks for a copy the try may have left behind."""
    size = path.stat().st_size
    timeout = 300 + size // 200_000            # about 5 s per MB on top of five minutes
    args = ["drive", "files", "create", "--params", json.dumps({"supportsAllDrives": True, "fields": "id,md5Checksum,size"}),
            "--json", json.dumps({"name": name, "parents": [parent]}), "--upload", str(path)]
    if mime:
        args += ["--upload-content-type", mime]
    err = ""
    for i in range(tries):
        if i:
            time.sleep(5 * i)
            try:
                left = find_child(parent, name)
            except StoreError:
                left = None
            if left and left.get("md5Checksum") == md5:
                return left
        try:
            d = gws(args, write=True, timeout=timeout)
        except StoreError as e:
            err = str(e)
            if "login has expired" in err:
                raise
            continue
        if d.get("md5Checksum") == md5:
            return d
        err = f"Drive stored different bytes (md5 {d.get('md5Checksum')}, expected {md5}); the bad copy is file {d.get('id')}"
    raise StoreError(f"{path.name}: {err}")


def scope_files(tag: str) -> tuple[list[Path], list[Path]]:
    """(PDFs, every other file) in a scope's download folders."""
    pdfs, rest = [], []
    for root in cache_roots(tag):
        for p in sorted(root.rglob("*")):
            if p.is_symlink() or not p.is_file() or p.name == ".DS_Store":
                continue
            (pdfs if is_pdf(p) else rest).append(p)
    return pdfs, rest


def _push_one(tag: str, p: Path, folders: Folders) -> tuple[str, int]:
    rel = p.relative_to(REPO)
    sha, md5 = hashes(p)
    st = p.stat()
    parent = folders.get(str(rel.parent))
    d = upload(p, parent, p.name, md5, mime="application/pdf")
    append_index(tag, {"kind": "file", "path": str(rel), "bytes": st.st_size, "mtime": int(st.st_mtime),
                       "sha256": sha, "md5": md5, "id": d["id"], "at": now()})
    return str(rel), st.st_size


def push(tag: str, dry: bool = False, workers: int = 4, limit: int = 0, with_rest: bool = True,
         folders: Folders | None = None) -> dict:
    if not cache_roots(tag):
        raise StoreError(f"no download folders for {tag}")
    done, _ = read_index(tag)
    pdfs, rest = scope_files(tag)
    todo = []
    for p in pdfs:
        r = done.get(str(p.relative_to(REPO)))
        st = p.stat()
        if not (r and r["bytes"] == st.st_size and r.get("mtime") == int(st.st_mtime)):
            todo.append(p)
    todo.sort(key=lambda p: p.stat().st_size)             # small files first: quick progress, big ones last
    held = len(pdfs) - len(todo)
    if limit:
        todo = todo[:limit]
    total = sum(p.stat().st_size for p in todo)
    print(f"{tag}: {len(pdfs)} PDFs on disk, {held} already on Drive, {len(todo)} to upload "
          f"({total / 1e9:.2f} GB); {len(rest)} other files ({sum(p.stat().st_size for p in rest) / 1e9:.2f} GB) go in the archive",
          flush=True)
    out = {"uploaded": 0, "bytes": 0, "failed": []}
    if dry:
        return out
    folders = folders or Folders()
    for d in sorted({str(p.relative_to(REPO).parent) for p in todo}):
        folders.get(d)                                     # make the folders first, one at a time
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(_push_one, tag, p, folders): p for p in todo}
        for f in as_completed(futs):
            try:
                _, n = f.result()
                out["uploaded"] += 1
                out["bytes"] += n
            except StoreError as e:
                out["failed"].append(str(e))
                if "login has expired" in str(e):
                    ex.shutdown(wait=False, cancel_futures=True)
                    break
            k = out["uploaded"] + len(out["failed"])
            if k % 100 == 0 or k == len(todo):
                rate = out["bytes"] / max(1, time.time() - t0) / 1e6
                print(f"  {k} of {len(todo)} PDFs, {out['bytes'] / 1e9:.2f} of {total / 1e9:.2f} GB, {rate:.1f} MB/s, "
                      f"{len(out['failed'])} failed", flush=True)
    for e in out["failed"][:20]:
        print(f"  not uploaded: {e}")
    if with_rest and not limit:
        push_rest(tag, rest, folders)
    return out


# --------------------------------------------------------------- archive ---

def fingerprint(files: list[Path]) -> str:
    h = hashlib.sha256()
    for p in files:
        st = p.stat()
        h.update(f"{p.relative_to(REPO)}\t{st.st_size}\t{int(st.st_mtime)}\n".encode())
    return h.hexdigest()


def _tmp_home() -> Path:
    """Scratch space inside the repo (work/ is gitignored): gws refuses to upload a file from outside
    the folder it runs in."""
    d = REPO / "work" / "drive_store_tmp"
    d.mkdir(parents=True, exist_ok=True)
    return d


class PartWriter:
    """A write-only file that cuts what it is given into parts, uploads each part as it fills and
    deletes it, so an archive never needs more than one part of free disk."""

    def __init__(self, parent: str, tmp: Path, part_bytes: int = PART_BYTES):
        self.parent, self.tmp, self.part_bytes = parent, tmp, part_bytes
        self.parts: list[dict] = []
        self.f = None
        self.n = 0

    def _open(self) -> None:
        self.path = self.tmp / f"rest.tar.gz.{len(self.parts):03d}"
        self.f = self.path.open("wb")
        self.n = 0

    def write(self, b: bytes) -> int:
        if self.f is None:
            self._open()
        self.f.write(b)
        self.n += len(b)
        if self.n >= self.part_bytes:
            self._ship()
        return len(b)

    def _ship(self) -> None:
        self.f.close()
        _, md5 = hashes(self.path)
        d = upload(self.path, self.parent, self.path.name, md5, mime="application/octet-stream")
        self.parts.append({"name": self.path.name, "id": d["id"], "md5": md5, "bytes": self.n})
        self.path.unlink()
        self.f = None
        print(f"  archive part {len(self.parts)} uploaded ({self.n / 1e6:.0f} MB)", flush=True)

    def close(self) -> None:
        if self.f is not None:
            self._ship()


def push_rest(tag: str, rest: list[Path], folders: Folders) -> dict | None:
    """Pack every non-PDF file of the scope's download folders into one archive on Drive. Skipped
    when nothing changed since the last archive. An older archive is left on Drive untouched."""
    if not rest:
        return None
    fp = fingerprint(rest)
    _, last = read_index(tag)
    if last and last.get("fingerprint") == fp:
        print(f"{tag}: the archive of other files is current ({last['files']} files, made {last['at']})")
        return last
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M")
    parent = folders.get(f"scopes/{tag}/_rest/{stamp}")
    with tempfile.TemporaryDirectory(prefix="drive_store_", dir=_tmp_home()) as tmp:
        pw = PartWriter(parent, Path(tmp))
        tf = tarfile.open(fileobj=pw, mode="w|gz")
        for p in rest:
            try:
                tf.add(p, arcname=str(p.relative_to(REPO)), recursive=False)
            except OSError:
                continue                                   # a file that vanished or cannot be read
        tf.close()                                         # a failed part upload raises StoreError before this
        pw.close()
    rec = {"kind": "rest", "stamp": stamp, "fingerprint": fp, "files": len(rest),
           "bytes": sum(p.stat().st_size for p in rest if p.exists()), "folder": parent, "parts": pw.parts, "at": now()}
    append_index(tag, rec)
    print(f"{tag}: archive of {len(rest)} other files on Drive in {len(pw.parts)} parts")
    return rec


# ----------------------------------------------------------------- evict ---

def evict(tag: str, dry: bool = False) -> dict:
    """Delete local PDFs that Drive holds. A file goes only when its size and sha256 still match
    the index line written at upload (when Drive's MD5 matched the local one)."""
    files, _ = read_index(tag)
    out = {"deleted": 0, "bytes": 0, "changed": 0, "no_text": 0}
    pdfs, _ = scope_files(tag)
    not_on_drive = 0
    locked: list[str] = []
    for p in pdfs:
        r = files.get(str(p.relative_to(REPO)))
        if not r:
            not_on_drive += 1
            continue
        if p.stat().st_size != r["bytes"] or (not dry and hashes(p)[0] != r["sha256"]):
            out["changed"] += 1
            continue
        if not dry:
            try:
                p.unlink()
            except PermissionError:                        # a read-only folder, often from an unzipped download
                locked.append(str(p.relative_to(REPO)))
                continue
        txt = p.with_suffix(".txt") if p.suffix else p.parent / (p.name + ".txt")
        if not (txt.exists() and txt.stat().st_size > 0):
            out["no_text"] += 1
        out["deleted"] += 1
        out["bytes"] += r["bytes"]
    print(f"{tag}: {'would delete' if dry else 'deleted'} {out['deleted']} PDFs held on Drive, {out['bytes'] / 1e9:.2f} GB "
          f"({out['no_text']} of them have no text copy here, so reading one means a pull); "
          f"kept {not_on_drive} not yet on Drive and {out['changed']} changed since upload (push again)")
    if locked:
        print(f"{tag}: kept {len(locked)} PDFs this account may not delete (read-only folder), for example {locked[0]}")
    out["locked"] = len(locked)
    return out


# ------------------------------------------------------------------ pull ---

def download(file_id: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    gws(["drive", "files", "get", "--params", json.dumps({"fileId": file_id, "alt": "media", "supportsAllDrives": True}),
         "-o", str(tmp)], timeout=3600)
    tmp.replace(dest)


def fetch_path(rel: str, dest: Path | None = None) -> bool:
    """Bring one repo-relative file back from Drive if any scope's index holds it. True when the
    file is in place with the recorded sha256. Used by clean_work.py --restore before the web."""
    for idx in (REPO / "scopes").glob("*/drive_store.jsonl"):
        files, _ = read_index(idx.parent.name)
        r = files.get(rel)
        if r:
            dest = dest or REPO / rel
            try:
                download(r["id"], dest)
            except StoreError:
                return False
            return hashes(dest)[0] == r["sha256"]
    return False


def pull(tag: str, match: str | None = None, with_rest: bool = False) -> dict:
    files, rest = read_index(tag)
    if not files and not rest:
        raise StoreError(f"nothing recorded on Drive for {tag} (no {index_path(tag).relative_to(REPO)})")
    out = {"got": 0, "present": 0, "bad": 0, "failed": 0}
    for rel, r in sorted(files.items()):
        if match and match not in rel:
            continue
        dest = REPO / rel
        if dest.exists():
            out["present"] += 1
            continue
        try:
            download(r["id"], dest)
        except StoreError as e:
            out["failed"] += 1
            print(f"  could not download {rel}: {e}")
            continue
        if hashes(dest)[0] != r["sha256"]:
            out["bad"] += 1
            print(f"  downloaded, but it differs from the file that was uploaded: {rel}")
        else:
            out["got"] += 1
    print(f"{tag}: downloaded {out['got']} PDFs; {out['present']} already here; {out['bad']} differ; {out['failed']} failed")
    if with_rest and rest:
        n = pull_rest(rest)
        print(f"{tag}: unpacked {n} other files from the archive made {rest['at']} (files already here were left alone)")
    return out


def pull_rest(rest: dict) -> int:
    """Download the archive parts, join them and unpack every file that is not already here."""
    n = 0
    with tempfile.TemporaryDirectory(prefix="drive_store_", dir=_tmp_home()) as tmp:
        whole = Path(tmp) / "rest.tar.gz"
        with whole.open("wb") as out:
            for part in rest["parts"]:
                pp = Path(tmp) / part["name"]
                download(part["id"], pp)
                if hashes(pp)[1] != part["md5"]:
                    raise StoreError(f"archive part {part['name']} differs from the one uploaded")
                with pp.open("rb") as f:
                    shutil.copyfileobj(f, out)
                pp.unlink()
        with tarfile.open(whole, "r:gz") as tf:
            for m in tf:
                dest = (REPO / m.name).resolve()
                if not m.isfile() or REPO.resolve() not in dest.parents or dest.exists():
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                with tf.extractfile(m) as src, dest.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
                os.utime(dest, (m.mtime, m.mtime))
                n += 1
    return n


# ---------------------------------------------------------- status, verify ---

def status(tag: str) -> None:
    files, rest = read_index(tag)
    pdfs, other = scope_files(tag)
    here = {str(p.relative_to(REPO)) for p in pdfs}
    on_drive_only = [r for rel, r in files.items() if rel not in here]
    waiting = [p for p in pdfs if str(p.relative_to(REPO)) not in files]
    print(f"{tag}: {len(files)} PDFs on Drive ({sum(r['bytes'] for r in files.values()) / 1e9:.2f} GB); "
          f"{len(on_drive_only)} of them are no longer on this disk ({sum(r['bytes'] for r in on_drive_only) / 1e9:.2f} GB freed); "
          f"{len(waiting)} PDFs here are not on Drive yet ({sum(p.stat().st_size for p in waiting) / 1e9:.2f} GB)")
    if rest:
        cur = "current" if rest["fingerprint"] == fingerprint(other) else "out of date, push again"
        print(f"  archive of other files: {rest['files']} files in {len(rest['parts'])} parts, made {rest['at']} ({cur})")
    else:
        print(f"  no archive of the {len(other)} other files yet")
    print(f"  https://drive.google.com/drive/folders/{STORE}")


def verify(tag: str, sample: int = 20, seed: int = 0) -> int:
    """Ask Drive for the size and MD5 of a sample of indexed files and compare with the index."""
    files, _ = read_index(tag)
    rows = list(files.values())
    random.Random(seed).shuffle(rows)
    bad = unread = 0
    for r in rows[:sample] if sample else rows:
        d = None
        for i in range(3):                                 # a dropped connection is not a mismatch
            try:
                d = gws(["drive", "files", "get", "--params", json.dumps({
                    "fileId": r["id"], "supportsAllDrives": True, "fields": "id,md5Checksum,size,trashed"})], timeout=60)
                break
            except StoreError as e:
                d = {"error": str(e)}
                time.sleep(3 * (i + 1))
        if "error" in d:
            unread += 1
            print(f"  could not ask Drive about {r['path']}: {d['error'][:120]}")
        elif d.get("md5Checksum") != r["md5"] or int(d.get("size", -1)) != r["bytes"] or d.get("trashed"):
            bad += 1
            print(f"  does not match the index: {r['path']} ({d})")
    n = min(sample, len(rows)) if sample else len(rows)
    print(f"{tag}: checked {n - unread} of {len(rows)} files on Drive, {bad} do not match"
          + (f"; {unread} could not be checked (connection)" if unread else ""))
    return bad + unread


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("status", "push", "evict", "pull", "verify"):
        s = sub.add_parser(name)
        s.add_argument("--scope", required=True, help="scope tag, such as us-tx")
        if name in ("push", "evict"):
            s.add_argument("--dry-run", action="store_true")
        if name == "push":
            s.add_argument("--workers", type=int, default=4)
            s.add_argument("--limit", type=int, default=0, help="upload only the N smallest waiting PDFs (a trial run)")
            s.add_argument("--no-rest", action="store_true", help="skip the archive of other files")
        if name == "pull":
            s.add_argument("--match", help="only paths containing this text")
            s.add_argument("--rest", action="store_true", help="also unpack the archive of text copies and other files")
        if name == "verify":
            s.add_argument("--sample", type=int, default=20, help="how many files to check (0 for all)")
    a = ap.parse_args()
    try:
        if a.cmd == "status":
            status(a.scope)
        elif a.cmd == "push":
            out = push(a.scope, dry=a.dry_run, workers=a.workers, limit=a.limit, with_rest=not a.no_rest)
            return 1 if out["failed"] else 0
        elif a.cmd == "evict":
            evict(a.scope, dry=a.dry_run)
        elif a.cmd == "pull":
            out = pull(a.scope, match=a.match, with_rest=a.rest)
            return 1 if out["bad"] or out["failed"] else 0
        elif a.cmd == "verify":
            return 1 if verify(a.scope, a.sample) else 0
    except StoreError as e:
        sys.exit(f"ERROR: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
