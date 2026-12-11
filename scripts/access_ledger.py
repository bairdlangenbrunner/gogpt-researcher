"""
The access ledger: one place per scope that says what was opened and what was not.

The record of access is spread over several files. This script merges them into
`scopes/<tag>/access_ledger.json` (read by state_gate.py's `access-ledger` gate) and
`scopes/<tag>/access_ledger.md` (written for a person). The scope folder holds it, not the
batch folder, because a source that is walled today is walled for the next cycle too.
Each run refreshes both files in place; git keeps the old versions.

Inputs (all optional; whatever exists is used):
  scopes/<tag>/coverage.json            the source list (ids, names, addresses, human_wall)
  batches/<tag>/access_proof.json       access_check.py results per source
  batches/<tag>/access_retry.json       access_audit.py --retry results per address
  batches/<tag>/shards/*.json           source_log give-ups (blocked, dead)
  batches/<tag>/shards/*.urls.jsonl     citation checks
  work/fetch_failures.jsonl             reads the whole fetch ladder could not finish (this scope)
  scopes/<tag>/downloads.jsonl          every saved document (harvest_lib.log_download)
  scopes/<tag>/access_attempts.jsonl    attempts recorded by hand, one JSON object per line:
      date, source_id, url, route, result, detail, by
      route  fetch_ladder | render | host_variant | site_api | harvester | wayback |
             archive_today | other_copy | search
      result ok | partial | fail  (also `na`: the route does not apply; needs a `detail` saying why)
  batches/<tag>/coverage.json           the run's answers (`read` lists)

Three sections, newest result per address: Opened; Opened only in part; Could not open.

The route rule. A "could not open" row is complete only when its attempts cover every route
that applies: fetch_ladder, render, host_variant, site_api, wayback, archive_today, other_copy,
and also harvester when the source is a portal, search form or paged table (role permit_record
or local_records, a docket system, or a proof kind of table, json or api). A route is waived
only by an attempt with result `na` and a `detail` saying why (for example "no host variants:
single https host, www does not resolve").

    python scripts/access_ledger.py --scope us-va                 # write the ledger
    python scripts/access_ledger.py --rollup                      # campaigns/q4-2026/access_walls.md
    python scripts/access_ledger.py --add --scope us-va --source scc-dockets \\
        --url https://example.gov/x --route host_variant --result fail --detail "bare host: no answer"
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import scope_base  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
ROUTES = ("fetch_ladder", "render", "host_variant", "site_api", "harvester", "wayback",
          "archive_today", "other_copy", "search")
RESULTS = ("ok", "partial", "fail", "na")
REQUIRED = ("fetch_ladder", "render", "host_variant", "site_api", "wayback", "archive_today", "other_copy")
PORTAL_ROLES = ("permit_record", "local_records")
PORTAL_KINDS = ("table", "json", "api")
LEDGER_JSON = "access_ledger.json"
LEDGER_MD = "access_ledger.md"
ATTEMPTS = "access_attempts.jsonl"
ROLLUP = REPO / "campaigns" / "q4-2026" / "access_walls.md"
SECTIONS = ("opened", "partial", "could_not_open")
PLAIN_ROUTE = {
    "fetch_ladder": "the fetch ladder", "render": "a full Chrome page load", "host_variant": "another form of the address",
    "site_api": "the site's own data call", "harvester": "a harvester script", "wayback": "a Wayback copy",
    "archive_today": "archive.today", "other_copy": "another copy of the document", "search": "a search for the document",
}


# ----------------------------------------------------------- helpers ---

def norm(url: str) -> str:
    """An address without scheme, www, fragment or trailing slash, for matching."""
    u = (url or "").strip()
    u = re.sub(r"^https?://", "", u, flags=re.I).split("#")[0]
    u = re.sub(r"^www\.", "", u, flags=re.I).rstrip("/")
    return u.lower()


def host(url: str) -> str:
    s = norm(url)
    return s.split("/", 1)[0].split("?", 1)[0]


def _read_json(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _read_jsonl(p: Path) -> list[dict]:
    out = []
    try:
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return out
    for ln in lines:
        try:
            rec = json.loads(ln)
        except ValueError:
            continue
        if isinstance(rec, dict):
            out.append(rec)
    return out


def _ws(x) -> str:
    return re.sub(r"\s+", " ", str(x or "")).strip()


def is_portal(src: dict) -> bool:
    proof = src.get("proof") or {}
    role = _ws(src.get("role")).lower()
    sid = _ws(src.get("id")).lower()
    return (role in PORTAL_ROLES or "docket" in role or "docket" in sid
            or _ws(proof.get("kind")).lower() in PORTAL_KINDS)


def required_routes(portal: bool) -> tuple[str, ...]:
    return REQUIRED + (("harvester",) if portal else ())


def missing_routes(tried: list[dict], portal: bool) -> list[str]:
    """Routes a could-not-open row still lacks. A route counts when an attempt on it ends ok,
    partial or fail; `na` counts only with a detail."""
    have = set()
    for t in tried:
        r, res = t.get("route"), t.get("result")
        if res in ("ok", "partial", "fail") or (res == "na" and _ws(t.get("detail"))):
            have.add(r)
    return [r for r in required_routes(portal) if r not in have]


# ------------------------------------------------------------ events ---

def _event(url, date, route, result, detail="", origin="", source_id=""):
    return {"url": url or "", "date": _ws(date), "route": route, "result": result,
            "detail": _ws(detail), "origin": origin, "source_id": source_id}


def _proof_events(proof: dict) -> list[dict]:
    out = []
    for sid, r in (proof.get("sources") or {}).items():
        if not isinstance(r, dict):
            continue
        res = "ok" if r.get("ok") else "fail"
        raw = _ws(r.get("route"))
        toks = [t.strip() for t in raw.split(",") if t.strip()] or ["curl"]
        d = r.get("checked") or proof.get("checked") or ""
        why = _ws(r.get("reason"))
        base = f"route {raw or 'curl'}" + (f"; {why}" if why and res == "fail" else "")
        for url in {r.get("url"), r.get("final_url")} - {None, ""}:
            out.append(_event(url, d, "fetch_ladder", res, base, "access_proof", sid))
            if "browser_render" in toks:
                out.append(_event(url, d, "render", res, base, "access_proof", sid))
            if any(t.startswith("direct_") for t in toks):
                out.append(_event(url, d, "site_api", res, base, "access_proof", sid))
    return out


def _retry_events(retry: dict) -> list[dict]:
    out = []
    for url, r in retry.items():
        if not isinstance(r, dict) or "ok" not in r:
            continue
        out.append(_event(url, r.get("ts"), "fetch_ladder", "ok" if r.get("ok") else "fail",
                          r.get("reason"), "access_retry"))
        arch = r.get("archive")
        if isinstance(arch, dict) and arch.get("checked"):
            snaps = arch.get("snapshots") or []
            out.append(_event(url, r.get("ts"), "wayback", "ok" if snaps else "fail",
                              f"{len(snaps)} saved copies" if snaps else "no saved copy", "access_retry"))
    return out


def _shard_events(batch: Path) -> list[dict]:
    try:
        from access_audit import source_log_gave_up
        gave = source_log_gave_up([batch])
    except Exception:  # noqa: BLE001
        return []
    return [_event(u, "", "search", "fail", r.get("reason"), "shard") for u, r in gave.items()]


def _failure_events(scope: str) -> list[dict]:
    p = REPO / "work" / "fetch_failures.jsonl"
    out = []
    for rec in _read_jsonl(p):
        if rec.get("batch") != scope or not rec.get("url"):
            continue
        notes = [str(n) for n in rec.get("notes") or []]
        d, why = rec.get("ts"), f"status {rec.get('status')}"
        if "harvester" in notes:
            out.append(_event(rec["url"], d, "harvester", "fail", why + "; " + "; ".join(n for n in notes if n != "harvester"),
                              "fetch_failures"))
            continue
        out.append(_event(rec["url"], d, "fetch_ladder", "fail", why, "fetch_failures"))
        if "browser_render" in notes:
            out.append(_event(rec["url"], d, "render", "fail", why, "fetch_failures"))
    return out


def _attempt_events(scope_path: Path) -> list[dict]:
    out = []
    for rec in _read_jsonl(scope_path / ATTEMPTS):
        route, res = _ws(rec.get("route")), _ws(rec.get("result")).lower()
        if route not in ROUTES or res not in RESULTS:
            continue
        e = _event(rec.get("url"), rec.get("date"), route, res, rec.get("detail"),
                   "attempt:" + _ws(rec.get("by") or "hand"), _ws(rec.get("source_id")))
        out.append(e)
    return out


def _coverage_events(batch: Path, sources: list[dict]) -> tuple[list[dict], dict]:
    """The run's own answers: a searched entry with a `read` list is an ok read."""
    cov = _read_json(batch / "coverage.json")
    entries = cov.get("sources") if isinstance(cov, dict) else None
    out, reads = [], {}
    if not isinstance(entries, dict):
        return out, reads
    by_id = {s.get("id"): s for s in sources}
    for sid, e in entries.items():
        if not isinstance(e, dict) or sid not in by_id:
            continue
        read = [r for r in (e.get("read") or []) if _ws(r)] if isinstance(e.get("read"), list) else []
        reads[sid] = {"items": len(read), "date": _ws(e.get("date")), "status": _ws(e.get("status"))}
        if _ws(e.get("status")).lower() == "searched" and read:
            route = "fetch_ladder" if any(str(r).startswith("http") for r in read) else "harvester"
            out.append(_event(by_id[sid].get("url"), e.get("date"), route, "ok",
                              f"{len(read)} items listed as read in the run's answers", "coverage", sid))
    return out, reads


