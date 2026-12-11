# Nebraska update plan

Nebraska is a full-state update for Amalia Llano's review page, planned 2026-12-10 on the Georgia, West Virginia and North Dakota pattern (`scopes/us-ga/plan.md`, `scopes/us-wv/plan.md`, `scopes/us-nd/plan.md`). Scope tag `us-ne`. Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, board filing, county record and news story. Every script runs from the repo root unless it says `scripts/`. Stage A (sources, harvesters, tests, access proof) was built 2026-12-10. Nothing in Stages B to G has run.

## Decisions

Settled by the run plan (`notes/amalia_states_run_plan_2026-12-09.md`):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`). Add `batches/us-ne/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives.
- Models follow `docs/workflows.md`: harvesters and the per-plant sweep on Sonnet, the scope-wide merge and location hand-backs on Opus.
- Nebraska is all public power. There is no state commission for electric generation. The Nebraska Power Review Board approves new generation, so it stands where a public service commission stands in other plans, and `harvest_psc.py` reads it.

## Baseline: Amalia's edits stand

Amalia Llano marked Nebraska done this cycle. `batches/us-ne/baseline_rows.json` lists the 22 units she edited on 2026-10-27 and 2026-10-28 (the file holds the rule; the units are in the scoped export with Researcher "Amalia Llano"):

- Beatrice power station unit 2 (cancelled, 717 MW).
- Cass County power station CT-1 to CT-5 (CT-1 and CT-2 operating, CT-3 to CT-5 construction, 264 MW each, 2029).
- North Omaha Station units 1 to 5 second timepoint (units 1 to 3 operating gas, units 4 and 5 shelved).
- Princeton Road Station CT1, CT2 and R01-12 (construction, 2029) and CT4, CT5, CT6 (pre-construction, 2032).
- Terry Bundy generating station GT1 and GT2 (pre-construction, 52 MW each, 2029).
- Turtle Creek power station units 1 and 2 (operating, 2025) and unit 3 (construction, 2028).

Those values are the baseline. A card changes one of them only when a verified document disagrees, and the card says so. The other 20 units were last touched in 2021 to 2023 (Sarah Clark, Natalia Fretz, Jenny Martos) except Standing Bear Lake unit 1 (Natalia Fretz, 2026-01-20), so they get a full read.

## What the export shows (2026-12-08 pull)

The scoped export holds 42 unit rows at 15 plants. Statuses: 27 operating, 7 construction, 5 pre-construction, 2 shelved, 1 cancelled. In development: 12 units, 2,921 MW on the sheet.

| Plant | Owner | County | Units and status |
|---|---|---|---|
| Beatrice power station (L100000402113) | NPPD | Gage | unit 1 operating 247 MW (2005), unit 2 cancelled 717 MW |
| C W Burdick power station | Grand Island | Hall | GT2, GT3 operating 63 MW each |
| Canaday power station | NPPD | Gosper | unit 1 operating 109 MW |
| Cass County power station (L100000402172) | OPPD | Cass | CT-1, CT-2 operating 173 MW; CT-3 to CT-5 construction 264 MW, 2029 |
| Hallam power station | NPPD | Lancaster | unit 1 operating 57 MW |
| Hebron power station | NPPD | Thayer | unit 1 operating oil 56.7 MW |
| Jones Street Station | OPPD | Douglas | units 1, 2 operating heavy fuel oil 65 MW each |
| McCook power station | NPPD | Red Willow | unit 1 operating oil 56.7 MW |
| North Omaha Station (L100000104041) | OPPD | Douglas | units 1 to 3 operating gas (2016), units 4 and 5 shelved gas conversions |
| Princeton Road Station (L100001048166) | NPPD | Lancaster | CT1, CT2, R01-12 construction 2029; CT4 to CT6 pre-construction 2032 |
| Rokeby power station | LES | Lancaster | units 1 to 3 operating |
| Sarpy County power station | OPPD | Sarpy | units 1 to 5 operating |
| Standing Bear Lake Station (L100000408880) | OPPD | Douglas | unit 1 operating 162.9 MW (2025) |
| Terry Bundy generating station | LES | Lancaster | unit 4 and CC1 operating; GT1, GT2 pre-construction 2029 |
| Turtle Creek power station (L100000407374) | OPPD | Sarpy | units 1, 2 operating 264 MW (2025); unit 3 construction 2028 |

