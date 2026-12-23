"""Free disk space in a scope's download cache without losing track of what was there.

The harvesters save every document they download under scopes/<tag>/work/ (gitignored).
Those PDFs fill the disk, and Baird clears them out routinely. This script deletes the
PDFs but writes a manifest first, so any deleted file can be fetched again:

    python scripts/clean_work.py --scope us-wi --dry-run     # what would go, nothing deleted
    python scripts/clean_work.py --scope us-wi               # write the manifest, then delete
    python scripts/clean_work.py --scope us-wi --restore     # download every deleted file again
    python scripts/clean_work.py --scope us-wi --restore --match permits/L1000
    python scripts/clean_work.py --scope us-wi --check 20    # download 20 deleted files per manifest
                                                             # to a temporary folder and compare sha256

Folders cleaned for a scope: scopes/<tag>/work/, and the older homes still on disk,
work/sweep_<tag>/ and work/sweep_<st>/ (before the scope folders, 2026-10-29) and
batches/<tag>*/work_scope/. The same rules apply in each.

Rules:
  - Only PDFs are deleted, and only a PDF whose text copy (same name, .txt) exists and is not
    empty. The text copy stays, so a harvester rerun reads it instead of downloading again
    (every harvester checks for the .txt first). A PDF with no text copy is kept.
  - A "text copy" that is not text is deleted too (rule added 2026-12-04): an audio, video or
    image file saved as .txt (Utah's public notice site posts meeting recordings), or the raw
    bytes or XML parts of a Word, Excel or RTF file. These held no readable words; a harvester
    rerun reads the Office ones properly now (fetch.office_text). They are listed in the
    manifest with kind "not_text" and are never restored.
  - In the older folders (agent task folders and old sweeps) there is no harvester to rerun, so a PDF
    is deleted only when it can be traced (rule widened 2026-12-14):
      a. its web address is known: the download ledger, a harvest record, a note, log, list or script
         line naming the file beside an address (line_pairs), or a cited address whose last part is
         the file's own distinctive name; or
      b. nothing in the research cites or checked it (Cited: staging, shard part files and their
         *.urls.jsonl checks, deliverables, existing links, the access ledger) and a download script in
         its own folder, or one above that names its folder, fetched it (makers). The manifest lists
         those scripts and the task brief under made_by; copies of them and their small input files go
         in cleanups/<stamp>_provenance.tar.gz (files that may hold a secret are left out and named).
    A PDF the research cites or checked with no address tied to it is kept and listed in the .md, and
    so is one with no address and no download script.
  - Everything else stays: real .txt copies, .json, .md, .csv, logs, spreadsheets, Word files.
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
import random
import re
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
from fetch import MEDIA_EXTS, is_media  # noqa: E402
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


def cache_roots(tag: str) -> list[Path]:
    """Every download cache folder of a scope: its scope folder and the older homes."""
    st = tag[3:] if tag.startswith("us-") else tag
    roots = [REPO / "scopes" / tag / "work"]
    roots += [REPO / "work" / n for n in dict.fromkeys((f"sweep_{tag}", f"sweep_{st}"))]
    roots += sorted((REPO / "batches").glob(f"{tag}*/work_scope"))
    return [r for r in roots if r.is_dir()]


OLD_ROUTE = ("an older download folder ({where}), written by a scope sweep before the scope folders existed; "
             "there is no harvester to rerun, so a file comes back only through its recorded web address")


def not_text(p: Path) -> str | None:
    """Why a .txt copy holds no readable text, or None when it is real text."""
    inner = Path(p.name[:-4]).suffix.lower() if p.name.lower().endswith(".txt") else ""
    if inner in MEDIA_EXTS:
        return "audio, video or image file"
    try:
        with p.open("rb") as f:
            head = f.read(4096)
    except OSError:
        return None
    if is_media(raw=head):
        return "audio, video or image file"
    if head[:5] == b"{\\rtf":
        return "RTF code, not its words"
    if b"openxmlformats.org/package/2006/content-types" in head or head[:4] == b"PK\x03\x04":
        return "the XML parts of a Word or Excel file, not its words"
    if b"\x00" in head:
        return "binary bytes (an old Word or Excel file)"
    return None


def route_for(tag: str, rel: Path, bodies: dict | None = None) -> str:
    parts = rel.parts
    if parts[0] != "scopes":
        return OLD_ROUTE.format(where="/".join(parts[:3] if parts[0] == "batches" else parts[:2]))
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
        paths = [v for v in x.values() if isinstance(v, str) and ("work/" in v or "work_scope/" in v)
                 and v.lower().endswith((".pdf", ".txt"))]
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
    roots = cache_roots(tag) + sorted((REPO / "batches").glob(f"{tag}*"))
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
            if f.name == "docs.json":   # New Mexico sweep folders: [[url, facility, file name], ...], saved as <i>_<name>.pdf
                try:
                    lst = json.loads(f.read_text(errors="replace"))
                except (json.JSONDecodeError, OSError):
                    lst = None
                if isinstance(lst, list):
                    for i, row in enumerate(lst):
                        if isinstance(row, list) and row and str(row[0]).startswith("http"):
                            for hit in f.parent.glob(f"{i}_*.pdf"):
                                idx.setdefault(str(hit.relative_to(REPO).with_suffix("")), (row[0], src))
            for p, u in pairs:
                p = p.split("gogpt-researcher/")[-1]
                if not p.startswith(("scopes/", "work/", "batches/")):
                    p = str((f.parent / p).resolve().relative_to(REPO)) if (f.parent / p).exists() else p
                stem = str(Path(p).with_suffix(""))
                idx.setdefault(stem, (u, src))
    for stem, hit in line_pairs(tag, roots).items():
        idx.setdefault(stem, hit)
    return idx


def line_pairs(tag: str, roots: list[Path]) -> dict[str, tuple[str, str]]:
    """Addresses written next to a saved PDF's name on one line of a note, log, list or script
    (an agent's "saved X.pdf from https://..." line, a CSV of name and address). Path stem -> (url, file)."""
    by_name: dict[str, list[Path]] = {}
    for root in cache_roots(tag):
        for p in root.rglob("*"):
            if p.suffix.lower() == ".pdf" and p.is_file():
                by_name.setdefault(p.name.lower(), []).append(p)
    out: dict[str, tuple[str, str]] = {}
    if not by_name:
        return out
    for root in roots:
        if not root.exists():
            continue
        for f in root.rglob("*"):
            if f.suffix.lower() not in LINE_SCAN_EXTS or not f.is_file() or is_text_copy(f):
                continue
            try:
                if f.stat().st_size > 50_000_000:
                    continue
                text = f.read_text(errors="replace")
            except OSError:
                continue
            if "http" not in text or ".pdf" not in text.lower():
                continue
            src = str(f.relative_to(REPO))
            for line in text.splitlines():
                if "http" not in line:
                    continue
                urls = [_norm(u) for u in URL_RE.findall(line)]
                for name in PDF_NAME_RE.findall(line):
                    cands = by_name.get(name.lower()) or []
                    near = [c for c in cands if f.parent in c.parents]
                    pick = near if len(near) == 1 else (cands if len(cands) == 1 else [])
                    if len(pick) != 1:
                        continue
                    same = [u for u in urls if _url_name(u) == name.lower()]
                    u = same[0] if len(same) == 1 else (urls[0] if len(urls) == 1 else None)
                    if u:
                        out.setdefault(str(pick[0].relative_to(REPO).with_suffix("")), (u, src))
    return out


URL_RE = re.compile(r"https?://[^\s\"'<>\\)\]|,`]+")
PDF_NAME_RE = re.compile(r"[A-Za-z0-9_.%\-]+\.pdf\b", re.I)
LINE_SCAN_EXTS = {".md", ".csv", ".tsv", ".log", ".txt", ".py", ".sh", ".json", ".jsonl"}
CITED_SUBDIRS = ("staging", "shards", "deliverables")
PROV_MAX_BYTES = 5_000_000
SECRET_RE = re.compile(r"(?i)(cookie|authorization|bearer|api[_-]?key|secret|passw(or)?d|token)[\"']?\s*[:=]")


def _norm(u: str) -> str:
    return u.split("#")[0].rstrip(".,;:'\"").rstrip("/")


def _url_name(u: str) -> str:
    from urllib.parse import unquote, urlparse
    return unquote(urlparse(u).path.rsplit("/", 1)[-1]).lower()


def distinctive(name: str) -> bool:
    """A file name specific enough to tie a cache file to a cited address by name alone."""
    stem = name.rsplit(".", 1)[0]
    return len(stem) >= 6 and any(c.isdigit() for c in stem)


def is_text_copy(p: Path) -> bool:
    """A .txt that is the extracted text of a document beside it (not a note or a list)."""
    if p.suffix.lower() != ".txt":
        return False
    bare = p.parent / p.name[:-4]
    return bare.exists() or any(q != p and q.stem == p.stem for q in p.parent.glob(p.stem + ".*"))


class Cited:
    """Every address the research cites or checked for a scope: staged records, shard part files and
    their url-check logs (shards/**/*.urls.jsonl), deliverables, existing links and the access ledger."""

    def __init__(self, tag: str):
        self.urls: dict[str, str] = {}                  # normalized address -> file citing it
        self.by_name: dict[str, tuple[str | None, str]] = {}   # url file name -> (address, or None if several, file)
        self.tokens: dict[str, str] = {}                # long number in a cited address -> file citing it
        files: list[Path] = []
        for b in sorted((REPO / "batches").glob(f"{tag}*")):
            for sub in CITED_SUBDIRS:
                if (b / sub).is_dir():
                    files += [f for f in (b / sub).rglob("*") if f.suffix.lower() in (".json", ".jsonl", ".md", ".csv")]
            files += sorted(b.glob("existing_links.*"))
        files += [f for f in (REPO / "scopes" / tag).glob("access_ledger.json")]
        for f in files:
            try:
                if not f.is_file() or f.stat().st_size > 200_000_000:
                    continue
                text = f.read_text(errors="replace")
            except OSError:
                continue
            src = str(f.relative_to(REPO))
            for u in URL_RE.findall(text):
                u = _norm(u)
                self.urls.setdefault(u, src)
                n = _url_name(u)
                if n:
                    old = self.by_name.get(n)
                    if old is None:
                        self.by_name[n] = (u, src)
                    elif old[0] and _norm(old[0]) != u:
                        self.by_name[n] = (None, old[1])
                for t in re.findall(r"\d{5,}", u.split("://", 1)[-1].split("/", 1)[-1]):
                    self.tokens.setdefault(t, src)

    def match(self, p: Path, url: str | None) -> tuple[bool, str | None, str | None]:
        """(cited, address found by name or None, file that cites it) for a cache file."""
        name = p.name.lower()
        if url and _norm(url) in self.urls:
            return True, None, self.urls[_norm(url)]
        hit = self.by_name.get(name)
        if hit:
            return True, (hit[0] if hit[0] and distinctive(name) else None), hit[1]
        for t in re.findall(r"\d{5,}", p.stem):
            if t in self.tokens:
                return True, None, self.tokens[t]
        return False, None, None


def task_root(p: Path) -> Path | None:
    """The agent task folder an older-cache file sits in: batches/<b>/work_scope/<task>/ or work/sweep_<x>/."""
    rel = p.relative_to(REPO).parts
    if rel[0] == "batches" and len(rel) > 4:
        return REPO.joinpath(*rel[:4])
    if rel[0] == "work" and len(rel) > 2:
        return REPO.joinpath(*rel[:2])
    return None


DOWNLOADER_RE = re.compile(r"\bcurl\b|\bwget\b|requests\.(get|post|Session)|urlretrieve|urlopen|httpx|fetch_page|save_url|fetch\.py")


def downloader(f: Path) -> bool:
    try:
        return bool(DOWNLOADER_RE.search(f.read_text(errors="replace")))
    except OSError:
        return False


def writes_into(script: Path, p: Path) -> bool:
    """A script can have saved p: it sits in p's own folder, or it names each folder between its own and p's
    (a script one level up that writes into "temple/" says "temple"). Without this, a script for one city's
    portal would be credited with another city's files saved beside it."""
    below = p.parent.relative_to(script.parent).parts
    if not below:
        return True
    try:
        text = script.read_text(errors="replace")
    except OSError:
        return False
    return all(len(part) >= 3 and re.search(r"(?<![\w-])" + re.escape(part) + r"(?![\w-])", text) for part in below)


def makers(p: Path) -> list[Path]:
    """What an older-cache file with no recorded address is traced back to: the download scripts (a .py or .sh
    that calls curl, wget, requests, fetch.py and the like) in its folder, or in a folder above it when the
    script names the folders below (writes_into), up to its task folder, plus that task's BRIEF.md. Empty when no download script is there: a brief alone does not say
    where a file came from, and an OCR or parsing script does not either."""
    top = task_root(p)
    if top is None:
        return []
    scripts, briefs, d = [], [], p.parent
    while True:
        for f in sorted(d.iterdir()):
            if not f.is_file():
                continue
            if f.suffix in (".py", ".sh") and downloader(f) and writes_into(f, p):
                scripts.append(f)
            elif f.name.upper().startswith(("BRIEF", "README")) and f.suffix == ".md":
                briefs.append(f)
        if d == top or d == REPO:
            break
        d = d.parent
    return scripts + briefs if scripts else []


def provenance_files(maker_list: list[Path]) -> set[Path]:
    """Makers plus the small task inputs beside them (job lists, API answers a script read), for the
    committed provenance bundle. Text copies and cached documents are left out."""
    out: set[Path] = set()
    for m in maker_list:
        out.add(m)
        for f in m.parent.iterdir():
            if (f.is_file() and f.suffix.lower() in (".json", ".jsonl", ".csv", ".md", ".txt")
                    and not is_text_copy(f) and f.stat().st_size <= PROV_MAX_BYTES):
                out.add(f)
    return out


def is_pdf(p: Path) -> bool:
    """A downloaded PDF: a .pdf file, or a file saved with no ending whose bytes start with %PDF- (South Carolina's
    commission harvester saves filings under their bare names)."""
    if not p.is_file():
        return False
    if p.suffix.lower() == ".pdf":
        return True
    if p.suffix:
        return False
    try:
        with open(p, "rb") as f:
            return f.read(5) == b"%PDF-"
    except OSError:
        return False


def text_copy(p: Path) -> Path:
    return p.with_suffix(".txt") if p.suffix else p.parent / (p.name + ".txt")


def candidates(tag: str):
    for work in cache_roots(tag):
        for p in sorted(work.rglob("*")):
            if is_pdf(p):
                txt = text_copy(p)
                if txt.exists() and txt.stat().st_size > 0 and not not_text(txt):
                    yield p, txt


def junk_texts(tag: str):
    for work in cache_roots(tag):
        for p in sorted(work.rglob("*.txt")):
            why = p.is_file() and not_text(p)
            if why:
                yield p, why


def clean(tag: str, dry: bool) -> None:
    roots = cache_roots(tag)
    if not roots:
        sys.exit(f"no download folders for {tag}")
    idx = url_index(tag)
    bodies = local_bodies(tag)
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M")
    rows, total, kept_no_text = [], 0, 0
    for work in roots:
        for p in sorted(work.rglob("*")):
            if is_pdf(p):
                txt = text_copy(p)
                if not (txt.exists() and txt.stat().st_size > 0) or not_text(txt):
                    kept_no_text += 1
    cited = Cited(tag)
    kept_cited_no_url: list[tuple[str, str]] = []   # cited or checked by the research, address not tied to the file
    kept_no_maker = 0
    prov: set[Path] = set()
    for p, txt in candidates(tag):
        rel = p.relative_to(REPO)
        st = p.stat()
        u = idx.get(str(rel.with_suffix("")))
        is_cited, named_url, cited_in = cited.match(p, u[0] if u else None)
        if not u and named_url:
            u = (named_url, cited_in)       # the cited address carries this file's own name
        made_by: list[Path] = []
        if rel.parts[0] != "scopes" and not u:
            # An older folder has no harvester to rerun. A file the research cites is kept until its
            # address is found. An uncited one goes only when the scripts or brief that fetched it are
            # on disk: they are copied into the committed provenance bundle, with its sha256 and kept text.
            if is_cited:
                kept_cited_no_url.append((str(rel), cited_in or ""))
                continue
            made_by = makers(p)
            if not made_by:
                kept_no_maker += 1
                continue
            prov |= provenance_files(made_by)
        rows.append({
            "path": str(rel), "bytes": st.st_size,
            "sha256": None if dry else sha256(p),
            "modified": dt.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
            "url": u[0] if u else None, "url_from": u[1] if u else None,
            "cited": is_cited, "cited_in": cited_in,
            "made_by": [str(m.relative_to(REPO)) for m in made_by] or None,
            "route": route_for(tag, rel, bodies), "text_kept": str(txt.relative_to(REPO)),
        })
        total += st.st_size
    n_pdf = len(rows)
    junk_bytes = 0
    for p, why in junk_texts(tag):
        rel = p.relative_to(REPO)
        st = p.stat()
        u = idx.get(str(rel.with_suffix(""))) or idx.get(str(rel))
        rows.append({"path": str(rel), "bytes": st.st_size, "kind": "not_text", "why": why, "sha256": None,
                     "modified": dt.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
                     "url": u[0] if u else None, "url_from": u[1] if u else None,
                     "route": route_for(tag, rel, bodies)})
        junk_bytes += st.st_size
        total += st.st_size
    with_url = sum(1 for r in rows if r["url"])
    print(f"{tag}: {n_pdf} PDFs with a text copy, {(total - junk_bytes) / 1e9:.2f} GB; "
          f"{len(rows) - n_pdf} text copies that are not text, {junk_bytes / 1e9:.2f} GB; web address known for {with_url}; "
          f"{kept_no_text} PDFs without a usable text copy are kept; in older folders, "
          f"{sum(1 for r in rows if r.get('made_by'))} uncited PDFs with no address go, traced to the scripts or brief "
          f"that fetched them ({len(prov)} files, {sum(f.stat().st_size for f in prov) / 1e6:.1f} MB, go in the provenance "
          f"bundle), {len(kept_cited_no_url)} PDFs the research cites or checked are kept until their address is found, "
          f"{kept_no_maker} PDFs with no address and no script or brief are kept; folders: "
          + ", ".join(str(r.relative_to(REPO)) for r in roots))
    if dry or not rows:
        return
    out_dir = REPO / "scopes" / tag / "cleanups"
    out_dir.mkdir(parents=True, exist_ok=True)
    man = out_dir / f"{stamp}.jsonl.gz"
    bundle = out_dir / f"{stamp}_provenance.tar.gz"
    skipped_secret: list[str] = []
    if prov:
        with tarfile.open(bundle, "w:gz") as tf:
            for f in sorted(prov):
                try:
                    if SECRET_RE.search(f.read_text(errors="replace")):
                        skipped_secret.append(str(f.relative_to(REPO)))
                        continue
                except OSError:
                    continue
                tf.add(f, arcname=str(f.relative_to(REPO)))
        for r in rows:
            if r.get("made_by"):
                r["provenance"] = bundle.name
    with gzip.open(man, "wt") as f:
        f.write(json.dumps({"scope": tag, "cleaned": stamp,
                            "rule": "PDFs with a non-empty .txt copy (text copies kept), and .txt copies that are not text; "
                                    "in older folders only PDFs with a known address, or uncited PDFs traced to the "
                                    "scripts or brief that fetched them (copied into the provenance bundle)",
                            "provenance": bundle.name if prov else None, "not_bundled_may_hold_secret": skipped_secret,
                            "folders": [str(r.relative_to(REPO)) for r in roots],
                            "files": len(rows), "bytes": total, "with_url": with_url}) + "\n")
        for r in rows:
            f.write(json.dumps(r) + "\n")
    by_route: dict[str, list] = {}
    for r in rows:
        key = r["route"].split(" --only ")[0] + (f" ({Path(r['path']).parts[4]})" if " --only " in r["route"] else "")
        by_route.setdefault(("Not text: " if r.get("kind") == "not_text" else "") + key, []).append(r)
    n_junk = len(rows) - n_pdf
    lines = [f"# Download cache cleanup: {tag}, {stamp}", "",
             f"Deleted {n_pdf} PDFs ({(total - junk_bytes) / 1e9:.2f} GB) from " + ", ".join(f"{r.relative_to(REPO)}/" for r in roots)
             + ". Each one's text copy was kept. "
             f"The full list, with each file's web address where known and its sha256, is {man.name} in this folder. "
             f"To download them again: python scripts/clean_work.py --scope {tag} --restore", ""]
    if n_junk:
        lines += [f"Also deleted {n_junk} text copies that held no text ({junk_bytes / 1e9:.2f} GB): recordings, images and the raw "
                  "parts of Word, Excel or RTF files. They are not restored; a harvester rerun reads the Word, Excel and RTF "
                  "files properly.", ""]
    n_traced = sum(1 for r in rows if r.get("made_by"))
    if n_traced:
        lines += [f"{n_traced} of the deleted PDFs had no recorded web address. None is cited or checked anywhere in the "
                  "research. Each one's text copy, sha256 and the scripts or brief that fetched it are kept: the manifest lists "
                  f"them per file under made_by, and copies of those scripts, briefs and their small input files are in "
                  f"{bundle.name} in this folder.", ""]
        if skipped_secret:
            lines += ["These files were left out of the bundle because they may hold a cookie, key or password: "
                      + ", ".join(skipped_secret) + ".", ""]
    lines += [f"{kept_no_text} PDFs had no usable text copy and were kept. {len(kept_cited_no_url)} PDFs in the older folders "
              "are cited or checked by the research but have no recorded web address, so they were kept until it is found. "
              f"{kept_no_maker} more had no address and no script or brief beside them, and were kept.", ""]
    if kept_cited_no_url:
        lines += ["## Cited or checked, address not found", ""]
        lines += [f"- {path} (named in {src})" for path, src in kept_cited_no_url[:500]]
        lines.append("")
    lines += ["## By route", ""]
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
    import drive_store  # noqa: E402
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
            if r.get("kind") == "not_text":
                continue
            dest = REPO / r["path"]
            if dest.exists():
                skipped += 1
                continue
            if drive_store.fetch_path(r["path"], dest):      # the shared drive copy first (drive_store.py)
                got += 1
                continue
            if not r.get("url"):
                miss += 1
                how = (f"made by {', '.join(r['made_by'])} (copies in cleanups/{r.get('provenance')})"
                       if r.get("made_by") else f"rerun its route: {r['route']}")
                print(f"no web address recorded: {r['path']}; text kept at {r.get('text_kept')}; {how}")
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


def check(tag: str, n: int, seed: int = 0) -> None:
    """Download up to n deleted files per manifest into a temporary folder and compare each with the
    sha256 recorded before deletion. Nothing is written into the scope's folders."""
    from fetch import download  # noqa: E402
    mans = sorted((REPO / "scopes" / tag / "cleanups").glob("*.jsonl.gz"))
    if not mans:
        sys.exit(f"no cleanup manifests for {tag}")
    tally = {"same": 0, "differs": 0, "not a PDF": 0, "failed": 0, "no address": 0}
    tmp = Path(tempfile.mkdtemp(prefix=f"clean_check_{tag}_"))
    try:
        for man in mans:
            with gzip.open(man, "rt") as f:
                rows = [json.loads(line) for line in f][1:]
            rows = [r for r in rows if r.get("kind") != "not_text"]
            tally["no address"] += sum(1 for r in rows if not r.get("url"))
            pool = [r for r in rows if r.get("url")]
            for i, r in enumerate(random.Random(seed).sample(pool, min(n, len(pool)))):
                dest = tmp / f"{i}.pdf"
                try:
                    download(r["url"], dest, timeout=120)
                except Exception as e:  # noqa: BLE001
                    tally["failed"] += 1
                    print(f"  failed: {r['url']} ({str(e)[:80]})")
                    continue
                if dest.read_bytes()[:5] != b"%PDF-":
                    tally["not a PDF"] += 1
                    print(f"  not a PDF (a web page or an error came back): {r['url']}")
                elif r.get("sha256") and sha256(dest) != r["sha256"]:
                    tally["differs"] += 1
                else:
                    tally["same"] += 1
                dest.unlink(missing_ok=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{tag}: " + "; ".join(f"{k} {v}" for k, v in tally.items())
          + " (\"no address\" counts every deleted PDF in the manifests with no recorded web address)")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scope", required=True, help="scope tag, e.g. us-wi")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--restore", action="store_true")
    ap.add_argument("--match", help="with --restore: only paths containing this text")
    ap.add_argument("--check", type=int, metavar="N", help="download N deleted files per manifest to a temporary folder and compare")
    a = ap.parse_args()
    if a.check:
        check(a.scope, a.check)
    elif a.restore:
        restore(a.scope, a.match)
    else:
        clean(a.scope, a.dry_run)


if __name__ == "__main__":
    main()
