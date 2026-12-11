# Georgia update plan

Georgia (the US state, never the country) is a full-state update for Amalia Llano's review page, planned 2026-11-24 on the Wisconsin, New Mexico and Kentucky pattern (`scopes/us-wi/plan.md`, `scopes/us-nm/plan.md`, `scopes/us-ky/plan.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county record and news story. Scope tag `us-ga`. This plan is written so a cheaper session can run it: it names every file and command, and every script runs from the repo root unless it says `scripts/`. Georgia is the same Southern Company system as Alabama and Mississippi, so reuse `scopes/us-al/note.md`, `scopes/us-ms/note.md`, `scopes/us-ms/pull_queues_mississippi.py` and the CTS-style session scripting in `scopes/us-ms/harvest_psc.py`. This file is the plan only. Nothing in Stage A has been built yet.

## Decisions

Settled by the request (2026-11-24):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`, https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL). Add `batches/us-ga/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives (46 priority-1 rows first, then the planned retirements, then the operating rest).
- Models follow `docs/workflows.md`. The harvesters and the per-plant sweep run on Sonnet. The scope-wide agent, the resource plan reading and the location review run on Opus. Gates and merge calls stay in the main loop.

Is anyone working Georgia? The notes columns say no:

- Researchers on the 158 rows: Natalia Fretz 76, Sarah Clark 65, Jenny Martos 16, one blank.
- The newest Last Updated date is 2026-05-19. Natalia's notes ("NF m/d/yy") cluster on 5/15 to 5/18/26 and 12/14/25. Jenny's initials are "JM".
- No row carries Amalia's "ALQ" tag, and nothing was edited in November. There are no open Assigned Comments threads (one completed thread on the PCA Valdosta Mill owner, 2024).
- So the baseline is Natalia's May 2026 values. Re-pull at run time and compare the latest dates again before Stage C.

Answered by Baird 2026-11-25 (these settle the list below): project calls, including what each Georgia Power plan placeholder becomes and any mill or new-plant adds, are the run's to make and go on the review page as staged suggestions under the usual rules, nothing waits for Baird; shared plans are read as often as the state needs; the order is Virginia, Wyoming, Utah, Arizona, Georgia, then North Carolina.

For Baird to confirm before Stage A:

1. Nobody is working Georgia this cycle, and Amalia has not started it (the notes columns say so).
2. The 22 "Georgia Power IRP CC/CT power station N" placeholder plants. Default this plan takes: resolve each to a real project when the PSC filings, the Georgia Power certification and the queue name one, as a rename plus owner, location and status edit. Where a placeholder matches no real project, keep it as a placeholder and answer it in a question. Past practice was to keep them as placeholders, and no ruling exists.
3. The missing numbers. CC 3, 6, 7 and 8 and CT 1, 2 and 3 are not in the scoped export. The IRP tab says CT1 to CT3 were treated as shelved and three combined cycle plants (2030 to 2032) were excluded, possibly Bowen 7 and 8, Wansley 10 and 11, and McIntosh 12. Default: do not add them back. The run says what the 2025 plan lists for each and answers them in `coverage.json` under `irp_plans`.
4. Grouping of the 64 plants for the sweep (see The run, Stage C). Default: group as proposed there.
5. The gas co-fired mill and bioenergy units in the unfiltered export (Albany Green, Augusta Mill, Brunswick Mill, Dublin Biomass, Flint River, Jesup, PCA Valdosta, Port Wentworth, Riceboro, Riverwood Macon, Rome Linerboard and others) are treated as out of GOGPT scope unless a unit's primary fuel is gas. Default: read them only to find gas units.
6. The two EIA plants GEM lacks, Savannah River Mill (EIA 10361, Georgia-Pacific, 140.4 MW, units of 25.2 MW) and Walton Bainbridge Power Facility (EIA 56015, Decatur County, 80 MW petroleum liquids). Default: check fuel and status in the EIA file and the EPD permits, and stage an add only if gas or oil is verified and the plant is at or above the threshold.

## What the export already shows (2026-11-24 pull)

The scoped export (filter Country/Area "United States", state Georgia) holds 158 unit rows at 64 plants. The unfiltered export holds 225 Georgia rows. Files are in `work/`: `worklist_us-ga.csv`, `validation_us-georgia.md`, `ids_us-georgia.md`, `location_us-ga.md`.

