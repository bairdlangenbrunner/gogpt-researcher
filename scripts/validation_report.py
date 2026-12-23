#!/usr/bin/env python3
"""
Read the GEM database's validation errors for one scope (a US state or a
country) and sort them for the research process. This is QC/Country checklist
rows 7 ("checked and fixed all errors from the validation report", during the
update) and 54 (the same, at the end of the update).

Usage (from scripts/):
    python validation_report.py --state "New York"
    python validation_report.py --country Germany
    python validation_report.py --state "New York" --closeout   # exit 1 if anything blocks

Source: `plant.validation` in the read-only GEM database, the per-project
"Validation Errors" that the web UI's GOGPT Validation Report lists. The site
writes it when a plant is saved, and every run here reads it live. Checked
2026-10-06: every status step without a date in the live status tables was
flagged, and nothing flagged had already been fixed.
Scope: chosen the way the export chooses (`plant_scope_sql`): combustion plants
with a GOGPT unit, in the country of
`plant.country_id`, and for a state, in the state of the plant's subdivision
lookup when the location is set on the plant, else of its units'. Deleted plants
are skipped. Before 2026-12-16 the report used `countrySearch`, plant fuels only
and the free-text `subnational` column, which the web form never shows and which
is blank on about 190 US plants, so Griffin and Marigold were never listed.

Every error is sorted into one of three kinds:
  fix        research can clear it: a value with no data source, a required
             value that is blank, a status step with no date, a replacement
             link to a unit that does not exist, a fuel or owner share problem,
             a unit named "--" on a plant with several units.
  exception  ignored (Baird 2026-11-06): an error on a unit of another
             tracker (coal or bioenergy) with no oil or gas fuel (the coal side
             of a shared plant, or a coal phase before a conversion). Nobody researches these. A plant-level
             error is never an exception, and neither is an error on a gas or
             oil unit at a coal plant or on a coal conversion: those are fixes.
  person     needs a click in the web UI, not research: plant-name rules,
             hydrogen data sources (hydrogen columns are never researched here),
             and any error on a unit with no fuel at all (usually a blank unit
             left on the plant, to delete or fill in).
Only exceptions may be left at close-out (QC SOP §6); `--closeout` exits 1
when any fix or person item remains.

Writes:
  work/validation_<tag>.json   every error: kind, plant and unit IDs (L.../G...
                               as in the export), section, message, and for a
                               fix the brief task text and the export columns
                               it touches
  work/validation_<tag>.md     plain-language list for the person, by plant
<tag> is us-<state-slug> or <country-slug>, as worklist.py names it.
`build_state_brief.py --validation work/validation_<tag>.json` turns each fix
into a task on its unit's brief.
"""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from paths import db_ops_repo, work_dir
from build_state_brief import make_scope

FOSSIL_GAS, FOSSIL_LIQUIDS, COAL = 3, 4, 2
CAPTIVE = ["Captive industry use", "Captive industry type", "Captive non-industry use"]
LOCATION = ["Latitude", "Longitude", "Location accuracy"]

# Data Sources error label (after 'Unit "<name>" - ') -> export value columns.
SOURCE_LABELS = {
    "Capacity": ["Capacity (MW)"],
    "Technology": ["Turbine/Engine Technology"],
    "Fuel": ["Fuel"],
    "CHP": ["CHP"],
    "CCS": ["CCS attachment?"],
    "Location": LOCATION,
    "Disrupted due to conflict": ["Disrupted by conflict"],
    "Backup Power": ["Backup Power"],
    "Latest Activity": ["Latest Activity"],
    "Employment Notes": ["Employment Notes"],
    "Captive": CAPTIVE,
    "Status": ["Status"],
}
REQUIRED_LABELS = {"Capacity": ["Capacity (MW)"], "Latitude": ["Latitude"],
                   "Longitude": ["Longitude"]}