Coal side (unfiltered export only, never researched except where a gas or oil unit sits on the site): Nebraska City Station units 1 and 2 (OPPD), Gerald Gentleman Station units 1 and 2 (NPPD), Sheldon Station units 1 and 2 (NPPD, at the Hallam site next to Princeton Road), Platte Generating Station (Grand Island), Whelan Energy Center units 1 and 2 (Hastings and Grand Island, with Heartland Energy), Lon Wright Power Plant unit 8 (Fremont), Columbus ADM power station (Archer-Daniels-Midland, coal with biomass), and the coal timepoint 1 rows of North Omaha units 1 to 5 (units 1 to 3 retired, units 4 and 5 still coal). No Nebraska coal plant has a gas conversion row except North Omaha. Check each coal plant's 2026 board material for a conversion or co-firing plan.

Worklist and validation (`work/worklist_us-ne.csv`, `work/validation_us-nebraska.md`) are produced in Stage A of the run, not now. The validation report will list the undated status steps on every in-development unit.

## State context the sweep needs

- **Public power.** Nebraska is the one state served only by public power. Generation belongs to the Omaha Public Power District (OPPD, eastern Nebraska), the Nebraska Public Power District (NPPD, most of the rest), the Lincoln Electric System (LES, a city utility), the Municipal Energy Agency of Nebraska (MEAN, run by NMPP Energy), Hastings Utilities, Grand Island Utilities, Fremont Department of Utilities and a few small city plants. Their governing boards meet in public and post packets, so the board material is the primary evidence for status, capacity and dates.
- **Grid.** All of Nebraska is in the Southwest Power Pool (SPP). OPPD, NPPD and LES are transmission owners in the SPP queue. The Western Area Power Administration (WAPA) owns transmission in the west and the Nebraska panhandle (two rows in the SPP list).
- **Siting.** The Nebraska Power Review Board approves new generation and transmission for public power (application numbers PRB-4057-G for LES 104 MW in Lancaster County and PRB-4061-G for NPPD 694 MW natural gas and fuel oil in Lancaster County are examples). Its decisions are the state's power plant approval. It also publishes a yearly Load and Capability Report that lists each utility's units, retirements and additions, and a biennial report to the Legislature that counts approved generation applications (five from July 2024 to June 2026). Private fossil generation is allowed by Nebraska law only when it does not connect to the grid, so a data center's own gas plant is behind the meter.
- **Air permits.** The Nebraska Department of Water, Energy and Environment (DWEE, formerly the Department of Environment and Energy) issues air construction and operating permits. Its document store is an OnBase Public Access site at ecmp.nebraska.gov/PublicAccess with an open JSON service. Facility numbers look like "067 00036": the county's three digit federal code (067 is Gage), then a five digit number. Two local programs issue their own permits: the Lincoln-Lancaster County Health Department (Lincoln and Lancaster County) and the Douglas County Health Department (Omaha and Douglas County), so check those for plants in those counties. See Access below.
- **Why the board packets matter.** OPPD, NPPD and LES decide gas builds in their own board rooms. The OPPD "New Generation and Transmission Update" is a monthly committee item that gives unit by unit progress. NPPD's monthly board presentations and the legal notice page carry the Princeton Road and Beatrice items. LES's board page lists agenda items and minutes. NMPP Energy posts its board and power supply committee packets.

## Leads found while probing (the research must settle each)

