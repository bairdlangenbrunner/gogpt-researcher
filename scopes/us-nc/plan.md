# North Carolina update plan

North Carolina is a full-state update for Amalia Llano's review page, planned 2026-11-24 on the Wisconsin, New Mexico, Kentucky and Oklahoma pattern (`scopes/us-wi/plan.md`, `scopes/us-nm/plan.md`, `scopes/us-ky/plan.md`, `scopes/us-ok/plan.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, council and county record and news story. Scope tag `us-nc`. This plan is written to be run by another session, probably on a cheaper model, so it names every file and repeats the rules it leans on. Nothing in it has been built yet. The research prep is this plan and `scopes/us-nc/note.md`; the harvesters, `coverage.json`, `queues.json`, `irp_plans.json`, briefs and staging are Stage A and later work.

## Decisions

Settled by the request (Baird 2026-11-24):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`, https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL). Add `batches/us-nc/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives (22 priority-1 rows first, then Reidsville, then the operating rest).
- Models per step follow `docs/workflows.md`. The harvesters and the per-plant sweep run on Sonnet. The scope-wide agent, the resource plan reading and the location review run on Opus. Gates and merge calls stay in the main loop.

Who is working North Carolina: nobody this quarter, as far as the export shows. No row carries an "ALQ42026" note. The notes carry "NF" (Natalia Fretz) with dates from 12/19/25 to 5/26/26, and the last scoped edits are May 2026. The unfiltered export shows Jeanette Lim updating the coal side of Marshall on 2026-06-08. There is no Amalia baseline to protect. Re-pull at run time and check again.

Answered by Baird 2026-11-25 (these settle the list below): project calls, including the plan placeholders and the possible new plants, are the run's to make and go on the review page as staged suggestions under the usual rules, nothing waits for Baird; Dominion's plan is read again here for North Carolina's own plants, with no hand-off to the Virginia batch; reading the Utilities Commission site through real Chrome is fine; the order is Virginia, Wyoming, Utah, Arizona, Georgia, then North Carolina.

For Baird to confirm (not decided here):

1. Whether Virginia and North Carolina share the Dominion resource plan reading. `scopes/us-va/note.md` exists and another session is doing Virginia. The Dominion Energy VA and NC 2025 IRP placeholders (two announced units in the NC export) overlap. Proposed: the Virginia session reads the Dominion plan in full, this batch reads only the North Carolina parts and answers the two placeholders, and the two batches name each other in their notes. Needs your call so the two sessions do not stage conflicting edits to the same placeholders.
2. Whether the Chrome-driven NC Utilities Commission read (see Access) is acceptable for the commission harvester. It works through the real-Chrome route in `fetch.py` but is slow and may need a person at the keyboard. The alternative is to treat commission filings as read by hand with a human wall.
3. Whether to rename or remove the four Duke and Dominion resource plan placeholder plants once the 2025 Carolinas Resource Plan is read (a plan-year portfolio line is not a project). Proposed: keep them, answer each in a question, and stage no deletion.
4. Whether a new Sierra Club and EIP row for the four possible new plants (Blewett, Archer Daniels Midland Southport, EIP CC4 and CC5) should be researched as adds in this batch. Proposed: yes, one source is enough (Discovery SOP 3.1).

## What the export already shows (2026-11-24 pull)

91 scoped unit rows at 32 plants: 63 operating, 12 announced, 7 pre-construction, 5 mothballed, 3 construction and 1 shelved. The roster row says 22 units in development, 16,536.9 MW (12 announced, 7 pre-construction, 3 construction). The worklist (`work/worklist_us-nc.csv`) has 22 priority-1 rows, 1 priority-2 row (Reidsville, shelved) and 68 priority-5 rows. Only one Latest Activity date is filled (Reidsville, 2026-01-26).