# The year column that holds the date of a status step, when the step is current.
STEP_YEAR = {"operating": "Start year", "retired": "Retired year",
             "cancelled": "Cancellation year"}
LABEL_NAMES = {"CCS": "Carbon capture (CCS)", "CHP": "Combined heat and power (CHP)"}


def engine():
    sys.path.insert(0, str(db_ops_repo()))
    from gem_query import get_database_url, build_engine, DEFAULT_STATEMENT_TIMEOUT_MS
    return build_engine(get_database_url(), DEFAULT_STATEMENT_TIMEOUT_MS)


def plant_scope_sql(scope):
    """(where clauses, params) choosing the scope's plants the way the export does
    (gem-db-ops gem_all_fields.py, docs/ALL_FIELDS_STATUS.md; re-checked 2026-12-16).
    Plants: a non-deleted combustion plant with a non-deleted GOGPT unit
    (`powerplant_unit.trackerSearch`, as scope_filter.py and the export). A plant
    with gas or oil fuel but only coal (GCPT) or bioenergy (GBPT) units is not
    GOGPT's and is left out.
    Country: `plant.country_id` (the export's Country/Area), never `countrySearch`.
    State: the subdivision lookup of the plant when `plantLevelLocation`, else of
    its units (the export's State/Province). The free-text `subnational` column,
    which the web form never shows and which is blank on about 190 US plants
    (Griffin and Marigold were missed that way), counts only when no lookup is set.
    The SQL uses the alias `p` for plant and joins nothing.
    Named plants: scope {"kind": "plants", "ids": [plant.id, ...]}, for the check after an apply."""
    if scope["kind"] == "plants":
        return ["not coalesce(p.deleted, false)", "p.id = any(:pids)"], {"pids": list(scope["ids"])}
    where = ['not coalesce(p.deleted, false)', 'p."projectType" = 1',
             """exists (select 1 from powerplant_unit gu where gu.plant_id = p.id
                 and gu."trackerSearch" = 'GOGPT' and not coalesce(gu.deleted, false))""",
             """exists (select 1 from country c where c.id = p.country_id
                 and c."gemName" ilike :country)"""]
    params = {"country": scope["country"]}
    if scope["kind"] == "state":
        where.append("""(
            (coalesce(p."plantLevelLocation", false) and p."subnationalLookup_id" in (
                select cs.id from project_country_subdivision cs where cs.name ilike :state))
            or (not coalesce(p."plantLevelLocation", false) and exists (
                select 1 from powerplant_unit su join project_country_subdivision cs
                  on cs.id = su."subnationalLookup_id"
                where su.plant_id = p.id and not coalesce(su.deleted, false)
                  and cs.name ilike :state))
            or (p."subnationalLookup_id" is null and not exists (
                    select 1 from powerplant_unit su where su.plant_id = p.id
                    and su."subnationalLookup_id" is not null)
                and p.subnational ilike :state))""")
        params["state"] = scope["name"]
    return where, params


def fetch(scope):
    from sqlalchemy import text
    where, params = plant_scope_sql(scope)
    with engine().connect() as cx:
        plants = cx.execute(text(f"""
            select p.id, p.name, p."fuelCategorySearch", p.validation
            from plant p
            where {' and '.join(where)} order by p.name"""), params).fetchall()
        ids = [p[0] for p in plants]
        units = cx.execute(text("""
            select u.id, u.name, u.plant_id, u."fuelCategorySearch", u.status_id, u."trackerSearch"
            from powerplant_unit u where u.plant_id = any(:ids)
              and not coalesce(u.deleted, false)"""), {"ids": ids}).fetchall()
        uids = [u[0] for u in units]
        steps = cx.execute(text("""
            select unit_id, status, substatus, "eventYear", "makeCurrent"
            from milestone_timeline where unit_id = any(:uids)
            order by unit_id, "order", id"""), {"uids": uids}).fetchall()
        repl = cx.execute(text("""
            select unit_id, "unitReplacementId" from unit_replacement
            where unit_id = any(:uids) order by id"""), {"uids": uids}).fetchall()
    # Current status: the step marked current, else the last step by order
    # (gem-db-ops docs/ALL_FIELDS_STATUS.md, "GOGPT: status timelines").
    undated, current, marked = defaultdict(list), {}, set()
    for uid, status, sub, year, make_current in steps:
        if year is None:
            undated[uid].append(f"{status} - {sub}" if sub else status)
        if make_current:
            current[uid] = status
            marked.add(uid)
        elif uid not in marked:
            current[uid] = status
    replaced = defaultdict(list)
    for uid, rid in repl:
        replaced[uid].append(rid)
    return plants, {u[0]: u for u in units}, undated, replaced, current


