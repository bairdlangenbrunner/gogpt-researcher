# Research pass: Baird's own US states, run from the personal Claude login

Written 2026-12-10. Goal: every US state assigned to Baird Langenbrunner on the Researcher Country Assignments tab of the Q4 2026 Update V2 sheet has a gate clean packet ready for the `baird` review page. Research runs in a Claude Code session on the personal login (`~/.claude`). Publishing the page happens afterwards in a session on the work login (`~/.claude-gem`). This run follows `notes/autonomous_run_plan_2026-12-01.md` in every rule not changed here (do not pause for Baird, the model table, how to decide, effort limits, what still stops a step, the report format), `notes/warda_states_run_plan_2026-12-08.md` for the colleague baseline rule, and `notes/amalia_states_run_plan_2026-12-09.md` for the access ledger. Where they disagree with this file, this file wins.

## Baird's states

Read from the assignments tab on 2026-12-10. Plant and unit counts are from the scoped export pulled 2026-12-10 at 08:13.

| Wave | State | Tag | Sheet status | Days on sheet | Plants | Units | In development units | What exists now |
|---|---|---|---|---|---|---|---|---|
| 1 | Arizona | `us-az` | to do | 2.0 | 42 | 128 | 31 | Packet of 2026-12-01 (unattended run), on Amalia's page. Follow-on only. |
| 1 | Kentucky | `us-ky` | done | 1.5 | 26 | 77 | 20 | Packet from November on the `baird` page. Gate check only. |
| 2 | Texas | `us-tx` | to do | 15.0 | 281 | 605 | 210 | `note.md` and the pilot `plan.md`. No harvesters, no batch. |
| 2 | Pennsylvania | `us-pa` | to do | 3.0 | 61 | 117 | 39 | Nothing. |
| 3 | Ohio | `us-oh` | to do | 3.5 | 49 | 138 | 59 | Nothing. |
| 3 | Indiana | `us-in` | to do | 3.5 | 57 | 116 | 50 | Nothing. |
| 4 | Louisiana | `us-la` | to do | 3.0 | 65 | 122 | 37 | Nothing. |
| 5 | Illinois | `us-il` | done | 0.5 | 57 | 196 | 36 | Packet of 2026-10-22 on the `baird` page. Catch-up follow-on. |

About 513 plants need a full pass, plus three catch-ups.

## The order and why

1. The December 9 check-in put Texas, Pennsylvania, Arizona and Ohio first, before the next check-in around 2026-12-16. Louisiana and Indiana are also Baird's and high priority on the sheet, so they follow.
2. Wave 1 is small and quick (Arizona follow-on, Kentucky gate check) and runs while Texas Stage A builds. Texas Stage A is the longest step of the run: a TCEQ permit harvester and an ERCOT queue reader do not exist yet.
3. Texas is swept in chunks, in-development plants first, with Pennsylvania's sweep beside it.
4. Illinois last: its packet is already on the page.

Two sweeps at once from Wave 2 on, one Sonnet sweep per state, each `--group-max 5`. Stage A for the next wave builds in the background.

## Running on the personal login: what changes

The research chain does not depend on which Claude account is signed in. The `gws` wrappers carry their own Google sign-in, the database pull uses `GEM_READONLY_DB_URL`, and the project memory, hooks and `CLAUDE.md` are shared between the two profiles. So Stages A to F run as usual. Four things differ.

- **No publishing from this session.** No Artifact publish, no ArtifactData reads, no `build_all.py --mark-published`. A page published from the personal login cannot have its decision log read from the work account. The session hook's "page is stale" lines are for the work session.
- **No `artifacts.json` edits during the run.** Amalia's run (started 2026-12-10 08:35) and the Nevada chat edit it too. The new staging folders go onto the `baird` page entry in the handoff step below, from the work session.
- **No review decisions are imported here.** `import_log.py` and the ledger `log` tab are work-session steps.
- **Usage is billed to the personal account.** Sonnet does the sweeps, plan reads and harvesters; Opus only the scope-wide merge and location hand-backs; Haiku the question fields and note fixes. If the personal account hits its limit mid-sweep, the sweep resumes from its shards; nothing is lost.

