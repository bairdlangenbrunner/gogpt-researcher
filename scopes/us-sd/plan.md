# South Dakota update plan

South Dakota is a full-state update prepared 2026-12-08 on the Arizona and Arkansas pattern (`scopes/us-az/plan.md`, `scopes/us-ar/plan.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead. Stage A (this file, the harvesters and the scope files) is done. The run itself is Stages B to G below.

## Decisions

None yet. Nothing here waits on Baird. Calls for the main loop to make are listed under Known leads and in the Stage status note.

## What the export shows

Twelve plants, all in the scoped export: Aberdeen (L100000402140; unit 2 operating, unit 3 pre-construction 131.1 MW for 2030), Angus Anson (L100000402135, Xcel, Sioux Falls), Astoria (L100000402392, Otter Tail, Deuel), Bob Glanzer (L100000409280, NorthWestern, Huron), Deer Creek (L100000401738, Basin, Brookings), Groton (L100000401739, Basin, Brown), Lange (L100001047892, Black Hills, 40 MW unit and IC Lange 2 of 100.8 MW in construction for 2026), MRES Toronto (L100001025778, 145.2 MW, pre-construction, 2029), two NorthWestern 2024 resource plan placeholders (L100001047907 and L100001082471, announced), Spirit Mound (L100000408874, Basin, oil) and Watertown Power Plant (L100000409228, MRES, oil, 67.5 MW). Big Stone (456 MW coal) is in the unfiltered export only.

## State context

See `scopes/us-sd/note.md`, inlined into every brief.

## Access, probed 2026-12-08

All 17 sources in `coverage.json` proved by `access_check.py --scope us-sd`. No login anywhere.

- DANR facility registry: an ArcGIS map service at https://sdgis.sd.gov/host/rest/services/Facilities_NR34/MapServer/0/query (2,277 facilities, 2,000 rows a page, JSON). Behind the Regulated Facilities app https://apps.sd.gov/NR34AirQuality/public.aspx. Proven.
- DANR documents: `ExportPDFs.ashx` PDFs of permits, statements of basis and inspections. Proven for most plants. The Lange permits are listed but not served.
- DANR notice feed: https://danr.sd.gov/public/default.aspx embeds a Caspio data page. The reply is a script holding an escaped HTML table. Proven (7 notices on 2026-12-08).
- PUC dockets and ten-year plans: static pages under https://puc.sd.gov/Dockets/Electric/<year>/ and https://puc.sd.gov/commission/commissionaction/10yearplan/. Proven; 41 dockets for 2025 and 36 for 2026.
- EPA ECHO: `get_facilities` answers with Message Working and the rows still page through `get_qid`. Proven; 22 active power facilities.
- Queues: MISO and SPP read by `pull_queues.py --state SD` (68 and 13 rows). Western Area Power Administration has no public file.
- Local records: CivicPlus Agenda Centers (Aberdeen, Brookings County), CivicWeb (Watertown, Pennington County, Word agendas), the Brookings Legistar calendar and index pages (Minnehaha County, Rapid City, Brown County). Legistar's API answers 403 for every South Dakota tenant.

## Human walls

- Western Area Power Administration Upper Great Plains queue: read by hand.
- Lange permit documents: ask the DANR air quality program.
- Sioux Falls, Brown County commission, Deuel, Beadle and Huron, Codington, Clay and Vermillion records: by hand for the leads in each county.

## New tooling (built in Stage A, each with an offline test on saved pages)

1. `scopes/us-sd/harvest_permits.py` with `tests/test_harvest_permits_south_dakota.py`. Writes `facilities.json` and `air_permits.md`.
2. `scopes/us-sd/harvest_psc.py` with `tests/test_harvest_psc_south_dakota.py`. Writes `psc_dockets.json` and `.md`. Takes `--match-only`.
3. `scopes/us-sd/harvest_local.py` with `tests/test_harvest_local_south_dakota.py`. Writes `local_records.json` and `.md`. Takes `--match-only`.
4. `scopes/us-sd/queues.json`, `coverage.json`, `irp_plans.json`, `note.md`.

## Known leads to settle

Each becomes a record or a coverage answer. Leads only; none is cited as is.

- Hub City Energy Park (NorthWestern, near Aberdeen, three turbines, up to 131 MW, 2030): https://northwesternenergy.com/about-us/our-projects/aberdeen-iii-natural-gas-plant and PUC docket https://puc.sd.gov/Dockets/Electric/2026/EL26-031.aspx. Matches Aberdeen unit 3.
- Lange II (Black Hills, Rapid City, about 99 MW of dual-fuel engines): https://www.blackhillsenergy.com/our-company/delivering-energy/lange-ii-generating-station-rapid-city. Check the 100.8 MW in GEM against the permit.
- Toronto, Deuel County (MRES and Western Minnesota Municipal Power Agency, 145 MW dual fuel): PUC dockets https://puc.sd.gov/Dockets/Electric/2024/EL24-021.aspx and https://puc.sd.gov/Dockets/Electric/2025/EL25-028.aspx. The June 2026 motion says other sites are being considered: https://puc.sd.gov/commission/dockets/electric/2025/EL25-028/Motion063026.pdf.
- MISO J3941, 1,144 MW gas at the Astoria 345 kV substation, Deuel County, and J4032 (442 MW gas, withdrawn): queue rows, no plant yet. Likely tied to the Deuel County data center campus.
- Leola Data Center (Montana-Dakota Utilities, large-load docket EL24-027 and new-location docket EL25-032): https://puc.sd.gov/Dockets/Electric/2024/EL24-027.aspx. Settled in 2026. Check for on-site generation in the local and air records.
- Data center rules: the 2026 act SB 135 (separate service terms for a data center of 10 MW or more) https://mylrc.sdlegislature.gov/api/Documents/SessionLaw/306640.pdf?Year=2026, and the commission's large-load page https://puc.sd.gov/pucevents/LargeLoad.aspx. The commission says it does not site data centers, so on-site generation shows in air permits. No state rule requiring on-site generation was found.
- Black Hills blockchain and flexible-load tariffs (EL25-019, January 2026 tariff): https://www.blackhillsenergy.com/sd-blockchain. Black Hills says its Ben French gas generators in Rapid City are planned to be decommissioned in 2027: https://datacenters.blackhillsenergy.com/resources/energy-solutions-data-centers. Settle Ben French against the export (listed in DANR as an air facility, not a GEM plant).
- Aberdeen council ordinance to ban data centers and crypto mining (December 2026 agenda): https://www.aberdeen.sd.us/AgendaCenter.
- Unmatched DANR power facilities to read: Southeastern Electric Cooperative engine sites (Lennox, Alcester, Parkston, Salem, Viborg), West River Electric (Enning, Rapid City, Wall), Otter Tail Lake Preston, NorthWestern Faulkton, Northern States Power Brandon, Wessington Springs Diesel (Heartland), Remuda Energy (Harding County) and the Big Stone Energy Storage Project. See `work/permits/_unmatched.md`.
- Cleanview list of 14 proposed South Dakota gas plants (lead site only): https://www.cleanview.co/power-projects/planned/natural-gas-power-plants/south-dakota.
- Coal-to-gas: no conversion announcement for Big Stone found. Check the Otter Tail 2027 to 2041 plan.

## The run

- Stage B: fresh pull and `scope_filter.py`, then `python scopes/us-sd/harvest_permits.py --unmatched-docs`, `harvest_psc.py --docs 6`, `harvest_local.py`, `check_existing_links.py`, `data_center_fleets.py --state "South Dakota"`, `pull_queues.py --state SD`, `access_check.py --scope us-sd`, `irp_plans.py --state "South Dakota"`.
- Stage C to G: as in `scopes/us-az/plan.md`.

## What done looks like

Every plant and lead has a record or a plain answer, the DANR registry and the three other permit entries each have an answer, every queue request and resource plan is answered, all gates pass, and `--closeout` prints CLOSE-OUT CLEAN.

## Stage status

- Stage A (2026-12-08): done. Tests pass. Open for the main loop: the shared-owner setting for Northern States Power and Great River Energy in `queues.json`, the Deer Creek record missing from the DANR registry, the Lange permit documents and the by-hand bodies above.
