# New Hampshire update plan

Scope `us-nh`. Stage A written 2026-12-10 (sources, harvesters, notes). The run itself is Stage B. Stage status: Stage A complete, access proof 23 of 23 sources proven by `access_check.py` on 2026-12-10, four sources carry a human wall sentence.

## Decisions

None yet.

## What the export shows

Three plants and three units, all operating: Essential Power Newington station (606 MW, 2002), Granite Ridge power station (790 MW, 2003) and Newington power station (414 MW, 1974). No unit is in development. `batches/us-nh/baseline_rows.json` holds no Amalia Llano edits (the units list is empty), so no value is protected by the colleague baseline rule.

## State context

One grid (ISO New England), one siting body (the Site Evaluation Committee), one air regulator (NHDES Air Resources Division). The full context is in `scopes/us-nh/note.md`.

## Access, probed 2026-12-10

- NHDES www.des.nh.gov loads through the fetch ladder (browser fingerprint); plain curl answers 403. The permit guidance page is static. The public comment and publications lists are filled by script from a Drupal data call, `/content/api/news?text=<words>&sort=date|desc&view=list&page=<n>&size=<n>`, which returns JSON. It lists 16 to 21 air permit notices.
- A notice page names the facility, rule, equipment and the OneStop interest ID. The application and draft permit sit in OneStop (`onestop.des.nh.gov/ords/r/apex_whs/nhdesbasicsearch/querypage`, an Oracle APEX app; the old www4 address redirects to a "page has moved" notice that expires 2027-04-13).
- NHEnviro (`nhenviro.des.nh.gov/ext/nsite/`, Windsor Solutions) is a single page app over a JSON service. POST `/ext/nsite/ss/explorersites` with the New Hampshire bounding box and Origin and Referer headers finds sites by name; `/ss/api/nsite-explorer/default-mode/profiles/2-environmental-interests/1-permits` lists permit rows. It held no air files for the power plants.
- PUC Virtual File Room (`puc.nh.gov/VirtualFileRoom/`): docket books by year, docket pages and PDF documents. Plain pages for the books and docket pages; documents answer 403 to curl and open through `fetch.py`.
- SEC pages (`nhsec.nh.gov/sec-dockets`) load; older dockets are in a Box folder.
- ISO New England public queue file: downloads with no sign-in, 47 rows, none in New Hampshire.
- EPA ECHO: 13 New Hampshire power facility rows.
- Agenda Center works for Londonderry, Newington, Merrimack, Bow and Hampton. It answers 404 for Seabrook, Portsmouth, Manchester and Rochester.

## Human walls

- OneStop air search (application and draft permit documents): the Search button posts a signed APEX form that a plain request cannot submit. A person or the Chrome step searches Air-related interests by facility name and by interest ID. Routes tried are in `access_attempts.jsonl`.
- Older SEC dockets in the Box archive: a person opens it for a named pre-2025 docket.
- Town records for Portsmouth, Seabrook, Berlin, Manchester, Rochester and Nottingham.
- The Secretary of State business search for project companies.

## New tooling

- `scopes/us-nh/nh_lib.py`: parsers for the NHDES news feed, notice pages, NHEnviro and the PUC docket pages. Loads the shared New England code in `scopes/us-ct/ne_lib.py`.
- `scopes/us-nh/harvest_permits.py`: notices, NHEnviro, ECHO. Writes `batches/us-nh/harvest/facilities.json` and `scopes/us-nh/work/permits/`. Option `--offline`. About 20 seconds for a full run.
- `scopes/us-nh/harvest_psc.py`: PUC and SEC docket books and filings. Writes `psc_dockets.json`. Options `--since`, `--limit`, `--docs`, `--match-only`, `--no-docs`. About 15 minutes.
- `scopes/us-nh/harvest_local.py`: Agenda Center readers for five towns. Writes `local_records.json` and `.md`. Options `--only`, `--since`, `--max-files`, `--match-only`. About 20 minutes.
- Offline tests: `tests/test_harvest_permits_new_hampshire.py`, `tests/test_harvest_psc_new_hampshire.py`, `tests/test_harvest_local_new_hampshire.py`, with samples in `tests/fixtures/harvest_nh/`. They include contract tests that load the output in `build_state_brief.load_harvest` and `data_center_fleets.facilities_from_harvest`.

## Known leads

Leads only. Each needs a record or a coverage answer in the run. Search done 2026-12-10.

- SEC 26-005, Nautilus Generation and Vistra, transfer of Essential Power Newington (606 MW): https://www.puc.nh.gov/VirtualFileRoom/Docket.aspx?DocketNumber=SEC%2026-005
- Bow data center near Merrimack Station, Granite Shore Power: https://www.nhpr.org/nh-news/2026-12-02/as-bow-considers-data-center-moratorium-what-we-know-and-dont-about-the-project-that-prompted-it and https://www.bostonglobe.com/2026/09/02/metro/bow-nh-data-center/
- Nottingham data center plan, dropped after opposition (search the town and news).
- NHDES draft permit notices of 2026-10-01 (Merrimack Station) and 2026-10-02 (NextEra Seabrook, one emergency engine): https://www.des.nh.gov/news-and-media/public-notice-merrimack-station-draft-permit
- Cleanview lists no planned gas plant in New Hampshire (updated November 2026); a lead site only, never cited.

## The run

1. Pull and filter the export, then run `validation_report.py`, `no_tracker.py`, `assigned_comments.py`, `match_ids.py`, `captive_lng.py`, `irp_sheet.py` and `check_existing_links.py` for the scope (Update SOP section 3).
2. Run `harvest_permits.py`, `harvest_psc.py` and `harvest_local.py` in `scopes/us-nh/`, then `pull_queues.py` (it prints NO READER; read the ISO New England IRTT report by hand), `data_center_fleets.py`, `location_candidates.py`, `irp_plans.py` and `access_check.py`.
3. Build briefs with `build_state_brief.py`, answer each walled source by hand or through the Chrome step, run the scope sweep, assemble and run `state_gate.py`.
