# Tennessee update plan

Tennessee is a full-state update for Amalia Llano's review page, built 2026-12-10 as Wave 2 of the Amalia states run (`notes/amalia_states_run_plan_2026-12-09.md`, `batches/run_records/amalia_stage_a_brief.md`). Scope tag `us-tn`, postal TN. Every plant in the scoped export gets read and cited or answered, and so does every TVA environmental review, board action, permit, queue request, local record and news story. This file holds the plan and what Stage A found; the state facts every run needs are in `note.md`.

## Decisions

Settled by the request (2026-12-10):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`). Add `batches/us-tn/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives. The 19 units under construction and the four placeholders go first.
- Amalia marked Tennessee done in the Update sheet this cycle, so her Q4 2026 rows are the baseline (below). The run compares every value to hers, keeps what is still true and stages only differences with a newer source.
- Models follow `docs/workflows.md`. The harvesters and the per-plant sweep run on Sonnet. The scope-wide agent, the resource plan reading and the location review run on Opus.

For Baird to confirm before Stage C:

1. The four "TVA 2026 IRP power station" placeholders (1,430, 1,430, 884 and 2,145 MW). Default: resolve each to a real TVA project when the 2026 plan tables, the 2026-08-20 board slides and a TVA environmental review name one (a rename plus owner, location and status edit). A placeholder that matches no project stays a placeholder and is answered in a question.
2. The Final 2026 plan was approved 2026-08-20 and the US IRPs tab row still describes the 2025 draft. Default: the run stages nothing in the tab (the repo never writes it) and lists the corrected note text in `irp_plans.json` for Baird to paste.
3. Project River (Bradley County, Wright Family, 1,000 MW) is not found in any permit, queue or local record yet. Default: keep it, answer it in a question with what was searched, and do not change its status without a source.
4. The Kingston court ruling reported in September 2026 (advocacy press release only so far). Default: the run reads the court order itself before any status change at Kingston.

## What the export already shows

Scoped export (`scripts/gem_export_gogpt_scoped.csv`, State/Province Tennessee, pulled 2026-12-09): 95 unit rows at 17 plants. Statuses: 58 operating, 19 construction, 8 retired, 5 announced, 4 pre-construction, 1 shelved.

| Plant | Plant ID | County | Units and status | MW |
|---|---|---|---|---|
| Allen Fossil Plant | L100000104184 | Shelby | 1 construction, 3 operating, 2 retired | 1,611 |
| Brownsville Peaking power station | L100000402314 | Haywood | 4 operating | 460 |
| Cheatham County power plant | L100001025926 | Cheatham | 1 shelved, location approximate | 900 |
| Colossus 1 power station | L100001047326 | Shelby | 1 operating (xAI) | 248 |
| Cumberland Steam Plant | L100000104186 | Stewart | 2 combined cycle units under construction | 1,556 |
| Gallatin Fossil Plant | L100000104187 | Sumner | 8 operating | 664 |
| Gleason Generating Facility | L100000402317 | Weakley | 3 operating | 567 |
| John Sevier Fossil Plant | L100000104188 | Hawkins | 1 operating | 997 |
| Johnsonville Combustion Turbine Plant 2 | L100001023646 | Humphreys | 10 operating | 658 |
| Johnsonville Fossil Plant | L100000104189 | Humphreys | 14 operating, 6 retired | 1,428 |
| Kingston Energy Complex | L100001047059 | Roane | 1 operating, 16 construction | 1,831 |
| Lagoon Creek power station | L100000402321 | Haywood | 13 operating, 4 pre-construction | 1,978 |
| Project River power station | L100001089353 | Bradley and Cleveland | 1 announced (Wright Family) | 1,000 |
| TVA 2026 IRP power station 1 to 4 | L100001061896, 898, 899, 900 | none (approximate) | announced | 1,430, 1,430, 884, 2,145 |

The unfiltered export (`scripts/gem_export_gogpt.csv`, 137 Tennessee rows) adds TVA coal that the gas plants replace or sit beside: Allen units 1 to 3 (retired), Bull Run 1 (retired, 950 MW), Cumberland 1 and 2 (operating, 1,300 MW each, planned retirement 2030 and 2033), Gallatin 1 to 4 (operating, planned retirement 2035), John Sevier 1 to 4 (retired), Johnsonville 1 to 10 (retired), Kingston 1 to 9 (operating, planned retirement 2035), Watts Bar (retired), and two mills, Bowater Calhoun (retired) and Counce (Packaging Corporation of America, 50 and 22.5 MW, mixed fuel). The February 2026 supplemental statements keep the Kingston and Cumberland coal units, so the planned retirement years there are the first thing to check.

