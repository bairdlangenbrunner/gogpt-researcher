# Colorado update plan

Colorado is a full-state update for Amalia Llano's review page, planned 2026-12-10 on the Georgia, Kentucky and Nevada pattern (`scopes/us-ga/plan.md`, `scopes/us-ky/plan.md`, `scopes/us-nv/plan.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county record and news story. Scope tag `us-co`. This plan is written so a cheaper session can run it: it names every file and command, and every script runs from the repo root unless it says `scripts/`. Amalia marked Colorado done in October 2026, so the run starts from her values and changes one only when a verified document disagrees.

## Decisions

Settled by the request (2026-12-10):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`, https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL). Add `batches/us-co/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives.
- **Amalia's baseline.** `batches/us-co/baseline_rows.json` lists the 18 units she edited in October 2026 (researcher "Amalia Llano", Last Updated 2026-10-08 to 2026-10-14): Alamosa CT3, Burlington 1 and 2, Canyon Peak 1, Coyote Clean 1, Fort Lupton 2 unit 1, Fort Lupton 1 and 2, Fort St Vrain 7 and 8, JM Shafer CC2, Moffat 1, Pawnee Unit 1 timepoint 2, QTS Aurora 1 and 2, Rawhide New GT, Williams Creek GT and the Xcel IRP 2024 placeholder. Those values are the baseline. They are re-verified, not redone, and change only when a verified document disagrees. Every change to one of them says which document disagrees and quotes it.
- Models follow `docs/workflows.md`. The harvesters and the per-plant sweep run on Sonnet. The scope-wide agent, the resource plan reading and the location review run on Opus. Gates and merge calls stay in the main loop.
- Batteries are never staged or asked about (Black Hills docket 25A-0255E is a 50 MW battery).

## What the export shows (2026-12-10 pull)

The scoped export holds 58 unit rows at 31 plants: 42 operating, 5 pre-construction, 3 construction, 2 shelved-inferred, 2 mothballed, 2 retired, 1 cancelled and 1 announced. Nine units are in development.

- **In development.** Fort St Vrain 7 and 8 (182 MW each, construction, 2027), QTS Aurora Denver 1 (a 160 MW diesel unit in construction and a 186.2 MW unit in pre-construction), Fort Lupton 2 (200 MW, pre-construction, 2029), Williams Creek GT (400 MW, pre-construction, 2030), JM Shafer CC2 (281 MW, pre-construction, 2031), Rawhide New GT (223 MW, pre-construction, 2029), and the Xcel IRP 2024 placeholder (1,375 MW, announced, 2031).
- **Shelved, mothballed, retired and cancelled.** Alamosa CT3 and Coyote Clean (shelved-inferred), Burlington 1 and 2 (mothballed), Martin Drake 7 and Rifle CC1 (retired), Moffat 1 (cancelled).
- **Recent operating dates to check.** Canyon Peak 1 (2026), Mountain Peak 1 (2025), Pawnee Unit 1 timepoint 2 (2026, a coal-to-gas conversion) and Martin Drake 8 (2023).
- **Coal in the unfiltered export** (kept visible for conversions and shared plants): Comanche 1 to 3, Craig 1 to 3, Hayden 1 and 2 and Hayden Biomass, Nucla 4, Cameo, Ray Nixon 1 and Eagle Valley biomass.
- **Owners.** Xcel Energy's Public Service Company of Colorado owns most of the fleet (Cherokee, Pawnee, Fort St Vrain, Rocky Mountain, Fort Lupton, Blue Spruce, Valmont, Arapahoe, Alamosa). Black Hills Colorado Electric owns Pueblo Airport and the Pueblo area units. Tri-State owns Limon, Knutson, Burlington, Rifle, Moffat and Brush shares. Platte River owns Rawhide. Colorado Springs Utilities owns Front Range and Williams Creek. Merchants and cogenerators (Spindle Hill, JM Shafer, Plains End, Brush, Manchief) and the QTS data center complete the list.

## State context the sweep needs

The state note is `scopes/us-co/note.md`, inlined into every brief. In short: no market of its own, utility-by-utility queues, the Colorado Public Utilities Commission and its E-Filings docket numbers (A for application, E for electric), the Air Pollution Control Division permit system, and the Front Range data center campuses. The Just Transition Solicitation (24A-0442E) is the engine for Xcel's replacement of coal, and the placeholder plant in GEM stands in for it until the selected bids are named.

## Stage status