def fetch_timelines(scope):
    """{"G<unit id>": {plant_id, plant_name, unit_name, steps}}: the live Unit Milestone Timeline
    of every non-deleted GOGPT unit in the scope, steps in order with the date they carry
    (year None = the step has no date). Read by timeline_gaps.py and the `timeline` gate."""
    from sqlalchemy import text
    where, params = plant_scope_sql(scope)
    with engine().connect() as cx:
        rows = cx.execute(text(f"""
            select p.id, p.name, u.id, u.name, m.status, m.substatus, m."eventYear",
                   m."eventMonthOrHalfYear"
            from plant p join powerplant_unit u on u.plant_id = p.id
            left join milestone_timeline m on m.unit_id = u.id
            where {' and '.join(where)} and not coalesce(u.deleted, false)
              and u."trackerSearch" = 'GOGPT'
            order by p.name, u.id, m."order", m.id"""), params).fetchall()
    out = {}
    for pid, pname, uid, uname, status, sub, year, period in rows:
        t = out.setdefault(f"G{uid}", {"plant_id": f"L{pid}", "plant_name": pname,
                                       "unit_name": uname, "steps": []})
        if status:
            t["steps"].append({"status": status, "substatus": sub or "", "year": year,
                               "period": period or ""})
    return out


def label_of(key):
    """'Unit "GT 1" - Capacity' -> 'Capacity'; plant-level keys pass through."""
    m = re.match(r'^Unit ".*" - (.+)$', key)
    return m.group(1) if m else key


def unit_name_of(key):
    m = re.match(r'^Unit "(.*)"(?: - .+)?$', key)
    return m.group(1) if m else ""


