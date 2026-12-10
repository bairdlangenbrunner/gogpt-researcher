# Missouri update plan

Missouri is a full-state update for Amalia Llano's review page, built on the Georgia pattern (`scopes/us-ga/plan.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county record and news story. Scope tag `us-mo`, postal MO. The Kansas side (Kansas City Board of Public Utilities, Evergy Kansas Central, Kansas Power Pool and the Kansas Municipal Energy Agency) is a separate scope, `us-ks`. This plan is written so a cheaper session can run it: it names every file and command.

## Decisions

Settled by the request (2026-12-09 and 2026-12-10):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`). Add `batches/us-mo/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives.
- Models follow `docs/workflows.md`. The harvesters and the per-plant sweep run on Sonnet. The scope-wide agent, the resource plan reading and the location review run on Opus. Gates and merge calls stay in the main loop.
- Amalia marked Missouri done this cycle. Her rows below are the baseline. The run checks them against newer sources and stages only differences, with the reason, rather than rewriting her values.

## What the export already shows (2026-12-10 pull)

The scoped export (country United States, state Missouri) holds 95 unit rows at 42 plants. The unfiltered export holds 131 Missouri rows, including coal plants. Files are in `work/`: `worklist_us-mo.csv`, `validation_us-missouri.md`, `ids_us-missouri.md`, `location_us-mo.md`, `irp_us-missouri.md`, `captive_us-missouri.json`, `comments_us-missouri.md`.

| Status | Rows |
|---|---|
| operating | 58 |
| announced | 11 |
| construction | 10 |
| pre-construction | 9 |
| retired | 7 |

Who touched the rows: Amalia Llano 30 (2026-10-26 and 2026-10-27), Sarah Clark 33 (2021-10), Jenny Martos 20 (2022 and 2023), Natalia Fretz 9 (2023, 2025 and February 2026), three blank.

Coal plants in the unfiltered export only (coal-to-gas conversion candidates and shared sites): Asbury (retired), Chamois (retired), Iatan, Labadie, Montrose (retired), New Madrid, Rush Island (retired), Sibley (retired), Sikeston, Sioux and Thomas Hill.

### Amalia's Q4 2026 rows (the baseline)

Thirty unit rows with Last Updated 2026-10-26 or 2026-10-27 and notes carrying "ALQ42026":

- Amazon Data Services STL100 Data Center (pre-construction, 1,309 MW).
- Ameren 2023 IRP stations 1, 2 and 3 (announced, 600, 600 and 1,200 MW).
- Big Hollow Energy Center units 1 to 4 (construction, 200 MW each).
- Blue Valley Power Plant Phase I (pre-construction, 267 MW) and Phase II (announced, 850 MW).
- Buchanan Bluffs Energy Center units 1 and 2 (pre-construction, 710 MW each; unit 1 is Evergy Kansas Central, so the Kansas scope also reads it).
- Castle Bluff Energy Center units 1 to 4 (construction, 216, 216, 216 and 200 MW).
- City Utilities 2025 IRP station (announced, 357 MW).
- Evergy Metro 2025 IRP stations 3 to 6 and Evergy Missouri West 2025 IRP station 1 (announced, 355 MW each).
- Liberty 2025 IRP station 2 (announced, 240 MW).
- McCartney MGS3 (construction, 146.7 MW).
- Mullin Creek MC1 and MC2 (pre-construction, 443 MW each).
- State Line unit 3 (pre-construction, 250 MW).
- Turney Energy Center unit 1 (construction, 419 MW).
- West Alton Energy Center (pre-construction, 2,100 MW).
- White Cloud Acres (pre-construction, 602.4 MW).

The other developing rows are older: Natalia Fretz's Dogwood, Empire and Lake Road rows from November 2025 and February 2026, and Sarah Clark's 2021 rows.

### Start script results

- **Validation report.** 39 plants checked, 7 with errors, 14 fixes (Blue Valley location source and carbon capture data source; Hawthorn, James River and Twitty owner and location sources; others in `work/validation_us-missouri.md`). Every fix is cleared by an edit in the batch.
- **ID matching.** 14 research tasks, 5 IDs to add, 3 EIP sheet rows, 9 possible new plants and 3 problems (EIP rows with non-Missouri location IDs). The ID to add for White Cloud Acres is EIA 70485 (six 50.2 MW turbines planned 2028). Status conflicts to settle: Castle Bluff (EIA planned 2027 at 216 MW each, EIP and Sierra Club proposed, GEM construction), Big Hollow (EIP proposed, GEM construction), McCartney MGS3 and Turney (EIP proposed, GEM construction), Lake Road unit 4 (EIA operating 1966, GEM 2018).
- **Possible new plants.** Chillicothe (EIA 2122, 90 MW), Columbia (MO) (2123, 58.1 MW), Higginsville (2131, 51.6 MW), MU Combined Heat and Power Plant (50969, 93.7 MW), Columbia Energy Center (55447, 162.8 MW), Unionville (6563, Associated Electric, 53.2 MW), Hannibal Energy Center (69869, 76 MW, 2029), Marshall Energy Center (69890, 122.2 MW, under construction since July 2025) and Sikeston Power Station Replacement (70 MW, Sierra Club list, reference only).
- **Assigned comments.** None open. **Captive LNG.** No Missouri row. **Location.** 10 candidates.
- **US IRPs tab.** Ameren Missouri (2025 IRP update with a change in preferred plan), City Utilities of Springfield (2025 IRP, 357 MW aeroderivative 2039), Evergy Metro and Evergy Missouri West (2025 annual updates), Liberty (2025 triennial) and Sikeston Board of Municipal Utilities (power supply study).

## State context

