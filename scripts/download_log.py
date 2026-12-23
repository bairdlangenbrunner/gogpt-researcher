"""The download ledger: one line per saved file in scopes/<scope>/downloads.jsonl.

Every file the research process saves to a download cache is recorded here: when, the web
address it came from, where it was saved, its size and sha256, and the route (which script or
agent task saved it and how). The ledger sits outside the cache folders, so it survives a cleanup,
and scripts/clean_work.py reads it to know each cached file's address.

Caches it covers, all mapped to their scope's ledger:
    scopes/<tag>/work/...                 harvesters
    batches/<batch>/work_scope/<task>/... agent tasks (batch us-tx-dc -> scope us-tx)
    work/sweep_<st or tag>/...            older sweep folders

Use it through `harvest_lib.log_download` in a harvester, through
`python scripts/fetch.py "<url>" --save <path>` from the shell, or through `fetch.save_url(url, path)`
in a one-off script. Never raises: a logging failure must not stop a harvest.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def scope_of(rel: Path) -> str | None:
    """The scope tag whose ledger records a repo-relative cache path, or None outside the caches."""
    parts = rel.parts
    if len(parts) >= 3 and parts[0] == "scopes":
        return parts[1]
    if len(parts) >= 4 and parts[0] == "batches" and parts[2] == "work_scope":
        try:
            from paths import scope_base
            return scope_base(parts[1])
        except Exception:  # noqa: BLE001
            return parts[1]
    if len(parts) >= 3 and parts[0] == "work" and parts[1].startswith("sweep_"):
        st = parts[1][len("sweep_"):]
        return f"us-{st}" if len(st) == 2 else st
    return None


def _sha256(p: Path) -> str | None:
    try:
        h = hashlib.sha256()
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def log_download(path, url: str, route: str = "", repo: Path | None = None) -> None:
    """Append one record for a saved file to its scope's downloads.jsonl."""
    try:
        repo = Path(repo or REPO)
        path = Path(path).resolve()
        rel = path.relative_to(repo.resolve())
        scope = scope_of(rel)
        if not scope:
            return
        exists = path.exists()
        rec = {"at": dt.datetime.now().isoformat(timespec="seconds"), "url": url, "path": str(rel),
               "bytes": path.stat().st_size if exists else None, "route": route,
               "sha256": _sha256(path) if exists else None}
        ledger = repo / "scopes" / scope / "downloads.jsonl"
        ledger.parent.mkdir(parents=True, exist_ok=True)
        with ledger.open("a") as f:
            f.write(json.dumps(rec) + "\n")
    except Exception:  # noqa: BLE001
        pass