## Amalia Llano's Q4 2026 rows (the baseline)

29 of the 95 unit rows have Researcher Amalia Llano and Last Updated 2026-11-04. Researcher counts overall: Amalia Llano 29, Natalia Fretz 26, Sarah Clark 20, Jenny Martos 20. Her rows:

- Allen Fossil Plant unit 1 (construction, 199.8 MW).
- Cheatham County power plant unit 1 (shelved, 900 MW). The note is Natalia's from 5/15/25 and calls it a peaker plant.
- Cumberland Steam Plant combined cycle units CC1 and CC2 (construction, 777.8 MW each). Her note says TVA withdrew the coal retirements in February 2026.
- Kingston Energy Complex units 2 to 16 and CC (construction, 65.8 MW each and 777.8 MW for the combined cycle). The note (NF 6/19/2026) says the replacement links were removed because the new gas plant runs alongside the coal plant.
- Lagoon Creek power station GT13 to GT16 (pre-construction, 87.5 MW each). Her ALQ42026 note says TVA plans four more turbines at the existing site.
- Project River power station unit 1 (announced, 1,000 MW). Her ALQ42026 note gives 1,860 MW total and 1,500 MW onsite.
- TVA 2026 IRP power station 1 to 4 (announced, 1,430, 1,430, 884 and 2,145 MW).

The Lagoon Creek combined cycle and GT1 to GT12 rows also carry her ALQ42026 note but sit under Sarah Clark with Last Updated 2021-10-26, so they were noted and not touched. Check them first.

## State context

See `note.md`. In short: TVA owns the plants and no state commission regulates it, so the record is TVA's environmental review pages, Board meeting pages and plan page. TDEC and four local programs issue air permits. The queue is behind a sign-in. Shelby County holds the xAI and Allen permits and posts no archive.

## Access probed (2026-12-10)

Every attempt is in `scopes/us-tn/access_attempts.jsonl`. Summary:

- TVA environmental reviews: list page of 301 reviews and every detail page read through the fetch ladder (curl with browser impersonation). Documents sit on a TVA content network and download with plain GET. Proven.
- TVA plan page, Board page and meeting archive pages: read through the ladder. The Final 2026 plan volumes, executive summary and data tables download.
- TDEC data viewer: an Oracle APEX application behind an AWS firewall. A plain request gets an empty 202. A cookie earned by real Chrome and replayed through curl_cffi works. The firewall allows about 40 calls in 20 minutes before it answers a captcha (405). `tdec_lib.py` paces at 2.5 seconds, waits and re-earns the cookie when it is challenged, and stops cleanly. The search is the quick filter call (`QUICK_FILTER` on the worksheet plugin), verified on Kingston. The permit page and its documents download (permit 981915, a 1.38 MB PDF). The documents list pages 15 at a time, and the paging call is not settled, so the reader lists the newest ones and says how many it did not list.
- TDEC notices page: 113 notice PDFs listed and parsed.
- Shelby County Health Department, Knox County, Chattanooga-Hamilton County and Metro Nashville notice pages: read. All post current notices only.
- Berkeley Lab Queued Up file: read by `pull_queues.py --state TN` (322 TVA rows in Tennessee, 36 gas or oil, 107 with no fuel shown, 19 to answer).
- TVA OASIS (OATI): the page is a stub and the queue is behind a sign-in.
- Local government sites: Metro Nashville through the Legistar API (works). Memphis City Council agendas as PDFs on memphistn.gov (works). Shelby County Legistar API and calendar refuse scripts, and its Agenda Center holds no categories. Cheatham, Weakley, Hawkins, Humphreys, Roane, Bradley, Cleveland, Hamilton, Knox, Sumner, Gallatin, Anderson and Brownsville sites read. The sites of Stewart County and Haywood County did not connect.

## Human walls

