# Idaho update plan

Idaho is a follow-on pass for the Q4 cycle, prepared 2026-12-09 on the Arizona, Arkansas and South Dakota pattern (`scopes/us-az/plan.md`, `scopes/us-ar/plan.md`, `scopes/us-sd/plan.md`). Warda Ajaz marked Idaho done for Q4 and edited 11 of the 18 unit rows on 2026-12-04, so her values are the baseline and change only when a verified document disagrees (`notes/warda_states_run_plan_2026-12-08.md`, Wave 4). Everything else gets the full pass: validation items, in-development units, statuses, location and discovery. Scope tag `us-id`. Stage A (this file, the harvesters and the scope files) is done. The run itself is Stages B to G below.

## Decisions

None yet. Nothing here waits on Baird. Calls for the main loop to make are listed under Known leads and in the Stage status note.

## What the export shows

Nine plants, 18 unit rows, all in the scoped export. Idaho Power: Bennett Mountain (L100000402007; unit 1 operating 173 MW, Expansion 169.2 MW in construction for 2026, Warda edited the expansion), Evander Andrews (L100000402008; 179 MW and 91.8 MW operating), Langley Gulch (L100000402009; 319 MW operating), Peregrine Energy Center (L100001083007; 430 MW announced for 2030), South Hills (L100001084612; 122.4 MW of engines, fuel shown as LNG, announced for 2029) and the placeholder plant "Idaho Power 2025 IRP power stations" (L100001064649; units of 150, 650 and 100 MW announced for 2029, approximate location). Avista: Rathdrum (L100000401736; two 83 MW turbines and a 302 MW combined cycle operating, plus CT3, CT4 and CT5 IRP units of 90, 90 and 95 MW for 2030, 2040 and 2042). Others: PNGC Kindle Energy at Rathdrum (L100001083295; 590 MW combined cycle, pre-construction, 2030) and Power County Plant (L100001047789; Utah Associated Municipal Power Systems, 360 MW combined cycle, announced for 2031). The unfiltered export adds only the Lewiston Pulp Mill (gas and biomass, under 100 MW). No Idaho coal plant exists in it.

## State context

See `scopes/us-id/note.md`, inlined into every brief.

## Access, probed 2026-12-09

All 14 sources in `coverage.json` ran through `access_check.py --scope us-id`: 13 proven, 1 behind a person (the PacifiCorp queue). No login anywhere.

- DEQ issued permits: one static table of about 1,770 permits at https://www.deq.idaho.gov/permits/issued-permits-and-water-quality-certifications/ (769 air rows). Proven.
- DEQ LEIA document system: https://www2.deq.idaho.gov/admin/LEIA/ is a script app. Its JSON works with a session cookie and the token from `api/Security/GetSecurityModel` sent as the `RequestVerificationToken` header: `api/Folder/GetChildren?id=<folder>&init=true` lists a folder and `api/document/download/<id>` serves each PDF. Proven; the Bennett Mountain, Langley Gulch, Evander Andrews, QLEVR and Fighting Creek permits were read.
- DEQ notices: WordPress JSON at https://www.deq.idaho.gov/wp-json/wp/v2/posts. Proven. No air permit notice since 2024 turned up on 2026-12-09 for any plant or lead, so the issued table is the record.
- Public Utilities Commission: https://puc.idaho.gov/Case/Index/electric takes `closed`, `pn`, `ps`, `fv` and `fc` (column 1 case number, 3 description). The 234 electric cases of 2024 to 2026 for the three utilities list in one run. Case pages list every document as a lf-puc.idaho.gov address, and `ElectronicFile.aspx?docid=<id>&dbid=0` serves the PDF. Proven.
- EPA ECHO: same service as South Dakota. Proven (10 active power facilities).
- Queues: the Berkeley Lab file through 2025 reads Idaho Power (entity IP, 674 rows), PacifiCorp (126), Avista (24) and Bonneville (35) through `pull_queues.py --state ID` (9 live gas, oil or fuel-not-shown requests to answer on 2026-12-09). Idaho Power's own queue (OASIS) and PacifiCorp's are script shells.
- Resource plans: all nine plan documents of Idaho Power (four), Avista (two) and PacifiCorp (three) read by `irp_plans.py --state Idaho` (147, 184 and 468 gas lines).
- Local records: Power County (CivicPlus Agenda Center), Elmore County (WordPress pages of loose PDFs), Kuna and Mountain Home (CivicPlus pages), Bannock County meetings and Ada County's Syncfusion file browser (the page embeds the whole file tree as JSON and `Home/OpenDocument?papp=<app>&doc=<path>` serves a file). Smoke runs read all of them.

