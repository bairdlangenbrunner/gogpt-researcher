# Ohio update plan

Ohio is a full-state update planned 2026-12-10 for Baird's own run (the personal-login plan in `notes/baird_states_run_plan_2026-12-10.md`). Scope tag `us-oh`, postal code OH. Every plant in the scoped export gets read and cited or answered, and so does every lead, air permit, siting case, commission case, local record and news story. Every script runs from the repo root unless it says `scripts/`. Nothing in Stage A touched staging, the review page or the database.

## Decisions

- Mode is `update`, every plant, in the order `worklist.py` gives. Models follow `docs/workflows.md`: harvesters and the per-plant sweep on Sonnet, the scope-wide agent, the resource plan reading and the location review on Opus.
- Ohio is Baird's state, so the batch goes to Baird's review page, not Amalia's.
- Data center backup fleets and behind-the-meter gas plants are adds at the usual thresholds. Batteries are never raised.

## What the export already shows (2026-12-10 pull)

- 138 unit rows at 49 plants: 75 operating, 36 pre-construction, 17 construction, 6 announced, 2 cancelled, 1 shelved and 1 retired. About 59 units are in development.
- Central Ohio data center plants: PowerConneX I and II, PowerConneX New Albany 3, PowerConneX Ashville (10 units), EdgeConneX New Albany North, Neo Power (Will-Power OH), Socrates North and South, Amazon Hilliard, Fairfield Energy Center (16 units) and Millersport (shelved).
- Merchant projects: CPV Oregon, CPV Walker, Chestnut Run, Bluegrass, Oregon Energy Park, Apollo, Troy Energy (one pre-construction unit) and Miami Fort (announced). Portsmouth Powered Land in Pike County is 9,200 MW and announced.
- Plants held by out-of-state utilities in the Owner column: Duke Energy Indiana and Duke Energy Kentucky (the Butler County plants), Appalachian Power, American Municipal Power, the City of Hamilton and Buckeye Power. None files a resource plan in Ohio.

## State context the sweep needs

- All of Ohio is in PJM. The wires companies sold their generation, so there are no Ohio resource plans; the cooperatives and municipal systems plan through Buckeye Power and American Municipal Power.
- The Power Siting Board certifies plants of 50 MW and more and takes letters of notification for 5 to 50 MW. Its cases are on the commission's docketing system, which sits behind a bot check.
- Ohio EPA air permits are all in the eDocument portal. A facility ID's third and fourth digits are the county (0145 Licking).
- AEP Ohio's large-load tariff pushes data centers to build their own generation. Look for generation described as behind the meter, fuel cells, or a campus with many engines.
- More detail is in `scopes/us-oh/note.md`.

## Stage status

