# Research pass: Warda Ajaz's twelve US states

Written 2026-12-08. This run covers every US state assigned to Warda Ajaz on the Researcher Country Assignments tab of the Q4 2026 Update V2 sheet, including the three she has already marked done. It follows `notes/autonomous_run_plan_2026-12-01.md` (the Virginia, Wyoming, Utah and Arizona run) in every rule not changed here: the one rule (do not pause for Baird), the model table, how to decide without Baird, the effort limits, what still stops a step, and the report format. Read that file first, then this one. Where they disagree, this file wins.

## The states and the order

Baird's call (2026-12-08): West Virginia, Arkansas and California first, since they carry the most in-development capacity among her open states.

Counts are from the scoped export pulled 2026-12-08 at 10:47. The sheet's in-development figures were set at the start of the cycle and are lower in several states.

| Wave | State | Tag | Sheet status | Plants | Units | In development (units, MW) | Queue markets | Reader exists |
|---|---|---|---|---|---|---|---|---|
| 1 | West Virginia | `us-wv` | to do | 16 | 27 | 15, 23,096 | PJM | yes |
| 1 | Arkansas | `us-ar` | to do | 27 | 42 | 18, 7,971 | MISO, SPP | yes |
| 1 | California | `us-ca` | to do | 139 | 246 | 7, 1,723 | CAISO, plus LADWP, SMUD, IID and other public utilities | no, read by hand |
| 2 | Minnesota | `us-mn` | to do | 30 | 46 | 7, 2,434 | MISO | yes |
| 2 | South Dakota | `us-sd` | to do | 12 | 18 | 5, 582 | SPP, MISO, Western Area Power | partly |
| 3 | New Jersey | `us-nj` | to do | 30 | 63 | 0 | PJM | yes |
| 3 | Delaware | `us-de` | to do | 7 | 13 | 0 | PJM | yes |
| 3 | Connecticut | `us-ct` | to do | 18 | 44 | 0 | ISO New England | no, read by hand |
| 3 | Massachusetts | `us-ma` | to do | 25 | 43 | 0 | ISO New England | no, read by hand |
| 4 | Nevada | `us-nv` | done | 22 | 56 | 9, 3,252 | NV Energy queue | no, read by hand |
| 4 | Idaho | `us-id` | done | 9 | 18 | 11, 2,846 | Idaho Power and PacifiCorp queues | no, read by hand |
| 4 | Alaska | `us-ak` | done | 10 | 19 | 1, 3,000 | none (Railbelt utilities) | not needed |

In all: 345 plants and 635 units. California alone holds 40 percent of the plants.

## What is the same as the December 1 run

- Every scope gets the full chain: fresh pull, worklist, validation report, no-tracker list, assigned comments, ID match, IRP tab, captive LNG, location candidates, existing links, permit harvest, data center fleets, queues, resource plans read in full, local records, dedup, gate, deliverables. `docs/workflows.md` §7 and the Update SOP are the recipe.
- Models: Sonnet for harvester building (one agent per state), the per-plant sweep (`--group-max 5`), plan reads and source-family search; Opus for each state's scope-wide merge and location hand-backs; Haiku for question fields and note fixes; scripts for everything a script can do.
- Effort limits, walls and gate-failure rounds as written there.
- No database writes, no Drive writes except the ledger `log` tab, no push. A local commit on `baird` at each stage boundary.

## What is different

**Review page.** These batches go to a new page named `warda` (reviewer Warda Ajaz) in `review_app/artifacts.json`, created as a new private artifact from the work profile at the first publish. Sharing it with Warda is Baird's step. Nothing goes on Amalia's page.