1. Shelby County Health Department air permit files for Allen and every xAI site. A public records request, because no permit search or archive is posted.
2. The current TVA generator interconnection queue, behind a TVA OASIS login. A person exports the table, or asks TVA Transmission Planning.
3. Agendas from Stewart County and Cumberland City, Haywood County, Chattanooga and Hamilton County planning, Warren County and the smaller industrial development boards.
4. Knox, Chattanooga-Hamilton and Davidson County permit files if a lead appears there (no GEM plant sits in those counties today).
5. Business entity searches for new project companies, if the script read of the Secretary of State search fails.

## Manual rules that bite here

- A TVA status change is green only on two independent publishers. A TVA review page and a TVA board slide are both TVA, so they count as one. Pair TVA with a permit, a court order or news that names the plant.
- Capacity is electrical nameplate. TVA environmental reviews state megawatts for the project and sometimes a different figure for the turbines. Quote the sentence and use the electrical figure.
- Start year is never filled for shelved or cancelled units. Mothballed units never get a retired year.
- Batteries are never staged or asked about. Cheatham County and several TVA reviews pair turbines with a battery. Read the gas turbines only.
- gem.wiki and globalenergymonitor.org are never cited. TVA is not regulated by TDEC for its own plants' air permits (TDEC does issue them, except in Shelby County).

## New tooling

- `scopes/us-tn/tva_lib.py`: shared TVA readers (review list and pages, Board meetings, plan page, document download). Alabama, Mississippi and Kentucky scopes import it the way Nevada and Idaho import the New Jersey library.
- `scopes/us-tn/tdec_lib.py`: the TDEC APEX session, search, permit page and document download.
- `scopes/us-tn/harvest_permits.py`, `harvest_psc.py` and `harvest_local.py`, with offline `--match-only` rebuilds and tests `tests/test_harvest_permits_tennessee.py`, `test_harvest_psc_tennessee.py` and `test_harvest_local_tennessee.py` (fixtures in `tests/fixtures/harvest_tn/`).
- `scopes/us-tn/queues.json`, `irp_plans.json` and `coverage.json`.

## Known leads

- Kingston: TDEC construction permit 981915 (sources 25 to 48, the gas plant, issued 2024-11-15, appeal filed 2024-12-16); TDEC consent order APC26-0158 of 2026-08-21; the February 2026 supplemental statement; the reported September 2026 court ruling.
- Cumberland: two combined cycle units under construction and the supplemental statement that keeps both coal units.
- Cheatham County Generation Site: 900 MW of turbines and a battery, a final statement and decision; GEM still has the unit shelved with an approximate point.
- Allen: six aeroderivative turbines of about 200 MW, record of decision 2025, commercial operation in 2026 or 2027, permitted by Shelby County.
- Johnsonville: an aeroderivative project and a review for continued operation of combustion turbine units 1 to 10.
- Lagoon Creek: four more turbines; Brownsville and Gleason have no new review yet.
- Memphis Regional Megasite power supply review (Haywood and Fayette counties).
- New Caledonia gas plant (Lowndes County, Mississippi, 500 MW, decision February 2025) and the Paradise and Colbert turbine plants belong to the Mississippi, Kentucky and Alabama scopes. Read their reviews once through `tva_lib.py`.
- xAI Colossus 1 (15 Solar SMT-130 turbines, permit 2025-07-02, appealed), the 35 turbines reported on site, Colossus 2 at 5420 Tulane Road and its power from the Southaven plant (Mississippi, 41 turbines, permit 2026-03-10, appealed), and TVA's February 2026 approval of up to 300 MW for xAI.
- A McMinnville data center campus of 25 MW (Warren County) and any other large load site the Board slides name.
- The 2026 Tennessee self-generation law for data centers.

## The run

Stage A (this file, done 2026-12-10): scope folder, harvesters, tests, access proof. Stage B: pull the export, `scope_filter.py`, `data_center_fleets.py --state Tennessee`, the TDEC and TVA harvests in full, `pull_queues.py --state TN`, `irp_sheet.py --state TN`, `captive_lng.py --state Tennessee`, `match_ids.py --state TN`, `validation_report.py --state Tennessee`, `check_existing_links.py`. Stage C: briefs, sweep, assemble, gates, build, review page. Timing for a full harvest: the TVA review harvest takes about 10 minutes, the local harvest about 20 minutes, and the TDEC harvest 25 to 40 minutes because of the firewall pacing.

Stage status: Stage A built and proven offline on 2026-12-10. Not yet run in full.
