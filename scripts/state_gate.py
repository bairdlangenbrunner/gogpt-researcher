#!/usr/bin/env python3
"""
Gate a US state batch before the deliverable is built. Read-only: it reports,
it never edits a shard or a staged file.

Contract: the Gate table in notes/us_state_agent_plan.md. Run after
assemble_state.py; it must print GATE CLEAN (exit 0) before
build_review_package.py.

    python state_gate.py --batch ../batches/us-md [--csv ...] \
        [--entity-check] [--entity-csv gem_export_gogpt.csv] [--no-qc] [--json]

Hard gates (any failure exits 1)
  coverage    every plant in briefs/_index.json has shards/<L...>.json that
              parses, has meta.done true, and reports every unit ID the index
              lists for it (a unit missing from the shard is silent loss)
  banned      no gem.wiki, globalenergymonitor.org or abarrelfull anywhere in
              any record's refs or verifications, any lane, case-insensitive.
              GEM-derived republishers cannot be detected mechanically; the
              reviewer still owns that check.
  verified    updates / newunits / newplants: every URL in refs has a
              verification with ok true. contains_value false is accepted only
              when researcher_notes is non-empty (the researcher explained the
              inference). Spreadsheet citations (URL ending .xlsx / .xls / .zip,
              or host eia.gov: EIA-860M, 860 and 923 files the verifier cannot
              text-match) are accepted when ok is true and researcher_notes is
              non-empty (the note quotes the matching row); they are listed on
              an informational line "spreadsheet citations confirmed by hand".
  orphans     every fields column has >=1 URL under its Data Source column
              (build_review_package.ref_col_for), and every refs key pairs with
              a fields column. Exempt: a delete record only. An inferred status
              needs its Status Data Source like any value: the Latest Activity
              source, with the milestone year equal to the Latest Activity date
              plus 2 (shelved) or 4 (cancelled) years (manual M621, M637; the
              year itself is not checked mechanically, see the TODO in
              gate_orphans). Status Detail is its own source column: its
              links sit under "Status Detail" and each must appear in the
              text of the value (Baird 2026-10-08).
  fresh       every current[header] (and sibling_current[unit]) equals the
              export's cell for that unit, whitespace-normalized; a mismatch
              means the export changed after the shards were built
  headers     every fields key is an export header and not a read-only column
              (schema_constants.READ_ONLY_COLUMNS)
  cell-prose  a value holds a value: no "http", at most 120 characters, no
              sentence break (a lowercase word, a period, a space, a capital).
              Exempt columns: Status Detail, Latest Activity, Notes, Captive*,
              Equipment Manufacturer/Model.
  latest-activity
              a Latest Activity edit is only for a unit that is in development,
              shelved, or carries an inferred status (the export's Status, or
              the Status in the same batch), and its date is at least a year
              before today. A newer date means the project is moving and the
              field is not needed (docs/reference/lifecycle_rules.md).
  additive    Status Detail and Notes are running logs, newest entry first
              (Baird 2026-10-07): a staged value must end with the text the
              box already holds (whitespace-normalized), on this unit and on
              every sibling unit of a plant-wide edit, and a delete record may
              never name either column. assemble_state.py composes the value
              with build_review_package.additive_value.
  location    the location step (docs/reference/location.md): a record that
              stages Latitude, Longitude or Location accuracy with a
              location_method stages all three together, applies to every
              unit of the plant, holds a valid point, names a method from the
              list (schema_constants.LOCATION_METHODS: address, site_reference,
              dataset, map, imagery, published), sits inside its US state's
              bounding box (geo.US_STATE_BBOX; a country scope has no offline
              box, so the review card's satellite panel is the check), writes
              an exact point with at least three decimals, and for a map
              method carries at least two control points, a fit error under
              150 m and an existing render file. An exact point rests on one
              of the manual's five routes (coordinates or a map published by a
              government body, owner or operator; coordinates in a permit or
              similar document; a map on the owner's or operator's site;
              Wikimapia or OpenStreetMap; Google Maps naming the project) or
              on the satellite look or a named parcel: method `published` or
              `imagery`, or `dataset` or `site_reference` with a
              `location_route` that names the publisher; an address or map
              method needs a note that says it was seen in imagery or placed
              on a named parcel. Place fields (City, Local area, Major area,
              Subnational) on an exact plant are allowed. Older per-field
              coordinate records (one column each, no method) only need to
              cover all three columns between them for the plant.
  validation  every item of the database's validation report has an answer
              (checklist row 7; the user's standing rule, 2026-10-16): each
              brief task carrying check 7, and each fix or person item in the
              current work/validation_<tag>.json, needs a record in any lane
              for that unit (or a sibling) carrying check 7, or for a
              whole-plant item a record on that plant. There is no optional
              exemption (Baird 2026-11-06): coal and bioenergy units are never in the
              report's fix list, but every gas or oil unit's item, at a coal
              plant or a coal conversion too, is cleared by an EDIT (an
              updates, newunits or newplants record, or one already applied)
              carrying check 7. A qa record alone answers it only when its
              text says what was searched and not found. The
              validation file must exist and be under a day old (rerun
              validation_report.py; --allow-stale-validation downgrades the age
              check), so an item that appeared after the briefs were built is
              still caught. Update mode only.
  access      every source_log entry an agent gave up on (outcome blocked or
              dead) was retried by `access_audit.py <batch> --retry`, which
              writes <batch>/access_retry.json, and still fails; one that
              loads now must be read and used. No source_log note, whatever
              its outcome, may give a search form, a script, a session or
              paging as the reason a page was not read: those never stop a
              person (Baird 2026-10-19, after the Iowa air permit pages were
              skipped as "a search form that needs a script").
  statewide-coverage
              every statewide source in scopes/<tag>/coverage.json (a state
              batch must have that list) has an entry in
              <batch>/coverage.json: status "searched" with `how` (script
              name or pages read) and `found` (what turned up, or that nothing
              did), or status "blocked" with an `access` note that records the
              fetch.py and Wayback tries. "not searched", "skipped", an empty
              entry, a missing id, or a form, script or paging given as the
              reason all fail. (Named statewide-coverage because the first
              gate above already uses the name coverage.) Runs for a US
              state and for a country alike (Baird 2026-10-30). A searched
              entry also carries proof of the reading: `read`, a list of the
              addresses or harvest files actually opened, and `date`
              (YYYY-MM-DD). Hard for batches assembled from 2026-11-04 on
              (--strict-proof for older ones).
  access-proof
              before the sweep, access_check.py --scope <tag> opened every
              source in scopes/<tag>/coverage.json through fetch.py's whole
              ladder, read one real document from each when the list names
              one, checked the body is the promised kind (PDF bytes, a CSV
              header, table rows, JSON, a phrase on the page) and wrote
              <batch>/access_proof.json. The gate fails when the file is
              missing or older than seven days, a listed id has no record,
              or a record is not ok and the list has no `human_wall`
              sentence saying what a person must do to open it (a sign-in,
              a records request). Human walls are listed as info. Baird
              2026-11-03: "I want to be ASSURED that you're able to access
              any documents and websites that are helpful or relevant."
  access-ledger
              scopes/<tag>/access_ledger.json, written by access_ledger.py from the proof, retry,
              fetch failure, download and hand-recorded attempt files, lists every source of
              scopes/<tag>/coverage.json in one of its sections (opened, opened only in part,
              could not open). The gate fails when the ledger is missing, is more than a day
              older than the newest staging file, omits a listed source, or has a could-not-open
              row without every route that applies (fetch ladder, render, host variants, the
              site's own data call, Wayback, archive.today, another copy; plus a harvester for a
              portal). Hard for batches assembled from 2026-12-10 on (--strict-access-ledger for
              older ones), advisory before.
  permit-system
              scopes/<tag>/coverage.json names the scope's complete permit
              record system: an entry with `role` "permit_record" whose
              `what` names the harvester that reads it or says it is
              searched by name for every GEM plant and every lead. A public
              notice feed (`role` "permit_notices") lists only the permits
              that went to notice; a small construction permit, such as a
              data center's engine fleet, never does. Illinois ran its first
              batches on the notice feed alone and the CyrusOne Bilter Road
              permit was missed (Baird 2026-10-30). A `gap` sentence records
              what the system does not expose online and what covers it.
              The list also names the city and county planning and zoning
              records (`role` "local_records"), opened for every lead and
              every in-development plant (Baird 2026-11-03).
              Checked on every batch of the scope, narrow ones included.
  local-records
              a watch item for a project GEM lacks, held as no_generation,
              unverified or under_threshold, names the city
              or county planning, zoning or council record that was read,
              and so does a data center closed no_generators, nothing_found
              or not_data_center. Project Fighting Pike in Williston was
              watched as "no generation named" while the city staff report
              listed 25 diesel backup generators per building. Hard for
              batches assembled from 2026-11-04 on (--strict-local-records
              for older ones).
  data-centers
              every site in scopes/<tag>/work/permits/_data_centers.json (written by
              data_center_fleets.py) with verdict at_threshold,
              unknown_capacity or in_gem has an entry under `data_centers` in
              <batch>/coverage.json, keyed by site_id, with a valid decision:
              add (names a record_id that exists in the newplants or newunits
              lane), already_in_gem or update (names a plant_id or a
              record_id), below_threshold or no_generators (never for an
              at_threshold or unknown_capacity site). A missing file is a
              warning, not a failure (backup engine fleets are plants at the
              summed nameplate threshold, Baird 2026-10-27).
  chase       no staged record, in any lane, may say a thing was noticed in
              passing, not researched, not checked, outside this pass or left
              for later (researcher_notes, action, note, recommendation,
              monitor_reason, question, review_note, and the `how` and `found`
              text of coverage.json). "backup only", "emergency generators
              only" and the like are flagged unless a summed MW figure sits in
              the same note. If it is worth writing down it is worth
              chasing: research it, then stage it, or say plainly what was
              searched and not found. The batch's audit memos
              (audit/*.md) are read the same way, plus the memo give-ups
              ("a person could request these", "no public copy", "not used
              as a source", "was not read"): the Illinois permit memo of
              2026-10-21 said that of construction permits that sat on the
              agency's own document system. A line that reports what an
              earlier run left undone, or states the scope, is not flagged.
  ids_followup
              every EIA plant that match_ids.py lists as missing from GEM
              (50 MW or more; the "leads" in work/ids_us-<st>.json, copied into
              briefs/_index.json as ids_followup by build_state_brief.py --ids)
              needs an answer: a staged record that names its EIA plant ID or
              plant name, or an `ids_followup` entry in coverage.json with
              decision add, below_threshold, out_of_scope or already_in_gem
              and evidence text. Update mode, US states only.
  external_followup
              every lead from a comparison with another database
              (external_compare.py; copied into briefs/_index.json as
              external_followup by build_state_brief.py --external) needs an
              answer: a staged record naming its record ID or plant name (for
              units missing at a GEM plant, a newunits record on that plant), or
              an `external_followup` entry in coverage.json keyed by the lead ID
              with decision add, already_in_gem (with gem_plant_id),
              below_threshold, out_of_scope or not_found and evidence text.
              Skipped when the briefs were built without --external.
  dedup      every new plant has a current entry in <batch>/dedup.json,
              written by dedup_check.py (Discovery SOP §5): the unfiltered
              export searched by name and by county or distance, gem.wiki
              searched by name, the batch's other records compared. An entry
              is stale when the plant's name, county, state or point changed
              after the check, and a gem.wiki search that did not load needs
              a rerun. A plant with any hit needs an entry under `dedup` in
              coverage.json, keyed by record_id, with decision
              not_a_duplicate and evidence text; decision duplicate fails
              (move the finding to the existing plant). Illinois 2026-10-30.
  queues      every gas, oil or fuel-not-shown interconnection request of the
              state in <batch>/harvest/queues.json (pull_queues.py, under a
              week old) that is not withdrawn, is 50 MW or more or of unknown
              size, and is not an in-service request matched to a GEM plant,
              has an entry under `queues` in coverage.json keyed "<source>
              <queue id>" ("PJM C01-2036"): add (a newplants or newunits
              record_id), watch (a monitor record_id), already_in_gem or
              update (a plant_id or record_id), or withdrawn,
              below_threshold, not_gas_or_oil, other_state, out_of_scope,
              fuel_not_published (fuel not shown only) with `evidence` text.
              Every market in scopes/<tag>/queues.json must be in the file,
              reached and not short of its row floor; a market with no reader
              (ERCOT, CAISO, NYISO, ISO-NE) is answered under "market <name>"
              with decision read_by_hand. US state batches only; narrow
              batches skip it (Baird 2026-10-30).
  build       build_review_package.validate() on the lane files: the errors
              that would stop the build anyway (qa records with fields, etc.)
  qc_checks   qc_checks.py --staged on each lane file present must exit 0
              (skipped with --no-qc)

  add-basics  every new unit (a newplants unit or a newunits record) stages
              Turbine/Engine Technology from the web form's dropdown (combined
              cycle, gas turbine, steam turbine, ICCC, ISCC, AFC, internal
              combustion, unknown) and a milestone entry for its status with a
              year, a month, quarter or half, and a source that loaded (Baird
              2026-11-07, after Paducah American Energy Hub went in with
              neither)

Advisory gates (reported, never fail the run)
  milestones    every staged Status carries a milestone entry for that status:
                a four-digit year, a month, quarter or half (blank only with a
                period_note), and a source that loaded (Baird 2026-11-02;
                schema_constants.MILESTONE_PERIODS). To become hard once the
                sweep prompt writes milestones.
  grid-register-only  a new plant not yet built whose every source, apart
                from a map link, is the GB transmission entry capacity register
                (NESO). A register row shows a grid agreement, not a project;
                in the UK it is a watch item until another document names the
                project (Dan O'Beirne 2026-12-23, after Nursling, Protos, Didcot
                and Severn Road; UK scope note). Only GB register addresses
                match, so no other scope is affected.
  lead-only     a cited link in updates, newunits or newplants on a lead site
                (build_review_package.LEAD_ONLY: cleanview.co,
                interconnection.fyi, gridstatus.io, GridInfo, Wikipedia, the
                Global Energy Observatory, the WRI power plant database). The
                value stays yellow; cite the primary document when one exists
                (Baird 2026-10-23, softened from a hard gate; gem.wiki and
                globalenergymonitor.org stay banned under `banned`).
  false-high    tier high on a Status change (current Status non-blank and
                different) with fewer than two distinct hosts among verified
                Status links
  independence  independent true with fewer than two verified links
  owner-check   an owner or operator named by a staged record that is not in
                the batch's owner_check.json, or a file over a day old: run
                scripts/owner_check.py, which pulls GEM's whole entity list
                fresh (Baird 2026-12-28)
  entities      with --entity-check: every proposed Owner(s) / Operator(s)
                name not already in the unit's current cell (share brackets
                stripped) is looked up with entity_lookup.lookup_local over the
                unfiltered export; not-found names are listed. Skipped cleanly
                without the flag or when the lookup cannot run.
  notes         researcher_notes or action containing repo jargon (lane,
                shard, tier, staged, ref, orphan, url_verifier, blue, green,
                yellow and the like) or an em dash, en dash or arrow;
                rewrite per docs/reference/notes_style.md; a location record's
                researcher_notes that names a source must also give its URL;
                any person-facing text (or proposed_add.source_if_accepted)
                that names a file on the researcher's computer (work/,
                batches/, /Users/, a saved .xlsx or .csv) instead of a web
                address or steps anyone can follow
  concern-types a qa record whose concern_type is outside the vocabulary
                (a staged column name or one of review_app/checklist.py
                CONCERN_KINDS); assemble_state.py maps shard text onto it, so
                an offender here is text the mapping did not recognize
  batteries     a record about a battery or other storage (Baird 2026-12-09): a
                qa record whose question names one, a new plant or unit
                whose name, fuel or technology is one, or a watch item
                whose name or reason is about one and names no turbine,
                engine or other combustion generator. GOGPT does not track
                storage, so none of these is staged, not even a question
                that recommends leaving the battery out
  monitor-fields
                a monitor record with no monitor_reason, no recheck_by, a
                recheck_by not of the form YYYY-MM, or a monitor_kind outside
                new_to_tracker / existing_plant
  watch-case    a watch item for a project GEM lacks (monitor_kind
                new_to_tracker, or a lead) names no watch_case from
                schema_constants.WATCH_CASES, or its own values contradict
                the case: under_threshold with a capacity_mw at the scope's
                threshold, unverified with a passing verification
                that states the value. A watch item that says backup,
                emergency or standby generators at a data center with no
                summed MW figure is flagged too: that fleet is an add or a
                below-threshold record, never a watch item (Baird
                2026-10-27). A project that fits no case is an add (Baird
                2026-10-23).
  location-notes
                an exact point whose record names no `location_route`, and a
                move of more than 500 m on a Location record (a flag for the
                reviewer, never a block; Baird 2026-10-27).

Output: one line per gate, `GATE <name> HARD|ADVISORY PASS|FAIL (n)`, then
up to 25 offenders (record_id and reason). Last line: `GATE CLEAN` or
`GATE FAILED: <names>`. --json prints the same result as JSON (exit code
unchanged).
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from review_app.checklist import CONCERN_VOCAB, MONITOR_KINDS  # noqa: E402
from assemble_state import (  # noqa: E402
    host_of, is_blank, load_export, load_index, norm_entities, norm_status,
    resolve_csv, ws)
from schema_constants import LOCATION_METHODS, MILESTONE_PERIODS, STATUSES_IN_DEVELOPMENT  # noqa: E402
from build_review_package import (  # noqa: E402
    URL_RE, additive_errors, capacity_pointer_text, is_lead_only, load_lanes, ref_col_for, validate)
from schema_constants import (  # noqa: E402
    ADDITIVE_TEXT_COLUMNS, CAPACITY_THRESHOLD_EU_UK_MW, CAPACITY_THRESHOLD_MW,
    EU_UK_COUNTRIES, EVIDENCE_KEY, IDENTITY_COLUMNS, INLINE_SOURCE_COLUMNS,
    READ_ONLY_COLUMNS, SOURCELESS_TEXT_COLUMNS, HELD_QUEUE_CASE, WATCH_CASES, is_data_source_column)
from paths import EXPORT_MAX_AGE_HOURS, gem_export_csv, scope_coverage, scope_permits, work_dir  # noqa: E402
from geo import decimals, in_state_box, valid_point  # noqa: E402
import owner_check  # noqa: E402
from dedup_check import DEDUP_FILE, fingerprint  # noqa: E402
from paths import scope_base, scope_dir  # noqa: E402
from access_audit import EXCUSE, OUTCOMES, RETRY_FILE, gave_up_outcome, unknown_outcome  # noqa: E402

SCRIPTS = Path(__file__).resolve().parent
BANNED = ("gem.wiki", "globalenergymonitor.org", "abarrelfull")
VALUE_LANES = ("updates", "newunits", "newplants")
PROSE_OK = {"Status Detail", "Latest Activity", "Notes",
            "Equipment Manufacturer/Model"}
SENTENCE_RE = re.compile(r"(?<![A-Za-z])([a-z]{2,})[.!?]\s+[A-Z]")
ABBREVS = {"inc", "corp", "ltd", "co", "jr", "sr", "st", "mt", "no", "bros"}
JARGON_RE = re.compile(r"\b(lane|shard|tier|staged|stage|ref|refs|orphan|"
                       r"qa record|url_verifier|colmap|merge-never-replace|"
                       r"blue|green|yellow)\b", re.I)
DASH_RE = re.compile(r" — | – |->|→")
SPREADSHEET_EXT = (".xlsx", ".xls", ".zip")
CAP = 25

# Person-facing text a researcher writes on a record.
PROSE_KEYS = ("researcher_notes", "action", "note", "recommendation", "monitor_reason",
              "question", "finding", "review_note")
# A recommendation that hands the decision back instead of giving one (docs/reference/notes_style.md, Questions).
DECIDE_RE = re.compile(r"\b(?:reviewer|PM|someone|team) (?:should|must|will have to|needs? to|can) (?:decide|judge|check|confirm|look|verify)\b"
                       r"|\b(?:should|needs? to|must) be (?:checked|confirmed|verified|decided|reviewed)\b"
                       r"|\b(?:up to|left to|for) the (?:reviewer|PM)\b", re.I)
QUESTION_GENERATED = "2026-10-28"   # batches assembled from this date on must carry question and finding
# A note that says the thing was seen and left alone. Each pattern is a reason a
# reviewer cannot use: the agent should have researched it before writing it down.
CHASE_RE = re.compile("|".join([
    r"\bin passing\b", r"\bpassing (?:observation|note|remark|mention)s?\b",
    r"\b(?:did not|didn't|have not|haven't|was not|were not|wasn't|not been|never been)"
    r"\s+(?:been\s+)?(?:researched|research|checked|check|chased|investigated|investigate|"
    r"followed up|follow up|looked into|look into|pursued|pursue)\b",
    r"\bI (?:did not|didn't|have not|haven't) (?:confirm|verify)\b",
    r"\bnot (?:yet )?(?:researched|checked|chased|investigated|followed up)\b",
    r"\b(?:outside|beyond) (?:of )?(?:the |this |my )?(?:scope|tasks?|brief|pass|check|request)\b",
    r"\bout of scope\b",
    r"\bnot (?:a |part of (?:the |this )?)(?:task|check|brief|pass|request|assignment)\b",
    r"\bwas not (?:a )?task for\b",
    r"\bnot asked (?:for|about)\b",
    r"\b(?:for|until) (?:a )?later\b", r"\blater pass\b", r"\bsecond look\b",
    r"\bworth (?:a )?(?:closer|further|second) (?:look|check|research)\b",
    r"\b(?:needs?|requires?|deserves?) (?:a )?(?:further|more|closer) (?:research|checking|work|review|look)\b",
    r"\bshould be (?:checked|researched|looked at|followed up|investigated)\b",
    r"^\s*(?:left unchanged|no change|unchanged|noted|see above)\.?\s*$",
]), re.I)
DECISIONS = ("add", "below_threshold", "out_of_scope", "already_in_gem")


def rid_of(rec, lane, i):
    return rec.get("record_id") or f"{lane}[{i}]:{rec.get('gem_unit_id', '')}"


def iter_records(lanes, names=None):
    """Yield (lane, record_id, record) including newplants' unit sub-records."""
    for lane, recs in lanes.items():
        if names and lane not in names:
            continue
        for i, rec in enumerate(recs):
            rid = rid_of(rec, lane, i)
            yield lane, rid, rec
            for j, u in enumerate(rec.get("units") or []):
                yield lane, f"{rid}/unit[{j}]", u