1. **Princeton Road Station** (NPPD, Hallam, Lancaster County). Groundbreaking was 2026-07-17 for a 694 MW dual-fuel plant (combustion turbines and reciprocating engines), Phase 1 in 2029 and Phase 2 in 2032. NPPD said it would add three more combustion turbines (about 1,411 MW total) after the Power Review Board's September 2026 meeting. The SPP queue shows GEN-2023-224 (478 MW combustion turbine generator) and GEN-2023-225 (217 MW reciprocating engines) at Olive Creek 345 kV, in service 2027, and GEN-2024-017 to GEN-2024-021 (62, 390, 540, 390 and 62 MW) at the same substation for 2030. GEM carries CT1, CT2, R01-12 and CT4 to CT6 (CT3 is missing). Settle the unit list against PRB-4061-G and the later application.
2. **Beatrice.** GEM's Beatrice power station unit 2 is cancelled at 717 MW, but the SPP queue holds GEN-2023-222 (478 MW) and GEN-2023-223 (239 MW) at "New Beatrice Power Station 345 kV" with a signed agreement and a 2027 date, and GEN-2024-018, -019, -022 and -023 (31, 62, 390 and 270 MW) for 2030. NPPD's board material lists natural gas agreements for Beatrice Power Station. This may be a revival, a different project or a queue holdover. Read the NPPD board items and the Power Review Board applications.
3. **OPPD Cass County and Turtle Creek.** OPPD says it is adding three turbines at Cass County and one at Turtle Creek (43 percent complete in August 2026). A Wire article gives about 225 MW per new unit; GEM holds 264 MW. The SPP queue has GEN-2023-077, -078 and -079 (255, 255 and 272.7 MW, Cass County substation 3740, 2027 and 2028) and GEN-2024-211, -212 and -213 (303, 303 and 360 MW gas, 2034), plus surplus requests GEN-2025-SR20, SR24 and SR26 at Omaha, Fort Calhoun and Plattsmouth. Settle the 264 versus 225 MW question and whether the 2034 requests are real projects.
4. **LES Terry Bundy GT1 and GT2.** SPP request ERAS-2025-001 (104 MW combustion turbines at 84th and Bluff, 2029) and PRB-4057-G match GEM's two 52 MW units. Check whether GEN-2012-021 (4.8 MW gas at Terry Bundy, 2013) is a unit GEM lacks. Read the LES board minutes for a resource plan.
5. **North Omaha Station.** Units 4 and 5 are shelved gas conversions at 136 and 217.6 MW and still run on coal. OPPD's 2026 Integrated System Plan (replaces the old integrated resource plan, due end of 2026) assumes a refuel or retirement decision at North Omaha. Read the plan updates and board packets for the coal dates and any conversion.
6. **Standing Bear Lake Station unit 1** (operating 2025, 162.9 MW). Verify the commercial operation date and the fuel (gas and light fuel oil). Natalia's January 2026 edit stands unless a document disagrees.
7. **The 2026 Integrated System Plan of OPPD** and the 2027 integrated resource plan of NMPP Energy (MEAN's modeling names a combustion turbine or a reciprocating engine for a new project, 2026 packets). Read in full.
8. **Hastings and Grand Island.** OPPD resolution 6792 (November 2026) is an inter-local agreement with Hastings and Grand Island utilities. The Whelan Energy Center and Platte Generating Station are coal. The Nebraska Power Review Board 2026 Load and Capability Report has a planning section for each. Read it for new generation, conversions and retirements.
9. **Data centers.** Google proposes a Gage County campus of 1,000 to 3,000 MW powered by a Tenaska combined cycle gas plant (Flatwater Free Press, 2026-03-13); Tallgrass said it has no partnership. A tracker also lists a Tenaska data center in Cass County. Meta (Papillion, Sarpy County), Google Papillion and Google Lincoln (Lancaster County) are the large operating campuses. The DWEE has a Data Center Task Force and Data Center Resources Hub. `data_center_fleets.py --state Nebraska` must read the DWEE air permit documents for backup engine fleets, and every site at 50 MW summed nameplate or more is an add or a coverage answer.
10. **The SPP queue.** 14 Thermal Gas rows, 19 other Thermal rows, 5 with no fuel (116 Nebraska rows in all). Every live gas or oil request is answered in `coverage.json` under `queues` (Stage B, `pull_queues.py --state NE`).
11. **Validation items, IDs, location, captive LNG, IRP tab.** Run in Stage B as for any scope. All Nebraska plants are `exact` location accuracy, so location is a spot check only.

## Access (probed 2026-12-10; every attempt is in `scopes/us-ne/access_attempts.jsonl`)

What worked and how:

- **DWEE air permits (the complete record).** `https://ecmp.nebraska.gov/PublicAccess/` is a Hyland OnBase Public Access app with an open JSON service under `/PublicAccess/api`, no login, no CAPTCHA, plain requests work. `GET /api/CustomQuery` lists 25 queries. Query 340 ("DEQ IIS Facility Program Viewing") takes keyword 115 (DEQ Program, AIR) and a `FromDate` and `ToDate`: `POST /api/CustomQuery/KeywordSearch` with `{"QueryID":340,"Keywords":[{"ID":"115","Value":"AIR"}],"FromDate":"2026-11-01","ToDate":"2026-12-10","QueryLimit":0}` returned 317 documents for five weeks. Each row has the document date, document type (Application, Draft Permit, Issued Permit, Public Notice, Fact Sheet, Review and others), a description (CONSTRUCTION, OPERATING, a general permit name), the facility number and the program ID (the application number). Keyword 114 is the facility number, 116 the program ID. `GET /api/Document/<url-quoted ID>/?ViewerMode=PDF` returns the PDF. A permit names the permit holder, source location and county. The row text never names a plant, so the harvester maps the facility number to a name through EPA ECHO (state air ID `NE00000031` plus the facility number without the space) and by reading one document per candidate.
- **DWEE public notice list.** `https://dwee.nebraska.gov/news-events/public-notices` lists current notices by section (Air Quality, Integrated Waste, Water, NPDES). Each Air Quality row links to a page. This is the notice feed, not the complete record.
- **Nebraska Power Review Board** (`https://powerreview.nebraska.gov/`): open. Pages for agenda, minutes, minutes archive, orders issued by the board, NPRB FERC filings and the yearly Load and Capability Reports. Applications are PDFs named `PRB-<number>-G -- <utility> (<count>) (<MW> ...) Application.pdf` and are linked from the agenda page of the meeting that takes them up.
- **SPP queue:** `https://opsportal.spp.org/Studies/GenerateActiveCSV` opens with a plain GET (1,018 rows on 2026-12-09, 116 in Nebraska). The existing reader in `scripts/pull_queues.py` handles it. Settings are in `scopes/us-ne/queues.json`.
- **OPPD board:** `https://www.oppd.com/about/leadership/board-meeting-agenda-material/`, `board-meeting-schedule-minutes/` and `committee-meeting-agendas/` are open and list every agenda, resolution, committee package and minutes as `/media/<id>/<name>.pdf`.
- **NPPD board:** `https://www.nppd.com/monthly-board-presentations` lists each month's page and files on `docs.nppd.com/FileDownload.aspx?Filename=Board/<year>/<name>.pdf`. `docs.nppd.com` also holds project documents such as `PrincetonRoadStation.pdf`.
- **LES board:** `https://www.les.com/company/board` (the plain request only works through the browser fingerprint step) lists minutes and the board items by month as `/sites/default/files/...` PDFs.
- **NMPP Energy** (MEAN): `https://www.nmppenergy.org/` posts packets and minutes as `/sites/default/files/public-files/<date>MeetingPacket_BOD.pdf`.
- **County and city sites that open:** Sarpy County, Papillion, Fremont and Hastings (CivicPlus Agenda Center, one agenda list per body), Lancaster County, Bellevue, La Vista, Gretna, Gage County.
- **EPA ECHO:** `echodata.epa.gov` air facility service opens and lists 4,609 active Nebraska air facilities with state air IDs.

What did not open directly (each is tried by the ladder at run time and recorded in the access ledger):

- **`deq-iis.ne.gov`** (DWEE's own "Search Active Permitted Facilities", the IIS page): connection timeout on curl and the browser step. It is not needed, because the OnBase store holds the same documents. Wayback has no copy.
- **`dee.ne.gov`** (the old DEE host): redirects to `dwee.nebraska.gov` and the old `NDEQProg.nsf` pages answer 404.
- **Omaha and Lincoln Legistar** (`omaha.legistar.com`, `lincoln.legistar.com`): the plain page answers a stub, the web API answers Access Denied to curl. They open through the real Chrome step. See Human walls.
- **Grand Island** (`grand-island.com`): "Client Challenge" page to curl. The Chrome step is the route.
- **Douglas County, Cass County and Nebraska City**: not reached yet (see Stage status).

## Human walls (expected)

Each becomes a `human_wall` sentence in `coverage.json`. No script signs in with Baird's credentials.

- Lincoln-Lancaster County Health Department and Douglas County Health Department air permit files, if the sites post no permit list: a records request for each, drafted for Baird.
- Any city or county that posts nothing a script can list (Cass County, Nebraska City, Hastings Utilities board packets if they are only on paper): an email to the clerk.
- WAPA's interconnection queue, if it sits behind OASIS sign-in. The SPP list already covers WAPA's Nebraska rows.

## Manual rules the run leans on

The repo CLAUDE.md hard requirements apply in full. Nebraska leans on these:

- **Adds.** One verified source is enough: a Power Review Board application, an SPP queue row, a DWEE air permit, a utility board item. A data center backup fleet at 50 MW summed nameplate is an add with Backup Power yes. Owner goes on every add. Public power owners are the utility itself or a joint action agency; check `entity_lookup.py` for "Omaha Public Power District", "Nebraska Public Power District", "Lincoln Electric System" and "Municipal Energy Agency of Nebraska".
- **Status changes.** Green needs two independent publishers. A Power Review Board order and an OPPD or NPPD board packet count as two.
- **Units.** A combined cycle block is one unit. Capacity is electrical nameplate only. Reciprocating engine blocks (R01-12 at Princeton Road) are one row each for the block as GEM already has them.
- **Status Detail and Notes** are additive, newest on top.
- **Sources.** Wayback copies are citable. gem.wiki is never cited. Cleanview, interconnection.fyi and data center trackers start a search but never carry a value alone.

## Stage status

- Stage A (2026-12-10): `plan.md`, `note.md`, `coverage.json` (28 sources, 27 proven by `access_check.py`, the Omaha and Lincoln Legistar entry carries a `human_wall`), `queues.json`, `irp_plans.json`, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py` and the three offline tests written. The permit and Power Review Board harvesters ran against the live sources; a short local-records run was started. Douglas County, Cass County and Nebraska City sites and the two local air programs still need a person or a Stage B look. A full harvest has not run.
- Stage B to G: not started.