- **In development, plant by plant:**
  - Belews Creek Combustion Turbine power station: units 1 and 2, 425 MW each, pre-construction, 2030.
  - Buck Steam Station GT1 and GT2: 425 MW each, announced, 2029. The certificate case is pending, with a hearing in March 2026 per the notes.
  - Davie-Davidson Combined-Cycle Project: 1394.9 MW (2032) and 1365 MW (2033), announced.
  - Dominion Energy VA and NC 2025 IRP power stations 4 (882 MW, 2035) and 6 (1466 MW, 2037): announced placeholders.
  - Duke Energy 2025 IRP CC power station 6 (1365 MW, 2040) and power station 8 (1284 MW, 2040): announced placeholders.
  - Fayetteville NetZero Data Center power station: 300 MW, announced. Owner Energy Storage Solutions.
  - Gastonia Energy Center: 275 MW, announced, Vitis Energy. EIP and the Sierra Club list say terminated or do not mention it.
  - Google Lenoir Data Center power station: 377.5 MW of backup diesel, pre-construction. Air permit 09733T11, owner Tapaha Dynamics.
  - James E. Rogers Energy Complex unit 6, second timepoint: 909.5 MW, announced, 2040 (the coal-to-gas conversion). EIA lists the unit as operating.
  - Kingsboro NetZero Data Center power station: 1800 MW, pre-construction, 2029. EIP says on hold.
  - Lincoln Combustion unit 18: 428 MW, announced, 2032.
  - Marshall Steam Station CT1 and CT2: 425 MW each, construction, 2028.
  - New Hill Digital Campus power station: 240 MW of backup diesel, pre-construction. Natelli, Wake County, rezoning filed.
  - Roxboro Steam Plant CC2: 1360 MW, construction, 2030, the NCEMC share. CC1 is 1360 MW, "operating 2026", Duke 84 percent plus NCEMC. EIP calls CC1 proposed.
  - Sherwood H Smith Jr unit 7: 240 MW, pre-construction, 2029. Docket E-2 Sub 1395, certificate expected mid-2026.
  - Tarboro NetZero Data Center power station: 300 MW, pre-construction. Rejected locally in September 2025 and appealed to Edgecombe Superior Court in November 2025.
- **Shelved:** Reidsville (priority 2). Sierra Club says terminated. The Latest Activity date is 2026-01-26 and the notes carry a Vitis link to a commission file.
- **Mothballed:** Rockingham County CT, five units at 196 MW each.
- **Operating plants with older research (Sarah Clark 2021, Jenny Martos 2022 to 2023):** Anson County, Asheville, Butler-Warner, Cleveland County, Hamlet, Kings Mountain, L V Sutton, Lee, Rosemary, Rowan, Sherwood Smith, Wayne County, Dan River and Buck CC1.
- **Odd things:**
  - Lincoln unit 17: GEM says 536 MW, Duke and EIA say 402 MW.
  - Roxboro CC1 is "operating 2026" in GEM with three sources disagreeing on the date.
  - Rogers unit 6 appears twice (coal timepoint 1 and gas timepoint 2). EIA says the gas unit has been operating since 2012. Check whether EIA is describing the old coal unit.
