# Unattended research run: Virginia, Wyoming, Utah, Arizona

Written 2026-12-01 for a session that runs without Baird. Read this file first, then `CLAUDE.md`, `docs/workflows.md` §7 and the four state plans (`scopes/us-va/plan.md`, `scopes/us-wy/plan.md`, `scopes/us-ut/plan.md`, `scopes/us-az/plan.md`). The state plans hold the research detail: sources, access routes, leads, tooling to build. This file holds the rules for running them without stopping, the order of work, the model for each job and the report to write at the end. Where this file and a state plan disagree, this file wins.

## The one rule

Baird asked for this run because Virginia kept pausing for his answers. **Do not ask Baird anything and do not wait for him.** Never call AskUserQuestion. Never end a turn with a question, an offer or "ready when you are". Every place a state plan, an SOP or `CLAUDE.md` says "stop and report", "confirm with Baird", "escalate" or "ask" is replaced by: make the call using the rules below, write one entry in the decision log, and keep going. The run ends only when all four states are staged, gated and on the review page and the report is written, or when every remaining step is behind a wall listed under "What still stops a step".

Three things are still never done, because they are safety rules and not questions: no write to the live GEM database, no write to work Google Drive except the review ledger's `log` tab, and no commit or push in a repo Baird did not create (`upstream/` stays untouched too). No push at all, even to `origin/baird`.

## What is being delivered

For each of the four states, in this order: Virginia (`us-va`), Wyoming (`us-wy`), Utah (`us-ut`), Arizona (`us-az`).

1. Staging in `batches/<tag>/staging/` with `state_gate.py` printing GATE CLEAN and `qc_checks.py --staged` at zero errors.
2. The deliverable pair in `batches/<tag>/deliverables/` with a fresh stamp.
3. The staging folder added to the `amalia` page in `review_app/artifacts.json`, the page rebuilt and republished, and `build_all.py --mark-published amalia` run.
4. `batches/<tag>/drafts_for_baird.md` listing what only a person can do.
5. The roster row in `campaigns/q4-2026/roster.csv` filled (`Amalia Llano`, `packet built`, the packet name, a one-line note) and a line in `batches/<tag>/INDEX.md`.
6. A local commit on `baird` at the end of each stage.

Plus one report for the whole run (last section).

Not in this run: the Virginia backup fleet census `us-va-dc`, Georgia, North Carolina, any close-out script that needs the edits applied first, any upload of deliverables to Drive, and any edit to the Update sheet.

## Models

Use the cheapest model that does the job. Never pre-trust any agent's output; the gates run the same on all of it.

| Job | Model | Notes |
|---|---|---|
| Main loop: order of work, every decision below, merge calls, gate fixes, the report | Opus | The session this plan is handed to. |
| Scripts: pulls, start scripts, harvesters, link checks, gates, builds | none | Run in the background with `run_in_background`; never spend an agent on something a script does. |
| Building a state's harvesters, tests, `coverage.json`, `queues.json`, `irp_plans.json` | Sonnet, one agent per state | Brief it with the state plan's "Access" and "New tooling" sections and the Kentucky and Virginia harvesters as models. |
| Per-plant sweep (`state-sweep` workflow) | Sonnet, `--group-max 5` | As every earlier state. Do not move this to Haiku; a bad shard costs more to redo than it saves. |
| Reading one resource plan from start to end | Sonnet, one agent per plan | Writes `batches/<tag>/harvest/plan_reads/<plan_id>.json`: every gas or oil resource in every portfolio with year, megawatts, site if named, page number and the quoted sentence. |
| Scope-wide search, split by source family | Sonnet, one agent per family | Families: queue answers, data center sites, EIA plants missing from GEM, commission cases, local records leads, news and utility pages. Each writes `shards/_state.parts/<family>.json` in the `_state.json` record shape. |
| Scope-wide merge: reads the parts and the plan reads, makes the add, watch and question calls, writes `shards/_state.json` and `batches/<tag>/coverage.json` | Opus, one agent per state | This is the judgment step, so it stays top tier, but it reads extracts, not 400-page PDFs. |
| Location hand-back (`build_sweep_args.py --location-review`) | Opus | Only plants with `location_needs_review: true`. Skip when there are none. |
| Drafting `question`, `finding`, `recommendation` for `add_question_fields.py`; fixing notes that fail the plain-language gate; summarizing harvest logs; finding clerk contacts | Haiku | Mechanical, checked by the gate. |

