# Texas scope-wide merge, December 11, 2026

The merge read the nine part files in `_state.parts/` (resource plans; two data center parts; permits; two parts on commission and local records; two ERCOT queue parts; the SPP, El Paso Electric and federal generator file part) and their link logs, the plant checks of every plant a part touched, the scope, data center, plan and harvest briefs, the Texas source list, the Texas note and the queue harvest. It wrote `_state.json` and `../coverage.json`, then ran the assembler, the duplicate check and the gate. The script that built both files is kept outside the repo; every call is listed here.

The ERCOT queue file is `20261201_GIS_Report_November2026.xlsx`. One queue part calls it the December 1 report and the other the November report. They are the same file.

## Counts

- New plants: 60
- New units at plants GEM has: 6 from the parts, plus 2 that plant checks proposed (8 in the assembled batch)
- Questions: 14 in `_state.json`. The assembler folded 1 (Javelina) into the plant check's own question on the same plant.
- Watch items: 44 in `_state.json` (50 in the assembled batch with the plant checks' 6)
- New owner entities: 36 in `_state.json` (93 entity records in the assembled batch with the plant checks' 57)

## New plants: 60, by where they were found

Each add was decided on the add rule: one verified public source names a gas or oil generating project, places it in Texas, and gives a capacity of 50 MW or more, or no capacity. Engine and aeroderivative sets are summed; frame turbines, boilers and steam turbines count one by one (Indiana precedent).

### ERCOT interconnection queue: 38

All are announced unless a signed agreement is shown. The owner is the applicant in the Interconnecting Entity column at 100 percent. Each request number is a line `ERCOT IRN: <number>` in Notes.

Hydra-Gen Central, Electric E Midland, August Partners Reeves, Lone Star Industrial Park, Infrakey Waco Data Park, Trailblazer Infrastructure Nolan, CleanAI Three Canes, BPX Neptune, Cielo Vista, Bair Energy Brazos Energy Security, RWE Blue Kite, Kalnin Ventures TempleCloud, Anawa La Gas, Wickson Creek, Palomino Alpha (from the first part); Milam Station, Pampa Natural Gas, Victory Ellis, Valentine Energy Center, Gravitas Permian, Giant Arc, Black Mountain Freestone Energy Center, Black Mountain Rattler, Black Mountain Great Rock, Black Mountain Briscoe, Big Watt Austin, Bobcat, Caldwell County Energy Center, Willow Oak, Prairie Ridge, Indigo Quill, Ironwood Energy Center, Mule Deer Run, Bullock Gas, Liberty Thermal Energy Center, Schneider (pre-construction, LCRA), Thunder Bird (from the second part); Riviera Gas (made by the merge from a unit the second part proposed).

### SPP and El Paso Electric queues: 6

Harrison County SPP GEN-2024-377, GEN-2024-343 and GEN-2023-059; El Paso County EPE PC3000G, Ot516G and PC1033G. All announced, owner blank because no queue row or search names a company.

### Data centers: 11

Vantage Omicron Drive and Vantage Rogers Road, Microsoft SAT 8990, CyrusOne SAT14, CyrusOne DFW3, Stream SAT03, Cipher Barber Lake, Midas Compute Big Spring (from the two data center parts); SpaceX Starbase (federal part, air permit 185303); Caprock Ranch Energy Facility (Enchanted Rock, from both the data center and federal parts); Vistra Bryant Ranch (records part).

### LNG terminals, a power barge, a utility plan and an operating plant: 5

Port Arthur LNG terminal power station and ST LNG FLNG terminal power station (federal part); Karpower Valley Moored Power Plant (federal part, Port of Brownsville); Austin Energy new peaker power station (plans part); Frontera Energy Center (permits and federal parts, EIA plant 55098).

## New units at plants GEM has: 6

From the second ERCOT part, read from ERCOT's own report: Sim Gideon CC4 and RICE1; Lost Pines Power Park CC2, RICE1 and RICE2; Longleaf unit 2. The plant checks add two more: CT4 at plant L100000401943 and unit 9 at Mountain Creek.

## Calls

1. **Pin Oak Creek: not added.** GEM has it as Freestone energy center units 5 and 6 (other name Pin Oak Creek Energy Center, 222 MW each, operating 2026). A question asks to raise them to ERCOT's 229.5 MW each and to add 26INR0049 and 26INR0109 to Notes. The resource plan answer points to plant L100000401560.
2. **Tolk 5: a question, not a unit.** The plans part made a fifth unit; the federal part matched request ERAS-2025-016 to the existing five-turbine GT row of Tolk Station (L100000104215). A question asks which reading is right. It sits beside the plant check's question on 1,325 MW against Siemens' 928 MW.
3. **Caprock Ranch: one plant.** Both the data center part and the federal part added it. The federal record was kept for its map point; the data center part's verifications, captive power and Backup Power no were joined to it.
4. **Frontera: added as one combined cycle block of 529 MW.** EIA lists all three generators as natural gas fired combined cycle under one unit code. Owner Frontera Generation, the existing entity; the EIA owner link was added.
5. **Union Carbide Seadrift, JCO Oxides Olefins, NAFTA Region Olefins, Ascend and ExxonMobil Baytown Refinery: not added.** Each machine is a separate combustion or steam turbine under 50 MW (largest 45.7 MW at Baytown). None is a combined cycle block. Recorded under `ids_followup` as below threshold.
6. **Valero Corpus Christi West: out of scope.** Its steam turbines burn petroleum coke.
7. **Power Lane: no new units.** The older engines sum to 25.2 MW and the steam turbines are 18.8, 25 and 43.2 MW. The proposed units were dropped and EIA plant 4195 answered as below threshold.
8. **SpaceX Starbase: an add.** GEM's SpaceX power station (L100000407369), cancelled in 2022, is an older plan; the 2026 air permit is a new project.
9. **Vantage TX11 is Omicron Drive, Stream SATB is SAT03.** Same sites under registry and permit report names.
10. **Riviera Gas: a new plant.** The ERCOT part proposed request 29INR0206 as unit CC3 of Panda Temple and asked the merge to check. It taps the Temple Switch to Tower Switch line at a new point, shared with Kalnin's TempleCloud request, and has its own name, so it is a new plant in Bell County, owner BKV-BPP Power LLC. The map link was verified.
11. **Jalisco: folded into Javelina.** HEP Power Generation is taken to be Howard Energy Partners: same Javelina 138 kV point, HEP is Howard's own short name, same design. Requests 27INR0337 and 28INR0121 are answered as updates to Javelina Power Plant (L100001043028), and a question folded into the plant check's question on splitting the unit.
12. **Lone Star Industrial Park: an add.** GEM's Lone Star Data Center Power Plant is Pace's 100 MW project in Glasscock County. The Morris County project is another company. The records part's state loan links were moved onto the add and its question dropped.
13. **Palomino Alpha: one plant of five units** (PH1 to PH5, requests 28INR0532, 29INR0363, 30INR0143, 31INR0025, 32INR0007), City Zorn.
14. **Thunder Bird: one plant of two units** (TB1 30INR0110, TB2 28INR0509).
15. **Permian Power (Vast Sands): no new plant.** The federal and records findings were added to the plant check's capacity question on units 1 and 2, with a sentence added to its owner question. EIA plants 3494 and 69689 answer as already in GEM.
16. **Fort Worth Power Core, Hale and Fannin: no new question.** The plant checks already ask whether 29INR0175 and 29INR0191 exist.
17. **Lost Pines: the new units stand.** The plant check's question on whether the expansion exists stays.
18. **GEN-2023-059: an add, internal combustion.** SPP lists it as solar plus reciprocating gas engines. Capacity is blank because the 200 MW is not split.
19. **Bryant Ranch: an add for the gas generation only.** Owner Vistra Corp. Capacity blank because 486 MW is the whole package; technology unknown with the search named; storage struck from the notes.
20. **ST LNG: pre-construction.** The Maritime Administration deepwater port license application is a permit application.
21. **Austin Energy: technology unknown.** The release and the 2035 plan say only high-efficiency gas peakers.
22. **Weak adds kept.** CyrusOne DFW3 (24 generators, rating not found) stays with capacity blank. Microsoft SAT 8990 (62 generators) and Stream SAT03 (175 generators) stay with Fuel blank and a sentence on what was searched, because no source names the fuel. Midas stays because the registry says on-site natural gas generation.
23. **Weak adds moved to watch items.** Mustang Ridge (the registry row gives no fuel; Oil and Gas Watch says 331 MW gas, but its address fails the link checker with HTTP 403 and has no saved copy) and Core Scientific Denton (22 generators, no fuel or rating) are unverified watch items.
24. **Queue adds renamed.** The SPP and El Paso Electric adds were renamed from line or code names to county, market and request, and their owners removed. The old names matched Pirkey and other GEM plants.
25. **MCV I: duplicate check.** It may be GEM's Midlothian Energy Support Facility (MCV I LLC, 28INR0100).
26. **Resource plan items with no site:** El Paso Electric's 2025 request for proposals and its 325 MW turbine of 2032, Entergy Texas's combined cycle request and New Braunfels Utilities' 250 MW request are logged under `irp_plans`, not as watch items (Indiana precedent).
27. **Texas ID rule.** Request and site numbers go in Notes as one line each (`ERCOT IRN: 27INR0575`, `RN112131248`, `permit 182467`), never in Other IDs. "EIA plant code" and "queue" lines were removed from Notes. The Notes link is the document the number came from.
28. **Batteries.** Storage sentences were struck from add notes. "Black Mountain Energy Storage II" stays as the owner name because it is the applicant's legal name; the projects are gas. A plant check's owner question on Dunamis was reworded so the question does not repeat the applicant's storage name.
29. **Cleanview links.** Plant-level evidence links that never passed the link checker (13 Cleanview pages) were removed; the ERCOT report carries each value. Other documents in the old evidence list are named at the end of each note.

## Entities

`entity_lookup.py --pg` ran for every add's owner. Existing entities used: Vantage Data Centers LLC, Microsoft Corp, CyrusOne LLC, Stream Data Centers LP, Austin Energy Corp, Space Exploration Technologies Corp, Vistra Corp, RWE Clean Energy Development LLC, Lower Colorado River Authority, Enchanted Rock LLC, Frontera Generation, BKV-BPP Power LLC and IP Meitner Gas LLC (the Pampa add said IP Meitner Gas; changed). The other 36 owners are new entities, each listed in `_state.json`. Parent notes: Port Arthur LNG LLC (Sempra), Karpower Valley LLC (Karpowership), Tenaska Power Generation LLC (no parent entered; no source ties it to a GEM Tenaska company), BKV Power Ventures Jack LLC (not tied to BKV-BPP Power).

## Leads the parts left open

- **Microsoft SAT15**: the second data center part raised it and no part answered. The merge read the registry row (RN112131248, federal operating permit 4781; link verified) and made an unverified watch item. The generator count could not be found again.
- **Haskell County Ventures**: the registry row is "MAVERICK LODGE", air registration 185726, industry emergency relief services. No generation is named. Not entered.

## Plant check files changed

Backups are outside the repo.

- `L100001043027.json` (Permian Power): federal and records findings added to the capacity question, with links, checks and `merged_from`; a sentence added to the owner question.
- `L100000402059.json` (Sim Gideon): its two lead-site units removed in favor of ERCOT's CC4 and RICE1.
- `L100000401560.json` (Freestone): `not_found` and `notes` moved out of `findings`, where the assembler crashed on them.
- `L100001023569.json`: a Status finding written as a one-item list made a single finding (assembler crash).
- `L100000401943.json`: unit "CT4A and CT4B" renamed CT4; `L100000402103.json`: unit "Mountain Creek Thermal Expansion" renamed 9. Both also keyed their start year link as `Start year Data Source`; it was changed to the export's `Start Year Data Source`.
- `L100001083708.json` (Dunamis): owner question reworded (batteries gate).
- `L100001047045.json` (CloudBurst): the registry link for RN112306667 was run through the link checker (pass) and its check added.

## Coverage (`../coverage.json`)

- `sources`: all 20 ids in the Texas source list. 17 searched, 3 blocked (Central Registry, Records Online, Air Permits Online). Each blocked entry has an `access` note: `fetch.py` got no answer from the live site on December 11 and the Wayback Machine holds only the opening page. The two local agenda entries were joined into one.
- `queues`: 158 answers, every `needs_answer` key plus the `market EPE` answers. 71 add, 50 already in GEM, 21 update, 15 fuel not published, 1 read by hand.
- `ids_followup`: all 13 EIA plants. 6 below threshold, 5 already in GEM, 1 out of scope, 1 add (Frontera).
- `data_centers`: 140 site answers from the two data center parts. 63 already in GEM, 56 nothing found, 11 add, 7 not a data center, 2 below threshold, 1 no generators.
- `irp_plans`: 11 plans (El Paso Electric, SPS, Entergy Texas, SWEPCO, Austin Energy, CPS Energy, ERCOT, SPP, Golden Spread, New Braunfels Utilities, LCRA). LCRA's additions are tied to the Sim Gideon, Lost Pines and Schneider records.
- `dedup`: all 60 adds. The duplicate check found something on 48; each is answered.
- `watch_name`: all 44 watch items.

## Gate, December 11, 2026

Run: `python state_gate.py --batch ../batches/us-tx`. Result: FAILED on headers, access, validation, chase, access-ledger, permit-system, questions and local-records. qc_checks, dedup, queues, irp-plans, data-centers, ids_followup, add-basics, unit-names, orphans, verified, batteries, additive, location and coverage pass.

### Failures from the merge's own records

- **headers (50 of 206)**: every add with a Notes line keys its link as `Notes Data Source`, which is not an export column. The same holds for the 156 Notes updates from the plant checks. This is a conflict between two gates: `orphans` needs a `Notes Data Source` link for a Notes value and `headers` rejects the key. Texas is the first batch to stage Notes. Baird decides which way the tools go.
- **local-records (73 of 75)**: 35 of the merge's watch items (unverified, no generation or under threshold) and 38 data center answers (nothing found, not a data center, no generators) do not name a city or county record. The parts did not open the city and county planning records for these sites, and the merge did not invent that they did. A follow-on pass must open each site's city and county agendas and add what they showed. The other 2 are plant check watch items.

### Failures that belong to later steps

- **access (202)**: give-ups in the plant checks and parts never retried. Run `access_audit.py --retry`.
- **access-ledger (1)**: run `access_ledger.py --scope us-tx`.
- **validation (39)**: validation items not yet answered by an edit, and the report is 1.1 days old. Rerun `validation_report.py --state Texas`.
- **questions (45)**: plant check questions with a finding over three sentences or a recommendation over two. Run the question fields step.
- **chase (51)**: plant check notes flagged for "emergency diesel" and similar wording. The one coverage entry the merge wrote that tripped it (EPA ECHO) was reworded.
- **permit-system (4)**: the `what` of four entries in `scopes/us-tx/coverage.json` (central registry, Air Permits Online, Chapter 313, JETI) needs the harvester name or the "every lead" sentence. That file is outside this batch folder; the merge did not touch it.

### Advisory

lead-only (107; Cleanview status links on queue adds stay yellow), watch-case (34; unverified items whose registry row passed the link checker), milestones (396), notes (76), independence (16), location-notes (12, plant checks; location review still to run), monitor-fields (4).

## December 18 permit pass

Four parts from 2026-12-18 were merged: `tx-wayback-records` (saved copies of commission documents), `tx-newspaper-notices` (Texas Press Association notice search), `tx-other-copies` (the commission's turbine list, EPA's clearinghouse and permit hub, commission agendas, EPA's national air facility file) and `tx-permits-followup` (registry rows and the Environmental Integrity Project notice). Staging still held 63 records from 2026-12-16 that are not in the shards, so the batch was not reassembled in place. The merged records went into the shards and `shards/_state.json`, a copy was assembled under `work_scope/merge-20261218/B/`, and only the new or changed records were carried into staging by record id. All 63 hand records and every older record id are unchanged, apart from the changes listed here. Backups of the earlier staging, shards, state file, coverage, duplicate check and validation report are in `staging/_backup_20261218/`.

### Adds kept (10)

- Microsoft SAT14 data center power station, Bexar County: 86.2 MW of diesel backup engines from a saved copy of the commission's technical review, permit 168779. Owner written as the existing entity Microsoft Corp.
- ProPetro Tarzan power station, Martin County: 14 Solar Taurus 60 turbines, 62.22 MW, permit 184641, from the turbine list. Other Name(s) PROPWR Glass Ranch Power Site; RN112486774 in Notes. New entity Propetro Energy Solutions LLC.
- East Pembrook Mobile Power Station, Reagan County: 4 Solar Titan 130 turbines, 60 MW, permit 180294, owner the existing entity Accelerated Mobile Power LLC, milestone May 2025.
- Frontiergen George West power station, Live Oak County, and Frontiergen Mathis power station, San Patricio County: each 10 LM6000 turbines, 500 MW, permits 185197 and 185198, received August 31, 2026. The other-copies part said Mathis was already in GEM; it is not, so it was added. New entity Frontiergen Texas LLC.
- Starlink Factory Bastrop power station: one record for the SpaceX Bastrop and Starlink Factory Bastrop leads, which are the same permit, 185366. 149.0 MW, four GE LM2500 turbines of 37.16 MW, RN111897583, point from the 858 FM 1209 address.
- Fort Worth Power Core John Day Road, Harmon Road and Lon Stevenson Road power plants, Tarrant County: the "Tarrant County" lead is three single-turbine permits (176759, 177232, 177533) at three addresses with three registry numbers, so three plants, each one Siemens SGT-800 of 62 MW, pre-construction from 2024. A question asks whether any was built.
- Prometheus Hyperscale Kaufman County power station: the only newspaper-part lead whose fuel is stated in a document (a Greenville Chronicle article names Jenbacher J620 natural gas engines). Permits 186106 and 186108, capacity blank, captive data center, Backup Power no.

### Adds dropped or joined

- The other 15 newspaper-part adds rest on a registry row, an electric generating unit standard permit and a tracker, with the fuel inferred from the permit type. They became watch items, unverified, recheck by 2027-03, except Generate Caldwell (possible duplicate of Tract Austin Power Plant) and St Lawrence (possible duplicate of the Pace Lone Star project, Lone Star Data Center Power Plant).
- Atticus Pawnee power station, an earlier add: the saved technical review shows only 33.84 MW of gas engines; the other 248 MW is fuel cells. Moved to the watch list as under threshold.
- Briscoe County Power Plant (permit 185180) was joined into Black Mountain Briscoe power station, same record id. Owner Fort Worth Power Core LLC from the registry, Other Name(s) adds Briscoe County Power Plant, Notes adds RN112518303 and permit 185180, status pre-construction from August 2026, equipment Siemens SGT-800. Capacity stays at ERCOT's 495.32 MW, as GEM did for Somervell County. Both duplicate questions were dropped.

### Updates (32 new records, 17 changed)

- Equipment filled from saved permit copies: Cedar Bayou CC1, Midlothian STK1 to STK6, Hays U1 to U4, Wise County CC1, Rayburn CC1, Elk ELK1 to ELK4, Altura CC1 (with the turbine list), Freestone 5 and 6 (EPA clearinghouse).
- Capacity: Nexus Hubbard unit 2 to 152.8 MW. Saved copies added as sources where they match GEM: SAT-2, Featherwood, Longhorn 1, Carson 1 and 2, Lone Star, Kerrville, Parker, Misae Wilson and Dunamis.
- Status Detail entries, newest on top unless the existing staged entry is newer: Lone Star, Elk ELK4, Jack County Generation 3, Fermi Blocks A to F, Wolf Bone CC1 and CC2, Wolf Hollow III, Motiva Expansion, Legend, Crusoe-Blue. Crusoe-Blue Notes gets RN112531975 and permit 185394.
- VoltaGrid power plant, Omicron Drive: construction now rests on two publishers (the notice of intent and a News 4 San Antonio report of August 12, 2026), so it is high.
- SpaceX Starbase data center add: turbine models from the saved registration letter.
- Kept GEM's figure with no record where the permit gives a nominal or net figure: NRG THW, Greens Bayou, Cedar Bayou, Midlothian, Hays, Wise, Rayburn, Granbury, Pacifico Spunky, Galaxy Helios, LPI Palmer, Kilby. Sandow Lakes is already asked.

### Questions (12 new) and watch items (35 new)

- Questions: Roman and Google permit 185289, Data City, Wolf Hollow III status, Graphic Packaging Waco scope, PowerSecure diesel sites, Fermi Block F model (GE 6B in the issued permit), GW Ranch 5,000 MW, Jack County Generation 3 at 540.6 MW, whether the three Fort Worth turbines were built, Big Watt permits at Taylor and at Caldwell County, and Lone Star's county (Liberty, not San Jacinto; a question because the plant was not in the location step).
- Dropped: the SpaceX permit 185386 question (it is a 31 MW watch item) and the two duplicate questions.
- Watch items: 15 converted adds, the newspaper part's 11, the records part's 4, the follow-up part's 4 ProPetro sites, and Atticus Pawnee. City and county records were opened for every one on 2026-12-18 (`work_scope/merge-20261218/local_records_*.json`); none names generators, fuel or megawatts.

### Coverage

- Four sources added to `scopes/us-tx/coverage.json` and proven: texas-newspaper-notices, epa-rblc, epa-region6-permits, soah-dockets. EPA's air facility file folded into epa-echo; the follow-up part's three ids folded into tceq-records-online, tceq-registry-open-data and tceq-public-notices.
- Data center answers: Microsoft SAT14 add, Prometheus add, the converted sites answered nothing found with the local records sentence, Atticus Pawnee below threshold. Duplicate answers for every add, including RWE Blue Kite against Frontiergen Mathis.

### Gate, December 18, 2026

The validation report was rerun (read-only) because it was 1.1 days old. Result: FAILED on queues only, `harvest/queues.json` from 2026-12-10, which predates this merge. Every other hard gate passes. Advisory: milestones 396, lead-only 108, notes 100 (road names such as Edna Lane read as "lane"), watch-case 26 (registry rows pass the link checker but do not state a fuel), independence 20, location-notes 12.

Deliverables: `gogpt_batch_20261218_1959_ET_us-tx_update_actions.xlsx` and `_evidence.md`.