Read `scopes/us-mo/note.md`. In short: Ameren Missouri is in MISO, every other planner is in SPP, the Public Service Commission's EFIS holds the certificate and plan cases, and the Department of Natural Resources issued and pending air permit lists are the complete permit record.

## Access probed (2026-12-10)

Every source is listed in `scopes/us-mo/coverage.json` (23 entries) and proven by `python3 scripts/access_check.py --scope us-mo` (22 proven, 1 with a person's action). The full attempt ledger is `scopes/us-mo/access_attempts.jsonl`.

- **EFIS** (`efis.psc.mo.gov`). Behind an Incapsula and Cloudflare check. `fetch.py` earns the cookie through real Chrome and plain requests then work: the case search POST, the docket sheet and the public PDFs. Route in `work/fetch_routes.json` should read `chrome_clearance` for this host (see the patch list in the run report).
- **Department of Natural Resources** (`dnr.mo.gov`). Plain GET works. Issued list about 9,000 rows (228 pages), pending about 290 rows, permit PDFs behind iframe `data-src` links.
- **MISO and SPP queues.** `pull_queues.py --state MO` ran with the settings in `scopes/us-mo/queues.json`: MISO 148 Missouri rows, SPP 67; 37 requests need an answer (26 MISO, 11 SPP).
- **ameren.com** needs the clearance cookie (handled). **Evergy, Liberty, City Utilities, Associated Electric, Independence, Columbia, Kansas City BPU, MPUA, Sikeston** all read through the ladder.
- **Legistar API** (Kansas City, Lee's Summit, Jackson County) works only with a browser User-Agent and the right client name. **CivicClerk** (Springfield) works but lists only meetings since 2026-10-26; older Springfield agendas sit on the city site and are read by name in the sweep. Dunklin County posts at dunklincounty.gov, not dunklincountymo.com. **Agenda Center** counties work.

## Human walls

- **mjmeuc.com.** No DNS answer on either spelling, Chrome shows its error page, Wayback and archive.today hold no copy. A person opens it from a browser, or uses the MPUA pages and the permit lists that cover Marshall, Hannibal and Fulton.
- **MPUA 2025 resource plan.** Behind a members sign-in. A person asks MPUA for it.
- **Clinton and Stoddard, Pike, Johnson and Randolph counties and the St. Louis Board of Aldermen.** No agenda archive answered by script. A person asks each clerk for agendas that name a plant or data center. The Clinton County Leader posts commission minutes on Issuu.

## Leads to settle in the run

Projects and plans:

- **Ameren Missouri.** The 2026 plan (case EO-2027-0098, filed 2026-09-28) replaces the 2023 and 2025 placeholders. A press report says it adds about 10.6 GW of gas through 2045, 1,900 MW of simple-cycle gas by 2029. A new fuel cell certificate request (notice 2026-10-14) and EA-2027-0163 (renewables and storage certificate, 2026-12-03) are filed.
- **Evergy.** Joint application EO-2025-0154. Buchanan Bluffs unit 2 (710 MW combined cycle, Buchanan County) is in a certificate filing and serves large load growth.
- **Liberty.** 2025 triennial (EO-2024-0280) names 240 MW gas turbines in 2029 and 2036 and engines 2041 to 2044.
- **Associated Electric.** Turney (Clinton County) is under construction; AECI also plans an Oklahoma plant.
- **Municipal.** Marshall Energy Center (Saline County, 122.2 MW, groundbreaking July 2025), Hannibal and Fulton peakers (about 79 MW in phase one, Fulton groundbreaking 2026-06-10), MJMEUC Laddonia, Fulton Peaking Plant (permit pending 2026-05-029).

Data center sites (from permits and news):

- **New Florence, Montgomery County.** Amazon (2026-03-051, GEM has STL100) and Project Spade (pending 2026-07-034, site 139-0056).
- **Kansas City area.** Google Project Mica in the Northland (Clay County, about 500 to 710 MW of load, Evergy large load tariff), Google Kansas City East, Meta Kansas City North, Airworld and Blitz (Platte County, site 165-0051) and the Nebius plan for the retired Blue Valley site in Independence.
- **Other.** Warrenton (219-0056), TierPoint St. Louis (510-3049), Walmart North in Pineville (119-0030), a Lee's Summit data center (095-0078) and the Jefferson County "Data Center Information Updates" page.

Open DNR items: White Cloud Generating (pending 2026-06-032, twelve turbines), Mullin Creek draft permit comment period (ended 2026-12-09), Turney (052025-007), Big Hollow (site 099-0180).

## The run (Stages B to D)

1. Re-pull and filter (`pull.py`, `scope_filter.py`). Compare the newest Last Updated dates against the list above; if anyone edited Missouri since 2026-10-27, treat those rows as the baseline.
2. Harvests (from `scripts/`): `python3 ../scopes/us-mo/harvest_permits.py` (about 20 minutes with documents), `python3 ../scopes/us-mo/harvest_psc.py` (about 10 to 20 minutes), `python3 ../scopes/us-mo/harvest_local.py` (about 30 to 60 minutes), `python3 pull_queues.py --state MO`, `python3 irp_plans.py --state Missouri`, `data_center_fleets.py --state Missouri`, `captive_lng.py --state Missouri`, `check_existing_links.py`, `dedup_check.py` once adds exist.
3. `build_state_brief.py` with `--validation --ids --irp --captive --location --existing-links --data-centers`, then `build_sweep_args.py`.
4. Per-plant sweep, scope-wide agent, assemble, gate (`state_gate.py`), review package and page, as for Georgia.
5. Close out with `--closeout` and the roster row.

## Stage status

Stage A (access, harvesters, coverage, plan) built 2026-12-10. Not run: the full harvests, the sweep, staging and the page.
