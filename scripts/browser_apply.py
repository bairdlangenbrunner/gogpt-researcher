#!/usr/bin/env python3
"""
The plant-by-plant queue for a supervised Claude in Chrome apply, and the
record of each edit once it is saved (docs/sops/database-browser-edits.md).

Usage (from scripts/):
    python browser_apply.py queue --scope us-il               # live database
    python browser_apply.py queue --scope us-il --practice    # test database
    python browser_apply.py record --scope us-il --record-id <id> --readback - <<'EOF'
    {"Status Detail": "<the box as the page shows it after saving>"}
    EOF
    python browser_apply.py record-run --reply -              # the side panel's whole last reply, pasted
    python browser_apply.py validation --plants L100000401713 L100000402263
    python browser_apply.py status --scope us-il

queue   reads the batch's staged lanes and the review log, keeps the accepted
        edits and new rows only (the same records `build_review_package.py
        --decisions` puts in the actions workbook), drops the ones already in
        applied_in_db.json, groups them by plant and writes
        work/browser_apply_<scope>.json (work/browser_apply_practice_<scope>.json
        with --practice). Refuses a batch with no review log. Each
        plant's `owners` lists what scripts/owner_check.py found for every
        owner and operator its edits name: use GEM's entity, create it, or ask
        Baird about a near match (Baird 2026-12-28).
record  checks the values read back from the page against the staged record
        and, when they match, appends the record to staging/applied_in_db.json
        with an `applied` block ({date, by: "claude-in-chrome", readback}).
        A practice run logs to work/browser_apply_practice_<scope>_log.json
        instead, so it never hides an edit from the live run. Exits 1 on a
        mismatch, and logs nothing. A dated status step is checked under the
        name the review page gives it ("Milestone: construction").
record-run  takes the reply Claude in Chrome gives after a "copy run for
        Chrome" message, finds every read-back in it, finds each record's batch,
        and checks and records them one by one the same way. The reply's RUN
        line says whether it was the live or the practice database; a reply
        without one needs --live or --practice. Prints what was recorded, what
        does not match, and what the side panel wrote besides. Saves the
        Validation Report fixes the side panel made on its own to
        staging/chrome_validation_fixes.json (work/ for a practice run), and
        names each plant whose VALIDATION line is missing or shows items left.
        Exits 1 when anything was not recorded or a plant's report was not
        accounted for. After a live run it also reads each plant's Validation
        Report from the read-only database and ends with "VALIDATION CHECK:
        X of X plants read no errors", or names what is left.
validation  the same database check for named plants. Exits 1 when any item
        that must be fixed is left.
status  counts what is applied and what is left, by plant.

Nothing here writes to the database. The browser session types; this script
only plans and keeps the record.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from paths import repo_root, work_dir
from build_review_package import load_lanes, load_decisions, decision_of, EDIT_LANES, ref_col_for
from schema_constants import ADDITIVE_TEXT_COLUMNS, MONTHS, milestone_label, milestone_rows
import owner_check
import validation_report

LIVE_BASE = "https://gem-project-db.herokuapp.com"
PRACTICE_BASE = "https://testdata2-gem-project-db-9960d182aa9b.herokuapp.com"


def staging_dir(scope: str) -> Path:
    return repo_root() / "batches" / scope / "staging"


def edit_url(plant_id: str, base: str) -> str:
    """The web form's plant page: /projects/edit/<plant.id>, the L ID without its prefix.
    The page must still be checked to name this plant before anything is typed."""
    return f"{base}/projects/edit/{plant_id.lstrip('L')}"


def load_applied(staging: Path) -> dict:
    p = staging / "applied_in_db.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"meta": {"about": "staged edits found already applied in the GEM database by hand; "
                               "kept out of the review page and the actions workbook"},
            "records": []}


def practice_log_path(scope: str) -> Path:
    return work_dir() / f"browser_apply_practice_{scope}_log.json"


def applied_ids(scope: str, staging: Path, practice: bool) -> set:
    if practice:
        p = practice_log_path(scope)
        data = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"records": []}
    else:
        data = load_applied(staging)
    return {r.get("record_id") for r in data.get("records", [])}


def fix_as_edit(rec: dict) -> dict:
    """An accepted answer to a validation error that proposes a value, in the shape of an edit:
    the review page shows it as one (review_data.validation_fix_line), so it is typed and logged as one."""
    fields = dict(rec["proposed_value"])
    urls = [u for v in (rec.get("refs") or {}).values() for u in (v if isinstance(v, list) else str(v).split())]
    return {**rec, "fields": fields, "refs": {ref_col_for(next(iter(fields))): list(dict.fromkeys(urls))},
            "action": rec.get("recommendation") or rec.get("action") or ""}


def accepted_records(staging: Path, undecided: bool = False) -> list:
    """(lane, record) for every accepted edit and new row, and every accepted answer to a
    validation error that proposes a value. Exits when the batch has no review log.
    undecided=True also takes the ones with no call yet: a practice run copied from the review
    page carries them, and saves no accept (a live run saves one for each as it is copied)."""
    want = ("accept", "undecided") if undecided else ("accept",)
    decisions = load_decisions(staging)
    if decisions is None:
        sys.exit(f"ERROR: no review_log.jsonl in {staging}. Only a reviewed batch is applied "
                 "in the browser (SOP §1).")
    lanes = load_lanes(staging)
    out = [(lane, rec) for lane in EDIT_LANES for rec in lanes.get(lane, [])
           if decision_of(rec, decisions) in want]
    return out + [("qa", fix_as_edit(rec)) for rec in lanes.get("qa", [])
                  if validation_report.is_fix(rec) and decision_of(rec, decisions) in want]


def build_queue(scope: str, practice: bool = False) -> dict:
    staging = staging_dir(scope)
    base = PRACTICE_BASE if practice else LIVE_BASE
    done = applied_ids(scope, staging, practice)
    owners = owner_check.load(staging).get("names") or {}
    plants: dict = {}
    for lane, rec in accepted_records(staging):
        if rec.get("record_id") in done:
            continue
        pid = rec.get("gem_plant_id") or ""
        p = plants.setdefault(pid, {"gem_plant_id": pid, "plant_name": rec.get("plant_name", ""),
                                    "edit_url": edit_url(pid, base), "owners": {},
                                    "edits": [], "new_rows": []})
        item = {k: rec.get(k) for k in ("record_id", "gem_unit_id", "unit_name", "fields",
                                         "current", "refs", "action", "applies_to_all_units",
                                         "sibling_unit_ids", "milestones", "units")
                if rec.get(k) not in (None, "", [], {})}
        (p["new_rows"] if lane in ("newplants", "newunits") else p["edits"]).append(item)
        for f in [rec.get("fields") or {}] + [u.get("fields") or {} for u in rec.get("units") or []]:
            for col in owner_check.COLS:
                for n in owner_check.parse_owners(f.get(col)):
                    p["owners"][n] = owners.get(n) or {"act": "not checked"}
    ordered = sorted(plants.values(), key=lambda p: p["plant_name"].lower())
    for p in ordered:
        p["edits"].sort(key=lambda e: (str(e.get("unit_name") or ""), ",".join(e.get("fields", {}))))
    return {"meta": {"scope": scope, "database": "practice" if practice else "live",
                     "base_url": base,
                     "built": datetime.datetime.now().isoformat(timespec="seconds"),
                     "plants": len(ordered),
                     "edits": sum(len(p["edits"]) for p in ordered),
                     "new_rows": sum(len(p["new_rows"]) for p in ordered),
                     "owners_to_create": len({n for p in ordered for n, o in p["owners"].items() if o["act"] in ("create", "not checked")}),
                     "owners_to_ask": len({n for p in ordered for n, o in p["owners"].items() if o["act"] == "ask"})},
            "plants": ordered}


def queue_path(scope: str, practice: bool) -> Path:
    return work_dir() / (f"browser_apply_practice_{scope}.json" if practice
                         else f"browser_apply_{scope}.json")


def _norm(s) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


def same_value(shown, want) -> bool:
    """Equal apart from spacing, the same number written another way (300 and 300.0), or the
    same month and year in either order ("October 2023" and "2023, October")."""
    a, b = _norm(shown), _norm(want)
    if a == b:
        return True
    da, db = (sorted(x.replace(",", " ").split()) for x in (a, b))
    if da == db and len(da) == 2 and da[1] in MONTHS:
        return True
    try:
        return float(a.replace(",", "")) == float(b.replace(",", ""))
    except ValueError:
        return False


def readback_problems(rec: dict, readback: dict) -> list:
    """What the page shows that does not match the staged record. Value boxes must equal the
    proposed value (spacing aside); a Data Source box must contain every staged link. Dated status
    steps are checked under the review page's names ("Milestone: construction"), and the units of a
    new plant under readback["units"][unit name]. A record with nothing to check is a problem,
    never a pass."""
    problems = []
    fields, refs = dict(rec.get("fields") or {}), dict(rec.get("refs") or {})
    m_fields, m_refs = milestone_rows(rec)
    dates = {f"Milestone: {m.get('status') or '?'}": milestone_label(m) for m in rec.get("milestones") or []}
    fields.update(m_fields)
    refs.update(m_refs)
    if not fields and not refs and not rec.get("units"):
        return ["the staged record holds no value or link to check"]
    for col, want in fields.items():
        if col not in readback:
            problems.append(f"{col}: not read back from the page")
        # a dated step may be read back without the page's "(no month, quarter or half found)" note
        elif not (same_value(readback[col], want) or (dates.get(col) and same_value(readback[col], dates[col]))):
            kind = "box" if col in ADDITIVE_TEXT_COLUMNS else "value"
            problems.append(f"{col}: the page shows {readback[col]!r}, the {kind} should be {dates.get(col) or want!r}")
    for col, urls in refs.items():
        if col in fields:
            continue                      # Status Detail carries its own links in its text
        if col not in readback:
            problems.append(f"{col}: not read back from the page")
            continue
        shown = readback[col] if isinstance(readback[col], list) else str(readback[col]).split()
        shown = {str(u).strip("<>,;") for u in shown}
        missing = [u for u in urls if u not in shown]
        if missing:
            problems.append(f"{col}: missing {', '.join(missing)}")
    for i, unit in enumerate(rec.get("units") or [], 1):
        name = str(unit.get("unit_name") or i)
        got = (readback.get("units") or {}).get(name)
        if not isinstance(got, dict):
            problems.append(f"unit {name}: not read back from the page")
        else:
            problems += [f"unit {name}: {p}" for p in readback_problems(unit, got)]
    return problems


def find_record(staging: Path, record_id: str, undecided: bool = False) -> dict:
    for lane, rec in accepted_records(staging, undecided):
        if rec.get("record_id") == record_id:
            return rec
    sys.exit(f"ERROR: {record_id} is not an accepted record of this batch")


def record(scope: str, record_id: str, readback: dict, practice: bool = False) -> list:
    staging = staging_dir(scope)
    rec = find_record(staging, record_id, practice)
    problems = readback_problems(rec, readback)
    if problems:
        return problems
    entry = dict(rec)
    entry["applied"] = {"date": datetime.date.today().isoformat(), "by": "claude-in-chrome",
                        "readback": readback}
    if practice:
        path = practice_log_path(scope)
        data = (json.loads(path.read_text(encoding="utf-8")) if path.exists()
                else {"meta": {"about": "practice run on the test database"}, "records": []})
    else:
        path = staging / "applied_in_db.json"
        data = load_applied(staging)
    data["records"] = [r for r in data["records"] if r.get("record_id") != record_id] + [entry]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return []


def parse_reply(text: str):
    """(database, read-backs, notes, broken) from the side panel's reply. database is "live",
    "practice" or "" from the RUN line. read-backs is {record id: read-back}, the last one given
    for an id. notes is the reply without the read-backs. broken counts the read-backs that could
    not be read as JSON."""
    m = re.search(r"^\W*RUN:\W*(live|practice)\b", text, re.M | re.I)
    dec, found, notes, pos, objects = json.JSONDecoder(strict=False), {}, [], 0, 0
    for start in (x.start() for x in re.finditer(r"\{", text)):
        if start < pos:
            continue
        try:
            obj, end = dec.raw_decode(text, start)
        except ValueError:
            continue
        if isinstance(obj, dict) and obj.get("record_id") and isinstance(obj.get("readback"), dict):
            notes.append(text[pos:start])
            found[str(obj["record_id"]).strip()] = obj["readback"]
            objects += 1
            pos = end
    notes.append(text[pos:])
    rest = "".join(notes)
    broken = len(re.findall(r"[\"\u201c\u201d]record_id[\"\u201c\u201d]\s*:", rest))
    lines = [ln.strip() for ln in rest.splitlines()]
    lines = [ln for ln in lines if ln and not re.fullmatch(r"```\w*|[\[\],]+|DONE", ln)]
    return (m.group(1).lower() if m else ""), found, "\n".join(lines), broken


def parse_validation(text: str):
    """(fixes, counts) from the side panel's reply: the Validation Report items it fixed on its own,
    one dict each with repeats dropped, and {plant id: (items before, items left)} from the VALIDATION
    lines, the last one given for a plant."""
    dec, fixes, pos = json.JSONDecoder(strict=False), [], 0
    for start in (x.start() for x in re.finditer(r"\{", text)):
        if start < pos:
            continue
        try:
            obj, end = dec.raw_decode(text, start)
        except ValueError:
            continue
        pos = end
        fix = obj.get("validation_fix") if isinstance(obj, dict) else None
        if isinstance(fix, dict) and fix not in fixes:
            fixes.append(fix)
    counts = {m.group(1): (int(m.group(2)), int(m.group(3))) for m in re.finditer(
        r"^\W*VALIDATION:\W*(L\d+)\W+before\W+(\d+)\W+left\W+(\d+)", text, re.M | re.I)}
    return fixes, counts


def fixes_path(scope: str, practice: bool) -> Path:
    return (work_dir() / f"browser_apply_practice_{scope}_validation_fixes.json" if practice
            else staging_dir(scope) / "chrome_validation_fixes.json")


def save_fixes(scope: str, fixes: list, practice: bool = False) -> int:
    """Add the fixes to the scope's file, skipping any already there. Returns how many were new."""
    path = fixes_path(scope, practice)
    data = (json.loads(path.read_text(encoding="utf-8")) if path.exists() else
            {"meta": {"about": "missing data Claude in Chrome found and typed to clear Validation Report items, "
                               "not staged or reviewed beforehand"}, "records": []})
    have = [{k: v for k, v in r.items() if k != "date"} for r in data["records"]]
    new = [f for f in fixes if f not in have]
    if new:
        data["records"] += [{**f, "date": datetime.date.today().isoformat()} for f in new]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return len(new)


