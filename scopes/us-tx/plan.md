# Texas update plan

Texas is a full-state update (scope tag `us-tx`, postal TX), the largest US assignment: 15 researcher-days, priority high on the Q4 2026 Update sheet, owned by Baird in the personal-login run plan of 2026-12-10 (`notes/baird_states_run_plan_2026-12-10.md`). The old calibration pilot is dropped; the pipeline has matured since it was written. Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county record and queue request. This file is the plan only. Stage A (sources and harvesters) is built; Stages B to G are not run.

## Decisions

- The run is `update` mode, every plant, in four chunks: announced and pre-construction; construction and shelved; operating with open validation items or blank Data Sources; the rest of operating (run plan, "What each state needs built"). In-development plants come first inside each chunk.
- Colleague baseline: Texas rows edited in 2026 by other researchers keep their conventions (EIA and EIP IDs in Other IDs, TCEQ citations). Rows with a Q4 2026 Last Updated date by someone other than Baird change only when a verified document disagrees; list them in `batches/us-tx/baseline_rows.json` (already present) and pass it to `build_state_brief.py`.
- Texas rule (Dan O'Beirne 2026-11-24, Baird 2026-12-09): TCEQ RN numbers and ERCOT numbers (two digits, INR, four digits) go in Notes as additive lines, never Other IDs. `scopes/us-tx/note.md` has the form.
- Models follow `docs/workflows.md`: harvesters and the per-plant sweep on Sonnet; the scope-wide agent, plan reading and location review on Opus.

## What the export shows (2026-12-10 pull)

The scoped export (state "Texas") holds 605 unit rows at 281 plants. By unit status: operating 344, pre-construction 173, cancelled 38, announced 27, construction 10, retired 8, shelved 3, mothballed 2. By plant: operating 147, pre-construction 97, announced 25, cancelled 19, construction 9, retired 6, shelved 2, mothballed 2. In development (announced, pre-construction, construction, shelved) is 210 rows and 127 plants. 116 distinct county values appear, some spelled "Hays County", "AndersonCounty" or "Reeve"; the harvesters normalize them. Many in-development rows are 2024 to 2025 data center and peaker entries that may be stale; check ERCOT withdrawal and the permit record before inferring a status.

Plants named in the first rows by status: Fort Worth Power Core (Bastrop, Bell, Jack, Wheeler, Somervell and Williamson county plants), VoltaGrid and Crusoe backup fleets, Rayburn Energy Station, Longleaf Generation Station, CPV Basin Ranch, Spenser peaking plant, Project Permian, NET Power, the EmberClear plants, Entergy Texas Legend and Orange County Advanced, Texas Critical Data Center, CloudBurst, Longhorn Data Center.

## State context the sweep needs

- ERCOT serves about 90 percent of load and is not FERC-jurisdictional. The panhandle and east edges sit in SPP (Southwestern Public Service, Xcel) and MISO (Entergy Texas); El Paso Electric is WECC. A plant's grid operator decides which queue lists it.
- Regulators: the Public Utility Commission (generator registration, CCNs, the Texas Energy Fund loan program), TCEQ (air permits: New Source Review, PSD, standard permits and permits by rule, Title V), the Railroad Commission (gas supply side only).
- Policy: Senate Bill 6 (2025) governs large loads and co-location with existing plants; Texas Energy Fund In-ERCOT loans finance new dispatchable gas (project 55826 rules; applicant cases found by search); old Chapter 313 and new JETI school tax agreements and county Chapter 312 abatements show projects early.
- Data center gas and backup engine fleets file standard permits (permit 6005, Form PI-1S) and permits by rule; the data center step (`data_center_fleets.py --state Texas`) reads them from the harvest.

## Access, probed 2026-12-10

Every attempt is in `scopes/us-tx/access_attempts.jsonl`.

- TCEQ was in a declared cyber incident. `www.tceq.texas.gov` answered a "temporary homepage" and 404 for every page; `records.tceq.texas.gov`, `www2`, `www14` and `www15` timed out. Routes tried: fetch ladder, Chrome render, host variants, Wayback, web search. What worked: Wayback copies (the pending permits datatable 2025-12-23, Title V pending 2025-05-24, NSR pending 2026-01-07) and the Central Registry open data on data.texas.gov (Socrata datasets msah-s2rv, 5eqq-7nad, 9iad-hrn8, t34q-qzi3, tzyg-j7q4: RN, site, county, customer, and permit numbers for programs AIRNSR and AIROP). The open data has no pending-permit or standard permit registration dataset beyond those program rows; a registration's own packet is in Records Online.
- PUC Interchange needs no sign-in: the case search at `/search/search/` takes `Description`, `UtilityName` and `DateFiledFrom`; filings at `/search/filings/`; PDFs at `/Documents/<control>_<item>_<id>.PDF`. Texas Energy Fund projects 54999, 55812, 55826 and 56896 read cleanly.
- The Comptroller's Chapter 313 table (689 applications) and JETI table (26 applications) are plain pages.
- County agendas: Ector and Taylor (CivicPlus AgendaCenter) and Cameron (PDF links) work. Pecos posts agendas as web pages; Reeves and Nueces answer 403 to a plain request; Shackelford, Jack, Hood, Brazoria, Harrison, Bell, Angelina and Hale did not connect; the Legistar web API (Bexar, Harris, Travis, Williamson, Hays, Dallas) answers Access Denied to scripts.
- Queues: ERCOT's monthly GIS report listing and the SPP and MISO queues are read by `pull_queues.py`. El Paso Electric's active queue PDF is `https://www.epelectric.com/el-paso-electric/uploads/epes-interconnection-queue-active.pdf` (the address a web search returned, `epe-interconnection-queue_active.pdf`, is a 404).
- EPA ECHO answers for Texas SIC 4911, 4931 and 7374 (a lead list).

## Human walls

- TCEQ Records Online, Central Registry search, Air Permits Online and public notice search are down until TCEQ finishes its incident response. A person opens the regional office or the main line (512-239-1000) for any plant whose permit documents are only on that system, or the research reruns `harvest_permits.py` once the sites are back. The open data keeps RNs and permit numbers available meanwhile.
- Reeves County, Nueces County and the large counties on Legistar need a Chrome step or the county clerk's agenda page (Stage D or a browser step; the Chrome lock is shared).
- Chapter 312 abatements and city councils (Abilene, Pecos, Odessa, Midland, Amarillo, Fort Worth, Denton, Georgetown) have no state list; each city's own agenda portal was not probed.

## What a full run fetches

- `harvest_permits.py`: about 200 Socrata searches (name, customer and legal name for about 585 terms in batches of 15, across five datasets), the bulk read of new power and data center air registrations since 2024, three TCEQ pending lists, ECHO for three SIC codes, and Records Online by RN for matched plants once TCEQ is back. Estimated 30 to 60 minutes (a Socrata `like` query takes 2 to 10 seconds). Output about 7,000 facilities; roughly 970 land in `_unmatched.md` and are mostly noise to skim for generator fleets and data centers.
- `harvest_psc.py`: about 65 searches, then up to 10 filings read per key case (maybe 150 cases). Estimated 20 to 40 minutes.
- `harvest_local.py`: two Comptroller lists, three county agenda centers, newest files first. About 10 minutes plus OCR time for scans.

## Known leads the run must settle

- JETI gas plant leads: NRG THW GT (Cypress-Fairbanks ISD), NRG Cedar Bayou 5 (Goose Creek CISD), NRG Greens Bayou 6 (Galena Park ISD), Energy Forge One (Pecos-Barstow-Toyah ISD), and Chapter 313 rows Goodalta Power Center (Kerens ISD), Gulfstar Power (Wharton ISD), DHI Power (Fort Stockton ISD), Hopkins Energy, Corazon Energy, Neches Valley Power.
- El Paso Electric queue: Q26-LG-3-26-4 (3,000 MW, Picante-Caliente 345 kV line, 2031), Q26-LG-3-30 (516.8 MW, Otero 345 kV, 2029), Q26-LG-3-31 (1,033.6 MW, Pine-Caliente 345 kV line, 2029), all gas in El Paso County with no GEM plant.
- The EIP sheet's Texas leads (16 facilities and 5 units on `NewforGEM_Plants` and `NewforGEM_Units`), researched like any lead.
- Data center campuses named in the harvest (Stargate and Crusoe at Abilene, Fermi America at Amarillo, Pacifico GW Ranch, Poolside Project Horizon, Vantage Frontier at Shackelford County, VoltaGrid, CloudBurst, Enchanted Rock fleets): patterns are in `harvest_permits.py` LEADS and `harvest_local.py` LEADS.

## Stage status

- 2026-12-10: Stage A built by the Texas stage agent: `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `queues.json`, `coverage.json`, `irp_plans.json`, `note.md` additions, offline tests under `tests/` (names end `_texas`). The TCEQ sources are on Wayback and the open data until TCEQ recovers. No batch, staging or sweep was started.
- 2026-12-10 15:29: chunk 1 swept (116 of 116 plants, Sonnet), then the run paused at the usage limit and Texas was left for another session that never started it.
- 2026-12-11 ~10:50 ET: restarted. Chunks 2 to 4 (165 plants in 79 groups, Sonnet, `--group-max 5`) launched as one sweep; arguments saved in `batches/us-tx/staging/sweep_args_c234.json`. Call: the 2026-12-10 08:13 export is kept so all four chunks read the same data; the `note-drift` gate catches any database note that changed since. TCEQ still down at 10:45 (temporary homepage; records and Central Registry time out). Disk 16 GB free.
- 2026-12-11 ~11:30 ET: sweep of chunks 2 to 4 done, 165 of 165 plants, 79 Sonnet agents, no errors; all 281 plants now have results. Statewide pass started: contract `batches/us-tx/shards/_state.parts/CONTRACT.md` (from Indiana's, with a Texas section on the TCEQ outage, the RN and INR Notes rule, grid operators and engine fleets), seven Sonnet parts: plans, data centers, TCEQ unmatched permits, commission and local records, ERCOT queue in two halves (`ercot_keys_1.txt`, `ercot_keys_2.txt`), and SPP, MISO, El Paso Electric, EIA, EIP and news. Call: seven parts rather than four because Texas has 126 ERCOT requests, 756 unmatched permit facilities and 61 data center sites. Opus merge follows.
- 2026-12-11 afternoon: all statewide parts done, plus two follow-ups (a second data center part for about 75 sites the first left unread, and a second records part for the Abilene, Odessa, Reeves, Legistar, Nueces and Amarillo gaps). Opus merge launched with the cross-part duplicates and calls listed (Pin Oak Creek, Tolk 5, Caprock Ranch, Frontera, the chemical-plant cogeneration threshold, Valero petroleum coke, Bryant Ranch storage, SpaceX Starbase, Palomino Alpha, Thunder Bird, Fort Worth Power Core capacity).
- 2026-12-11 afternoon: Opus merge done (60 new plants, 6 new units, 14 questions, 44 watch items, 36 new entities; log in `batches/us-tx/shards/MERGE_LOG.md`). Call: Notes has no Data Source column, so a staged Notes line (RN, INR, permit number) keeps its evidence under refs key `links`, like a name; `schema_constants.SOURCELESS_TEXT_COLUMNS`, `ref_col_for`, gate `orphans` and the assembler's action text changed, test `tests/test_notes_sourceless_texas.py`. Texas is the first batch to stage Notes. Fresh pull at about 12:50 (export was 1.2 days old; no other session was mid-sweep); reassembled; note-drift passes. Gate: headers, orphans, permit-system (coverage `what` sentences) now pass. Still failing: access (audit retry running), validation 38, chase 51, local-records 75, questions 45, access-ledger. Three Sonnet fix agents launched (watch-item local records, data center local records, plant validation and chase); questions and the ledger follow.

## TCEQ redo after the outage (decided with Baird 2026-12-11)

- Call: TCEQ was in a declared cyber incident from 2026-12-10, so the Texas batch is built on Wayback copies and the Central Registry open data on data.texas.gov, and the TCEQ part is redone when the sites are back. Every TCEQ link in the batch is a saved copy and the note says so. The access retry was capped at the non-TCEQ addresses; the TCEQ addresses are listed in the access ledger as site down, retry after recovery.
- What the saved copies cover: the Title V and new source pending lists have Wayback copies dated 2026-11-29, 11 days before the outage. The pending permits datatable's newest copy is dated 2025-12-23, a year old, so permits that entered review in 2026 are not in it. Nothing filed or changed since 2026-11-29 is visible. The newest Wayback copies of individual Records Online documents vary by document.
- Recovery check: open `https://www.tceq.texas.gov` and `https://records.tceq.texas.gov` and `https://www15.tceq.texas.gov/crpub/` once a week, and sooner when TCEQ's homepage drops the temporary notice. The batch can be redone as soon as Records Online and the Central Registry search both answer.
- Redo steps, in order: (1) rerun `harvest_permits.py` for Texas with `--since 2026-11-29` so only permits filed or changed since the last good pending lists are read, then a full pass of Records Online by RN for every matched plant and every lead; (2) rerun `access_audit.py --retry` on the TCEQ addresses and clear the ledger rows; (3) reread the plants whose notes say the permit documents were not read: grep the shards and the ledger for TCEQ saved-copy and site-down notes to build the list; (4) rerun the data center step for sites whose answer rested on a missing permit; (5) rebuild the briefs for those plants, sweep them, merge, and run the gate; (6) tell the reviewers which cards changed.
- Interim cover: a person can call a regional office (numbers on TCEQ's temporary homepage, Air Contacts PDF) for any plant where the permit document is the missing piece. The call list is built from the permit numbers in the open data.
- Not done in this pass: the Texas Register notices for TCEQ air permits were not read.

### Permit discovery pass after TCEQ recovers (Baird 2026-12-11)

- Some plants can only be found through the permit documents, so the redo includes a discovery pass, not only a recheck of known plants. Download every air permit and registration on TCEQ's Records Online for power-like and data center facilities, and read them for generating units and backup engine fleets the GEM database lacks. The open data already lists 756 power-like facilities that match no GEM plant (`batches/us-tx/harvest/_unmatched.md`); their documents are the first to read, then the facilities with pending applications, then the rest of the roughly 6,200 matched ones.
- Method: `harvest_permits.py` already lists documents by RN and reads PDFs with OCR where needed. For the pass, run it on the unmatched list with document reads on, log every download through `harvest_lib.log_download`, clean caches only with `clean_work.py`, and watch disk space (the run needs several GB). Each fleet or plant found is checked with `dedup_check.py` and staged as an add at the threshold (50 MW; summed nameplate for backup fleets), then goes through the gate like any add.
- Until then the interim list of plants with no document read is `scopes/us-tx/tceq_call_list.md`.