The state plans say the plan reading and the whole scope-wide search run on Opus. This table replaces that. If a Sonnet plan read comes back thin (fewer portfolios than the plan's table of contents shows, or no page numbers), rerun that one plan on Opus and log it.

## How to decide without Baird

Write each call to the decision log (below) in one or two plain sentences: what was decided, why, and what Baird would change if he disagrees.

**Already decided here. Do not reopen.**

- Order is Virginia, Wyoming, Utah, Arizona. Utah's plan suggests Utah before Wyoming; ignore that.
- Every "For Baird to confirm" item in the Wyoming, Utah and Arizona plans takes the default written beside it. Where no default is written: nobody else is working the state, so the latest edits in the export are the baseline; the Wyoming Industrial Siting Council is a second `permit_record` entry; EIA's coal-only listing never drives a change to a conversion timepoint; Intermountain 3 and 4 are staged as the documents say; West Valley and Millcreek are adds.
- A colleague's recent value (Amalia Llano's "ALQ42026" rows in Virginia, Dan O'Beirne's August rows in Arizona) changes only when a verified document disagrees, and the card says so.
- Project calls are staged as suggestions on the review page, with a question card where the call is close. Nothing is held back for a ruling.
- Shared plans (Dominion, PacifiCorp) are read in full in each state that needs them. Utah may use Wyoming's PacifiCorp plan read as a checklist, but it reads the plan again for its own plants.
- The whole run publishes to Amalia's page, once per state, only after that state's gate is clean.
- Commit locally on `baird` at the end of each stage, lowercase and short, no co-author line. The first commit takes the working tree as it stands today (the Virginia Stage A and B work, `clean_work.py`, the review logs) after `pytest tests/` passes. Leave `ll.html` untracked.

**Rules for calls that come up during the run.**

- **Add or not.** One verified source that names the project, puts it in scope and gives a capacity or none is an add. More than five new plants in a state is normal now (Oklahoma had 17); stage them all and give the count in the report.
- **Threshold unclear.** If any verified document gives electrical nameplate at or above 50 MW, add with that figure and a question card. If every figure is below, or only shaft or thermal figures exist, it is a watch item with the matching `watch_case` and a `recheck_by` date.
- **Possible duplicate.** Follow `dedup_check.py`. A hit that cannot be ruled out becomes a question on the existing plant, not a second plant.
- **Owner not in the entity list.** After `entity_lookup.py` finds nothing, stage the name exactly as the document gives it in the `entity` lane as a proposed new entity and carry on.
- **Status change with one publisher.** Stage it yellow. Do not hunt longer than one more search for a second publisher.
- **Two documents disagree.** Stage the value from the more official and more recent one, name both in the note, and add a question card.
- **A manual rule and a repo doc disagree.** Follow the manual, log it, and list the doc line in the report. Do not rewrite the doc.
- **Export columns drift.** Unknown new columns: treat as read-only, continue, report. A missing column a script needs: fix the map as `CLAUDE.md` describes, rerun, report.
- **A whole class of values looks wrong.** Stage nothing for that class, write one scope-wide question, report it.
- **A gate fails.** Fix the staging, never the gate. Up to three rounds: rerun only the plants or parts that failed. A record that still fails after three rounds is turned into a question that says what was found and where, or dropped to the watch list with its `watch_case`. A build without GATE CLEAN is never made.
- **Anything not covered.** Pick the option that is easiest for a reviewer to undo on the page (a suggestion or a question rather than silence), log it, move on.

## Effort limits, so no state drags like Virginia