# ------------------------------------------------------- assignment ---

def _addresses(src: dict, proof_rec: dict | None) -> set[str]:
    a = {src.get("url"), (src.get("proof") or {}).get("sample"), (src.get("proof") or {}).get("url")}
    if proof_rec:
        a |= {proof_rec.get("url"), proof_rec.get("final_url")}
    return {norm(x) for x in a if x and str(x).startswith("http")}


def _common_prefix_len(a: str, b: str) -> int:
    n = 0
    for x, y in zip(a.split("/"), b.split("/")):
        if x != y:
            break
        n += 1
    return n


def assign(url: str, sources: list[dict], addrs: dict[str, set[str]], exact_only: bool = False) -> str | None:
    """The source an address belongs to: an exact address match, else the same host with the
    longest shared path."""
    n = norm(url)
    for s in sources:
        if n in addrs[s["id"]]:
            return s["id"]
    if exact_only:
        return None
    h = host(url)
    best, score = None, 0
    for s in sources:
        for a in addrs[s["id"]]:
            if host(a) == h:
                sc = _common_prefix_len(a, n) + 1
                if sc > score:
                    best, score = s["id"], sc
    return best


# ------------------------------------------------------------- build ---

def _newest(events: list[dict]) -> dict | None:
    best = None
    for i, e in enumerate(events):
        key = (e["date"], i)
        if best is None or key >= best[0]:
            best = (key, e)
    return best[1] if best else None