def reviewed_scopes() -> list:
    return sorted(p.parent.parent.name for p in (repo_root() / "batches").glob("*/staging/review_log.jsonl"))


def record_run(text: str, practice: bool = False) -> dict:
    """Check and record every read-back in one reply. A record accepted in more than one batch
    (a narrow batch beside its state) is the same edit, so it is recorded in each. Returns
    {recorded: [(id, scope)], already: [id], problems: {id: [text]}, left: [(plant, id)], notes, broken}."""
    _, found, notes, broken = parse_reply(text)
    fixes, counts = parse_validation(text)
    where, plants, by_scope = {}, set(), {}
    plant_scope, names = {}, {}
    for scope in reviewed_scopes():
        by_scope[scope] = [rec for _, rec in accepted_records(staging_dir(scope), practice)]
        for rec in by_scope[scope]:
            plant_scope.setdefault(rec.get("gem_plant_id"), scope)
            names.setdefault(rec.get("gem_plant_id"), rec.get("plant_name") or rec.get("gem_plant_id"))
            if rec.get("record_id") in found:
                where.setdefault(rec["record_id"], []).append(scope)
                plants.add(rec.get("gem_plant_id"))
    out = {"recorded": [], "already": [], "problems": {}, "left": [], "notes": notes, "broken": broken,
           "fixes": fixes, "unplaced_fixes": [], "validation": [],
           "plants": sorted({p for p in plants if p} | set(counts))}
    for pid in sorted(p for p in plants if p):
        if pid not in counts:
            out["validation"].append((names[pid], "no VALIDATION line, so its Validation Report may not have been worked"))
        elif counts[pid][1]:
            out["validation"].append((names[pid], f"{counts[pid][1]} of {counts[pid][0]} items left"))
    for fix in fixes:
        scope = plant_scope.get(str(fix.get("plant_id") or "").strip())
        if scope:
            save_fixes(scope, [fix], practice)
        else:
            out["unplaced_fixes"].append(fix)
    done = {s: applied_ids(s, staging_dir(s), practice) for s in by_scope}
    for rid, readback in found.items():
        if rid not in where:
            out["problems"][rid] = ["not an accepted record of any reviewed batch. If the run was copied with changes not "
                                    "accepted yet, the copy accepted them on the page: bring the page's calls into the "
                                    "log (review_app/import_log.py), then run this again"]
            continue
        todo = [s for s in where[rid] if rid not in done[s]]
        if not todo:
            out["already"].append(rid)
        for scope in todo:
            problems = record(scope, rid, readback, practice)
            if problems:
                out["problems"].setdefault(rid, []).extend(f"{p} [{scope}]" for p in problems)
            else:
                out["recorded"].append((rid, scope))
                done[scope].add(rid)
    for scope, recs in by_scope.items():
        out["left"] += [(rec.get("plant_name") or rec.get("gem_plant_id"), rec["record_id"]) for rec in recs
                        if rec.get("gem_plant_id") in plants and rec["record_id"] not in done[scope]
                        and rec["record_id"] not in found]
    if practice:      # a practice run takes changes with no call yet, so "left" would list every open one
        out["left"] = []
    out["left"] = sorted(set(out["left"]))
    return out


