# Rhode Island update plan

Scope `us-ri`. Stage A written 2026-12-10 (sources, harvesters, notes). The run itself is Stage B.

## Decisions

None yet.

## What the export shows

The scoped export holds 7 plants and 8 units, all in Providence and Newport counties. Seven units are operating: Rhode Island State energy center (596 MW, Constellation), Ocean State power station and II (254 MW each, Ocean State Power Co), Manchester Street units 321 to 323 (Manchester Street LLC), Tiverton power plant (273 MW, Tiverton Power LLC). Pawtucket Power Associates (69 MW, Maxim Power) is retired. No unit is in development, so the run is mostly a search for projects GEM lacks and for status and owner changes. Amalia Llano's baseline is `batches/us-ri/baseline_rows.json`.

## State context

One grid (ISO New England), one siting body (the Energy Facility Siting Board), one air regulator (the DEM Office of Air Resources), merchant generation. Full context in `scopes/us-ri/note.md`.

## Access, probed 2026-12-10

- `dem.ri.gov` and `ripuc.ri.gov` answer 403 "Just a moment" to a plain curl (Cloudflare). They open through `fetch.py` (browser-fingerprint step, 200, Drupal pages). Every DEM and PUC source is therefore proven only through the ladder, which `harvest_lib.get` also uses.
- DEM Operating Permits table: 30 permits with PDFs (`/programs/benviron/air/opperms/*.pdf`). Preconstruction page: Major Source Permit Listing PDF and year pages 2002 to 2016 (`/programs/air/preconstruction-permits/preperms-YYYY.php`). Nothing after 2016.
- ePlover `https://eplover.dem.ri.gov/ploverpublic/search.aspx`: plain ASP.NET form, a POST with the view state returns facilities (66 for "Ocean State"), each with a `FacilityInfo.aspx?ploverid=N` page listing Pre-Construction project numbers, status and permit number. No bot wall.
- DEM public notices: only a "Public Notices" block on the Office of Air Resources page (current drafts) and the events list. No archive page was found (`/public-notices`, `/news-events/public-notices` answer 404). Older notices exist as PDFs under `/sites/g/files/xkgbur861/files/YYYY-MM/` and are found by web search (Ocean State Power draft 2026-08, State Energy Center 2025-06, Pastore Center 2025-11).
- PUC docket menu: one static table (about 2,000 rows, number, party, title). EFSB page: table of SB-2022 to SB-2026 and links to older docket pages. Docket pages list filings as PDFs under `/sites/g/files/xkgbur841/files/`.
- ISO New England: the cluster file has 47 rows and none in Rhode Island. The IRTT report `https://irtt.iso-ne.com/reports/external` needs a cookie (the first answer is a 302 redirect loop for `fetch.py`; a requests session with the cookie works) and lists 123 Rhode Island requests since 1996. `isone_queue.py` reads it.
- Town agendas: CivicPlus Agenda Center with categories works for Burrillville (now `burrillvilleri.gov`) and Woonsocket (now `woonsocketri.gov`). Johnston and Tiverton answer `/AgendaCenter` but it has no categories; their Document Center, Archive Center and calendar feed hold only schedules and policies. Providence uses Legistar and its public web API answers without a token. Smithfield answers 403 on `/AgendaCenter` even through the ladder (home page opens). Cranston, Pawtucket, East Providence answer 404. North Smithfield does not connect.

## Human walls

- Minor source air approvals after 2016, and the drafts for any new engine fleet: a person asks DEM for a file review (`dem-file-review` in `coverage.json`) using the ePlover project number.
- Johnston and Tiverton agendas (not found online), Smithfield agendas and the data center application (403 on every route the ladder tried), the Quonset Development Corporation board, Cranston, Pawtucket, East Providence, Lincoln, North Smithfield, the Providence plan commission and zoning board.
- Business registry (`business.sos.ri.gov`) for each project company.

## New tooling