def _state(events: list[dict]) -> str:
    """opened | partial | could_not_open from a source's events (newest result per address)."""
    ev = [e for e in events if e["result"] in ("ok", "partial", "fail")]
    per: dict[str, list[dict]] = defaultdict(list)
    for e in ev:
        if e["route"] in ("fetch_ladder", "harvester", "site_api", "render", "other_copy", "search", "host_variant",
                          "wayback", "archive_today"):
            per[norm(e["url"]) or e["origin"]].append(e)
    newest = [x for x in (_newest(v) for v in per.values()) if x]
    if not newest:
        return "could_not_open"
    top = _newest(ev)
    if top and top["result"] == "partial":
        return "partial"
    if any(x["result"] == "ok" and x["route"] in ("fetch_ladder", "harvester", "site_api", "render", "other_copy",
                                                  "host_variant") for x in newest):
        return "opened"
    if any(x["result"] == "partial" for x in newest):
        return "partial"
    return "could_not_open"


def _tried(events: list[dict]) -> list[dict]:
    """Every route tried, the newest result per route and address."""
    best: dict[tuple, dict] = {}
    for i, e in enumerate(events):
        k = (e["route"], norm(e["url"]))
        if k not in best or (e["date"], i) >= (best[k]["date"], best[k]["_i"]):
            best[k] = {**e, "_i": i}
    out = [{k: v for k, v in e.items() if k != "_i"} for e in best.values()]
    out.sort(key=lambda e: (ROUTES.index(e["route"]) if e["route"] in ROUTES else 99, e["date"]))
    return out