Stage A finished 2026-12-10. Built: `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `queues.json`, `irp_plans.json`, `coverage.json`, `note.md` and three offline test files with saved samples in `tests/fixtures/harvest_co/`. The access proof is in `batches/us-co/access_proof.json` and every attempt is in `scopes/us-co/access_attempts.jsonl`. The harvesters were run live in short windows; the full runs are not done (see "What a full run fetches").

## Access, probed 2026-12-10

What worked, and how. Every attempt is in `scopes/us-co/access_attempts.jsonl`.

- **Air permits (CDPHERM Public Access, `oitco.hylandcloud.com/CDPHERMPublicAccess`)**: open, no sign-in. It is the same OnBase service family as Nevada's. `POST /api/CustomQuery/KeywordSearch` with `{"QueryID":"298","FromDate":"YYYY-MM-DD","ToDate":"YYYY-MM-DD","QueryLimit":5000}` lists the air stationary source permitting documents of a date window (a date or keyword is required, and a made-up keyword ID hung). The service stops at the limit and says `Truncated`, so the harvester halves a full window. Columns include Facility AIRS ID (county code, dash, four characters), Air Permit number, Facility Name, Company Name, Document Title, Document Date and a row ID. `GET /api/Document/<row ID>/` returns the PDF. Query 295 lists permit applications, 296 enforcement and 297 inspection reports.
- **Public notices (`cdphe.colorado.gov/apcd/air-permit-public-notices`)**: plain curl works. Each notice is a Google Drive folder named Company - Facility - County with its period and street address. `drive.google.com/embeddedfolderview?id=<folder id>` lists the draft permit, technical review document, notice and application.
- **Commission E-Filings (`dora.state.co.us/pls/efi`)**: server-rendered, no sign-in. `EFI.Show_Docket?p_docket_id=<number>` lists every filing and decision of a proceeding (the 2021 Xcel plan page is 3.4 MB and takes a minute; the Just Transition Solicitation page has 1,730 rows). `EFI.Show_Filing?p_fil=<id>` lists the documents, each at `efi.show_document?p_dms_document_id=<id>`. The list endpoint `EFI_SEARCH_UI.getProceedingResults` answers by date window or exact number when every parameter is sent. It misses some proceedings (21A-0141E), so `harvest_psc.py --scan` asks for numbers one at a time.
- **ECHO**: `echodata.epa.gov/echo/echo_rest_services.get_facilities?output=JSON&p_st=CO&p_sic=4911` returns 268 Colorado electric services rows.
- **Local records**: Legistar web API clients for Adams, Arapahoe, Denver, Pueblo County, Colorado Springs, Douglas and Mesa; PrimeGov for Longmont; CivicPlus Agenda Centers for Brighton, Pueblo and Routt; index pages for Weld, Larimer, El Paso (agenda suite), Morgan, Jefferson, Boulder (eSCRIBE), Aurora, Fort Collins and Commerce City. Weld, Larimer, Fort Collins and Commerce City answer a plain request with Access Denied or a browser check, and open through the fetch ladder's browser-fingerprint route.
- **Plans**: Platte River's 2024 Integrated Resource Plan PDF, Holy Cross's power supply roadmap, Tri-State's resource planning page (a 2020 plan zip and three annual reports) and Xcel's and Black Hills's plans through their commission dockets.
- **Queues**: the Berkeley Lab Queued Up file has 601 Colorado rows (PSCo 394, TSGT 87, PRPA 54, BHCT 51, SPP 7, CSU 6) and SPP's queue reader already exists.

## Human walls

Each is a `human_wall` sentence in `coverage.json`. No script signs in with Baird's credentials.

- **Utility queues on OASIS (`oasis.oati.com/PSCO`, TSGT, PRPA, BHCT).** The host gave no reply on any route (plain request, fetch ladder, host variants, Wayback). A person exports each queue from a browser. The Berkeley Lab file covers requests through 2025.
- **CDPHE in-progress permits dashboard (Tableau).** The view only draws in a browser. A person exports the table.
- **Local bodies no script reads.** Fort Lupton, Keenesburg, Platteville, Brush, Limon, Wellington, Estes Park, Loveland and the small town boards (no connection on any route). An email to the clerk, drafted for Baird.
- Anything behind a utility customer sign-in.

## What a full run fetches

- `harvest_permits.py`: query 298 by month since 2024-01-01 (about 24 windows of 800 to 1,100 documents; a full window is split in half; February 2023 holds bulk-loaded days over 5,000 rows each that cannot be listed, so the default starts in 2024), about 700 facilities of which about 130 look like power or data center sites, the permit, technical review and application PDFs of each matched plant and of the unmatched power and data center sites, and the notice folders (about 20 open notices). Estimate 40 to 60 minutes with documents.
- `harvest_psc.py --since 2021-01-01 --docs --scan 2021,2022,2023,2024,2025,2026`: the month list (about 70 windows), the number scan (about 700 numbers a year, 6 at a time), about 35 key dockets and up to 150 filings. The Xcel 2021 and 2024 pages are large. Estimate 60 to 90 minutes.
- `harvest_local.py`: about 30 bodies with up to 30 files each. Estimate 30 to 45 minutes.

## Manual rules the run leans on

- The add threshold is low (Discovery SOP section 3.1): one verified source that names a project and places it in scope is an add, even with capacity blank. Backup engine fleets at a data center count when their summed nameplate reaches 50 MW (Baird 2026-10-27).
- Status Detail and Notes are additive, newest on top. A status change needs two independent sources for green.
- Every validation report item is cleared by an edit (check 7). Coal-only unit items are ignored.
- Every queue request, resource plan, data center site, existing link, location and duplicate is answered in `coverage.json` and gated.
- Every note says where to find each value, in plain language.

## New tooling (built in Stage A, each with an offline test on saved sample pages)

- **`scopes/us-co/harvest_permits.py`.** The CDPHERM records, the notice page and Drive folders, and ECHO. Writes `scopes/us-co/work/permits/<plant id>.md`, `_unmatched.md`, `_notices.md`, `index.json`, `batches/us-co/harvest/facilities.json` (the shape `data_center_fleets.py` reads) and `air_permits.md`. The `PLANTS` table holds a name pattern for each of the 31 GEM plants and an empty AIRS ID list; fill the AIRS IDs from the first full run's `index.json`. Test: `tests/test_harvest_permits_colorado.py`.
- **`scopes/us-co/harvest_psc.py`.** The E-Filings proceedings and documents. Writes `batches/us-co/harvest/psc_dockets.json` and `.md`, with the generation dockets that match no plant listed for the sweep. Test: `tests/test_harvest_psc_colorado.py`.
- **`scopes/us-co/harvest_local.py`.** Legistar, PrimeGov, Agenda Centers and index pages. Writes `batches/us-co/harvest/local_records.json` and `.md`. Test: `tests/test_harvest_local_colorado.py`.
- **`scopes/us-co/queues.json`.** The Berkeley Lab entity map for `pull_queues.py --state CO`, plus the SPP reader.
- **`scopes/us-co/irp_plans.json`.** Six planners (Xcel, Black Hills, Tri-State, Platte River, Holy Cross, Colorado Springs Utilities) and the non-planners with the reason for each.
- **`scopes/us-co/coverage.json`.** 17 sources with proofs; `scopes/us-co/access_attempts.jsonl` is the access ledger.

## Known leads the run must settle (each becomes a record or a coverage answer)

- **Xcel Just Transition Solicitation (24A-0442E).** Read the bid reports, the independent evaluator's reports and the decisions for the selected gas projects. They replace the 1,375 MW placeholder.
- **Fort St Vrain 7 and 8 (25A-0321E, 400 MW).** GEM has two 182 MW units. Read the application for the capacity, turbines, start date and the air permit. The notice and the permit record name them.
- **Fort Lupton 2 (200 MW) and Rocky Mountain Energy Center.** The center's Title V renewal (05OPWE279, Weld County) is open for notice until 2026-12-30. Read the draft permit and the technical review. Docket 24A-0140E (Rocky Mountain project and Arroyo 2) needs reading too.
- **JM Shafer CC2 (Thermo Cogeneration, 281 MW, 2031).** Search the permit record by name and read the Weld County records.
- **Rawhide New GT (223 MW) and Williams Creek (400 MW, 2030).** Read Platte River's 2024 plan and the Colorado Springs Utilities board and council packets.
- **Tri-State plants.** Burlington (mothballed), Rifle (retired, docket 22A-0157E), Moffat (cancelled), Limon and Knutson. Read the Tri-State certificate dockets 22A-0085E, 23A-0548E and 25A-0266E (the Southwest Power Pool move).
- **Black Hills Colorado 2026 plan (26A-0333E).** Read for new gas at Pueblo and for the Southwest Power Pool markets docket 25A-0548E.
- **Unnamed Xcel certificate dockets.** 22A-0563E, 23A-0494E, 24A-0341E, 25A-0367E, 25A-0373E, 25A-0409E, 26A-0243E and the siting permits 25A-0354E (Elbert County) and 25A-0355E (El Paso County). The titles say only certificate; read each filing to see whether a plant is involved.
- **Pawnee gas conversion.** Unit 1 timepoint 2, operating 2026. Confirm the date and capacity from the permit and a commission or Xcel document.
- **Brush and BIV Generation.** The BIV notice in Morgan County is open until 2026-12-31. Read the draft permit.
- **QTS Aurora Denver 1.** Arapahoe County and Aurora records and the APCD permits for the diesel fleets. Confirm each unit's status.
- **Other Front Range data center campuses.** Sidus Group in Denver is the first name in the permit list. Search Adams, Weld, Arapahoe and Douglas county and Aurora, Brighton and Commerce City records, and the APCD facilities with a 7374 or data center name, for generator fleets. `data_center_fleets.py --state Colorado` ranks them.
- **Coal conversions and retirements.** Comanche 1 to 3, Craig 1 to 3, Hayden 1 and 2 and Nucla. Read dockets 22A-0515E, 22A-0408E and 22I-0086E for dates and any gas conversion.
- **Southwest Power Pool RTO West.** Whether Colorado members' queues have moved to SPP.
- **Resource plans.** Every plan in `irp_plans.json` is read in full with its alternative portfolios and answered in `coverage.json` under `irp_plans`.

## The run

A. **Start and build.**
   - From `scripts/`: fresh pull, `pull_gem_db.py --map-only`, `scope_filter.py`, `export_to_dump.py`.
   - Rerun `worklist.py --state Colorado`, `validation_report.py --state Colorado`, `assigned_comments.py`, `no_tracker.py`, `eia860m.py`, `match_ids.py --state Colorado`, `irp_sheet.py --state Colorado`, `captive_lng.py --state Colorado` and `location_candidates.py`.
   - Write `batches/us-co/extra_tasks.json` for the leads above.
   - Run `access_check.py --scope us-co` and `access_audit.py batches/us-co --retry`.
B. **Harvest.**
   - `scopes/us-co/harvest_permits.py`, `harvest_psc.py` and `harvest_local.py` with the options in "What a full run fetches".
   - Fill the AIRS IDs into the `PLANTS` table and rerun `harvest_permits.py --plants` for the matched plants.
   - `pull_queues.py --state CO`, then `data_center_fleets.py --state Colorado`.
   - `irp_plans.py --state Colorado`.
   - `check_existing_links.py --state Colorado --batch batches/us-co`.
C. **Briefs and sweep.**
   - `build_state_brief.py --state Colorado --mode update --scope all --batch batches/us-co` with `--worklist`, `--extra-tasks`, `--validation`, `--ids`, `--irp`, `--captive`, `--location`, `--existing-links` and `--harvest batches/us-co/harvest`.
   - `build_sweep_args.py --batch batches/us-co`.
   - **Grouping.** 31 plants: one group for the 18 baseline units (an Opus agent re-verifies them against the harvested documents), one group for the Xcel placeholder and the Just Transition Solicitation, one group for QTS Aurora and the new data center sites, one plant each for Pawnee, Fort St Vrain and Rawhide, and the rest in groups of about four by owner.
   - The scope-wide agent reads `briefs/_irp.md`, every plan, the queue answers, the data center list, the local records, the commission docket index and every `coverage.json` entry, recording `read` and `date` for each.
D. **Location.** Run the weak or missing plants through `docs/reference/location.md`, then `build_sweep_args.py --location-review`.
E. **Assemble and gate.**
   - `assemble_state.py --batch batches/us-co` and `dedup_check.py --batch batches/us-co`.
   - `state_gate.py --batch batches/us-co --validation work/validation_us-colorado.json --entity-check --strict-questions --strict-proof`.
   - `qc_checks.py --staged` with zero errors.
   - `entity_lookup.py` for every new owner.
F. **Deliverables and page.**
   - `build_review_package.py --staging-dir batches/us-co/staging --scope us-co --mode update --irp` with a fresh stamp.
   - Add `batches/us-co/staging` to the `amalia` page dirs, then `review_app/build_all.py --only amalia` and publish from the work profile.
G. **Drafts for a person.**
   - IDs to type, IRP boxes and Notes lines, clerk emails for the towns with nothing posted, the OASIS queue exports, and the in-progress permits export.
   - The close-out checks: `validation_report.py --closeout` prints CLOSE-OUT CLEAN and `assigned_comments.py --closeout` prints COMMENTS CLEAN.

## What done looks like

- Every one of the 58 rows has a record or a re-verification, and the 18 baseline units are re-verified against documents, with a change only where a document disagrees.
- Every in-development unit has a dated status step and a Latest Activity.
- Every lead above is a record or a coverage answer, and every `coverage.json` entry carries `read` and `date` or a human wall.
- Every queue request, missing EIA plant, data center site, resource plan and duplicate hit is answered.
- The gates pass with `--strict-proof`, and `qc_checks.py --staged` is clean.
- The deliverable pair is built with a fresh stamp, and Amalia's page is rebuilt and published with Colorado on it.
