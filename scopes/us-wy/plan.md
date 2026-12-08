# Wyoming update plan

Wyoming is a full-state update for Amalia Llano's review page, planned 2026-11-24 on the Wisconsin, New Mexico and Kentucky pattern (`scopes/us-wi/plan.md`). It is paired with Utah (`scopes/us-ut/plan.md`) because PacifiCorp dominates both states and its resource plan covers both, so the plan is read once and reused. Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county and city record and news story. Scope tag `us-wy`. This plan is written only: no harvester, coverage file, briefs or staging exist yet. Stage A below builds them.

## Decisions

Settled by the request (Baird 2026-11-24):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`, https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL). Add `batches/us-wy/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives (17 priority-1 rows first, then the two priority-2 rows, then the rest).
- Queues: Wyoming has no ISO. Read the PacifiCorp and Black Hills OASIS queues, with the Berkeley Lab "Queued Up" file as the fallback, the way Kentucky does (`scopes/us-ky/queues.json`).
- Data center engine fleets and gas plants at the summed 50 MW threshold are adds.
- Models per step follow `docs/workflows.md`. Harvesters and the per-plant sweep run on Sonnet. The scope-wide agent, the resource plan reading and the location review run on Opus. Gates and merge calls stay in the main loop.

Answered by Baird 2026-11-25 (these settle the list below): project calls, including Shute Creek, Prometheus and Evanston and the conversion timepoints, are the run's to make and go on the review page as staged suggestions under the usual rules, nothing waits for Baird; PacifiCorp's plan is read in full here and again in the Utah run, as often as each state needs; the order is Virginia, Wyoming, Utah, Arizona, Georgia, then North Carolina.

For Baird to confirm:

- **Nobody is working Wyoming right now.** No row carries an "ALQ42026" note. Andrew Mkali edited the in-development rows in spring 2026 and holds the one open comment thread (see below). Confirm Amalia has not started, and treat those edits as the baseline.
- **The open comment thread** on Prometheus Hyperscale Phase 1 (Jenny Martos, 2026-01-08, assigned to Andrew Mkali) asks whether it is separate from Evanston. The run answers it with an edit or a question on each plant. Closing it is a web-form step for a person.
- **Does the Wyoming Industrial Siting Council count as a permit record system?** It handles large facilities by application and is a second record beside the Air Quality Division. This plan lists both.
- **Dave Johnston, Jim Bridger and Naughton** are coal plants with gas conversions staged as second timepoints. Confirm that the EIA coal-only listing should not drive any change.

## What the export already shows (2026-11-24 pull)

24 scoped rows at 11 plants: 4 operating, 17 in development (9,506 MW on the roster row), 2 shelved and 1 cancelled. Priorities: 17 at 1, 2 at 2, 3 at 4, 1 at 5 and 1 at 9.

- **In development:**
  - BFC Power and Cheyenne Power Hub units 1 and 2, Cheyenne: 1,350 MW each, pre-construction, 2027. Owned 50% Crusoe and 50% Tallgrass. Open Air facility ID F032395. The data center is planned to scale to 10 GW.
  - Cheyenne Prairie generating station, Black Hills: blocks 1 to 4 at 108 MW each (2028 and 2029) and a 120 MW combined cycle (2027), announced. PB1 (132 MW) is operating. Open Air facility ID F024912. Owner shares sum to 108%, a validation error. EIA plant 57703 gives 100 MW for PB1, and the EIP sheet says proposed.
  - Dave Johnston units 1, 2 and 4, second timepoint: 113.6, 113.6 and 360 MW, announced, gas conversion in 2029, 2029 and 2030. EIA still shows coal operating.
  - Evanston power station: 1,200 MW, pre-construction. Owner Prometheus Hyperscale.
  - Prometheus Hyperscale power station (Phase 1), Casper, Natrona County: 1,500 MW, announced.
  - Frontier Carbon power station: 135 MW, pre-construction, assumed capacity.
  - Microsoft power station, Cheyenne: 384 MW diesel fleet, pre-construction. Open Air F032074, permit P0039454.
  - Naughton units 1 and 2, second timepoint: 192 and 256 MW, pre-construction, start 2026. Coal stopped in December 2025.
  - Seminoe Power Project, Carbon County: 2,000 MW, pre-construction, 2028. Owner Anschutz. Open Air F032397.
  - Jim Bridger units 1 to 4, second timepoint: 578, 586, 578 and 584 MW. Units 1 and 2 are operating (2024 gas conversion). Units 3 and 4 are shelved. Owners PacifiCorp 66% and Idaho Power 33%.