Stage A finished 2026-12-10. Built: `oh_browser.py` and `oh_dis.py` (a real Chrome that clears the docketing system's bot check and hands a cookie to a fast client), `harvest_psc.py` (Power Siting Board and commission cases), `harvest_permits.py` (Ohio EPA air permits through eDocument, with ECHO as a cross-check), `harvest_local.py` (New Albany, Jerome Township, Pickaway, Fayette and Fairfield counties, Piketon), `queues.json`, `irp_plans.json`, `coverage.json` (see the access proof in `batches/us-oh/access_proof.json`), `access_attempts.jsonl` and three offline test files with saved samples in `tests/fixtures/harvest_oh/`. The harvests ran once on 2026-12-10 into `batches/us-oh/harvest/` and `scopes/us-oh/work/`: 131 relevant siting and commission cases (28 matched to plants, 33 key cases unmatched), 7,929 air permit document rows since 2025-01-01 folded into 2,698 facilities (37 plants matched, 165 power-like or data-center-like facilities unmatched, 25 data center sites in `_data_centers.md`), 92 local records with findings, and 156 PJM queue entries (36 to answer). The local harvest read only the newest 120 documents of each large body, so a full run reads the rest. The air permit run started at 2025-01-01; run it with `--since 2024-01-01` for the full window.

## Access, probed 2026-12-10

- **Docketing system** (dis.puc.state.oh.us): plain requests get an F5 "Request Rejected" page. A real Chrome clears it, and its cookie replays through `curl_cffi` at plain speed. A filing PDF sits behind a reCAPTCHA and only the Chrome session downloads it (about 18 seconds each). The older host dis.puc.ohio.gov times out. `fetch.py`'s ladder reports the rejection page as a 200 and does not move on, so `access_check.py` cannot prove the entry; the entry carries a wall sentence and the Power Siting Board's own case pages (opsb.ohio.gov/cases/<case>) are the proven second copy.
- **Ohio EPA eDocument**: the real host is h14221.hylandcloudgov.com/PublicPortal. No sign-in. The older edocpub.epa.ohio.gov address gives a captcha. Results cap at 2,000 per search, so the harvester splits date windows.
- **Ohio EPA public notice search**: redirects to an OHID sign-in. The eDocument draft rows carry the same notices.
- **New Albany**: a bot check blocks plain requests; the ladder's Chrome route reads the WordPress media API.
- **PJM queue and plans**: open files.

## Human walls

- Ohio EPA public notice search (OHID sign-in): a person signs in only to find a notice that never reached eDocument.
- Docketing system filing PDFs: the harvester downloads them; a person saves one by hand if two tries fail.
- Local bodies that post nothing a script lists: Licking County commissioners, Jersey Township, Union County, Pike County, Hilliard, Oregon, Wood County and Bowling Green, Carroll County, Franklin County and Columbus. A person asks each clerk. Licking County (the Neo, PowerConneX, Socrates and EdgeConneX sites) and Pike County (Portsmouth Powered Land) go first.

## What a full run fetches

- `harvest_permits.py`: every air permit document since 2024-01-01 (about 11,000 rows in 36 monthly searches, about 15 minutes), then up to three permit PDFs for each plant or lead match and one for each other power-like facility. The PDFs run to a few hundred MB in `scopes/us-oh/work/permits/docs/`.
- `harvest_psc.py`: the siting and commission case lists since 2023 (about 3 minutes), then up to four filings of each key case through Chrome (about 20 seconds each).
- `harvest_local.py`: about 1,500 listed documents since 2025-01-01, reads the newest 120 per body.
- `pull_queues.py --state OH`: one PJM XML and one cycle post (about 2 minutes).

## Known leads the run must settle (each becomes a record or a coverage answer)

- **Will-Power OH LLC (Neo):** facility 0145000627 in Licking County, draft permit P0140740 (November 2026), and a string of Power Siting Board letters (25-0185, 25-0325, 25-0781, 25-0973, 26-0236, 26-0345, 26-0752, 26-0802, 26-0837-EL-BLN, 26-1094-EL-BGA, 25-0188-EL-BGN, 26-0627-EL-BGN). The June 2026 approval was for a 250 MW plant at Clover Valley and Harrison roads; the GEM plant is 682 MW. Check which case belongs to which GEM unit.
- **EdgeConneX New Albany North:** draft permit P0140005 (facility 0145000626, November 2026).
- **PowerConneX:** cases 25-0302, 26-0196 (Ashville), 26-0361 (New Albany 3).
- **Amazon campuses CMH02, CMH18, CMH47, CMH072 and CMH232** in Licking, Franklin and Shelby counties: engine fleets that may reach 50 MW.
- **Bowling Green 5 MW data center** (Wood County, P0141605).
- **Unmatched Power Siting Board cases:** 23-0045 Clear Mountain Energy Center, 24-1029-EL-BGA Juliet Energy Project, 24-1124 and 25-1094 Flint Grid, 25-0970 Hamden Energy, 26-0169 STY Power Generation Facility, 26-0336 and 26-0714 Hecate Energy Highland, 26-0746 and 26-1070 Portsmouth Gas DevCo, and 26-0759-EL-BGA Appalachian Power Company.
- **Plans:** PJM load forecast and transmission plan, Duke Energy Kentucky and Indiana plans, the Buckeye Power slide deck, American Municipal Power's plan when published, the City of Hamilton.
- **Fuel cells and Williams' Socrates projects:** check the commission's large-load and special arrangement cases.

## The run

A. **Start and build.** Fresh pull, `pull_gem_db.py --map-only`, `scope_filter.py`, `export_to_dump.py`. Rerun `worklist.py --state Ohio`, `validation_report.py --state Ohio`, `assigned_comments.py`, `no_tracker.py`, `eia860m.py`, `match_ids.py --state Ohio`, `irp_sheet.py --state Ohio` (the tab's utility names need aliases; see the Stage A report), `captive_lng.py --state Ohio` and `location_candidates.py`. Re-run `access_check.py --scope us-oh`.

B. **Harvest.** `scopes/us-oh/harvest_psc.py`, `harvest_permits.py` and `harvest_local.py`, then `pull_queues.py --state OH`, `data_center_fleets.py --state Ohio`, `irp_plans.py --state Ohio`, `check_existing_links.py --state Ohio --batch batches/us-oh` and `access_audit.py batches/us-oh --retry`.

C. **Briefs and sweep.** `build_state_brief.py --state Ohio --mode update --scope all --batch batches/us-oh` with the worklist, validation, ID, IRP, captive, location, queue and data center files, then `build_sweep_args.py` and the `state-sweep` workflow. Group the sweep: Fairfield Energy Center and Millersport together; Socrates North and South together; PowerConneX plants as one group; the Butler County plants (Madison, Woodsdale, Dicks Creek, Middletown) as one; the operating combined cycles in groups of about four.

D. **Location.** The plants with approximate or blank coordinates go through `docs/reference/location.md`.

E. **Assemble and gate.** `assemble_state.py`, `dedup_check.py --batch batches/us-oh`, `state_gate.py --batch batches/us-oh ...`, `qc_checks.py --staged` with zero errors, and `entity_lookup.py` for every new owner.

F. **Deliverables and page.** `build_review_package.py --staging-dir batches/us-oh/staging --scope us-oh --mode update` with a fresh stamp, then add the batch to Baird's page and republish.

## What done looks like

Every plant, lead, permit, case and plan in this file has a record or an answer in `coverage.json`. The gate passes, `validation_report.py --closeout` prints CLOSE-OUT CLEAN and `assigned_comments.py --closeout` prints COMMENTS CLEAN.