def classify(sec, key, warning, unit, plant_fuels, undated, replaced, current):
    """(kind, task text or None, export columns). Plain language: the task text
    lands in the brief a research agent reads and in the person's list."""
    label = label_of(key)
    base = re.sub(r"\s+\d+$", "", label)            # 'Owner 2' -> 'Owner'
    gas_or_oil = {FOSSIL_GAS, FOSSIL_LIQUIDS}
    if unit is not None and not unit[3]:
        return "person", None, []
    if unit is not None and unit[5] != "GOGPT" and not (set(unit[3]) & gas_or_oil):
        # a coal-only or bioenergy-only unit of another tracker: not researched here
        # (Baird 2026-11-06 for coal). Any unit with gas or oil fuel stays a fix, even a
        # coal unit that also burns gas or a coal-to-gas conversion.
        return "exception", None, []
    if base == "Hydrogen":
        return "person", None, []
    if sec == "Project Name":
        return "person", None, []

    if sec == "Data Sources":
        cols = SOURCE_LABELS.get(base) or {"Owner": ["Owner(s)"],
                                           "Operator": ["Operator(s)"]}.get(base, [])
        what = LABEL_NAMES.get(base, base)
        if cols:
            return "fix", (
                f"The database's validation report says {what} has no data source. "
                "Find a document that states the current value for this "
                f"{'unit' if unit is not None else 'plant'} and report the value "
                "with that document. If the document gives a different value, say so."
            ), cols
    if sec == "Required" and base in REQUIRED_LABELS:
        return "fix", (f"The database's validation report says {base} is required "
                       "but blank. Find it."), REQUIRED_LABELS[base]
    if sec == "Milestone Timeline" and warning == "Please supply a date" and unit is not None:
        out = []
        cols = []
        cur = (current.get(unit[0]) or "").lower()
        for step in undated.get(unit[0]) or ["(the database did not say which)"]:
            col = STEP_YEAR.get(step) if step == cur else None
            art = "an" if step[0] in "aeiou" else "a"
            if col:
                cols.append(col)
                out.append(f"The unit's status history has {art} \"{step}\" step with no "
                           f"date. Find the year it reached that step and report it "
                           f"as {col}, with the document that says so.")
            else:
                cols.append("Status Detail")
                out.append(f"The unit's status history has {art} \"{step}\" step with no "
                           "date. Find the year, and the month if a document gives it, "
                           "when the unit reached that step, and stage it as a dated "
                           f"milestones entry for \"{step}\" with its source. This is needed "
                           "even when you also report a newer status: the older step stays "
                           "in the timeline and gets its own date. A Status Detail line may "
                           "go with it, and never replaces it.")
        return "fix", " ".join(out), sorted(set(cols))
    if sec == "Milestone Timeline":
        return "fix", ("The database's validation report says of the status history: "
                       f"\"{warning}\" Check the status steps and their dates against a "
                       "source, and say in a question what should change."), ["Status"]
    if sec == "Unit Replacement" and unit is not None:
        bad = ", ".join(str(r) for r in replaced.get(unit[0], [])) or "unknown"
        return "fix", ("This unit is recorded as replacing another unit, but the link "
                       f"points at a unit that does not exist (ID {bad}). Find which "
                       "unit it replaced, often an older unit at the same plant, which "
                       "may be a coal unit. Give that unit's GEM unit ID as a question, "
                       "not a value. If it replaced nothing, say so."), []
    if sec == "Unit name":
        return "fix", ("The unit is named \"--\" but the plant has more than one unit. "
                       "Say in a question what the sources call this unit; do not "
                       "report it as a value."), []
    if sec == "Fuels":
        return "fix", (f"The database's validation report says: \"{warning.strip()}\" "
                       "Check the fuels and their shares against a source."), ["Fuel"]
    if sec == "Owners":
        return "fix", (f"The database's validation report says: \"{warning.strip()}\" "
                       "Check the owners and their shares against a source."), ["Owner(s)"]
    return "fix", (f"The database's validation report says: {key}: \"{warning}\" "
                   "Check it and say in a question what should change."), []


def build(scope):
    plants, units, undated, replaced, current = fetch(scope)
    errors = []
    for pid, pname, pfuels, val in plants:
        for sec, items in (val or {}).items():
            if not isinstance(items, dict):
                items = {sec: items}
            for key, w in items.items():
                if isinstance(w, dict):
                    warning = str(w.get("warning", ""))
                    uid = w.get("unit_id")
                else:
                    warning, uid = str(w), None
                uid = int(uid) if uid not in (None, "") else None
                unit = units.get(uid) if uid else None
                kind, task, cols = classify(sec, key, warning, unit, pfuels,
                                            undated, replaced, current)
                errors.append({
                    "plant_id": f"L{pid}", "plant_name": pname,
                    "unit_id": f"G{uid}" if uid else None,
                    "unit_name": unit[1] if unit else unit_name_of(key) or None,
                    "unit_has_gas_or_oil": (bool(set(unit[3] or []) & {3, 4})
                                            if unit else None),
                    "unit_fuel_blank": (not unit[3]) if unit else None,
                    "section": sec, "item": key, "message": warning,
                    "kind": kind, "task": task, "fields": cols,
                })
    return plants, errors