## Sharing the working tree with two other sessions

Amalia's run and the Nevada chat work in this same folder on `baird` at the same time.

- **Export.** Use the 08:13 export while it is under a day old. A state that starts after 08:13 on 2026-12-11 gets a fresh pull first, and the pull happens only when no other session is mid-sweep on the same file (check `batches/run_records/amalia_run_20261210.md` and the Nevada batch for a running sweep).
- **Commits.** Stage only this run's paths (`scopes/us-{tx,pa,oh,in,la}/`, `batches/us-{tx,pa,oh,in,la}/`, the follow-on folders, this plan, the run record). Never `git add -A`. Leave `ll.html` and the other sessions' files alone.
- **Shared scripts** (`harvest_lib.py`, `pull_queues.py`, `state_gate.py`, `build_state_brief.py`): changes come back from agents as patches; the main loop applies them with the tests passing, and says in the run record which other session might be affected.
- **Disk.** 40 GB free on 2026-12-10 with three runs downloading. Check `df -h` before each harvest. Under 20 GB, clean finished scopes with `clean_work.py` only.

## Step 0. Setup

1. `git branch --show-current` prints `baird`; `pytest tests/` passes.
2. `python scripts/export_to_dump.py` if the dump is older than the 08:13 export.
3. Create `batches/run_records/baird_run_20261210.md` with the report headings and start the decision log.
4. Colleague baseline. Texas rows edited in 2026 by other researchers keep their conventions (EIA and EIP IDs in Other IDs, TCEQ citations). In every state, rows with a Q4 2026 Last Updated date by someone other than Baird change only when a verified document disagrees. List them in `batches/<tag>/baseline_rows.json` and pass it to `build_state_brief.py`.
5. Start Stage A agents in the background: Texas first (one Sonnet agent for the TCEQ harvester and one for the ERCOT reader), Pennsylvania second.

## Per state: the full chain

Same as the other runs (`docs/workflows.md` §7, the Update SOP): worklist, validation report, no-tracker list, assigned comments, ID match, IRP tab, captive LNG, location candidates, existing links, permit harvest, data center fleets, queues, every resource plan read in full, local records, dedup, gate, deliverables, access ledger. Stages A (access and harvesters, `access_check.py`), B (start scripts and harvests), C (sweep), D (scope-wide search and Opus merge), E (location hand-backs), F (gate and deliverables), G (ledger, roster, commit).

## What each state needs built