def run_report(out: dict, practice: bool) -> str:
    lines = [f"{'practice' if practice else 'live'} database: {len(out['recorded'])} recorded, "
             f"{len(out['already'])} already recorded, {len(out['problems'])} not recorded"]
    lines += [f"  recorded {rid} ({scope})" for rid, scope in out["recorded"]]
    for rid, problems in out["problems"].items():
        lines.append(f"NOT RECORDED {rid}")
        lines += [f"  {p}" for p in problems]
    if out["broken"]:
        lines.append(f"{out['broken']} read-back(s) in the reply could not be read. Ask the side panel to send them again.")
    if out["validation"]:
        lines.append("VALIDATION REPORT NOT CLEARED:")
        lines += [f"  {plant}: {why}" for plant, why in out["validation"]]
    if out["fixes"]:
        lines.append("Fixes the side panel found on its own, not reviewed beforehand. Check these:")
        lines += [f"  {f.get('plant_id')} {f.get('unit_id') or 'plant'}: {f.get('field')} = {f.get('value')}. "
                  f"Source: {f.get('link') or 'NONE GIVEN'}. It says: {f.get('quote') or 'NO QUOTE GIVEN'}" for f in out["fixes"]]
    if out["unplaced_fixes"]:
        lines.append(f"{len(out['unplaced_fixes'])} of these fixes name no plant of a reviewed batch, so they were not saved to a file.")
    if out["left"]:
        lines.append("Accepted on the same plants but not in this reply:")
        lines += [f"  {plant}: {rid}" for plant, rid in out["left"]]
    if out["notes"]:
        lines += ["What the side panel wrote besides the read-backs:", out["notes"]]
    return "\n".join(lines)