def check_plants(plant_ids):
    """[(plant id, name, its errors)] for named plants ("L1000..."), read from the database now:
    the check that an applied plant's report is clean. A plant not found has name None."""
    ids = sorted({int(str(p).lstrip("L")) for p in plant_ids})
    plants, errors = build({"kind": "plants", "ids": ids})
    names = {p[0]: p[1] for p in plants}
    return [(f"L{i}", names.get(i), [e for e in errors if e["plant_id"] == f"L{i}"]) for i in ids]


def error_topic(e):
    """The kind of value an error is about, as a key of ERROR_HINTS where there is one."""
    key = label_of(e.get("item", "")) if e.get("section") == "Data Sources" else e.get("section", "")
    if key == "Required":
        key = label_of(e.get("item", ""))
    return re.sub(r"\s+\d+$", "", key)


def speaks_to(rec, e):
    """Does this check-7 record say anything about this error? By its columns, dated steps and
    text. An error on a topic with no hint words is matched by its own name."""
    topic = error_topic(e)
    if topic == "Milestone Timeline" and rec.get("milestones"):
        return True
    cols = [c for k in ("fields", "refs", "proposed_value") if isinstance(rec.get(k), dict) for c in rec[k]]
    text = " ".join([str(rec.get(k) or "") for k in ("concern_type", "question", "finding", "recommendation",
                                                     "action", "researcher_notes", "timeline_step")] + cols).lower()
    return any(w in text for w in ERROR_HINTS.get(topic, (topic.lower(),)))


def describe(e):
    """One plain sentence for the person's list."""
    label, sec, msg = label_of(e["item"]), e["section"], e["message"].strip()
    what = LABEL_NAMES.get(re.sub(r"\s+\d+$", "", label), label)
    if sec == "Data Sources":
        return f"{what} has no data source."
    if sec == "Required":
        return f"{what} is required but blank."
    if sec == "Unit Replacement" and msg == "Unit ID does not exist":
        return "The replacement link points at a unit that does not exist."
    if sec == "Milestone Timeline" and msg == "Please supply a date":
        return "A step in the status history has no date."
    return f"{sec}: {msg.rstrip('.')}."


# ---- answers in a batch's staging (review page and workbook) ----

# words in an answer that tie it to one kind of error on its unit, so a unit
# with two errors shows only the one the answer is about
ERROR_HINTS = {
    "CCS": ("carbon capture", "ccs"),
    "CHP": ("combined heat", "chp"),
    "Location": ("location", "address", "coordinate", "latitude", "longitude"),
    "Milestone Timeline": ("milestone", "step", "status history", "reached"),
    "Unit Replacement": ("replac",),
    "Unit name": ("unit name", "named"),
    "Owner": ("owner",),
    "Operator": ("operator",),
    "Fuel": ("fuel",),
    "Capacity": ("capacity",),
    "Technology": ("technology",),
    "Status": ("status",),
    "Captive": ("captive",),
    "Latest Activity": ("latest activity",),
}


def report_path(scope, out_dir=None):
    """work/validation_<tag>.json for a staging meta scope ({country, state, slug})."""
    state = (scope or {}).get("state") or ""
    name = state or (scope or {}).get("country") or ""
    slug = (scope or {}).get("slug") or re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    tag = f"us-{slug}" if state and (scope.get("country") or "United States") == "United States" else slug
    return Path(out_dir or work_dir()) / f"validation_{tag}.json"


def load_report(scope, out_dir=None):
    """The fix and person errors of the scope's current validation file ([] when absent)."""
    p = report_path(scope, out_dir)
    if not p.exists():
        return []
    data = json.loads(p.read_text(encoding="utf-8"))
    return [e for e in data.get("errors", []) if e.get("kind") in ("fix", "person")]


def is_answer(rec):
    return 7 in (rec.get("checks") or []) or rec.get("concern_type") == "validation"


def is_fix(rec):
    """A qa answer to a validation error that proposes a value with a source: the review
    page shows it as an edit to accept, and an accepted one goes on the workbook's
    validation_fixes sheet (milestone dates and other values with no export column)."""
    refs = rec.get("refs") or {}
    has_link = any(v for v in refs.values())
    pv = rec.get("proposed_value")
    return bool(is_answer(rec) and isinstance(pv, dict) and pv and has_link)