- **Coal side to keep visible (unfiltered export, never edited here except as a second timepoint):** Belews Creek 1 and 2 (coal with gas co-fire, retire 2040), Marshall 1 and 2 (2028) and 3 and 4 (2034), Roxboro 1 and 4 (2028) and 2 and 3 (2033), Mayo 1 (2030), Rogers 5 (2033), retired Allen, Asheville, Cape Fear, Lee, Riverbend, Sutton and others. Bioenergy plants (Craven, Plymouth Domtar, Riegelwood, Roanoke Rapids, New Bern, Lumberton) are out of scope but stay visible.
- **Validation report:** 48 items to fix by research at 16 plants (Belews Creek, Buck, the Dominion and Duke placeholders, Fayetteville, Gastonia, Rogers, Kingsboro, Lincoln, Marshall, Reidsville, Rockingham, Roxboro, Sherwood Smith, Tarboro). The types are missing data sources for owner, location, capacity, technology or carbon capture, and undated status steps. 72 items are ignored as coal-only (Asheville, Buck, Dan River, Rogers, Lee, Roxboro). Every fix is cleared by an edit (check 7). Re-run `validation_report.py --state "North Carolina"` at batch start.
- **Assigned Comments:** 1 open thread (Belews Creek unit 1, started 2024-11-08 by Gregor Clark and Jenny Martos, assigned to Dan O'Beirne, about gas co-firing and a 100 percent gas conversion by 2035), 3 completed. Answer it with an edit or a question.
- **No-tracker units:** none. **Captive LNG:** the workbook has no North Carolina row, but the data center list in the captive file names Fayetteville, Google Lenoir, Kingsboro, New Hill and Tarboro. **Location:** 6 approximate candidates (Belews Creek CT, Dominion IRP 4 and 6, Duke IRP CC 6 and PS 8, Gastonia) and no blank coordinates.

## ID join results to read with care

`work/ids_us-nc.md` (15 research tasks, 4 IDs to type, 2 EIP sheet rows to fill, 4 possible new plants, 2 problems).

- **IDs for the human to type into Other IDs:** Lee Steam Plant add EIA 58215 (keep 2709); Davie-Davidson EIP 4e40d57a-0fe7-4b6e-bc84-51d624818cb2; Rogers EIP 5a285fb5-642a-4e9b-8dc7-e9272e5d486f; Dominion IRP station 6 EIP 66bc1f2e-d5cf-41d5-b252-336f713af567. IDs have no Data Source and no staging lane.
- **Status conflicts to answer from documents (never cite EIP or the Sierra Club list):**
  - Buck CC1 (EIP proposed).
  - Gastonia (Sierra Club terminated).
  - Rogers unit 6 timepoint 2 (EIA operating since 2012, 909.5 MW).
  - Kingsboro (EIP on hold).
  - Lincoln 17 (EIA 402 MW against GEM 536 MW).
  - Marshall CT1 and CT2 (EIP and Sierra Club proposed or planned, GEM construction).
  - Reidsville (Sierra Club terminated, GEM shelved).
  - Roxboro CC1 (EIP proposed, Sierra Club under construction, GEM operating).
  - Roxboro CC2 (planned against construction).
  - Sherwood Smith 1 (EIP proposed against operating).
- **Possible new plants:** Blewett (Anson County, Duke, 70 MW oil, EIA 2707); Archer Daniels Midland Southport (EIA 54316, 52.5 MW standby gas turbines, Brunswick County); EIP "CC5" and "CC4" power plants (1360 MW each; CC4 is the Roxboro match, CC5 is probably Roxboro CC2 or a third block, settle from the docket).
- **Problems:** two EIP rows point at plants outside the North Carolina scoped export (L100001080695 and L100001080156). Find where those plants live and say so.
- EIP "Duke Energy 2025 IRP power station 6" (350 MW, 29ad0172-f0f0-40e2-bce0-7739bb04493c) may be IRP power station 8. Answer in a question. Do not type it.
- Two EIA rows (Blewett, ADM Southport) are not tied to any GEM plant. Blewett is probably oil-only; settle fuel and size before adding.

## State context the sweep needs

- **Grid.** Duke Energy Carolinas and Duke Energy Progress cover most of the state and are planned together as one Carolinas system. Dominion Energy North Carolina serves the northeast corner. Northeast North Carolina is in PJM. Electric membership cooperatives buy through the North Carolina Electric Membership Corporation (NCEMC). Municipal utilities buy through ElectriCities (North Carolina Eastern Municipal Power Agency and North Carolina Municipal Power Agency Number 1). Duke runs its own queue and its own open access transmission site.
- **Regulator.** The North Carolina Utilities Commission (NCUC) approves a Certificate of Public Convenience and Necessity (CPCN) for any generating plant, utility or merchant. Docket prefixes: E-2 is Duke Energy Progress, E-7 is Duke Energy Carolinas, E-22 is Dominion Energy North Carolina, E-100 is generic electric dockets (resource plans), E-34 is NCEMC. The known case numbers from the export notes are E-2 Sub 1318 (Roxboro CC1), E-2 Sub 1349 (Roxboro CC2, certificate issued October 2025), E-2 Sub 1395 (Sherwood Smith 7), E-7 Sub 1297 (Marshall). The 2025 Carolinas Resource Plan docket is probably E-100 Sub 208. Not verified; confirm from the docket system.
- **Resource plans.** Duke files a Carolinas Resource Plan with the NCUC. The 2025 plan was filed in October 2025 and the NCUC order is expected by December 31, 2026. It adds a 1,365 MW combined cycle and a 1,284 MW turbine unit in 2040. The 2025 Near Term Action Plan needs five combined cycles by 2033 (6,825 MW) and turbines of 2,825 MW by 2032. A new comprehensive plan was due in August 2026. Read every alternative portfolio, not only the preferred one. Dominion files its own North Carolina plan, folded into one Virginia and North Carolina document (the 2026 plan was due October 15, 2026). NCEMC and ElectriCities file or publish their own plans. Rosemary Power Station is tied to Dominion.
- **Air permits.** The Division of Air Quality (DAQ) in the Department of Environmental Quality issues every air permit in the state outside tribal land. Each facility has a seven digit Facility ID (county code plus number). The complete record is the DAQ electronic records system (Laserfiche, repository `AirQuality`). The notice feed (DEQ public notices, DAQ agency filter) lists only permits that went to public notice and is not the permit record.
- **Data centers.** Duke's large load pipeline and the Raleigh and Charlotte regions drive most of the new gas. The five data center plants in the export (Fayetteville, Google Lenoir, Kingsboro, New Hill, Tarboro) are only the ones GEM already has. Run `data_center_fleets.py --state "North Carolina"` and search the DAQ record by `*Data Center*` and by owner names. Engine fleets at a summed 50 MW nameplate are adds with Backup Power yes. Search the Apple, Microsoft, Amazon, Google and QTS names in Catawba, Cleveland, Caldwell, Person, Wake, Edgecombe and Richmond counties.
- **Local records.** County and town planning records name data center generator fleets long before an air permit exists. See Human walls and the local records section under New tooling.

## Access, probed 2026-12-10 (Stage A built)

Every source in `coverage.json` (21) opens through `access_check.py` except Duke OASIS, which is a person's step. What was found and what the build reads:

- **NC DEQ air permits.** Two workbooks on files.nc.gov (all active facilities, 1,625, and applications under review, about 360) open with plain curl. The Laserfiche WebLink at edocs.deq.nc.gov/AirQuality takes a session cookie and a JSON search by Facility ID and Document Group (Permitting, Public Participation); the PDFs download with plain requests. `harvest_permits.py` does all of it. A name search by wildcard works but is slow, so it runs once per lead. The notice feed is event cards and is read page by page.
- **NCUC eDockets.** Cloudflare challenge. `fetch.py` earns the clearance cookie in Chrome and `nc_lib.NCUC` replays it from curl_cffi: docket search (prefix match, write "E-2 Sub 1349"), docket documents (100 per page) and ViewFile PDFs all open. This closes the 2026-11-24 "document download unsolved" item, and Chrome-driven reading is not needed. `harvest_psc.py` reads the seed dockets and a company and prefix search.
- **Resource plans.** The 2025 Carolinas Resource Plan is docket E-100 Sub 207 (E-100 Sub 208 is Large Load Additions, a different case). Duke's page lists every volume as a PDF, open to curl (`duke_lib.py`). Dominion North Carolina plans are E-100 Sub 204, 214 and 220. NCEMC, NCEMPA, NCMPA1, Fayetteville PWC and others file only CEPS compliance plans (E-100 Sub 210 and 217). Greenville Utilities has no plan on file.
- **Queues.** Duke's own OASIS answers a stub, so Duke's North Carolina requests (409) come from the Berkeley Lab workbook, with PJM and TVA entries. `queues.json` is set for `pull_queues.py --state NC` (33 answers listed on the test run).
- **Local records.** CivicClerk answers for Rowan, Davie, Brunswick, Caldwell, Lenoir and Cumberland (15 events per call, paged); Legistar for Gaston and Wake County; Person County Laserfiche folder listings; index pages for Richmond, Lincoln, Davidson, Kings Mountain, Tarboro, Edgecombe, Rockingham and Fayetteville.
- Routes tried and results are one line each in `access_attempts.jsonl`.

## Human walls

- Duke OASIS queue: a person exports the North Carolina generation queue (the Berkeley Lab workbook stands in).
- Local bodies not scripted (Catawba, Cleveland, Gastonia city, Hamlet and Anson, Halifax and Roanoke Rapids, Greenville, New Hanover, Wayne and Goldsboro): a person opens the agenda pages listed in `harvest_local.py` and searches two years of agendas.
- North Carolina Secretary of State business search (Cloudflare Turnstile): a person looks up project LLCs.
- The captive LNG workbook opens only through the work Google profile.

## Manual rules the run leans on

- One verified source is enough to add a project. A status change is green only on two independent publishers. Status Detail and Notes are additive, newest on top.
- Capacity is nameplate electrical MW. A backup engine fleet counts at the summed nameplate (50 MW threshold). Compressor drive and mechanical drive never count.
- A coal-to-gas conversion unit is a second timepoint (Rogers unit 6, Belews Creek, Marshall, Roxboro conversions). Do not touch the coal timepoint.
- Start year is never filled for shelved or cancelled units. Mothballed units never get a retired year (Rockingham County CT).
- A plan placeholder (Dominion or Duke IRP unit) is not a project. Answer each with what the plan actually says.
- Never cite gem.wiki, globalenergymonitor.org, abarrelfull, EIP or the Sierra Club list. EIP and the Sierra Club only flag conflicts. A saved Wayback copy is always citable.
- Notes are plain language and say where to find each value (link, page, table, quoted row).

## Guardrails (all exist; nothing to build)

`state_gate.py` gates: `access-proof`, `statewide-coverage`, `permit-system`, `local-records`, `chase`, `ids_followup`, `queues`, `data-centers`, `irp-plans`, `validation`, `dedup`, `add-basics`, `location`, `additive`, `questions`, `watch-case`. `qc_checks.py --staged` must show zero errors before a build. `check_existing_links.py` runs on every Data Source link in the export before the sweep. `captive_lng.py`, `irp_sheet.py`, `match_ids.py`, `location_candidates.py` and `assigned_comments.py` all run for `--state "North Carolina"`.

## New tooling (build in Stage A, each with an offline test on saved sample pages)

1. **Air permit harvester** `scopes/us-nc/harvest_permits.py` on `scripts/harvest_lib.py`, tests in `tests/test_harvest_permits_nc.py`. Reads the AAPA all_permitted workbook for every facility, flags every gas, oil or engine facility by name and SIC hints, then queries the Laserfiche `AirQuality` repository per Facility ID for permit, application and public notice documents (cookie, JSON search, `ElectronicFile.aspx` download), downloads the newest permit and application for each, and extracts engine counts and kW or MMBtu/hr ratings. Also reads the applications under review list and the DAQ notice feed. It writes `scopes/us-nc/work/permits/`, with a failure report through `report_failure`. Entry in `coverage.json`: role `permit_record` (the AAPA list plus edocs repository) and role `permit_notices` (the notice feed).
2. **Commission docket harvester** `scopes/us-nc/harvest_psc.py`, tests in `tests/test_harvest_psc_nc.py`. Reads the NCUC docket system by real Chrome (see Access) for the docket numbers named in the Known leads and a docket-keyword search (CPCN, generating facility, combined cycle, combustion turbine, data center). Caches the docket index and every document it can read in `docket_cache`. Solve the ViewFile download first. If it cannot be solved offline, write the harvester to fall back to the filings that Duke and Dominion link from their own pages, and record the rest with a `human_wall`.
3. **Local records harvester** `scopes/us-nc/harvest_local.py`, tests in `tests/test_harvest_local_nc.py`. Reads agendas, packets and minutes for the lead counties and towns: Person (Roxboro), Rowan (Buck), Catawba (Marshall), Caldwell and Lenoir (Google), Wake (New Hill), Edgecombe and Tarboro, Cumberland and Fayetteville, Gaston and Gastonia (Vitis), Davie and Davidson (Davie-Davidson), Rockingham (Belews Creek and Reidsville), Richmond (Hamlet and the Rockingham County CT), Lincoln (Lincoln Combustion) and Cleveland (Kings Mountain, T5). Each entry in `coverage.json` role `local_records` with its own agenda address and a read note.
4. **Queue settings** `scopes/us-nc/queues.json` on the `us-ky` pattern: `state` NC, markets PJM (reader) plus Duke through `lbnl_entities` (Duke Energy Carolinas, Duke Energy Progress and any owner names the workbook uses), `pjm_states` `["NC"]`, and a `known` list of the GEM plants already matched so only unmatched gas, oil and unknown-fuel requests of 50 MW or more reach `needs_answer`. A market with no reader is read by hand and answered as `market <name>`.
5. **Resource plan list** `scopes/us-nc/irp_plans.json`: Duke Energy Carolinas and Duke Energy Progress (the 2025 Carolinas Resource Plan with every alternative portfolio, plus its supplements, NTAP and the 2026 comprehensive plan if filed), Dominion Energy North Carolina (the combined Virginia and North Carolina plan, shared with the Virginia session), NCEMC, ElectriCities (NCEMPA and NCMPA1), the NCUC order and Public Staff comments, and every municipal and cooperative utility with its own plan or capacity filing (Fayetteville PWC, Greenville Utilities, Rocky Mount, Wilson and others). A very comprehensive search; each answered in `coverage.json` under `irp_plans`.
6. **Coverage list** `scopes/us-nc/coverage.json`: the statewide sources above, including the permit record, notice feed, local records, the NCUC docket search, the Duke and Dominion pages, EIA, EIP, ECHO and the news sources.

## Known leads the run must settle (each becomes a record or a coverage answer)

1. **Roxboro CC1 and CC2 (Person County, E-2 Sub 1318 and 1349).** CC1 is shown "operating 2026". Confirm the real commercial date and the 84 percent Duke, NCEMC share from the commission order and the ownership. Settle the CC5 EIP row against these two blocks.
2. **Buck Steam Station GT1 and GT2 (Rowan County).** Find the CPCN docket and the March 2026 hearing result. Two turbines of 425 MW, announced, 2029.
3. **Marshall Steam Station CT1 and CT2 (Catawba County, E-7 Sub 1297).** GEM says construction, 2028. EIP and the Sierra Club say proposed or planned. Prove construction with a notice to proceed, a permit or a news story. The 2025 plan names more Marshall units.
4. **Belews Creek CT and the open Assigned Comment on Belews Creek unit 1 (gas co-firing).** Pre-construction, 2030. Find the CPCN or air permit. Settle the comment.
5. **Sherwood H Smith Jr unit 7 (E-2 Sub 1395).** Certificate expected mid-2026; read the order. Check the EIP "operating" conflict on unit 1.
6. **Lincoln Combustion unit 18 and unit 17 capacity.** 428 MW, 2032. Settle 536 MW against 402 MW for unit 17.
7. **Davie-Davidson Combined-Cycle Project.** Who is behind it and what the filing is. Settle the 1394.9 and 1365 MW units against any docket or news.
8. **Gastonia Energy Center (Vitis).** Probably terminated. Check city and county records and the Vitis site.
9. **Reidsville (Vitis, shelved).** Read the commission file linked in the notes (a ViewFile GUID) to settle the status, then the Sierra Club conflict.
10. **Data centers.** Google Lenoir (permit 09733T11, 377.5 MW of diesel), New Hill (Natelli, Wake County rezoning), Fayetteville, Kingsboro, Tarboro (court appeal). Settle the status of each from the permit record, planning records and news. Then sweep the DAQ record for engine fleets GEM lacks (T5 Data Centers Kings Mountain, Facility ID 2300396, is one hit already; settle its size) and the Apple, Microsoft, Amazon, QTS and other fleets.
11. **Rogers unit 6 timepoint 2.** The conversion to gas (909.5 MW, 2040). EIA says operating. Decide which unit EIA means.
12. **Duke and Dominion 2025 IRP placeholders (four plants).** Read each plan in full and answer each in a question, not a deletion.
13. **Possible new plants:** Blewett (70 MW oil, Anson County), ADM Southport (52.5 MW standby gas turbines), and the EIP CC4 and CC5 rows. One source each.
14. **Rockingham County CT (mothballed, five units).** Confirm the status and whether Duke plans a restart or retirement.
15. **Validation report fixes, 48 items, and the four IDs to type.** All by edit.

## The run

Stage A: tooling and access. Build the six items above with tests. Run `access_check.py --scope us-nc` and read `batches/us-nc/access_proof.json`. Stop here for review of the access result, as Wisconsin did.

Stage B: harvests. Fresh pull, `scope_filter.py`, `export_to_dump.py`, the permit harvest, the commission harvest, the data center step, `pull_queues.py --state NC`, `irp_plans.py`, `captive_lng.py`, `match_ids.py`, `validation_report.py`, `assigned_comments.py`, `no_tracker.py`, `location_candidates.py`, `check_existing_links.py`, `dedup_check.py`. Then `build_state_brief.py` with every flag and `build_sweep_args.py`.

Stage C: the per-plant sweep (`/state-sweep`), blind off, update mode, Sonnet. One agent per plant, shards to `batches/us-nc/staging`.

Stage D: the scope-wide agent on Opus for coverage, queues, data centers, local records and resource plans.

Stage E: assemble (`assemble_state.py`), the location review, and every gate until clean. Fix the gates, never relax them.

Stage F: `qc_checks.py --staged` with zero errors, then the build with a fresh stamp. Add `batches/us-nc/staging` to the `amalia` page dirs, run `build_all.py --only amalia`, publish with the Artifact tool from the work profile, then `build_all.py --mark-published amalia`.

Stage G: the close-out checks (`--closeout` prints CLOSE-OUT CLEAN, COMMENTS CLEAN) and a short handover note for Amalia that lists human walls, the typed IDs and the sheet rows for Baird.

## What done looks like

- Every scoped plant is read and either has an edit or a stated reason it does not.
- Every lead above is a record, a question or a coverage answer.
- Every statewide source in `coverage.json` is searched or has a proven human wall.
- The DAQ record is searched for every gas, oil and engine facility and every data center.
- Every queue request needing an answer is answered, and PJM and Duke are both read.
- Every resource plan is read in full and answered.
- All gates pass, `qc_checks.py --staged` shows zero errors, and the page is published.

## Stage status

Stage A built 2026-12-10: harvesters `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py` with `nc_lib.py` and `duke_lib.py`, `coverage.json`, `queues.json`, `irp_plans.json`, offline tests. Live test runs done on a limited scale; full runs not yet made. Defaults taken for the four confirm items (Virginia session reads Dominion, Chrome-driven reading not needed, four placeholder plants answered by question with no deletion, Blewett, ADM Southport and EIP CC4 and CC5 researched as adds).