| Status | Rows |
|---|---|
| operating | 108 |
| announced | 22 |
| pre-construction | 13 |
| construction | 11 |
| cancelled - inferred 4 y | 3 |
| retired | 1 |

The roster row counts 46 units in development, 23,898.8 MW. The worklist has 46 priority-1 rows, 7 priority-4 rows (planned retirement dates), 101 priority-5 rows and 4 priority-9 rows (W R Clayton 1 to 3 and one more, cancelled inferred).

In-development plants, one by one:

- **22 Georgia Power IRP placeholders** (announced, one unit each, location approximate, IRP box ticked). Combined cycle numbers 1 (630 MW, 2037), 2 (210, 2036), 4 (420, 2034), 5 (1,500, 2039), 9 (210, 2038), 10 (1,200, 2040), 11 (420, 2042), 12 (210, 2043), 13 (420, 2044), 14 (270, 2037), 15 (540, 2038) and 16 (660, 2039). Combustion turbine numbers 4 (300, 2032), 5 (210, 2038), 6 (330, 2041), 7 (630, 2033), 8 (900, 2035), 9 (900, 2039), 10 (600, 2040), 11 (390, 2042), 12 (150, 2043) and 13 (240, 2044). Natalia added them in Q2 2026 from the "Capacity Expansion Plans - 2025 IRP.xlsx" file (PSC document 221233, tab "111-MG0 GPC"), after Sierra Club comments. These are the largest block of the work.
- **DCB Atlanta East Data Center power station**: one backup unit, pre-construction, 291 MW.
- **DCB Atlanta West Data Center power station** (Douglas County): EG01 to EG76 backup, construction, 220 MW. Natalia's note: EPD permit approved January 2026, AIRS 04-13-097-00102, 76 emergency diesels (60 at 3 MW and 16 at 2.5 MW).
- **Enon Grove Generating Station** (Heard County, Tenaska): four units at 425 MW each, pre-construction, 2030, location approximate, EIP ID only.
- **McIntosh Combined Cycle Facility** (Effingham County): units 12 and 13 at 797 MW, pre-construction (12 starts 2030, 13 has no start year). The EPD application was filed November 2025 and groups are challenging the PSC certification. Units G110 and G111 are operating (688 MW, 2005, retire 2050).
- **McIntosh Steam Plant CT1 to CT8**: Natalia's note says DOE approved the project in December 2025, with upgrades planned 2027 to 2028 adding about 268 MW. Settle whether this is an uprate or new units.
- **Microsoft ATL06** (Fulton, GN1 to GN42, construction, 121 MW), **Microsoft FTY01** (Douglas, GN1 to GN63, construction, 181.5 MW) and **Microsoft CCO06** (Fulton, GN1 to GN121, operating, 350.5 MW, location approximate).
- **Plant Bowen CT7 to CT10**: pre-construction, 780.5 MW each (CT7 2029, CT8 2030). Natalia's 7/7/25 note: the 2025 plan gives the coal units three options, retirement by 2032, carbon capture by 2032, or 40 percent gas co-firing by 2030.
- **QTS Fayetteville I** (Fayette): EG001 to EG035 backup, construction, 578.8 MW, start 2032. EPD shows three permits (October 2023, February 2024 and a July 2024 amendment adding 28 generators and two fire pumps).
- **Smarr Combined Cycle Energy Facility** (Oglethorpe, Monroe County): two units at 712.5 MW, construction, 2029. Construction began May 2026. The air permit was issued November 2025.
- **Talbot County Energy**: unit 7, 256 MW, pre-construction, 2029. The air permit was issued January 2026.
- **VoltaGrid Data Center power station** (Newton County): one unit, 90.1 MW, pre-construction, location approximate.
- **Wansley Plant**: units 10 and 11, 765.5 MW, construction, 2029 and 2030. Unit 5A (52.8 MW) is retired. Owners are Georgia Power 53 percent, Dalton 1 percent and others.
- **Yates Steam Generating Plant** (Coweta): units 8, 9 and 10, 482.8 MW each, construction (2026, 2027, 2027), planned retirement 2071 to 2072. Units 6 and 7 second timepoint are operating gas conversions (403.7 MW, 2015, planned retirement 2038).

Other rows:

- Priority 4: McDonough G104 to G106 (922 MW, retire 2057), McIntosh G110 and G111 and Yates 6 and 7.
- Priority 9: W R Clayton Plant (MEAG, Walton County, units 1 to 3 at 180, 180 and 153 MW), cancelled-inferred 4 years.
- Operating plants (priority 5) include Addison, AL Sandersville, Baconton, Chattahoochee, Dahlberg, Doyle, Effingham County, Hartwell, Hawk Road, International Paper Savannah Mill, MPC Generating, McDonough, McIntosh, McManus, Mid-Georgia cogeneration, Robins, Sewell Creek, Smarr energy center, Sowega, Stanton Springs Data Center (Morning Hornet LLC, 319 MW backup), Tenaska Georgia, Thomas A Smith, Walton County, Wansley CC and Unit 9, Washington County and Wilson.
- Eight data center plants already exist: DCB East, DCB West, Microsoft ATL06, CCO06 and FTY01, QTS Fayetteville I, Stanton Springs and VoltaGrid.

Coal side and neighbors (unfiltered export only, never researched except where a gas unit sits on the site): Bowen 1 to 4 (retire 2038), Scherer 1 to 3 and the retired Scherer 4, retired units at McDonough, McIntosh, Wansley, Yates, Hammond, Harllee Branch, Arkwright, Kraft and Mitchell, and the cancelled Ben Hill, Longleaf and Washington plants. Hammond, Branch and Mitchell appear only as retired coal, so there is no conversion row to update.

Validation report (`work/validation_us-georgia.md`): 75 plants checked, 41 with errors, 57 fixes to do by research, none by hand, 68 ignored on coal-only units. Most fixes are "a step in the status history has no date" on every in-development unit. Backup Power has no data source on every data center unit. No-tracker units: none. Captive LNG: Elba Island is on the Excluded list (about 11.2 MW of emergency units). The captive file also lists the eight data center plants.

Location (`work/location_us-ga.md`): 26 plants are weak or missing, namely the 22 placeholders, Enon Grove, CCO06 and VoltaGrid. W R Clayton is exact but cancelled, with an EIA point 0 m away.

## ID join results to read with care

`work/ids_us-georgia.md` (EIA-860M of September 2026, released 2026-10-23) lists 21 research tasks and one ID to type.

- **ID to type**: International Paper Savannah Mill unit 9 second timepoint, Other IDs (unit) should read "EIA: GEN9", not "EIA: 9". The join also reports no EIA generator 9 at plant 50398, and EIA gives an operating year of 1981 against GEM's 2015. Read the EPD permit before changing anything.
- **Baconton CT4 and CT6**: EIA shows them retired in 2023, GEM says operating. Check the EPD permit and Georgia Power's own release.
- **Dahlberg**: Sierra Club lists six terminated units 11 to 16 (74 MW each) that GEM lacks. Reference only. Check Georgia Power's records and EIA retirements for what they were.
- **Smarr unit 2**: EIA shows planned, approvals not initiated, 345 MW, 2029. EIP and Sierra Club say proposed or planned. GEM says construction. Construction began in May 2026 and the air permit was issued in November 2025, so find the document that says it, from Oglethorpe or the PSC.
- **Wansley 10 and 11, Yates 9 and 10**: EIP, Sierra Club and EIA say proposed or planned, GEM says construction. These are stale third-party rows until a Georgia Power or PSC document says otherwise. Say so in the note and never cite them.
- **Yates 6 and 7 second timepoint**: EIA operating year 1974 against GEM 2015, and EIP lists Yates as under construction. This is the conversion year question, not an error.
- **Possible new plants**: Savannah River Mill and Walton Bainbridge (see Decisions item 6).

## State context the sweep needs

