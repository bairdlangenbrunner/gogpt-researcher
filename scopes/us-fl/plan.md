# Florida update plan

Florida is a full-state update for Amalia Llano's review page, planned 2026-12-10 on the Georgia, Wisconsin and Kentucky pattern (`scopes/us-ga/plan.md`, `scopes/us-wi/plan.md`, `scopes/us-ky/plan.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county record and news story. Scope tag `us-fl`. This plan is written so a cheaper session can run it: it names every file and command, and every script runs from the repo root unless it says `scripts/`. Florida has no regional market and the Public Service Commission publishes one Ten-Year Site Plan for every utility each year, so the plan list is short and complete. Stage A is built; the full harvests have not run (see "What a full run fetches").

## Decisions

Settled by the request (2026-12-10):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`). Add `batches/us-fl/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives (priority 1 first, then the planned retirements, then the operating rest).
- Models follow `docs/workflows.md`. The harvesters and the per-plant sweep run on Sonnet. The scope-wide agent, the resource plan reading and the location review run on Opus. Gates and merge calls stay in the main loop.

Is anyone else working Florida? Amalia marked it done this cycle and edited 35 units in October 2026 (see the baseline below). Nothing newer has been checked; `assigned_comments.py --state Florida` and the notes columns tell at batch start.

## Colleague baseline (Amalia's October 2026 values)

`batches/us-fl/baseline_rows.json` lists 35 units with `Researcher` Amalia Llano and `Last Updated` 2026-10-15 (rule in the file: a value she set this cycle changes only when a verified document disagrees, and the card says so). The units, by plant:

- DeBary power station, 5 units (peakers; Duke Energy Florida retires units 2 to 6 in June 2027 per its plan).
- Bayboro power station, 4 units P1 to P4 (retired 2025 and 2026; Duke's plan says September 2026).
- P L Bartow power station, 4 units (peakers; Duke retires units 1 and 3 in June 2027 and units 2 and 4 in June 2034).
- DeSoto DCIP Data Center power station, 3 units (two pre-construction at 81.5 and 398.5 MW, one announced at 530 MW).
- Intercession City power station, 3 units (Duke retires units 1 to 6 in June 2034).
- Osceola (FL) power station, 3 units.
- Duke Energy IRP Power station 1, 2 placeholder units (254.5 MW each).
- Manatee power station, 2 units (CT1 and CT2, announced, 237.5 MW each, 2032).
- One unit each: Bartow Energy Center, JEA Power Island power station, Mulberry Energy Center, Sand Lake Energy Center, Seminole 2025 IRP power station 1, 2 and 3, Shady Hills combined cycle facility, Tampa Electric IRP power station.

The baseline is the thing the 2026 plans, the need case and the siting case will most often disagree with: the three Seminole placeholders (2025 plan), the Duke and Tampa Electric placeholders, the Manatee CTs and the Power Island unit were all written before the 2026 plans were filed.

## What the export already shows (scoped export of 2026-12-08)

The scoped export (`scripts/gem_export_gogpt_scoped.csv`, State/Province Florida) holds 183 unit rows at 64 plants. The unfiltered export (`scripts/gem_export_gogpt.csv`) holds 254 Florida rows. Files under `work/` (`worklist_us-florida.csv`, `validation_us-florida.md`, `ids_us-florida.md`) date from 9 to 21 October: regenerate them in Stage B.

| Status | Rows |
|---|---|
| operating | 158 |
| announced | 10 |
| retired | 7 |
| pre-construction | 3 |
| mothballed | 3 |
| construction | 1 |
| cancelled | 1 |

The October worklist had 11 priority-1 rows, 4 priority-3, 4 priority-4 (planned retirement years), 157 priority-5 and 4 priority-9. The fleet is large and mostly gas: 52 rows each for Duke Energy Florida and Florida Power and Light, 24 for Tampa Electric, and 16 each for JEA and the Orlando Utilities Commission.

In-development, retired and mothballed rows, one by one:

- **JEA Power Island power station** (Duval): 1 unit, pre-construction, 706 MW, 2031. The commission found need for a 675 MW combined cycle at St. Johns River Power Park (docket 20260087-EM, final order PSC-2026-0323-FOF-EM, 2026-09-09; the siting application is in process at the Department of Environmental Protection). The possible-updates sheet says to combine it with St. Johns River Power Park (retired coal, in the unfiltered export). Settle the name, capacity, owner and start year.
- **Shady Hills combined cycle facility** (Pasco): G001, construction, 573 MW, start 2026. The siting case is PA18-59 (2025 modification). Beside it is the existing Shady Hills generating station (3 units, 540 MW).
- **DeSoto DCIP Data Center power station** (DeSoto, Arcadia): 3 units, 1,010 MW, on the site of a decommissioned plant. DeSoto County voted in March 2026 to rezone 34 acres for DCIP Group, with gas from Florida Gas Transmission. A big lead: county agendas, the planning board, a DEP air application, the owner entity on Sunbiz, and the real generator count.
- **IRP placeholders**: Duke Energy IRP Power station 1 (2 units, 509 MW), Seminole 2025 IRP power station 1, 2 and 3 (610, 445 and 445 MW, 2029, 2028 and 2030) and Tampa Electric IRP power station (247 MW, 2031). The four placeholders share one coordinate pair in GEM that is not a site. Match each against the 2026 plan.
- **Manatee power station** CT1 and CT2 (announced, 237.5 MW each, 2032) and the FPL plan lines "2032 4x0 Martin CTs" (932 MW), the same in 2033 and 2034, and "2035 2x0 Martin CTs" (596 MW), 3,276 MW in all. GEM has no Martin CT rows yet. Settle which plan lines are Manatee or Martin or another site and whether FPL names a site at all.
- **Stanton Energy Center**: Unit 2, timepoint 2 is announced (gas conversion, 464.5 MW, 2027); Unit 1, timepoint 2 is cancelled (the Orlando Utilities Commission plan sends unit 1 to cold shutdown by May 2026 instead of converting).
- **Indian River (FL)**: units 1 to 3 mothballed (79, 213, 317 MW), units A to D operating.
- **Retired**: Bayboro P1 to P4, C.D. McIntosh ST2 (2020), Central Energy Plant CC01 (Reedy Creek, 2024), John R Kelly G681-8 (2021).

Operating plants (priority 5) with a planned retirement or repowering in the 2026 plans: Gulf Clean Energy Center units 4 and 5 retire at the end of 2029; Lansing Smith CT 3A (40 MW, oil) retires in the fourth quarter of 2027; Manatee 3 and Martin 3 upgrades in 2027 and 2028; Duke's Bartow, DeBary, Intercession City and Suwannee River peakers (2027 and 2034); Polk unit 2 gets two 59.5 MW enhancements (November 2026, June 2027); the Big Bend unit 4 modernization to combined cycle; Deerhaven turbines and steam units tentatively 2031, 2032 and 2036; Stanton unit 2 gas only. The Vandolah purchase by FPL (660 to 672 MW, FERC approval December 2025, serving from 2027-06-01) changes Vandolah's owner.

Coal side and neighbors (unfiltered export only, researched only where a gas unit sits on the site or the conversion changes a row): Crystal River units (coal, with the Citrus combined cycle in GEM as operating), Big Bend, Seminole Generating Station (Putnam), Northside (JEA, units 1 and 2 gas and oil), Deerhaven, Stanton, Gulf Clean Energy Center (the 2020 gas conversion rows), Scholz and Lansing Smith retired coal. There are no new coal rows to add.

Validation report (October): 63 plants checked, 10 with errors, 15 fixes to do by research (Location without a data source on Big Bend, Crystal River, Deerhaven, Gulf Clean Energy Center, Lansing Smith, Northside and Polk; carbon capture without a data source on timepoint 2 units; the Seminole SCCF replacement link) and 77 optional coal exceptions. Each is cleared by an edit. Regenerate with `validation_report.py --state Florida`.

ID join (October): 32 research tasks, 6 IDs to type (EIA generator numbers on Deerhaven 2, Gulf units 6 and 7 and others), 2 possible new plants, 2 problems. Regenerate with `match_ids.py --state Florida`. No unit lacks a tracker (`no_tracker.py`). Captive LNG: no qualifying Florida row in October; rerun `captive_lng.py --state Florida` (the DEP list shows Eagle LNG Maxville in Duval, a small LNG plant).

## State context the sweep needs

- **Grid.** No independent system operator and no capacity market. Each utility runs its own balancing area. The Florida Reliability Coordinating Council publishes a regional load and resource plan (`FRCC_RLRP.pdf` in the plan directory).
- **Plans.** Ten utilities file a Ten-Year Site Plan with the Public Service Commission every April 1: Florida Power and Light (with the former Gulf Power plants), Duke Energy Florida, Tampa Electric, JEA, the Orlando Utilities Commission, the Florida Municipal Power Agency (which also speaks for Kissimmee and the smaller members), Seminole Electric Cooperative, Lakeland, Gainesville Regional Utilities and Tallahassee. The directory (open listing) is `https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/`; it also holds the staff `Review.pdf`, `AppendixA.pdf` and the FRCC plans. There is no integrated resource plan docket. All ten are listed in `scopes/us-fl/irp_plans.json` and were read in full on 2026-12-10 (`irp_plans.py --state Florida`: FPL is 1,070 pages, Duke 218 pages twice for its revision; the script flags 594 lines that name gas or oil with a megawatt figure across the ten plans).
- **Need and siting.** The Power Plant Siting Act (75 MW and up) sends a plant through a need determination at the commission (docket suffix -EM municipal or cooperative, -EI investor-owned) and certification at the Department of Environmental Protection's Siting Coordination Office. A 50 to 74 MW plant needs neither, so its first public sign is an air permit or a county rezoning. In process on 2026-12-10: JEA St. Johns River Power Park unit 3 and the Tampa Electric Big Bend unit 4 modification (Mod V, petition 2026-06-08).
- **Air permits.** DEP's Air Permit Documents Search holds every permit and project statewide (county programs in Broward, Miami-Dade, Hillsborough, Pinellas, Duval and Orange keep minor-source records of their own). Facility IDs are seven digits and start with a county code (Duval 031, Hillsborough 057). A project number is the facility, a sequence and a type (AC construction, AF FESOP, AO operation, AV Title V).
- **Utilities and owners to read.** Florida Power and Light (West County, Manatee, Martin, Okeechobee, Lauderdale, Fort Myers, Sanford, Riviera, Cape Canaveral, Port Everglades, Turkey Point, Gulf Clean Energy Center, Lansing Smith and the Vandolah purchase), Duke Energy Florida (Crystal River, Hines, Osprey, Anclote, Bartow, DeBary, Intercession City, Suwannee, Bayboro, Tiger Bay, University of Florida), Tampa Electric (Big Bend, Bayside, Polk, South Tampa Resilience), JEA (Northside, Kennedy, Brandy Branch, Greenland, Power Island), OUC (Stanton, Indian River, Osceola), FMPA (Cane Island, Treasure Coast, Bartow, Mulberry, Sand Lake), Seminole (Midulla, Hardee, Seminole Generating Station and purchases), Lakeland, Gainesville, Tallahassee, plus merchants (Oleander, Shady Hills, Santa Rosa, Hardee Power Partners) and mills.
- **Data centers.** Florida has no hyperscale campus running yet, but proposals are spreading (DeSoto County, Sumter, Marion, Lake, Hernando, Polk, Osceola and others). Tampa Electric (docket 20260146), Duke Energy Florida (20250113 and 20260064) and Florida Public Utilities (20260148) filed large load tariffs in 2025 and 2026. `data_center_fleets.py --state Florida` reads the DEP facility list (SIC 73) and every site at 50 MW summed nameplate or more is an add or a coverage answer.
- **Oculus is being replaced.** DEP's document system Oculus goes read-only 2026-12-02 and a Laserfiche system goes live 2026-12-08. Direct file links redirect; parameterized search links break. The new public search address was not found on 2026-12-10 (see Human walls).

## Stage status

Stage A built 2026-12-10: `fl_lib.py`, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `queues.json`, `irp_plans.json`, `coverage.json` (68 sources) and three offline test files with saved samples in `tests/fixtures/harvest_fl/`. Not yet run in full: the three harvesters. `irp_plans.py --state Florida` and `pull_queues.py --state FL` were run once and wrote `batches/us-fl/harvest/irp_plans.*` and `queues.*`. One rule the probe changed: the commission's title search misses some dockets (the JEA need case), so the harvester scans docket numbers.

## Access, probed 2026-12-10

What worked, and how. Every attempt is in `scopes/us-fl/access_attempts.jsonl`.

- **Ten-Year Site Plans**: `floridapsc.com/ten-year-site-plans` is an Angular shell for the fetch tool, but the PDFs sit in an open directory listing (`.../TenYearSitePlans/2026/`, with a parent listing back to 2005), plain curl. 18 files: ten utility plans (three with a revision), `Review.pdf`, `AppendixA.pdf`, `FRCC_RLRP.pdf` and the FRCC revisions.
- **PSC docket system**: the Angular site calls an open JSON API at `https://pscweb.floridapsc.com/api/ClerkOffice/` (`SearchDocketsByDocketNumber`, `DocketDetailsByDocketsNo`, `PSCDocketFilingsDetails`, plus a title search that misses dockets). No sign-in. Filing PDFs are at `www.floridapsc.com/pscfiles/library/filings/<year>/<doc>/<doc>.pdf`. The harvester scans docket numbers since 2023 (about 640) and keeps 16 generation, need, large load and purchase dockets.
- **DEP Air Permit Documents Search**: the form's results call is a GET, `listpermits_get_data.asp`, not the POST the page shows (the POST page only paints a progress bar). A statewide SIC search is cut off at 6.5 MB, so the harvester searches SIC 49 and 73 county by county (about 8 seconds each). Permit zips come from `arm-permit2k.dep.state.fl.us` at about 6 MB a minute.
- **DEP Siting Coordination Office**: `floridadep.gov/water/siting-coordination-office` pages list applications in process and every certified plant with its conditions, and `publicfiles.dep.state.fl.us/Siting/Outgoing/` serves the documents (open).
- **DEP AirInfo**: the facility page `prodapps.dep.state.fl.us/darm-aircom/public/showPIFacInformationAction?armsFacilityId=<id>` is open and linked from each facility.
- **Queues**: every Florida utility queue is read from the Berkeley Lab Queued Up file (908 Florida rows: FPL 357, Duke 366 including its Florida rows, Tampa Electric 105, SEC 25, OUC 13, JEA 12, Gulf 30). The first `pull_queues.py --state FL` run lists 14 live requests to answer. The utilities' own OASIS pages answer a 455-byte frame.
- **Local records**: eight Legistar clients and three CivicClerk tenants answer open JSON (details in the `harvest_local.py` docstring); nine more index pages load through plain curl. Corrected tenant names found by probing: `jaxcityc`, `miamidade`, `broward`, `polkcountyfl`, `alachua`, `pbc`, `fortlauderdale`, `martin`, `seminolefl`, `lakecountyfl`, `okeechobeefl`.
- **ECHO**: `echodata.epa.gov/echo/air_rest_services.get_facilities?output=JSON&p_st=FL&p_sic=4911` returns a query id and counts (174 facilities); `get_qid` pages the rows.
- **SEC**: `data.sec.gov` with the declared user agent. NextEra is CIK 753308.
- **News and utility sites**: Florida Phoenix, Tampa Bay Times, WUSF, News4JAX and Utility Dive open through plain curl.

## Human walls

Each is a `human_wall` sentence in `coverage.json`. No script signs in with Baird's credentials.

- **Utility OASIS queues** (FPL, Duke, Tampa Electric, JEA, Seminole): framed OATI application, no public file. The Berkeley Lab file covers requests through 2025; later requests need a person to export the queue or ask the utility.
- **Local air programs**: the Hillsborough EPC site answers 503 to the ladder; Miami-Dade and Broward need a person with a browser for the permit list (see the entries). The sweep searches the Florida Department of Environmental Protection record by name first, since the big plants are DEP Title V permits.
- **County agenda sites no script reads** (Orange, Osceola, Brevard, Volusia, Hillsborough, Lee, Collier, Leon, Marion and others): the full list is in the harvest's not-scripted section. An email to the clerk, drafted for Baird.
- **The new DEP document system** (Laserfiche, live 2026-12-08): address not found yet; see the entry `dep-edms-transition`. Until it is found, engineering reviews and correspondence not in the permit zips are a lead for Baird.

## What a full run fetches

- `harvest_permits.py`: 67 counties by two SICs (about 20 minutes), about 40 name and owner word searches, then the permit zips issued since 2023-01-01 for matched plants and power or data center leads (4 a facility, 2 for a lead, at about 6 MB a minute each). Estimate 60 to 90 minutes. `--match-only` rebuilds outputs from the saved search results.
- `harvest_psc.py`: docket scan of 2023 to 2026 (about 650 headers), up to 25 filings for each generation docket, the siting page and its linked petitions. Estimate 15 to 20 minutes.
- `harvest_local.py`: 8 Legistar clients, 3 CivicClerk tenants and 29 index pages, up to 30 files each. Estimate 30 to 45 minutes; a page that needs Chrome waits on the shared lock.

## Manual rules the run leans on

The repo CLAUDE.md hard requirements apply in full. Florida leans on these:

- **Adds.** One verified source is enough: a queue row, a need or siting filing, a DEP air application or permit, a county record. A data center backup fleet at 50 MW summed nameplate is an add with Backup Power yes. Owner goes on every add. DEP permits name units and ratings in the application summary; electrical nameplate comes from the permit, the application or a commission filing.
- **Placeholders.** A resolved placeholder keeps one plant per real site. Rename it, set owner, county, status and dates, move the IRP box if needed. Run the duplicate check on each.
- **Status changes.** Green needs two independent publishers. A commission order and a utility release count as two; a DEP permit plus a local news story count as two.
- **Units.** A combined cycle block is one unit. Capacity is electrical nameplate only. Peaker retirements in Duke's plan are targets, marked approximate.
- **Status Detail and Notes** are additive, newest on top, and Status Detail carries its own links. Start year is never filled for shelved or cancelled units.
- **Sources.** Wayback copies are citable. gem.wiki is never cited. Cleanview, interconnection.fyi and everydatacenter.com start a search but never carry a value alone.
- **Batteries are never staged or asked about.**

## Guardrails (all exist; nothing to build)

Run `access_check.py --scope us-fl` before anything else reads the web. `state_gate.py` gates: `access-proof`, `statewide-coverage`, `permit-system`, `local-records`, `chase`, `ids_followup`, `dedup`, `queues`, `data-centers`, `irp-plans`, `validation`, `location`, `additive`, `questions`, `watch-case`, `add-basics`, `access`, `unit-names` and `headers`. `qc_checks.py --staged` with zero errors; `url_verifier.py` on every URL; `entity_lookup.py` before every new owner; `access_audit.py batches/us-fl --retry` on every give-up.

## Known leads the run must settle (each becomes a record or a coverage answer)

1. **JEA Power Island and St. Johns River Power Park unit 3**: read the need order, JEA's petition and the siting application; settle name, 675 or 706 MW and start year, and the combine-with-SJRPP possibility-sheet note.
2. **Big Bend unit 4 modernization** (Tampa Electric): the DEP Mod V petition of 2026-06-08 says unit 4 is rebuilt as a combined cycle; no GEM row exists for the new block. Check the 2027 plan schedule promise, the Polk unit 2 enhancements and Bayside unit 2.
3. **FPL's 3,276 MW of new combustion turbines (2032 to 2035)** and the 94 preferred sites: the plan names Martin; decide placeholders or the Manatee CT rows. Read the staff review and Appendix A.
4. **Vandolah** purchase by FPL (owner change, 2027-06-01) and its Northern Star owner entry.
5. **Duke Energy Florida's** four CTs in 2033 and 2034 (site not named), the Bayboro, Bartow, DeBary, Intercession City and Suwannee River retirements, and its large load tariff dockets.
6. **Seminole's** three placeholders against the 2026 plan (453 MW turbines in 2028 and 2030 and a 620 MW combined cycle in 2032 in the 2025 plan).
7. **FMPA's** combined cycle plant bought at the start of 2026 (plant not named in the pages read): find it in the revised plan of 2026-10-06 and the FMPA board packets.
8. **OUC Stanton** unit 1 cold shutdown and unit 2 gas only; **Gulf Clean Energy Center** units 4 and 5 retirement (end of 2029); **Lansing Smith** CT 3A.
9. **DeSoto DCIP data center**: county records, the rezoning, DEP application, owner, number and size of generators; the three-row split and 1,010 MW.
10. **Other data center leads**: the DEP SIC 73 list (CoreSite OR1 in Orlando and others), Duke, Tampa Electric and Florida Public Utilities large load tariff customers, county records in Sumter, Marion, Lake, Hernando and Polk.
11. **The 14 live queue requests** `pull_queues.py` lists, answered in `coverage.json` under `queues`, plus the 2026 requests the Berkeley Lab file lacks.
12. **Validation items** (15 fixes) and the **ID results**, each cleared by an edit.
13. **Location**: placeholders and DeSoto first, then the plants whose accuracy is approximate; Location without a data source on seven plants.
14. **Colleague baseline**: 35 units Amalia edited in October; a card says so when a document disagrees.
15. **Eagle LNG Maxville** (Duval) and other captive LNG rows from `captive_lng.py`.

## The run

Stages A to G as in the Amalia run plan (`notes/amalia_states_run_plan_2026-12-09.md`): A built, B start scripts and harvests (`pull`, `scope_filter`, `worklist`, `validation_report`, `no_tracker`, `assigned_comments`, `match_ids`, `irp_sheet`, `captive_lng`, `location_candidates`, `check_existing_links`, the three harvesters, `data_center_fleets`, `pull_queues`, `irp_plans`, `dedup_check`), C sweep, D scope-wide search by source family and Opus merge, E location hand-backs, F gate, deliverables and page, G ledger, roster and commit.

## What done looks like

Gate clean staging, the deliverable pair with a fresh stamp, `access_ledger.md`, the `amalia` page rebuilt and republished, `drafts_for_baird.md`, the roster row filled (Amalia Llano, packet built, follow-on), an `INDEX.md` line and a local commit.
