# Research pass: the rest of Amalia Llano's US states

Written 2026-12-09. Goal: every US state assigned to Amalia Llano on the Researcher Country Assignments tab of the Q4 2026 Update V2 sheet has a gate clean packet on her review page within two days. This run follows `notes/autonomous_run_plan_2026-12-01.md` in every rule not changed here (the one rule: do not pause for Baird; the model table; how to decide; effort limits; what still stops a step; the report format) and `notes/warda_states_run_plan_2026-12-08.md` for the colleague baseline rule. Read those two first. Where they disagree with this file, this file wins.

## Amalia's 29 states, sorted by what they still need

Read from the assignments tab on 2026-12-09. Plant and unit counts are from the scoped export pulled 2026-12-08 at 17:49.

**Already current (Dec 1 run, awaiting review). Nothing to do:** Virginia, Wyoming, Utah.

**Group 1. Never run, or run without a packet. Full pass.** 430 plants in all.

| Wave | State | Tag | Sheet status | Plants | Units | In development on sheet (MW, units) | What exists now |
|---|---|---|---|---|---|---|---|
| 1 | Georgia | `us-ga` | to do | 64 | 158 | 12,559, 24 | `plan.md` and `note.md`, written 2026-11-24 |
| 1 | North Carolina | `us-nc` | to do | 32 | 91 | 12,900, 19 | `plan.md` and `note.md`, written 2026-11-24 |
| 2 | Missouri | `us-mo` | done | 42 | 95 | 4,205, 14 | nothing |
| 2 | Tennessee | `us-tn` | done | 17 | 95 | 3,520, 19 | nothing |
| 2 | South Carolina | `us-sc` | done | 24 | 67 | 4,942, 11 | nothing |
| 2 | Nebraska | `us-ne` | done | 15 | 42 | 2,921, 12 | nothing |
| 2 | Colorado | `us-co` | done | 31 | 58 | 2,226, 9 | nothing |
| 3 | Florida | `us-fl` | done | 64 | 183 | 2,213, 5 | `note.md`, one staging file |
| 3 | Alabama | `us-al` | done | 23 | 77 | 2,191, 3 | `note.md`, one staging file |
| 3 | Michigan | `us-mi` | done | 31 | 60 | 3,308, 6 | harvesters and staging from October, no packet |
| 3 | Kansas | `us-ks` | done | 30 | 55 | 2,822, 6 | October staging, never gated under today's rules, no packet |
| 4 | Oregon, Hawaii, Washington, Montana, Maine, Rhode Island, New Hampshire | `us-or` `us-hi` `us-wa` `us-mt` `us-me` `us-ri` `us-nh` | done | 57 together | 90 together | 0 to 752 each | nothing |

**Group 2. Packet built before the rules of late October and November. Catch-up pass.** Maryland and New York (October 2), Iowa (October 16), Mississippi (October 23), North Dakota (October 30), Oklahoma (November 5), then New Mexico and Wisconsin (November 19, probably close to clean). These packets predate some or all of: data center backup fleets as adds (October 27), the permit record system (October 30), local records (November 3), access proof (November 3), every resource plan read in full and validation items as edits (November 6), add basics (November 7) and batteries (December 9). Wave 5 below.

## The order and why

1. Georgia and North Carolina first: they are the only two the sheet still calls to do, and they hold 25,000 MW of the remaining in-development capacity. Their plans are written and their Stage A list is known.
2. Then the medium states by in-development units (Wave 2), then the large operating fleets (Wave 3), then the seven small states as one batch of scopes (Wave 4).
3. Catch-up on old packets last (Wave 5). An old packet is already on the page; a missing state is not.

Two sweeps run at once from Wave 2 on (one Sonnet sweep per state, each `--group-max 5`), with Stage A for the next wave building in the background. One at a time does not fit two days: Warda's run read about 290 plants in its first 24 hours one sweep at a time, and this run has 430 plants plus the catch-up. Warda's remaining wave (Minnesota, Nevada, Idaho, Alaska) keeps priority on any shared step; this run never rebuilds or publishes the `warda` page and checks `build_all.py --check` before touching `artifacts.json`.

Realistic finish: Waves 1 to 4 in about two days if two sweeps run side by side from the start of Wave 2 and no portal needs a third harvester repair. Wave 5 may run into a third day. The cycle's end-of-update checks start 2026-12-18, so that still lands in time.