def build(scope: str, now: dt.datetime | None = None, repo: Path | None = None) -> dict:
    repo = repo or REPO
    scope_path = repo / "scopes" / scope_base(scope)
    batch = repo / "batches" / scope
    sources = [s for s in (_read_json(scope_path / "coverage.json") or []) if isinstance(s, dict) and s.get("id")]
    proof = _read_json(batch / "access_proof.json") or {}
    retry = _read_json(batch / "access_retry.json") or {}
    proof_by = proof.get("sources") or {}
    addrs = {s["id"]: _addresses(s, proof_by.get(s["id"])) for s in sources}

    events: list[dict] = []
    events += _proof_events(proof)
    events += _retry_events(retry if isinstance(retry, dict) else {})
    events += _shard_events(batch)
    events += _failure_events(scope)
    events += _attempt_events(scope_path)
    cov_events, reads = _coverage_events(batch, sources)
    events += cov_events

    by_source: dict[str, list[dict]] = defaultdict(list)
    extras: dict[str, list[dict]] = defaultdict(list)
    for e in events:
        sid = e["source_id"] if e["source_id"] in addrs else None
        if sid is None and e["url"]:
            sid = assign(e["url"], sources, addrs, exact_only=e["origin"].startswith("attempt:"))
        if sid:
            by_source[sid].append(e)
        elif e["url"]:
            extras[norm(e["url"])].append(e)

    downloads: dict[str, dict] = defaultdict(lambda: {"documents": 0, "bytes": 0, "newest": "", "route": ""})
    for rec in _read_jsonl(scope_path / "downloads.jsonl"):
        if not rec.get("url"):
            continue
        sid = assign(rec["url"], sources, addrs)
        if sid:
            d = downloads[sid]
            d["documents"] += 1
            d["bytes"] += int(rec.get("bytes") or 0)
            if (rec.get("at") or "") >= d["newest"]:
                d["newest"], d["route"] = rec.get("at") or "", _ws(rec.get("route"))
    for sid, d in downloads.items():
        by_source[sid].append(_event(next(iter(addrs[sid]), ""), d["newest"], "harvester", "ok",
                                     f"{d['documents']} documents saved; {d['route']}", "downloads", sid))

    rows = {k: [] for k in SECTIONS}
    for s in sources:
        sid = s["id"]
        ev = by_source.get(sid, [])
        state = _state(ev)
        tried = _tried(ev)
        portal = is_portal(s)
        row = {
            "source_id": sid, "source_name": _ws(s.get("name")), "address": s.get("url") or "",
            "role": _ws(s.get("role")), "portal": portal, "section": state,
            "read": {"documents_saved": downloads[sid]["documents"] if sid in downloads else 0,
                     "bytes_saved": downloads[sid]["bytes"] if sid in downloads else 0,
                     "items_listed_as_read": reads.get(sid, {}).get("items", 0),
                     "proof_bytes": (proof_by.get(sid) or {}).get("bytes"),
                     "saved_copy": (proof_by.get(sid) or {}).get("sample") or ""},
            "routes_tried": tried,
            "worked_via": "",
            "archive": _archive(tried),
            "other_copies": [t for t in tried if t["route"] == "other_copy"],
            "human_wall": _ws(s.get("human_wall") or (proof_by.get(sid) or {}).get("human_wall")),
            "depends_on": s.get("plants") or s.get("leads") or [],
            "date": (_newest(ev) or {}).get("date", ""),
        }
        oks = [t for t in tried if t["result"] == "ok" and t["route"] in
               ("fetch_ladder", "harvester", "site_api", "render", "other_copy", "host_variant")]
        if oks and state != "could_not_open":
            w = _newest(oks)
            row["worked_via"] = PLAIN_ROUTE.get(w["route"], w["route"]) + (f" ({w['detail']})" if w["detail"] else "")
        if state == "could_not_open":
            row["missing_routes"] = missing_routes(tried, portal)
            row["complete"] = not row["missing_routes"]
        rows[state].append(row)

    other_ok = 0
    for n, ev in sorted(extras.items()):
        top = _newest([e for e in ev if e["result"] in ("ok", "partial", "fail")
                       and e["route"] not in ("wayback", "archive_today")])
        if top is None:
            continue
        if top["result"] == "ok":
            other_ok += 1
            continue
        tried = _tried(ev)
        sec = "partial" if top["result"] == "partial" else "could_not_open"
        row = {"source_id": "", "source_name": f"cited page on {host(top['url'])}", "address": top["url"],
               "role": "", "portal": False, "section": sec,
               "read": {"documents_saved": 0, "bytes_saved": 0, "items_listed_as_read": 0, "proof_bytes": None,
                        "saved_copy": ""},
               "routes_tried": tried, "worked_via": "", "archive": _archive(tried),
               "other_copies": [t for t in tried if t["route"] == "other_copy"],
               "human_wall": "", "depends_on": [], "date": top["date"]}
        if sec == "could_not_open":
            row["missing_routes"] = missing_routes(tried, False)
            row["complete"] = not row["missing_routes"]
        rows[sec].append(row)

    staging = batch / "staging"
    newest = max((p.stat().st_mtime for p in staging.glob("**/*") if p.is_file()), default=None) if staging.is_dir() else None
    gone = rows["could_not_open"]
    return {
        "scope": scope,
        "generated": (now or dt.datetime.now()).isoformat(timespec="seconds"),
        "sources_listed": len(sources),
        "summary": {"opened": len(rows["opened"]), "partial": len(rows["partial"]),
                    "could_not_open": len(gone),
                    "incomplete_give_ups": sum(1 for r in gone if not r["complete"]),
                    "other_cited_pages_that_load": other_ok},
        "opened": rows["opened"], "partial": rows["partial"], "could_not_open": gone,
        "staging_newest": dt.datetime.fromtimestamp(newest).isoformat(timespec="seconds") if newest else "",
    }


def _archive(tried: list[dict]) -> dict:
    out = {}
    for r in ("wayback", "archive_today"):
        t = [x for x in tried if x["route"] == r]
        if t:
            n = _newest(t)
            out[r] = {"result": n["result"], "date": n["date"], "detail": n["detail"]}
    return out


