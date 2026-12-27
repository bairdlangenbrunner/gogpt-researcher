#!/usr/bin/env python3
"""
Assemble a scope batch (one US state or one country): turn the per-plant
research shards into the staged lane files (and, in blind mode, the
calibration comparison and memo).

Contract: notes/us_state_agent_plan.md (directory layout, modes, shard
contract, staged record additions, calibration memo) and
docs/reference/staged_json_schema.md (the lane files). Free text this script
writes (the `action` line, appended notes, the memo) follows
docs/reference/notes_style.md.

    python assemble_state.py --batch ../batches/us-md \
        [--csv gem_export_gogpt_scoped.csv] [--stamp YYYYMMDD_HHMM_ET] \
        [--quarter q4-2026]

Inputs
  briefs/_index.json         plants, unit IDs, mode (blind | update), csv path,
                             `where` (the scope: kind state | country, name,
                             slug, country, postal; an older index with only
                             state / postal is read as a US state)
  shards/<L...>.json         one per plant, written by the research subagent
  shards/_state.json         optional: scope-wide items from the state- or
                             country-level search and the IRP step: qa and
                             monitor (new plants, gas-fired data centers),
                             newplants (full new-plant records, record_id
                             us-<postal>:new:<plant slug>), newunits (each
                             names its plant with gem_plant_id), and
                             meta.irp_summary (one sentence per utility)
  the fresh export           --csv, else the `csv` named in _index.json, else
                             scripts/gem_export_gogpt_scoped.csv
  briefs/_hidden/<L...>.json blind mode only: the withheld GEM values

Outputs (staging/ is overwritten on every run; it is the pending-state store,
and `record_id` is stable so review decisions survive a rebuild)
  staging/staged_updates.json   staging/staged_qa.json
  staging/staged_monitor.json   staging/staged_newunits.json
  staging/staged_entity.json    (all five always written, empty if nothing)
  staging/staged_newplants.json only when _state.json staged a new plant
  staging/irp_summary.json      when the brief index has an "irp" entry: the
                                per-utility sentences for the Notes draft
  A record whose finding carried irp true, or whose source is one of the plan
  links the IRP step listed, is written with "irp": true (the review page and
  the workbook use it for checklist row 37, the IRP box).
  staging/comparison.json            blind mode only
  calibration_<stamp>_ET.md          blind mode only, in the batch dir; never
                                     overwritten (rerun for a fresh stamp)

How each finding is judged
  Every finding (unit-level `units[].findings`, and plant-level
  `plant_findings`, which apply to every unit of the plant) is compared with
  the export's current cell for that unit:
    numbers   Capacity (MW) / Capacity Per Engine equal within 0.5 MW or 1%;
              Number Of Engines and the year columns compared as integers;
              Latitude / Longitude equal within 0.005 degrees
    Status    case-insensitive; "shelved - inferred 2 y" with a hyphen, en
              dash or em dash all equal (staged values use the hyphen form the
              live DB stores)
    owners    Owner(s) / Operator(s): whitespace, case, commas and periods
              ignored; "[100%]", "[100.0%]" and "(100%)" equal; a lone name
              with no share counts as 100%; order of the ";" list ignored
    fuel      "fossil gas: natural gas" equals "natural gas" (category prefix
              dropped, token set compared)
    tech      "CC" equals "combined cycle" (and the other abbreviations)
    other     whitespace-normalized, case-insensitive text
  Verdicts: match | fill (GEM blank, research has a value) | change |
  research_blank (research found nothing, GEM has a value; only from
  `not_found`) | both_blank. Blind mode adds not_reported (GEM has a value
  and the shard neither reported the field nor listed it in `not_found`);
  that verdict lives only in the comparison and memo.

What becomes a staged record (one record per unit and field; `cluster` = the
unit ID so the build can group a unit's edits)
  fill, change     updates record: fields / current / refs (keyed by the Data
                   Source column via build_review_package.ref_col_for) /
                   verifications / tier / independent / source_language "en" /
                   researcher_notes (the finding's note, plus the unit's notes
                   on the unit's first record) / action / record_id
                   `<plant_id>:<unit_id>:<field slug>`.
                   With no URL at all (an inferred status included: it cites the
                   Latest Activity source, Baird 2026-10-27) it goes to the qa lane
                   (concern_type "other", the value in `proposed_value`).
  match + new URL  updates record with `reverified: true`, fields = the
                   export's current string (so the workbook colors it blue),
                   refs = only the URLs not already in the Data Source cell.
  match, no new URL  no record, counted.
  Status Detail carries its source link in its own text (Baird 2026-10-08):
  a fill/change appends the links to the new entry ("...: https://...") and
  keys them under "Status Detail", never Status Data Source; a match makes no
  record even with a new link, since the existing text is never rewritten.
  Status change at tier high with fewer than two distinct hosts among the
  verified URLs is lowered to medium here, with a plain sentence appended to
  the note (a status change needs two independent publishers for green).
  Any other medium finding with a link whose verification loaded, names the
  plant and states the value is raised to high (one fully validated source is
  green; build_review_package.validated_tier).

Plant-level findings become ONE record: `applies_to_all_units: true`,
`sibling_unit_ids`, `sibling_current` {unit_id: current cell} (so the gate can
check every unit), anchored on the first unit whose verdict is fill/change
(else the first unit), record_id `<plant_id>:plant:<field slug>`.

Location (docs/reference/location.md): Latitude, Longitude and Location
accuracy, wherever the shard reported them, become ONE plant-level record,
record_id `<plant_id>:plant:location`, with `sibling_current` holding a dict
of the three columns per sibling unit. The point is staged when it fills a
blank, moves more than 500 m, or makes the plant exact; a nearer point on a
plant that stays approximate is dropped. A move on a plant the brief did not
hand to the location step (no checklist row 25 on its task) becomes a qa
question instead. The shard's top-level `location` object (method, moved_m,
control_points, fit_m, image, needs_review, review_note) passes through as
`location_method`, `location_moved_m` (recomputed from the export),
`location_control_points`, `location_fit_m`, `location_image` (made
batch-relative) and `location_needs_review`; the pin link for the staged
point is added to the Location Data Source refs when the shard left it out.

The shard's qa / monitor / newunits / entities sections pass through to their
lane files with identity and a record_id added. A shard's list-shaped `refs`
on qa / monitor items is stored as {"links": [...]}, since those items have no
value column to key on.

Checklist bookkeeping (review_app/checklist.py; the QC/Country checklist tab)
  checks         every updates / qa record produced by a brief task carries
                 that task's checklist row numbers, looked up in _index.json by
                 unit (or sibling) and field; the review page files the edit
                 under those boxes.
  concern_type   a qa item's free text is mapped onto the vocabulary (a staged
                 column name, or duplicate / existence / scope /
                 capacity-threshold / identity / attribution / conversion-link
                 / location / source / validation / other). The record_id slug
                 still comes from the raw text, so ids do not move; the raw
                 text is kept in `concern_type_raw` when it differed.
  monitor        `monitor_reason` is filled from the older `item` key or the
                 first sentence of the note; `monitor_kind` is the shard's
                 value, else existing_plant when a GEM plant id is set, else
                 new_to_tracker. `watch_case` (schema_constants.WATCH_CASES)
                 is the shard's value; a new-row lead this script demotes gets
                 `unverified`. A candidate a reviewer removed from the watch
                 list (call `remove` in staging/review_log.jsonl, matched by
                 record_id or by plant name) is dropped and listed.

Nothing here verifies URLs or judges sources: run state_gate.py next; it
must print GATE CLEAN before build_review_package.py.
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from build_review_package import (_split_urls, additive_value, note_id_lines, entity_to_create, inline_value,  # noqa: E402
                                  ref_col_for, validated_tier, value_cols_for)
from geo import MAPS_URL, distance_m, fmt5, parse_coord, pin_is_source, pin_link, pin_point, valid_point  # noqa: E402
import miso_queue  # noqa: E402
from paths import gogpt_scoped_csv  # noqa: E402
from schema_constants import (ADDITIVE_TEXT_COLUMNS, EVIDENCE_KEY, IDENTITY_COLUMNS, INLINE_SOURCE_COLUMNS,  # noqa: E402
                              LOCATION_METHODS, RESEARCH_FIELDS, is_data_source_column,
                              milestone_label)
from review_app.checklist import (  # noqa: E402
    CONCERN_VOCAB, MONITOR_KINDS, name_key, normalize_concern_type)

ET = ZoneInfo("America/New_York")
LANE_FILES = ["updates", "qa", "monitor", "newunits", "entity", "newplants"]
# newplants is written only when the scope-wide search staged one (an IRP plan's
# new plant); the other five are always written
ALWAYS_WRITTEN = LANE_FILES[:5]

CAPACITY_FIELDS = {"Capacity (MW)", "Capacity Per Engine"}
INT_FIELDS = {"Number Of Engines", "Start year", "Retired year",
              "Planned retire", "Cancellation year"}
COORD_FIELDS = {"Latitude", "Longitude"}
COORD_TOL = 0.005
# the location step (docs/reference/location.md): the three fields are staged
# together in one plant-level record; a point that moves less than this on a
# plant that stays approximate is not worth an edit
LOCATION_FIELDS = ("Latitude", "Longitude", "Location accuracy")
# place fields ride on the one Location card with the point (Baird 2026-10-21)
PLACE_FIELDS = ("City", "Local area (taluk, county)", "Major area (prefecture, district)")
LOCATION_MOVE_M = 500
TIER_RANK = {"high": 2, "medium": 1, "low": 0}
ENTITY_FIELDS = {"Owner(s)", "Operator(s)"}
TECH_ABBR = {"CC": "combined cycle", "GT": "gas turbine",
             "AGT": "gas turbine", "ST": "steam turbine",
             "IC": "internal combustion",
             "ICCC": "internal combustion combined cycle",
             "ISCC": "integrated solar combined cycle",
             "AFC": "allam-fetvedt cycle"}
VERDICTS = ["match", "fill", "change", "research_blank", "both_blank",
            "not_reported"]
VERDICT_MEANING = {
    "match": "GEM and the research agree",
    "fill": "GEM is blank and the research found a value",
    "change": "GEM and the research disagree",
    "research_blank": "GEM has a value and the research found nothing",
    "both_blank": "both are blank",
    "not_reported": "GEM has a value and the research did not mention the field",
}
DOWNGRADE_NOTE = ("Only one publisher reports this status change. It needs a "
                  "second, independent source before it counts as fully "
                  "confirmed.")
SHARE_RE = re.compile(r"[\[(]\s*(\d+(?:\.\d+)?)\s*%\s*[\])]")


# ---------------------------------------------------------------- helpers ---

def now_et() -> datetime.datetime:
    return datetime.datetime.now(ET)


def ws(v) -> str:
    """Whitespace-normalized string ('' for None)."""
    return re.sub(r"\s+", " ", "" if v is None else str(v)).strip()


def is_blank(v) -> bool:
    return ws(v) == ""


def to_float(v):
    try:
        return float(ws(v).replace(",", ""))
    except ValueError:
        return None


def norm_status(v) -> str:
    """Lowercase; inferred variants written with the hyphen the DB stores."""
    s = ws(v).lower()
    return re.sub(r"\s*[-–—]\s*inferred", " - inferred", s)


def norm_entities(v):
    parts = []
    for p in (x for x in ws(v).split(";") if x.strip()):
        m = SHARE_RE.search(p)
        share = float(m.group(1)) if m else None
        name = ws(re.sub(r"[.,]", "", SHARE_RE.sub("", p)).lower())
        parts.append([name, share])
    if len(parts) == 1 and parts[0][1] is None:
        parts[0][1] = 100.0
    return tuple(sorted((n, None if s is None else round(s, 1))
                        for n, s in parts))


def norm_fuel(v):
    return {t.split(":", 1)[-1].strip().lower()
            for t in ws(v).split(",") if t.strip()}


def norm_tech(v) -> str:
    s = ws(v)
    if s.lower() == "aeroderivative gas turbine":
        return "gas turbine"   # the web form has no aeroderivative option
    return TECH_ABBR.get(s.upper(), s.lower())


def values_equal(field: str, gem, research) -> bool:
    if is_blank(gem) and is_blank(research):
        return True
    if is_blank(gem) or is_blank(research):
        return False
    if field == "Status":
        return norm_status(gem) == norm_status(research)
    if field in CAPACITY_FIELDS | INT_FIELDS | COORD_FIELDS:
        a, b = to_float(gem), to_float(research)
        if a is not None and b is not None:
            if field in CAPACITY_FIELDS:
                return abs(a - b) <= max(0.5, 0.01 * abs(a))
            if field in INT_FIELDS:
                return int(a) == int(b)
            return abs(a - b) <= COORD_TOL
    if field in ENTITY_FIELDS:
        return norm_entities(gem) == norm_entities(research)
    if field == "Fuel":
        return norm_fuel(gem) == norm_fuel(research)
    if field == "Turbine/Engine Technology":
        return norm_tech(gem) == norm_tech(research)
    if field in IDENTITY_COLUMNS:
        # A name fix that only removes a double space or changes case is a real
        # edit (the validation report asks for it); Alaska, 2026-12-09, lost one.
        return str(gem).strip() == str(research).strip()
    return ws(gem).lower() == ws(research).lower()


def verdict_for(field: str, gem, research) -> str:
    rb, gb = is_blank(research), is_blank(gem)
    if rb and gb:
        return "both_blank"
    if rb:
        return "research_blank"
    if gb:
        return "fill"
    return "match" if values_equal(field, gem, research) else "change"


def host_of(url: str) -> str:
    """Publisher host, www. dropped, Wayback captures unwrapped."""
    p = urlparse(str(url).strip())
    h = (p.hostname or "").lower()
    if h == "web.archive.org":
        m = re.match(r"/web/[^/]+/(.+)", p.path)
        if m:
            inner = m.group(1)
            return host_of(inner if "://" in inner else "http://" + inner)
    return h[4:] if h.startswith("www.") else h


def verified_urls(urls, verifications) -> list[str]:
    ok = {v.get("url") for v in (verifications or []) if v.get("ok")}
    return [u for u in urls if u in ok]


def field_slug(field: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(field).lower()).strip("-")


def load_index(batch: Path) -> dict:
    p = batch / "briefs" / "_index.json"
    if not p.exists():
        sys.exit(f"ERROR: {p} not found. Run build_state_brief.py first.")
    return json.loads(p.read_text(encoding="utf-8"))


def scope_of(index: dict) -> dict:
    """The batch scope from _index.json; an index written before country mode
    (state / postal only) is a US state."""
    w = index.get("where")
    if w:
        return w
    state = index.get("state", "")
    return {"kind": "state", "name": state, "country": "United States",
            "slug": state.lower().replace(" ", "-"),
            "postal": index.get("postal", "")}


def resolve_csv(arg, index: dict) -> Path:
    if arg:
        return Path(arg)
    if index.get("csv") and Path(index["csv"]).exists():
        return Path(index["csv"])
    return gogpt_scoped_csv()


def load_export(csv_path: Path, unit_ids=None):
    """-> (header, {unit_id: {header: cell}}). Header re-derived every run."""
    if not Path(csv_path).exists():
        sys.exit(f"ERROR: export CSV not found: {csv_path}")
    rows = {}
    with open(csv_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        i_uid = header.index("GEM unit ID")
        for row in reader:
            if len(row) <= i_uid:
                continue
            if unit_ids is None or row[i_uid] in unit_ids:
                rows[row[i_uid]] = dict(zip(header, row))
    return header, rows


def load_shard(batch: Path, pid: str):
    """-> (shard dict or None, problem string or '')."""
    p = batch / "shards" / f"{pid}.json"
    if not p.exists():
        return None, "no shard file"
    try:
        shard = json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        return None, f"shard does not parse ({e})"
    return merge_location_review(shard, batch / "shards" / f"{pid}.review.json"), ""


def merge_location_review(shard, review_path: Path):
    """A second-look shard (build_sweep_args.py --location-review) replaces the
    first shard's location: its `location` object and its coordinate findings,
    wherever they sit, win; everything else in the first shard stays."""
    if not review_path.exists():
        return shard
    try:
        review = json.loads(review_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return shard
    if not review.get("meta", {}).get("done"):
        return shard
    pf = dict(shard.get("plant_findings") or {})
    for f in LOCATION_FIELDS:
        pf.pop(f, None)
    for u in shard.get("units") or []:
        for f in LOCATION_FIELDS:
            (u.get("findings") or {}).pop(f, None)
    rpf = review.get("plant_findings") or {}
    found = {f: rpf[f] for f in LOCATION_FIELDS if f in rpf}
    for u in review.get("units") or []:
        for f in LOCATION_FIELDS:
            if f in (u.get("findings") or {}) and f not in found:
                found[f] = u["findings"][f]
    pf.update(found)
    shard["plant_findings"] = pf
    shard["location"] = review.get("location") or {}
    shard["qa"] = [q for q in shard.get("qa") or [] if q.get("concern_type") != "location"] + \
        [q for q in review.get("qa") or [] if q.get("concern_type") == "location"]
    shard["source_log"] = (shard.get("source_log") or []) + (review.get("source_log") or [])
    shard.setdefault("meta", {})["location_review"] = str(review_path.name)
    return shard


# ------------------------------------------------------------ plain words ---

def unit_label(unit_name: str, uid: str) -> str:
    return f"unit {unit_name} ({uid})" if unit_name else f"unit {uid}"


def moved_words(m) -> str:
    """A distance in plain words: 340 m, 1.2 km."""
    if m is None:
        return "an unknown distance"
    return f"{m / 1000:.1f} km" if m >= 1000 else f"{int(round(m))} m"


def link_phrase(n: int) -> str:
    return "the link below" if n == 1 else f"the {n} links below"


def note_lines_phrase(value):
    """How an action names a Notes entry of several lines (Baird 2026-12-23: each number on its own line)."""
    lines = [ln.strip() for ln in note_id_lines(str(value)).split("\n") if ln.strip()]
    return str(value) if len(lines) < 2 else "these lines, each on its own line: " + "; ".join(lines)


def build_action(kind, field, value, current, target, ref_col, n_urls,
                 each_unit=False, additive=False, inline=False):
    # Status Detail values often end in a period; drop it so the sentence
    # does not read "...in 2027.. It now says".
    if inline and kind != "reverified":
        # Status Detail carries its own links, one per line under the text
        # (Baird 2026-10-08, 2026-10-09), so the entry is quoted as a block
        if additive:
            s = (f"Add the entry below at the top of the {field} box of {target}, "
                 "above the text already there. Keep the existing text below it, "
                 "word for word.")
        elif kind == "fill":
            s = f"Set {field} of {target} to the entry below. The box is empty now."
        else:
            s = f"Set {field} of {target} to the entry below. It now says {current}."
        return (s + " The source links are part of the entry, one per line. Do "
                "not add them to the Status Data Source box.\n\n" + str(value).strip())
    value = str(value).rstrip(". ") if value is not None else value
    current = str(current).rstrip(". ") if current else current
    if field == "Notes" and kind != "reverified" and value:
        value = note_lines_phrase(value)
    if kind == "reverified":
        s = f"Leave {field} of {target} as {value}. It is still correct."
    elif kind == "fill":
        s = f"Set {field} of {target} to {value}. The box is empty now."
    elif additive:
        # Status Detail and Notes are running logs: `value` here is only the
        # new text, which goes above what the box already says.
        s = (f"Add this at the top of the {field} box of {target}, above the "
             f"text already there: {value}. Keep the existing text below it, "
             "word for word.")
    else:
        s = f"Set {field} of {target} to {value}. It now says {current}."
        if field == "Status":
            # a status is a row on the timeline: the older rows stay (Baird 2026-12-22)
            s = status_change_action(target, value, current)
    if inline:
        # Status Detail carries its own link (Baird 2026-10-08)
        s += (" The source link is part of this text. Do not add it to the "
              "Status Data Source box.")
    elif n_urls and ref_col == EVIDENCE_KEY and field == "Notes":
        # Notes has no Data Source box (schema_constants.SOURCELESS_TEXT_COLUMNS)
        s += (f" {link_phrase(n_urls).capitalize()} {'are' if n_urls > 1 else 'is'} where "
              "the number comes from. Notes has no Data Source box, so there is "
              "no link to add.")
    elif n_urls and ref_col == EVIDENCE_KEY:
        # a name has no Data Source box (schema_constants.IDENTITY_COLUMNS)
        s += (f" {link_phrase(n_urls).capitalize()} {'are' if n_urls > 1 else 'is'} the "
              "evidence for the name. A name has no Data Source box, so there is "
              "no link to add.")
    elif n_urls:
        s += (f" Add {link_phrase(n_urls)} to the {ref_col} box"
              f"{' on each unit' if each_unit else ''}. "
              "Keep the links already there.")
    else:
        s += (" There is no link to add. The note explains how this status "
              "was worked out.")
    return s


def status_change_action(target, value, current):
    """A new status is a new row on top of the older ones, never a replacement (Baird 2026-12-22,
    after the Enchanted Rock El Paso card read as if construction replaced pre-construction).
    A correction backward (construction to pre-construction) is not a new step and says so."""
    ladder = ["announced", "pre-construction", "construction", "operating", "mothballed", "retired"]
    new, old = str(value).strip().lower(), str(current).strip().lower()
    forward = (new in ladder and old in ladder and ladder.index(new) > ladder.index(old)) or (
        new in ("shelved", "cancelled") and old in ladder[:3])
    if not forward:
        return f"Set Status of {target} to {value}. It now says {current}."
    return (f"Add a new {value} row to the Milestone Timeline of {target}. The status is now "
            f"{current}. Keep the {current} row and every other older row.")


def step_action(steps):
    """What to do with one or more dated steps ("construction, May 2025"): date the row the
    timeline already has, or add one."""
    return (f"In the unit's Milestone Timeline, enter this dated step: {steps}. If the timeline "
            "already has a row for that step with no date, open that row and fill in the date. "
            "If it has no such row, add one. Put the link in the entry's source. Keep every "
            "other row as it is.")


def split_status_detail(rec):
    """A Status Detail edit that also dates status steps becomes two records (Baird
    2026-11-06, after Cooper Unit 3): the Status Detail text alone, which the review page
    files as minor, and a `<plant>:<unit>:status-timeline` record that holds the milestone
    entries and the validation answer (check 7), which it files as major. Any other record
    comes back unchanged, in a list of one. Status records keep their milestones."""
    if list(rec.get("fields") or {}) != ["Status Detail"] or not rec.get("milestones"):
        return [rec]
    rid = rec["record_id"]
    tl_id = (rid[: -len(":status-detail")] if rid.endswith(":status-detail") else rid) + ":status-timeline"
    ms = list(rec["milestones"])
    srcs = [u for m in ms for u in (m.get("sources") or []) if u]
    steps = "; ".join(f"{m.get('status', '')}, {milestone_label(m) or 'no date'}" for m in ms)
    timeline = {k: v for k, v in rec.items()
                if k not in ("fields", "current", "refs", "additive", "action", "researcher_notes",
                             "applies_to_all_units", "sibling_unit_ids", "sibling_current")}
    timeline.update({
        "record_id": tl_id, "fields": {}, "current": {}, "refs": {},
        "verifications": [v for v in rec.get("verifications") or [] if v.get("url") in srcs],
        # independent only when the steps' own links come from two publishers
        "independent": bool(rec.get("independent")) and len({host_of(u) for u in srcs}) > 1,
        "milestones": ms,
        "researcher_notes": " ".join(
            [m.get("note", "") for m in ms if m.get("note")]
            + [f"The date is in {u}." for u in dict.fromkeys(srcs)]) or rec.get("researcher_notes", ""),
        "action": step_action(steps),
    })
    detail = {k: v for k, v in rec.items() if k != "milestones"}
    checks = [c for c in rec.get("checks") or [] if c != 7]
    if checks:
        detail["checks"] = checks
    else:
        detail.pop("checks", None)
    return [detail, timeline]


def _milestone_slug(status) -> str:
    return re.sub(r"[^a-z0-9]+", "-", ws(status).lower()).strip("-") or "step"


def split_milestone_cards(records):
    """One review card per status step (Baird 2026-12-15, after Cazador del Sol showed its
    announced and pre-construction dates on one Status card). Each dated step of a unit ends up
    on exactly one record:

    - a Status record keeps the step for the status it proposes;
    - a record that holds only milestone entries keeps its first step that no other card shows
      on the same date; the rest move;
    - a step that moves goes to the record that already holds that status for the unit when the
      date is the same (its sources, verifications and note join), else to a new record
      `<plant>:<unit>:milestone-<status>` with that step's date, sources, verifications and note;
    - a milestone-only record left with no step of its own is dropped (its steps are on the
      cards that hold them).

    Records with `units` (adds) are left alone: an add is one decision. Returns (records,
    changes), one line per change for the caller to print. Every kept record keeps its
    record_id, so review decisions keep their keys; a step moved to a new record starts
    undecided."""
    out, changes = list(records), []

    def unit_key(r):
        return ws(r.get("gem_unit_id")) or ws(r.get("gem_plant_id")) or ws(r.get("record_id"))

    def st_of(m):
        return ws(m.get("status")).lower()

    vmap = {}        # url -> a verification of it from any record, so a moved step keeps its proof
    for r in out:
        for v in r.get("verifications") or []:
            if isinstance(v, dict) and v.get("url") and v["url"] not in vmap:
                vmap[v["url"]] = v
    status_recs = [r for r in out if not r.get("units") and r.get("milestones")
                   and "Status" in (r.get("fields") or {})]
    step_recs = [r for r in out if not r.get("units") and r.get("milestones") and not (r.get("fields") or {})]
    holders = {}     # (unit, status) -> (record, milestone) that shows the step
    for r in status_recs:
        st = ws(r["fields"]["Status"]).lower()
        for m in r["milestones"]:
            if st_of(m) == st:
                holders.setdefault((unit_key(r), st), (r, m))
    for r in step_recs:
        for m in r["milestones"]:
            holders.setdefault((unit_key(r), st_of(m)), (r, m))

    def place(r, m, base):
        """Put a step taken off r on the card that holds its status, or on a new card."""
        st, srcs = st_of(m), [u for u in (m.get("sources") or []) if u]
        rid = ws(r.get("record_id"))
        held = holders.get((unit_key(r), st))
        if held and held[0] is not r and milestone_label(held[1]) == milestone_label(m):
            twin, tm = held
            have = tm.setdefault("sources", [])
            have += [u for u in srcs if u not in have]
            if ws(m.get("note")) and ws(m.get("note")) not in ws(tm.get("note")):
                tm["note"] = join_notes(ws(tm.get("note")), ws(m.get("note")))
            tv = twin.setdefault("verifications", [])
            seen = {v.get("url") for v in tv if isinstance(v, dict)}
            tv += [vmap[u] for u in dict.fromkeys(srcs) if u in vmap and u not in seen]
            ck = sorted(set(twin.get("checks") or []) | set(r.get("checks") or []))
            if ck:
                twin["checks"] = ck      # a validation answer (check 7) goes with the step
            changes.append(f"{rid}: the {st} step joined {twin['record_id']}")
            return
        vers = [vmap[u] for u in dict.fromkeys(srcs) if u in vmap]
        new = {k: r[k] for k in ("gem_unit_id", "gem_plant_id", "plant_name", "unit_name", "country",
                                 "cluster", "source_language", "applies_to_all_units",
                                 "sibling_unit_ids", "irp") if k in r}
        new.update({
            "record_id": f"{base}:milestone-{_milestone_slug(st)}",
            "verdict": "fill", "fields": {}, "current": {}, "refs": {},
            "verifications": vers,
            "tier": "high" if any(v.get("ok") and v.get("contains_value") for v in vers)
            else ("medium" if vers else "low"),
            "independent": len({host_of(u) for u in srcs if host_of(u)}) > 1,
            "milestones": [m],
            "researcher_notes": join_notes(ws(m.get("note")), *[f"The date is in {u}." for u in srcs]),
            "action": step_action(f"{st}, {milestone_label(m) or 'no date'}"),
        })
        if r.get("checks"):
            new["checks"] = list(r["checks"])
        out.insert(out.index(r) + 1, new)
        holders.setdefault((unit_key(r), st), (new, m))
        changes.append(f"{rid}: the {st} step moved to {new['record_id']}")

    def base_of(r):
        rid = ws(r.get("record_id"))
        return rid.rsplit(":", 1)[0] if re.search(r":status[a-z-]*$", rid) else rid

    for r in status_recs + step_recs:
        ms = list(r["milestones"])
        if r in status_recs:
            st = ws(r["fields"]["Status"]).lower()
            keep = [m for m in ms if st_of(m) == st][:1]
        else:
            # a step another card shows on the same date goes there; one on a different date stays
            def elsewhere(m):
                h = holders.get((unit_key(r), st_of(m)))
                return bool(h) and h[0] is not r and milestone_label(h[1]) == milestone_label(m)
            keep = [m for m in ms if not elsewhere(m)][:1]
        loose = [m for m in ms if not any(m is k for k in keep)]
        if not loose:
            continue
        r["milestones"] = keep
        for m in loose:
            if holders.get((unit_key(r), st_of(m)), (None, None))[1] is m:
                del holders[(unit_key(r), st_of(m))]     # r no longer shows it
            place(r, m, base_of(r))
        if not keep and r in step_recs:
            out.remove(r)
            changes.append(f"{r['record_id']}: dropped, every step it held is on another card")
    return out, changes


def merge_plant_question(rec, qa_records, plant_unit_ids):
    """Fold a plant-level question from the scope-wide pass into the shard's own question on the
    same concern, so a reviewer sees one card (Baird 2026-10-27, gem-review-app docs/questions.md).

    rec is the statewide qa record (gem_plant_id set, no gem_unit_id). It folds into a record in
    qa_records on the same plant with the same concern_type when that record sits on the plant
    itself, or on the plant's only unit. The kept record gains the union of refs and
    verifications, a second paragraph in researcher_notes with the statewide finding and
    recommendation, and merged_from with the dropped record id. Returns the kept record, or
    None when nothing matches (the caller then appends rec as usual)."""
    pid = ws(rec.get("gem_plant_id"))
    if not pid or ws(rec.get("gem_unit_id")):
        return None
    ct = ws(rec.get("concern_type"))
    units = [u for u in (plant_unit_ids or []) if u]
    for target in qa_records:
        if ws(target.get("gem_plant_id")) != pid or ws(target.get("concern_type")) != ct:
            continue
        tu = ws(target.get("gem_unit_id"))
        if tu and not (len(units) == 1 and tu == units[0]):
            continue
        refs = dict(target.get("refs") or {})
        for k, v in (rec.get("refs") or {}).items():
            have = refs.get(k)
            if isinstance(have, list) and isinstance(v, list):
                refs[k] = have + [u for u in v if u not in have]
            elif k not in refs:
                refs[k] = v
        target["refs"] = refs
        vers = list(target.get("verifications") or [])
        seen = {v.get("url") for v in vers if isinstance(v, dict)}
        for v in rec.get("verifications") or []:
            if isinstance(v, dict) and v.get("url") not in seen:
                vers.append(v)
                seen.add(v.get("url"))
        if vers:
            target["verifications"] = vers
        second = " ".join(x for x in (ws(rec.get("finding")), ws(rec.get("recommendation"))) if x) \
            or ws(rec.get("researcher_notes")) or ws(rec.get("note"))
        if second:
            target["researcher_notes"] = join_notes(ws(target.get("researcher_notes")),
                                                    "A second check of the plan found: " + second)
        target["merged_from"] = rec.get("record_id") or ""
        if rec.get("irp"):
            target["irp"] = True
        return target
    return None


def join_notes(*parts) -> str:
    return " ".join(ws(p) for p in parts if ws(p))


# --------------------------------------------------------------- assemble ---

class Assembler:
    def __init__(self, batch: Path, csv_path: Path, quarter: str):
        self.batch = batch
        self.index = load_index(batch)
        self.mode = self.index.get("mode", "update")
        self.where = scope_of(self.index)
        self.country = self.where.get("country") or "United States"
        self.state = self.where["name"] if self.where.get("kind") == "state" else ""
        self.postal = self.where.get("postal", "")
        # the record_id prefix for scope-wide items: us-md for a state, germany for a country
        self.tag = (f"us-{self.postal}" if self.postal
                    else self.where.get("slug") or "scopewide")
        self.quarter = quarter
        self.csv_path = csv_path
        self.warnings: list[str] = []
        self.lanes = {lane: [] for lane in LANE_FILES}
        self.verdicts = Counter()
        self.match_no_new_url = 0
        self.downgraded = 0
        self.promoted = 0
        self.misplaced_remapped = 0
        self.misplaced_dropped = 0
        self.comparison: dict = {}
        self.unit_notes_used: set[str] = set()
        self.shards: dict = {}
        self.hidden: dict = {}
        # (plant_id, unit_id or None, field) -> checklist rows from the brief tasks
        self.task_checks: dict = defaultdict(set)
        self.tasks_derived = False
        for p in self.index["plants"]:
            for uid, tasks in (p.get("tasks") or {}).items():
                for t in tasks:
                    # a task with no export column (an undated status step, a
                    # broken replacement link) is keyed on "validation", so the
                    # qa item that answers it keeps the task's rows
                    for f in t.get("fields") or ["validation"]:
                        self.task_checks[(p["plant_id"], uid, f)] |= set(t.get("checks") or [])
            for t in p.get("plant_tasks") or []:
                for f in t.get("fields") or ["validation"]:
                    self.task_checks[(p["plant_id"], None, f)] |= set(t.get("checks") or [])
        self.removed_ids, self.removed_names = self.load_removed()
        self.dropped: list[str] = []
        self.merged: list[tuple[str, str]] = []   # (statewide question id, the plant question it folded into)
        # the IRP step (build_state_brief.py --irp): plan links, so a record whose
        # source is a plan file is marked irp even when the shard forgot the flag
        irp = self.index.get("irp") or {}
        self.irp_links = {u.rstrip("/") for u in irp.get("links") or []}
        self.irp_summary: dict = {}

    def load_removed(self):
        """Watch-list candidates a reviewer removed (review_log.jsonl)."""
        ids, names = set(), set()
        log = self.batch / "staging" / "review_log.jsonl"
        if not log.exists():
            return ids, names
        for line in log.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("kind") == "monitor" and r.get("call") == "remove":
                ids.add(r.get("record_id"))
                if r.get("plant_name"):
                    names.add(name_key(r["plant_name"]))
        return ids, names

    def checks_for(self, pid, uid, field, siblings=None):
        out = set(self.task_checks.get((pid, None, field), ()))
        for u in [uid] + list(siblings or []):
            out |= self.task_checks.get((pid, u, field), set())
        return sorted(out)

    # -- loading
    def load(self):
        unit_ids = {u for p in self.index["plants"] for u in p["unit_ids"]}
        for p in self.index["plants"]:
            shard, problem = load_shard(self.batch, p["plant_id"])
            if shard is None:
                self.warnings.append(f"{p['plant_id']}: {problem}; skipped")
                continue
            if not (shard.get("meta") or {}).get("done"):
                self.warnings.append(f"{p['plant_id']}: shard not marked done; "
                                     "assembled anyway")
            self.shards[p["plant_id"]] = shard
            unit_ids |= {u.get("gem_unit_id") for u in shard.get("units") or []}
        self.header, self.export = load_export(self.csv_path, unit_ids)
        if self.mode == "update" and not any("tasks" in p for p in self.index["plants"]):
            self.derive_task_checks()
        if self.mode == "blind":
            for pid in self.shards:
                hp = self.batch / "briefs" / "_hidden" / f"{pid}.json"
                if not hp.exists():
                    self.warnings.append(f"{pid}: blind mode but no _hidden "
                                         "file; comparing against the export")
                    continue
                self.hidden[pid] = json.loads(hp.read_text(encoding="utf-8"))
                self._check_hidden(pid)

    def derive_task_checks(self):
        """An index written before tasks were stored in it: rebuild the
        per-unit tasks from the export rows the way build_state_brief.py
        does, so the records still get their checklist rows. Tasks that came
        from the validation report, the ID match or --extra-tasks cannot be
        recovered this way."""
        from build_state_brief import unit_tasks
        year = int((self.index.get("generated") or "2026")[:4])
        us = self.country.lower() == "united states"
        for p in self.index["plants"]:
            for uid in p["unit_ids"]:
                row = self.export.get(uid)
                if row is None:
                    continue
                for _, fields, checks in unit_tasks(row, year=year, us=us):
                    for f in fields:
                        self.task_checks[(p["plant_id"], uid, f)] |= set(checks)
        self.tasks_derived = True
        self.warnings.append("briefs/_index.json has no tasks (written before "
                             "2026-10-07); checklist rows were derived from the "
                             "export rows instead")

    def _check_hidden(self, pid):
        """The withheld values should equal the export; warn where not."""
        for uid, vals in (self.hidden[pid].get("units") or {}).items():
            row = self.export.get(uid)
            if row is None:
                self.warnings.append(f"{pid}/{uid}: in _hidden but not in export")
                continue
            for h, v in vals.items():
                if h in row and ws(row[h]) != ws(v):
                    self.warnings.append(
                        f"{pid}/{uid}: export {h!r} is {row[h]!r} but the "
                        f"brief withheld {v!r}; export changed since briefs")

    def gem_value(self, pid, uid, field):
        """GEM value for the comparison: _hidden in blind mode, else export."""
        h = ((self.hidden.get(pid) or {}).get("units") or {}).get(uid)
        if h is not None and field in h:
            return h[field]
        return (self.export.get(uid) or {}).get(field, "")

    # -- comparison bookkeeping
    def compare(self, pid, plant_name, uid, field, research, verdict_gem,
                fd, scope):
        unit = (self.comparison.setdefault(pid, {"plant_name": plant_name,
                                                 "units": {}})["units"]
                .setdefault(uid, {"unit_name": (self.export.get(uid) or {})
                                  .get("Unit name", ""), "fields": {}}))
        gem = self.gem_value(pid, uid, field)
        verdict = verdict_gem if verdict_gem == "not_reported" else \
            verdict_for(field, gem, research)
        unit["fields"][field] = {
            "gem": gem, "research": research, "verdict": verdict,
            "tier": (fd or {}).get("tier", ""), "refs": list((fd or {}).get("refs") or []),
            "scope": scope, "note": (fd or {}).get("note", "")}
        self.verdicts[verdict] += 1

    # -- a finding keyed on a Data Source box instead of its value column
    def remap_finding(self, pid, uid, field, fd, row):
        """A finding keyed on "Fuel Data Source" is the agent offering a link
        for that box, usually to replace a dead one (North Dakota, 2026-11-03).
        It is rekeyed to the value column the box backs, carrying the export's
        own value, so it stages as a re-verification that merges the link and
        never changes a value. Returns (value_column, finding, remapped);
        the column is None when no value column of that box holds the value."""
        if not is_data_source_column(field):
            return field, fd, False
        value = ws(fd.get("value"))
        fits = [c for c in value_cols_for(field)
                if not is_blank(row.get(c))
                and (not value or values_equal(c, row.get(c), value))]
        if not fits:
            self.misplaced_dropped += 1
            self.warnings.append(
                f"{pid}/{uid}: finding keyed on the {field} box with value {value!r} "
                "matches no value in the export; skipped")
            return None, fd, True
        col = fits[0]
        self.misplaced_remapped += 1
        self.warnings.append(f"{pid}/{uid}: finding keyed on the {field} box rekeyed "
                             f"to {col} as a re-verification")
        new = dict(fd)
        new["value"] = row.get(col)
        return col, new, True

    # -- one finding against one unit
    def evaluate(self, field, fd, row):
        value = ws(fd.get("value"))
        if field == "Status" and value:
            value = norm_status(value)
        gem = row.get(field, "")
        refs = [u for u in (fd.get("refs") or []) if ws(u)]
        ds_col = ref_col_for(field)
        existing = set(_split_urls(row.get(ds_col, "")))
        return {"value": value, "gem": gem,
                "verdict": verdict_for(field, gem, value), "refs": refs,
                "ds_col": ds_col,
                "new_urls": [u for u in refs if u not in existing]}

    def tier_for(self, field, verdict, fd, refs):
        tier = str(fd.get("tier") or "medium").lower()
        note = ""
        if field == "Status" and verdict == "change" and tier == "high":
            hosts = {host_of(u) for u in verified_urls(refs, fd.get("verifications"))}
            if len(hosts - {""}) < 2:
                tier, note = "medium", DOWNGRADE_NOTE
                self.downgraded += 1
        promoted = validated_tier(field, verdict, tier, refs, fd.get("verifications"),
                                  fd.get("note"))
        if promoted != tier:
            self.promoted += 1
        return promoted, note

    def base_record(self, pid, plant_name, uid):
        row = self.export.get(uid) or {}
        return {"gem_unit_id": uid, "gem_plant_id": pid,
                "plant_name": plant_name or row.get("Plant name", ""),
                "unit_name": row.get("Unit name", ""),
                "country": row.get("Country/Area", self.country)}

    def unit_notes_once(self, uid, notes):
        if uid in self.unit_notes_used or is_blank(notes):
            return ""
        self.unit_notes_used.add(uid)
        return notes

    def stage(self, pid, plant_name, field, fd, anchor_uid, ev, unit_notes,
              siblings=None):
        """Turn one evaluated finding into an updates or qa record (or none)."""
        verdict = ev["verdict"]
        plant_level = siblings is not None
        rid = f"{pid}:{'plant' if plant_level else anchor_uid}:{field_slug(field)}"
        row = self.export.get(anchor_uid) or {}
        current = row.get(field, "")
        # Status Detail and Notes are running logs (Baird 2026-10-07): a change
        # is the new text placed above the old text, never a rewrite. When the
        # box already says it, there is nothing to add and the finding only
        # re-verifies the box.
        additive = field in ADDITIVE_TEXT_COLUMNS and verdict == "change"
        if additive and ws(additive_value(ev["value"], current)) == ws(current):
            verdict, additive = "match", False
        checks = self.checks_for(pid, anchor_uid, field, siblings)
        if plant_level:
            n = len(siblings) + 1
            target = (f"all {n} units of {plant_name}" if n > 1
                      else unit_label(row.get("Unit name", ""), anchor_uid))
        else:
            target = unit_label(row.get("Unit name", ""), anchor_uid)

        inline = field in INLINE_SOURCE_COLUMNS
        if verdict == "match":
            # a Status Detail that already says it has nowhere to put a new
            # link: its links live in its own text, which is never rewritten
            if not ev["new_urls"] or inline:
                self.match_no_new_url += 1
                return
            rec = self.base_record(pid, plant_name, anchor_uid)
            rec.update({
                "record_id": rid, "cluster": anchor_uid, "verdict": "match",
                "reverified": True,
                "fields": {field: current}, "current": {field: current},
                "refs": {ev["ds_col"]: ev["new_urls"]},
                "verifications": fd.get("verifications") or [],
                "tier": str(fd.get("tier") or "medium").lower(),
                "independent": bool(fd.get("independent")),
                "source_language": "en",
                "researcher_notes": join_notes(fd.get("note"), unit_notes),
                "action": build_action("reverified", field, current, current,
                                       target, ev["ds_col"],
                                       len(ev["new_urls"]), plant_level and n > 1)})
        elif verdict in ("fill", "change"):
            value, refs = ev["value"], ev["refs"]
            if not refs:
                rec = self.base_record(pid, plant_name, anchor_uid)
                rec.update({
                    "record_id": rid, "concern_type": "other",
                    "recommendation": ("Find a source that states this value "
                                       "before changing the record."),
                    "fields": {}, "refs": {}, "proposed_value": {field: value},
                    "current": {field: current},
                    "researcher_notes": join_notes(
                        f"The research suggests {field} should be {value}, "
                        "but it gave no source for that, so no edit is "
                        "proposed.", fd.get("note"))})
                if checks:
                    rec["checks"] = checks
                if fd.get("irp"):
                    rec["irp"] = True
                self.lanes["qa"].append(rec)
                return
            tier, extra = self.tier_for(field, verdict, fd, refs)
            if inline:
                value = inline_value(value, refs)
            rec = self.base_record(pid, plant_name, anchor_uid)
            rec.update({
                "record_id": rid, "cluster": anchor_uid, "verdict": verdict,
                "fields": {field: additive_value(value, current) if additive
                           else value},
                "current": {field: current},
                "refs": {ev["ds_col"]: refs} if refs else {},
                "verifications": fd.get("verifications") or [],
                "tier": tier, "independent": bool(fd.get("independent")),
                "source_language": "en",
                "researcher_notes": join_notes(fd.get("note"), extra, unit_notes),
                "action": build_action(verdict, field, value, current, target,
                                       ev["ds_col"], len(refs),
                                       plant_level and n > 1, additive=additive,
                                       inline=inline)})
            if additive:
                rec["additive"] = True
            # a staged status carries its dated milestone entries (Baird 2026-11-02)
            # (a dated status step staged through Status Detail carries it too, 2026-11-06)
            if field in ("Status", "Status Detail") and fd.get("milestones"):
                rec["milestones"] = list(fd["milestones"])
        else:
            return
        if checks:
            rec["checks"] = checks
        if fd.get("irp"):
            rec["irp"] = True       # the value comes from a utility's resource plan
        if plant_level:
            rec["applies_to_all_units"] = True
            rec["sibling_unit_ids"] = list(siblings)
            rec["sibling_current"] = {u: (self.export.get(u) or {}).get(field, "")
                                      for u in siblings}
        self.lanes["updates"].extend(split_status_detail(rec))

    # -- per plant
    def plant(self, p):
        pid, plant_name = p["plant_id"], p.get("plant_name", "")
        shard = self.shards.get(pid)
        if shard is None:
            return
        shard_units = {u.get("gem_unit_id"): u for u in shard.get("units") or []}
        order = list(p["unit_ids"]) + [u for u in shard_units
                                       if u not in p["unit_ids"]]
        order = [u for u in order if u]
        missing = [u for u in order if u not in self.export]
        for u in missing:
            self.warnings.append(f"{pid}/{u}: unit not in the export; skipped")
        order = [u for u in order if u in self.export]
        plant_findings = dict(shard.get("plant_findings") or {})
        # the location step: Latitude, Longitude and Location accuracy are
        # one edit (docs/reference/location.md), wherever the shard put them
        location = {f: plant_findings.pop(f) for f in LOCATION_FIELDS
                    if f in plant_findings}
        place = {f: plant_findings.pop(f) for f in PLACE_FIELDS
                 if f in plant_findings}

        for uid in order:
            su = shard_units.get(uid)
            if su is None:
                self.warnings.append(f"{pid}/{uid}: unit not reported in shard")
                continue
            row = self.export[uid]
            findings = dict(su.get("findings") or {})
            # a plant-level finding keyed on a Data Source box is answered
            # unit by unit, since the units may hold different values
            for field, fd in list(plant_findings.items()):
                if is_data_source_column(field):
                    findings.setdefault(field, fd)
            reported = set()
            for field, fd in findings.items():
                fd = fd or {}
                field, fd, remapped = self.remap_finding(pid, uid, field, fd, row)
                if field is None:
                    continue
                ev = self.evaluate(field, fd, row)
                if is_blank(ev["value"]):
                    continue        # an empty finding is treated as not found
                if remapped:
                    # only ever a re-verification that merges the new link
                    if ev["new_urls"]:
                        self.stage(pid, plant_name, field, fd, uid, ev,
                                   self.unit_notes_once(uid, su.get("notes")))
                    else:
                        self.match_no_new_url += 1
                    continue
                reported.add(field)
                self.compare(pid, plant_name, uid, field, ev["value"], None,
                             fd, "unit")
                if field in LOCATION_FIELDS:
                    location.setdefault(field, fd)
                    continue
                if field in PLACE_FIELDS:
                    place.setdefault(field, fd)
                    continue
                notes = ""
                if ev["verdict"] != "match" or ev["new_urls"]:
                    notes = self.unit_notes_once(uid, su.get("notes"))
                self.stage(pid, plant_name, field, fd, uid, ev, notes)
            for field in su.get("not_found") or []:
                if field in reported:
                    continue
                reported.add(field)
                self.compare(pid, plant_name, uid, field, "", None, None, "unit")
            if self.mode == "blind":
                for field in RESEARCH_FIELDS:
                    if field in reported or field in plant_findings:
                        continue
                    if not is_blank(self.gem_value(pid, uid, field)):
                        self.compare(pid, plant_name, uid, field, "",
                                     "not_reported", None, "unit")

        for field, fd in plant_findings.items():
            fd = fd or {}
            if is_data_source_column(field):
                continue        # answered per unit above
            evs = {uid: self.evaluate(field, fd, self.export[uid]) for uid in order}
            if not evs:
                continue
            value = next(iter(evs.values()))["value"]
            for uid in order:
                self.compare(pid, plant_name, uid, field, value, None, fd, "plant")
            if is_blank(value):
                continue
            non_match = [u for u in order if evs[u]["verdict"] in ("fill", "change")]
            anchor = non_match[0] if non_match else order[0]
            ev = dict(evs[anchor])
            if non_match:
                ev["verdict"] = ("change" if any(evs[u]["verdict"] == "change"
                                                 for u in non_match) else "fill")
            else:
                new = []
                for u in order:
                    new += [x for x in evs[u]["new_urls"] if x not in new]
                ev["new_urls"] = new
            siblings = [u for u in order if u != anchor]
            self.stage(pid, plant_name, field, fd, anchor, ev, "", siblings)

        if (location or place) and order:
            self.stage_location(pid, plant_name, order, location,
                                shard.get("location") or {}, place)

        for section, lane in (("qa", "qa"), ("monitor", "monitor"),
                              ("newunits", "newunits"), ("entities", "entity")):
            for i, item in enumerate(shard.get(section) or []):
                lane, item = self.confirmed_or_lead(lane, item)
                self.lanes[lane].append(self.passthrough(pid, plant_name, lane,
                                                         item, i))

    def shard_units_of(self, pid):
        shard = self.shards.get(pid) or {}
        return {u.get("gem_unit_id"): u for u in shard.get("units") or []}

    def image_path(self, image):
        """The saved map render as a batch-relative path, or "" when absent."""
        if not ws(image):
            return ""
        p = Path(str(image).strip())
        if p.is_absolute():
            try:
                return str(p.relative_to(self.batch))
            except ValueError:
                return str(p)
        cand = self.batch / p
        if cand.exists():
            return str(p)
        alt = self.batch / "staging" / "maps" / p.name
        return f"staging/maps/{p.name}" if alt.exists() else str(p)

    def stage_location(self, pid, plant_name, order, findings, meta, place=None):
        """One plant-level record for Latitude, Longitude and Location accuracy
        (docs/reference/location.md). The point is staged when it fills a
        blank, moves more than LOCATION_MOVE_M, or makes the plant exact; a
        nearer point on a plant that stays approximate is only reported in the
        comparison. City, county and district findings (`place`) that differ
        from GEM go on the same record, so a person sees one Location card. A move on a plant the brief did not hand to the location
        step becomes a question, as the sweep rules promise."""
        anchor = order[0]
        siblings = [u for u in order if u != anchor]
        row = self.export.get(anchor) or {}
        fds = {f: dict(findings.get(f) or {}) for f in LOCATION_FIELDS}
        values = {f: ws(fds[f].get("value")) for f in LOCATION_FIELDS}
        # place edits: only values that differ from what GEM has now
        place_new = {}
        for f, fd in (place or {}).items():
            v = ws((fd or {}).get("value"))
            if v and v.lower() != ws(row.get(f, "")).lower():
                place_new[f] = v
                fds[f] = dict(fd)
        keys = LOCATION_FIELDS + tuple(place_new)
        for uid in order:
            for f in LOCATION_FIELDS:
                if f in findings:
                    self.compare(pid, plant_name, uid, f, values[f], None,
                                 fds[f], "plant")
        current = {f: row.get(f, "") for f in LOCATION_FIELDS}
        cur_lat, cur_lon = parse_coord(current["Latitude"]), parse_coord(current["Longitude"])
        cur_acc = ws(current["Location accuracy"]).lower()
        lat, lon = parse_coord(values["Latitude"]), parse_coord(values["Longitude"])
        acc = values["Location accuracy"].lower()
        point_kept = False
        if lat is None or lon is None:
            if (acc or place_new) and cur_lat is not None and cur_lon is not None:
                lat, lon = cur_lat, cur_lon      # only the accuracy or the place changes
                point_kept = not acc or acc == cur_acc
            else:
                self.warnings.append(f"{pid}: location finding without a full point; skipped")
                return
        if not valid_point(lat, lon):
            self.warnings.append(f"{pid}: {lat}, {lon} is not a valid point; skipped")
            return
        if acc not in ("exact", "approximate"):
            if acc:
                self.warnings.append(f"{pid}: Location accuracy {acc!r} read as approximate")
            acc = cur_acc if cur_acc in ("exact", "approximate") else "approximate"
        blank = cur_lat is None or cur_lon is None
        moved = None if blank else distance_m(cur_lat, cur_lon, lat, lon)
        if blank:
            verdict = "fill"
        elif moved > LOCATION_MOVE_M or (acc == "exact" and cur_acc != "exact"):
            verdict = "change"
        elif place_new:
            verdict = "change"       # the point stays; the place fields move with it
        else:
            # the point stays: when the Location Data Source box is empty or
            # lacks these links, stage them alone (a missing location source
            # is never optional, Baird 2026-10-21)
            have = ws(row.get("Location Data Source", ""))
            src = [u for f in LOCATION_FIELDS for u in (fds[f].get("refs") or [])
                   if ws(u) and ws(u) not in have]
            src = list(dict.fromkeys(src))
            if acc != "exact" or cur_acc != "exact" or not src:
                self.match_no_new_url += 1
                return
            pin = pin_link(lat, lon)
            # a map link is a source only for a built plant seen in imagery (Baird 2026-12-23)
            pin_ok = self.pin_ok(order, fds, meta)
            if not pin_ok:
                src = [u for u in src if not MAPS_URL.search(u)]
                if not src:
                    self.match_no_new_url += 1
                    return
            elif pin not in src and pin not in have:
                src.append(pin)
            ver = [v for f in LOCATION_FIELDS for v in (fds[f].get("verifications") or [])
                   if isinstance(v, dict) and v.get("url") in src]
            ver = [v for v in ver if pin_point(v.get("url", "")) is None]
            ver.append({"url": pin, "ok": True, "contains_value": True,
                        "name_found": False,
                        "note": "a Google Maps pin that opens on the staged point"})
            n = len(order)
            target = (f"all {n} units of {plant_name}" if n > 1
                      else unit_label(row.get("Unit name", ""), anchor))
            note = join_notes(*{ws(fds[f].get("note")): 1 for f in LOCATION_FIELDS
                                if ws(fds[f].get("note"))})
            rec = self.base_record(pid, plant_name, anchor)
            rec.update({
                "record_id": f"{pid}:plant:location-source", "cluster": anchor,
                "verdict": "match", "reverified": True,
                "fields": current, "current": current,
                "refs": {"Location Data Source": src},
                "verifications": ver,
                "tier": "high", "independent": False, "source_language": "en",
                "researcher_notes": note,
                "action": (f"Leave the point of {target} as it is. Add "
                           f"{link_phrase(len(src))} to the Location Data Source box"
                           f"{' on each unit' if n > 1 else ''}. Keep the links "
                           "already there."),
                "applies_to_all_units": True, "sibling_unit_ids": siblings,
                "sibling_current": {u: {f: (self.export.get(u) or {}).get(f, "")
                                        for f in LOCATION_FIELDS} for u in siblings}})
            ck = sorted({c for f in LOCATION_FIELDS
                         for c in self.checks_for(pid, anchor, f, siblings)})
            if ck:
                rec["checks"] = ck
            self.lanes["updates"].append(rec)
            return
        refs, verifications, seen = [], [], set()
        for f in keys:
            refs += [u for u in (fds[f].get("refs") or []) if ws(u) and u not in refs]
            for v in fds[f].get("verifications") or []:
                if isinstance(v, dict) and v.get("url") not in seen:
                    seen.add(v.get("url"))
                    verifications.append(v)
        pin = pin_link(lat, lon)
        # a map link is a source only for a built plant seen in imagery (Baird 2026-12-23)
        if not self.pin_ok(order, fds, meta):
            refs = [u for u in refs if not MAPS_URL.search(u)]
            verifications = [v for v in verifications if not MAPS_URL.search(str(v.get("url") or ""))]
        elif pin not in refs:
            refs.append(pin)
        # a pin link is the point itself, so it verifies by construction: it
        # opens on the staged coordinate (the verifier cannot read a map page)
        for u in refs:
            pt = pin_point(u)
            if pt and abs(pt[0] - lat) < 1e-4 and abs(pt[1] - lon) < 1e-4:
                verifications = [v for v in verifications if v.get("url") != u]
                verifications.append({"url": u, "ok": True, "contains_value": True,
                                      "name_found": False,
                                      "note": "a Google Maps pin that opens on the staged point"})
            elif pt:
                self.warnings.append(f"{pid}: pin link {u} does not open on the staged point")
        checks = set()
        for f in keys:
            checks |= set(self.checks_for(pid, anchor, f, siblings))
        checks = sorted(checks)
        tasked = 25 in checks
        # the three findings usually share one note; say it once, then the
        # unit's own notes (where the satellite look is usually described)
        seen, parts = set(), []
        for f in keys:
            n_ = ws(fds[f].get("note"))
            if n_ and n_ not in seen:
                seen.add(n_)
                parts.append(n_)
        unit_notes = ws((self.shard_units_of(pid).get(anchor) or {}).get("notes"))
        if unit_notes and unit_notes not in seen:
            parts.append(unit_notes)
        notes = join_notes(*parts, meta.get("review_note"))
        n = len(order)
        target = (f"all {n} units of {plant_name}" if n > 1
                  else unit_label(row.get("Unit name", ""), anchor))
        fields = {"Latitude": fmt5(lat), "Longitude": fmt5(lon), "Location accuracy": acc,
                  **place_new}
        current = {**current, **{f: row.get(f, "") for f in place_new}}
        if verdict == "change" and not tasked:
            rec = self.base_record(pid, plant_name, anchor)
            rec.update({
                "record_id": f"{pid}:plant:qa-location", "concern_type": "location",
                "question": (f"Should {plant_name}'s point move about {moved_words(moved)} "
                             f"to {fmt5(lat)}, {fmt5(lon)}?"),
                "finding": (f"The research places the plant at {fmt5(lat)}, {fmt5(lon)}, about "
                            f"{moved_words(moved)} from GEM's point "
                            f"{current.get('Latitude', '')}, {current.get('Longitude', '')}. "
                            "The notes say how the point was placed."),
                "recommendation": ("Move the point if the satellite pictures on this card "
                                   "agree with the notes. This plant was not in the location "
                                   "step, so the move is a question, not an edit."),
                "fields": {}, "refs": {"Location Data Source": refs},
                "proposed_value": fields, "current": current,
                "researcher_notes": join_notes(
                    f"The research places the plant at {fmt5(lat)}, {fmt5(lon)}, "
                    f"about {moved_words(moved)} from GEM's point.", notes),
                "applies_to_all_units": True, "sibling_unit_ids": siblings})
            if checks:
                rec["checks"] = checks
            self.lanes["qa"].append(rec)
            return
        best = max((str(fds[f].get("tier") or "").lower() for f in keys
                    if fds[f]), key=lambda t: TIER_RANK.get(t, -1), default="medium")
        tier, extra = self.tier_for("Latitude", verdict,
                                    {"tier": best if best in TIER_RANK else "medium",
                                     "verifications": verifications, "note": notes},
                                    refs)
        method = ws(meta.get("method")).lower()
        if method not in LOCATION_METHODS:
            if method:
                self.warnings.append(f"{pid}: location method {method!r} is not in the list")
            method = method or ("dataset" if refs[:-1] and all(
                host_of(u).endswith("eia.gov") for u in refs[:-1]) else "")
        if blank:
            now = "The boxes are empty now."
        else:
            now = (f"They now say {current['Latitude']}, {current['Longitude']} "
                   f"and {cur_acc or 'blank'}, about {moved_words(moved)} away.")
        action = (f"Set Latitude of {target} to {fields['Latitude']}, Longitude to "
                  f"{fields['Longitude']} and Location accuracy to {acc}. {now} Add "
                  f"{link_phrase(len(refs))} to the Location Data Source box"
                  f"{' on each unit' if n > 1 else ''}. Keep the links already there.")
        if place_new:
            action += " Also set " + ", ".join(
                f"{f} to {v}" for f, v in place_new.items()) + "."
        rec = self.base_record(pid, plant_name, anchor)
        rec.update({
            "record_id": f"{pid}:plant:location", "cluster": anchor, "verdict": verdict,
            "fields": fields, "current": current,
            "refs": {"Location Data Source": refs},
            "verifications": verifications, "tier": tier,
            "independent": any(bool(fds[f].get("independent")) for f in keys),
            "source_language": "en",
            "researcher_notes": join_notes(notes, extra), "action": action,
            "applies_to_all_units": True, "sibling_unit_ids": siblings,
            "sibling_current": {u: {f: (self.export.get(u) or {}).get(f, "")
                                    for f in keys} for u in siblings},
            "location_method": method,
            "location_route": ws(meta.get("location_route") or meta.get("route")),
            "location_moved_m": None if moved is None else int(round(moved)),
            "location_needs_review": bool(meta.get("needs_review"))})
        if point_kept:
            # only City or county changes; GEM's point and accuracy are carried as they are
            rec["location_point_kept"] = True
        if checks:
            rec["checks"] = checks
        if any(fds[f].get("irp") for f in keys):
            rec["irp"] = True
        if meta.get("control_points") or method == "map":
            rec["location_control_points"] = list(meta.get("control_points") or [])
            rec["location_fit_m"] = meta.get("fit_m")
            rec["location_image"] = self.image_path(meta.get("image"))
        self.lanes["updates"].append(rec)

    @staticmethod
    def confirmed_or_lead(lane, item):
        """A new-row lead (new unit or new plant) without proposed values and
        verified refs is a candidate, not an edit: it goes to monitor, marked
        lead_for with the lane it was headed for so the review page shows it
        among the proposed additions rather than the watch list."""
        if lane in ("newunits", "newplants") and not (
                isinstance(item.get("fields"), dict) and item["fields"]
                and isinstance(item.get("refs"), dict)
                and item.get("verifications")):
            item = dict(item)
            what = "New unit lead" if lane == "newunits" else "New plant lead"
            item["note"] = (f"{what}, not yet confirmed: "
                            + (item.get("note") or "")).strip()
            item["lead_for"] = lane
            item.setdefault("watch_case", "unverified")
            return "monitor", item
        return lane, item

    def statewide(self):
        """shards/_state.json: items from the scope-wide search for newly
        announced plants and gas-fired data centers, and from the IRP step.
        qa and monitor items may name an existing plant with gem_plant_id;
        otherwise gem_plant_id is blank and the record_id starts with
        us-<postal>:plant (a state) or <country-slug>:plant (a country).
        entities items (a new owner named by a scope-wide add) become entity records.
        newplants items are full new-plant records (record_id us-<postal>:new:
        <plant slug>); newunits items name their plant with gem_plant_id. A new
        row without values and verified refs becomes a watch item. meta.
        irp_summary (one sentence per utility) is kept for the Notes draft."""
        sp = self.batch / "shards" / "_state.json"
        if not sp.exists():
            return
        try:
            st = json.loads(sp.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as e:
            self.warnings.append(f"_state.json does not parse: {e}; skipped")
            return
        wide = f"{self.state} statewide" if self.state else f"{self.country} countrywide"
        for section, lane in (("qa", "qa"), ("monitor", "monitor")):
            for i, item in enumerate(st.get(section) or []):
                rec = self.passthrough(self.tag, item.get("plant_name") or wide,
                                       lane, dict(item), i)
                rec["gem_plant_id"] = item.get("gem_plant_id") or ""
                if lane == "qa":
                    # the plant's own question on the same concern wins; this one folds into it
                    kept = merge_plant_question(rec, self.lanes["qa"],
                                                list(self.shard_units_of(rec["gem_plant_id"])))
                    if kept is not None:
                        self.merged.append((rec["record_id"], kept["record_id"]))
                        continue
                self.lanes[lane].append(rec)
        for i, item in enumerate(st.get("newplants") or []):
            lane, item = self.confirmed_or_lead("newplants", dict(item))
            rec = self.passthrough(self.tag, item.get("plant_name") or wide, lane, item, i)
            rec["gem_plant_id"] = ""
            if lane == "newplants":
                miso_queue.apply(rec)       # queue number and provenance in Notes, the readable queue pages (Baird 2026-12-24)
            self.lanes[lane].append(rec)
        for i, item in enumerate(st.get("newunits") or []):
            pid = ws(item.get("gem_plant_id"))
            if not pid:
                self.warnings.append(f"_state.json newunits[{i}] names no gem_plant_id; "
                                     "kept as a watch item new to the tracker")
                lane, item = "monitor", dict(item)
                item["note"] = ("New unit lead without a GEM plant: "
                                + (item.get("note") or "")).strip()
                item["lead_for"] = "newunits"
                item.setdefault("watch_case", "duplicate_check")
                rec = self.passthrough(self.tag, item.get("plant_name") or wide, lane, item, i)
                rec["gem_plant_id"] = ""
            else:
                lane, item = self.confirmed_or_lead("newunits", dict(item))
                name = item.get("plant_name") or next(
                    (p.get("plant_name") for p in self.index["plants"] if p["plant_id"] == pid), pid)
                rec = self.passthrough(pid, name, lane, item, i)
            self.lanes[lane].append(rec)
        for i, item in enumerate(st.get("entities") or []):
            # a new owner named by a scope-wide add has no GEM plant yet, so it keys on the scope
            pid = ws(item.get("gem_plant_id")) or self.tag
            rec = self.passthrough(pid, item.get("plant_name") or wide, "entity", dict(item), i)
            rec["gem_plant_id"] = ws(item.get("gem_plant_id"))
            if entity_to_create(rec):
                self.lanes["entity"].append(rec)
        summary = (st.get("meta") or {}).get("irp_summary")
        if isinstance(summary, dict):
            self.irp_summary = {ws(k): ws(v) for k, v in summary.items() if ws(v)}
        elif isinstance(summary, list):
            self.irp_summary = {ws(x.get("utility")): ws(x.get("summary") or x.get("text"))
                                for x in summary if isinstance(x, dict) and ws(x.get("utility"))}

    def mark_irp(self):
        """Records sourced from a plan carry irp true: the flag the shard set, or a
        ref that is one of the plan links the IRP step listed."""
        if not self.irp_links:
            return
        for lane, recs in self.lanes.items():
            for r in recs:
                if r.get("irp"):
                    continue
                urls = []
                for v in (r.get("refs") or {}).values():
                    urls += v if isinstance(v, list) else [v]
                for u in r.get("units") or []:
                    for v in (u.get("refs") or {}).values():
                        urls += v if isinstance(v, list) else [v]
                if any(str(u).rstrip("/") in self.irp_links for u in urls):
                    r["irp"] = True

    def passthrough(self, pid, plant_name, lane, item, i):
        rec = dict(item)
        uid = rec.get("gem_unit_id", "") or ""
        row = self.export.get(uid) or {}
        rec.setdefault("gem_plant_id", pid)
        rec.setdefault("plant_name", plant_name)
        rec.setdefault("country", row.get("Country/Area") or self.country)
        if uid and row:
            rec.setdefault("unit_name", row.get("Unit name", ""))
        if lane in ("qa", "monitor"):
            if isinstance(rec.get("refs"), list):
                rec["refs"] = {"links": rec["refs"]} if rec["refs"] else {}
            rec.setdefault("fields", {})
            rec.setdefault("researcher_notes", rec.pop("note", ""))
        if lane == "qa":
            raw = ws(rec.get("concern_type")) or "other"
            slug = f"qa-{field_slug(raw)}-{i + 1}"       # ids stay on the raw text
            rec["record_id"] = f"{pid}:{uid or 'plant'}:{slug}"
            ct = raw if raw in CONCERN_VOCAB else normalize_concern_type(raw, rec)
            if ct != raw:
                rec["concern_type_raw"] = raw
            rec["concern_type"] = ct
            if ct in CONCERN_VOCAB and not rec.get("checks"):
                checks = self.checks_for(pid, uid or None, ct)
                if checks:
                    rec["checks"] = checks
        elif lane == "monitor":
            rec["record_id"] = f"{pid}:{uid or 'plant'}:monitor-{i + 1}"
            reason = ws(rec.get("monitor_reason")) or ws(rec.pop("item", ""))
            if not reason:
                # the note's whole first sentence, never clipped mid-word (Baird 2026-12-10)
                reason = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", ws(rec.get("researcher_notes")), 1)[0]
            rec.pop("item", None)
            rec["monitor_reason"] = reason
            rec.setdefault("recheck_by", "")
            if rec.get("monitor_kind") not in MONITOR_KINDS:
                rec.pop("monitor_kind", None)   # set in run(), once gem_plant_id is final
        elif lane == "newunits":
            rec["record_id"] = (f"{pid}:new:"
                                f"{field_slug(rec.get('unit_name', '')) or i + 1}")
        elif lane == "newplants":
            rec["record_id"] = (f"{pid}:new:"
                                f"{field_slug(rec.get('plant_name', '')) or i + 1}")
            rec.setdefault("researcher_notes", rec.pop("note", ""))
            rec.setdefault("units", [])
        else:
            rec.setdefault("entity_country", self.country)
            rec["record_id"] = (f"{pid}:entity:"
                                f"{field_slug(rec.get('entity_name', '')) or i + 1}")
        return rec

    def run(self):
        self.load()
        for p in self.index["plants"]:
            self.plant(p)
        self.statewide()
        self.mark_irp()
        self.lanes["updates"], self.milestone_moves = split_milestone_cards(self.lanes["updates"])
        for lane, recs in self.lanes.items():   # record_id unique per lane
            seen = Counter()
            for r in recs:
                seen[r["record_id"]] += 1
                if seen[r["record_id"]] > 1:
                    r["record_id"] += f"-{seen[r['record_id']]}"
        kept = []
        for r in self.lanes["monitor"]:
            r.setdefault("monitor_kind", "existing_plant" if ws(r.get("gem_plant_id"))
                         else "new_to_tracker")
            if r["record_id"] in self.removed_ids or (
                    r["monitor_kind"] == "new_to_tracker"
                    and name_key(r.get("plant_name")) in self.removed_names):
                self.dropped.append(f"{r['record_id']} ({r.get('plant_name', '')})")
                continue
            kept.append(r)
        self.lanes["monitor"] = kept

    # -- writing
    def scope(self):
        return {"country": self.country, "state": self.state, "postal": self.postal,
                "kind": self.where.get("kind", "state"), "slug": self.where.get("slug", ""),
                "quarter": self.quarter, "csv": str(self.csv_path)}

    def pin_ok(self, unit_ids, fds, meta=None):
        """May a Google Maps link stand as this plant's Location Data Source (geo.pin_is_source)?"""
        statuses = [(self.export.get(u) or {}).get("Status", "") for u in unit_ids or []]
        text = " ".join(str(fd.get(k) or "") for fd in (fds or {}).values() if isinstance(fd, dict)
                        for k in ("note", "location_route"))
        meta = meta if isinstance(meta, dict) else {}
        route = " ".join(str(meta.get(k) or "") for k in ("location_route", "route", "review_note"))
        return pin_is_source(statuses, text + " " + route, meta.get("location_method") or meta.get("method"))

    def write_staging(self, generated):
        staging = self.batch / "staging"
        staging.mkdir(parents=True, exist_ok=True)
        for lane in LANE_FILES:
            recs = self.lanes[lane]
            if lane not in ALWAYS_WRITTEN and not recs:
                continue
            counts = {"records": len(recs)}
            if lane == "updates":
                counts.update({
                    "fill": sum(r.get("verdict") == "fill" for r in recs),
                    "change": sum(r.get("verdict") == "change" for r in recs),
                    "reverified": sum(bool(r.get("reverified")) for r in recs),
                    "match_no_new_url": self.match_no_new_url,
                    "status_downgraded": self.downgraded,
                    "tier_promoted": self.promoted,
                    "box_findings_rekeyed": self.misplaced_remapped,
                    "box_findings_dropped": self.misplaced_dropped})
            env = {"meta": {"lane": lane, "scope": self.scope(),
                            "generated": generated, "mode": self.mode,
                            "counts": counts},
                   "records": recs}
            (staging / f"staged_{lane}.json").write_text(
                json.dumps(env, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8")
        # the IRP step's one sentence per utility, for the Notes draft the build writes
        irp = self.index.get("irp") or {}
        if self.irp_summary or irp:
            (staging / "irp_summary.json").write_text(json.dumps({
                "scope": self.scope(), "generated": generated,
                "irp_file": irp.get("file"), "read": irp.get("read"),
                "skipped": bool(irp.get("skipped")),
                "utilities": self.irp_summary}, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8")

    def write_comparison(self, generated):
        out = {"meta": {"scope": self.scope(), "generated": generated,
                        "mode": self.mode,
                        "counts": {v: self.verdicts.get(v, 0) for v in VERDICTS}},
               "plants": self.comparison}
        (self.batch / "staging" / "comparison.json").write_text(
            json.dumps(out, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")

    def write_memo(self, path: Path, stamp: str):
        def cell(v):
            s = ws(v)
            return s.replace("|", "\\|") if s else "(blank)"

        L = [f"# Calibration memo: {self.where.get('name') or self.country}, blind run", "",
             f"Stamp {stamp}. Built by assemble_state.py from "
             f"{len(self.shards)} plant reports out of "
             f"{len(self.index['plants'])} plants in the brief index.", "",
             "This memo compares what the research found for each plant with "
             "what the GEM database already says. The research was done "
             "blind. The researcher saw only each plant's name, location and "
             "IDs, not the GEM values. Each table row is one field of one "
             "unit.", "",
             "Rows where the two sides agree are already marked match. Every "
             "other row has a question mark in the Verdict column. Score it by "
             "reading the source, then write one of these: match, GEM wrong, "
             "research wrong, both defensible, unresolvable. A row scored GEM "
             "wrong is a real error in the database. It should go into the "
             "update deliverable from this same run. Fields that are blank on "
             "both sides are counted in the totals but not listed.", "",
             "## Totals", "", "| Verdict | What it means | Count |",
             "|---|---|---|"]
        for v in VERDICTS:
            L.append(f"| {v} | {VERDICT_MEANING[v]} | {self.verdicts.get(v, 0)} |")
        L.append(f"| total | | {sum(self.verdicts.values())} |")

        resolved = defaultdict(Counter)
        for pid, plant in self.comparison.items():
            L += ["", f"## {plant['plant_name']} ({pid})", "",
                  "| Unit | Field | GEM value | Research value | "
                  "Source that resolved it | Verdict |",
                  "|---|---|---|---|---|---|"]
            for uid, unit in plant["units"].items():
                label = f"{unit['unit_name']} ({uid})"
                for field, c in unit["fields"].items():
                    if c["verdict"] == "both_blank":
                        continue
                    src = host_of(c["refs"][0]) if c["refs"] else ""
                    if src and c["verdict"] not in ("research_blank",
                                                    "not_reported"):
                        resolved[field][src] += 1
                    mark = "match" if c["verdict"] == "match" else "?"
                    L.append(f"| {cell(label)} | {cell(field)} | "
                             f"{cell(c['gem'])} | {cell(c['research'])} | "
                             f"{src or '(none)'} | {mark} |")

        L += ["", "## What resolved what", "",
              "How many unit fields each website settled, by field. A "
              "plant-wide finding counts once for each unit.", ""]
        if resolved:
            L += ["| Field | Website | Unit fields |", "|---|---|---|"]
            for field in sorted(resolved):
                for h, n in resolved[field].most_common():
                    L.append(f"| {field} | {h} | {n} |")
        else:
            L.append("No finding carried a link.")

        L += ["", "## Run facts per plant", "",
              "The plant reports record only when they finished, not when "
              "they started, so time per plant is not shown.", "",
              "| Plant | Model | Finished | Links tried | Links that checked out |",
              "|---|---|---|---|---|"]
        for pid, shard in self.shards.items():
            m = shard.get("meta") or {}
            L.append(f"| {cell(m.get('plant_name') or pid)} | {cell(m.get('model'))} | "
                     f"{cell(m.get('generated'))} | {cell(m.get('urls_attempted'))} | "
                     f"{cell(m.get('urls_verified'))} |")

        L += ["", "## Not found", ""]
        any_nf = False
        for pid, shard in self.shards.items():
            for su in shard.get("units") or []:
                nf = su.get("not_found") or []
                if not nf:
                    continue
                any_nf = True
                uid = su.get("gem_unit_id", "")
                name = (self.export.get(uid) or {}).get("Unit name", "") \
                    or su.get("unit_name", "")
                L.append(f"- **{shard.get('meta', {}).get('plant_name', pid)}, "
                         f"unit {name} ({uid})**: {', '.join(nf)}.")
                if not is_blank(su.get("notes")):
                    L.append(f"  {ws(su['notes'])}")
        if not any_nf:
            L.append("Every unit reported a value for every field it covered.")

        L += ["", "## GEM errors to carry into the update deliverable", "",
              "Fill this in after scoring. List each row scored GEM wrong, "
              "with the unit ID, the field and the source.", ""]
        path.write_text("\n".join(L), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--batch", required=True,
                    help="batches/us-<st> or batches/<country-slug> directory")
    ap.add_argument("--csv", default=None,
                    help="fresh scoped export (default: _index.json csv, "
                         "else scripts/gem_export_gogpt_scoped.csv)")
    ap.add_argument("--stamp", default=None,
                    help="memo stamp YYYYMMDD_HHMM_ET (default: now, New York)")
    ap.add_argument("--quarter", default="q4-2026")
    args = ap.parse_args()

    batch = Path(args.batch).resolve()
    if not batch.is_dir():
        sys.exit(f"ERROR: batch dir not found: {batch}")
    index = load_index(batch)
    csv_path = resolve_csv(args.csv, index)
    a = Assembler(batch, csv_path, args.quarter)

    stamp = args.stamp or now_et().strftime("%Y%m%d_%H%M_ET")
    if not stamp.endswith("_ET"):
        stamp += "_ET"
    memo = batch / f"calibration_{stamp}.md"
    if a.mode == "blind" and memo.exists():
        sys.exit(f"ERROR: {memo.name} already exists. The memo is never "
                 "overwritten; rerun in a minute or pass a new --stamp.")

    a.run()
    generated = now_et().isoformat(timespec="seconds")
    a.write_staging(generated)
    if a.mode == "blind":
        a.write_comparison(generated)
        a.write_memo(memo, stamp)

    for w in a.warnings:
        print(f"  WARNING: {w}")
    print(f"assembled {len(a.shards)} of {len(a.index['plants'])} plants "
          f"({a.mode} mode, {a.where.get('name') or a.country})")
    print("  verdicts (unit x field): " + ", ".join(
        f"{v}={a.verdicts.get(v, 0)}" for v in VERDICTS))
    print(f"  match with no new link (no record): {a.match_no_new_url}")
    print(f"  status changes lowered from high to medium: {a.downgraded}")
    print(f"  one fully validated source raised from medium to high: {a.promoted}")
    if a.misplaced_remapped or a.misplaced_dropped:
        print(f"  findings keyed on a Data Source box: {a.misplaced_remapped} rekeyed to the "
              f"value column as re-verifications, {a.misplaced_dropped} dropped")
    print("  records: " + ", ".join(f"{lane}={len(r)}"
                                    for lane, r in a.lanes.items()))
    n_checks = sum(1 for lane in ("updates", "qa") for r in a.lanes[lane] if r.get("checks"))
    renamed = sum(1 for r in a.lanes["qa"] if r.get("concern_type_raw"))
    print(f"  records carrying checklist rows: {n_checks}; "
          f"question types mapped onto the vocabulary: {renamed}")
    kinds = Counter(r.get("monitor_kind") for r in a.lanes["monitor"])
    print("  watch list: " + ", ".join(f"{k}={v}" for k, v in sorted(kinds.items()))
          + (f"; dropped as removed by a reviewer: {len(a.dropped)}" if a.dropped else ""))
    for d in a.dropped:
        print(f"    dropped {d}")
    if a.merged:
        print(f"  statewide questions folded into the plant's own question: {len(a.merged)}")
        for gone, kept in a.merged:
            print(f"    {gone} into {kept}")
    print(f"  wrote {batch / 'staging'}/staged_<lane>.json")
    if a.mode == "blind":
        print(f"  wrote {batch / 'staging' / 'comparison.json'}")
        print(f"  wrote {memo}")
    print(f"next: python state_gate.py --batch {args.batch}")


if __name__ == "__main__":
    main()