def validation_check(plant_ids: list) -> tuple:
    """(clean, text): what the live database's Validation Report says now for these plants. Items on
    coal and bioenergy units belong to other trackers: counted apart, never blocking."""
    rows = validation_report.check_plants(plant_ids)
    lines, clean = [], 0
    for pid, name, errors in rows:
        open_ = [e for e in errors if e["kind"] != "exception"]
        other = len(errors) - len(open_)
        if name is None:
            lines.append(f"  {pid}: NOT FOUND in the database")
            continue
        clean += not open_
        if open_:
            lines.append(f"  {name} ({pid}): {len(open_)} left")
            lines += [f"    {'unit ' + str(e['unit_name'] or '') + ' (' + e['unit_id'] + ')' if e['unit_id'] else 'whole plant'}: "
                      f"{validation_report.describe(e)}" for e in open_]
        elif other:
            lines.append(f"  {name} ({pid}): no errors on gas or oil units; {other} on coal or bioenergy units, which are not ours to fix")
    ok = bool(rows) and clean == len(rows)
    head = f"VALIDATION CHECK: {clean} of {len(rows)} plants read no errors" + ("" if ok else ". NOT CLEAN")
    return ok, "\n".join([head] + lines)


def status(scope: str, practice: bool = False) -> str:
    staging = staging_dir(scope)
    done = applied_ids(scope, staging, practice)
    by_plant: dict = {}
    for lane, rec in accepted_records(staging):
        name = rec.get("plant_name") or rec.get("gem_plant_id")
        d = by_plant.setdefault(name, [0, 0])
        d[0 if rec.get("record_id") in done else 1] += 1
    lines = [f"{name}: {a} applied, {left} left" for name, (a, left) in sorted(by_plant.items())]
    total_a = sum(v[0] for v in by_plant.values())
    total_left = sum(v[1] for v in by_plant.values())
    lines.append(f"Total: {total_a} applied, {total_left} left")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("queue", "record", "status"):
        s = sub.add_parser(name)
        s.add_argument("--scope", required=True, help="batch folder name, e.g. us-il")
        s.add_argument("--practice", action="store_true", help="the test database, logged apart")
        if name == "record":
            s.add_argument("--record-id", required=True)
            s.add_argument("--readback", required=True,
                           help="JSON file of {column: value as the page shows it}, or - for stdin")
    s = sub.add_parser("validation")
    s.add_argument("--plants", nargs="+", required=True, help="GEM plant ids, e.g. L100000401713")
    s = sub.add_parser("record-run")
    s.add_argument("--reply", required=True, help="text file of the side panel's last reply, or - for stdin")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--practice", action="store_true", help="the run was on the test database")
    g.add_argument("--live", action="store_true", help="the run was on the live database")
    a = ap.parse_args()
    if a.cmd == "validation":
        ok, text = validation_check(a.plants)
        print(text)
        sys.exit(0 if ok else 1)
    if a.cmd == "record-run":
        text = sys.stdin.read() if a.reply == "-" else Path(a.reply).read_text(encoding="utf-8")
        said, found, _, broken = parse_reply(text)
        asked = "practice" if a.practice else "live" if a.live else ""
        if said and asked and said != asked:
            sys.exit(f"ERROR: the reply says it ran on the {said} database, not the {asked} one. Nothing recorded.")
        if not (said or asked):
            sys.exit("ERROR: the reply has no RUN line. Say which database it was: --live or --practice. Nothing recorded.")
        if not found:
            sys.exit(f"ERROR: no read-back found in the reply ({broken} could not be read). Nothing recorded.")
        practice = (said or asked) == "practice"
        out = record_run(text, practice)
        print(run_report(out, practice))
        clean = True
        if practice:
            print("The practice database cannot be read from here, so the VALIDATION lines above are the side panel's word only.")
        elif out["plants"]:
            try:
                clean, text = validation_check(out["plants"])
            except Exception as e:                 # the edits are recorded already; say the check did not run
                clean, text = False, f"VALIDATION CHECK NOT RUN: the database could not be read ({type(e).__name__}). Run `browser_apply.py validation --plants {' '.join(out['plants'])}`."
            print(text)
        sys.exit(1 if not clean or out["problems"] or out["broken"] or out["validation"] or out["unplaced_fixes"] else 0)
    if a.cmd == "queue":
        q = build_queue(a.scope, a.practice)
        out = queue_path(a.scope, a.practice)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(q, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        m = q["meta"]
        print(f"{m['database']} database: {m['plants']} plants, {m['edits']} edits, "
              f"{m['new_rows']} new rows, {m['owners_to_create']} owners or operators to create, "
              f"{m['owners_to_ask']} to ask Baird about")
        print(f"wrote {out}")
    elif a.cmd == "record":
        raw = sys.stdin.read() if a.readback == "-" else Path(a.readback).read_text(encoding="utf-8")
        problems = record(a.scope, a.record_id, json.loads(raw), a.practice)
        if problems:
            print("NOT RECORDED. The page does not match the staged edit:")
            print("\n".join(f"  {p}" for p in problems))
            sys.exit(1)
        print(f"recorded {a.record_id}")
    else:
        print(status(a.scope, a.practice))


if __name__ == "__main__":
    main()