# ---------------------------------------------------------- markdown ---

def _read_text(r: dict) -> str:
    rd = r["read"]
    bits = []
    if rd.get("documents_saved"):
        bits.append(f"{rd['documents_saved']} saved documents")
    if rd.get("items_listed_as_read"):
        bits.append(f"{rd['items_listed_as_read']} items listed as read in the run's answers")
    if rd.get("proof_bytes"):
        bits.append(f"a test read of {int(rd['proof_bytes']):,} bytes")
    return ", ".join(bits) or "nothing counted"


def _tries_text(r: dict) -> str:
    if not r["routes_tried"]:
        return "none recorded"
    parts = []
    for t in r["routes_tried"]:
        res = {"ok": "worked", "partial": "partly worked", "fail": "failed", "na": "does not apply"}.get(t["result"], t["result"])
        s = f"{PLAIN_ROUTE.get(t['route'], t['route'])} {res}"
        if t["date"]:
            s += f" on {t['date'][:10]}"
        if t["detail"]:
            s += f" ({t['detail'].rstrip('.')})"
        if s not in parts:
            parts.append(s)
    return "; ".join(parts) + "."


def markdown(led: dict) -> str:
    s = led["summary"]
    L = [f"# Access ledger: {led['scope']}", "",
         f"Written {led['generated'].replace('T', ' ')}. {led['sources_listed']} sources are on the scope's list. "
         f"{s['opened']} opened, {s['partial']} opened only in part, {s['could_not_open']} could not be opened "
         f"({s['incomplete_give_ups']} of those still lack a route). {s['other_cited_pages_that_load']} other cited pages load.", ""]
    titles = {"opened": "Opened", "partial": "Opened only in part", "could_not_open": "Could not open"}
    for sec in SECTIONS:
        L += [f"## {titles[sec]}", ""]
        if not led[sec]:
            L += ["None.", ""]
            continue
        for r in led[sec]:
            L += [f"### {r['source_name'] or r['address']}", "", f"Address: {r['address']}", ""]
            L.append(f"Read: {_read_text(r)}." + (f" Saved copy: {r['read']['saved_copy']}." if r["read"].get("saved_copy") else ""))
            if r["worked_via"]:
                L.append(f"Worked through: {r['worked_via']}.")
            if sec != "opened" or r["routes_tried"]:
                L.append(f"Routes tried: {_tries_text(r)}")
            if sec == "could_not_open":
                a = r["archive"]
                L.append("Archives: " + ("; ".join(f"{PLAIN_ROUTE[k]} {v['result']}" + (f" ({v['detail']})" if v["detail"] else "") for k, v in a.items()) if a else "not looked up yet") + ".")
                oc = r["other_copies"]
                L.append("Other copies looked for: " + ("; ".join(x["detail"] or x["result"] for x in oc) if oc else "none recorded") + ".")
                if r["missing_routes"]:
                    L.append("Still to try: " + ", ".join(PLAIN_ROUTE[m] for m in r["missing_routes"]) + ".")
                else:
                    L.append("Every route that applies has been tried.")
            if r["human_wall"]:
                L.append(f"What a person must do: {r['human_wall']}")
            if r["depends_on"]:
                L.append("Plants or leads that depend on it: " + ", ".join(map(str, r["depends_on"])) + ".")
            L.append("")
    return "\n".join(L).rstrip() + "\n"


# ------------------------------------------------------------ rollup ---

def rollup(repo: Path | None = None, out: Path | None = None) -> str:
    repo = repo or REPO
    out = out or (repo / "campaigns" / "q4-2026" / "access_walls.md")
    rows = []
    for p in sorted((repo / "scopes").glob("*/" + LEDGER_JSON)):
        led = _read_json(p)
        if not isinstance(led, dict):
            continue
        for r in led.get("could_not_open") or []:
            rows.append((led.get("scope") or p.parent.name, r))
    L = ["# Open access walls", "",
         "Every source that no route has opened yet, across all scopes with an access ledger. Each scope's own ledger has the full list of routes tried. "
         "A person clears these in one sitting: open the address in a browser, sign in or send the records request, then save what it holds into the scope's work folder and record it with `access_ledger.py --add`.", ""]
    if not rows:
        L += ["No open walls.", ""]
    else:
        L += ["| Scope | Source | Address | What a person must do | Routes still to try |", "|---|---|---|---|---|"]
        for scope, r in rows:
            cell = lambda x: _ws(x).replace("|", "/")  # noqa: E731
            todo = ", ".join(PLAIN_ROUTE.get(m, m) for m in r.get("missing_routes") or []) or "none"
            L.append(f"| {scope} | {cell(r.get('source_name'))} | {cell(r.get('address'))} | "
                     f"{cell(r.get('human_wall')) or 'not yet written'} | {todo} |")
        L.append("")
    text = "\n".join(L)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    return text