**Warda's edits are the baseline in every state.** She is editing states the sheet still calls to do (25 of 42 Arkansas rows on 2026-12-07). In all twelve states, Warda's own edits this cycle are the baseline: a value she changed in Q4 changes again only when a verified document disagrees, and the card says so (same rule as Amalia's rows in Virginia). Everything else gets the full pass. Idaho, Nevada and Alaska are marked done for Q4; their roster rows keep `done`, and the note column says a follow-on packet exists.

**Other sessions.** Another session was rebuilding the `dan` and `sandbox` pages this morning. Do not rebuild or publish a page another session holds, and never edit `artifacts.json` while that session is mid-publish; check `build_all.py --check` first.

## Step 0. Setup (main loop)

1. `git branch --show-current` prints `baird`; `pytest tests/` passes. The working tree has uncommitted review app changes from another session; do not include them in this run's commits.
2. Fresh pull chain and `export_to_dump.py`.
3. Create `batches/run_records/warda_run_20261208.md` with the report headings and start the decision log.
4. Start three Sonnet Stage A agents in the background, one each for West Virginia, Arkansas and California. Each probes access, writes `scopes/<tag>/plan.md` in the shape of `scopes/us-az/plan.md`, `note.md`, `coverage.json`, `queues.json`, `irp_plans.json`, the harvesters with offline tests, each calling `harvest_lib.log_download`. Shared files (`work/fetch_routes.json`, `docs/reference/site_access.md`, `irp_sheet.py` aliases) come back as patches for the main loop to apply.

## Wave 1

**West Virginia** (`us-wv`). Smallest of the three, highest capacity, so it sweeps first.

- Permit record system: the Department of Environmental Protection air permit records (permits, applications, draft notices). Siting: the Public Service Commission case system (siting certificates, certificates of convenience).
- Resource plans: Appalachian Power (AEP) and Mon Power and Potomac Edison (FirstEnergy), plus any cooperative or municipal plan found.
- Leads: data center sites with on-site gas generation, including those filed under the state's 2025 law for off-grid generation at large-load sites. Treat every announced site as a lead to verify, not a fact. Coal-to-gas conversions at existing coal plants (check the unfiltered export).
- Local records: county commissions and planning bodies for every lead and in-development plant.

**Arkansas** (`us-ar`).

- Permit record system: the Division of Environmental Quality permit database. Siting and plans: the Public Service Commission docket system.
- Resource plans: Entergy Arkansas, Southwestern Electric Power (SWEPCO), Oklahoma Gas and Electric, Empire District (Liberty), Arkansas Electric Cooperative Corporation and the large municipal systems (Conway, North Little Rock, Jonesboro, Paragould).
- Queues: MISO and SPP readers exist; add Arkansas settings.
- Leads: data center sites and their supply deals, the 18 in-development units, captive plants at industrial sites.

**California** (`us-ca`). The largest run so far after Virginia. Sweep it third, but start its harvesting during the West Virginia sweep.

- Permit record system: no single state system. It is the 35 local air districts (Bay Area, South Coast, San Joaquin Valley, Sacramento and others) plus the California Energy Commission docket, which holds siting cases and the small power plant exemption cases that many Santa Clara data centers file for backup generator fleets. `coverage.json` must name each district with a GEM plant or a lead as its own `permit_record` entry. Bay Area first, because data center backup fleets cluster in Santa Clara.
- Resource plans: the Public Utilities Commission integrated resource planning filings, plus the public utilities that plan on their own (Los Angeles Department of Water and Power, Sacramento Municipal Utility District, Imperial Irrigation District, Silicon Valley Power, Glendale, Burbank, Pasadena, Riverside, Anaheim, Turlock, Modesto and others) and the Northern California Power Agency and Southern California Public Power Authority.
- Queues: CAISO has no reader; read its public queue report by hand and answer it as `market CAISO`. Public utility queues likewise.
- Expect many retirements and once-through-cooling closures among 224 operating units, and many data center backup fleet adds. Cost will run high; report it.

## Waves 2 to 4

Stage A agents for each wave start in the background while the previous wave sweeps. Same chain, same rules.

- **Minnesota and South Dakota.** MISO and SPP readers exist. Minnesota's Public Utilities Commission eDockets and Pollution Control Agency permits; South Dakota's Public Utilities Commission and Department of Agriculture and Natural Resources permits. Plans: Xcel, Minnesota Power, Otter Tail, Great River Energy, Black Hills, Basin Electric, and the municipal agencies.
- **New Jersey, Delaware, Connecticut, Massachusetts.** No in-development units, so the work is validation items, data sources, statuses, retirements, location and discovery (data center fleets, queue requests, permits). ISO New England is read by hand. These four can share one Stage A agent.
- **Nevada, Idaho, Alaska.** Done states, rule above. NV Energy and Idaho Power plans; Idaho can use Wyoming's and Utah's PacifiCorp plan reads as a checklist but reads the plan again. Alaska's Railbelt utilities (Chugach, Matanuska, Golden Valley, Homer, Seward) and the Railbelt Reliability Council plan.

## Per state, delivered

As in the December 1 run: gate clean staging, the deliverable pair with a fresh stamp, the `warda` page rebuilt and republished, `drafts_for_baird.md`, the roster row filled (`Warda Ajaz`, `packet built`, packet name, one-line note), an `INDEX.md` line, and a local commit.

## Disk

71 GB free on 2026-12-08. California's air district and Energy Commission downloads may be large. Check `df -h` before each harvest and clean finished scopes with `clean_work.py` under 15 GB, as before.

## Decided by Baird (2026-12-08)

1. Unattended through Wave 1, then write the report and carry on with Waves 2 to 4.
2. The new `warda` review page is created private; Baird shares it with Warda.
3. Roster rows for done states keep `done`.

## Stage status

- 2026-12-08 17:18 ET: Step 0 started. On `baird`, 894 tests pass, fresh pull running, Wave 1 Stage A agents started.
- 2026-12-08 20:10 ET: Arkansas packet built, gate clean, on Warda's new page (https://claude.ai/artifact/B9g8VUdugkTsH36djPwqzU). West Virginia and California harvests still running.