## What is the same as the December 1 and December 8 runs

- Full chain per scope: fresh pull, worklist, validation report, no-tracker list, assigned comments, ID match, IRP tab, captive LNG, location candidates, existing links, permit harvest, data center fleets, queues, resource plans read in full, local records, dedup, gate, deliverables (`docs/workflows.md` §7, Update SOP).
- Models: Sonnet builds harvesters (one agent per state), runs the per-plant sweep, reads plans and runs the source-family search. Opus makes the scope-wide merge and the location hand-backs. Haiku drafts question fields and fixes notes. Scripts do everything a script can.
- No database writes, no Drive writes except the ledger `log` tab, no push. A local commit on `baird` at each stage boundary. `upstream/` untouched.

## What is different

**Amalia's edits are the baseline.** She has marked 23 of these states done. Rows carrying her "ALQ42026" tag, or a Last Updated date in Q4 with her as researcher, change only when a verified document disagrees, and the card says so. Before each sweep, list her Q4 rows for the state in `batches/<tag>/baseline_rows.json` and hand it to `build_state_brief.py` so every brief marks them. The sheet status stays as she set it; the roster note says a follow-on packet exists.

**Everything goes on the `amalia` page** (https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL), one republish per state after its gate is clean, never mid-publish of another session.

**The access ledger (new, built in Step 0)** is the standard record of what was opened and what was not. See the next section. Every scope in this run must have one before its packet is built, and the run report links each.

**Georgia and North Carolina plan defaults.** Each plan has a "For Baird to confirm" list. Take every default written there and log it. Georgia: resolve each Georgia Power placeholder to a real project only when a filing, the certification or a queue entry names it, otherwise keep it and ask; do not add back the missing CC and CT numbers; mill units read only to find gas units; the two EIA plants GEM lacks are adds only on verified gas or oil at threshold.

## The access ledger: one standard place per scope

