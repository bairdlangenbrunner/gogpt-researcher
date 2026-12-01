"""Free disk space in a scope's download cache without losing track of what was there.

The harvesters save every document they download under scopes/<tag>/work/ (gitignored).
Those PDFs fill the disk, and Baird clears them out routinely. This script deletes the
PDFs but writes a manifest first, so any deleted file can be fetched again:

    python scripts/clean_work.py --scope us-wi --dry-run     # what would go, nothing deleted
    python scripts/clean_work.py --scope us-wi               # write the manifest, then delete
    python scripts/clean_work.py --scope us-wi --restore     # download every deleted file again
    python scripts/clean_work.py --scope us-wi --restore --match permits/L1000

Rules:
  - Only PDFs are deleted, and only a PDF whose text copy (same name, .txt) exists and is not
    empty. The text copy stays, so a harvester rerun reads it instead of downloading again
    (every harvester checks for the .txt first). A PDF with no text copy is kept.
  - Everything else stays: .txt, .json, .md, .csv, logs, spreadsheets, Word files.
  - Before anything is deleted the manifest is written to
    scopes/<tag>/cleanups/<YYYYMMDD_HHMM>.jsonl.gz (committed, outside work/), one line per
    file: path, bytes, sha256, modified time, the web address it came from (when a harvest
    file records it), which file gave that address, the route (the harvester that made the
    folder and how to rerun it) and the text copy kept. A short summary goes next to it as
    the same name with .md.
  - The web address is found by scanning every JSON and JSONL file under batches/<tag>*/ and
    scopes/<tag>/work/ for a record holding both an address and the saved file's path. A file
    with no recorded address can still be fetched again by rerunning its route.

--restore reads every manifest for the scope, downloads each file with a recorded address
through fetch.py's ladder, saves it at its old path and checks the sha256 (a mismatch is
reported, not an error: some servers rebuild PDFs on each request).
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import hashlib
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
URL_KEYS = ("url", "href", "link", "document_url", "pdf_url", "download", "source_url", "final_url", "address")

# folder under work/ -> the step that fills it and how to rerun it
ROUTES = {
    "local": "local records harvest: python scopes/{tag}/harvest_local.py --batch {tag}",
    "permits": "air permit harvest: python scopes/{tag}/harvest_permits.py (see its docstring for flags)",
    "psc": "utility commission docket harvest: python scopes/{tag}/harvest_psc.py",
    "irp": "resource plan download: python scripts/irp_plans.py --scope {tag}",
    "access": "access proof samples: python scripts/access_check.py --scope {tag}",
    "captive": "captive LNG workbook: python scripts/captive_lng.py (see its docstring)",
}


def local_bodies(tag: str) -> dict[str, dict]:
    """Local records body id -> its index page and reader, from every local_records.json."""
    out: dict[str, dict] = {}
    for f in sorted((REPO / "batches").glob(f"{tag}*/harvest/local_records.json")) + \
            sorted((REPO / "scopes" / tag / "work").glob("local_records*.json")):
        try:
            for b in json.loads(f.read_text()).get("bodies", []):
                if isinstance(b, dict) and b.get("id"):
                    out.setdefault(b["id"], b)
        except (json.JSONDecodeError, OSError, AttributeError):
            continue
    return out


def route_for(tag: str, rel: Path, bodies: dict | None = None) -> str:
    parts = rel.parts
    sub = parts[3] if len(parts) > 3 else ""
    r = ROUTES.get(sub)
    r = r.format(tag=tag) if r else f"made by a step that writes scopes/{tag}/work/{sub}/; check that scope's scripts and logs"
    if sub == "local" and len(parts) > 5 and bodies and parts[4] in bodies:
        b = bodies[parts[4]]
        r += (f" --only {parts[4]}; listed on {b.get('index', '?')} ({b.get('name', '')}, {b.get('reader', '?')} reader); "
              f"the file name holds the meeting date, the document kind and the portal's own file id")
    return r


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _walk_records(x, out):
    if isinstance(x, dict):
        urls = [v for k, v in x.items() if k.lower() in URL_KEYS and isinstance(v, str) and v.startswith("http")]
        paths = [v for v in x.values() if isinstance(v, str) and "/work/" in v and v.lower().endswith((".pdf", ".txt"))]
        if urls and paths:
            for p in paths:
                out.append((p, urls[0]))
        for v in x.values():
            _walk_records(v, out)
    elif isinstance(x, list):
        for v in x:
            _walk_records(v, out)


def url_index(tag: str) -> dict[str, tuple[str, str]]:
    """Path stem (repo-relative, no suffix) -> (url, file the pair came from)."""
    roots = [REPO / "scopes" / tag / "work"] + sorted((REPO / "batches").glob(f"{tag}*"))
    ledger = REPO / "scopes" / tag / "downloads.jsonl"   # harvest_lib.log_download, read first so it wins
    idx: dict[str, tuple[str, str]] = {}
    if ledger.exists():
        pairs: list[tuple[str, str]] = []
        for line in ledger.read_text(errors="replace").splitlines():
            try:
                _walk_records(json.loads(line), pairs)
            except json.JSONDecodeError:
                continue
        for p, u in pairs:
            idx.setdefault(str(Path(p).with_suffix("")), (u, str(ledger.relative_to(REPO))))
    for root in roots:
        if not root.exists():
            continue
        for f in list(root.rglob("*.json")) + list(root.rglob("*.jsonl")):
            if f.stat().st_size > 200_000_000:
                continue
            pairs: list[tuple[str, str]] = []
            try:
                if f.suffix == ".jsonl":
                    for line in f.read_text(errors="replace").splitlines():
                        if line.strip():
                            _walk_records(json.loads(line), pairs)
                else:
                    _walk_records(json.loads(f.read_text(errors="replace")), pairs)
            except (json.JSONDecodeError, UnicodeDecodeError, OSError):
                continue
            src = str(f.relative_to(REPO))
            for p, u in pairs:
                p = p.split("gogpt-researcher/")[-1]
                stem = str(Path(p).with_suffix(""))
                idx.setdefault(stem, (u, src))
    return idx


def candidates(tag: str):
    work = REPO / "scopes" / tag / "work"
    for p in sorted(work.rglob("*")):
        if p.is_file() and p.suffix.lower() == ".pdf":
            txt = p.with_suffix(".txt")
            if txt.exists() and txt.stat().st_size > 0:
                yield p, txt


def clean(tag: str, dry: bool) -> None:
    work = REPO / "scopes" / tag / "work"
    if not work.exists():
        sys.exit(f"no folder {work}")
    idx = url_index(tag)
    bodies = local_bodies(tag)
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M")
    rows, total, kept_no_text = [], 0, 0
    for p in sorted(work.rglob("*")):
        if p.is_file() and p.suffix.lower() == ".pdf":
            txt = p.with_suffix(".txt")
            if not (txt.exists() and txt.stat().st_size > 0):
                kept_no_text += 1
    for p, txt in candidates(tag):
        rel = p.relative_to(REPO)
        st = p.stat()
        u = idx.get(str(rel.with_suffix("")))
        rows.append({
            "path": str(rel), "bytes": st.st_size,
            "sha256": None if dry else sha256(p),
            "modified": dt.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
            "url": u[0] if u else None, "url_from": u[1] if u else None,
            "route": route_for(tag, rel, bodies), "text_kept": str(txt.relative_to(REPO)),
        })
        total += st.st_size
    with_url = sum(1 for r in rows if r["url"])
    print(f"{tag}: {len(rows)} PDFs with a text copy, {total / 1e9:.2f} GB; web address known for {with_url}; "
          f"{kept_no_text} PDFs without a text copy are kept")
    if dry or not rows:
        return
    out_dir = REPO / "scopes" / tag / "cleanups"
    out_dir.mkdir(parents=True, exist_ok=True)
    man = out_dir / f"{stamp}.jsonl.gz"
    with gzip.open(man, "wt") as f:
        f.write(json.dumps({"scope": tag, "cleaned": stamp, "rule": "PDFs with a non-empty .txt copy; text copies kept",
                            "files": len(rows), "bytes": total, "with_url": with_url}) + "\n")
        for r in rows:
            f.write(json.dumps(r) + "\n")
    by_route: dict[str, list] = {}
    for r in rows:
        by_route.setdefault(r["route"].split(" --only ")[0] + (f" ({Path(r['path']).parts[4]})" if " --only " in r["route"] else ""), []).append(r)
    lines = [f"# Download cache cleanup: {tag}, {stamp}", "",
             f"Deleted {len(rows)} PDFs ({total / 1e9:.2f} GB) from scopes/{tag}/work/. Each one's text copy was kept. "
             f"The full list, with each file's web address where known and its sha256, is {man.name} in this folder. "
             f"To download them again: python scripts/clean_work.py --scope {tag} --restore", "",
             f"{kept_no_text} PDFs had no text copy and were kept.", "", "## By route", ""]
    for route, rs in sorted(by_route.items()):
        n_url = sum(1 for r in rs if r["url"])
        lines.append(f"- {route}: {len(rs)} files, {sum(r['bytes'] for r in rs) / 1e9:.2f} GB, web address known for {n_url}")
    (out_dir / f"{stamp}.md").write_text("\n".join(lines) + "\n")
    for r in rows:
        (REPO / r["path"]).unlink()
    print(f"wrote {man.relative_to(REPO)} and its .md; deleted {len(rows)} files")


def restore(tag: str, match: str | None) -> None:
    sys.path.insert(0, str(REPO / "scripts"))
    from fetch import download  # noqa: E402
    mans = sorted((REPO / "scopes" / tag / "cleanups").glob("*.jsonl.gz"))
    if not mans:
        sys.exit(f"no cleanup manifests for {tag}")
    got = miss = bad = skipped = 0
    for man in mans:
        with gzip.open(man, "rt") as f:
            rows = [json.loads(line) for line in f][1:]
        for r in rows:
            if match and match not in r["path"]:
                continue
            dest = REPO / r["path"]
            if dest.exists():
                skipped += 1
                continue
            if not r.get("url"):
                miss += 1
                print(f"no web address recorded, rerun its route: {r['path']} ({r['route']})")
                continue
            try:
                download(r["url"], dest, timeout=120)
            except Exception as e:  # noqa: BLE001
                miss += 1
                print(f"could not download {r['url']}: {str(e)[:100]}")
                continue
            got += 1
            if r.get("sha256") and sha256(dest) != r["sha256"]:
                bad += 1
                print(f"downloaded, but the file differs from the one deleted: {r['path']}")
    print(f"restored {got}; {bad} differ from the original; {miss} need their route rerun or failed; {skipped} already present")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scope", required=True, help="scope tag, e.g. us-wi")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--restore", action="store_true")
    ap.add_argument("--match", help="with --restore: only paths containing this text")
    a = ap.parse_args()
    if a.restore:
        restore(a.scope, a.match)
    else:
        clean(a.scope, a.dry_run)


if __name__ == "__main__":
    main()