- **Texas.** Permit record: TCEQ's Central Registry and the air permit records (new source review and Title V); harvester `scopes/us-tx/harvest_permits.py`. Queue: ERCOT has no reader in `pull_queues.py`; build one for the monthly GIS report (the public spreadsheet), so the queue is answered by script and not by hand. Commission: the Public Utility Commission's interchange, including the Texas Energy Fund loan program cases. Local records: county commissioners courts and appraisal district tax abatement (Chapter 312 and the old Chapter 313) agendas, which name data center and peaker projects early. TCEQ RN numbers, and ERCOT numbers when found, go in as additive Notes lines, never Other IDs (Texas rule, 2026-12-09). Plans: El Paso Electric, Southwestern Public Service (Xcel), Entergy Texas, SWEPCO, AEP Texas, Austin Energy, CPS Energy, municipal utilities and cooperatives (LCRA, Brazos, Golden Spread, Rayburn). The pilot plan's calibration sample is dropped; the pipeline has matured since it was written. Texas sweeps in four chunks: announced and pre-construction, construction and shelved, operating with open validation items or blank Data Sources, the rest of operating.
- **Pennsylvania.** Permit record: DEP eFACTS and the air quality permit documents; Allegheny County and Philadelphia keep their own air programs. Queue: PJM (reader exists). Commission: Public Utility Commission. Plans: PJM's own load forecast and regional plan; Pennsylvania utilities do not file resource plans, so the plan list is short and says so. Local records: township supervisors and county planning, heavy on data centers.
- **Ohio.** Permit record: Ohio EPA air permits (eDocument and the permit issuance list). Siting: the Ohio Power Siting Board docket, which covers every plant of 50 MW or more and is the main source here. Queue: PJM. Commission: PUCO. Local records: county commissioners and township trustees, data center fleets in central Ohio.
- **Indiana.** Permit record: IDEM's Virtual File Cabinet. Queues: MISO and PJM (readers exist). Commission: the Utility Regulatory Commission's online services, with certificate cases for each new plant. Plans: every investor-owned utility files an integrated resource plan (Duke Indiana, NIPSCO, AES Indiana, CenterPoint, Indiana Michigan Power), plus Hoosier, Indiana Municipal Power Agency and Wabash Valley.
- **Louisiana.** Permit record: LDEQ's EDMS document system. Queues: MISO and SPP. Commission: the Public Service Commission's document search. Plans: Entergy Louisiana, Cleco, SWEPCO, the cooperatives. Captive power is large here (refineries, petrochemicals, LNG terminals): the captive LNG sheet step matters most in this state.
- **Arizona follow-on.** Run today's `state_gate.py` against the December 1 staging and list every gate that fails, including `batteries` and `access-ledger`. Fixes go into `batches/us-az/staging_followon_20261210`, never into the old staging, which Amalia's page carries.
- **Kentucky.** Gate check only. A follow-on folder only if a gate fails.
- **Illinois follow-on.** Same as Arizona. The packet predates data center fleets as adds, the permit record system, local records, access proof, plans read in full, validation items as edits, add basics and batteries. If more than a third of its plants have gaps, it gets a full pass instead.

## Per state, delivered by the research session

Gate clean staging, the deliverable pair with a fresh stamp, `scopes/<tag>/access_ledger.md`, `drafts_for_baird.md`, the roster row filled (Baird Langenbrunner, `packet built`, the packet name, a one-line note), an `INDEX.md` line, a local commit on `baird`. The page is not built here.

## Handoff: publishing the `baird` page from the work login

When the research is done, sign in with the work account (`claude-gem` from the repo root) and ask it to "publish Baird's states to the baird review page". That session:

1. Re-checks `git branch --show-current`, `git status` and the run record, and that every state in it says gate clean.
2. Brings back any calls already made on the `baird` page before replacing it: ArtifactData `list` on the `logs` collection, then `review_app/import_log.py --reviewer <Baird's address> --dry-run`, then for real (`review_app/README.md`).
3. Runs `build_all.py --check`, then adds the new folders to the `baird` entry in `review_app/artifacts.json`: `batches/us-tx/staging`, `us-pa`, `us-oh`, `us-in`, `us-la`, the Arizona and Illinois follow-on folders, and Kentucky's if one was made. It also adds `batches/us-az/staging` so Arizona's first packet is on Baird's page; it stays on Amalia's page too unless Baird says otherwise.
4. `build_all.py --only baird`, publishes the printed file to https://claude.ai/artifact/FzpnLukuddsSKmdmTuetxm with capabilities `{db: {}, user: {scopes: ["profile"]}, downloads: true, assets: {}}`, then `build_all.py --mark-published baird`.
5. Commits `artifacts.json` and any imported decisions on `baird`. No push.

## The report

`batches/run_records/baird_run_20261210.md`, same outline as the December 1 report, plus the Access section from the Amalia plan.

## Decisions this plan takes unless Baird says otherwise

1. Order: Arizona and Kentucky checks, Texas with Pennsylvania, Ohio with Indiana, Louisiana, Illinois.
2. Texas skips the calibration pilot and runs the full state in four chunks.
3. An ERCOT queue reader is built rather than reading the queue by hand.
4. Arizona's first packet is added to the `baird` page and also stays on Amalia's.
5. Illinois and Arizona get gate-driven follow-ons, not full redos, unless the gap list is long.

## Stage status

- 2026-12-10: plan written.
