# Connecticut update plan

Scope `us-ct`. Stage A written 2026-12-09 (sources, harvesters, notes). The run itself is Stage B.

## Decisions

None yet.

## What the export shows

The scoped export holds 18 plants and 44 units. All plants are operating except Capitol District energy center (retired 2021), Killingly energy center (cancelled) and the cancelled Repower unit at Middletown power station. Owners include Alpha Generation, GenConn, CMEEC, CPV Towantic and Vitis (Killingly). No unit is in development, so the run is mostly a search for projects GEM lacks and for status changes.

## State context

Connecticut is one grid (ISO New England), one siting body (the Connecticut Siting Council) and one air regulator (the Department of Energy and Environmental Protection, DEEP). The full context is in `scopes/us-ct/note.md`.

## Access, probed 2026-12-09

- portal.ct.gov (Siting Council, PURA pages, DEEP) loads with a plain request. The Siting Council lists are static pages: `https://portal.ct.gov/csc/decisions/docketlists/docket-list-nos500-999`, `https://portal.ct.gov/csc/decisions/petition-lists/petition-list-1000-1499?archived=true`, `https://portal.ct.gov/csc/decisions/petition-lists/petition-list-1500-1999`, pending matters at `https://portal.ct.gov/csc/1_applications-and-other-pending-matters/pending-matters`.
- DEEP Title V page `https://portal.ct.gov/deep/air/permits/title-v-operating-permit-program`: 200, 61 facilities with permit PDFs. The Issued Permits page `https://portal.ct.gov/DEEP/Permits-and-Licenses/Issued-Permits` says only Title V, New Source Review permits and registrations are posted. `depdata.ct.gov` only redirects.
- DEEP notices of proposed individual permits: 200, about 22 open notices across 3 pages (the "Page 1 of 18" label is wrong). Notice hub `https://portal.ct.gov/deep/about/public-notices`, Environmental Monitor `https://portal.ct.gov/ceq/environmental-monitor/environmental-monitor/environmental-monitor---current-issue`.
- PURA docket search `https://www.dpuc.state.ct.us/SearchDB.nsf/XP_AllDocket_View.xsp?dbName=DOCKCURR.NSF&UT=Show+Everything` opens through the fetch ladder (200) but is an XPages application with a 100 result limit.
- ECHO Connecticut: 45 power facility rows.
- ISO New England public queue file `https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx`: downloads with no sign-in (47 rows). The older IRTT report is `https://irtt.iso-ne.com/reports/external`.
- Town agendas: CivicPlus Agenda Center works for Milford, Middletown and Bristol. It does not for Wallingford, Windsor Locks, Bridgeport, Killingly, Waterbury, Plainfield, New Britain and Montville (404), Hartford and New Haven (403) or Oxford (no connection).

## Human walls

- Minor-source air permits (engine fleets) are not online. A person asks DEEP's Bureau of Air Management for a records request by site address.
- PURA docket search is not scripted (a person or the Chrome step runs owner name searches).
- Town meeting pages for the towns that are not on Agenda Center.
- Business registry (business.ct.gov) needs a person for each project company.

## New tooling

- `scopes/us-ct/ne_lib.py`: shared readers for both New England states (ECHO, PDF facts, plant matching, Agenda Center, record writers). The Massachusetts harvesters load it too.
- `scopes/us-ct/harvest_permits.py`: DEEP Title V and New Source Review permits, notices and ECHO. Writes `batches/us-ct/harvest/facilities.json`. Options `--only`, `--docs`, `--no-docs`.
- `scopes/us-ct/harvest_psc.py`: Siting Council lists and case pages. Writes `psc_dockets.json`. Options `--limit`, `--docs`, `--match-only`, `--no-docs`.
- `scopes/us-ct/harvest_local.py`: Agenda Center readers for Milford, Middletown and Bristol. Writes `local_records.json` and `.md`. Options `--only`, `--since`, `--max-files`, `--match-only`.
- Offline tests: `tests/test_harvest_permits_connecticut.py`, `tests/test_harvest_psc_connecticut.py`, `tests/test_harvest_local_connecticut.py`, with samples in `tests/fixtures/harvest_ct/`. They include contract tests that load the output in `build_state_brief.load_harvest` and `data_center_fleets.facilities_from_harvest`.

## Known leads

Leads only. Each needs a record or a coverage answer in the run. Search done 2026-12-09.

- Plainfield trash-to-energy, 45 MW, SMART Technology Systems, Petition 1719, withdrawn 2026-10-08: https://portal.ct.gov/csc/3_petitions/petition-nos-1701-1800/pe1719
- Colchester fuel cell, 4.875 MW, Petition 1726, received 2026-10-16: https://portal.ct.gov/csc/3_petitions/petition-nos-1701-1800/pe1726
- Suffield fuel cell, Petition 1722, 2026-10-08: https://portal.ct.gov/csc/3_petitions/petition-nos-1701-1800/pe1722
- Bristol, four 2.46 MW gas emergency generators, Petition 1489, 2022: https://portal.ct.gov/CSC/3_Petitions/Petition-Nos-1481-1490/PE1489
- Killingly Energy Center rejected by the Siting Council (GEM already holds it as cancelled): search power-eng.com for "Connecticut Siting Council Rejects 550-MW Gas Plant Construction".
- New Britain and Bristol data centers with fuel cells (Hartford Business Journal; search the title for the article).
- The governor's call for data centers to bring their own power, and the NE Edge project near Millstone (search news for both).
- ISO New England queue: 70.6 MW combined cycle, Fairfield County, Singer 345 kV substation; 22.48 MW combined cycle, Middlesex County, Kleen 345 kV substation (both in the customer engagement window). https://www.iso-ne.com/system-planning/interconnection-service/interconnection-request-queue/
- DEEP's Integrated Resources Plan, still in development: https://portal.ct.gov/DEEP/Energy/Integrated-Resource-Planning/Integrated-Resource-Planning

## The run

1. Pull and filter the export, then run `validation_report.py`, `no_tracker.py`, `assigned_comments.py`, `match_ids.py`, `captive_lng.py`, `irp_sheet.py` and `check_existing_links.py` for the scope (Update SOP section 3).
2. Run `harvest_permits.py`, `harvest_psc.py` and `harvest_local.py` in `scopes/us-ct/`, then `pull_queues.py` (it prints NO READER; read the ISO New England file by hand), `data_center_fleets.py`, `location_candidates.py`, `irp_plans.py` and `access_check.py`.
3. Build briefs with `build_state_brief.py`, answer each walled source by hand or through the Chrome step, run the scope sweep, assemble and run `state_gate.py`.
4. Read every plan in `irp_plans.json` in full. Answer every entry in `coverage.json`.

## What done looks like

- `state_gate.py` passes every gate, including `access-proof`, `statewide-coverage`, `permit-system`, `local-records`, `queues` (market ISO-NE answered by hand), `irp-plans`, `data-centers`, `dedup`, `validation`, `location` and `batteries`.
- Every harvester output is under a week old and each human wall is answered with what a person did.
- Every known lead above is a record, a watch item with a recheck date, or an answer saying where it was looked up.

## Stage status

- Stage A done: sources probed, `plan.md`, `note.md`, `coverage.json`, `queues.json`, `irp_plans.json`, three harvesters and their offline tests.
- Smoke runs 2026-12-09: permits 61 Title V facilities, 22 notices, 45 ECHO rows (Kleen's New Source Review PDFs read, Siemens SGT6-5000F turbine lines found); Siting Council harvest read the lists newest first; local harvest read 117 Milford meetings.
- Stage B (the run) not started.
