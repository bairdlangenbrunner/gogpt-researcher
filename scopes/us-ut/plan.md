# Utah update plan

Utah is a full-state update for Amalia Llano's review page, planned 2026-11-24 on the Wisconsin, New Mexico and Kentucky pattern (`scopes/us-wi/plan.md`). It is paired with Wyoming (`scopes/us-wy/plan.md`) because PacifiCorp dominates both states and its resource plan covers both, so the two runs share one reading of that plan. Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county record and news story. Scope tag `us-ut`. This plan is written only: no harvester, coverage file, briefs or staging exist yet. Stage A below builds them.

## Decisions

Settled by the request (Baird 2026-11-24):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`, https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL). Add `batches/us-ut/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives (11 priority-1 rows first, then Gadsby's 2032 retirements, then the operating rest).
- Queues: Utah has no ISO. Read the PacifiCorp OASIS queue and the other utilities' postings, with the Berkeley Lab "Queued Up" file as the fallback, the way Kentucky does (`scopes/us-ky/queues.json`).
- Data center engine fleets and gas plants at the summed 50 MW threshold are adds.
- Models per step follow `docs/workflows.md`. Harvesters and the per-plant sweep run on Sonnet. The scope-wide agent, the resource plan reading and the location review run on Opus. Gates and merge calls stay in the main loop.

Answered by Baird 2026-11-25 (these settle the list below): project calls, including West Valley, Millcreek and Intermountain 3 and 4, are the run's to make and go on the review page as staged suggestions under the usual rules, nothing waits for Baird; PacifiCorp's plan is read in full here and again in the Wyoming run, as often as each state needs; the order is Virginia, Wyoming, Utah, Arizona, Georgia, then North Carolina.

For Baird to confirm:

- **Nobody is working Utah right now.** No row in either state carries an "ALQ42026" note. The in-development rows were last edited by Andrew Mkali (2026-05-11 to 05-19), Natalia Fretz (Eagle Mountain 2026-06-26, Intermountain 2026-01-08) and Dan O'Beirne (Red Butte 2026-08-06). Confirm Amalia has not started, and treat those edits as the baseline.
- **Intermountain 3 and 4.** GEM says 420 MW each, started 2025. EIA says 546.6 MW and the EIP sheet says under construction. The run reads the IPA and DAQ documents and stages the answer. Say if you want it as a question instead.
- **Do Wyoming first or Utah first?** Utah has more new leads (the DAQ register is scripted), Wyoming has more in-development rows. This plan assumes Utah first so the PacifiCorp plan reading is done once and reused.
- **Add the two operating plants GEM lacks** (West Valley Generation Project, EIA 55622, 217 MW; Millcreek Power Generation, EIA 56253, 80 MW) under the low add threshold. Say if you would rather have them as questions.

## What the export already shows (2026-11-24 pull)

23 scoped rows at 14 plants: 12 operating and 11 in development (10,085 MW on the roster row), with Gadsby the only planned retirement.

- **In development:**
  - Creekstone Gigasite Data Center power station, Delta, Millard County: 2,000 MW, pre-construction, 2030 (the EIP sheet says 2027). Owner Creekstone Energy.
  - Stratos Project power station, Hansel Valley, Box Elder County: 3,000 MW, announced, off grid, fed from the Ruby Pipeline. Owner Westgen.
  - Joule Capital units 1 and 2, Millard County near Delta: 900 and 690 MW, pre-construction, behind the meter. DAQ now lists Joule sites 1 to 6.
  - Red Butte Energy Centre units 1 and 2, Cedar City, Iron County: 750 MW each, pre-construction and announced. Owner BrightNight.
  - Mosida Energy power station, Eagle Mountain: 648 MW, pre-construction. Utah County permit CU2025-01, tied to Quicksilver. DAQ issued an approval order 2026-08-31.
  - Fairfield power station, Utah County: 564 MW, announced, location approximate. Owner Enyo Renewable Energy.
  - Eagle Mountain power station, Cedar Valley: 382.8 MW, pre-construction. Eleven TM2500 turbines are counted; six Solar Titan 250 sets are excluded. Owner Will-Power OH.
  - Novva Utah Data Center, West Jordan: 200 MW, construction, 2027. DAQ issued an order 2024-12-19.
  - Millard County Peaking Plant, Fillmore: 200 MW internal combustion, announced, 2029. Owner UAMPS.
- **Operating:** Currant Creek CC1 (649 MW, EIA 566.9), Gadsby units 1 to 6 (retirement 2032; EIA gives 113.6 and 60.4 for units 3 to 6), Lake Side CC1 and CC2 (657 and 728 MW; EIA 591.3 for CC1), Nebo CC1 (140 MW), and Intermountain 3 and 4 (420 MW each, started 2025).
- **Coal side, unfiltered export:** Intermountain 1 and 2 (820 MW each, mothballed), Hunter, Huntington, Bonanza, Carbon, Sunnyside, Utah Smelter, and cancelled Green River and Sevier. Kept visible for conversion and replacement checks.
- **Start scripts, run 2026-11-24:**
  - **Validation report:** 7 plants with 7 fix items, all "status step has no date": Creekstone, Eagle Mountain, Joule 1 and 2, Millard County, Mosida and Novva. Each is cleared with a Status Detail edit and a dated step. Six coal-only items on Intermountain 1 and 2 are ignored.
  - **Comments:** none open.
  - **No-tracker units:** none.
  - **Location:** 6 plants with approximate points: Creekstone, Fairfield, Joule, Millard County, Mosida and Stratos.
  - **IDs:** 12 research tasks, no IDs to type, no problems.
  - **Captive LNG sheet:** no Utah row.
  - **Data center plants already in GEM:** Creekstone, Eagle Mountain, Joule, Novva, Red Butte and Stratos.

## ID join results to read with care

- EIA does not yet list Intermountain 3 and 4 the way GEM does (546.6 MW against 420). Read which is nameplate before changing anything.
- Gadsby units 3 to 6 are 113.6 and 60.4 MW in EIA. GEM's per-unit figures need a source check against the DAQ order (2026-01-08) and the IRP.
- Currant Creek and Lake Side combined cycle blocks are one unit each in GEM. EIA splits them by turbine. Do not split.
- Possible new plants the join found: West Valley Generation Project (five 43.4 MW units, Utah Municipal Power Agency), Millcreek Power Generation (St George, 80 MW), and two Sierra Club planned rows ("Pacificorp CC2 525 MW" and "CC5 199 MW"). Sierra Club is reference only and is never cited.
- The IRP tab holds only a PacifiCorp row, pointing at a Wayback copy of 2025_IRP_Vol_2.pdf. Gadsby, Currant Creek and Lake Side matched by owner; their IRP boxes are not ticked, so the build adds the `irp_box` sheet.

## State context the sweep needs

- **Grid.** No ISO. PacifiCorp (Rocky Mountain Power) runs the main balancing area and its own OASIS queue. LADWP takes Intermountain Power Project output. UAMPS and the Utah Municipal Power Agency are the municipal buyers. Deseret Power is the cooperative.
- **Regulator.** The Utah Public Service Commission (PSC) dockets are numbered by utility, for example 25-035-NN for Rocky Mountain Power. Large plants need a Certificate of Convenience and Necessity only for utilities. Merchant and behind-the-meter plants need none, so the air permit is the first public record.
- **Air permits.** The Division of Air Quality (DAQ) issues Approval Orders. The register lists every order since July 2008, including the Joule sites, Mosida, Novva, the Gadsby order, Intermountain Generation Station, Nebo and West Valley.
- **Resource plans.** PacifiCorp's 2025 plan and its update cover both states. UAMPS, the Intermountain Power Agency (IPA), LADWP and Deseret each file their own. All are listed in `scopes/us-ut/irp_plans.json` and read in full each batch, every portfolio.
- **Counties.** The data center leads sit in Millard (Delta, Fillmore, Intermountain), Utah (Eagle Mountain, Mosida, Fairfield), Iron (Cedar City), Box Elder (Hansel Valley) and Salt Lake (West Jordan) counties. County planning agendas name engine fleets before any air permit exists.
- **Statewide push.** The state energy office and the governor's office have promoted large behind-the-meter projects (Operation Gigawatt). Treat press releases as leads, never as the citation.

## Access, probed 2026-11-24

Probed with `python scripts/fetch.py <url> --head 2000`. Worked with plain curl unless noted.

- **DAQ permit register, `daqpermitting.utah.gov`: works, but needs a script.** It is a Spring app. Each tab (`AOsIssuedAll`, `AOsOutForCmt`, `NOI_Pub_H`, `OPS_Issued` and others) is a table filled by a POST. The recipe: GET the tab with a cookie jar, read the hidden `_csrf` value and the hidden `reportType`, then POST `/ajax_report_data` with `reportType`, `startDate` set to the page's own literal value including its quotes (`"07/01/1900"`), an empty `endDate`, `_csrf`, and the header `X-Requested-With: XMLHttpRequest`. An empty or unquoted date returns HTTP 500. The call returned 932 approval orders as JSON (1.19 MB). Each row has the issue date, site name and ID, owner, address, county and `pdfInfo` with `DocViewer?IntDocID=` links for the order, the project file and the compliance evaluation. Filtering found Joule sites 1 to 6, Mosida (Site ID 16253), Novva (16066), Gadsby (10355), Intermountain Generation Station (10327), Lake Side (13031), Nebo (12825), West Valley (12495), QTS Eagle Mountain, Stadion Eagle Mountain, Aligned West Jordan, NYDIG Duchesne, Running Foxes Grand Central and Granite Fortress (Juab, 2026-08-31).
- **Not yet found in the register: Creekstone, Stratos, Red Butte and Fairfield.** The run searches the out-for-comment and notice-of-intent tabs and the DAQ public notices page for them by name.
- **DAQ public notices and permit search, `deq.utah.gov/division-air-quality` and `/general/public-notices`:** 200. The first guesses (`/air-quality`, `/approval-orders`) were 404.
- **Utah Public Meeting Notice site, `utah.gov/pmn`:** 200. Searchable by body and date; scripted or read by hand for county and city agendas.
- **PSC, `psc.utah.gov`:** 200. Docket pages are linked from `/electric/`. The document system `pscdocs.utah.gov` returned a 200 shell with a 419-byte page, so its real docket path must be found in Stage A (a docket-search guess at `psc.utah.gov/docket-search/` was 404). Needs a script once the path is known.
- **Counties and cities:** `millardcounty.utah.gov` returned status 000 and `www.millardcounty.com` redirects to a tourism site. Both go through the Wayback lookup and the real-Chrome step in Stage A. The other county hosts (Utah, Iron, Box Elder, Salt Lake, Juab) and the city sites (Delta, Fillmore, Cedar City, Eagle Mountain, West Jordan) are probed at build time.
- **Utility pages:** `pacificorp.com/energy/integrated-resource-plan.html`, `ipautah.com/ipp-renewed`, `uamps.com`: 200. The PacifiCorp OASIS queue is an OATI stub (455 bytes) that needs the insecure-TLS route and a real browser; Stage A tries `fetch.py` with Chrome and falls back to Queued Up.
- **Legal notices, `utahlegals.com`:** 200. Public notices for hearings and rezonings.
- **State energy office, `energy.utah.gov`:** 200.
- **EPA RBLC, `cdxoarapps.epa.gov/oar-rblc`:** 200, an Angular app. Its search JSON is read through the page's own calls.

## Human walls (expected)

- OATI queue pages that require an account. The script reads what is public and says what a person must open.
- Any county portal that needs a login for packets. The harvester reads the public agenda first.
- No script ever signs in with Baird's credentials.

## Manual rules the run leans on

- One validated source is enough. A status change is green only with two independent publishers.
- Status Detail and Notes are additive, newest on top. Outdated notes go in a `qa` record with `concern_type` `notes_cleanup`.
- The add threshold is low: one verified source naming a project, its place and a capacity (or none) makes a record.
- Backup engine fleets at the summed nameplate threshold are adds (50 MW). Capacity unknown means add with capacity blank.
- Conversions are the second timepoint of a coal unit, not a new unit.
- A combined cycle block is one unit.
- Data Source cells merge. Wayback copies are citable. Never cite gem.wiki or globalenergymonitor.org. Sierra Club and EIP are reference only.
- Hydrogen columns are out of scope.
- Every add clears the web form checks: a unique plant name with no "phase" or "extension", Technology on every unit, a dated milestone and a Data Source for each value.

## Guardrails (all exist; nothing to build)

`state_gate.py` gates: access-proof, statewide-coverage, permit-system, local-records, chase, ids_followup, dedup, queues, data-centers, irp-plans, validation, location, additive, questions, watch-case, add-basics, unit-names and headers. `qc_checks.py --staged` must show zero errors before any deliverable is built.

## New tooling (build in Stage A, each with an offline test on saved sample pages)

1. **`scopes/us-ut/harvest_permits.py`**, built on `scripts/harvest_lib.py`. Runs the DAQ POST recipe above for every tab, saves the JSON under `scopes/us-ut/work/permits/`, filters by a name list (GEM plants, queue leads, data center names, power company names, any order whose site name contains "power", "energy", "generat", "data center" or "turbine"), downloads each matching PDF through `DocViewer?IntDocID=` and writes `_data_centers` inputs. Test: `tests/test_harvest_permits_utah.py` on a saved 20-row JSON and one saved order PDF, modeled on `tests/test_harvest_permits_kentucky.py`.
2. **`scopes/us-ut/harvest_psc.py`**: lists every open and recent electric docket for utility 035 (Rocky Mountain Power) and for other filers, pulls filings that mention a gas plant, an IRP, a Certificate or a large load. First task is finding the working `pscdocs.utah.gov` path. Test: `tests/test_harvest_psc_utah.py` on a saved docket list page, modeled on the Kentucky test.
3. **`scopes/us-ut/harvest_local.py`**: public meeting notice site plus county and city agendas and packets for Millard, Utah, Iron, Box Elder and Salt Lake counties and for Delta, Fillmore, Cedar City, Eagle Mountain, Saratoga Springs, West Jordan and Tooele. Test: `tests/test_harvest_local_utah.py`, modeled on the Kentucky test.
4. **`scopes/us-ut/queues.json`**: `state` UT, `name` Utah, `markets` PACE (PacifiCorp East), LADWP and IPP, `lbnl_entities` mapping PACE to PacifiCorp and LADWP to LADWP, `owner` for the PacifiCorp substations, and `known` patterns from the Queued Up rows below. Only the Queued Up reader exists for these markets, so the live OASIS posting is read by hand and answered as `market PacifiCorp`.
   - Active gas rows to seed `known`: C2-02, C2-05, PIS009 and PIS012 (Juab, Clover and Mona, 199.9 MW), PIS040 and S0021 (Utah County, Mercer, 300 and 200 MW), PIS090 to 093 (Dynamo, Gadsby, Steel Mill, Mona), S0035 (Red Butte, Three Peaks, Sigurd, 300 MW), T2-014, 015, 018, 019, 020 and 059, and T2-035 (Millard, Pavant, 185 MW). The file lags the live queue by up to a year.
5. **`scopes/us-ut/coverage.json`**: the DAQ register as `permit_record` (every GEM plant and lead searched by name), the DAQ public notices as `permit_notices`, county and city agendas as `local_records`, plus PSC dockets, utah.gov/pmn, utahlegals, RBLC, the PacifiCorp OASIS page, the IPA, UAMPS, LADWP and Deseret pages, EIA, news and the energy office.
6. **`scopes/us-ut/irp_plans.json`**: PacifiCorp 2025 plan and update, IPA, UAMPS, LADWP and Deseret integrated plans, Utah Municipal Power Agency, and the municipal systems (Provo, St George, Murray and others). Each is read start to end, every portfolio.
7. **`scripts/fetch.py` host rules**: add `daqpermitting.utah.gov` and the OATI host to `work/fetch_routes.json` once the probes settle. A one-line entry for the DAQ POST recipe is added to `docs/reference/site_access.md`.

## Known leads the run must settle

- **Joule Capital sites 1 to 6.** GEM has two units. DAQ lists six sites (16281, 16290 to 16294), five issued 2026-09-11. Read each order and add the missing units, check against the Millard County planning record.
- **Mosida and Quicksilver.** Read the DAQ order (2026-08-31) and the Utah County permit CU2025-01. Settle capacity and owner.
- **Creekstone Gigasite, Stratos, Red Butte, Fairfield.** Not in the DAQ issued list. Search notices and the NOI tab. Settle start dates, and the EIP 2027 against GEM's 2030 for Creekstone.
- **Other DAQ data center and power orders** that GEM lacks: Granite Fortress (Juab, 2026-08-31), NYDIG Duchesne (two orders), Running Foxes Grand Central (Grand County), QTS Eagle Mountain, Stadion Eagle Mountain, Aligned West Jordan (2025-12-18), DataBank Bluffdale and the NSA Utah Data Center. Each is a data center step answer; each with a generator fleet at 50 MW summed is an add.
- **Intermountain Power Project.** Gas units 3 and 4: start date, capacity, status. The DAQ order of 2025-10-03 and the IPA renewal page are the documents. The coal units' mothball or retirement date also moves with it.
- **PacifiCorp gas plans.** Gadsby (DAQ order 2026-01-08), the Sierra Club "CC2 525" and "CC5 199" rows, and the PacifiCorp plan portfolios.
- **UAMPS Millard County Peaking Plant.** Status, 2029 date, and the Veyo waste heat order (2026-10-22).
- **West Valley Generation Project and Millcreek.** Missing operating plants.
- **Open comments:** none.

## The run

Same stages as Wisconsin.

- **A. Start and build.** Confirm the pull is current, build the four harvest files and tests above, write `coverage.json`, `queues.json` and `irp_plans.json`, run `access_check.py --scope us-ut`, and go straight on; there is no checkpoint (changed 2026-12-01, `notes/autonomous_run_plan_2026-12-01.md`).
- **B. Harvest.** `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `pull_queues.py --state UT`, `check_existing_links.py`, `data_center_fleets.py --state Utah`, `irp_plans.py`, `captive_lng.py`, `validation_report.py`, `location_candidates.py`, `match_ids.py`.
- **C. Briefs and sweep.** `build_state_brief.py` with every flag, `build_sweep_args.py`, one Sonnet agent per plant or plant group, one Opus scope-wide agent, one Opus agent for the resource plans.
- **D. Location.** The ladder on the six approximate plants and every add.
- **E. Assemble and gate.** `assemble_state.py`, `state_gate.py`, `qc_checks.py --staged` at zero errors.
- **F. Deliverables and page.** Fresh stamp, actions and evidence files, add `batches/us-ut/staging` to Amalia's page, rebuild, republish, mark published.
- **G. Drafts for a person.** Anything a person must type or send: IDs, IRP boxes, Notes lines, any comment to answer.

## What done looks like

- Every plant in the export is edited or answered, and every validation item is cleared by an edit.
- Every Joule, Mosida and data center DAQ order is read and answered, adds staged where the threshold is met.
- Every queue request needing an answer is answered, and the PacifiCorp OASIS reading is recorded or named as a human wall.
- Every plan in `irp_plans.json` is read in full.
- All gates pass, `qc_checks.py --staged` shows zero errors, and the page is republished.

## Stage status

- Stages A to F (2026-12-01): see `batches/us-ut/INDEX.md` and `batches/run_records/autonomous_run_20261201.md`. Packet `gogpt_batch_20261201_1451_ET_us-ut_update`. The 13 owners the plan list lacked are listed as not planners (checked 2026-12-02). The county records harvest finished on 2026-12-02 and its follow-on is in packet `gogpt_batch_20261202_1950_ET_us-ut_update` (three new plants and a QTS gas unit). Eagle Mountain and Salt Lake County are now read through their CivicClerk interface.