## Human walls

- Idaho Power's OASIS queue and PacifiCorp's OASIS queue: a person lists the gas or oil requests (see `coverage.json` queues-idaho-power and queues-pacificorp).
- Canyon, Kootenai, Bonneville, Bingham and Cassia counties and their cities, Nampa, Rathdrum and Idaho Falls: no script archive (Cloudflare 403, no connection, a TLS name mismatch). The sweep searches them by hand for the leads in each county.

## New tooling (built in Stage A, each with an offline test on saved pages)

1. `scopes/us-id/harvest_permits.py` with `tests/test_harvest_permits_idaho.py`. Reads the issued table, the LEIA folders, the notice posts and ECHO. Writes `work/permits/<plant>.md`, `_unmatched.md`, `_notices.md`, `index.json` and `batches/us-id/harvest/facilities.json`. Reads at most three documents per permit and six unmatched power-like permits by default, so a full run takes a few minutes.
2. `scopes/us-id/harvest_psc.py` with `tests/test_harvest_psc_idaho.py`. Writes `psc_dockets.json` and `.md`. Reads at most six documents per case. Takes `--match-only` and `--only <case numbers>`.
3. `scopes/us-id/harvest_local.py` with `tests/test_harvest_local_idaho.py`. Writes `local_records.json` and `.md`. Reads the newest 40 meetings or files per body by default (Ada County has about 1,700 files since 2024). Takes `--match-only` and `--only <body keys>`.
4. `scopes/us-id/queues.json`, `coverage.json`, `irp_plans.json`, `note.md`.

## Known leads to settle

Each becomes a record or a coverage answer. Leads only; none is cited as is.