- **Operating:** Cheyenne Prairie PB1 (132 MW), Jim Bridger 1 and 2, and Naughton 3 (384 MW; EIA says 326.4 MW, start 2021).
- **Cancelled:** Neil Simpson Plant II (90 MW, Black Hills Power).
- **Coal side, unfiltered export:** Dave Johnston timepoint 1 and unit 3, Dry Fork, Laramie River, Wygen I to III, Wyodak, and the Naughton and Bridger coal timepoints. Kept visible for conversion checks.
- **Start scripts, run 2026-11-24:**
  - **Validation report:** 33 fix items at 11 plants. Undated status steps on most plants. Cheyenne Prairie owner percentages add to 108%. Dave Johnston owner and location have no source. Jim Bridger location, and carbon capture sources on four units. Naughton owner, location and carbon capture sources on three units. 42 coal-only items are ignored.
  - **Comments:** one open thread (Prometheus Hyperscale Phase 1) and one completed (Bridger capacity, 2024).
  - **Location:** 4 plants with approximate points: Evanston, Frontier Carbon, Prometheus and Seminoe.
  - **IDs:** 16 research tasks, no IDs to type, 6 problems (below).
  - **Captive LNG sheet:** no Wyoming row.
  - **Data center plants already in GEM:** BFC, Evanston, Frontier Carbon, Microsoft, Prometheus and Seminoe.

## ID join results to read with care

- Four Bridger and Naughton gas generator IDs are missing in EIA, because EIA still lists the coal units. Neil Simpson Plant II and Dave Johnston are also coal only in EIA. Do not take that as evidence against the conversions.
- Cheyenne Prairie PB1 is 132 MW in GEM and 100 MW in EIA. Read the permit and the Black Hills filings for the nameplate.
- Naughton 3 is 384 MW in GEM and 326.4 MW in EIA. Same question.
- Possible new plants: Shute Creek Facility (EIA 56312, Exxon, Lincoln County, three 48 MW turbines, 144 MW, operating) and two Sierra Club planned rows ("Pacificorp CC3 364 MW" and "CT4 403 MW"), reference only.
- The IRP tab holds a PacifiCorp row pointing at the January 30, 2026 draft of the 2025 IRP update (`2025_IRP-UPDATE-DRAFT_2026-01-30.pdf`). Dave Johnston, Bridger and Naughton each carry an IRP task on their own brief.

## State context the sweep needs

- **Grid.** No ISO. PacifiCorp (Rocky Mountain Power) owns most of the transmission, Black Hills (Cheyenne Light, Fuel and Power, and Black Hills Power) serves Cheyenne and the northeast, and Basin Electric and its members the Powder River Basin and the east. WAPA and Tri-State also own lines.
- **Regulator.** The Wyoming Public Service Commission (PSC) issues Certificates of Public Convenience and Necessity for utility plants. The Industrial Siting Council (Department of Environmental Quality, Industrial Siting Division) permits large facilities above a cost threshold, which captures the biggest data center and power projects. The Wyoming Office of State Lands and the county commissions also take actions.
- **Air permits.** The Air Quality Division (AQD) of the Department of Environmental Quality (DEQ) permits the state. Its record system is Open Air (`openair.wyo.gov`), a JavaServer Faces app with a session. Each facility has an ID such as F032395.
- **Resource plans.** PacifiCorp's 2025 plan and the January 2026 update cover both states. Idaho Power's plan covers its Bridger share. Black Hills, Basin Electric and Tri-State file their own. All are listed in `scopes/us-wy/irp_plans.json` and read in full each batch, every portfolio.
- **Counties.** Laramie (Cheyenne, with the Crusoe and Microsoft sites), Natrona (Casper), Carbon (Seminoe), Uinta (Evanston), Converse, Sweetwater, Lincoln (Shute Creek) and Campbell.

## Access, probed 2026-11-24

Probed with `python scripts/fetch.py <url> --head 2000`. Worked with plain curl unless noted.