Baird asked for one place per scope that lists what was opened and what was given up on. Today that record is spread over six files (`batches/<tag>/access_proof.json`, `access_retry.json`, `scopes/<tag>/downloads.jsonl`, `work/fetch_failures.jsonl`, the shards' `source_log`, and the `human_wall` sentences in `coverage.json`). None of them is readable in one pass and none proves every route was tried.

**Where it lives.** `scopes/<tag>/access_ledger.md` (for Baird, plain language) and `scopes/<tag>/access_ledger.json` (for the gate). The scope folder, not the batch folder, because a source that is walled in December is walled for the next cycle too, and the next run starts by reading this file. Each run refreshes it in place; git history keeps the old versions. A roll-up `campaigns/q4-2026/access_walls.md` lists every open wall across all scopes in one table, so a person can clear them in one sitting.

**What it holds.** Three sections, newest result per address.

1. **Opened.** Source name, address, what was read (documents, pages, rows), the route that worked (plain curl, browser fingerprint, Chrome clearance, full Chrome load, the site's own data call, a harvester, a Wayback copy), the date, and where the saved copy is.
2. **Opened only in part.** For example a paged table read to page 40 of 60, a search form that returned results for some plant names but timed out on others, a docket whose attachments loaded but whose index did not. What was missed and why.
3. **Could not open.** Source name, address, why it matters (which plants or leads depend on it), every route tried with its result and date, the Wayback and archive.today result, other places the same document was looked for, and one sentence on what a person must do (a sign-in, a records request, a phone call), with a draft in `drafts_for_baird.md` where one is needed.

**The routes a give-up must show.** A "could not open" row is accepted only when it records every route that applies:

1. `fetch.py` full ladder: curl, browser fingerprint, Chrome clearance cookie, full Chrome page load.
2. Host variants: `www.` and bare, `http` and `https`, trailing slash, the canonical address found by search, print and AMP views.
3. The site's own machinery: the JSON or XHR call the page makes, an API, RSS, a sitemap, a bulk download, a direct document address built from the site's naming pattern.
4. For a portal, search form, session or paged table: a scripted harvester, up to the three attempts in the effort limits. A portal is never a give-up on fetch alone.
5. Archives: the Wayback CDX lookup for the exact address and for the address prefix, and archive.today.
6. Another copy of the same document: the federal or regional copy (EPA, FERC eLibrary, EIA, the grid operator), the utility's own site, the county or city site, a news story that attaches it, a court or commission filing that quotes it.
7. `access_audit.py --retry` at the end of the sweep, so a temporary failure is tried again.

**How it is built.** A new script, `scripts/access_ledger.py --scope <tag>`, merges the six existing files into the ledger and adds rows that agents and the main loop record by hand (`--add` with source, address, route and result, for hand searches and portal attempts that no script logs). A new `state_gate.py` gate, `access-ledger`, fails when the ledger is missing or more than a day older than the batch's staging, when a give-up row lacks any applicable route above, or when a source in `coverage.json` appears in neither the opened nor the could-not-open list. Hard for batches assembled from 2026-12-10 on, advisory before. Per-host tricks found along the way still go to `docs/reference/site_access.md` and `work/fetch_routes.json`, as now.

**Who builds it.** One Sonnet agent in Step 0, with offline tests on saved copies of the Virginia and Arkansas files. The main loop reviews the code and the gate before any scope uses it. Then it is run on Virginia, Wyoming and Utah as a check, and their ledgers are committed with the first stage commit.

## Step 0. Setup (main loop)

1. `git branch --show-current` prints `baird`; `pytest tests/` passes. Leave the Warda run's uncommitted files and `ll.html` out of this run's commits.
2. Check Warda's run status in `notes/warda_states_run_plan_2026-12-08.md`. Do not start a sweep while hers is mid-merge on a shared step.
3. Fresh pull chain and `export_to_dump.py`.
4. Create `batches/run_records/amalia_run_20261209.md` with the report headings; start the decision log.
5. Build the access ledger (above).
6. Start two Sonnet Stage A agents in the background: Georgia and North Carolina, each from its plan's "Access" and "New tooling" sections. Shared files come back as patches, as before.
7. Start the Wave 2 Stage A agents too (Missouri, Tennessee, South Carolina, Nebraska, Colorado), staggered two at a time, each writing `plan.md` in the shape of `scopes/us-ga/plan.md`, `note.md`, `coverage.json`, `queues.json`, `irp_plans.json` and harvesters with offline tests.

## Shared sources, read once per state but built once

Many of these states share a utility, a plan or a portal. Build the reader once and reuse it; each scope still logs its own downloads and answers its own `coverage.json`.

- **Southern Company** (Georgia, Alabama, and Mississippi already built): the Mississippi queue reader `scopes/us-ms/pull_queues_mississippi.py` and session scripting in `scopes/us-ms/harvest_psc.py`. Georgia Power 2025 plan and certification; Alabama Power plan.
- **Duke Energy** (North Carolina, South Carolina, Florida): the Carolinas Resource Plan with every portfolio, Duke Energy Florida's ten-year site plan, Duke's OASIS queues.
- **TVA** (Tennessee, and its plants in Alabama, Mississippi, Kentucky): the TVA integrated resource plan, TVA board approvals and environmental reviews for each new gas build, the TVA queue.
- **Florida**: the Public Service Commission's yearly ten-year site plans cover every utility in the state in one place, plus Power Plant Siting Act cases at the Department of Environmental Protection.
- **Evergy and Ameren** (Kansas, Missouri): Evergy's Kansas and Missouri plans, Ameren Missouri's plan, SPP and MISO readers (exist).
- **Nebraska** public power: NPPD, OPPD, Lincoln Electric System plans; SPP reader.
- **Colorado**: Xcel Energy's resource plan and the Public Utilities Commission's e-filing system; Tri-State's plan; Platte River's plan; Black Hills Colorado.
- **Northwest and small states**: Puget Sound Energy, Avista, Portland General, PacifiCorp (read again, Utah's read is a checklist only), NorthWestern Energy, Hawaiian Electric's integrated grid plan, ISO New England (by hand) for Maine, Rhode Island and New Hampshire, reusing what the Connecticut and Massachusetts runs built for Warda.

Permit record systems (each scope names its own `permit_record` and `local_records` entries; Stage A probes and the ledger records the result): Georgia EPD, North Carolina DEQ Division of Air Quality, Tennessee TDEC data viewer, South Carolina Department of Environmental Services, Missouri DNR, Nebraska NDEE, Colorado Air Pollution Control Division, Alabama ADEM eFile, Florida DEP OCULUS, Michigan EGLE MiEnviro, Kansas KDHE, Oregon DEQ, Hawaii Department of Health, Washington Ecology and the Energy Facility Site Evaluation Council, Montana DEQ, Maine DEP, Rhode Island DEM, New Hampshire DES.

## Waves 1 to 4

Same stages as each state plan: A (access and harvesters, then `access_check.py`), B (start scripts and harvests), C (sweep), D (scope-wide search by source family and Opus merge), E (location hand-backs), F (gate, deliverables, page), G (ledger, roster, commit). Waves overlap: a wave's Stage A runs while the previous wave sweeps.

- **Wave 1.** Georgia, then North Carolina, sweeps one after the other because Georgia alone is 64 plants and has the placeholder calls.
- **Wave 2.** Missouri with Tennessee, then South Carolina with Nebraska, then Colorado.
- **Wave 3.** Florida with Alabama, then Michigan with Kansas. Michigan and Kansas reuse their October harvesters and staging only as a starting point: rerun the start scripts, rebuild briefs under today's rules, and reread every plant. The October staging is kept as `staging_2026-10` for comparison and is not published.
- **Wave 4.** The seven small states share one Stage A agent and run as seven scopes with one sweep. Each still gets its own coverage, ledger, gate and packet.

## Wave 5. Catch-up on old packets

For Maryland, New York, Iowa, Mississippi, North Dakota, Oklahoma, New Mexico and Wisconsin:

1. Run today's `state_gate.py` against each batch's current staging and list every gate that fails. That list is the work, nothing more.
2. Typical gaps and their fixes: no data center step (run `data_center_fleets.py`, research fleets at threshold), no permit record or local records entry (add to `coverage.json`, harvest, answer leads), plans not read in full (`irp_plans.json`, Sonnet plan reads), validation items as questions (restage as edits), adds missing technology or a dated milestone, battery questions (remove), no access proof or ledger.
3. Fixes go into a fresh staging run (`staging_followon_20261210` or similar), never into the old staging in place, which already carries review decisions. The page then shows both. Maryland and New York keep the "annotated in place, never rebuilt" rule from the October run: their follow-on is a separate folder.
4. If a state's gap list is long (more than a third of its plants), it gets a full pass in Wave 5 instead.

## Per state, delivered

Gate clean staging, the deliverable pair with a fresh stamp, `access_ledger.md`, the `amalia` page rebuilt and republished, `drafts_for_baird.md`, the roster row filled (`Amalia Llano`, `packet built`, packet name, one-line note including "follow-on" where her sheet says done), an `INDEX.md` line, a local commit.

## Disk

50 GB free on 2026-12-09, with Warda's run still downloading. Check `df -h` before each harvest. Under 20 GB, clean finished scopes with `clean_work.py` (Warda's built states first, then this run's), commit the `cleanups/` folders.

## The report

`batches/run_records/amalia_run_20261209.md`, same outline as the December 1 report, plus a section **Access** that links each scope's `access_ledger.md` and copies the roll-up of open walls, with the person step for each.

## For Baird

Decisions this plan takes unless Baird says otherwise before Step 0:

1. Order: Georgia, North Carolina, then Waves 2 to 5 as above.
2. Two sweeps at once from Wave 2.
3. Amalia's Q4 edits are the baseline everywhere, including states she marked done.
4. Old packets get a gate-driven follow-on, not a full redo, unless the gap list is long.
5. The access ledger lives in `scopes/<tag>/access_ledger.md`, with a hard gate from 2026-12-10.

## Stage status

- 2026-12-09: plan written.
- 2026-12-10 08:35 ET: Step 0 started. Run record `batches/run_records/amalia_run_20261210.md`. Using the 08:13 export pulled by the Nevada chat.
- 2026-12-10 (midday) ET: paused at the usage limit. Sources built for Georgia, North Carolina, Missouri, Tennessee, Nebraska, Colorado, South Carolina, Alabama (Florida building). Tennessee, Missouri and North Carolina swept, statewide parts mostly back; no merge, packet or commit yet. Resume from the last two lines of `batches/run_records/amalia_run_20261210.md`.