- South Hills and Peregrine (Idaho Power certificates, commission case IPC-E-26-04, filed 2026-03-11, comments closed mid-2026, no final order found): https://puc.idaho.gov/Case/Details/7719 and https://idahopower.com/about-us/energy/energy-sources/natural-gas/peregrine-energy-center/. The company page says Peregrine is a simple-cycle plant in service in 2030, Elmore County permits were received in spring 2026 and the DEQ permit to construct was not yet issued. Settle the 430 MW, the technology, the South Hills fuel (GEM says LNG) and the 122.4 MW against the application.
- The placeholder plant "Idaho Power 2025 IRP power stations" (three units, 900 MW): settle each unit against the 2025 plan (IPC-E-25-23, https://puc.idaho.gov/Case/Details/7567, plan at https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Final.pdf) and against IPC-E-26-04. Some may now duplicate Peregrine and South Hills.
- Bennett Mountain expansion: DEQ permit to construct P-2025.0035 issued 2026-06-26 for nine natural gas engines of 18 MW each (https://www2.deq.idaho.gov/admin/LEIA/index.html?view=folder&id=3172). GEM has 169.2 MW. The commission case is IPC-E-25-29 (https://puc.idaho.gov/Case/Index/electric). Settle capacity, status and the 2026 start year.
- Avista Rathdrum: the 2025 plan (AVU-E-24-13, https://puc.idaho.gov/Case/Details/7474) names a 90 MW gas turbine in Idaho and a north Idaho turbine upgrade in 2027 and 2029. Settle CT3, CT4 and CT5 IRP units and the 14 MW upgrade. Rathdrum Power LLC's combined cycle permits are P-2014.0014 and T1-2019.0036 (the Tier I permit shows expiration 2025-02-27, so check for a renewal).
- Power County Plant (UAMPS, 360 MW): nothing in the DEQ permit list. PacifiCorp queue rows T2-040 (400 MW gas, Power County, active, queued 2025-09-10) and C4-030 (withdrawn) are county-only matches; read the UAMPS resource planning and Power County planning records. https://www.uamps.com
- PNGC Kindle Energy at Rathdrum (590 MW, pre-construction): no DEQ permit yet; search Kootenai County and Rathdrum records by hand and the DEQ permit list by name.
- Rhea data center, southern Ada County on Bureau of Land Management land (gas plant up to about 450 MW in the early design, 600 MW of data center load): https://idahonews.com/news/local/new-data-center-proposed-on-federal-land-south-of-boise and https://cleanview.co/data-centers/idaho/arevia-power-rhea-data-center-campus-749 (lead site). Search Ada and Elmore county records and the Bureau's application; add only on a verified source.
- TerraVolt campus near Declo, Cassia County (200 to 240 MW behind-the-meter gas, firm gas supply signed May 2026): https://www.datacenterdynamics.com/en/news/terravolt-inks-natural-gas-supply-deal-for-onsite-power-plant-at-planned-data-center-campus-in-idaho/. Cassia County records are by hand.
- Gemstone campus at Kuna (600 to 800 MW of load): read the Kuna and Ada County records in `local_records.md` for on-site generation.
- QLEVR Data Centers, Boise: DEQ permit to construct P-2026.0025 issued 2026-11-12 for seven emergency diesel engines (750 kW and 2.5 MW class, far under 50 MW). Answer it under `data_centers` as under threshold: https://www2.deq.idaho.gov/admin/LEIA/index.html?view=folder&id=5705.
- Idaho Falls Power peaker (17.5 MW, seven engines, December 2025, permit P-2023.0039): under 50 MW. https://www.powermag.com/idaho-utility-celebrates-125-years-brings-new-peaker-plant-online/
- Other unmatched DEQ air permits to read (see `work/permits/_unmatched.md`): Pico Energy P-2010.0050 (modified 2026-11-09), Rupert Cogeneration Partners P-2008.0141, Southeast Idaho Energy at American Falls, Kootenai Electric Fighting Creek (landfill gas, 3.2 MW), Highlands Energy and Skyline biogas sites, and the Gas Transmission Northwest and Intermountain Gas compressor and LNG sites (compressor drives are never counted).
- North Valmy gas conversion (Idaho Power share, commission case IPC-E-25-03): the plant is in Nevada, so settle it in the Nevada scope and note it here.
- Idaho Power and NV Energy shares in Wyoming and Nevada plants are answered in those scopes.

## The run

- Stage B: fresh pull and `scope_filter.py`, then `python scopes/us-id/harvest_permits.py --unmatched-docs 12`, `harvest_psc.py`, `harvest_local.py`, `check_existing_links.py`, `data_center_fleets.py --state Idaho`, `pull_queues.py --state ID`, `access_check.py --scope us-id`, `irp_plans.py --state Idaho`.
- Stage C to G: as in `scopes/us-az/plan.md`.

## What done looks like

Every plant and lead has a record or a plain answer, the DEQ issued-permit table and the other permit entries each have an answer, every queue request and resource plan is answered, all gates pass, and `--closeout` prints CLOSE-OUT CLEAN.

## Stage status

- Stage A (2026-12-09): done. Tests pass. Open for the main loop: the by-hand queue and county bodies above, the `Grant PUD` row on the US IRPs tab (a Washington district; `irp_plans.py` lists it under `sheet_unlisted`), the shared-file patches in the Stage A report, and the `queues.json` known patterns, which match by county and need the first run's check.