# ------------------------------------------------------------- chase ---

CHASE_BY = "access_ledger --chase"
RETRY_PREFIX = "retry next chase:"
AUTOMATED = ("fetch_ladder", "host_variant", "render", "wayback", "archive_today")
PERSON_ONLY = ("site_api", "other_copy")
LOCK_WAIT = 120          # seconds to wait for the shared Chrome lock before skipping a render
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")


def variants(url: str) -> list[str]:
    """The other forms of an address: www and bare host, http and https, with and without a
    trailing slash. The original is not in the list."""
    sp = urlsplit(url)
    if not sp.scheme or not sp.netloc:
        return []
    hosts = {sp.netloc}
    hosts.add(sp.netloc[4:] if sp.netloc.lower().startswith("www.") else "www." + sp.netloc)
    paths = {sp.path}
    if sp.path.endswith("/"):
        paths.add(sp.path.rstrip("/"))
    else:
        paths.add(sp.path + "/")
    out = []
    for scheme in ("https", "http"):
        for h in sorted(hosts):
            for pth in sorted(paths):
                u = f"{scheme}://{h}{pth}" + (f"?{sp.query}" if sp.query else "")
                if u != url and u not in out:
                    out.append(u)
    return out


def _loaded(status: str, text: str) -> bool:
    return str(status) == "200" and len((text or "").strip()) >= 200


def run_fetch_ladder(url: str) -> tuple[str, str, str]:
    """The exact address through fetch.py's whole ladder (for a row the proof never covered)."""
    import fetch
    try:
        pg = fetch.fetch_page(url, timeout=45)
    except Exception as e:  # noqa: BLE001
        return "fail", f"the fetch ladder raised {type(e).__name__}", ""
    if _loaded(pg.status, pg.text):
        return "ok", "answered 200", url
    return "fail", f"the fetch ladder ended with status {pg.status}", ""


def run_host_variant(url: str) -> tuple[str, str, str]:
    """Each variant through fetch.py's ladder. Returns (result, detail, address that answered)."""
    import fetch
    tried = []
    vs = variants(url)
    if not vs:
        return "na", "no variants: the address has no scheme and host to vary", ""
    for v in vs:
        try:
            pg = fetch.fetch_page(v, timeout=45)
            st, tx = pg.status, pg.text
        except Exception as e:  # noqa: BLE001
            st, tx = "000", ""
            tried.append(f"{v}: {type(e).__name__}")
            continue
        if _loaded(st, tx):
            return "ok", f"{v} answered 200", v
        tried.append(f"{v}: {st}")
    return "fail", "no variant opened: " + "; ".join(tried), ""


def _chrome_lock_free(wait: float = LOCK_WAIT, poll: float = 5.0, sleep=None, now=None) -> bool:
    """True when the shared Chrome lock (work/chrome.lock) is free within `wait` seconds. The lock is
    taken and let go again at once; render() takes it itself."""
    import time
    sleep = sleep or time.sleep
    now = now or time.monotonic
    try:
        import fcntl
        from paths import work_dir
        p = work_dir() / "chrome.lock"
        p.parent.mkdir(parents=True, exist_ok=True)
    except ImportError:
        return True
    end = now() + wait
    with open(p, "a+") as fh:
        while True:
            try:
                fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
                fcntl.flock(fh, fcntl.LOCK_UN)
                return True
            except OSError:
                if now() >= end:
                    return False
                sleep(poll)


def run_render(url: str) -> tuple[str, str, str]:
    if not _chrome_lock_free():
        return "fail", f"{RETRY_PREFIX} the shared Chrome lock was held for over {LOCK_WAIT // 60} minutes", ""
    try:
        from cf_clearance import render
        r = render(url, wait=60)
    except Exception as e:  # noqa: BLE001
        return "fail", f"Chrome load failed: {type(e).__name__}: {str(e)[:120]}", ""
    if r.get("challenge"):
        return "fail", "the bot check did not clear in Chrome", ""
    if _loaded(r.get("status"), r.get("html") or "") or (r.get("body") and str(r.get("status")) == "200"):
        return "ok", f"Chrome load answered {r.get('status')}", r.get("final_url") or url
    return "fail", f"Chrome load answered {r.get('status')} with {len(r.get('html') or '')} characters", ""