- **Air Quality Division, `deq.wyoming.gov/aqd`:** 200.
- **Open Air, `openair.wyo.gov`:** 200, redirects to `/disclaimer.jsf`, an "IMPACT Home" page. It is a JSF session: accept the disclaimer, carry the cookie and the `javax.faces.ViewState`, then search by facility. This needs a script (Stage A); it is not a wall. The facility IDs above are the first targets.
- **Industrial Siting Division, `deq.wyoming.gov/industrial-siting-2/isd/`:** 200 after a redirect from `/isd/`. Council notices and applications are read here.
- **PSC, `psc.wyo.gov`:** 200 (a Google Sites page). The document system `dms.psc.wyo.gov` returned status 000 through `fetch.py` and the Wayback lookup has no snapshot for it. A search for the right docket address is the first Stage A task, and the real-Chrome step is tried before the host is called blocked.
- **Black Hills `blackhillsenergy.com`, Basin Electric `basinelectric.com`:** 200.
- **City of Cheyenne, `cheyennecity.org`:** 200 only with the `cf_impersonate` route, which `fetch.py` chose by itself. Agendas, planning commission packets and the Cheyenne Board of Public Utilities are read from there.
- **Laramie County, `laramiecounty.com`:** status 000 through the ladder. Wayback has a 2025-03-23 snapshot. Stage A tries real Chrome next, and finds the county's agenda host (likely Legistar or Granicus).
- **Lincoln County, `lincolncountywy.gov`:** 200.
- **PacifiCorp OASIS, `oasis.oati.com/ppw`:** a 455-byte OATI stub (insecure-TLS route). Black Hills OASIS is probed at build time.
- **PacifiCorp resource plan page, EPA RBLC and utah.gov legal notice equivalents:** the plan page returns 200. RBLC is an Angular app read through its own JSON calls. Wyoming legal notices are read from the Wyoming Press Association site.

## Human walls (expected)

- OATI queue pages that require an account. The script reads what is public and says what a person must open.
- Any county portal that needs a login for packets.
- No script ever signs in with Baird's credentials.

## Manual rules the run leans on

- One validated source is enough. A status change is green only with two independent publishers.
- Status Detail and Notes are additive, newest on top. Outdated notes go in a `qa` record with `concern_type` `notes_cleanup`.
- The add threshold is low: one verified source naming a project, its place and a capacity (or none) makes a record.
- Backup engine fleets at the summed nameplate threshold are adds (50 MW). Capacity unknown means add with capacity blank.
- Conversions are the second timepoint of a coal unit. A combined cycle block is one unit.
- Data Source cells merge. Wayback copies are citable. Never cite gem.wiki or globalenergymonitor.org. Sierra Club and EIP are reference only.
- Hydrogen columns are out of scope.
- Every add clears the web form checks: a unique plant name with no "phase" or "extension", Technology on every unit, a dated milestone and a Data Source for each value.

## Guardrails (all exist; nothing to build)

`state_gate.py` gates: access-proof, statewide-coverage, permit-system, local-records, chase, ids_followup, dedup, queues, data-centers, irp-plans, validation, location, additive, questions, watch-case, add-basics, unit-names and headers. `qc_checks.py --staged` must show zero errors before any deliverable is built.

## New tooling (build in Stage A, each with an offline test on saved sample pages)

1. **`scopes/us-wy/harvest_permits.py`**, built on `scripts/harvest_lib.py`. Opens Open Air through the JSF session, searches every GEM plant, every lead and every facility ID above, and downloads each permit, application and analysis document. Also reads the AQD's own permit pages and the Industrial Siting notices. Test: `tests/test_harvest_permits_wyoming.py` on saved JSF pages and one saved permit PDF, modeled on `tests/test_harvest_permits_kentucky.py`.
2. **`scopes/us-wy/harvest_psc.py`**: finds the working docket system, lists PacifiCorp, Black Hills and Basin Electric dockets for gas plants, certificates and resource plans, and downloads the filings. Test: `tests/test_harvest_psc_wyoming.py`, modeled on the Kentucky test.
3. **`scopes/us-wy/harvest_local.py`**: City of Cheyenne and Laramie County agendas and packets, the Board of Public Utilities, and Natrona, Carbon, Uinta, Converse, Sweetwater and Lincoln county records. Test: `tests/test_harvest_local_wyoming.py`, modeled on the Kentucky test.
4. **`scopes/us-wy/queues.json`**: `state` WY, `name` Wyoming, `markets` PACE (PacifiCorp East), CLPT (Cheyenne Light), BHP (Black Hills Power) and WAPA, `lbnl_entities` mapping PACE to PacifiCorp, CLPT to CLPT, BHP to BHP and WAPA to WAPA-IS, and `known` patterns from the Queued Up rows below. Live OASIS postings are read by hand and answered as `market <name>`.
   - Active gas rows to seed `known`: PacifiCorp T2-017 (Converse, Windstar, 599.7 MW), T2-033 and T2-034 (Sweetwater, Anticline, 600 MW each), C2-48 and PIS005 (Naughton, 48 MW). Cheyenne Light G22, G30 and G31 (115 MW each, Cheyenne Prairie substation), several 2025 rows of 115 and 40 MW, and one 600 MW gas plus battery tap. The file lags the live queue by up to a year.
