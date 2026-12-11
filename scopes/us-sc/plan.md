# South Carolina update plan

South Carolina is a full-state update for Amalia Llano's review page, planned 2026-12-10 on the Georgia, North Carolina and Kentucky pattern (`scopes/us-ga/plan.md`, `scopes/us-nc/plan.md`, `scopes/us-ky/plan.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county record and news story. Scope tag `us-sc`, postal SC. The sheet calls South Carolina done: Amalia marked it done this cycle and edited 21 units herself on 2026-11-06 and 2026-11-07, so her values are the baseline and change only when a verified document disagrees. This file is the plan; Stage A (the sources, harvesters and proof) is built, the run is not.

## Decisions

Settled by the Amalia run plan (`notes/amalia_states_run_plan_2026-12-09.md`):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`).
- Mode is `update`, every plant, in the order `worklist.py` gives.
- Models follow `docs/workflows.md`: Sonnet runs the harvesters and the per-plant sweep, Opus the scope-wide merge, the resource plan reading and the location review.
- Amalia's baseline is `batches/us-sc/baseline_rows.json` (21 units). Hand it to `build_state_brief.py` so every brief marks them. The card for a changed value says which document disagrees.

The baseline units, all edited by Amalia Llano on 2026-11-06 or 2026-11-07, with the values she left (status, capacity in MW, start year):

- Anderson Natural Gas Plant Project, unit 1: pre-construction, 1,365, 2031.
- Bushy Park Combustion Turbine Facility, CT1: operating, 52, 2024.
- Canadays power station, CC1 to CC3: pre-construction, 730 each, 2033.
- Cope Station, unit 1 second timepoint: shelved, 417.3, no start year.
- DESC 2026 IRP power station 1, unit 1 IRP: announced, 480, 2045. DESC 2026 IRP power station 2: announced, 466, 2040.
- John S Rainey power station, ST2C: construction, 184, 2028.
- Parr GT power station, GT5 and GT6: operating, 65.4 and 65, 2025.
- Project Ballast Power Plant, unit 1: pre-construction, 500, 2031.
- Santee Cooper 2025 IRP power station 1, units 1 IRP and 2 IRP: announced, 648 each, 2035. Santee Cooper 2025 IRP power station 2: announced, 449, 2039.
- Urquhart Station, CT7: pre-construction, 193, 2028.
- Valara Holdings High Performance Compute Center power station, units 1 and 2: construction, 85 and 324, 2028; unit GEN: operating, 50.4, 2026.
- Winyah Generating Station, CT 1 and CT 2: construction, 53.5 each, 2027.

The run's job on these 21 units is to prove each value against a document in hand, not to redo it. Where a source agrees, the card is a re-verification (blue). Where a verified document disagrees, the card says which one, in plain words.

## What the export already shows (pulled 2026-12-08)

The scoped export (state South Carolina) holds 67 unit rows at 24 plants. The unfiltered export adds 31 more South Carolina rows: coal (Winyah and Cross are Santee Cooper, Wateree and the retired Canadys units are Dominion, Williams is South Carolina Generating Company, the retired Robinson 1 is Duke), biomass, and mill units. The unfiltered file is the one to read for coal sites that share land with a gas plant.

| Status | Rows |
|---|---|
| operating | 39 |
| retired | 9 |
| pre-construction | 6 |
| announced | 5 |
| construction | 5 |
| cancelled - inferred 4 y | 2 |
| shelved | 1 |

The roster row counts 11 units in development, 4,942 MW. By status the export shows 16: the pre-construction, announced and construction rows below.

In-development plants, one by one (all in the baseline above except where stated):

- **Anderson Natural Gas Plant Project** (Anderson County): one 1,365 MW combined cycle, owner Central Electric Power Cooperative with Duke. The South Carolina Commission docket is 2025-250-E (Duke Energy Carolinas, North Carolina Electric Membership Corporation and Central Electric, a new combined cycle in Anderson County; the filing says "a 2x1 configuration, 1,365 megawatt combined cycle generating facility located in Anderson County, South Carolina", and a December 1, 2026 letter updates the air permit). North Carolina docket E-7 Sub 1357 is the same project. A Duke update on its air permit is in the docket. Find the SCDES air permit.
- **Canadays power station** (Colleton County): three 730 MW combined cycle units, pre-construction, 2033, Santee Cooper with Dominion Energy South Carolina. Commission docket 2025-323-E (filed 2025-12-24, an advanced class combined cycle plant under the Utility Facility Siting Act). The project site is canadysstation.com. The hearing notice names a Colleton County hearing. Settle the unit sizes and shares.
- **Winyah Generating Station** (Georgetown County, Santee Cooper): CT 1 and CT 2, 53.5 MW each, construction, 2027. Commission docket 2025-246-E (two dual-fuel aeroderivative combustion turbines at a brownfield site). Cross and Winyah coal units are in the unfiltered export.
- **Urquhart Station** (Aiken County, Dominion Energy South Carolina): CT7, 193 MW, pre-construction, 2028. Check the Dominion certificate and air permit.
- **John S Rainey power station** (Anderson County, Santee Cooper): ST2C, 184 MW, construction, 2028 (the steam unit that completes the combined cycle). A cancelled-inferred 360 MW "CC_set" row is not Amalia's: settle whether it is a revival or a stale row.
- **Project Ballast Power Plant** (Kershaw County, Bethune Energy): 500 MW, pre-construction, 2031. No owner is a utility; find the county and air permit records.
- **Valara Holdings High Performance Compute Center** (Spartanburg): units 1 and 2 under construction (85 and 324 MW), unit GEN operating (50.4 MW). SCDES published a department decision for the construction permit: "five simple cycle 17 MW natural gas-fired turbines" is what the statement of basis says (CP-50000422). Reconcile the 85 and 324 MW rows with that.
- **Four plan placeholders**, all announced, location approximate, IRP box ticked: DESC 2026 IRP power stations 1 and 2 (480 MW 2045 and 466 MW 2040) and Santee Cooper 2025 IRP power stations 1 and 2 (two units of 648 MW in 2035, and 449 MW in 2039). The Santee Cooper plan is now the 2026 triennial plan (docket 2026-18-E, filed 2026-09-30), so the placeholders' names point at the 2025 plan. Resolve each to a real project when the plan, a certificate or a queue entry names it, otherwise keep it and answer it.

Other rows:

- Retired: nine, among them Darlington County units 1, 2, 3 and 10 and W S Lee unit 3. Planned retirement dates need no cycle work.
- Cope Station (Orangeburg County): shelved, 417.3 MW, Amalia's edit. Verify against Dominion's plan.
- Operating plants include Broad River (Cherokee County, 5 units of 197 MW), Mill Creek (8 units, Duke), Darlington County (Duke), Jasper (1,068 MW, Dominion), Columbia energy center (669 MW), McMeekin, Hagood, Hilton Head, Parr, Cherokee County cogeneration and W S Lee (847 MW combined cycle).
- No data center plant exists in the export besides Valara. Backup engine fleets at a summed 50 MW are adds.

Coal side and neighbors (unfiltered export only, never researched except where a gas unit sits on the site): Cross 1 to 4 and Winyah (Santee Cooper), Wateree 1 and 2 and the retired Canadys 1 to 3 (Dominion), Williams 1, retired Grainger and Jefferies, the retired H B Robinson 1, and the mill and biomass units (Eastover, Georgetown Mill, Kapstone, WestRock Florence, Sonoco, Marlboro, Allendale and Dorchester biomass). Mill units with gas in the fuel list (Eastover, Georgetown Mill 2 and 3, WestRock Florence, Sonoco) are read only to find units whose primary fuel is gas.

## State context the sweep needs

- **Grid.** South Carolina has no regional market. Duke Energy Carolinas and Duke Energy Progress serve the upstate and the northeast, planned as one Carolinas system with North Carolina. Dominion Energy South Carolina serves Columbia and Charleston. Santee Cooper (a state-owned agency) serves the coast and sells to 20 electric cooperatives through Central Electric Power Cooperative. City systems buy from Santee Cooper or Piedmont Municipal Power Agency. Each of Duke, Dominion and Santee Cooper has an OATI OASIS queue.
- **Regulator.** The Public Service Commission certifies a major utility facility under the Utility Facility Siting and Environmental Protection Act (Code of Laws 58-33-110) for any utility plant over a size threshold, and a smaller "like facility" determination for transmission. Santee Cooper files with it too. The Office of Regulatory Staff is the staff party. Dockets read from the DMS: Canadys 2025-323-E, Santee Cooper's turbines 2025-246-E and its 2026 plan 2026-18-E, Dominion 2026-9-E, Duke 2026-8-E and 2026-10-E, the Anderson County plant 2025-250-E, a Duke North Carolina plant filing 2026-30-E, large load additions 2026-138-E.
- **Resource plans.** Each investor-owned utility files every year or two (the Energy Freedom Act and Act 41 of 2025), and Santee Cooper every three years. See `irp_plans.json`.
- **Air permits.** The South Carolina Department of Environmental Services (SCDES, formerly DHEC) Bureau of Air Quality permits the whole state. Construction permits (numbers like CP-50000422) that went to public notice have a decision page; the full permit-by-permit record is the nSITE Explorer behind ePermitting, which no script reads. See Access and Human walls.
- **Data centers.** The campuses in Berkeley, Colleton, Lexington and Aiken counties, the Valara site in Spartanburg and the Duke large load docket are leads. A backup engine fleet at the summed threshold (50 MW) is an add.
- **Southern neighbors.** Plants near the Georgia line (Urquhart in Aiken County, Jasper in Jasper County near Savannah, Hardeeville) overlap `scopes/us-ga/`.

## Stage status

Stage A finished 2026-12-10. Built: `sc_lib.py`, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `queues.json`, `irp_plans.json`, `coverage.json` (33 sources, 30 proven, 3 behind a person), `access_attempts.jsonl` and three offline test files with saved samples in `tests/fixtures/harvest_sc/`. A small live test of each harvester was run (permits in full, two dockets, four local bodies). Not yet run in full: `harvest_psc.py` (scan plus about 80 dockets) and `harvest_local.py` (20 bodies). No reader exists for the three Duke, Dominion and Santee Cooper queues in `pull_queues.py`; they are read from the Berkeley Lab workbook through `lbnl_entities`, and the live postings are read by hand.

## Access, probed 2026-12-10

What worked, and how. Every attempt is in `scopes/us-sc/access_attempts.jsonl`.

- **SCDES public notices (ePermitting)**: the Angular app's own JSON call is open: `GET /ext/ncore/ss/publicnoticeslist?queryParams={"filter":[]}` lists every notice open now (138, 5 air), `/ss/publicnoticedocuments?publicNoticeId=<id>` lists its documents, and `/ext/ncore/downloadpdf/<document id>` is the PDF. The list keeps only open notices.
- **SCDES department decisions**: plain curl opens https://des.sc.gov/programs/bureau-air-quality/air-quality-department-decisions with the decision, response to comments, permit and statement of basis PDFs for each decided public-notice permit.
- **EPA ECHO**: `air_rest_services.get_facilities` then `get_qid` list 45 facilities with SIC 4911 (and the other power codes) with state source IDs. The second facility list.
- **PSC DMS**: docket pages and attachments open to plain curl. The docket search needs a reCAPTCHA token, so the harvester scans page ids 118450 to 119950 (1,450 pages in 4 minutes at 8 at a time) and found 72 electric dockets with key titles.
- **Santee Cooper, Duke, Central Electric, Piedmont Municipal Power Agency, ORS**: plain curl opens each. The plan PDFs are 4 MB (Santee Cooper) and 16 MB (Duke 2025 South Carolina update).
- **CivicClerk**: nine tenants answer the open JSON call (beaufortcosc, georgetowncosc, jaspercosc, pickenscosc, yorkcosc, lancastercosc, columbiasc, florencesc, spartanburgsc).
- **Cloudflare county sites** (Berkeley, Aiken, Orangeburg, Spartanburg, Kershaw, Richland, Dorchester): plain curl gets a challenge; the fetch ladder's Chrome step opens Berkeley and Aiken. Berkeley's agendas are at agendas.berkeleycountysc.gov.
- **Berkeley Lab Queued Up workbook**: 279 Duke, 118 Dominion and 317 Santee Cooper (entity S-C) rows with state SC. Through the end of 2025.

## Human walls

Each is a `human_wall` sentence in `coverage.json`. No script signs in with Baird's credentials.

- **nSITE Explorer (the permit-by-permit air record)**: its data calls answer 400 and 404 from outside the app. Tried: the fetch ladder, host variants, the calls with and without a Referer, the app's own routes. A person searches each GEM plant and lead in a browser at https://epermitting.des.sc.gov/ext/nsite/, or asks SCDES Bureau of Air Quality for the file by facility number. The department decisions page, the open notices and ECHO cover what a script can read.
- **Duke, Dominion Energy South Carolina and Santee Cooper queues (OATI OASIS)**: framed applications with no public file. The Berkeley Lab workbook is the lead list. The Santee Cooper provider code is not confirmed (SCPA returns 404).
- **Lexington, Kershaw, Fairfield and Calhoun counties and the city councils of Charleston, Goose Creek and Moncks Corner**: no script reads their agendas; the full list is in `harvest_local.py` under NOT_SCRIPTED. An email to the clerk, drafted for Baird.
- **Environmental Application Tracker**: holds no air rows; not a wall, a negative result recorded in `coverage.json`.

## What a full run fetches

- `harvest_permits.py`: the open notices and documents, the department decisions (6 folders now) and the ECHO facility lists, then matches each to the 20 named plants. About 5 minutes.
- `harvest_psc.py`: a scan of page ids 118450 to 119950 (cached, 4 minutes), the 11 seed dockets and about 70 key dockets, 120 filings each at most. Estimate 40 to 60 minutes.
- `harvest_local.py`: 9 CivicClerk tenants and 11 index pages, 30 files each. Estimate 30 to 45 minutes.

## Known leads the run must settle (each becomes a record or a coverage answer)

1. **Canadys** (2025-323-E): the plant's size, unit count and the Colleton County hearing; compare with Amalia's 3 x 730 MW.
2. **Anderson County** (2025-250-E and E-7 Sub 1357): the air permit, which units, owner shares and start year.
3. **Santee Cooper aeroderivative turbines** (2025-246-E) against Winyah CT 1 and CT 2, and the 2026 plan against the two Santee placeholders.
4. **Dominion**: the 2026 plan against its two placeholders, Urquhart CT7's certificate, Cope's shelving, and the retired Canadys coal units' replacement.
5. **Valara**: the permit's five 17 MW turbines against the 85, 324 and 50.4 MW rows.
6. **Project Ballast** (Bethune Energy, Kershaw County): permit, county record and queue entry.
7. **Duke**: the Person and Catawba County plants in docket 2026-30-E serve South Carolina customers but sit in North Carolina (read in the North Carolina batch, named here). Darlington County and the Lee combined cycle.
8. **Data center leads** in Berkeley, Colleton, Lexington and Aiken counties and the large load docket 2026-138-E; backup engine fleets at the permit list's data centers.
9. **Rainey** cancelled-inferred 360 MW row and any revival.
10. **Validation items** and the location step for the four placeholders.
11. **Mill units** in the unfiltered export read only to find gas-primary units.
12. **The statewide checks**: `ids_followup` (every EIA plant missing from GEM answered), the IRP tab matches, the queue answers.

## The run

A. Start and build: fresh pull, `scope_filter.py`, `export_to_dump.py`; `worklist.py`, `validation_report.py`, `assigned_comments.py`, `no_tracker.py`, `eia860m.py`, `match_ids.py`, `irp_sheet.py`, `captive_lng.py`, `location_candidates.py` for South Carolina. Run `access_check.py --scope us-sc`.
B. Harvest: the three harvesters, `pull_queues.py --state SC`, `data_center_fleets.py --state "South Carolina"`, `irp_plans.py --state "South Carolina"`, `check_existing_links.py`, `access_audit.py batches/us-sc --retry`.
C. Briefs and sweep: `build_state_brief.py` with the baseline rows, then `build_sweep_args.py`. Group the 24 plants: one group each for Anderson, Canadys with Winyah and Cross, the four placeholders, Valara, the operating Duke plants, and the operating Dominion plants.
D. Location, assemble and gate, deliverables, page, drafts for a person: as in `scopes/us-ga/plan.md`.

## What done looks like

Every one of the 67 rows has a record or a re-verification, every in-development unit has a dated status step and a Latest Activity, every placeholder is resolved or answered, every `coverage.json` entry carries `read` and `date` or a human wall, and the gates pass with `--strict-proof`.