def run_wayback(url: str) -> tuple[str, str, str]:
    """The Wayback index for the exact address, then for the path prefix."""
    import url_verifier as uv
    snaps = uv._wayback_snapshots(url, limit=1)
    if snaps == "lookup-failed":
        return "fail", "the Wayback index did not answer (lookup failed, try again later)", ""
    if snaps:
        return "ok", f"saved copy {snaps[0][0]}", snaps[0][0]
    prefix = url.rsplit("/", 1)[0] + "/"
    if prefix.count("/") > 2:
        out = uv._archive_get("http://web.archive.org/cdx/search/cdx?url=" + prefix
                              + "*&filter=statuscode:200&collapse=urlkey&fl=timestamp,original&limit=-3")
        rows = [ln.split(" ", 1) for ln in (out or "").strip().splitlines() if " " in ln]
        if rows:
            ts, orig = rows[-1]
            return "partial", f"no copy of the exact address; a copy under the same path: https://web.archive.org/web/{ts}/{orig}", ""
    return "fail", "the Wayback index has no copy of the address or of its path", ""


def run_archive_today(url: str) -> tuple[str, str, str]:
    try:
        import requests
        r = requests.get("https://archive.ph/newest/" + url, headers={"User-Agent": UA}, timeout=40, allow_redirects=True)
    except Exception as e:  # noqa: BLE001
        return "fail", f"could not reach archive.today: {type(e).__name__}: {str(e)[:100]}", ""
    if r.status_code == 200 and "/newest/" not in r.url and host(r.url) in ("archive.ph", "archive.today", "archive.is", "archive.md", "archive.vn"):
        return "ok", f"saved copy {r.url}", r.url
    if r.status_code == 404:
        return "fail", "archive.today has no copy", ""
    return "fail", f"archive.today answered {r.status_code} and gave no copy (it often asks a script for a puzzle)", ""


RUNNERS = {"fetch_ladder": run_fetch_ladder, "host_variant": run_host_variant, "render": run_render, "wayback": run_wayback,
           "archive_today": run_archive_today}


def needed_routes(row: dict) -> list[str]:
    """The automated routes a could-not-open row still needs: missing ones, and any whose newest
    attempt was a skipped render marked for a retry."""
    need = [r for r in row.get("missing_routes") or [] if r in AUTOMATED]
    for t in row.get("routes_tried") or []:
        if t["route"] in AUTOMATED and t["route"] not in need and _ws(t.get("detail")).startswith(RETRY_PREFIX):
            need.append(t["route"])
    return [r for r in AUTOMATED if r in need]


def chase(scope: str, limit: int | None = None, only_coverage: bool = False, delay: float = 3.0,
          repo: Path | None = None, runners: dict | None = None, sleep=None, log=print) -> dict:
    """Run the routes a script can run for every could-not-open row that lacks them, record each
    attempt, rebuild the ledger and write the worklist for the routes only a person or agent can try."""
    import time
    sleep = sleep or time.sleep
    runners = runners or RUNNERS
    repo = repo or REPO
    led = write(scope, repo=repo)
    last: dict[str, float] = {}
    done = 0
    for row in led["could_not_open"]:
        if only_coverage and not row["source_id"]:
            continue
        need = needed_routes(row)
        if not need:
            continue
        if limit is not None and done >= limit:
            break
        done += 1
        url = row["address"]
        log(f"chase {row['source_id'] or row['address']}: {', '.join(need)}")
        for route in need:
            h = host(url) if route not in ("wayback",) else "archive.org"
            if route == "archive_today":
                h = "archive.ph"
            wait = delay - (time.monotonic() - last.get(h, -1e9))
            if wait > 0 and h in last:
                sleep(wait)
            result, detail, _ = runners[route](url)
            last[h] = time.monotonic()
            add_attempt(scope, row["source_id"], url, route, result, detail, CHASE_BY, repo=repo)
            log(f"  {route}: {result} {detail[:100]}")
            if result == "ok" and route in ("fetch_ladder", "host_variant", "render"):
                break
    led = write(scope, repo=repo)
    todo = write_todo(scope, led, repo=repo)
    led["chased_rows"] = done
    led["todo_rows"] = todo
    return led