- **A source that will not script.** Three real attempts, each a different route (the `fetch.py` ladder, the site's own JSON calls, `--render`). Then stop building. Search that source by hand for every GEM plant and lead that touches it, record what was opened in `coverage.json`, and if it cannot be opened at all write the `human_wall` sentence and a draft for Baird. A search form, a session or a paged table is still never called blocked: it is either scripted, read by hand, or named as a wall with what a person must do.
- **Local records.** Harvest every body the state plan names, since 2024-01-01. A body whose reader fails after the three attempts is name-searched by hand for the leads in its county only.
- **One harvester build per state is one Sonnet agent run plus one repair run.** After that the main loop takes what works and applies the rule above to the rest.
- **Per-plant agents** that return `shard_written: false` are rerun once. A second failure goes to the main loop, which writes a minimal shard with a question saying the plant was not researched and why.
- **Access audit.** `access_audit.py --retry` once after the sweep and once after fixes. What still fails is answered with the Wayback lookup and the ladder note the gate asks for.

## What still stops a step (never the run)

When one of these happens, log it, skip to the next piece of work that does not depend on it, and retry it at the next stage boundary.

- **Database pull fails.** Retry three times, ten minutes apart. Meanwhile do harvester building and harvesting for later states. A state does not start its sweep without a pull under a day old. If the pull is still down when nothing else is left, write the report and end.
- **Work Google sign-in expired** (`irp_sheet.py`, `captive_lng.py`, `match_ids.py` sheet reads, the review ledger). Use the cached copies (`--from-json`, `--from-dir`, the week-old caches). Say so in the report. No script signs in.
- **Artifact publish fails.** Leave the rebuilt page file in place, do not mark it published, list it first in the report.
- **A tool permission is denied.** Do not retry the same call. Find another way or log it as a wall.
- **Disk.** Check `df -h` before each harvest. Under 15 GB free: run `python scripts/clean_work.py --scope <tag>` (dry run first) on scopes whose packets are built, starting with `us-ky` and `us-ok`, and commit the `cleanups/` folder. Clean each of the four states after its Stage F. Never `rm` a cache.

## Order of work

Sweeps run one state at a time. Building and harvesting for later states run in the background while the current state sweeps.

**Step 0. Setup (main loop).**

1. `git branch --show-current` must print `baird`. `pytest tests/`. First commit as described above.
2. Fresh pull chain from `scripts/` and `export_to_dump.py`.
3. The session hook reports the `dan` and `baird` review pages as stale. Rebuild both with `review_app/build_all.py --only <name>`, republish each to its own address in `review_app/artifacts.json`, and mark published.
4. Create `batches/run_records/autonomous_run_20261201.md` with the headings from "The report" and start the decision log in it.
5. Start three Sonnet agents in the background, one each for Wyoming, Utah and Arizona Stage A (harvesters with offline tests, `coverage.json`, `queues.json`, `irp_plans.json`, each harvester calling `harvest_lib.log_download`). Each agent writes only under `scopes/<tag>/`, `tests/` and `batches/<tag>/`. For shared files (`work/fetch_routes.json`, `docs/reference/site_access.md`, aliases in `irp_sheet.py`) it returns the lines to add and the main loop adds them, so the three do not collide. The Arizona agent also fixes the Tucson Electric Power owner alias match the Arizona plan describes, as a returned patch.

**Step 1. Virginia.** Stages A and B are done except the open items in the plan's "Stage status".

1. Open items, each under the effort limits: the Greensville, Warrenton and Strasburg readers, Chesapeake's Accela listing, Hanover's eTRAKiT paging, the EnerGov keyword search, and the 17 gone links (Wayback lookup).
2. Rerun what has gone stale since 2026-11-25: the start scripts (`worklist.py`, `validation_report.py`, `assigned_comments.py`, `no_tracker.py`, `match_ids.py`, `irp_sheet.py`, `captive_lng.py`, `location_candidates.py`), `access_check.py --scope us-va` (the proof is a week old), `pull_queues.py --state VA`, `check_existing_links.py`. Compare Amalia's rows with the 2026-11-24 list and note any change in the state plan.
3. Stages C to G as the state plan lists them, with the model table above. Skip the "stop and report before the sweep" line.
4. Commit. Clean `scopes/us-va/work` with `clean_work.py` (the text copies of every data center permit stay, which is what `us-va-dc` needs later).

**Steps 2 to 4. Wyoming, Utah, Arizona.** For each: take the Stage A agent's output, run its tests, run `access_check.py`, fix or wall what fails, then Stages B to G from the state plan. Skip each plan's "stop at the access checkpoint". Start the next state's harvest in the background as soon as the current state's sweep is running. Wyoming and Utah share PacifiCorp sources: the Utah harvesters may read documents Wyoming already downloaded, but each scope logs its own downloads and answers its own `coverage.json`.

**At every stage boundary:** update that state's "Stage status" section in its plan, append to the decision log, commit. The log and the stage status are the memory of the run; after a context reset, read them and this file and continue from the first unfinished stage.

**Step 5. Finish.** `python review_app/build_all.py --check` lists nothing stale. `pytest tests/` passes. Update `docs/reference/site_access.md` and each state note with any host trick found. Write the report. Final commit.

## The report

One file: `batches/run_records/autonomous_run_20261201.md`. Written for Baird to read in one pass, in the plain style of `docs/reference/notes_style.md`: short sentences, sources named by what they are, no repo jargon, no em-dashes, no hard-wrapped lines. Keep the decision log as its last section and write the rest at the end.

1. **Where things stand.** One short paragraph, then a table: state, plants read, edits, new plants, new units, questions, watch items, gate result, packet name, page published yes or no.
2. **What went right.** What worked and should be kept: sources that scripted cleanly, steps that found real projects, models that held up.
3. **What went wrong.** Every failure, plainly: sources not reached and what was tried, agents that had to be rerun, records dropped to questions because they would not pass a gate, anything staged that Baird should look at first because the call was close, and anything that ran on a cached or older file.
4. **Decisions made without you.** The decisions fixed in this plan in one line each, then every logged call grouped by state: the call, the reason, and what to change on the page or in staging to reverse it.
5. **What only a person can do.** Per state, a link to `drafts_for_baird.md` and the three most important items from it.
6. **Cost and effort.** Agents run per state by model, reruns, and wall-clock time per stage from `date` stamps in the log.
7. **Suggested rule changes.** Any doc line that conflicted with the manual, any gate that was too loose or too strict, anything that should be scripted before Georgia and North Carolina. Suggestions only; no doc is rewritten on this basis.
8. **Decision log.** The running log, in time order.
