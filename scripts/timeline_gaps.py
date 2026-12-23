#!/usr/bin/env python3
"""
List the status steps a batch still owes a date (Baird 2026-12-22, after the Enchanted Rock
El Paso card offered a construction status and left the undated pre-construction step alone).

A unit's status history is a stack: every step the unit went through stays, each with its own
date, and a new status is added on top of the older steps. So for each GOGPT gas or oil unit of
the scope this compares the live Unit Milestone Timeline (read-only database) with the batch:

  undated   a step already in the database has no year, and no staged milestone (or
            Start, Retired or Cancellation year for that status) dates it
  skipped   the batch stages construction or operating on a unit that was still in
            development, but a step on the way there is in neither the database nor the batch:
            pre-construction before construction, and both before operating (announced is not
            required)

Usage (from scripts/):
    python timeline_gaps.py ../batches/us-tx [more batches] [--json work/timeline_gaps.json]

A question answers a gap only through a record on the unit with `timeline_step` naming the
status and a note saying where the date was looked for. Exit 1 when any gap is open.
state_gate.py gate `timeline` runs the same test (find_gaps) on the steps saved in the
validation report file (`timelines`).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

LANES = ("updates", "newunits", "newplants", "qa")
# the steps a unit in development passes through before the staged status
BEFORE = {"construction": ("pre-construction",), "operating": ("pre-construction", "construction")}
# the web form takes these years in their own box, which dates the step
YEAR_COLUMNS = {"Start year": "operating", "Retired year": "retired", "Cancellation year": "cancelled"}
RAN = {"operating", "mothballed", "retired"}


def ws(v):
    return " ".join(str(v or "").split())


def load_lanes(staging):
    out = {}
    for lane in LANES:
        p = Path(staging) / f"staged_{lane}.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            out[lane] = d["records"] if isinstance(d, dict) else d
    p = Path(staging) / "applied_in_db.json"
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8"))
        out["applied"] = d["records"] if isinstance(d, dict) else d
    return out


def units_of(rec):
    return {u for u in [rec.get("gem_unit_id"), *(rec.get("sibling_unit_ids") or [])] if u}


def find_gaps(timelines, lanes, not_found_re=None):
    """timelines: {unit id: {"plant_id","plant_name","unit_name","steps":[{"status","year"}]}}.
    Returns a list of {"kind","plant_id","plant_name","unit_id","unit_name","step","staged_status"}."""
    dated, proposed, answered = {}, {}, {}
    for lane, recs in lanes.items():
        for r in recs:
            if r.get("delete"):
                continue
            for u in units_of(r):
                for m in r.get("milestones") or []:
                    if str(m.get("year") or "").isdigit():
                        dated.setdefault(u, set()).add(ws(m.get("status")).lower())
                for col, step in YEAR_COLUMNS.items():
                    if ws((r.get("fields") or {}).get(col))[:4].isdigit():
                        dated.setdefault(u, set()).add(step)
                st = ws((r.get("fields") or {}).get("Status")).lower()
                if st and lane == "updates" and not r.get("reverified"):
                    proposed[u] = st
                step = ws(r.get("timeline_step")).lower()
                if step:
                    text = " ".join(ws(r.get(k)) for k in ("finding", "recommendation", "researcher_notes"))
                    if not_found_re is None or not_found_re.search(text):
                        answered.setdefault(u, set()).add(step)
    gaps = []
    for uid, t in sorted(timelines.items(), key=lambda kv: (kv[1]["plant_name"], kv[0])):
        have, done = dated.get(uid, set()), answered.get(uid, set())
        base = {"plant_id": t["plant_id"], "plant_name": t["plant_name"], "unit_id": uid,
                "unit_name": t["unit_name"], "staged_status": proposed.get(uid, "")}
        in_db = {ws(s["status"]).lower() for s in t["steps"]}
        for st in dict.fromkeys(ws(s["status"]).lower() for s in t["steps"] if s.get("year") is None):
            if st not in have | done:
                gaps.append({"kind": "undated", "step": st, **base})
        if in_db and not in_db & RAN:
            for st in BEFORE.get(proposed.get(uid), ()):
                # a unit already in construction in the database is not asked for older steps
                if st not in in_db | have | done and not (st == "pre-construction" and "construction" in in_db):
                    gaps.append({"kind": "skipped", "step": st, **base})
    return gaps


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("batches", nargs="+", type=Path)
    ap.add_argument("--json", type=Path, help="also write the open gaps here")
    a = ap.parse_args()
    from build_state_brief import make_scope
    from validation_report import fetch_timelines
    from state_gate import NOT_FOUND_RE
    scopes, every = {}, []
    for b in a.batches:          # batches of one scope (us-il, us-il-val, us-il-dc) answer together
        index = json.loads((b / "briefs" / "_index.json").read_text(encoding="utf-8"))
        w = index.get("where") or {}
        kind = w.get("kind") or "state"
        name = w.get("name") or index.get("state") or w.get("country")
        scope = make_scope(state=name) if kind == "state" else make_scope(country=name)
        names, lanes = scopes.setdefault(name, ([], {}, scope))[:2]
        names.append(b.name)
        for lane, recs in load_lanes(b / "staging").items():
            lanes.setdefault(lane, []).extend(recs)
    for names, lanes, scope in scopes.values():
        gaps = find_gaps(fetch_timelines(scope), lanes, NOT_FOUND_RE)
        print(f"\n{' + '.join(names)}: {len(gaps)} open")
        for g in gaps:
            print(f"  {g['kind']:8}{g['step']:18}{g['plant_name']} unit {g['unit_name']} "
                  f"({g['plant_id']}:{g['unit_id']})" + (f", staged {g['staged_status']}" if g["staged_status"] else ""))
        every += [{"batch": names[0], **g} for g in gaps]
    if a.json:
        a.json.write_text(json.dumps(every, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if every else 0


if __name__ == "__main__":
    sys.exit(main())