def brief_tasks(index):
    """(plant id, unit id or None) -> the check-7 task texts of a batch's briefs/_index.json:
    the errors as the batch was briefed, for an answer whose error is gone from the
    current report (typed in since)."""
    out = defaultdict(list)
    for p in (index or {}).get("plants") or []:
        for uid, tasks in (p.get("tasks") or {}).items():
            out[(p["plant_id"], uid)] += [t.get("text", "") for t in tasks if 7 in (t.get("checks") or [])]
        out[(p["plant_id"], None)] += [t.get("text", "") for t in p.get("plant_tasks") or []
                                       if 7 in (t.get("checks") or [])]
    return out


def _first_sentence(text):
    m = re.match(r"(.+?\.)(\s|$)", text.strip())
    return m.group(1) if m else text.strip()


def errors_for(rec, errors, tasks=None):
    """The plain sentences of the validation errors a check-7 record answers: errors on
    its unit (or its siblings), else plant-wide errors of its plant, narrowed by the words
    of the answer when there is more than one. An answer whose concern or proposed
    columns name a topic (a location move, a milestone date) only matches errors on that
    topic, so a location answer never shows a unit's carbon capture error. An error gone
    from the current report falls back to the batch's brief task (`tasks`, from
    brief_tasks), marked as gone."""
    if not is_answer(rec):
        return []
    pid = rec.get("gem_plant_id")
    uids = {rec.get("gem_unit_id")} | set(rec.get("sibling_unit_ids") or [])
    pv = rec.get("proposed_value")
    cols = " ".join(pv) if isinstance(pv, dict) else ""
    head = " ".join([str(rec.get("concern_type") or ""), cols]).lower()
    words = " ".join([head, str(rec.get("recommendation") or ""), str(rec.get("researcher_notes") or "")]).lower()
    topics = {k for k, hints in ERROR_HINTS.items() if any(w in head for w in hints)}
    if "Milestone Timeline" in topics:
        topics.discard("Status")
    elif "Status" in topics:
        topics.add("Milestone Timeline")     # a status answer also speaks to the status history

    def narrow(cands, key_of):
        if topics:
            return [c for c in cands if key_of(c) in topics]
        if len(cands) < 2:
            return cands
        hits = [c for c in cands if any(w in words for w in ERROR_HINTS.get(key_of(c), (key_of(c).lower(),)))]
        return hits or cands

    def err_key(e):
        key = label_of(e.get("item", "")) if e.get("section") == "Data Sources" else e.get("section", "")
        return re.sub(r"\s+\d+$", "", key)

    on_plant = [e for e in errors if e.get("plant_id") == pid]
    cands = [e for e in on_plant if e.get("unit_id") in uids] or \
            [e for e in on_plant if not e.get("unit_id")]
    out = []
    for e in narrow(cands, err_key):
        s = describe(e)
        if s not in out:
            out.append(s)
    if out or not tasks:
        return out
    texts = [t for u in uids for t in tasks.get((pid, u), [])] or tasks.get((pid, None), [])

    def task_key(t):
        if "status history" in t.lower():
            return "Milestone Timeline"
        return next((k for k in ERROR_HINTS if k.lower() in t.lower()), "")
    for t in narrow(list(dict.fromkeys(texts)), task_key):
        s = _first_sentence(t).replace("The database's validation report says ", "")
        s = s[:1].upper() + s[1:] + " (No longer on the current validation report.)"
        if s not in out:
            out.append(s)
    return out


def why_exception(e):
    if e["unit_id"]:
        return ("Ignored: this unit burns no oil or gas. It is the coal side of the "
                "plant or a coal phase before a conversion.")
    return "Ignored: coal side of the plant."