- **Grid.** Georgia has no regional market. Southern Company's balancing authority covers Georgia Power's territory, and the transmission owners are Georgia Power, Oglethorpe Power's Georgia Transmission Corporation, MEAG Power and Dalton Utilities (the "ITS"). Nearby plants in Alabama, Mississippi and Florida share the Southern queue, so `scopes/us-al/` and `scopes/us-ms/` apply to the neighbors.
- **Regulator.** The Georgia Public Service Commission (PSC) regulates Georgia Power. Cooperatives, MEAG and municipals are largely outside it, so their plans live in their own board documents. The 2025 resource plan is docket 56002 (Georgia Power's 2025 Integrated Resource Plan, opened 11/13/2024, still open, 228 filings on the day of the probe). The 2025 certification, decertification and demand-side management application is docket 56003 (the roughly 10 GW all-source certification). Docket 55378 is the 2023 resource plan update, not the certification. Confirm every other docket on the PSC FACTS system in Stage A.
- **Resource plan.** Georgia Power's 2025 plan was approved in July 2025. The certification followed, with the 10 GW of mostly gas, battery and purchased power. Oglethorpe, MEAG and the electric membership corporations file their own plans, which the plan list must cover.
- **Air permits.** The Georgia Environmental Protection Division (EPD) Air Protection Branch permits the whole state. Its complete permit record is the Air Permit Search at `air.gaepd.org/Permits` (the old `permitsearch.gaepd.org` redirects there). Facility IDs look like 097-00102 (county code, then number) and the AIRS number is 04-13-097-00102. Draft permits go to public notice on the Air Protection Branch notice page (find the current address in Stage A, the two guessed paths were 404).
- **Utilities and owners to read.**
  - Georgia Power (Southern Company): Bowen, Wansley, Yates, McIntosh, McDonough, Scherer, Hammond and Branch retirements, and every placeholder.
  - Southern Power: Wansley CC, Dahlberg and other merchant plants.
  - Oglethorpe Power: Smarr, Talbot County Energy, Thomas A Smith, Hawk Road, Chattahoochee, Doyle, Wansley shares and Effingham County.
  - MEAG Power: Wansley Unit 9, W R Clayton and Sewell Creek.
  - Dalton Utilities and the other cities.
  - The electric membership cooperatives, through Oglethorpe and Georgia Transmission.
  - Tenaska (Enon Grove and Tenaska Georgia), Georgia-Pacific, International Paper and other mills.
- **Data centers.** Metro Atlanta is one of the largest data center markets in the country. Already in GEM: DCB East and West, Microsoft ATL06, CCO06 and FTY01, QTS Fayetteville I, Stanton Springs and VoltaGrid. The EPD facility list also shows Amazon Data Services (ATL057, ATL068, ATL078), Google (097-00061, 097-00073), Microsoft and others. `data_center_fleets.py --state Georgia` must read them all and every site at 50 MW summed nameplate or more is an add or a coverage answer.
- **Southern's large load.** Southern said about 17 GW of contracted large load across Alabama, Georgia and Mississippi by mid-2026. That drives the placeholders and the new gas.

## Stage status

Stage A finished 2026-12-10 (the tests and the access proof were run; the access proof is in `batches/us-ga/access_proof.json`). Built: `ga_lib.py`, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `pull_queues_georgia.py`, `sos_lookup.py`, `queues.json`, `irp_plans.json`, `coverage.json` (21 sources, 19 proven, 2 behind a person) and four offline test files with saved samples in `tests/fixtures/harvest_ga/`. Not yet run in full: the three harvesters (see "What a full run fetches" below). The one rule the Stage A probe changed: docket 56003 is the demand-side management application, and the roughly 10 GW certification is in dockets 56298 and 56310 (order filed 2025-12-30).

## Access, probed 2026-11-24 and again 2026-12-10

What worked, and how. Every attempt is in `scopes/us-ga/access_attempts.jsonl`.

- **EPD air permits (`air.gaepd.org`)**: open, no sign-in, no CAPTCHA, plain curl works. The search is a GET: `/Permits/Search?Name=<partial name>&Permit=<number>&DateFrom=&DateTo=&p=<page>`, 25 rows a page with a "Total: N" line. The `Permit` box matches the permit number as text, and a permit number starts with the SIC code, so `Permit=4911` lists power plants and `Permit=7374` lists data centers. Searching by facility ID does not work, so search by name. The first three digits of a facility ID are the federal county code (odd numbers, 041 and 203 skipped). `/Permits/View/OP-<id>` is the permit PDF and `/Permits/View/ON-<id>` is the narrative PDF. QTS Fayetteville I (113-00073) is the proof: the 10/17/2024 amendment adds 28 diesel emergency generators and a fire pump.
- **EPD public notices**: `https://epd.georgia.gov/permitting-public-advisories-and-public-notices` lists only the newest few. Every weekly notice is a PDF at `https://epd.georgia.gov/document/document/pa<MMYY>-<n>[a|b]/download`. The host answers 429 when asked quickly, so the harvester walks slowly and waits.
- **PSC FACTS (`psc.ga.gov`)**: plain curl works. The docket page has title, industry, date and status. The filing list is JSON at `/search/service-facts-docket/?docketId=<n>&sortDirection=DESC&sortColumn=Filed&searchText=&pageSize=500&pageNumber=1` (without `sortColumn` and `pageNumber` the body is empty, and `searchText` finds nothing). A filing page is `/search/facts-document/?documentId=<id>`, and its attachments are at `services.psc.ga.gov/api/v1/External/Public/Get/Document/DownloadFile/<document>/<attachment>`. Docket numbers run in one series for every industry to about 57200. Seeds: 56002 (2025 plan, 229 filings, workbook 221233), 56298 and 56310 (certification and the all-source request for proposals), 56003 (demand-side plan) and 55378 (2023 update).
- **Southern Company queue**: the public page frames a Power BI report. `pull_queues_georgia.py` reuses the Mississippi reader and keeps rows whose location ends in GA (the file has typos such as "Talbot Couty, GA"). Active 268, inactive 1039, completed 83 and surplus 13 rows in all; 834 Georgia entries, 152 gas or oil, 39 needing an answer.
- **Georgia Transmission and TVA queues**: both sit inside the OATI OASIS framed application. No reader (see the walls below).
- **Georgia Power pages**: the integrated resource plan and regulatory filings pages on georgiapower.com return 404. The PSC copy of the plan is used.
- **Oglethorpe, MEAG and Georgia Transmission sites**: `opc.com` (browser agent needed), `meagpower.org` and `gatransmission.com` return 200. Oglethorpe's 2025 annual report names Smarr at 1,425 MW, Talbot unit 7 at 240 MW, a possible 713 MW combined cycle for 2033 and a possible 209 MW turbine for 2031.
- **SEC**: `data.sec.gov/submissions/CIK0000041091.json` works with the declared user agent. Oglethorpe is CIK 788816.
- **Local records**: 13 CivicClerk tenants answer an open JSON call (details in the `harvest_local.py` docstring), and 28 more bodies have an index page the ladder reads. Corrected addresses: `heardcountyga.com`, `monroecoga.org`, `talbotcountyga.org`, `murraycountyga.org`, `jacksoncountygov.com`, `cityofsouthfultonga.gov`.
- **Secretary of State**: the search works. `ecorp.sos.ga.gov/BusinessSearch` needs a Chrome-fingerprint client for its Cloudflare check, and the search is a post (`search.SearchType`, `search.SearchValue`, `search.SearchCriteria`) with no CAPTCHA. `sos_lookup.py` does it; VoltaGrid LLC, control number 26059860, is the test.
- **ECHO**: `echodata.epa.gov/echo/air_rest_services.get_facilities?output=JSON&p_st=GA&p_sic=4911` returns JSON, so it is a second facility list.
- **News**: Georgia Recorder, Utility Dive, Savannah Morning News, the Atlanta Journal-Constitution and the Atlanta Business Chronicle open through the fetch ladder.

## Human walls

Each is a `human_wall` sentence in `coverage.json`. No script signs in with Baird's credentials.

- **Georgia Transmission and TVA queues**: the OASIS application is framed with no public file. Tried: the fetch ladder, a render (certificate error page), guessed document folders (404), Wayback (only templates and business practices, no queue), and interconnection.fyi (lead only). A person opens the queue in a browser and exports it, or asks the owner for the list. The Southern queue covers Georgia Power's own system.
- **EPA RBLC**: the old address gives 404 and the new dashboard (`cdxoarapps.epa.gov/oar-rblc/`) is a script application with no data address found. Baird exports the Georgia table in a browser.
- **Local bodies no script reads**: Clayton County (Sucuri challenge), Warner Robins and Bainbridge (client challenge page), and the bodies with no site found (Palmetto, Kathleen, Camilla, Baconton, Port Wentworth, Pike County, the Douglas and Coweta development authorities). The full list is in the harvest's not-scripted section. An email to the clerk, drafted for Baird.
- Anything behind a Georgia Power customer sign-in.

## What a full run fetches

- `harvest_permits.py`: the facility list and about 94 facilities with power or data center permits since 2023-01-01, the permit and narrative PDFs for each, and the weekly public notices from January 2023 (about 40 notices a year, slowed by the 429 limit). Estimate 60 to 90 minutes.
- `harvest_psc.py`: a scan of dockets 55000 to 58000 (about 3,000 pages, 8 at a time), the key dockets, and up to 150 filings. Estimate 40 to 60 minutes. The 2025 plan zip is 104 MB and `irp_plans.py` cannot read zips, so unzip it into `scopes/us-ga/work/` first.
- `harvest_local.py`: 41 bodies with up to 30 files each. Estimate 30 to 45 minutes.

## Manual rules the run leans on

The repo CLAUDE.md hard requirements apply in full. Georgia leans on these:

- **Adds.** One verified source is enough: a Southern queue row, a docket filing, an EPD application or permit, a county record. A data center backup fleet at 50 MW summed nameplate is an add with Backup Power yes. Owner goes on every add. EPD permits name the facility and generator count but often not the model, so electrical nameplate comes from the narrative's emission calculations or a filing.
- **Placeholders.** A resolved placeholder keeps one plant per real site. Rename it, set owner, county, status and dates, and move the IRP box if needed. Never create a second plant for the same project, and run the duplicate check on each.
- **Status changes.** Green needs two independent publishers. A PSC order and a Georgia Power release count as two. An EPD permit plus a local news story count as two.
- **Conversions.** Yates 6 and 7 are second timepoints with a conversion year.
- **Units.** A combined cycle block is one unit. Capacity is electrical nameplate only.
- **Status Detail and Notes** are additive, newest on top, and Status Detail carries its own links.
- **Dates.** Start year never goes on shelved or cancelled units, and retired year never goes on mothballed ones.
- **Sources.** Wayback copies are citable. gem.wiki is never cited, and the Sierra Club list is reference only. Cleanview, interconnection.fyi and everydatacenter.com start a search but never carry a value alone.

## Guardrails (all exist; nothing to build)

- Run `access_check.py --scope us-ga` before anything else reads the web.
- `state_gate.py` gates: `access-proof`, `statewide-coverage`, `permit-system`, `local-records`, `chase`, `ids_followup`, `dedup`, `queues`, `data-centers`, `irp-plans`, `validation`, `location`, `additive`, `questions`, `watch-case`, `add-basics`, `access`, `unit-names` and `headers`.
- `qc_checks.py --staged` with zero errors.
- `url_verifier.py` on every URL.
- `entity_lookup.py` before every new owner.
- `access_audit.py batches/us-ga --retry` on every give-up.

## New tooling (build in Stage A, each with an offline test on saved sample pages)

Build on `scripts/harvest_lib.py` (`get`, `wayback_url`, `harvest_out`, `docket_cache`, `report_failure`, `tag_batch`). Follow the pattern of the Kentucky, Wisconsin and Mississippi harvesters and their tests (`tests/test_harvest_permits_kentucky.py`, `test_harvest_psc_kentucky.py`, `test_harvest_local_kentucky.py`, `test_harvest_permits_mississippi.py`).

1. **`scopes/us-ga/harvest_permits.py` (EPD Air Permit Search, the permit record system).**
   - Read the embedded facility list once and save it.
   - Search by name for every GEM Georgia plant, every data center name from `data_center_fleets.py`, and every name containing Power, Energy, Generat, Data, Cloud, Compute, QTS, Microsoft, Amazon, Google, Meta, Vantage, Switch, Stack and VoltaGrid. Also search by owner for Georgia Power, Oglethorpe, MEAG and Tenaska.
   - For each hit save the permit list, then download every permit PDF (`OP-`) and narrative (`ON-`) issued since 2023-01-01, and index them: facility ID, AIRS number, permit number, date, engine or turbine counts and sizes pulled from the text.
   - Offline test on a saved QTS search page and two saved PDFs.
2. **`scopes/us-ga/harvest_psc.py` (PSC FACTS dockets).**
   - Read dockets 56002 and 56003 in full through the JSON route: every document, its attachments and its filer, and download the filings that name a plant (certification applications, order, staff testimony, data request responses, the capacity expansion workbook 221233).
   - Scan docket numbers around 55000 to 56200 for titles with Certification, Certificate, Integrated Resource Plan, Large Load, Generating, Plant, Unit, Combustion Turbine, Combined Cycle, Data Center or a utility name, and list matches in `batches/us-ga/harvest/psc_index.json`.
   - Offline test on a saved docket page and a saved JSON page.
3. **`scopes/us-ga/harvest_local.py` (local records).** County and city agendas and packets for Douglas, Fayette, Coweta, Newton, Bartow, Effingham, Heard, Monroe, Talbot, Fulton, Walton, Morgan and Spalding counties, the City of Atlanta, and the Stanton Springs joint development authority, found by name search with a date window. Platforms to detect per site: Municode and CivicPlus AgendaCenter, Legistar, Granicus, BoardDocs and plain PDF lists. Offline test on one saved agenda index per platform found.
4. **`scopes/us-ga/queues.json` and the queue reader.**
   - `pull_queues.py --state GA` reads each market in full. Georgia has no ISO. Reuse `scopes/us-ms/pull_queues_mississippi.py` with a Georgia state test for the Southern Power BI report. Add the Georgia Transmission and Oglethorpe queue once an address is found.
   - Offline test on a saved `querydata` response (the Mississippi test has one).
5. **`scopes/us-ga/coverage.json`.** Every source above with `{id, name, url, what, role}`. `permit_record` for the EPD Air Permit Search, `permit_notices` for the EPD notice page, and `local_records` for the county and city sites. Also the PSC FACTS dockets, the Georgia Power IRP page, Oglethorpe, MEAG, Georgia Transmission, EIA, EPA ECHO, RBLC, SEC, the Secretary of State, the Georgia Recorder, AJC, Utility Dive, Savannah Morning News and the Atlanta Business Chronicle.
6. **`scopes/us-ga/irp_plans.json`.** Every utility's newest plan: Georgia Power 2025 (docket 56002, the full workbook 221233, every alternative portfolio), the 2025 certification (docket 56003), Oglethorpe's plan, MEAG's, Dalton's, and the electric membership cooperatives through Oglethorpe and Georgia Transmission. Run `irp_plans.py --state Georgia`.
7. **`fetch.py` host rules.** Add `psc.ga.gov` and `air.gaepd.org` to `work/fetch_routes.json` if the ladder does not remember them.

## Known leads the run must settle (each becomes a record or a coverage answer)

1. **The 22 placeholders.** Match each against docket 56003's approved or requested units, the 2025 plan's named sites (Bowen, Wansley, McIntosh, Yates, McDonough, Scherer, Hammond and Branch sites and new sites), the Southern queue and EPD applications. Resolve to a real plant or keep and answer.
2. **The 2025 certification (docket 56003).** Read the order and the application for every unit named: gas, battery, purchased power and the roughly 10 GW. Settle which are new GEM units and which are existing plants.
3. **EPD fleets and permits.** Every data center, mill and merchant gas permit since 2023 in the EPD list. DCB East's status and Georgia Power's own data center sites. The Amazon, Google, Meta and QTS campuses.
4. **Oglethorpe.** Smarr unit 2, Talbot County Energy, and any other Oglethorpe build or purchase in its plan. Wansley and Talbot shares.
5. **McIntosh** units 12 and 13 (EPD application, certification challenge) and McIntosh Steam Plant CT1 to CT8 (DOE order, 2027 to 2028 uprate).
6. **Bowen** CT7 to CT10 and the three options for the coal units, as they stand in the 2025 order.
7. **Yates, Wansley, Smarr** construction starts, with two independent publishers for each status.
8. **The EIA mismatches** listed above, and the two EIA plants GEM lacks.
9. **W R Clayton** (cancelled inferred): look for any revival.
10. **Validation items**: 57 fixes, each cleared by an edit (an undated status step becomes a Status Detail edit with a milestone).
11. **Location**: 26 plants, climbing the ladder in `docs/reference/location.md`. EPD permits carry street addresses and AIRS numbers, so many placeholders should move once a project is named.
12. **The statewide checks**: `ids_followup` (every EIA plant missing from GEM answered), the IRP tab matches for Georgia Power, and the one ID to type.
13. **Data centers beyond the eight**, including Stanton Springs expansions and any generator fleet at a Georgia Power customer site that no permit shows yet.

## The run

A. **Start and build.**
   - From `scripts/`: fresh pull, `pull_gem_db.py --map-only`, `scope_filter.py`, `export_to_dump.py`.
   - Re-check the notes columns for any new activity and record it in this plan.
   - Rerun `worklist.py --state Georgia`, `validation_report.py --state Georgia`, `assigned_comments.py`, `no_tracker.py`, `eia860m.py`, `match_ids.py --state Georgia`, `irp_sheet.py --state Georgia`, `captive_lng.py --state Georgia` and `location_candidates.py`.
   - Write `coverage.json`, `queues.json`, `irp_plans.json` and `batches/us-ga/extra_tasks.json` (the leads above, the ID false alarms with the answer to give, and the PCA Valdosta Mill note).
   - Settle the open probe items: the EPD notice page address, the Georgia Transmission and Oglethorpe queue, the RBLC address, the Secretary of State search and the Heard, Monroe and Talbot county sites.
   - Build the three harvesters with tests.
   - Run `access_check.py --scope us-ga` and fix or wall every unproven entry.
B. **Harvest.**
   - `scopes/us-ga/harvest_permits.py`, `harvest_psc.py` and `harvest_local.py`.
   - `pull_queues.py --state GA`, then `data_center_fleets.py --state Georgia`.
   - `irp_plans.py --state Georgia`.
   - `check_existing_links.py --state Georgia --batch batches/us-ga`.
   - `access_audit.py batches/us-ga --retry`.
C. **Briefs and sweep.**
   - `build_state_brief.py --state Georgia --mode update --scope all --batch batches/us-ga --worklist work/worklist_us-ga.csv --extra-tasks batches/us-ga/extra_tasks.json --validation work/validation_us-georgia.json --ids work/ids_us-georgia.json --irp work/irp_us-georgia.json --captive work/captive_us-georgia.json --location work/location_us-ga.json --existing-links batches/us-ga/existing_links.json --harvest batches/us-ga/harvest --data-centers`.
   - `build_sweep_args.py --batch batches/us-ga`.
   - **Grouping.** 64 plants is large, so group in the sweep file:
     - one group for the 22 IRP placeholders (an Opus agent, because it reads the 2025 plan and certification in full and resolves them against each other, then hands back one record per placeholder);
     - one group for the eight data center plants plus the new data center sites;
     - one plant each for Bowen, McIntosh (both plants), Wansley, Yates, Smarr, Talbot, Enon Grove and W R Clayton;
     - operating plants in groups of about four by owner (Georgia Power, Oglethorpe, MEAG, Southern Power, mills and merchants).
   - The `state-sweep` workflow: Sonnet per plant or group, and Opus for the placeholder group and the scope-wide agent. The scope-wide agent reads `briefs/_irp.md`, every plan in `irp_plans.json`, the queue answers, the data center list, the local records index, the PSC docket index and every statewide `coverage.json` entry, recording `read` and `date` for each.
D. **Location.** Run the 26 weak or missing plants through `docs/reference/location.md`, then `build_sweep_args.py --location-review` for the short Opus pass.
E. **Assemble and gate.**
   - `assemble_state.py --batch batches/us-ga` and `dedup_check.py --batch batches/us-ga`.
   - `state_gate.py --batch batches/us-ga --validation work/validation_us-georgia.json --entity-check --strict-questions --strict-proof`.
   - `qc_checks.py --staged` with zero errors.
   - `entity_lookup.py` for Georgia Power, Southern Power, Oglethorpe's project companies, Tenaska, data center site LLCs and every new owner.
F. **Deliverables and page.**
   - `build_review_package.py --staging-dir batches/us-ga/staging --scope us-ga --mode update --irp` with a fresh stamp.
   - Add `batches/us-ga/staging` to the `amalia` page dirs, then `review_app/build_all.py --only amalia`.
   - Publish to https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL from the work profile, then `build_all.py --mark-published amalia`.
G. **Drafts for a person.**
   - The ID to type (International Paper Savannah Mill unit 9, "EIA: GEN9") and any codes for new plants.
   - The IRP boxes to tick and the US IRPs tab rows and Notes lines for each utility beyond Georgia Power.
   - Clerk emails for any county with nothing posted, the RBLC export and any LLC lookups.
   - The close-out checks before the roster row moves: `validation_report.py --closeout` prints CLOSE-OUT CLEAN and `assigned_comments.py --closeout` prints COMMENTS CLEAN.

## What done looks like

- Every one of the 158 rows has a record or a re-verification, and every in-development unit has a dated status step and a Latest Activity.
- Every placeholder is resolved or answered, and every lead above is a record or a coverage answer.
- Every `coverage.json` entry carries `read` and `date` or a human wall.
- Every queue request, missing EIA plant, data center site, resource plan and dedup hit is answered.
- The gates pass with `--strict-proof`, and `qc_checks.py --staged` is clean.
- The deliverable pair is built with a fresh stamp, and Amalia's page is rebuilt and published with Georgia on it.