def write_todo(scope: str, led: dict, repo: Path | None = None) -> list[dict]:
    """Rows that need only the site's own data call and another copy: a worklist for a person or an agent."""
    rows = [r for r in led["could_not_open"] if r.get("missing_routes") and set(r["missing_routes"]) <= set(PERSON_ONLY)]
    d = (repo or REPO) / "scopes" / scope_base(scope)
    L = [f"# Access to-do: {scope}", "",
         f"Written {led['generated'].replace('T', ' ')}. {len(rows)} sources could not be opened and have had every route a script can run. "
         "Two routes are left for a person or a research agent. Look for the site's own data call "
         "(the JSON or XHR request the page makes, an API, RSS, a sitemap, a bulk download, or a document address built from the site's naming pattern), "
         "and look for the same document somewhere else (a federal or regional copy, the utility's site, the county or city site, a news story that attaches it, a filing that quotes it). "
         "Record each try with `python scripts/access_ledger.py --add --scope " + scope + " --source <id> --url <address> --route site_api|other_copy --result ok|partial|fail|na --detail \"...\"`.", ""]
    if not rows:
        L += ["Nothing waiting.", ""]
    for r in rows:
        L += [f"- {r['source_name'] or r['address']} ({r['address']}). Still to try: "
              + ", ".join(PLAIN_ROUTE[m] for m in r["missing_routes"]) + "."
              + (f" Id: {r['source_id']}." if r["source_id"] else "")]
    d.mkdir(parents=True, exist_ok=True)
    (d / "access_todo.md").write_text("\n".join(L).rstrip() + "\n", encoding="utf-8")
    return rows


# -------------------------------------------------------------- main ---

def add_attempt(scope: str, source: str, url: str, route: str, result: str, detail: str, by: str = "hand",
                repo: Path | None = None, today: str | None = None) -> dict:
    if route not in ROUTES:
        raise ValueError(f"route must be one of {', '.join(ROUTES)}")
    if result not in RESULTS:
        raise ValueError(f"result must be one of {', '.join(RESULTS)}")
    if result == "na" and not _ws(detail):
        raise ValueError("a route marked not applicable needs a detail saying why")
    rec = {"date": today or dt.date.today().isoformat(), "source_id": source, "url": url, "route": route,
           "result": result, "detail": detail, "by": by}
    d = (repo or REPO) / "scopes" / scope_base(scope)
    d.mkdir(parents=True, exist_ok=True)
    with (d / ATTEMPTS).open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def write(scope: str, repo: Path | None = None) -> dict:
    repo = repo or REPO
    led = build(scope, repo=repo)
    d = repo / "scopes" / scope_base(scope)
    d.mkdir(parents=True, exist_ok=True)
    (d / LEDGER_JSON).write_text(json.dumps(led, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (d / LEDGER_MD).write_text(markdown(led), encoding="utf-8")
    return led


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scope", help="scope tag or batch folder name, e.g. us-va")
    ap.add_argument("--rollup", action="store_true", help="write campaigns/q4-2026/access_walls.md from every scope's ledger")
    ap.add_argument("--chase", action="store_true", help="try the routes a script can run (fetch ladder, host variants, Chrome load, Wayback, archive.today) for every could-not-open row")
    ap.add_argument("--limit", type=int, help="with --chase: stop after this many rows")
    ap.add_argument("--only-coverage", action="store_true", help="with --chase: rows for sources on the scope's list only, not cited pages")
    ap.add_argument("--delay", type=float, default=3.0, help="with --chase: seconds between requests to the same host")
    ap.add_argument("--add", action="store_true", help="append one hand-recorded attempt to the scope's access_attempts.jsonl")
    ap.add_argument("--source")
    ap.add_argument("--url")
    ap.add_argument("--route", choices=ROUTES)
    ap.add_argument("--result", choices=RESULTS)
    ap.add_argument("--detail", default="")
    ap.add_argument("--by", default="hand")
    a = ap.parse_args(argv)
    if a.add:
        if not (a.scope and a.source and a.url and a.route and a.result):
            ap.error("--add needs --scope --source --url --route --result")
        try:
            rec = add_attempt(a.scope, a.source, a.url, a.route, a.result, a.detail, a.by)
        except ValueError as e:
            ap.error(str(e))
        print(json.dumps(rec, ensure_ascii=False))
        return 0
    if a.rollup and not a.scope:
        rollup()
        print(f"wrote {ROLLUP.relative_to(REPO)}")
        return 0
    if not a.scope:
        ap.error("--scope is required (or --rollup)")
    if a.chase:
        led = chase(a.scope, limit=a.limit, only_coverage=a.only_coverage, delay=a.delay)
        s = led["summary"]
        print(f"{a.scope}: chased {led['chased_rows']} rows; now opened {s['opened']}, partial {s['partial']}, "
              f"could not open {s['could_not_open']} ({s['incomplete_give_ups']} incomplete)")
        print(f"rows left for a person or agent (site data call, other copy): {len(led['todo_rows'])}; see scopes/{scope_base(a.scope)}/access_todo.md")
        for r in led["todo_rows"]:
            print(f"  - {r['source_name'] or r['address']} {r['address']}")
        return 0
    led = write(a.scope)
    s = led["summary"]
    print(f"{a.scope}: opened {s['opened']}, partial {s['partial']}, could not open {s['could_not_open']} "
          f"({s['incomplete_give_ups']} incomplete)")
    if a.rollup:
        rollup()
    return 0


if __name__ == "__main__":
    sys.exit(main())