- `scopes/us-ri/ri_lib.py`: Rhode Island parsers (DEM operating permits, year pages, major source list, notices, ePlover, PUC docket menu, EFSB list and docket pages, Legistar events). It loads the shared New England helpers from `scopes/us-ct/ne_lib.py`.
- `scopes/us-ri/harvest_permits.py`: DEM operating permits, major source list, year pages, ePlover, notices, ECHO. Writes `batches/us-ri/harvest/facilities.json`. Options `--first-year`, `--no-docs`, `--no-plover`.
- `scopes/us-ri/harvest_psc.py`: PUC docket menu and EFSB dockets. Writes `psc_dockets.json`. Options `--since`, `--docs`, `--limit`, `--no-docs`, `--match-only`.
- `scopes/us-ri/harvest_local.py`: Agenda Center for Burrillville and Woonsocket and Providence Legistar. Writes `local_records.json` and `.md`. Options `--only`, `--since`, `--max-files`, `--match-only`.
- `scopes/us-ri/isone_queue.py`: ISO-NE IRTT reader for any New England state (`--state RI`, `ME`, `NH`). Writes `scopes/us-<st>/work/isone_queue_<st>.md`.
- Offline tests: `tests/test_harvest_permits_rhode_island.py`, `tests/test_harvest_psc_rhode_island.py`, `tests/test_harvest_local_rhode_island.py`, `tests/test_isone_queue_rhode_island.py`, with samples in `tests/fixtures/harvest_ri/`. They include contract tests that load the output in `build_state_brief.load_harvest` and `data_center_fleets.facilities_from_harvest`.

## Known leads

Leads only. Each needs a record or a coverage answer in the run.

- Ocean State Power uprate, 73.2 MW added to the combined cycle units, ISO-NE queue position 758, in service 2026-05-27; DEM draft operating permit renewal posted 2026-08 (`https://dem.ri.gov/sites/g/files/xkgbur861/files/2026-08/OSP%20Public%20Notice%20and%20Draft%20Permit%202026.pdf`). Check capacity in GEM (254 MW per unit) against the permit and the queue.
- Tiverton Uprate, queue position 954 (287.5 MW summer, in service 2021). Check GEM capacity (273 MW).
- Rhode Island State Energy Center operating permit renewal (notice 2025-06 `https://dem.ri.gov/sites/g/files/xkgbur861/files/2025-06/Notice%20of%20Public%20Comment%20Period%20-%20Proposed%20Operating%20Permit%20Renewal%20for%20Rhode%20Island%20State%20Energy%20Center.pdf`).
- Manchester Street: PUC docket 26-46-NG (amendment to the firm gas transportation agreement with Manchester Street LLC, 2026) and the owner in GEM.
- Pawtucket Power: DEM still lists operating permit RI-18-12 though GEM has the plant retired. Check status and owner.
- Clear River Energy Center (Invenergy, 900 MW, Burrillville), EFSB SB-2015-06, license denied 2019. Check whether GEM should hold it as cancelled.
- Smithfield data center proposal under a 2026 town ban, size and on-site generation unknown. Search Smithfield town records (human wall), DEM ePlover and the PUC docket menu for a large load or generator filing.
- Rhode Island State Energy Center and other plants: check ePlover for emergency generator approvals at data center or large load sites after 2016.
- Quonset 208 MW battery (EFSB SB-2026-02): a battery, never staged. Other Quonset filings (gas or generator load) are the lead.
- Johnston Central Landfill engines (RI LFG Genco): bioenergy tracker, not GOGPT.
- Block Island: standby diesel plant of Block Island Utility District and the Energy Roadmap to 2040 (January 2026).

## The run

1. Pull and filter the export, then run `validation_report.py`, `no_tracker.py`, `assigned_comments.py`, `match_ids.py`, `captive_lng.py`, `irp_sheet.py` and `check_existing_links.py` for the scope (Update SOP section 3).
2. Run `harvest_permits.py`, `harvest_psc.py` and `harvest_local.py` in `scopes/us-ri/`, `isone_queue.py --state RI`, then `pull_queues.py --state RI` (prints NO READER), `data_center_fleets.py --state "Rhode Island"`, `location_candidates.py`, `irp_plans.py` and `access_check.py --scope us-ri`.
3. Build briefs, answer each walled source by hand or through the Chrome step, run the scope sweep, assemble and run `state_gate.py`.
4. Read every plan in `irp_plans.json` in full. Answer every entry in `coverage.json`.

## What done looks like

- `state_gate.py` passes every gate, including `access-proof`, `statewide-coverage`, `permit-system`, `local-records`, `queues` (market ISO-NE answered from `isone_queue_ri.md`), `irp-plans`, `data-centers`, `dedup`, `validation`, `location` and `batteries`.
- Every harvester output is under a week old and each human wall is answered with what a person did.
- Every known lead above is a record, a watch item with a recheck date, or an answer saying where it was looked up.

## Stage status

- Stage A done: sources probed, `plan.md`, `note.md`, `coverage.json` (19 sources, all proven by `access_check.py` on 2026-12-10), `queues.json`, `irp_plans.json`, three harvesters, the ISO-NE reader and their offline tests.
- No full harvest run (by instruction). Parsers were proven on saved pages.
- Stage B (the run) not started.