def ref_urls(rec):
    refs = rec.get("refs") or {}
    if isinstance(refs, list):
        return [u for u in refs if ws(u)]
    return [u for us in refs.values() for u in (us or []) if ws(u)]


def is_spreadsheet(url):
    path = url.split("?", 1)[0].split("#", 1)[0].lower()
    return path.endswith(SPREADSHEET_EXT) or host_of(url).endswith("eia.gov")


def ok_urls(rec):
    return {v.get("url") for v in rec.get("verifications") or [] if v.get("ok")}


# ------------------------------------------------------------------ gates ---

def gate_coverage(batch, index):
    out = []
    for p in index["plants"]:
        pid = p["plant_id"]
        sp = batch / "shards" / f"{pid}.json"
        if not sp.exists():
            out.append((pid, "no shard file"))
            continue
        try:
            shard = json.loads(sp.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as e:
            out.append((pid, f"shard does not parse: {e}"))
            continue
        if (shard.get("meta") or {}).get("done") is not True:
            out.append((pid, "shard not marked done"))
        reported = {u.get("gem_unit_id") for u in shard.get("units") or []}
        for uid in p["unit_ids"]:
            if uid not in reported:
                out.append((pid, f"unit {uid} not reported in the shard"))
    return out


def saved_copy_cited(shard, url):
    """True when the shard records a Wayback snapshot of this address as read:
    verified when it shows the value, "not relevant" when it was opened and
    holds no value (a portal front page, a parked domain), with a note saying
    what it shows. Labelling an empty copy "verified" to pass is never right."""
    path = url.split("://", 1)[-1]
    path = path[4:] if path.startswith("www.") else path   # Wayback may hold the bare host
    return any(isinstance(x, dict) and x.get("outcome") in ("verified", "not relevant")
               and "web.archive.org/web/" in (x.get("url") or "") and path in x["url"]
               for x in shard.get("source_log") or [])


def gate_access(batch):
    """Pages the research agents gave up on: each must be retried with the
    current fetch ladder and still fail, and none may have been given up on
    because of a form, a script or paging."""
    out, info = [], []
    try:
        retried = json.loads((batch / RETRY_FILE).read_text(encoding="utf-8"))
    except (ValueError, OSError):
        retried = {}
    gave_up = still = 0
    for sp in sorted((batch / "shards").glob("*.json")):
        try:
            shard = json.loads(sp.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        for e in shard.get("source_log") or []:
            if not isinstance(e, dict) or not e.get("url"):
                continue
            url, note = e["url"], e.get("note") or ""
            where = f"{sp.stem}: {url[:90]}"
            if e.get("outcome") != "verified" and EXCUSE.search(note):
                out.append((where, "the note gives a form, a script or paging as the reason. "
                                   "Read the page source, find the address the form calls or "
                                   "the per-record links, or use fetch.py's real-Chrome load"))
                continue
            if unknown_outcome(e.get("outcome")):
                out.append((where, f"unknown outcome '{e.get('outcome')}': use one of "
                                   + ", ".join(OUTCOMES)))
                continue
            kind = gave_up_outcome(e.get("outcome"))
            if not kind:
                continue
            gave_up += 1
            r = retried.get(url)
            if r is None:
                out.append((where, f"{kind} but never retried: run "
                                   f"access_audit.py {batch} --retry"))
            elif r.get("ok"):
                out.append((where, f"{kind} in the shard but loads now; read it and use it"))
            else:
                still += 1
                arch = r.get("archive") or {}
                if kind == "dead" and not arch.get("checked"):
                    out.append((where, "dead but no Wayback lookup is recorded: run "
                                       f"access_audit.py {batch} --retry"))
                elif kind == "dead" and arch.get("snapshots") and not saved_copy_cited(shard, url):
                    out.append((where, f"dead, but saved copies exist ({len(arch['snapshots'])}); "
                                       f"the newest is {arch['snapshots'][-1]}. Read them. If one shows the value, "
                                       "add it to source_log as verified with its web.archive.org "
                                       "address; if none does, add the newest one read as not relevant "
                                       "with a note saying what it shows; and say in this entry's note "
                                       "what you tried"))
    info.append(f"pages given up on: {gave_up}; retried and still failing: {still}")
    return out, info


def gate_banned(lanes):
    out = []
    for lane, rid, rec in iter_records(lanes):
        strings = list(ref_urls(rec))
        for v in rec.get("verifications") or []:
            strings += [str(x) for x in v.values() if isinstance(x, str)]
        hits = sorted({s for s in strings for b in BANNED if b in s.lower()})
        for h in hits:
            out.append((rid, f"banned source: {h[:120]}"))
    return out


def gate_verified(lanes):
    out, by_hand = [], []
    for lane, rid, rec in iter_records(lanes, VALUE_LANES):
        notes = ws(rec.get("researcher_notes"))
        vers = rec.get("verifications") or []
        for u in ref_urls(rec):
            ok = [v for v in vers if v.get("url") == u and v.get("ok")]
            if not ok:
                out.append((rid, f"no passing verification for {u}"))
                continue
            if is_spreadsheet(u):
                if notes:
                    by_hand.append((rid, u))
                else:
                    out.append((rid, f"spreadsheet link with no note quoting "
                                     f"the matching row: {u}"))
                continue
            if all(v.get("contains_value") is False for v in ok) and not notes:
                out.append((rid, f"page does not state the value and no note "
                                 f"explains the inference: {u}"))
    return out, by_hand


def gate_orphans(lanes):
    out = []
    for lane, rid, rec in iter_records(lanes, VALUE_LANES):
        fields = rec.get("fields") or {}
        refs = rec.get("refs") or {}
        if isinstance(refs, list):
            out.append((rid, "refs is a list, not keyed by Data Source column"))
            continue
        any_links = any(ws(u) for us in refs.values() for u in (us or []))
        for col, val in fields.items():
            # an inferred status is a milestone entry like any value: it needs the
            # Latest Activity source in Status Data Source (Baird 2026-10-27).
            # TODO: also check the milestone year equals the Latest Activity date
            # plus 2 (shelved) or 4 (cancelled) years (manual M637); the staged
            # record has no field for that year yet, so only the source is required.
            if rec.get("delete"):
                continue
            # a blank value, or a value the web form accepts without a source
            # (Technology "unknown", CHP "not found"; ADD_PAIRED), is no orphan
            if not ws(val) or ws(val).lower() in ADD_PAIRED.get(col, ("", ()))[1]:
                continue
            rc = ref_col_for(col)
            if col in IDENTITY_COLUMNS or col in SOURCELESS_TEXT_COLUMNS:
                # a name (or a Notes line) has no Data Source column; the record's other links
                # (or its "links" evidence) carry it. Only a record with no
                # link at all is an unsupported name.
                if not any_links:
                    out.append((rid, f"{col} has a value but the record has no link"))
                continue
            if not [u for u in refs.get(rc) or [] if ws(u)]:
                out.append((rid, f"{col} has a value but no link under {rc}"))
            elif rc == col:
                for u in refs.get(rc) or []:
                    if ws(u) and ws(u) not in str(val):
                        out.append((rid, f"{col} link is not written into the "
                                         f"text: {u}"))
        paired = {ref_col_for(c) for c in fields}
        for rc, urls in refs.items():
            if rc not in paired and urls:
                out.append((rid, f"links under {rc} have no paired value"))
    return out


def gate_fresh(lanes, export):
    out = []
    for lane, rid, rec in iter_records(lanes, ("updates",)):
        uid = rec.get("gem_unit_id")
        cur = rec.get("current") or {}
        checks = [(uid, cur)]
        for sib, val in (rec.get("sibling_current") or {}).items():
            # a location record keeps a dict of its three columns per sibling
            checks += [(sib, dict(val) if isinstance(val, dict) else {h: val for h in cur})]
        for u, values in checks:
            row = export.get(u)
            if row is None:
                out.append((rid, f"unit {u} not in the export"))
                continue
            for h, v in values.items():
                if ws(v) != ws(row.get(h, "")):
                    out.append((rid, f"{u} {h}: record has {ws(v)!r}, export "
                                     f"has {ws(row.get(h, ''))!r}"))
    return out


def gate_headers(lanes, header):
    """Every `fields` key is a value column of the export, never a Data Source
    column; every `refs` key is a Data Source column of the export, "Status
    Detail" (its link lives in its text) or "links" (evidence for a name
    change). Before 2026-11-03 only the fields keys were checked, so the
    North Dakota batch staged "Fuel Data Source" as a value with its link
    under "Fuel Data Source Data Source", and every new-unit record keyed a
    link under "Unit name Data Source", a column that does not exist."""
    out, hset = [], set(header)
    # Every lane, entity and qa included: a refs list instead of a mapping
    # passed every gate and crashed the build (Idaho entity records, 2026-12-09).
    for lane, rid, rec in iter_records(lanes):
        refs = rec.get("refs")
        if refs is None:
            continue
        if not isinstance(refs, dict):
            out.append((rid, f"refs is a {type(refs).__name__}, not a mapping of key to links; "
                             f"put evidence with no Data Source box under {EVIDENCE_KEY!r}"))
        elif any(not isinstance(v, list) for v in refs.values()):
            out.append((rid, "every refs value must be a list of links"))
    for lane, rid, rec in iter_records(lanes, VALUE_LANES):
        for r in [rec] + list(rec.get("units") or []):
            for col in r.get("fields") or {}:
                if col not in hset:
                    out.append((rid, f"{col!r} is not an export header"))
                elif col in READ_ONLY_COLUMNS:
                    out.append((rid, f"{col!r} is a read-only column"))
                elif is_data_source_column(col):
                    out.append((rid, f"{col!r} is a Data Source column, not a value; "
                                     "key the finding on the value it backs"))
            refs = r.get("refs") or {}
            for key in (refs if isinstance(refs, dict) else {}):
                if key in INLINE_SOURCE_COLUMNS or key == EVIDENCE_KEY:
                    continue
                if key not in hset or not is_data_source_column(key):
                    out.append((rid, f"refs key {key!r} is not a Data Source column of "
                                     f"the export (use {EVIDENCE_KEY!r} for a name change)"))
    return out


def prose_reason(col, val):
    if col in PROSE_OK or col.startswith("Captive"):
        return ""
    s = ws(val)
    if "http" in s.lower():
        return "contains a link"
    if len(s) > 120:
        return f"{len(s)} characters long"
    for m in SENTENCE_RE.finditer(s):
        if m.group(1).lower() not in ABBREVS:
            return "reads as a sentence"
    return ""


def gate_cell_prose(lanes):
    out = []
    for lane, rid, rec in iter_records(lanes, VALUE_LANES):
        for col, val in (rec.get("fields") or {}).items():
            why = prose_reason(col, val)
            if why:
                out.append((rid, f"{col} value {why}: {ws(val)[:80]!r}"))
    return out

DATE_RE = re.compile(r"^Year: \d{4}(, Month: \d{1,2}(, Day: \d{1,2})?)?$")
YEAR_COLS = ("Start year", "Retired year", "Cancellation year", "Planned retire")


def gate_dates(lanes):
    """Latest Activity is a date field in GEM (every value in the export reads
    'Year: 2024, Month: 6, Day: 17', month and day optional); the year columns
    hold a four-digit year. Free text in either is a value the web UI cannot take."""
    out = []
    for lane, rid, rec in iter_records(lanes, VALUE_LANES):
        for col, val in (rec.get("fields") or {}).items():
            v = ws(val)
            if not v:
                continue
            if col == "Latest Activity" and not DATE_RE.match(v):
                out.append((rid, f"Latest Activity is a date field; write Year: YYYY, Month: M, Day: D, not {v[:60]!r}"))
            elif col in YEAR_COLS and not re.fullmatch(r"\d{4}", v):
                out.append((rid, f"{col} must be a four-digit year, not {v[:40]!r}"))
    return out


UNIT_LABEL_RE = re.compile(r",|\b(generators?|engines?|turbines?|units|buildings?|backup|installed|permitted|expansion|mw|kwe?|to|and)\b", re.I)


# Names the manual allows as they stand: 1, 5R, 5A, 1-1, 1 IRP, Phase 1, Block 1, Unit 1, GT1, CT-6,
# CT31-1 and any of these with a timepoint (fuel conversions).
UNIT_NAME_OK_RE = re.compile(r"(?:(?:Unit |Phase |Block )?\d+[A-Z]?(?:-\d+)?(?: IRP)?"
                             r"|(?:GT|CC|ST|IC|CT|CTG|STG)-?\d+[A-Z]?(?:-\d+)?)(?:,? timepoint \d+)?")
# Labels nobody but the agent uses.
UNIT_PLACEHOLDER_RE = re.compile(r"(?:EXP|NEW|GAS|OIL|PEAK|PK|ADD|PROP|TBD|UNKNOWN|X)[ -]?\d*[A-Z]?", re.I)
# A grid operator's request number: SPP, PJM, MISO, TVA, ERCOT.
UNIT_REQUEST_RE = re.compile(r"(?:GEN|ERAS|GI|ASGI)-?\d{4}-\d+\w*|(?:A[A-Z]|[Q-Z])\d-\d{3}|C\d\d-\d+|J\d{3,5}|TC\d\d-\d+|\d\dINR\d{4}", re.I)
# A group of machines written as a range with letters in it: EG1-36, GEN-01A-26C, G1-G272.
UNIT_RANGE_RE = re.compile(r"(?=.*[A-Z])[A-Z-]*(\d+)[A-Z]?-[A-Z]*(\d+)[A-Z]?", re.I)
UNIT_NAME_SOURCE_FROM = "2026-12-27"   # batches assembled from this date on must source every other name


def unit_name_source_strict(lanes_meta):
    """The unit-name-source gate is hard for a batch whose new units were assembled from
    UNIT_NAME_SOURCE_FROM on."""
    gen = max((str(((lanes_meta or {}).get(k) or {}).get("generated") or "")[:10]
               for k in ("newplants", "newunits")), default="")
    return gen >= UNIT_NAME_SOURCE_FROM


def new_unit_names(lanes, skip=()):
    """(rid, record, name, lane) for every staged new unit whose record is not in skip."""
    for lane, rid, rec in iter_records(lanes, ("newplants", "newunits")):
        if lane == "newplants" and "/unit[" not in rid:
            continue
        name = ws(rec.get("unit_name") or (rec.get("fields") or {}).get("Unit name"))
        if name and rid.split("/unit[")[0] not in skip:
            yield rid, rec, name, lane


def gate_unit_names(lanes, skip=()):
    """A new unit's name is the owner's own published unit number, or the next plain
    number at the plant: "2", never "Unit 2" and never a label the agent made up
    (September 2026 Editing Manual, Unit Naming Guidelines; Baird 2026-12-27, after GAS1
    at Scrubgrass). Fails: a description of the fleet ("49 generators, 3,000 kW"), a
    placeholder (GAS1, NEW1, EXP2), a grid request number (GEN-2024-017, J4005) and a
    lettered range (EG1-36). A range passes only on a new unit at a plant GEM already has,
    with `unit_name_source`. `skip` holds the records already accepted or in the database:
    a person renames those."""
    out = []
    for rid, rec, name, lane in new_unit_names(lanes, skip):
        if UNIT_NAME_OK_RE.fullmatch(name):
            continue
        rng = UNIT_RANGE_RE.fullmatch(name)
        if UNIT_LABEL_RE.search(name):
            out.append((rid, f"unit name {name!r} describes the units; name them 1, 2, 3 as the manual does"))
        elif UNIT_REQUEST_RE.fullmatch(name):
            out.append((rid, f"unit name {name!r} is a grid request number; use the next plain number at "
                             "the plant and keep the request number in Notes and queue_ids"))
        elif UNIT_PLACEHOLDER_RE.fullmatch(name):
            out.append((rid, f"unit name {name!r} is a made-up label; use the owner's published unit "
                             "name, or the next plain number at the plant"))
        elif (rng and int(rng[2]) > int(rng[1])
              and not (lane == "newunits" and ws(rec.get("unit_name_source")))):
            out.append((rid, f"unit name {name!r} is a range of machines; one group is one unit with a "
                             "plain number, and the machine labels go in researcher_notes"))
    return out


def gate_unit_name_source(lanes, skip=()):
    """Any other name that is not a plain number (S3, EU1, GENA) needs `unit_name_source`:
    one sentence naming the document that uses it and where in it."""
    failed = {rid for rid, _ in gate_unit_names(lanes, skip)}
    return [(rid, f"unit name {name!r} is not a plain number; say in unit_name_source which document "
                  "uses it and where, or use the next plain number at the plant")
            for rid, rec, name, _ in new_unit_names(lanes, skip)
            if rid not in failed and not UNIT_NAME_OK_RE.fullmatch(name)
            and not ws(rec.get("unit_name_source"))]


def accepted_in_log(staging):
    """record_ids whose latest call in the batch's review log is accept."""
    last, path = {}, Path(staging) / "review_log.jsonl"
    for line in (path.read_text(encoding="utf-8").splitlines() if path.exists() else []):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not ws(row.get("column")):
            last[ws(row.get("record_id"))] = row.get("decision")
    return {rid for rid, d in last.items() if d == "accept"}


def gate_milestones(lanes):
    """Every staged Status comes with a dated milestone timeline entry for that status
    (Baird 2026-11-02): status, a four-digit year, the month, quarter or half
    (schema_constants.MILESTONE_PERIODS; blank only with a period_note saying what was
    looked for), and at least one source that loaded."""
    out = []
    for lane, rid, rec in iter_records(lanes, VALUE_LANES):
        if rec.get("delete"):
            continue
        st = ws((rec.get("fields") or {}).get("Status")).lower()
        if not st:
            continue
        ms = [m for m in rec.get("milestones") or [] if ws(m.get("status")).lower() == st]
        if not ms:
            out.append((rid, f"status {st} is staged with no milestone entry; add one with the "
                             "year and the month, quarter or half it happened, and its source"))
            continue
        ok = ok_urls(rec)
        for m in ms:
            if not re.fullmatch(r"\d{4}", str(m.get("year") or "")):
                out.append((rid, f"the {st} milestone needs a four-digit year"))
            per = ws(m.get("period"))
            if per and per not in MILESTONE_PERIODS:
                out.append((rid, f"the {st} milestone period {per!r} must be a full month name, Q1 to Q4, H1 or H2"))
            if not per and not ws(m.get("period_note")):
                out.append((rid, f"the {st} milestone has no month, quarter or half; find one, or say "
                                 "in period_note what was looked for"))
            srcs = [u for u in m.get("sources") or [] if ws(u)]
            if not srcs:
                out.append((rid, f"the {st} milestone has no source"))
            elif ok and not any(u in ok for u in srcs):
                out.append((rid, f"no source of the {st} milestone has a verification that loaded"))
    return out


TECHNOLOGY_DROPDOWN = {"combined cycle", "gas turbine", "steam turbine", "ICCC", "ISCC",
                       "AFC", "internal combustion", "unknown"}


def adds_not_yet_typed(lanes, applied_ids=(), names=None):
    """The newplants and newunits records still waiting to be typed into the web form.
    A record in applied_in_db.json is dropped. So is a new plant whose name a plant in
    the database already carries: either it was typed in and not yet recorded, or it is
    a duplicate, and the one line returned for it says so instead of a list of checks
    on values that now live in the database."""
    if names is None:
        names = export_plant_names()
    applied_ids = set(applied_ids or ())
    kept, notes = {}, []
    for lane in ("newplants", "newunits"):
        keep = []
        for i, rec in enumerate(lanes.get(lane) or []):
            rid = rid_of(rec, lane, i)
            if rid in applied_ids or rec.get("record_id") in applied_ids:
                continue
            pname = ws(rec.get("plant_name")).lower()
            if lane == "newplants" and names and pname in names:
                notes.append((rid, f"plant name {rec.get('plant_name')!r} is already in the database. "
                                   "If this add was typed in, record it with browser_apply.py record or "
                                   "move it to applied_in_db.json and stage any fix as an update; if not, "
                                   "it is a duplicate and the web form will not save it"))
                continue
            keep.append(rec)
        kept[lane] = keep
    return kept, notes


def gate_add_basics(lanes, applied_ids=(), names=None):
    """Every new unit stages its Technology (the web form's dropdown, not a turbine
    model) and a dated milestone for its status (Baird 2026-11-07), and passes the
    web form's validation (gate_add_web_validation). The milestone rules are
    gate_milestones' rules, hard for adds. Adds already typed into the database are
    skipped (adds_not_yet_typed)."""
    if names is None:
        names = export_plant_names()
    adds, out = adds_not_yet_typed(lanes, applied_ids, names)
    lanes = adds
    for lane, rid, rec in iter_records(lanes, ("newplants", "newunits")):
        if rec.get("delete") or (lane == "newplants" and "/unit[" not in rid):
            continue
        tech = ws((rec.get("fields") or {}).get("Turbine/Engine Technology"))
        if not tech:
            out.append((rid, "new unit has no Turbine/Engine Technology; pick combined cycle, gas "
                             "turbine, steam turbine, ICCC, ISCC, AFC, internal combustion or "
                             "unknown, with its source"))
        elif tech not in TECHNOLOGY_DROPDOWN:
            out.append((rid, f"Technology {tech!r} is not a value in the web form's dropdown"))
        if not ws((rec.get("fields") or {}).get("Status")):
            out.append((rid, "new unit has no Status, so it has no milestone either"))
    out += gate_milestones(adds)
    out += gate_add_web_validation(adds, names=set())
    return out


# The web form's own save-time validation for a combustion project
# (GEM-project-db projects/powerplant_views.py validate(), read 2026-11-07 at
# origin/main a26b658: validate_required, validate_fuels, validate_datasources,
# validate_locations, validate_name, validate_unit_name). Every add is checked
# against it so a plant typed in from a batch opens with an empty Validation
# Report (Baird 2026-11-07). docs/reference/web_form_validation.md lists each rule.
ADD_REQUIRED_PLANT = ("Latitude", "Longitude", "Location accuracy")
ADD_REQUIRED_UNIT = ("Capacity (MW)", "Fuel")
# value column -> its Data Source column, for the pairs the web form checks; a
# value in the skip set ("unknown", "not found") needs no source there
ADD_PAIRED = {
    "Owner(s)": ("Owners Data Source", ()),
    "Operator(s)": ("Operators Data Source", ()),
    "Fuel": ("Fuel Data Source", ()),
    "Capacity (MW)": ("Capacity Data Source", ()),
    "Number Of Engines": ("Capacity Data Source", ()),
    "Capacity Per Engine": ("Capacity Data Source", ()),
    "Turbine/Engine Technology": ("Turbine/Engine Technology Data Source", ("unknown",)),
    "Equipment Manufacturer/Model": ("Turbine/Engine Equipment Data Source", ()),
    "CHP": ("CHP Data Source", ("not found",)),
    "CCS attachment?": ("CCS Data Source", ("not found",)),
    "Backup Power": ("Backup Power Data Source", ("no",)),
    "Captive industry use": ("Captive Data Source", ()),
    "Captive industry type": ("Captive Data Source", ()),
    "Captive non-industry use": ("Captive Data Source", ()),
    "Latest Activity": ("Latest Activity Data Source", ()),
    "Disrupted by conflict": ("Disrupted by conflict Data Source", ("no",)),
    "Employment Notes": ("Employment Notes Data Source", ()),
    "Latitude": ("Location Data Source", ()),
    "Longitude": ("Location Data Source", ()),
    "Location accuracy": ("Location Data Source", ()),
    "City": ("Location Data Source", ()),
    "State/Province": ("Location Data Source", ()),
    "Local area (taluk, county)": ("Location Data Source", ()),
    "Major area (prefecture, district)": ("Location Data Source", ()),
}
BLANK_ALIASES = {"Latitude": ("coordinate", "latitude", "point", "site"),
                 "Longitude": ("coordinate", "longitude", "point", "site"),
                 "Location accuracy": ("coordinate", "point", "site", "location"),
                 "Capacity (MW)": ("capacity", "size", "megawatt"),
                 "Fuel": ("fuel",)}
NAME_BAD_CHARS = "#<>[]{}%+?|"
TECH_WORDS_RE = re.compile(r"\b(technolog|turbine|engine|design|combined.cycle|simple.cycle|reciprocating)", re.I)
NOT_FOUND_MIN = 40


def not_found_reason(*recs):
    """{field: what was searched} from the records' `not_found`. A dict entry
    is the sentence; a bare list entry has no sentence and so explains nothing."""
    out = {}
    for r in recs:
        nf = r.get("not_found") if r else None
        if isinstance(nf, dict):
            out.update({k: ws(v) for k, v in nf.items()})
        elif isinstance(nf, list):
            out.update({ws(k): out.get(ws(k), "") for k in nf})
    return out


def refs_of(*recs):
    out = {}
    for r in recs:
        refs = (r or {}).get("refs") or {}
        if isinstance(refs, dict):
            for k, v in refs.items():
                out.setdefault(k, []).extend(u for u in (v or []) if ws(u))
    return out


def export_plant_names(csv_path=None):
    p = Path(csv_path) if csv_path else gem_export_csv()
    if not p.exists():
        return None
    with open(p, encoding="utf-8-sig", newline="") as f:
        return {ws(r.get("Plant name")).lower() for r in csv.DictReader(f)}


def gate_add_web_validation(lanes, names=None):
    """Each add against the web form's validation (Baird 2026-11-07). A required
    value left blank passes only when `not_found` on the unit or the plant names
    the field with a sentence of at least 40 characters saying what was searched;
    the manual allows a blank capacity or an approximate point, the form still
    reports it, and the reviewer needs to see the search."""
    out = []
    if names is None:
        names = export_plant_names()

    def blank_ok(rid, field, nf, what, notes=""):
        reason = nf.get(field)
        if reason == "" and notes:
            # a shard's plain not_found list: the notes must say what was searched for it
            words = BLANK_ALIASES.get(field, (field.lower(),))
            if NOT_FOUND_RE.search(notes) and any(w in notes.lower() for w in words):
                return
        if reason is None:
            out.append((rid, f"{what} is blank; the web form reports it as Required. Find it, or "
                             f"put \"{field}\" in not_found with what was searched"))
        elif len(reason) < NOT_FOUND_MIN:
            out.append((rid, f"not_found for {field} needs a sentence saying where you looked"))

    def pairs(rid, fields, refs):
        for col, val in fields.items():
            v = ws(val)
            if col not in ADD_PAIRED or not v:
                continue
            ds, skip = ADD_PAIRED[col]
            if v.lower() in skip:
                continue
            if not refs.get(ds) and not refs.get(col):
                out.append((rid, f"{col} is filled but {ds} has no link; the web form asks for one"))

    def name_checks(rid, name, what):
        if "  " in name:
            out.append((rid, f"{what} {name!r} has a double space"))
        bad = [c for c in NAME_BAD_CHARS if c in name]
        if bad:
            out.append((rid, f"{what} {name!r} contains {''.join(bad)!r}, which the web form flags"))

    for lane in ("newplants", "newunits"):
        for i, rec in enumerate(lanes.get(lane) or []):
            if rec.get("delete"):
                continue
            rid = rid_of(rec, lane, i)
            pf = rec.get("fields") or {}
            if lane == "newplants":
                pname = ws(rec.get("plant_name"))
                name_checks(rid, str(rec.get("plant_name") or "").strip(), "plant name")
                for term in ("phase", "extension"):
                    if term in re.sub(r"\W+", " ", pname.lower()).split():
                        out.append((rid, f"plant name {pname!r} contains {term!r}; the web form flags it. "
                                         "Put the phase in the unit name"))
                if names is not None and pname.lower() in names:
                    out.append((rid, f"plant name {pname!r} is already used by a plant in the database; "
                                     "the web form will not save a second one"))
                if not ws(rec.get("country")) and not ws(pf.get("Country/Area")):
                    out.append((rid, "new plant has no country"))
                nf = not_found_reason(rec)
                for f in ADD_REQUIRED_PLANT:
                    if not ws(pf.get(f)):
                        blank_ok(rid, f, nf, f, ws(rec.get("researcher_notes")))
                prefs = refs_of(rec)
                if not prefs.get("Location Data Source"):
                    out.append((rid, "new plant has no Location Data Source; the web form asks for one "
                                     "on every plant (the country alone triggers it)"))
                pairs(rid, pf, prefs)
                units = rec.get("units") or []
                unames = [ws(u.get("unit_name") or (u.get("fields") or {}).get("Unit name")) for u in units]
                for n in {n for n in unames if n and unames.count(n) > 1}:
                    out.append((rid, f"unit name {n!r} is used twice; the web form will not save it"))
                if len([n for n in unames if n]) > 1 and any("--" in n for n in unames):
                    out.append((rid, "a unit is named '--' but the plant has more than one unit"))
                subs = [(f"{rid}/unit[{j}]", u, rec) for j, u in enumerate(units)]
            else:
                subs = [(rid, rec, None)]
            for urid, u, parent in subs:
                uf = u.get("fields") or {}
                name_checks(urid, str(u.get("unit_name") or uf.get("Unit name") or "").strip(), "unit name")
                nf = not_found_reason(parent, u)
                for f in ADD_REQUIRED_UNIT:
                    if not ws(uf.get(f)) and not (parent and ws(pf.get(f))):
                        blank_ok(urid, f, nf, f, " ".join(ws((r or {}).get("researcher_notes"))
                                                          for r in (parent, u)))
                pairs(urid, uf, refs_of(parent, u))
                # Technology "unknown" only after a comprehensive search finds no source naming
                # the design, every place searched in the note (Baird 2026-11-07, controlled_vocab.md)
                if ws(uf.get("Turbine/Engine Technology")).lower() == "unknown":
                    tnotes = " ".join([ws((r or {}).get("researcher_notes")) for r in (parent, u)]
                                      + [ws(v) for k, v in nf.items() if "techn" in k.lower()])
                    if not (NOT_FOUND_RE.search(tnotes) and TECH_WORDS_RE.search(tnotes)):
                        out.append((urid, 'Technology is "unknown" but no note says where the design was '
                                          "searched for; search the permit, the queue entry, the developer, "
                                          "the turbine maker and the news, and name each place in the note"))
    return out


def la_status_ok(status):
    s = ws(status).lower()
    return s in STATUSES_IN_DEVELOPMENT or s.startswith("shelved") or "inferred" in s


def gate_latest_activity(lanes, export, today=None):
    """Latest Activity tracks stalled projects only: units in development,
    shelved, or with an inferred status, and only once the newest report is
    more than a year old (docs/reference/lifecycle_rules.md)."""
    today = today or datetime.date.today()
    cutoff = today - datetime.timedelta(days=365)
    proposed = {}
    for lane, rid, rec in iter_records(lanes, VALUE_LANES):
        st = (rec.get("fields") or {}).get("Status")
        if st and rec.get("gem_unit_id"):
            proposed.setdefault(rec["gem_unit_id"], []).append(st)
    out = []
    for lane, rid, rec in iter_records(lanes, VALUE_LANES):
        fields = rec.get("fields") or {}
        v = ws(fields.get("Latest Activity"))
        m = DATE_RE.match(v) and re.findall(r"\d+", v)
        if not m:
            continue
        uid = rec.get("gem_unit_id")
        statuses = [fields.get("Status"), (export.get(uid) or {}).get("Status")]
        statuses += proposed.get(uid, [])
        statuses = [s for s in statuses if ws(s)]
        if not any(la_status_ok(s) for s in statuses):
            out.append((rid, "Latest Activity is only for units in development, shelved or "
                             f"with an inferred status; this unit is {ws(statuses[0]) if statuses else 'of unknown status'}"))
            continue
        nums = [int(x) for x in m] + [1, 1]
        try:
            day = datetime.date(nums[0], nums[1], nums[2])
        except ValueError:
            continue
        if day > cutoff:
            out.append((rid, f"Latest Activity {v!r} is less than a year old; the project "
                             "is still moving, so leave the field alone"))
    return out


def gate_additive(lanes):
    """Status Detail and Notes are running logs, newest entry first: a staged
    value is the new text placed above the text already in the box, which
    stays word for word on this unit and on every sibling unit of a plant-wide
    edit. Neither box is ever rewritten or cleared (Baird 2026-10-07)."""
    out = []
    for lane, rid, rec in iter_records(lanes, VALUE_LANES):
        if not any(c in (rec.get("fields") or {}) for c in ADDITIVE_TEXT_COLUMNS):
            continue
        for e in additive_errors(rec, rec, rid):
            out.append((rid, e.split(": ", 1)[1]))
    return out


LOCATION_FIELDS = ("Latitude", "Longitude", "Location accuracy")
SEEN_WORDS = ("imagery", "satellite", "aerial", "parcel", "footprint")
LOCATION_MOVE_EXPLAIN_M = 2000
LOCATION_MOVE_REVIEW_M = 500
LOCATION_FIT_MAX_M = 150


def gate_location(lanes, index, batch):
    """The location step's own checks (docs/reference/location.md)."""
    out = []
    where = index.get("where") or {}
    state = where.get("name", "") if where.get("kind", "state") == "state" else ""
    state = state or index.get("state", "")
    units_of = {p.get("plant_id"): set(p.get("unit_ids") or [])
                for p in index.get("plants") or []}
    legacy = {}
    for lane, rid, rec in iter_records(lanes, ("updates",)):
        fields = rec.get("fields") or {}
        have = [f for f in LOCATION_FIELDS if f in fields]
        if not have or rec.get("verdict") == "match" or rec.get("reverified") \
                or rec.get("location_point_kept"):
            continue
        pid = rec.get("gem_plant_id")
        if len(have) < 3 and not rec.get("location_method"):
            legacy.setdefault(pid, set()).update(have)
            continue
        if len(have) < 3:
            out.append((rid, "Latitude, Longitude and Location accuracy are staged "
                             f"together; this record has only {', '.join(have)}"))
            continue
        lat, lon = fields["Latitude"], fields["Longitude"]
        acc = ws(fields["Location accuracy"]).lower()
        note = ws(rec.get("researcher_notes"))
        if not valid_point(lat, lon):
            out.append((rid, f"{lat!r}, {lon!r} is not a valid point"))
            continue
        if acc not in ("exact", "approximate"):
            out.append((rid, f"Location accuracy must be exact or approximate, not {acc!r}"))
        method = rec.get("location_method")
        if acc == "exact":
            if min(decimals(lat), decimals(lon)) < 3:
                out.append((rid, "an exact point needs at least three decimals"))
            route = ws(rec.get("location_route"))
            if method in ("published", "imagery"):
                pass
            elif method in ("dataset", "site_reference"):
                if not route:
                    out.append((rid, f"an exact point from a {method} needs a location_route "
                                     "that names who published the point"))
            elif not any(w in note.lower() for w in SEEN_WORDS):
                out.append((rid, "an exact point needs one of the manual's five routes "
                                 "(location_method published), or a note that says it was "
                                 "seen in satellite imagery or placed on a named parcel"))
        if method not in LOCATION_METHODS:
            out.append((rid, f"location_method {method!r} is not one of "
                             f"{', '.join(LOCATION_METHODS)}"))
        if state and in_state_box(lat, lon, state) is False:
            out.append((rid, f"point {lat}, {lon} lies outside {state}"))
        if method == "map":
            cps = rec.get("location_control_points") or []
            fit = rec.get("location_fit_m")
            img = rec.get("location_image") or ""
            if len(cps) < 2:
                out.append((rid, "a map method needs at least two control points"))
            if not isinstance(fit, (int, float)) or fit >= LOCATION_FIT_MAX_M:
                out.append((rid, f"a map method needs a fit error under {LOCATION_FIT_MAX_M} m, "
                                 f"got {fit!r}"))
            if not img or not (Path(batch) / img).exists():
                out.append((rid, f"the map render {img!r} is missing"))
        if not rec.get("applies_to_all_units"):
            out.append((rid, "a location edit applies to every unit of the plant"))
        covered = {rec.get("gem_unit_id")} | set(rec.get("sibling_unit_ids") or [])
        want = units_of.get(pid) or set()
        if want - covered:
            out.append((rid, "units not covered: " + ", ".join(sorted(want - covered))))
        for u, v in (rec.get("sibling_current") or {}).items():
            if not isinstance(v, dict):
                out.append((rid, f"sibling_current[{u}] must hold the three columns"))
                break
    for pid, have in legacy.items():
        if len(have) < 3:
            missing = [f for f in LOCATION_FIELDS if f not in have]
            out.append((f"{pid}:plant", f"{', '.join(sorted(have))} staged without "
                                        f"{', '.join(missing)}; the three go together"))
    return out


def gate_location_notes(lanes):
    """Advisory location checks: an exact point that names no route, and a move
    of more than 500 m (a flag for the reviewer, never a block; Baird
    2026-10-27)."""
    out = []
    for lane, rid, rec in iter_records(lanes, ("updates",)):
        fields = rec.get("fields") or {}
        if not all(f in fields for f in LOCATION_FIELDS) or rec.get("verdict") == "match" \
                or rec.get("reverified"):
            continue
        if ws(fields.get("Location accuracy")).lower() == "exact" and not ws(rec.get("location_route")):
            out.append((rid, "exact point with no location_route; say which of the manual's "
                             "routes (or the satellite look) placed it"))
        moved = rec.get("location_moved_m")
        if isinstance(moved, (int, float)) and moved > LOCATION_MOVE_REVIEW_M:
            out.append((rid, f"the point moves {moved:.0f} m from GEM's; the reviewer should "
                             "look at both on the map"))
        if isinstance(moved, (int, float)) and moved > LOCATION_MOVE_EXPLAIN_M \
                and len(ws(rec.get("researcher_notes"))) < 40:
            out.append((rid, f"a move of {moved / 1000:.1f} km has no note saying why GEM's "
                             "point was wrong"))
    return out


def gate_build(lanes):
    return [("build", e) for e in validate(lanes)
            if " drops or rewrites the text already in the box" not in e
            and " is never cleared; new text is added above " not in e]


def gate_false_high(lanes):
    out = []
    for lane, rid, rec in iter_records(lanes, ("updates",)):
        fields, cur = rec.get("fields") or {}, rec.get("current") or {}
        if str(rec.get("tier", "")).lower() != "high" or "Status" not in fields:
            continue
        if is_blank(cur.get("Status")) or \
                norm_status(cur["Status"]) == norm_status(fields["Status"]):
            continue
        refs = (rec.get("refs") or {}).get(ref_col_for("Status")) or []
        good = ok_urls(rec)
        hosts = {host_of(u) for u in refs if u in good} - {""}
        if len(hosts) < 2:
            out.append((rid, f"high status change on {len(hosts)} host(s): "
                             f"{sorted(hosts)}"))
    return out


def gate_independence(lanes):
    out = []
    for lane, rid, rec in iter_records(lanes):
        if not rec.get("independent"):
            continue
        good = ok_urls(rec)
        n = len({u for u in ref_urls(rec) if u in good})
        if n < 2:
            out.append((rid, f"independent is true with {n} verified link(s)"))
    return out


def split_names(v):
    return [ws(re.sub(r"[\[(]\s*\d+(?:\.\d+)?\s*%\s*[\])]", "", p))
            for p in ws(v).split(";") if ws(p)]


def gate_owner_check(lanes, batch, applied=()):
    """Every owner and operator a staged record names was looked up against a fresh pull of GEM's whole entity
    list (scripts/owner_check.py, Baird 2026-12-28), so the Chrome message can say which to use and which to create."""
    done = {r.get("record_id") for r in applied}
    names = {}
    for lane in ("updates", "newplants", "newunits"):
        for r in lanes.get(lane) or []:
            if r.get("record_id") in done or r.get("reverified"):
                continue
            for f in [r.get("fields") or {}] + [u.get("fields") or {} for u in r.get("units") or []]:
                for col in owner_check.COLS:
                    for n in owner_check.parse_owners(f.get(col)):
                        names.setdefault(n, r.get("record_id"))
    if not names:
        return [], []
    data = owner_check.load(Path(batch) / "staging")
    run = f"run python scripts/owner_check.py --scope {Path(batch).name}"
    if not data:
        return [("owner_check", f"{len(names)} owner and operator names were never checked against GEM's entity list; {run}")], []
    off = [(rid, f"{n} is not in the entity check; {run}") for n, rid in names.items() if n not in (data.get("names") or {})]
    age = owner_check.age_hours(data)
    if age > owner_check.MAX_AGE_HOURS:
        off.append(("owner_check", f"the entity check is {age:.0f} hours old, over {owner_check.MAX_AGE_HOURS}; {run}"))
    acts = [data["names"][n]["act"] for n in names if n in (data.get("names") or {})]
    return off, [f"{acts.count('use')} in GEM, {acts.count('create')} to create, {acts.count('ask')} to ask Baird about"]


def gate_entities(lanes, entity_csv):
    """-> (offenders, skip_reason or '')."""
    try:
        from entity_lookup import lookup_local
    except Exception as e:  # pragma: no cover
        return [], f"entity_lookup could not be imported ({e})"
    out, seen = [], set()
    for lane, rid, rec in iter_records(lanes, ("updates",)):
        if rec.get("reverified"):
            continue
        for col in ("Owner(s)", "Operator(s)"):
            val = (rec.get("fields") or {}).get(col)
            if is_blank(val):
                continue
            current = {n for n, _ in norm_entities((rec.get("current") or {})
                                                   .get(col, ""))}
            for name in split_names(val):
                if norm_entities(name)[0][0] in current or name in seen:
                    continue
                seen.add(name)
                try:
                    res = lookup_local(name, csv_path=str(entity_csv))
                except Exception as e:
                    return [], f"lookup failed ({type(e).__name__}: {e})"
                if res.get("result") != "found":
                    out.append((rid, f"{col} name not found in the export: "
                                     f"{name!r}"))
    return out, ""


# a file on the researcher's own computer: a repo or home path, or a saved spreadsheet or data file
# by name. The reviewer cannot open it (Baird 2026-10-27, a PJM queue export cited as work/pjm/...)
LOCAL_PATH_RE = re.compile(r"(?<![\w/.])(?:(?:work|batches|data|upstream|scripts|tmp)/\S+|/Users/\S+|~/\S+|/tmp/\S+)"
                           r"|\b[\w-]+\.(?:xlsx|xls|csv|json|zip|parquet)\b", re.I)


def local_paths(text):
    """The local file names in a piece of person-facing text, web addresses left out."""
    return sorted({m.group(0).rstrip(".,;:)") for m in LOCAL_PATH_RE.finditer(URL_RE.sub("", str(text or "")))})


NAMES_SOURCE_RE = re.compile(r"\b(table|petition|filing|article|permit|press release|report|"
                             r"notice|application|plan|statement|document)\b", re.I)


def gate_notes(lanes):
    out = []
    for lane, rid, rec in iter_records(lanes):
        for key in ("researcher_notes", "action", "question", "finding", "recommendation", "monitor_reason"):
            # an action can quote a Status Detail entry with its link in it
            text = URL_RE.sub("", str(rec.get(key) or ""))
            # a capitalized word followed by another one is a name
            # ("Green Rocks data center", "Blue Ridge"), not repo jargon
            words = sorted({m.group(0).lower() for m in JARGON_RE.finditer(text)
                            if not (m.group(0)[0].isupper()
                                    and re.match(r" [A-Z]", text[m.end():m.end() + 2]))})
            dashes = sorted(set(DASH_RE.findall(text)))
            if words:
                out.append((rid, f"{key} uses repo words: {', '.join(words)}"))
            if dashes:
                out.append((rid, f"{key} uses dashes or arrows: "
                                 f"{' '.join(repr(d) for d in dashes)}"))
        # a location note that names a document must give its link (Baird 2026-10-22)
        notes = str(rec.get("researcher_notes") or "")
        if (rid.endswith((":location", ":location-source")) and NAMES_SOURCE_RE.search(notes)
                and not URL_RE.search(notes)):
            out.append((rid, "researcher_notes names a source but gives no link; "
                             "write each source's URL right after its name"))
        # a file on the researcher's computer is no source for anyone else
        texts = [(k, rec.get(k)) for k in PROSE_KEYS]
        if isinstance(rec.get("proposed_add"), dict):
            texts.append(("proposed_add.source_if_accepted", rec["proposed_add"].get("source_if_accepted")))
        for key, text in texts:
            hits = local_paths(text)
            if hits:
                out.append((rid, f"{key} names a file on this computer: {', '.join(hits)}; "
                                 "give the web address, or the steps that get anyone the same file"))
    return out


NOTE_BLOCK_RE = re.compile(r"^### Unit [^\n]*\((G\d+)\)\n+(?:- [^\n]*\n)*?- Notes \(verbatim\):\n\n```\n([\s\S]*?)\n```", re.M)


def brief_notes(brief_path):
    """{unit id: the database note the plant brief printed} from the Notes and history section."""
    try:
        text = Path(brief_path).read_text(encoding="utf-8")
    except OSError:
        return {}
    tail = text.split("## Notes and history", 1)
    if len(tail) < 2:
        return {}
    body = tail[1].split("\n## ", 1)[0]
    out = {}
    for m in NOTE_BLOCK_RE.finditer(body):
        note = m.group(2).strip()
        out[m.group(1)] = "" if note == "(blank)" else note
    return out


def gate_note_drift(batch, index, export):
    """A database note that changed after the plant brief was built, so the agent never read it
    (Iowa, 2026-10-29: a reviewer tied a placeholder to two named plants in the Notes column
    after the brief printed it blank, and the question on the card answered something else)."""
    out = []
    when = str(index.get("generated") or "")[:10]
    for p in index.get("plants") or []:
        path = p.get("brief_path") or ""
        bp = Path(path) if Path(path).is_absolute() else batch.parent.parent / path
        if not bp.exists():
            bp = batch / "briefs" / f"{p.get('plant_id')}.md"
        for uid, old in brief_notes(bp).items():
            row = export.get(uid)
            if row is None:
                continue
            new = ws(row.get("Notes", ""))
            if ws(old) == new:
                continue
            short = lambda t: (t[:90] + "…") if len(t) > 90 else (t or "(blank)")
            out.append((f"{p.get('plant_id')}:{uid}",
                        f"database note changed since the brief of {when or 'the batch'}: "
                        f"brief printed {short(ws(old))!r}, export has {short(new)!r}; "
                        "the agent never read the new note, so check the questions on this plant against it"))
    return out


def load_lanes_meta(staging_dir):
    """The meta block of each staged lane file (generated date, backfill stamps)."""
    out = {}
    for lane in ("updates", "qa", "monitor", "newunits", "newplants", "entity"):
        p = staging_dir / f"staged_{lane}.json"
        if p.exists():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue
            if isinstance(data, dict):
                out[lane] = data.get("meta") or {}
    return out


ABBR_RE = re.compile(r"(?:\b[A-Z]|\b(?:Mr|Mrs|Ms|Dr|St|No|Nos|Inc|Co|Corp|Ltd|LLC|vs|approx|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)|U\.S|U\.K)\.$")


def sentences_of(text):
    """The sentences of a short prose field, split on a period, question or exclamation mark followed
    by a capital. A period after an initial or a common abbreviation (Earl F. Wisdom, No. 3, Inc.)
    does not end a sentence."""
    text = ws(text)
    if not text:
        return []
    out = []
    for piece in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"(])", text):
        if out and ABBR_RE.search(out[-1]):
            out[-1] += " " + piece
        elif piece:
            out.append(piece)
    return out


def question_strict(lanes_meta, flag=False):
    """Missing question or finding fails a batch assembled from QUESTION_GENERATED on, or one whose
    staged_qa meta says the fields were backfilled, or any batch under --strict-questions."""
    if flag:
        return True
    meta = (lanes_meta or {}).get("qa") or {}
    if meta.get("question_fields"):
        return True
    return str(meta.get("generated") or "")[:10] >= QUESTION_GENERATED


def gate_questions(lanes, strict=False):
    """Every qa record reads at a glance (Baird 2026-10-27): a question that ends with a question
    mark, a finding, and a recommendation of at most two sentences that gives an instruction
    rather than handing the call back. Missing question or finding is reported only when strict."""
    out = []
    for lane, rid, rec in iter_records(lanes, {"qa"}):
        q, f, r = ws(rec.get("question")), ws(rec.get("finding")), ws(rec.get("recommendation"))
        if not q:
            if strict:
                out.append((rid, "no question; write one sentence ending in a question mark"))
        else:
            if not q.endswith("?"):
                out.append((rid, "question does not end with a question mark"))
            if len(q) > 160:
                out.append((rid, f"question is {len(q)} characters; keep it under about 120"))
            if len(sentences_of(q)) > 1:
                out.append((rid, "question is more than one sentence"))
        if not f:
            if strict:
                out.append((rid, "no finding; say in one to three sentences what the sources say"))
        elif len(sentences_of(f)) > 3:
            out.append((rid, f"finding runs to {len(sentences_of(f))} sentences; keep it to three"))
        if not r:
            out.append((rid, "no recommendation; say what to do"))
            continue
        n = len(sentences_of(r))
        if n > 2:
            out.append((rid, f"recommendation runs to {n} sentences; keep it to two"))
        m = DECIDE_RE.search(r) or CHASE_RE.search(r)
        if m:
            out.append((rid, f"recommendation hands the call back ('{m.group(0)}'); give an instruction: leave as is, change, merge, cancel, or ask the PM a specific question"))
    return out


def gate_concern_types(lanes):
    out = []
    for lane, rid, rec in iter_records(lanes, ("qa",)):
        ct = ws(rec.get("concern_type"))
        if ct not in CONCERN_VOCAB:
            out.append((rid, f"concern_type {ct!r} is outside the vocabulary"
                             + (f" (shard wrote {rec['concern_type_raw']!r})"
                                if rec.get("concern_type_raw") else "")))
    return out


BATTERY_RE = re.compile(r"\bbatter(?:y|ies)\b|\bBESS\b|\benergy storage\b|\bstorage (?:project|facility|system|unit)s?\b", re.I)
COMBUSTION_RE = re.compile(r"\bturbines?\b|\bengines?\b|\bcombined[- ]cycle\b|\bgas\b|\bthermal\b|\bdiesel\b|\boil\b|\bgenerators?\b", re.I)
_NOT_BATTERY_RE = re.compile(r"\b(?:gas|carbon|fuel|oil|data|water|ash|coal) storage\b", re.I)


def _battery(text):
    return bool(BATTERY_RE.search(_NOT_BATTERY_RE.sub(" ", str(text or ""))))


def gate_batteries(lanes):
    """Batteries and other storage are out of scope and never raised (Baird 2026-12-09)."""
    out = []
    for lane, rid, rec in iter_records(lanes, ("qa", "monitor", "newplants", "newunits")):
        if lane == "qa":
            if _battery(rec.get("question")):
                out.append((rid, "the question is about a battery; GOGPT does not track storage, so remove the record"))
        elif lane == "monitor":
            head = " ".join(str(rec.get(k) or "") for k in ("plant_name", "candidate_name", "monitor_reason"))
            if _battery(head) and not COMBUSTION_RE.search(head):
                out.append((rid, "the watch item is about a battery and names no combustion generator; remove it"))
        else:
            fields = rec.get("fields") or {}
            head = " ".join(str(v or "") for v in (rec.get("plant_name"), rec.get("unit_name"), fields.get("Plant name"),
                                                   fields.get("Unit name"), fields.get("Fuel"), fields.get("Technology")))
            if _battery(head):
                out.append((rid, "the new plant or unit is a battery; GOGPT does not track storage, so remove it"))
    return out


def _units_captive_dc_in_db(uids):
    """{GEM unit ID} whose own unit row is captive with industry type data center, read
    from the read-only database; None when it cannot be reached. The export cannot tell:
    a captive plant fills the captive columns of every unit."""
    if not uids:
        return set()
    try:
        from sqlalchemy import text
        from validation_report import engine
        sql = text('select u.id from powerplant_unit u where u.id = any(:ids) and coalesce(u.captive, false) '
                   'and exists (select 1 from captive_industry_type t where t.option = \'data center\' '
                   'and to_jsonb(u."captiveIndustryType") @> to_jsonb(t.id))')
        with engine().connect() as c:
            return {f"G{r[0]}" for r in c.execute(sql, {"ids": [int(u[1:]) for u in uids if u[1:].isdigit()]})}
    except Exception:  # noqa: BLE001 - no database: every such record must stage the captive fields
        return None


def gate_miso_queue(lanes):
    """A new plant from a grid operator's request says so: the number in Notes, and the sentence on where it came
    from when nothing but the queue is behind it. A MISO request also cites MISO's own queue page beside the data
    file (Baird 2026-12-24)."""
    import miso_queue
    return [(rid_of(rec, "newplants", i), why) for i, rec in enumerate(lanes.get("newplants") or [])
            for why in miso_queue.problems(rec)]


def gate_backup_captive(lanes):
    """Backup Power yes needs the unit itself marked captive with industry type data center:
    the web form shows the Backup Power box only after Captive Unit is ticked on the unit
    and data center chosen (Baird 2026-12-16, after Project Baccara). A record passes when
    its own fields (or its new plant's) stage Captive industry type data center and a
    Captive industry use, or when the database shows the unit already set up that way."""
    out, need = [], {}
    for lane, recs in lanes.items():
        if lane not in ("updates", "newplants", "newunits"):
            continue
        for i, rec in enumerate(recs):
            rid = rid_of(rec, lane, i)
            parent = rec.get("fields") or {}
            for j, u in enumerate([rec] + list(rec.get("units") or [])):
                f = u.get("fields") or {}
                if str(f.get("Backup Power", "")).strip().lower() != "yes":
                    continue
                merged = {**parent, **f}
                if ws(merged.get("Captive industry type")).lower() == "data center" and ws(merged.get("Captive industry use")):
                    continue
                uid = u.get("gem_unit_id") or (rec.get("gem_unit_id") if j == 0 else "")
                key = rid if j == 0 else f"{rid}/unit[{j - 1}]"
                if uid and str(uid).startswith("G") and lane == "updates":
                    need[key] = uid
                else:
                    out.append((key, "Backup Power yes on a new unit without Captive industry type data center "
                                     "and Captive industry use: stage them, the form shows the box only after that"))
    ready = _units_captive_dc_in_db(set(need.values()))
    for key, uid in need.items():
        if ready is None or uid not in ready:
            out.append((key, f"Backup Power yes but unit {uid} is not itself marked captive with industry type "
                             f"data center{' (database not reached)' if ready is None else ''}: stage Captive "
                             f"industry type data center and Captive industry use on the record, with an action "
                             f"that says to tick Captive Unit first"))
    return out


def gate_monitor_fields(lanes):
    out = []
    for lane, rid, rec in iter_records(lanes, ("monitor",)):
        if not ws(rec.get("monitor_reason")):
            out.append((rid, "monitor_reason is empty"))
        rb = ws(rec.get("recheck_by"))
        if not rb:
            out.append((rid, "recheck_by is empty"))
        elif not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", rb):
            out.append((rid, f"recheck_by {rb!r} is not YYYY-MM"))
        if rec.get("monitor_kind") not in MONITOR_KINDS:
            out.append((rid, f"monitor_kind {rec.get('monitor_kind')!r} is not one of "
                             f"{' / '.join(MONITOR_KINDS)}"))
    return out


def gate_capacity_pointer(lanes):
    """Advisory (Dan O'Beirne, 2026-11-17): a new plant or new unit whose electrical capacity is
    blank, with no capacity_pointer telling the reviewer where in the sources the heat input,
    engine count, engine model or per-engine rating sits."""
    out = []
    for lane, rid, rec in iter_records(lanes, ("newplants", "newunits")):
        units = rec.get("units") if lane == "newplants" else [rec]
        for u in units or []:
            if ws((u.get("fields") or {}).get("Capacity (MW)")):
                continue
            if capacity_pointer_text(u) or capacity_pointer_text(rec):
                continue
            out.append((rid, f"unit {u.get('unit_name') or '?'}: capacity blank and no capacity_pointer "
                             "(list where the sources give heat input, engine count, engine model or rating)"))
    return out


def scope_threshold_mw(index):
    """The add threshold for the batch's country: 20 MW in the EU and UK, 50
    elsewhere (schema_constants)."""
    w = index.get("where") or {}
    country = w.get("country") or index.get("country") or ""
    return (CAPACITY_THRESHOLD_EU_UK_MW if country in EU_UK_COUNTRIES
            else CAPACITY_THRESHOLD_MW)


DATA_CENTER_RE = re.compile(r"\bdata\s*cent(?:er|re)s?\b", re.I)
BACKUP_GEN_RE = re.compile(r"\b(?:backup|back-up|emergency|standby)\b[^.;]{0,40}?"
                           r"\b(?:generators?|gensets?|engines?|diesel)\b", re.I)
MW_FIGURE_RE = re.compile(r"\d[\d,]*(?:\.\d+)?\s*(?:MWe?|megawatts?)\b", re.I)


def backup_fleet_without_sum(text):
    """True when the text puts backup, emergency or standby generators at a data
    center and gives no MW figure."""
    t = URL_RE.sub("", str(text or ""))
    return bool(DATA_CENTER_RE.search(t) and BACKUP_GEN_RE.search(t) and not MW_FIGURE_RE.search(t))


def gate_watch_case(lanes, index):
    """A watch item for a project GEM lacks names the one reason it is not an
    add (schema_constants.WATCH_CASES, Baird 2026-10-23), and its own values
    do not contradict the reason: an under_threshold case whose capacity_mw
    reaches the threshold, or an unverified case with a passing verification,
    is an add that was held back."""
    out = []
    thr = scope_threshold_mw(index)
    cases = " / ".join(WATCH_CASES)
    for lane, rid, rec in iter_records(lanes, ("monitor",)):
        if rec.get("monitor_kind") != "new_to_tracker" and not rec.get("lead_for"):
            continue
        text = " ".join(str(rec.get(k) or "") for k in PROSE_KEYS + ("item", "watch_case"))
        if backup_fleet_without_sum(text):
            out.append((rid, "backup, emergency or standby generators at a data center are "
                             "a plant at their summed nameplate (an add, or a below-threshold "
                             "record with the sum), never a watch item"))
            continue
        case = rec.get("watch_case")
        if case == HELD_QUEUE_CASE and rec.get("proposed_add"):
            continue    # held on 2026-12-24, before a queue request alone was enough
        if case not in WATCH_CASES:
            out.append((rid, "names no watch_case; a project GEM lacks is added unless one "
                             f"of these applies: {cases}"))
            continue
        cap = rec.get("capacity_mw")
        try:
            cap = float(cap) if cap not in (None, "") else None
        except (TypeError, ValueError):
            cap = None
        if case == "under_threshold" and cap is not None and cap >= thr:
            out.append((rid, f"watch_case under_threshold but capacity_mw {cap:g} reaches the "
                             f"{thr} MW threshold; stage it as a new plant or unit"))
        # a link that only confirms the project exists (a queue page with no size or fuel) leaves
        # it unverified; one that states the value is enough to stage it
        if case == "unverified" and any(v.get("ok") and v.get("contains_value", True)
                                        for v in rec.get("verifications") or [] if isinstance(v, dict)):
            out.append((rid, "watch_case unverified but a source passed the verifier; stage "
                             "it as a new plant or unit, or name the real case"))
    return out


def validation_file(index):
    w = index.get("where") or {}
    slug = w.get("slug") or (index.get("state") or "").lower().replace(" ", "-")
    tag = f"us-{slug}" if (w.get("kind") or "state") == "state" else slug
    return work_dir() / f"validation_{tag}.json"


# A question answers a validation item only when it says the document was looked for and not
# found (Baird 2026-11-06): the fix itself is an edit.
NOT_FOUND_RE = re.compile(r"\b(?:not found|no (?:document|source|filing|record|page|link|permit|order|date)\b[^.]{0,80}"
                          r"(?:found|states?|gives?|names?|shows?|says?)|could not (?:find|locate)|"
                          r"found (?:nothing|no)|nothing (?:was )?found|searched|looked (?:in|at|for|through))", re.I)
EDIT_LANES = ("updates", "newunits", "newplants", "applied", "entity")


def narrow_focus(index):
    """The index's `focus` when build_state_brief.py built a narrow batch (one step of the
    checklist, such as `data_centers`), else None."""
    return (index.get("focus") or None) if isinstance(index, dict) else None


def gate_validation(index, lanes, vpath=None, allow_stale=False, now=None, applied=None,
                    export=None, unfiltered_csv=None):
    """Every validation report item (brief tasks with check 7, plus the fix and
    person items in the current validation file) needs a record carrying check 7
    on that unit, a sibling, or for a whole-plant item the plant. An answer the
    human already typed into the database (a record moved to applied_in_db.json)
    still counts. An undated status step is also held to gate_timeline, which wants that
    step's own date. No item on a gas or oil unit is optional (Baird 2026-11-06).
    Each item needs its own answer: when a unit has items on more than one topic, a
    record on one topic does not answer the other (Baird 2026-12-23). A narrow or
    discovery batch answers for every plant already in GEM that it stages an edit or a
    new unit on. `export` and `unfiltered_csv` are unused. Returns (offenders, info)."""
    from validation_report import describe, error_topic, speaks_to
    out, info = [], []
    lanes = dict(lanes or {})
    if applied:
        lanes["applied"] = list(applied)
    touched = None                                # None: every plant of the scope
    if (index.get("mode") or "update") != "update" or narrow_focus(index):
        touched = {rec.get("gem_plant_id") for lane, _, rec in iter_records(lanes)
                   if lane in ("updates", "newunits") and rec.get("gem_plant_id")}
        if not touched:
            return out, ["skipped: not a full update batch, and it changes no plant already in GEM"]
        info.append(f"not a full update batch: checked on the {len(touched)} plants it changes")
    wanted = {}                                   # (pid, uid or None) -> text
    items, answers = {}, []                       # today's errors by place; the check 7 records that answer
    for p in index["plants"]:
        pid = p["plant_id"]
        if touched is not None and pid not in touched:
            continue
        for uid, tasks in (p.get("tasks") or {}).items():
            for t in tasks:
                if 7 in (t.get("checks") or []):
                    wanted.setdefault((pid, uid), t.get("text", "")[:90])
        for t in p.get("plant_tasks") or []:
            if 7 in (t.get("checks") or []):
                wanted.setdefault((pid, None), t.get("text", "")[:90])
    vpath = Path(vpath) if vpath else validation_file(index)
    if not vpath.exists():
        out.append((vpath.name, "no validation report file; run validation_report.py "
                    "for this scope (checklist row 7)"))
    else:
        data = json.loads(vpath.read_text(encoding="utf-8"))
        info.append(f"validation report {vpath.name} read {data.get('read', '?')}")
        try:
            read = datetime.datetime.fromisoformat(data.get("read", ""))
            age = ((now or datetime.datetime.now(read.tzinfo)) - read).total_seconds() / 3600
        except (TypeError, ValueError):
            age = None
        if age is None or age > EXPORT_MAX_AGE_HOURS:
            msg = (f"{vpath.name} is {'of unknown age' if age is None else f'{age / 24:.1f} days old'}; "
                   "rerun validation_report.py so items added since are answered")
            if allow_stale:
                info.append("warning: " + msg)
            else:
                out.append((vpath.name, msg))
        fresh = age is not None and age <= EXPORT_MAX_AGE_HOURS
        live = {(e["plant_id"], e.get("unit_id")) for e in data.get("errors", [])}
        live_plants = {pid for pid, _ in live}
        if fresh:
            # A brief task from an older report that today's report no longer lists, on a
            # unit (or plant) with an edit already typed into the database, was cleared there.
            typed_units = {r.get("gem_unit_id") for r in lanes.get("applied") or []}
            typed_plants = {r.get("gem_plant_id") for r in lanes.get("applied") or []}
            gone = [k for k in wanted
                    if (k not in live if k[1] else k[0] not in live_plants)
                    and (k[1] in typed_units if k[1] else k[0] in typed_plants)]
            for k in gone:
                del wanted[k]
            if gone:
                names = ", ".join(f"{p}:{u or 'plant'}" for p, u in gone)
                info.append(f"{len(gone)} brief validation items no longer in today's report "
                            f"(cleared in the database): {names}")
        for e in data.get("errors", []):
            if e.get("kind") in ("fix", "person") and (touched is None or e["plant_id"] in touched):
                items.setdefault((e["plant_id"], e.get("unit_id")), []).append(e)
                wanted.setdefault((e["plant_id"], e.get("unit_id")),
                                  f"{e.get('kind')}: {e.get('item', '')} {e.get('message', '')}"[:90])
    edit_units, edit_plants = set(), set()        # cleared by an edit
    nf_units, nf_plants = set(), set()            # a question that says nothing was found
    seen_units, seen_plants = set(), set()        # any check 7 record
    for lane, _, rec in iter_records(lanes):
        if 7 not in (rec.get("checks") or []):
            continue
        text = " ".join(str(rec.get(k) or "") for k in PROSE_KEYS)
        units = {rec.get("gem_unit_id")} | set(rec.get("sibling_unit_ids") or [])
        pid = rec.get("gem_plant_id")
        seen_plants.add(pid)
        seen_units |= units
        if lane in EDIT_LANES and (rec.get("fields") or rec.get("proposed_value")
                                   or rec.get("milestones") or lane == "applied"):
            edit_plants.add(pid)
            edit_units |= units
            answers.append((pid, units, rec))
        elif NOT_FOUND_RE.search(text):
            answers.append((pid, units, rec))
            nf_plants.add(pid)
            nf_units |= units
    for (pid, uid), text in sorted(wanted.items(), key=lambda kv: (kv[0][0], kv[0][1] or "")):
        if uid:
            ok = uid in edit_units or uid in nf_units
            seen = uid in seen_units
        else:
            ok = pid in edit_plants or pid in nf_plants
            seen = pid in seen_plants
        if ok:
            here = items.get((pid, uid), [])
            if len({error_topic(e) for e in here}) > 1:
                recs = [r for p, us, r in answers if p == pid and (uid is None or uid in us)]
                missed = {}
                for e in here:
                    if not any(speaks_to(r, e) for r in recs):
                        missed.setdefault(describe(e), None)
                if missed:
                    out.append((f"{pid}:{uid or 'plant'}", "another item here is answered, but not this: " + " ".join(missed)))
            continue
        if seen:
            out.append((f"{pid}:{uid or 'plant'}",
                        f"answered only by a question that does not say what was searched; stage the "
                        f"fix as an edit with its source, or say where you looked and that it was not "
                        f"found: {text}"))
        else:
            out.append((f"{pid}:{uid or 'plant'}", f"no record with check 7 answers: {text}"))
    info.append(f"validation items to answer: {len(wanted)}")
    return out, info


def gate_timeline(batch, index, lanes, vpath=None, allow_stale=False, applied=None):
    """Every step of a unit's status history carries a date (Baird 2026-12-22, after Enchanted
    Rock El Paso and Elk Station ELK4). A step the database holds with no year needs a staged
    milestone for that same status, or a question with `timeline_step` naming it that says where
    the date was looked for. A newer status, a Status Detail line or any other check 7 record
    does not answer it. A batch that takes a unit to construction or operating also needs the
    step before it. The steps come from the `timelines` key validation_report.py writes; batches
    of the same scope (us-il, us-il-val) answer together. Returns (offenders, info)."""
    from timeline_gaps import find_gaps, load_lanes as staged_lanes
    if (index.get("mode") or "update") != "update":
        return [], ["skipped: not an update batch"]
    if narrow_focus(index):
        return [], [f"skipped: narrow batch ({narrow_focus(index)}); the statewide batch answers this"]
    vpath = Path(vpath) if vpath else validation_file(index)
    data = json.loads(vpath.read_text(encoding="utf-8")) if vpath.exists() else {}
    if "timelines" not in data:
        msg = f"{vpath.name} holds no status timelines; rerun validation_report.py for this scope"
        return ([], ["warning: " + msg]) if allow_stale else ([(vpath.name, msg)], [])
    every = {k: list(v) for k, v in (lanes or {}).items()}
    every.setdefault("applied", []).extend(applied or [])
    batch, info = Path(batch), []
    where = index.get("where") or {}
    for other in sorted(batch.parent.glob("*/briefs/_index.json")):
        d = other.parent.parent
        if d == batch or not (d.name.startswith(batch.name + "-") or batch.name.startswith(d.name + "-")):
            continue
        w = json.loads(other.read_text(encoding="utf-8")).get("where") or {}
        if (w.get("kind"), w.get("name")) != (where.get("kind"), where.get("name")):
            continue
        for lane, recs in staged_lanes(d / "staging").items():
            every.setdefault(lane, []).extend(recs)
        info.append(f"answers in {d.name} count too")
    out = []
    for g in find_gaps(data["timelines"], every, NOT_FOUND_RE):
        why = ("is in the database with no date" if g["kind"] == "undated"
               else f"is missing below the staged {g['staged_status']} status")
        out.append((f"{g['plant_id']}:{g['unit_id']}",
                    f"{g['plant_name']} unit {g['unit_name']}: the {g['step']} step {why}; stage a "
                    f"milestones entry for {g['step']}, or a question with timeline_step "
                    f"\"{g['step']}\" that says where the date was looked for"))
    return out, info


GB_GRID_REGISTER_RE = re.compile(r"api\.neso\.energy/.*tec-register|neso\.energy/data-portal/transmission-entry-capacity", re.I)
BUILT_STATUSES = {"operating", "mothballed", "retired"}


def gate_grid_register_only(lanes):
    """A new plant not yet built that rests on the GB transmission register alone."""
    out = []
    for i, rec in enumerate(lanes.get("newplants") or []):
        urls = set(ref_urls(rec))
        for u in rec.get("units") or []:
            urls |= set(ref_urls(u))
        urls = {u for u in urls if "google.com/maps" not in u}
        if not urls or not all(GB_GRID_REGISTER_RE.search(u) for u in urls):
            continue
        statuses = {str((u.get("fields") or {}).get("Status", "")).strip().lower()
                    for u in rec.get("units") or []}
        if statuses and statuses <= BUILT_STATUSES:
            continue
        out.append((rid_of(rec, "newplants", i),
                    f"{rec.get('plant_name', '')}: every source is the GB transmission register, which "
                    "shows a grid agreement, not a project; find a planning record, permit, developer "
                    "page or news report, or make it a watch item"))
    return out


def gate_lead_only(lanes):
    import miso_queue
    out = []
    for lane, rid, rec in iter_records(lanes, VALUE_LANES):
        for u in sorted(set(ref_urls(rec))):
            d = is_lead_only(u)
            if d and miso_queue.has_primary(u, ref_urls(rec)):
                continue        # the readable copy of a MISO row whose own MISO link is cited beside it (Baird 2026-12-24)
            if d:
                out.append((rid, f"{d} is a lead site, so this value stays yellow: cite the "
                                 f"primary document it points to (a queue file, a permit, a "
                                 f"filing, a press release) if one exists: {u[:100]}"))
    return out


BACKUP_ONLY_RE = re.compile(r"\b(?:backup only|backup generators only|emergency generators only|"
                            r"emergency diesel|standby generators)\b", re.I)


def chase_hits(text):
    """The phrases in one note that say it was left unresearched. "backup only"
    and its kin count only when the note gives no summed MW figure."""
    t = URL_RE.sub("", str(text or ""))
    hits = {m.group(0).strip().lower() for m in CHASE_RE.finditer(t) if m.group(0).strip()}
    if not MW_FIGURE_RE.search(t):
        hits |= {m.group(0).strip().lower() for m in BACKUP_ONLY_RE.finditer(t)}
    return sorted(hits)


# A memo that hands the search to someone else or admits a record set was not
# read. The Illinois permit memo of 2026-10-21 said "a person could request
# these" of construction permits that were on the agency's own document system.
MEMO_GIVEUP_RE = re.compile(r"\b(?:a (?:person|researcher|human) could (?:request|ask for|obtain)|could be requested|"
                            r"available (?:on|by|upon) request|by request from|"
                            r"(?:found|has|have|there is|there was) no public copy|not used as a source|"
                            r"(?:was|were) not (?:read|opened|downloaded|searched)|could not be (?:read|opened|searched)|"
                            r"would (?:need|require) a (?:records?|FOIA) request)\b", re.I)


# A memo line that reports what an earlier run left undone is the audit doing its
# job (the memo then closes the gaps); a scope statement ("emergency-only sets are
# out of scope") is a rule, not a give-up. Neither is flagged in a memo.
MEMO_QUOTE_RE = re.compile(r"\b(?:original|earlier|first|previous|prior|2026-\d\d-\d\d) (?:pass|run|batch|sweep)\b"
                           r"|\bits (?:own )?log says\b|\bnote repeats this\b", re.I)
MEMO_SKIP_PHRASES = ("out of scope", "outside scope", "outside the scope", "outside this scope",
                     "beyond scope", "beyond the scope")


def memo_giveup_hits(path):
    """(line number, phrase) for every give-up phrase in one audit memo."""
    hits = []
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return hits
    for n, line in enumerate(lines, 1):
        t = URL_RE.sub("", line)
        if MEMO_QUOTE_RE.search(t):
            continue
        found = {m.group(0).strip().lower() for m in MEMO_GIVEUP_RE.finditer(t)}
        found |= {m.group(0).strip().lower() for m in CHASE_RE.finditer(t) if m.group(0).strip()}
        for phrase in sorted(found):
            if phrase.startswith(MEMO_SKIP_PHRASES) or any(k in phrase for k in ("scope",)):
                continue
            hits.append((n, phrase))
    return hits


def gate_chase_memos(batch):
    """Audit memos (batches/<tag>/audit/*.md) that say a source was noticed and
    left: a permit set a person could request, a copy nobody looked for, a
    register not read. Each is a search the batch still owes."""
    out = []
    audit = Path(batch) / "audit"
    if not audit.is_dir():
        return out
    for path in sorted(audit.glob("*.md")):
        for n, phrase in memo_giveup_hits(path):
            out.append((f"audit/{path.name}:{n}", f"the memo says the search stopped ({phrase!r}). Read the "
                                                   "record system now (the scope's harvest_permits.py or a "
                                                   "search by name), then rewrite the line to say what was read"))
    return out


def gate_chase(lanes, coverage=None):
    out = []
    for lane, rid, rec in iter_records(lanes):
        for key in PROSE_KEYS:
            hits = chase_hits(rec.get(key))
            if hits:
                out.append((rid, f"{key} says it was not chased ({'; '.join(repr(h) for h in hits)}). "
                                 "Research it now and stage what you find, or say what you "
                                 "searched and did not find"))
    for sid, e in (coverage or {}).items():
        for key in ("how", "found", "note"):
            hits = chase_hits(e.get(key))
            if hits:
                out.append((f"coverage.json:{sid}", f"{key} says it was not chased "
                                                    f"({'; '.join(repr(h) for h in hits)})"))
    return out


# ------------------------------------------------ statewide source coverage ---

def load_coverage_file(batch):
    """<batch>/coverage.json as {source id: entry}. Accepts {"sources": {...}} or a
    list of entries with an `id`. Returns (entries, ids_followup, error)."""
    p = Path(batch) / "coverage.json"
    if not p.exists():
        return None, {}, f"{p.name} is missing: the statewide agent writes it (one entry per source id)"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        return None, {}, f"{p.name} does not parse: {e}"
    if isinstance(data, list):
        data = {"sources": data}
    src = data.get("sources") if isinstance(data, dict) else None
    if isinstance(src, list):
        src = {e.get("id"): e for e in src if isinstance(e, dict)}
    if not isinstance(src, dict):
        return None, {}, f'{p.name} needs a "sources" object keyed by source id'
    fol = data.get("ids_followup") or {}
    if isinstance(fol, list):
        fol = {str(e.get("eia_id")): e for e in fol if isinstance(e, dict)}
    return {k: v for k, v in src.items() if isinstance(v, dict)}, fol, ""


def coverage_list_path(batch, coverage_dir=None):
    """scopes/<tag>/coverage.json (an older docs/coverage/<tag>.json is read for one
    cycle); with coverage_dir, <coverage_dir>/<tag>.json (tests)."""
    if coverage_dir:
        return Path(coverage_dir) / f"{Path(batch).name}.json"
    return scope_coverage(Path(batch).name)


PROOF_FROM = "2026-11-04"   # searched entries in batches assembled from this date on carry read and date
DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def proof_strict(lanes_meta, flag=False):
    """The read-proof part of statewide-coverage is hard for a batch assembled from
    PROOF_FROM on (any lane's `generated`), or under --strict-proof."""
    if flag:
        return True
    gen = max((str((m or {}).get("generated") or "")[:10] for m in (lanes_meta or {}).values()), default="")
    return gen >= PROOF_FROM


def gate_source_coverage(batch, index, coverage_dir=None, strict_proof=False):
    """Scope-wide sources that must be searched (scopes/<tag>/coverage.json) against
    what the scope-wide agent recorded in <batch>/coverage.json. A US state and a
    country are held to the same list (Baird 2026-10-30). With strict_proof a
    searched entry must also show what was read (`read`, a list) and when
    (`date`). Returns (offenders, info)."""
    if narrow_focus(index):
        return [], [f"skipped: narrow batch ({narrow_focus(index)}); the statewide batch searches the source list"]
    lp = coverage_list_path(batch, coverage_dir)
    if not lp.exists():
        shown = lp.name if coverage_dir else str(lp.relative_to(SCRIPTS.parent))
        return [(shown, f"no scope source list: write {shown} "
                          "(id, name, url, what for each source) before the batch runs")], []
    try:
        wanted = json.loads(lp.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        return [(lp.name, f"the source list does not parse: {e}")], []
    # the country's capacity auction results (capacity_auctions.py, copied into the index by
    # build_state_brief.py) are a source to search too, unless the scope list already names it
    auction = (index.get("capacity_auctions") or {}).get("source")
    if auction and auction.get("id") not in {w.get("id") for w in wanted}:
        wanted = list(wanted) + [auction]
    entries, _, err = load_coverage_file(batch)
    if entries is None:
        return [("coverage.json", err)], [f"sources to search: {len(wanted)}"]
    out = []
    for w in wanted:
        sid = w.get("id")
        e = entries.get(sid)
        if e is None:
            out.append((sid, f"not recorded in coverage.json: {w.get('name')} ({w.get('url')})"))
            continue
        status = re.sub(r"[\s-]+", "_", ws(e.get("status")).lower())
        how, found, access = ws(e.get("how")), ws(e.get("found")), ws(e.get("access"))
        if status == "searched":
            if not how:
                out.append((sid, "searched but `how` is empty: name the script or the pages read"))
            if not found:
                out.append((sid, "searched but `found` is empty: say what turned up, or that nothing did"))
            if strict_proof:
                read = e.get("read")
                if not (isinstance(read, list) and any(ws(r) for r in read)):
                    out.append((sid, "searched without proof: `read` must list the addresses or harvest "
                                     "files that were actually opened"))
                if not DATE_RX.match(ws(e.get("date"))):
                    out.append((sid, "searched without a `date` (YYYY-MM-DD) saying when it was read"))
        elif status == "blocked":
            if not (re.search(r"fetch\.py|access_audit", access, re.I)
                    and re.search(r"wayback|web\.archive|archive", access, re.I)):
                out.append((sid, "blocked without an access record: `access` must say what fetch.py "
                                 "returned and what the Wayback lookup found"))
            elif EXCUSE.search(access):
                out.append((sid, "the access note gives a form, a script or paging as the reason; "
                                 "none of those stops a person"))
        else:
            out.append((sid, f"status {e.get('status')!r}: every listed source must be searched "
                             f"({w.get('name')})"))
    listed = {w.get("id") for w in wanted}
    info = [f"sources to search: {len(wanted)}",
            f"extra ids in coverage.json: {sorted(set(entries) - listed) or 'none'}"]
    if not strict_proof:
        info.append("advisory: read and date not required (batch assembled before the proof rule; "
                    "--strict-proof makes them hard)")
    return out, info


def gate_access_proof(batch, index, coverage_dir=None, now=None):
    """access_check.py proved every listed source before the sweep (see the module
    docstring). Returns (offenders, info)."""
    from access_check import MAX_AGE_DAYS, PROOF_FILE, age_days
    if narrow_focus(index):
        return [], [f"skipped: narrow batch ({narrow_focus(index)}); the statewide batch proves the source list"]
    lp = coverage_list_path(batch, coverage_dir)
    if not lp.exists():
        return [], ["no scope source list; statewide-coverage reports it"]
    try:
        wanted = json.loads(lp.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return [], ["the source list does not parse; statewide-coverage reports it"]
    pf = Path(batch) / PROOF_FILE
    tag = Path(batch).name
    if not pf.exists():
        return [(PROOF_FILE, f"missing: run `python scripts/access_check.py --scope {tag}` before the sweep")], []
    try:
        proof = json.loads(pf.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        return [(PROOF_FILE, f"does not parse: {e}")], []
    out, info = [], []
    age = age_days(str(proof.get("checked") or ""), now)
    if age is None:
        out.append((PROOF_FILE, "has no `checked` time stamp"))
    elif age > MAX_AGE_DAYS:
        out.append((PROOF_FILE, f"is {age:.0f} days old (over {MAX_AGE_DAYS}): run access_check.py again"))
    sources = proof.get("sources") or {}
    walls = []
    for w in wanted:
        sid = w.get("id")
        r = sources.get(sid)
        if not isinstance(r, dict):
            out.append((sid, f"not in {PROOF_FILE}: run `access_check.py --scope {tag} --only {sid}`"))
            continue
        if r.get("ok"):
            continue
        wall = ws(w.get("human_wall") or r.get("human_wall"))
        if wall:
            walls.append(f"{sid}: {wall}")
            continue
        out.append((sid, f"not proven ({r.get('reason') or 'no reason recorded'}; route {r.get('route') or '?'}): "
                         "fix the route, name a real document as `proof.sample`, or say in `human_wall` "
                         "what a person must do"))
    info.append(f"proven: {sum(1 for r in sources.values() if isinstance(r, dict) and r.get('ok'))} of {len(wanted)}"
                + (f", checked {str(proof.get('checked'))[:16]}" if proof.get("checked") else ""))
    info += [f"person needed: {w}" for w in walls]
    return out, info


ACCESS_LEDGER_FROM = "2026-12-10"   # batches assembled from this date on must carry a complete access ledger


def access_ledger_strict(lanes_meta, flag=False):
    """The access-ledger gate is hard for a batch assembled from ACCESS_LEDGER_FROM on (any
    lane's `generated`), or under --strict-access-ledger."""
    if flag:
        return True
    gen = max((str((m or {}).get("generated") or "")[:10] for m in (lanes_meta or {}).values()), default="")
    return gen >= ACCESS_LEDGER_FROM


def gate_access_ledger(batch, index, coverage_dir=None):
    """scopes/<tag>/access_ledger.json (written by access_ledger.py) exists, is not more than a
    day older than the newest file in the batch's staging, lists every source of the scope's
    list in one of its three sections, and gives every could-not-open row every route that
    applies. Returns (offenders, info)."""
    import access_ledger as al
    if narrow_focus(index):
        return [], [f"skipped: narrow batch ({narrow_focus(index)}); the statewide batch carries the ledger"]
    tag = Path(batch).name
    lp = scope_dir(tag) / al.LEDGER_JSON
    shown = f"scopes/{scope_base(tag)}/{al.LEDGER_JSON}"
    if not lp.exists():
        return [(shown, f"missing: run `python scripts/access_ledger.py --scope {tag}`")], []
    try:
        led = json.loads(lp.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        return [(shown, f"does not parse: {e}")], []
    out, info = [], []
    staging = Path(batch) / "staging"
    newest = max((p.stat().st_mtime for p in staging.glob("**/*") if p.is_file()), default=None) if staging.is_dir() else None
    try:
        made = datetime.datetime.fromisoformat(str(led.get("generated"))).timestamp()
    except ValueError:
        made = lp.stat().st_mtime
    if newest is not None and newest - made > 86400:
        out.append((shown, "is more than a day older than the newest staging file: run access_ledger.py again"))
    listed = set()
    for sec in al.SECTIONS:
        for r in led.get(sec) or []:
            if r.get("source_id"):
                listed.add(r["source_id"])
    lcp = coverage_list_path(batch, coverage_dir)
    wanted = None
    if lcp.exists():
        try:
            wanted = json.loads(lcp.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            wanted = None
    for w in wanted or []:
        if w.get("id") not in listed:
            out.append((w.get("id"), f"in no section of the ledger: {w.get('name')} ({w.get('url')})"))
    for r in led.get("could_not_open") or []:
        miss = al.missing_routes(r.get("routes_tried") or [], bool(r.get("portal")))
        if miss:
            out.append((r.get("source_id") or r.get("address"),
                        "could not open, but these routes are not recorded: " + ", ".join(miss)
                        + " (record each with access_ledger.py --add, or mark it `na` with the reason)"))
    s = led.get("summary") or {}
    info.append(f"opened {s.get('opened', 0)}, in part {s.get('partial', 0)}, could not open {s.get('could_not_open', 0)}")
    return out, info


LOCAL_RECORDS_HOW =re.compile(r"every (?:lead|site|project|in-development)|each (?:lead|site|project)", re.I)
LOCAL_RECORDS_FROM = "2026-11-04"   # watch items in batches assembled from this date on must show it
# Words that show a city, county or township record was opened, not only state or news sources.
LOCAL_RECORD_RE = re.compile(
    r"\b(?:city|county|township|parish|village|borough|town|municipal)\b.{0,60}?"
    r"\b(?:planning|zoning|council|commission(?:ers)?|board|supervisors|packet|agenda|minutes|"
    r"staff report|permit|ordinance|records?)\b"
    r"|\b(?:planning|zoning) (?:commission|board|department|office|staff|records?|file|case|hearing)\b"
    r"|\brezon\w*|\bplat\b|\b(?:conditional|special) use\b|\bdevelopment agreement\b"
    r"|\bsite plan\b|\bstaff report\b|\btax abatement\b|\bPILOT agreement\b", re.I)
LOCAL_CASES = ("no_generation", "unverified", "under_threshold")   # a plan option has no site to look up


def local_records_strict(lanes_meta, flag=False):
    """The local-records gate is hard for a batch whose monitor lane was assembled from
    LOCAL_RECORDS_FROM on, or under --strict-local-records."""
    if flag:
        return True
    meta = (lanes_meta or {}).get("monitor") or {}
    return str(meta.get("generated") or "")[:10] >= LOCAL_RECORDS_FROM


def gate_local_records(lanes, batch):
    """City and county records are always opened (Baird 2026-11-03, after Project Fighting
    Pike in Williston sat on the North Dakota watch list as "no generation named" while the
    city's own planning staff report named 25 diesel backup generators per building). A
    watch item for a project GEM lacks, held for no generation named, nothing verified,
    no commitment or under the threshold, says which city or county planning, zoning or
    council record was read and what it showed. So does a data center answered
    no_generators, nothing_found or not_data_center in coverage.json."""
    out = []
    for lane, rid, rec in iter_records(lanes, ("monitor",)):
        if rec.get("monitor_kind") != "new_to_tracker" and not rec.get("lead_for"):
            continue
        if rec.get("watch_case") not in LOCAL_CASES:
            continue
        text = " ".join(str(rec.get(k) or "") for k in PROSE_KEYS + ("item",))
        text += " " + " ".join(str(v.get("note") or "") + " " + str(v.get("url") or "")
                               for v in rec.get("verifications") or [] if isinstance(v, dict))
        if not LOCAL_RECORD_RE.search(text):
            out.append((rid, f"watch_case {rec.get('watch_case')} with no city or county record "
                             "named: open the planning, zoning and council records of the city "
                             "and county where it sits (agendas, staff reports, packets, minutes, "
                             "rezonings, plats, use permits) and say in the note what they showed"))
    for sid, a in load_data_centers_coverage(batch).items():
        if ws(a.get("decision")).lower() in DC_CLOSE_WITH_NOTE and not LOCAL_RECORD_RE.search(
                ws(a.get("note")) + " " + ws(a.get("source"))):
            out.append((f"data_centers:{sid}", f"{a.get('decision')} with no city or county "
                                               "record named: say which planning, zoning or "
                                               "council records were opened and what they showed"))
    return out


PERMIT_RECORD_HOW = re.compile(r"harvest_\w+\.py|by name|by facility name|every (gem )?plant|each (gem )?plant", re.I)


def gate_permit_system(batch, coverage_dir=None):
    """The scope's source list names its complete permit record system: an entry with
    `role` "permit_record" whose `what` names the harvester that reads it or says it is
    searched by name for every GEM plant and every lead. A notice feed alone fails: it
    lists only permits that went to public notice, and a small construction permit (a
    data center's engine fleet) never does. A `gap` sentence of at least 40 characters
    records what the system does not expose online and what covers it. Runs on every
    batch of the scope, narrow ones included. Returns (offenders, info)."""
    lp = coverage_list_path(scope_base(Path(batch).name), coverage_dir)
    shown = lp.name if coverage_dir else str(lp.relative_to(SCRIPTS.parent))
    if not lp.exists():
        return [(shown, "no scope source list, so no permit record system is named: write it "
                        "with a `role` \"permit_record\" entry before the batch runs")], []
    try:
        wanted = json.loads(lp.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        return [(shown, f"the source list does not parse: {e}")], []
    records = [w for w in wanted if ws(w.get("role")).lower() == "permit_record"]
    notices = [w.get("id") for w in wanted if ws(w.get("role")).lower() == "permit_notices"]
    if not records:
        why = (f"only a public notice feed is named ({', '.join(notices)}); it lists the permits "
               "that went to notice, and a small construction permit never does. "
               if notices else "")
        return [(shown, f"no entry with `role` \"permit_record\": {why}name the system that holds "
                        "every permit in this scope (the one a permit number can be looked up "
                        "in), with a `what` that names its harvester or says it is searched by "
                        "name for every GEM plant and every lead")], []
    out = []
    local = [w for w in wanted if ws(w.get("role")).lower() == "local_records"]
    if not local:
        out.append((shown, "no entry with `role` \"local_records\": name the city and county "
                           "planning and zoning records (agendas, staff reports, packets, minutes, "
                           "rezonings, plats, conditional or special use permits, development "
                           "agreements, tax abatements), with a `what` that says they are opened "
                           "for every lead and every in-development plant (Baird 2026-11-03)"))
    for w in local:
        if not LOCAL_RECORDS_HOW.search(ws(w.get("what"))):
            out.append((w.get("id") or shown, "`what` must say the local records are opened for "
                                              "every lead and every in-development plant"))
    for w in records:
        sid = w.get("id") or shown
        if not ws(w.get("url")):
            out.append((sid, "permit_record entry has no url"))
        if not PERMIT_RECORD_HOW.search(ws(w.get("what"))):
            out.append((sid, "`what` must name the harvester (scopes/<tag>/harvest_*.py) that reads "
                             "the record system, or say it is searched by name for every GEM "
                             "plant and every lead"))
        if "gap" in w and len(ws(w.get("gap"))) < 40:
            out.append((sid, "`gap` must say in a sentence what the system does not expose "
                             "online and what covers it"))
    info = [f"permit record system: {', '.join(w.get('id') or '?' for w in records)}"
            + (f"; notice feed: {', '.join(notices)}" if notices else "")
            + (f"; local records: {', '.join(w.get('id') or '?' for w in local)}" if local else "")]
    return out, info


# ------------------------------------------------ data center backup fleets ---

DC_NEEDS_ANSWER = ("at_threshold", "unknown_capacity", "no_documents", "in_gem")
DC_DECISIONS = ("add", "already_in_gem", "update", "below_threshold", "no_generators",
                "not_data_center", "nothing_found")
# a site the harvester could not size may be closed with a number, a reason, or a search record;
# a fleet it summed at the threshold may not
DC_CLOSE_WITH_NUMBER = ("below_threshold",)
DC_CLOSE_WITH_NOTE = ("no_generators", "not_data_center", "nothing_found")


def load_data_centers_coverage(batch):
    """The `data_centers` object of <batch>/coverage.json as {site_id: entry}."""
    p = Path(batch) / "coverage.json"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {}
    dc = data.get("data_centers") if isinstance(data, dict) else None
    if isinstance(dc, list):
        dc = {e.get("site_id"): e for e in dc if isinstance(e, dict)}
    return {k: v for k, v in (dc or {}).items() if isinstance(v, dict)}


def gate_data_centers(index, lanes, batch, permits_dir=None, applied=None):
    """Every data center site that data_center_fleets.py found at the threshold, with
    unknown capacity, with no document on record, or already in GEM is answered in
    coverage.json under `data_centers` (scopes/<tag>/work/permits/_data_centers.json; the tag
    is the batch folder name). An at-threshold fleet is an add or already in GEM. A
    site the harvester could not size may also be closed below_threshold with the
    summed nameplate the researcher found, or no_generators / not_data_center /
    nothing_found with a note saying what was read or searched. Returns (offenders,
    info). A missing file is a warning, not a failure."""
    tag = Path(batch).name
    p = Path(permits_dir or scope_permits(tag)) / "_data_centers.json"
    if not p.exists():
        return [], [f"warning: {p.name} not found for {tag}; run data_center_fleets.py so "
                    "backup engine fleets at data centers are checked"]
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        return [(p.name, f"does not parse: {e}")], []
    sites = data.get("sites") or []
    answers = load_data_centers_coverage(batch)
    lanes = dict(lanes or {})
    if applied:
        lanes["applied"] = list(applied)
    rids = {rec.get("record_id") for lane in ("newplants", "newunits", "applied")
            for rec in lanes.get(lane, []) if rec.get("record_id")}
    all_rids = {rec.get("record_id") for _, _, rec in iter_records(lanes) if rec.get("record_id")}
    companions = {}
    out, need, disputed = [], 0, []
    for s in sites:
        verdict, sid = s.get("verdict"), s.get("site_id")
        if verdict not in DC_NEEDS_ANSWER:
            continue
        need += 1
        label = f"{s.get('name') or sid} ({verdict}, {s.get('summed_nameplate_mw')} MW)"
        a = answers.get(sid)
        if not a:
            out.append((f"data_centers:{sid}", f"{label} has no entry under data_centers in "
                                               "coverage.json: add the plant, or record why not"))
            continue
        dec = ws(a.get("decision")).lower()
        if dec not in DC_DECISIONS:
            out.append((f"data_centers:{sid}", f"decision {a.get('decision')!r} is not one of "
                                               f"{', '.join(DC_DECISIONS)}"))
        elif dec == "below_threshold" and verdict == "at_threshold" and hand_count_ok(a, data):
            disputed.append(f"{s.get('name') or sid}: harvester {s.get('summed_nameplate_mw')} MW, "
                            f"permit read by hand {a.get('summed_nameplate_mw')} MW")
        elif dec in DC_CLOSE_WITH_NUMBER + DC_CLOSE_WITH_NOTE and verdict == "at_threshold":
            out.append((f"data_centers:{sid}", f"{label} cannot be {dec}: a fleet summed at the "
                                               "threshold is an add, or already in GEM, unless the "
                                               "answer lists every generator line of the permit "
                                               "(`fleet`, `source`, a note of 80 characters or more)"))
        elif dec in DC_CLOSE_WITH_NUMBER and not isinstance(a.get("summed_nameplate_mw"), (int, float)):
            out.append((f"data_centers:{sid}", f"{dec} must give `summed_nameplate_mw` as a number, "
                                               "the electrical nameplate the researcher added up"))
        elif dec in DC_CLOSE_WITH_NOTE and len(ws(a.get("note"))) < 40:
            out.append((f"data_centers:{sid}", f"{dec} needs a `note` saying what was read or searched "
                                               "and what it showed"))
        elif dec == "add" and ws(a.get("record_id")) not in rids:
            other = ws(a.get("batch"))
            if other and other not in companions:
                companions[other] = companion_add_rids(batch, other)
            if other and ws(a.get("record_id")) in companions[other]:
                continue
            where = f"batch {other}" if other else "the batch"
            out.append((f"data_centers:{sid}", "add must name the record_id of a newplants or "
                                               f"newunits record in {where}, not {a.get('record_id')!r}"
                                               + ("" if other else "; a record in a companion batch of "
                                                  "the same scope is named with `batch`")))
        elif dec in ("already_in_gem", "update") and not (
                ws(a.get("plant_id")) or ws(a.get("record_id"))):
            out.append((f"data_centers:{sid}", f"{dec} must name a plant_id or a record_id"))
        elif dec == "update" and ws(a.get("record_id")) and not ws(a.get("plant_id")) \
                and ws(a.get("record_id")) not in all_rids:
            out.append((f"data_centers:{sid}", f"update names record_id {a.get('record_id')!r}, "
                                               "which is not in the batch"))
    info = [f"data center sites needing an answer: {need} of {len(sites)}"]
    if disputed:
        info.append("harvester sums overruled by a hand count of the permit (fix data_center_fleets.py "
                    "parsing for these): " + "; ".join(disputed))
    return out, info


def companion_add_rids(batch, tag):
    """The record_ids of the newplants, newunits and applied records of a companion batch
    (a sibling folder of <batch>, such as the data center catch-up batch of the same scope)."""
    staging = Path(batch).parent / tag / "staging"
    out = set()
    for name in ("staged_newplants.json", "staged_newunits.json", "applied_in_db.json"):
        try:
            data = json.loads((staging / name).read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        for rec in data.get("records") or []:
            if isinstance(rec, dict) and rec.get("record_id"):
                out.add(rec["record_id"])
    return out


def hand_count_ok(answer, data):
    """A below_threshold answer on an at_threshold site stands only when it is auditable: `fleet`
    lists every generator line of the permit as {count, mw_each}, the lines add up to
    `summed_nameplate_mw`, that sum is under the scope threshold, `source` is the permit's
    address, and the note says what was read."""
    fleet = answer.get("fleet")
    total = answer.get("summed_nameplate_mw")
    if not isinstance(fleet, list) or not fleet or not isinstance(total, (int, float)):
        return False
    try:
        summed = sum(int(f["count"]) * float(f["mw_each"]) for f in fleet)
    except (KeyError, TypeError, ValueError):
        return False
    threshold = data.get("threshold_mw") or 50.0
    return (abs(summed - total) < 0.05 and total < threshold
            and ws(answer.get("source")).startswith("http") and len(ws(answer.get("note"))) >= 80)


# ------------------------------------------------ EIA plants missing from GEM ---

def ids_leads(index, batch, ids_file=None):
    """EIA plants of 50 MW or more that match_ids.py found in no GEM plant: from the
    index (build_state_brief.py --ids copies them), else from the ids file."""
    leads = index.get("ids_followup")
    if leads is None:
        p = Path(ids_file) if ids_file else None
        if p is None:
            w = index.get("where") or {}
            slug = w.get("slug") or (index.get("state") or "").lower().replace(" ", "-")
            p = work_dir() / (f"ids_{slug}.json" if w.get("kind") == "country" else f"ids_us-{slug}.json")
        if not p.exists():
            return None
        data = json.loads(p.read_text(encoding="utf-8"))
        leads = []
        for d in data.get("leads") or []:
            src = d.get("source")
            if src == "eia":
                m = re.search(r"\d+", d.get("ids", ""))
                rid = m.group(0) if m else ""
            elif src in ("eea", "entsoe"):
                rid = re.sub(r"^ENTSO-E:\s*", "", d.get("ids") or "")
            else:
                continue
            leads.append({"eia_id": rid, "register": REGISTER_LABEL[src], "name": d.get("name"),
                          "capacity_mw": d.get("capacity_mw"), "status": d.get("status")})
    return leads


REGISTER_LABEL = {"eia": "EIA plant", "eea": "EEA combustion plant", "entsoe": "ENTSO-E unit"}


def gate_ids_followup(index, lanes, batch, ids_file=None, applied=None):
    out, info = [], []
    kind = (index.get("where") or {}).get("kind", "state")
    if (index.get("mode") or "update") != "update" or kind not in ("state", "country"):
        return out, ["skipped: not a state or country update batch"]
    if narrow_focus(index):
        return out, [f"skipped: narrow batch ({narrow_focus(index)}); the statewide batch answers the EIA leads"]
    leads = ids_leads(index, batch, ids_file)
    if leads is None and kind == "country":
        return out, ["skipped: no match_registers.py file for this country"]
    if leads is None:
        return [("ids", "no match_ids.py file for this scope: run match_ids.py --state <State> "
                        "and rebuild the briefs with --ids")], []
    lanes = dict(lanes or {})
    if applied:
        lanes["applied"] = list(applied)
    texts = [json.dumps(rec, ensure_ascii=False).lower() for _, _, rec in iter_records(lanes)]
    _, fol, _ = load_coverage_file(batch)
    for d in leads:
        eid, name = str(d.get("eia_id") or ""), ws(d.get("name")).lower()
        reg = d.get("register") or "EIA plant"
        if reg == "EIA plant":
            idre = re.compile(rf"\b(?:eia\W{{0,12}}|plant\W{{0,3}}|eia_?){re.escape(eid)}\b", re.I) if eid else None
        else:
            idre = re.compile(re.escape(eid.lower()), re.I) if eid else None
        if any((idre and idre.search(t)) or (name and f'"{name}"' in t) for t in texts):
            continue
        a = fol.get(eid) or {}
        dec = ws(a.get("decision")).lower()
        label = f"{reg} {eid} {d.get('name')} ({d.get('capacity_mw')} MW, {d.get('status')})"
        if dec not in DECISIONS:
            out.append((f"{reg.split()[0]}:{eid}", f"{label} is missing from GEM and has no staged record and no "
                                      f"answer: stage it as a new plant, or record a decision in "
                                      f"coverage.json ids_followup ({', '.join(DECISIONS)}) with evidence"))
        elif not ws(a.get("evidence")):
            out.append((f"{reg.split()[0]}:{eid}", f"{label}: decision {dec} has no evidence text"))
        elif dec == "already_in_gem" and not ws(a.get("gem_plant_id")):
            out.append((f"{reg.split()[0]}:{eid}", f"{label}: already_in_gem needs the gem_plant_id it sits under"))
    info.append(f"register plants missing from GEM: {len(leads)}")
    return out, info


EXTERNAL_DECISIONS = DECISIONS + ("not_found",)


def gate_external_followup(index, lanes, batch, applied=None):
    """Every lead from a comparison with another database (external_compare.py, copied into the
    index as external_followup by build_state_brief.py --external) needs an answer: a staged
    record naming its record ID or plant name (for units missing at a GEM plant, a newunits record
    on that plant), or an `external_followup` entry in coverage.json keyed by the lead ID."""
    out, info = [], []
    leads = index.get("external_followup")
    if leads is None:
        return out, ["skipped: the briefs were not built with --external"]
    if narrow_focus(index):
        return out, [f"skipped: narrow batch ({narrow_focus(index)}); the full batch answers the comparison leads"]
    lanes = dict(lanes or {})
    if applied:
        lanes["applied"] = list(applied)
    texts = [json.dumps(rec, ensure_ascii=False).lower() for _, _, rec in iter_records(lanes)]
    unit_plants = {ws(rec.get("gem_plant_id") or rec.get("gem_location_id"))
                   for lane, _, rec in iter_records(lanes) if lane == "newunits"}
    p = Path(batch) / "coverage.json"
    try:
        cov = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except (ValueError, OSError):
        cov = {}
    answers = cov.get("external_followup") if isinstance(cov, dict) else None
    answers = answers if isinstance(answers, dict) else {}
    for d in leads:
        lid, name = ws(d.get("lead_id")), ws(d.get("name")).lower()
        recs = [ws(r).lower() for r in d.get("records") or [] if ws(r)]
        if d.get("kind") == "missing_unit" and ws(d.get("gem_plant_id")) in unit_plants:
            continue
        if any(any(r in t for r in recs) or (name and f'"{name}"' in t) for t in texts):
            continue
        a = answers.get(lid) or {}
        dec = ws(a.get("decision")).lower()
        label = f"{lid} {d.get('name')} ({d.get('capacity_mw')} MW, {d.get('status') or 'status not given'})"
        if dec not in EXTERNAL_DECISIONS:
            out.append((lid, f"{label} has no staged record and no answer: stage it, or record a decision "
                             f"in coverage.json external_followup ({', '.join(EXTERNAL_DECISIONS)}) with evidence"))
        elif not ws(a.get("evidence")):
            out.append((lid, f"{label}: decision {dec} has no evidence text"))
        elif dec == "already_in_gem" and not ws(a.get("gem_plant_id")):
            out.append((lid, f"{label}: already_in_gem needs the gem_plant_id it sits under"))
    info.append(f"comparison leads: {len(leads)}")
    return out, info


def gate_dedup(lanes, batch):
    out = []
    recs = [(rid_of(r, "newplants", i), r) for i, r in enumerate(lanes.get("newplants") or [])]
    if not recs:
        return out, ["no new plants in this batch"]
    p = Path(batch) / DEDUP_FILE
    if not p.exists():
        return [("dedup", f"{DEDUP_FILE} is missing: run dedup_check.py --batch {Path(batch).name}")], []
    checked = (json.loads(p.read_text(encoding="utf-8")).get("records") or {})
    try:
        answers = json.loads((Path(batch) / "coverage.json").read_text(encoding="utf-8")).get("dedup") or {}
    except (OSError, ValueError, AttributeError):
        answers = {}
    hits = 0
    for rid, rec in recs:
        e = checked.get(rid)
        if not e:
            out.append((rid, "not in dedup.json: rerun dedup_check.py"))
            continue
        if e.get("fingerprint") != fingerprint(rec):
            out.append((rid, "name, county, state or point changed after the duplicate check: rerun dedup_check.py"))
            continue
        if (e.get("wiki") or {}).get("status") != "ok":
            out.append((rid, "the gem.wiki search did not run: rerun dedup_check.py"))
        if not e.get("hits"):
            continue
        hits += 1
        a = answers.get(rid) or {}
        dec = ws(a.get("decision")).lower()
        if dec == "duplicate":
            out.append((rid, "answered duplicate: move the finding to the existing plant and drop this new plant"))
        elif dec != "not_a_duplicate":
            out.append((rid, f"{e['hits']} possible matches in dedup.md and no answer: add coverage.json "
                             "dedup entry with decision not_a_duplicate and evidence"))
        elif not ws(a.get("evidence")):
            out.append((rid, "decision not_a_duplicate has no evidence text"))
    return out, [f"new plants checked: {len(recs)}, with possible matches: {hits}"]


# ------------------------------------------------ interconnection queues ---

QUEUE_DECISIONS = ("add", "already_in_gem", "update", "watch", "withdrawn", "below_threshold",
                   "not_gas_or_oil", "other_state", "out_of_scope", "fuel_not_published")
QUEUE_CLOSE_WITH_EVIDENCE = ("withdrawn", "below_threshold", "not_gas_or_oil", "other_state",
                             "out_of_scope", "fuel_not_published")
QUEUE_MAX_AGE_DAYS = 7


def gate_queues(index, lanes, batch, applied=None, today=None, settings=None):
    """Every gas, oil or fuel-not-shown interconnection request of the state that is live
    and at the threshold (pull_queues.needs_answer) is answered in coverage.json under
    `queues`, keyed "MISO J3923"; every market in scopes/<tag>/queues.json was read in
    full, or read by hand and answered under "market <name>". US state batches only;
    narrow batches (one checklist step) skip it. Returns (offenders, info)."""
    from pull_queues import entry_key, needs_answer
    w = index.get("where") or {}
    if w.get("kind") != "state" or w.get("country") != "United States":
        return [], ["skipped: not a US state batch"]
    if narrow_focus(index):
        return [], [f"skipped: narrow batch ({narrow_focus(index)})"]
    tag = Path(batch).name
    settings_path = Path(settings) if settings else scope_dir(tag) / "queues.json"
    if not settings_path.exists():
        return [("queues", f"no queue settings for this state: write scopes/{tag}/queues.json "
                           "(markets, owners) and run pull_queues.py")], []
    markets = json.loads(settings_path.read_text(encoding="utf-8")).get("markets") or []
    hp = Path(batch) / "harvest" / "queues.json"
    if not hp.exists():
        return [("queues", f"harvest/queues.json is missing: run pull_queues.py --state "
                           f"{(w.get('postal') or '').upper()}")], [f"markets: {', '.join(markets)}"]
    data = json.loads(hp.read_text(encoding="utf-8"))
    st = (w.get("postal") or "").upper()
    if "needs_answer" not in data:
        return [("queues", f"harvest/queues.json was written by an older script: rerun "
                           f"pull_queues.py --state {st}")], []
    out = []
    today = today or datetime.date.today()
    try:
        age = (today - datetime.date.fromisoformat(str(data.get("generated")))).days
    except ValueError:
        age = None
    if age is None or age > QUEUE_MAX_AGE_DAYS:
        out.append(("queues", f"harvest/queues.json is from {data.get('generated')}, more than "
                              f"{QUEUE_MAX_AGE_DAYS} days old: rerun pull_queues.py --state {st}"))
    try:
        answers = json.loads((Path(batch) / "coverage.json").read_text(encoding="utf-8")).get("queues") or {}
    except (OSError, ValueError, AttributeError):
        answers = {}
    sources = data.get("sources") or []
    for m in markets:
        if not any(s_.get("market") == m for s_ in sources):
            out.append((f"market {m}", "listed in the queue settings but not in harvest/queues.json: "
                                       f"rerun pull_queues.py --state {st}"))
    for s_ in sources:
        name = s_.get("name") or s_.get("market")
        if s_.get("short"):
            out.append((name, f"only {s_.get('rows_read')} rows, fewer than {s_.get('min_rows')}: "
                              "the download broke, rerun pull_queues.py"))
        elif not s_.get("reached"):
            a = answers.get(f"market {s_.get('market')}") or {}
            if ws(a.get("decision")).lower() != "read_by_hand" or len(ws(a.get("evidence"))) < 40:
                out.append((name, f"{s_.get('how')} Answer it under queues with key "
                                  f"\"market {s_.get('market')}\", decision read_by_hand and evidence "
                                  "naming what was read, with every gas or oil request found added "
                                  "under its own key"))
    lanes = dict(lanes or {})
    if applied:
        lanes["applied"] = list(applied)
    adds = {rec.get("record_id") for lane in ("newplants", "newunits", "applied")
            for rec in lanes.get(lane, []) if rec.get("record_id")}
    watches = {rec.get("record_id") for rec in lanes.get("monitor", []) if rec.get("record_id")}
    all_rids = {rec.get("record_id") for _, _, rec in iter_records(lanes) if rec.get("record_id")}
    need = needs_answer(data.get("entries") or [], scope_threshold_mw(index))
    for e in need:
        key = entry_key(e)
        label = f"{e.get('fuel')}, {e.get('mw') or 'size not shown'} MW, {e.get('status')}:"
        a = answers.get(key)
        if not a:
            out.append((f"queues:{key}", f"{label} has no entry under queues in coverage.json"))
            continue
        dec = ws(a.get("decision")).lower()
        if dec not in QUEUE_DECISIONS:
            out.append((f"queues:{key}", f"decision {a.get('decision')!r} is not one of "
                                         f"{', '.join(QUEUE_DECISIONS)}"))
        elif dec == "add" and ws(a.get("record_id")) not in adds:
            out.append((f"queues:{key}", "add must name the record_id of a newplants or newunits "
                                         f"record in the batch, not {a.get('record_id')!r}"))
        elif dec == "watch" and ws(a.get("record_id")) not in watches:
            out.append((f"queues:{key}", "watch must name the record_id of a monitor record in the batch"))
        elif dec in ("already_in_gem", "update") and not (ws(a.get("plant_id")) or ws(a.get("record_id"))):
            out.append((f"queues:{key}", f"{dec} must name a plant_id or a record_id"))
        elif dec in ("already_in_gem", "update") and ws(a.get("record_id")) \
                and not ws(a.get("plant_id")) and ws(a.get("record_id")) not in all_rids:
            out.append((f"queues:{key}", f"{dec} names record_id {a.get('record_id')!r}, which is not in the batch"))
        elif dec == "fuel_not_published" and not e.get("fuel_unknown"):
            out.append((f"queues:{key}", "fuel_not_published is only for a request whose fuel the queue does not show"))
        elif dec in QUEUE_CLOSE_WITH_EVIDENCE and len(ws(a.get("evidence"))) < 40:
            out.append((f"queues:{key}", f"{dec} needs `evidence` saying what was read and what it showed"))
    info = [f"queue file {data.get('generated')}; markets: {', '.join(markets)}",
            f"requests needing an answer: {len(need)} of {len(data.get('entries') or [])} entries"]
    return out, info

IRP_MAX_AGE_DAYS = 7
IRP_MIN_EVIDENCE = 80


def gate_irp_plans(index, lanes, batch, applied=None, today=None, settings=None):
    """Every utility, agency and system planner that serves the scope has its newest
    resource plan read in full (Baird 2026-11-06, after the Kentucky batch missed the
    KYMEA and Henderson plan options). scopes/<tag>/irp_plans.json lists the plans
    (regulator dockets, utility sites, municipal and agency plans off the docket, and
    for a country the national and grid operator plans); irp_plans.py downloads every
    volume and writes batches/<tag>/harvest/irp_plans.json; each plan is answered in
    coverage.json under `irp_plans`, keyed "plan <utility>", with the pages read, every
    gas or oil addition and option in the plan tied to a GEM plant or a batch record
    (or a why_not), and evidence. Narrow batches skip it. Returns (offenders, info)."""
    w = index.get("where") or {}
    if narrow_focus(index):
        return [], [f"skipped: narrow batch ({narrow_focus(index)})"]
    tag = Path(batch).name
    flag = (f"--state {(w.get('postal') or '').upper()}" if w.get("kind") == "state"
            else f"--country \"{w.get('country') or tag}\"")
    settings_path = Path(settings) if settings else scope_dir(tag) / "irp_plans.json"
    if not settings_path.exists():
        return [("irp-plans", f"no plan list for this scope: write scopes/{scope_base(tag)}/irp_plans.json "
                              "naming every utility, agency and system planner and its newest plan "
                              "(Update SOP §3, step 8), then run irp_plans.py " + flag)], []
    hp = Path(batch) / "harvest" / "irp_plans.json"
    if not hp.exists():
        return [("irp-plans", f"harvest/irp_plans.json is missing: run irp_plans.py {flag}")], []
    data = json.loads(hp.read_text(encoding="utf-8"))
    out = []
    today = today or datetime.date.today()
    try:
        age = (today - datetime.date.fromisoformat(str(data.get("generated"))[:10])).days
    except ValueError:
        age = None
    if age is None or age > IRP_MAX_AGE_DAYS:
        out.append(("irp-plans", f"harvest/irp_plans.json is from {data.get('generated')}, more than "
                                 f"{IRP_MAX_AGE_DAYS} days old: rerun irp_plans.py {flag}"))
    for c in data.get("unlisted_cases") or []:
        out.append((f"case {c}", "a regulator case about a resource plan is not in "
                    "irp_plans.json: add it to its utility (plan or other_cases) and rerun"))
    for o in data.get("owners_unlisted") or []:
        out.append((f"owner {o}", "a utility-like owner of a plant in the scope is in neither utilities "
                    "nor not_planners in irp_plans.json: search for its plan and list it"))
    for r in data.get("sheet_unlisted") or []:
        out.append((f"sheet {r}", "a utility on the US IRPs tab for this state is not in irp_plans.json"))
    try:
        answers = json.loads((Path(batch) / "coverage.json").read_text(encoding="utf-8")).get("irp_plans") or {}
    except (OSError, ValueError, AttributeError):
        answers = {}
    lanes = dict(lanes or {})
    if applied:
        lanes["applied"] = list(applied)
    rids = {rec.get("record_id") for _, _, rec in iter_records(lanes) if rec.get("record_id")}
    for u in data.get("utilities") or []:
        key = u.get("key") or f"plan {u.get('utility')}"
        a = answers.get(key)
        if not isinstance(a, dict):
            out.append((key, f"{u.get('plan')} has no answer under irp_plans in coverage.json: read the "
                             "whole plan, preferred and alternative portfolios, and answer it"))
            continue
        if len(ws(a.get("evidence"))) < IRP_MIN_EVIDENCE:
            out.append((key, "needs `evidence`: which plan was read, the tables or pages that list the "
                             "gas and oil additions, and what they say"))
        if not ws(a.get("pages")):
            out.append((key, "needs `pages`: the pages read, and where the preferred and alternative plans are"))
        unread = [d for d in u.get("documents") or [] if not d.get("reached")]
        if unread and len(ws(a.get("read_by_hand"))) < 40:
            out.append((key, f"{len(unread)} plan document(s) did not load: read them by hand and say "
                             "so under `read_by_hand`, or fix the address"))
        if (u.get("newer_hints") or u.get("overdue")) and len(ws(a.get("newer_checked"))) < 40:
            out.append((key, "the landing page names a later year or the next plan is overdue: say under "
                             "`newer_checked` where you looked for a newer plan and what you found"))
        if u.get("unmatched_names") and len(ws(a.get("names_checked"))) < 40:
            out.append((key, "the plan names sites that did not match a GEM plant ("
                             + ", ".join(list(u["unmatched_names"])[:5]) + "): answer each under `names_checked`"))
        for kind in ("additions", "options"):
            items = a.get(kind)
            if items is None:
                out.append((key, f"needs `{kind}` (an empty list when the plan has none)"))
                continue
            for it in items:
                what = ws(it.get("what")) or "(unnamed)"
                rid, pid, why = ws(it.get("record_id")), ws(it.get("plant_id")), ws(it.get("why_not"))
                if rid and rid not in rids:
                    out.append((key, f"{what}: record_id {rid!r} is not in the batch"))
                elif not (rid or pid or (kind == "options" and len(why) >= 30)):
                    out.append((key, f"{what}: tie it to a plant_id or a batch record_id"
                                     + (", or give a why_not" if kind == "options" else "")))
    info = [f"plan file {data.get('generated')}; plans: {len(data.get('utilities') or [])}",
            f"answered: {sum(1 for u in data.get('utilities') or [] if (u.get('key') or '') in answers)}"]
    return out, info


def gate_qc(staging):
    out, ran = [], []
    for p in sorted(staging.glob("staged_*.json")):
        r = subprocess.run([sys.executable, str(SCRIPTS / "qc_checks.py"),
                            "--staged", str(p)], cwd=SCRIPTS,
                           capture_output=True, text=True)
        ran.append((p.name, r.returncode))
        if r.returncode != 0:
            lines = [ln for ln in (r.stdout + r.stderr).splitlines()
                     if "ERROR" in ln or "Error" in ln or "Traceback" in ln]
            out.append((p.name, f"qc_checks exit {r.returncode}"))
            out += [(p.name, ln.strip()[:160]) for ln in lines[:5]]
    return out, ran


# ------------------------------------------------------------------- main ---

def run(args):
    batch = Path(args.batch).resolve()
    index = load_index(batch)
    staging = batch / "staging"
    lanes = load_lanes(staging) if staging.is_dir() else {}
    lanes_meta = load_lanes_meta(staging) if staging.is_dir() else {}
    csv_path = resolve_csv(args.csv, index)
    ids = {u for p in index["plants"] for u in p["unit_ids"]}
    for _, _, rec in iter_records(lanes):
        ids.add(rec.get("gem_unit_id"))
        ids |= set(rec.get("sibling_unit_ids") or [])
    header, export = load_export(csv_path, ids)

    gates = []

    def add(name, hard, offenders, status=None, info=None):
        gates.append({"name": name, "hard": hard,
                      "status": status or ("FAIL" if offenders else "PASS"),
                      "count": len(offenders),
                      "offenders": [{"id": a, "reason": b} for a, b in offenders],
                      "info": info or []})

    add("coverage", True, gate_coverage(batch, index))
    add("banned", True, gate_banned(lanes))
    ver, by_hand = gate_verified(lanes)
    add("verified", True, ver,
        info=[f"spreadsheet citations confirmed by hand ({len(by_hand)})"])
    add("orphans", True, gate_orphans(lanes))
    add("fresh", True, gate_fresh(lanes, export))
    add("headers", True, gate_headers(lanes, header))
    add("cell-prose", True, gate_cell_prose(lanes))
    add("dates", True, gate_dates(lanes))
    add("latest-activity", True, gate_latest_activity(lanes, export))
    applied_path = staging / "applied_in_db.json"
    applied = (json.loads(applied_path.read_text(encoding="utf-8")).get("records") or []
               if applied_path.exists() else [])
    settled = {ws(r.get("record_id")) for r in applied} | accepted_in_log(staging)
    add("unit-names", True, gate_unit_names(lanes, settled))
    strict_un = unit_name_source_strict(lanes_meta)
    add("unit-name-source", strict_un, gate_unit_name_source(lanes, settled),
        info=[] if strict_un else [f"advisory: new units assembled before {UNIT_NAME_SOURCE_FROM}"])
    add("add-basics", True, gate_add_basics(lanes, {ws(r.get("record_id")) for r in applied}))
    add("milestones", False, gate_milestones(lanes))
    add("additive", True, gate_additive(lanes))
    add("location", True, gate_location(lanes, index, batch))
    acc, acc_info = gate_access(batch)
    add("access", True, acc, info=acc_info)
    applied_path = staging / "applied_in_db.json"
    applied = (json.loads(applied_path.read_text(encoding="utf-8")).get("records") or []
               if applied_path.exists() else [])
    val, val_info = gate_validation(index, lanes, args.validation, args.allow_stale_validation,
                                    applied=applied, export=export)
    add("validation", True, val, info=val_info)
    tl, tl_info = gate_timeline(batch, index, lanes, args.validation, args.allow_stale_validation,
                                applied=applied)
    add("timeline", True, tl, info=tl_info)
    idf, idf_info = gate_ids_followup(index, lanes, batch, applied=applied)
    add("ids_followup", True, idf, info=idf_info)
    exf, exf_info = gate_external_followup(index, lanes, batch, applied=applied)
    add("external_followup", True, exf, info=exf_info)
    dc, dc_info = gate_data_centers(index, lanes, batch, applied=applied)
    add("data-centers", True, dc, info=dc_info)
    add("lead-only", False, gate_lead_only(lanes))
    add("grid-register-only", False, gate_grid_register_only(lanes))
    cov_entries, _, _ = load_coverage_file(batch)
    add("chase", True, gate_chase(lanes, cov_entries) + gate_chase_memos(batch))
    sc, sc_info = gate_source_coverage(batch, index, strict_proof=proof_strict(lanes_meta, args.strict_proof))
    add("statewide-coverage", True, sc, info=sc_info)
    apf, apf_info = gate_access_proof(batch, index)
    add("access-proof", True, apf, info=apf_info)
    strict_al = access_ledger_strict(lanes_meta, args.strict_access_ledger)
    al_off, al_info = gate_access_ledger(batch, index)
    add("access-ledger", strict_al, al_off,
        info=al_info + ([] if strict_al else ["advisory: a batch assembled before 2026-12-10; "
                                              "--strict-access-ledger makes it hard"]))
    ps, ps_info = gate_permit_system(batch)
    add("permit-system", True, ps, info=ps_info)
    dd, dd_info = gate_dedup(lanes, batch)
    add("dedup", True, dd, info=dd_info)
    qq, qq_info = gate_queues(index, lanes, batch, applied=applied)
    add("queues", True, qq, info=qq_info)
    ip, ip_info = gate_irp_plans(index, lanes, batch, applied=applied)
    add("irp-plans", True, ip, info=ip_info)
    add("build", True, gate_build(lanes))
    add("false-high", False, gate_false_high(lanes))
    add("independence", False, gate_independence(lanes))
    oc, oc_info = gate_owner_check(lanes, batch, applied=applied)
    add("owner-check", True, oc, info=oc_info)
    if args.entity_check:
        ent, skip = gate_entities(lanes, args.entity_csv)
        if skip:
            add("entities", False, [], status="SKIPPED", info=[f"skipped: {skip}"])
        else:
            add("entities", False, ent)
    else:
        add("entities", False, [], status="SKIPPED",
            info=["skipped: pass --entity-check to run the lookup"])
    add("notes", False, gate_notes(lanes))
    strict_q = question_strict(lanes_meta, args.strict_questions)
    add("questions", strict_q, gate_questions(lanes, strict_q),
        info=[] if strict_q else ["advisory: a batch assembled before the question fields; --strict-questions makes it hard"])
    add("concern-types", False, gate_concern_types(lanes))
    add("batteries", True, gate_batteries(lanes))
    add("backup-captive", True, gate_backup_captive(lanes))
    add("miso-queue", True, gate_miso_queue(lanes))
    add("monitor-fields", False, gate_monitor_fields(lanes))
    add("capacity-pointer", False, gate_capacity_pointer(lanes))
    add("watch-case", False, gate_watch_case(lanes, index))
    strict_l = local_records_strict(lanes_meta, args.strict_local_records)
    add("local-records", strict_l, gate_local_records(lanes, batch),
        info=[] if strict_l else ["advisory: a batch assembled before the local records rule; "
                                  "--strict-local-records makes it hard"])
    add("location-notes", False, gate_location_notes(lanes))
    add("note-drift", False, gate_note_drift(batch, index, export))
    qc_ran = []
    if args.no_qc:
        add("qc_checks", True, [], status="SKIPPED", info=["skipped: --no-qc"])
    else:
        qc, qc_ran = gate_qc(staging)
        add("qc_checks", True, qc,
            status="FAIL" if any(rc for _, rc in qc_ran) else "PASS",
            info=[f"{name} exit {rc}" for name, rc in qc_ran])
        gates[-1]["count"] = sum(1 for _, rc in qc_ran if rc)

    failed = [g["name"] for g in gates if g["hard"] and g["status"] == "FAIL"]
    return {"batch": str(batch), "csv": str(csv_path),
            "lanes": {k: len(v) for k, v in lanes.items()},
            "spreadsheet_by_hand": [{"id": a, "url": b} for a, b in by_hand],
            "gates": gates, "failed": failed,
            "verdict": "CLEAN" if not failed else "FAILED"}


def report(res):
    print(f"state gate: {res['batch']}")
    print("  lane files: " + (", ".join(f"{k}={v}" for k, v in res["lanes"].items())
                              or "(none)"))
    for g in res["gates"]:
        kind = "HARD" if g["hard"] else "ADVISORY"
        print(f"GATE {g['name']} {kind} {g['status']} ({g['count']})")
        for line in g["info"]:
            print(f"    {line}")
        offs = g["offenders"]
        for o in offs[:CAP]:
            print(f"    {o['id']}: {o['reason']}")
        if len(offs) > CAP:
            print(f"    … and {len(offs) - CAP} more")
    print("GATE CLEAN" if not res["failed"]
          else f"GATE FAILED: {', '.join(res['failed'])}")


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--batch", required=True)
    ap.add_argument("--csv", default=None,
                    help="fresh scoped export (default: _index.json csv, "
                         "else scripts/gem_export_gogpt_scoped.csv)")
    ap.add_argument("--entity-check", action="store_true")
    ap.add_argument("--entity-csv", default=str(SCRIPTS / "gem_export_gogpt.csv"),
                    help="export the entity lookup scans (default: the "
                         "unfiltered all-combustion export; entities are "
                         "shared across trackers)")
    ap.add_argument("--validation", default=None,
                    help="validation_report.py JSON (default: work/validation_<tag>.json "
                         "for the batch scope)")
    ap.add_argument("--allow-stale-validation", action="store_true",
                    help="warn instead of failing when the validation file is over a day old")
    ap.add_argument("--strict-questions", action="store_true",
                    help="fail on a qa record without question and finding, whatever the batch's date")
    ap.add_argument("--strict-local-records", action="store_true",
                    help="fail on a watch item with no city or county record named, whatever the batch's date")
    ap.add_argument("--strict-proof", action="store_true",
                    help="fail on a searched source with no `read` list or `date`, whatever the batch's date")
    ap.add_argument("--strict-access-ledger", action="store_true",
                    help="fail on a missing or incomplete access ledger, whatever the batch's date")
    ap.add_argument("--no-qc", action="store_true",
                    help="skip qc_checks.py --staged on the lane files")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = run(args)
    if args.json:
        print(json.dumps(res, indent=1, ensure_ascii=False))
    else:
        report(res)
    sys.exit(0 if not res["failed"] else 1)


if __name__ == "__main__":
    main()