5. **`scopes/us-wy/coverage.json`**: Open Air as `permit_record` (every GEM plant and lead searched by name), the AQD notices as `permit_notices`, county and city agendas as `local_records`, plus the Industrial Siting Council, PSC dockets, the OASIS pages, RBLC, the Black Hills, Basin Electric and Tri-State pages, EIA, news and the Wyoming Business Council.
6. **`scopes/us-wy/irp_plans.json`**: PacifiCorp 2025 plan and update (shared with Utah), Idaho Power, Black Hills, Basin Electric, Tri-State and the municipal systems.
7. **`scripts/fetch.py` host rules**: add `openair.wyo.gov`, `dms.psc.wyo.gov` and `laramiecounty.com` to `work/fetch_routes.json` once the probes settle.

## Known leads the run must settle

- **Cheyenne Crusoe and Tallgrass site** (BFC Power, Cheyenne Power Hub): permit F032395, any second application, the 10 GW scale-up, and Black Hills' interconnection.
- **Prometheus Hyperscale and Evanston.** The open comment asks if they are separate. Read the Uinta County and Natrona County records and the permits.
- **Microsoft Cheyenne generator fleet.** Permit P0039454, F032074. Read the application for engine count and nameplate. Other Cheyenne data center fleets (the Microsoft and Meta campuses and others) are checked by name.
- **Seminoe Power Project and Frontier Carbon.** Missing exact points and assumed capacities. Read the permits and the Carbon County record.
- **Cheyenne Prairie.** PB1 nameplate, the 108% ownership split, and the block 1 to 4 dates in the Black Hills filings.
- **Dave Johnston, Jim Bridger, Naughton.** Conversion dates, status of Bridger 3 and 4, carbon capture sources, owner and location sources, and the PacifiCorp portfolios and Idaho Power plan.
- **Queue leads.** PacifiCorp T2-017, T2-033 and T2-034 and the Cheyenne Light rows. Add any plant that clears the threshold.
- **Shute Creek Facility** (Exxon, 144 MW): add as an operating plant if the permit and EIA agree.
- **Neil Simpson Plant II:** confirm the cancelled status and date with a Black Hills source.

## The run

Same stages as Wisconsin.

- **A. Start and build.** Confirm the pull is current, build the harvest files and tests above, write `coverage.json`, `queues.json` and `irp_plans.json`, run `access_check.py --scope us-wy`, and go straight on; there is no checkpoint (changed 2026-12-01, `notes/autonomous_run_plan_2026-12-01.md`).
- **B. Harvest.** The three harvesters, `pull_queues.py --state WY`, `check_existing_links.py`, `data_center_fleets.py --state Wyoming`, `irp_plans.py`, `captive_lng.py`, `validation_report.py`, `location_candidates.py`, `match_ids.py`, `assigned_comments.py`.
- **C. Briefs and sweep.** `build_state_brief.py` with every flag, `build_sweep_args.py`, one Sonnet agent per plant or plant group, one Opus scope-wide agent and one Opus agent for the resource plans.
- **D. Location.** The ladder on the four approximate plants and every add.
- **E. Assemble and gate.** `assemble_state.py`, `state_gate.py`, `qc_checks.py --staged` at zero errors.
- **F. Deliverables and page.** Fresh stamp, actions and evidence files, add `batches/us-wy/staging` to Amalia's page, rebuild, republish, mark published.
- **G. Drafts for a person.** Anything a person must type or send: IDs, IRP boxes, Notes lines, the reply to the open comment.

## What done looks like

- Every plant in the export is edited or answered, and every validation item is cleared by an edit.
- The open comment thread is answered.
- Every Cheyenne data center engine fleet is read and answered, adds staged where the threshold is met.
- Every queue request needing an answer is answered, and the OASIS readings are recorded or named as a human wall.
- Every plan in `irp_plans.json` is read in full.
- All gates pass, `qc_checks.py --staged` shows zero errors, and the page is republished.

## Stage status

- Stages A to F (2026-12-01): see `batches/us-wy/INDEX.md` and `batches/run_records/autonomous_run_20261201.md`. Packet `gogpt_batch_20261201_1636_ET_us-wy_update`.
- Follow-on (2026-12-02): the Cheyenne Light 2026 resource plan (docket 20003-275-EA-26), missed by the first run, read in full; five watch items. Plan list dockets and dates corrected. GATE CLEAN, packet `gogpt_batch_20261202_1047_ET_us-wy_update`, Amalia's page version 205.
