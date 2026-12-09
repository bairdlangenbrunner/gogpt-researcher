# California update plan

California is a full-state update, prepared 2026-12-08 as Stage A of the Warda states run (`notes/warda_states_run_plan_2026-12-08.md`, Wave 1). It is the largest scope so far in plant count. Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county and city record and news story. Scope tag `us-ca`. This is Stage A only: sources, access, readers and the plan. No briefs, no sweep and no staging exist yet. Nothing in the leads below is verified.

## Decisions

None yet. Nothing here waits for Baird. The run's own calls (new fleets, extensions of once-through-cooling plants, the Scattergood and Grayson units, the Imperial Irrigation District repowering) go on the review page as staged suggestions under the usual rules.

Defaults the plan takes unless Baird says otherwise:

- Mode is `update`, every plant, in the order `worklist.py` gives.
- A backup generator fleet at 50 MW summed nameplate is an add, never a skip. Capacity unknown means add with capacity blank. This includes every Energy Commission small power plant exemption case for a data center.
- The Energy Commission lists some exemption cases only as "Under Review". Those are `announced` unless a permit application or a district authority to construct exists, which is `pre-construction`.
- The 36 plants GEM lists in Los Angeles, Orange, Riverside and San Bernardino counties are searched in South Coast FIND by name. Plants with no city in the export (14 of 139) are placed in a district by hand in the sweep.

## What the export shows (2026-12-08 read of `scripts/gem_export_gogpt_scoped.csv`)

Scoped export: 246 unit rows at 139 plants. By status: 224 operating, 11 retired, 4 mothballed, 4 pre-construction, 2 announced, 1 construction. The roster row counts 7 units in development, 1,723 MW. Last Updated runs mostly 2021 (148 rows), 2022 (27), 2023 (26), 2025 (37) and 2026 (7). Latest Activity is blank on all 246 rows. Researchers on the rows: Sarah Clark 149, Jenny Martos 45, Nagwa Abdallah 36, Natalia Fretz 8, Andrew Mkali 6, Gregor Clark 1. Location accuracy is `exact` on 244 rows and `approximate` on 2. The export carries no county for any plant, so the sweep reads the county from the city and the coordinates.

In development, plant by plant:

- 1977 Saturn Data Center Project (Monterey County): 96 MW of diesel, pre-construction, owner HMC StratCap 1977 Saturn LLP.
- Gilroy Data Center power station (Amazon Web Services): 62.5 MW of diesel, pre-construction. The Bay Area air district evaluation for applications 31312 and 707247 (February 2026) lists the engines.
- CE&P Imperial Valley 1 (Brawley): 50 MW, pre-construction.
- Scattergood unit CC2: 346 MW, pre-construction, 2029. The city council denied an appeal on 2026-08-04.
- Grayson unit RICE 1 (Glendale): 55.8 MW, construction, 2026.
- El Centro RICE 1 (Imperial Irrigation District): 112.8 MW, announced, 2029.
- CTV NET Power (Elk Hills): 1,000 MW, announced, no start year.

Retired units and once-through-cooling plants (a lead for the sweep, since GEM planned-retire years may be out of date):

- Retired: Dynegy Oakland GEN2 (2021), Grayson 4 and 5 (2023) and CC1 (no year), Inland Empire units 1 and 2 (2020, 410 MW each, so both units went in one year and the plant should be checked for a conversion or a sale), Redondo Beach 5, 6 and 8 (2023), SEGS VIII (2021) and SEGS IX (2024).
- Mothballed: CES Placerita (90 MW), Olive units 1 and 2 (Burbank, 110 MW), SC 1 Data Center phase 2 (97.3 MW of diesel).
- Planned retire years in GEM: Alamitos 3, 4 and 5 (2026), Huntington Beach 2 (2026), Ormond Beach 1 and 2 (2027), Ellwood (2027), Harbor CC1, Haynes CC1 and Scattergood 1 and 2 (2029). The State Water Board advisory report of March 2026 puts the cooling compliance date for Alamitos, Huntington Beach and Ormond Beach at 2026-12-31 with no extension found, so Ormond Beach's 2027 in GEM needs a source. See the status leads below.

Validation report, assigned comments, no-tracker units and the ID join have not been run (Stage B).

## State context the sweep needs

Full detail goes in `scopes/us-ca/note.md`. In short:

