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
