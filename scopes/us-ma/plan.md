# Massachusetts update plan

Scope `us-ma`. Stage A written 2026-12-09 (sources, harvesters, notes). The run itself is Stage B.

## Decisions

None yet.

## What the export shows

The scoped export holds 25 plants and 43 units. Retired: Essential Power West Springfield (2021 and 2022), Mystic unit 7 (2021) and G941 and G942 (2024), Potter 2 POT2 (2024), Tanner Street (2024). Shelved: Stony Brook 3A and the combined cycle set. Operating: MMWEC Peabody GT1, Salem Harbor, Canal 3 and the rest. Exelon Medway LLC and Waters River have no city. No unit is in development.

## State context

Massachusetts is one grid (ISO New England), with the Energy Facilities Siting Board and the Department of Public Utilities (DPU) for siting and the Department of Environmental Protection (MassDEP) for air permits. The full context is in `scopes/us-ma/note.md`.

## Access, probed 2026-12-09

- mass.gov answers 403 to a plain request and loads only through the fetch ladder's browser fingerprint step (`cf_impersonate`). The old pages `the-environmental-monitor`, `efsb-active-matters` and `massdep-public-comment-opportunities` answer 404.
- MassDEP operating permit facilities list `https://www.mass.gov/lists/massachusetts-operating-permit-facilities`: 92 entries (permits, draft permits, public notices). Project fact sheet repository `https://www.mass.gov/lists/project-fact-sheet-repository-massdep-air-permit-applications`: 60 entries. The notices page `https://www.mass.gov/info-details/massdep-public-hearings-comment-opportunities` loads but hides its notices in accordions.
- DPU Fileroom `https://eeaonline.eea.state.ma.us/dpu/fileroom/`: an Angular application. Its list service `GET https://eeaonline.eea.state.ma.us/dpu/fileroom/api/dockets/GetAll` returns all 11,650 dockets (16 MB) with the public `x-api-key` header the page's own script sends. Filings and documents did not download by three routes (see walls).
- MEPA Environmental Monitor `https://eeaonline.eea.state.ma.us/EEA/MEPA-eMonitor/home` loads a small page that builds itself in the browser. MEPA filing portal `https://eeaonline.eea.state.ma.us/EEA/MEPA/Portal/home`.
- ePLACE `https://eplace.eea.mass.gov/CitizenAccess/` is an Accela portal behind a search form.
- ECHO Massachusetts: 39 power facility rows.
- ISO New England public queue file `https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx`: downloads with no sign-in. Massachusetts rows are all batteries. IRTT report `https://irtt.iso-ne.com/reports/external`.
- Town agendas: CivicPlus Agenda Center works for Blackstone, Agawam, Sandwich, Taunton, Dartmouth, Weymouth, Charlton, Pittsfield, Braintree, Salem, Lowell and Tewksbury. Not for Cambridge, Boston, Peabody, Medway, Springfield, Everett (404), Ludlow (403), Bellingham, Dighton, West Springfield and Milford (timeouts or errors).

## Human walls

- DPU Fileroom filings and documents are not scripted (three routes tried: JSON paths by docket id, the filing search request and a rendered page; none returned documents). A person or the Chrome step opens each kept docket.
- ePLACE plan approval search is not scripted.
- MEPA Environmental Monitor is not scripted.
- Town meeting pages for the towns not on Agenda Center.
- Business registry search needs a person for each project company.

## New tooling

- `scopes/us-ct/ne_lib.py` is shared with Connecticut and loaded by the harvesters here.
- `scopes/us-ma/harvest_permits.py`: MassDEP operating permit list, fact sheet repository and ECHO. Writes `batches/us-ma/harvest/facilities.json`. Options `--only`, `--no-docs`.
- `scopes/us-ma/harvest_psc.py`: downloads the DPU docket list (cached a day under `scopes/us-ma/work/psc/`, logged), keeps generation, siting and data center dockets, matches to plants. Writes `psc_dockets.json`. Options `--match-only`, `--since`.
- `scopes/us-ma/harvest_local.py`: Agenda Center readers for the twelve bodies above. Options as in Connecticut.
- Offline tests: `tests/test_harvest_permits_massachusetts.py`, `tests/test_harvest_psc_massachusetts.py`, `tests/test_harvest_local_massachusetts.py`, with samples in `tests/fixtures/harvest_ma/`, and the same contract tests as Connecticut.

## Known leads

Leads only. Each needs a record or a coverage answer in the run. Search done 2026-12-09.

- Mystic Station retired 2024 and the site is being redeveloped (Eversource). EFSB 25-05, the Trimount storage project, is at the Mystic site. Docket list: https://eeaonline.eea.state.ma.us/dpu/fileroom/
- EFSB 25-08 and 26-02, Hillman Energy Center, 125 MW battery, Tewksbury, and EFSB 25-07 and 26-01, Moraga Storage. Batteries are never staged; listed only so the run does not rediscover them.
- D.P.U. 26-DC, data center interconnection under Executive Order 658, and D.P.U. 26-164, large loads: both in the Fileroom, same address.
- Decarbonizing the Peak and the peaker working group (Canal Station took part): https://www.cleanegroup.org/publication/decarbonizing-the-peak-ma/
- D.P.U. 22-18, Exelon West Medway II docket, matched to a GEM plant by the harvester.
- ISO New England queue shows only batteries for Massachusetts on 2026-12-09: https://www.iso-ne.com/system-planning/interconnection-service/interconnection-request-queue/

## The run

1. Pull and filter the export, then run `validation_report.py`, `no_tracker.py`, `assigned_comments.py`, `match_ids.py`, `captive_lng.py`, `irp_sheet.py` and `check_existing_links.py` for the scope (Update SOP section 3).
2. Run `harvest_permits.py`, `harvest_psc.py` and `harvest_local.py` in `scopes/us-ma/`, then `pull_queues.py` (it prints NO READER; read the ISO New England file by hand), `data_center_fleets.py`, `location_candidates.py`, `irp_plans.py` and `access_check.py`.
3. Build briefs with `build_state_brief.py`, answer each walled source by hand or through the Chrome step, run the scope sweep, assemble and run `state_gate.py`.
4. Read every plan in `irp_plans.json` in full. Answer every entry in `coverage.json`.

## What done looks like

- `state_gate.py` passes every gate, including `access-proof`, `statewide-coverage`, `permit-system`, `local-records`, `queues` (market ISO-NE answered by hand), `irp-plans`, `data-centers`, `dedup`, `validation`, `location` and `batteries`.
- Every harvester output is under a week old and each human wall is answered with what a person did.
- Every known lead above is a record, a watch item with a recheck date, or an answer saying where it was looked up.

## Stage status

- Stage A done: sources probed, `plan.md`, `note.md`, `coverage.json`, `queues.json`, `irp_plans.json`, three harvesters and their offline tests.
- Smoke runs 2026-12-09: permits 28 matched and 91 unmatched facilities (town-and-company rules were tightened after spurious matches such as Fountain Plating, Interprint and CITGO; recheck on the next run); psc 9 kept dockets, 3 plants matched, 8 unmatched generation dockets; local harvest read 90 Braintree meetings.
- Stage B (the run) not started.