- The California ISO (CAISO) runs most of the grid and the market. Los Angeles Department of Water and Power, Sacramento Municipal Utility District, Imperial Irrigation District and several cities run their own balancing areas or are partly outside CAISO.
- The Public Utilities Commission (CPUC) regulates Pacific Gas and Electric, Southern California Edison and San Diego Gas and Electric. Publicly owned utilities plan on their own and file with the Energy Commission (docket 18-IRP-01).
- The Energy Commission licenses thermal plants of 50 MW and up, and grants small power plant exemptions below 100 MW. Data centers use the exemption for backup fleets, so the Commission's docket names fleets long before an air permit is public.
- Air permits are split among 35 local air districts. Bay Area, South Coast, San Joaquin Valley and Sacramento Metro hold most of the plants and nearly all of the data center fleets. Searching one district misses the rest.
- Once-through cooling rules close or limit coastal gas units on dates the State Water Board sets and the Energy Commission and CAISO can extend.

## Access, probed 2026-12-08

Everything below was run through `scripts/fetch.py` unless noted. `scripts/access_check.py --scope us-ca` proved all 39 `coverage.json` entries on 2026-12-08 (`batches/us-ca/access_proof.json`).

Works, no wall:

- Energy Commission Power Plant Listing (`energy.ca.gov/proceedings/power-plant-listing`, plain curl). 110 cases, each with a page at `/powerplant/<technology>/<slug>` giving owner, docket, MW, status and a description with engine counts. The docket log is a plain GET at `efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=<number>` (47 rows for 24-SPPE-01, no paging); a missing docket answers "No project selected". Filed documents are plain PDFs at `GetDocument.aspx?tn=<TN number>` (a 22 MB PDF for one case). Reader: `scopes/us-ca/harvest_cec.py`. Smoke run read 26-SPPE-03 and its application (640 KB of text).
- Bay Area Air District (`baaqmd.gov`, plain curl). The notice and application lists are tables built by script. The page's own data call is open: `/en/api/admin/table/data/<page id>/<base64 of the table's data source id>/<hash>` returns every row as JSON (118 notices in 2026, about 1,800 rows in Recent Permit Applications). The route was found by reading the site's table script after the plain page came back empty and `--render` gave only the first five rows of each year. Each notice page's document list comes from the same call and links the engineering evaluation PDF. Reader: `harvest_permits.py`. Smoke run read the Amazon Gilroy evaluation.
- South Coast AQMD FIND (`xappprod.aqmd.gov/find`). `Facility/FacilitySearch` (POST, JSON body, `OrderBy` must be `name`, `bus_info_id` or `oof_status_desc`; any other value answers a misleading "scheduled maintenance" page), `Facility/FacilityDetail` (GET) and `Equipments/EquipmentList` (POST, `OrderBy` `appl_nbr`). No sign-in. Reader: `harvest_permits.py`.
- San Joaquin Valley APCD (`apps.valleyair.org/PublicPermits`). `Search/SearchByFacilityDataTable` (POST, DataTables form with the portal's own field names) and `Facility/FacilityDocuments?facilityID=` (POST) answer JSON. The notices page `ww2.valleyair.org/notices/` is server-built cards. Reader: `harvest_permits.py`.
- Sacramento Metropolitan AQMD notices (`airquality.org/about-us/news-notices`). A SharePoint list; plain curl gets an empty list and `fetch.py --render` gets it. Reader: `harvest_permits.py`. The district has no facility search.
- EPA ECHO (`echodata.epa.gov`, air facility service, no key): 207 California SIC 4911 facilities. Cross-check only.
- Legistar web API (`webapi.legistar.com/v1/<client>/matters`, open JSON) for San Jose, Santa Clara, Hayward, Mountain View, Stockton, Newark, San Leandro, Oakland, Long Beach, San Francisco and one client named `sacramento` (check which body it is). The filter allows four search terms per call (a longer filter answers 400 "node count limit"). Attachments are at `legistar1.com`. Many other client names answer 403, which means the city is on another platform. Reader: `harvest_local.py`.
- CEQAnet (`ceqanet.lci.ca.gov/Search?DevelopmentType=...&StartRange=...&EndRange=...`, through the fetch ladder) lists every environmental review notice. It shows 100 rows at most, so the reader asks month by month. The text search box is a Google search, so the reader filters titles itself.
- CPUC (`cpuc.ca.gov/irp`) and its documents at `docs.cpuc.ca.gov` load; the docket page at `apps.cpuc.ca.gov` renders its document list only by script and did not render under `--render`, so the PG&E plan PDF was not found.
- CAISO public queue report (`caiso.com/documents/publicqueuereport.xlsx`): `fetch.py` returned the workbook (about 385 KB of text). No reader. See Human walls and the patches in the report.
- Other districts load: Mojave Desert (fingerprint route), Imperial County, San Diego County, Ventura County, Santa Barbara County, Monterey Bay, Feather River, Yolo-Solano, Antelope Valley, Placer, North Coast Unified, Shasta (fingerprint route), Colusa county site.

Did not work:

- Eastern Kern APCD (`kernair.org`, `www.kernair.org`): status 000 on the plain, fingerprint and render routes. Tehama County APCD: no site found (`tehamacountyapcd.org` status 000, searches gave only Air Resources Board pages). Both are in `coverage.json` with a human wall sentence.
- Imperial Irrigation District OASIS folder (`oasis.oati.com/woa/docs/IID/IIDdocs/`): a certificate failure and no listing. No IID-published queue page was found.
- Legistar for Fremont, Sunnyvale, Milpitas, Gilroy, Los Angeles, Pittsburg, Vernon, Antioch, Tracy and counties answered 403: those cities are on other platforms.

## Human walls (expected)

- Bay Area facility permit and engine lists beyond the notices: a public records request.
- Sacramento Metro facility files: a public records request.
- Eastern Kern and Tehama County districts: a call or email, as written in `coverage.json`.
- IID, LADWP and SMUD generator queues: ask each utility's transmission planning group.
- PG&E's 2026 individual plan PDF: not found on the CPUC pages; ask or find it through the PG&E regulatory page.

## New tooling (all in `scopes/us-ca/`, tests in `tests/`)

- `ca_common.py`: plant list, name matching, lead names and the logged save helper.
- `harvest_cec.py`: Energy Commission cases, docket logs, docket number scan, key filings. Test `tests/test_harvest_cec_california.py`.
- `harvest_permits.py`: Bay Area, South Coast, San Joaquin Valley, Sacramento Metro and ECHO readers, writing `batches/us-ca/harvest/facilities.json` in the Arizona shape. Test `tests/test_harvest_permits_california.py`.
- `harvest_local.py`: Legistar and CEQAnet readers, writing `batches/us-ca/harvest/local_records.md` and `.json`. Test `tests/test_harvest_local_california.py`.
- Fixtures in `tests/fixtures/harvest_ca/` are saved copies of the live answers.
- Every harvester calls `harvest_lib.log_download` after each save (ledger `scopes/us-ca/downloads.jsonl`). Only small smoke runs were made; no full harvest yet.

## Known leads to settle (searched 2026-12-08, unverified)

Leads only. Nothing here is staged. A lead that rests only on a third-party listing stays a lead until a district, commission or city record names it.

### 1. Data center backup generator fleets (50 MW or more summed)

All CEC entries are small power plant exemption (SPPE) cases. The CEC page gives docket, owner, MW and engine count.

- AVAIO Pittsburg Backup Generating Facility. Docket 24-SPPE-01. Thirty-seven 3 MW diesel generators, up to 92 MW, Pittsburg (Contra Costa County). Owner AVAIO Digital Partners I, LLC. CEC status Exempted. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/avaio-pittsburg-backup-generating-facility-pbgf)
- Bowers Backup Generating Facility. Docket 22-SPPE-01. Thirty-two Tier 4 diesel generators, up to 72 MW, 2805 Bowers Avenue, Santa Clara. Owner GI Partners. CEC status Exempted. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/bowers-backup-generating-facility)
- Charcot Avenue Backup Generating Facility. Docket 26-SPPE-03. Forty-four diesel generators (42 at 3 MW), up to 99 MW, San Jose. Owner Prologis, L.P. CEC status Under Review. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/charcot-avenue-backup-generating-facility)
- Silver Creek Backup Generating Facility. Docket 26-SPPE-02. Forty-four diesel generators (42 at 3 MW), up to 99 MW, San Jose. Owner Prologis, L.P. CEC status Under Review. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/silver-creek-backup-generating-facility-scbgf)
- NorthTown Backup Generating Facility. Docket 25-SPPE-02. Forty-two diesel generators, up to 97.3 MW, Trimble Road area, San Jose. Owner GIC San Jose, LLC. CEC status Under Review. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/northtown-backup-generating-facility)
- Vernon Backup Generating Facility. Docket 25-SPPE-01. Forty diesel generators, up to 99 MW, for the Goodman Energy Park data center in Vernon (Los Angeles County). Owner GIC Vernon LLC. CEC status Under Review. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/vernon-backup-generating-facility-vbgf)
- RB Inyokern Data Center. Docket 26-SPPE-01. Forty 3 MW diesel generators, up to 99 MW, Inyokern (Kern County). Owner R&L Capital, Inc. CEC status Under Review. Local groups and the China Lake Naval Base have opposed it. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/rb-inyokern-data-center)
- San Jose Data Center 04. Docket 22-SPPE-02. Up to 97.8 MW of backup generation, Orchard Parkway and Component Drive, San Jose. Owner Microsoft. CEC status Under Review. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/san-jose-data-center-04)
- San Jose Data Center (Microsoft, 1657 Alviso-Milpitas Road). Docket 19-SPPE-04. Capacity listed as 99 MW. CEC status Exempted. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/san-jose-data-center)
- Microsoft San Jose air district permits. A search summary of Bay Area air district notices says permits cover 140 natural gas backup engines plus diesel units, and a later authority to construct covers 84 more gas backup engines, with maximum demand of 99 MW. Check the engine ratings in the notice. A gas backup fleet would be an add if the engines are electric generators. [State Clearinghouse record](https://ceqanet.lci.ca.gov/2021020002/9)
- STACK SVY03A Data Center Campus. Docket 23-SPPE-01. Up to 76.6 MW of backup generation, 26203 Production Avenue, Hayward. Owner STACK Infrastructure. CEC status Exempted. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/stack-svy03a-data-center-campus)
- Lafayette Backup Generating Facility. Docket 20-SPPE-02. Listed capacity 99.8 MW, Lafayette Data Center, Santa Clara. CEC status Exempted. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/lafayette-backup-generating-facility)
- Martin Backup Generating Facility. Docket 22-SPPE-03. Forty-four 2.75 MW diesel generators, up to 96 MW, 651 Martin Avenue, Santa Clara. Owner Martin Avenue Properties, LLC. CEC status Exempted. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/martin-backup-generating-facility-mbgf)
- CA3 Backup Generating Facility (Vantage). Docket 21-SPPE-01 per a search summary. Forty-four 2.75 MW diesel generators, 96 MW, 2590 Walsh Avenue, Santa Clara. Exempted, notice of determination dated 2022-08-12. Docket number and counts not opened in the filings. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/ca3-backup-generating-facility)
- Laurelwood Data Center (MECP1 Santa Clara 1, LLC), 2201 Laurelwood Road, Santa Clara. CEC docket reported as 19-SPPE-01. Notices describe 55 or 56 diesel generators at 3.0 MW each (about 165 to 168 MW if all counted), permitted in phases. Air district notice of determination for sources S-1 to S-21, application 32142, was posted 2024-09-04. The generator count differs between sources. [CEC page](https://www.energy.ca.gov/powerplant/reciprocating-engine/laurelwood-data-center)
- McLaren Backup Generating Facility (Vantage), Santa Clara. A search summary says the air district gave an authority to construct for four added 4,043 horsepower generators. Total fleet size and docket number not found. [CEC page](https://www.energy.ca.gov/powerplant/backup-generating-system/mclaren-backup-generating-facility)
- Great Oaks South Backup Generating Facility (SV18), San Jose, Equinix. A May 2026 notice (per a search summary) covers six added 3.35 MW diesel generators. Total fleet and docket number not found. [State Clearinghouse record](https://ceqanet.lci.ca.gov/2020100431/8)
- NTT Sacramento data center. A federal environmental document says 24 backup generators are permitted by the Sacramento Metropolitan Air Quality Management District with a 50-hour limit. Engine size and MW not found, so this is a lead to size. [Department of Energy document](https://www.energy.gov/sites/default/files/2024-08/sea-07-banc-special-environmental-analysis-2024-04-19.pdf)

Context. Amazon Gilroy (application 31312 and 707247, twenty-five 2.5 MW critical diesel engines plus two small ones, Camino Arroyo) is already in the tracker; the air district evaluation is dated 2026-02. A Center for Biological Diversity petition to the Bay Area air district (2026-04-22) says Bay Area data center sites can have 20 to 50 diesel generators each, which is a hint that more fleets sit under permit notices. [Petition](https://biologicaldiversity.org/programs/energy-justice/pdfs/Diesel-generator-data-center-petition-04222026.pdf)

### 2. New or repowered gas plants and gas turbine projects

- Golden Valley Technology Hub, Elk Hills oil field near Taft (Kern County). A 275 MW data center campus by California Resources Corp. with Beacon Data Centers. Power would come from CRC's existing 550 MW Elk Hills Power Plant over a new 4.9 mile 230 kV line, with a 125 MW battery and fifteen 2.5 MW diesel generators as backup (about 37.5 MW, under the threshold). Kern County notice of preparation of an environmental impact report received 2026-11-02, comments due 2026-12-04, construction start expected in 2028. The gas plant is existing, so this is a load lead, not a new plant. [Kern County Planning notice summary](https://kerncre.com/news/golden-valley-technology-hub-eir/)
- El Centro Generating Station Unit 4 Repowering, Imperial Irrigation District. Retire Boiler 4 and add up to six 18.82 MW Wartsila gas engines (about 113 MW), 485 East Villa Avenue, El Centro. Mitigated negative declaration received 2025-03-19. Check whether this is the same record as the tracker's announced El Centro unit. [State Clearinghouse record](https://ceqanet.lci.ca.gov/2025030791)
- El Centro Generating Station Unit 3, 84 MW simple cycle, listed by the CEC as a small power plant exemption project at the same site. Check against the tracker. [CEC page](https://www.energy.ca.gov/powerplant/simple-cycle/el-centro-generating-station-unit-3)
- Magnolia Power Project, Burbank. CEC docket 01-AFC-06C. A 2025-11-17 amendment adds up to 54 MW in hot weather to the 323 MW plant. A 2026-04-08 amendment covers stormwater use. A search summary also mentions $49 million of state funding for upgrades adding 50 MW. This is an uprate, not a new unit. [CEC page](https://www.energy.ca.gov/powerplant/combined-cycle/magnolia-power-project)
- Tracy Combined-Cycle Power Plant, San Joaquin County, listed at 145 MW, planned online 2027. Third-party queue listing only. [Cleanview list](https://www.cleanview.co/power-projects/planned/natural-gas-power-plants/california)
- Midway Peaking, Fresno County, 120 MW, planned online 2027. Third-party queue listing only, and the CEC also lists an older Midway Peaking Project. [Cleanview list](https://www.cleanview.co/power-projects/planned/natural-gas-power-plants/california)
- Fresno Cogeneration Expansion Project, Fresno County, 73 MW. Third-party queue listing only, online year shown as 2023 so likely stale. [Cleanview list](https://www.cleanview.co/power-projects/planned/natural-gas-power-plants/california)
- Sunrise Power Improvement, Kern County, 656 MW. Third-party queue listing only, online year shown as 2024 so likely stale. [Cleanview list](https://www.cleanview.co/power-projects/planned/natural-gas-power-plants/california)

Searched and found nothing new: a CPUC order in 2026-02 for 6 GW of procurement was aimed at zero-emitting resources, with no gas peaker named ([CPUC news release](https://cpuc.ca.gov/news-and-updates/all-news/cpuc-advances-clean-and-affordable-electricity-with-new-procurement-decision)). No 2026 gas project was found for Pasadena Glenarm, Burbank Olive, SMUD, Turlock or Modesto irrigation districts, or Kings County. No Imperial County data center gas plant was found.

### 3. Status changes the tracker may have missed

- Alamitos units 3, 4 and 5 (1,141 MW). Once-through cooling compliance date is 2026-12-31 and the owner plans to comply by then. The permit time schedule order expired 2025-12-31, so output may be limited in summer 2026. In the strategic reserve since 2024-01-01 and not called in 2025. No extension past 2026 found. [State Water Board advisory committee report, 2026-03-20](https://www.waterboards.ca.gov/water_issues/programs/ocean/cwa316/saccwis/docs/2026/26saccwisrptf.pdf)
- Huntington Beach unit 2 (227 MW) and Ormond Beach units 1 and 2 (1,491 MW). Same report: compliance date 2026-12-31, owners plan to comply, strategic reserve since 2024-01-01. No extension found, so these may retire at year end. [Same report](https://www.waterboards.ca.gov/water_issues/programs/ocean/cwa316/saccwis/docs/2026/26saccwisrptf.pdf)
- A federal energy agency article dated 2026-02-23 says Alamitos and Huntington Beach (1,368 MW together) are the largest gas retirement scheduled for 2026. It does not name Ormond Beach. [EIA article](https://www.eia.gov/todayinenergy/detail.php?id=67206)
- Harbor unit 5 (75 MW), Haynes units 1 and 2 (460 MW) and unit 8 (264 MW), and Scattergood units 1 and 2 (326 MW). Cooling compliance date 2029-12-31, owner plans to comply by then. No change found. [State Water Board report, 2026-03-20](https://www.waterboards.ca.gov/water_issues/programs/ocean/cwa316/saccwis/docs/2026/26saccwisrptf.pdf)
- Scattergood Units 1 and 2 modernization. The Los Angeles water and power board approved the project and its environmental report in late October 2025 (about 346 MW hydrogen-ready combined cycle, per the state record). The city council denied an appeal on 2026-08-04, and lawsuits were filed in 2026. LADWP says construction runs to about 2029. A contract award was not confirmed. [LADWP project page](https://www.ladwp.com/ladwp/faces/ladwp/aboutus/a-power/a-p-projects/a-p-p-scattergoodmodernization)
- Grayson Power Plant repowering, Glendale. The city timeline targeted construction in the third quarter of 2024. A third-party listing shows four planned gas units totaling 131.4 MW with a November 2026 date. Current construction status not confirmed. [Glendale timeline](https://www.glendaleca.gov/government/departments/glendale-water-and-power/projects/grayson-timeline)
- Greenleaf 1 temporary power generators, Sutter County. Docket 21-TPG-02C, two 30 MW gas turbines, CEC status Decommissioned. The 49.5 MW Greenleaf 1 cogeneration plant was decommissioned earlier. Check whether the tracker has either. [CEC page](https://www.energy.ca.gov/powerplant/simple-cycle/greenleaf-1-temporary-power-generators)
- Valero Benicia refinery cogeneration, about 50 MW (CEC lists a Valero Cogeneration Project). Valero planned to idle the refinery by April 2026, so the cogeneration unit may have stopped. Check the unit status. [Governor statement, 2026-01-06](https://www.gov.ca.gov/2026/01/06/governor-newsoms-statement-on-valeros-benicia-refinery-update/)
- CTV NET Power (Elk Hills). No final investment decision or construction start found. CRC and NET Power signed a memorandum in 2024-12 for up to 1 GW. The first CO2 injection at CTV I in 2026-05 is the storage project, not the power plant. Tracker status of announced still looks right. [CRC first quarter 2026 update](https://www.globenewswire.com/news-release/2026/05/05/3288306/0/en/Carbon-TerraVault-Provides-First-Quarter-2026-Update.html)

Not usable: an RTO Insider item about Calpine reliability-must-run contracts is from 2017, not 2026. Reports that Mandalay (Oxnard) would close are older and were not confirmed.

## The run

1. Stage B (main loop): fresh pull chain and `export_to_dump.py`, `worklist.py`, validation report, `no_tracker.py`, `assigned_comments.py`, `match_ids.py`, `irp_sheet.py --state California` (check the owner aliases for the public utilities and the sheet's California rows), `captive_lng.py --state California`, `location_candidates.py`.
2. Full harvests, one source at a time, checking `df -h` first: `harvest_cec.py --scan-dockets --from-year 22`, `harvest_permits.py`, `harvest_local.py`, then `data_center_fleets.py --state California`, `pull_queues.py --state CA`, `check_existing_links.py`, `access_check.py --scope us-ca`, `irp_plans.py`, `dedup_check.py`.
3. Hand reading: the 15 districts with no reader (coverage entries ending `-air`), CAISO's public queue report (`market CAISO`), the LADWP, SMUD and IID queues, and the cities on other platforms.
4. Sweep with `state-sweep` per plant group. The 36 South Coast plants and 28 San Joaquin plants are the largest groups; split them by district first so a group shares a district record.
5. Assemble, gate (`state_gate.py`), review page, deliverables.

## What done looks like

- Every plant read and cited or answered, every lead settled, every coverage entry searched or walled, and `state_gate.py` clean.
- Every data center fleet at 50 MW summed nameplate staged as an add with its district or Energy Commission record, or answered in `coverage.json` under `data_centers`.
- Every once-through-cooling unit has a dated source for its status.
- `batches/us-ca` closes with CLOSE-OUT CLEAN and COMMENTS CLEAN.

## Stage status

Stage A (this file, `note.md`, `coverage.json`, `queues.json`, `irp_plans.json`, three harvesters and their tests): built 2026-12-08 on the `baird` branch. Not committed. Stages B to F not started. The full harvests have not run.