def memo(scope, plants, errors, stamp):
    kinds = Counter(e["kind"] for e in errors)
    flagged = {e["plant_id"] for e in errors}
    L = [f"# Validation report: {scope['name']}", "",
         f"Read from the GEM database on {stamp}. Plants whose fuels include fossil gas "
         "or fossil liquids.", "",
         f"- Plants checked: {len(plants)}",
         f"- Plants with errors: {len(flagged)}",
         f"- To fix by research: {kinds['fix']}",
         f"- To fix by hand in the web UI: {kinds['person']}",
         f"- Ignored, coal-only units: {kinds['exception']}", ""]
    titles = {"fix": "To fix by research",
              "person": "To fix by hand in the web UI",
              "exception": "Ignored: coal-only units"}
    for kind in ("fix", "person", "exception"):
        rows = [e for e in errors if e["kind"] == kind]
        if not rows:
            continue
        L += [f"## {titles[kind]}", ""]
        by_plant = defaultdict(list)
        for e in rows:
            by_plant[(e["plant_name"], e["plant_id"])].append(e)
        for (pname, pid), es in sorted(by_plant.items()):
            L += [f"### {pname} ({pid})", ""]
            for e in es:
                name = e["unit_name"] or ""
                who = ((name if name.lower().startswith("unit") else f"Unit {name}")
                       + f" ({e['unit_id']})" if e["unit_id"] else "Whole plant")
                line = f"- {who}: {describe(e)}"
                if kind == "exception":
                    line += f" {why_exception(e)}"
                elif kind == "person" and e.get("unit_fuel_blank"):
                    line += (" The unit has no fuel in the database. It is probably "
                             "a blank unit to delete or fill in.")
                L.append(line)
            L.append("")
    if not errors:
        L += ["No validation errors.", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    who = ap.add_mutually_exclusive_group(required=True)
    who.add_argument("--state", help="a US state, e.g. New York")
    who.add_argument("--country", help="a country (Country/Area value), e.g. Germany")
    ap.add_argument("--closeout", action="store_true",
                    help="exit 1 if any fix or person item remains")
    ap.add_argument("--out-dir", default=None, help="default: <repo>/work")
    a = ap.parse_args()

    scope = make_scope(state=a.state, country=a.country)
    tag = f"us-{scope['slug']}" if scope["kind"] == "state" else scope["slug"]
    stamp = datetime.datetime.now().astimezone().isoformat(timespec="minutes")
    plants, errors = build(scope)
    if not plants:
        sys.exit(f"ERROR: no oil or gas plants found for {scope['name']} "
                 f"(country {scope['country']!r}); check the spelling")
    out = Path(a.out_dir) if a.out_dir else work_dir()
    out.mkdir(parents=True, exist_ok=True)
    jpath, mpath = out / f"validation_{tag}.json", out / f"validation_{tag}.md"
    jpath.write_text(json.dumps({"where": scope, "read": stamp,
                                 "plants_checked": len(plants), "errors": errors,
                                 "timelines": fetch_timelines(scope)},
                                indent=2, ensure_ascii=False), encoding="utf-8")
    mpath.write_text(memo(scope, plants, errors, stamp), encoding="utf-8")

    kinds = Counter(e["kind"] for e in errors)
    print(f"{scope['kind']}: {scope['name']}  plants: {len(plants)}  "
          f"with errors: {len({e['plant_id'] for e in errors})}")
    print(f"fix: {kinds['fix']}  person: {kinds['person']}  "
          f"exception (ignored, coal or bioenergy only): {kinds['exception']}")
    print(f"wrote {jpath}\nwrote {mpath}")
    if a.closeout:
        blocking = kinds["fix"] + kinds["person"]
        print("CLOSE-OUT CLEAN" if not blocking else
              f"CLOSE-OUT BLOCKED: {blocking} validation errors to resolve")
        sys.exit(1 if blocking else 0)


if __name__ == "__main__":
    main()
