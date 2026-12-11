# Oregon update plan

Oregon is a full-state update for Amalia Llano's review page (Wave 4 of `notes/amalia_states_run_plan_2026-12-09.md`). Scope tag `us-or`. This is the Stage A plan: what the scoped export shows, what was probed, what a person must do, and what the sweep settles. Stage A built the scope folder `scopes/us-or/` (this plan, `note.md`, `coverage.json`, `queues.json`, `irp_plans.json`, `or_lib.py`, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `access_attempts.jsonl`) and the tests under `tests/test_harvest_*_oregon.py`. No full harvest, sweep or staging has run.

## What the export shows

- 10 plants and 14 units, all operating except the cancelled Perennial Wind Chaser Station (4 units of 106 MW, Umatilla County).
- Beaver (586 MW, 1977), Carty (500 MW, 2016), Coyote Springs (296 MW), Coyote Springs 2 (287 MW, Avista), Hermiston generating plant (2 x 311 MW, PacifiCorp 50 percent), Hermiston power project (689 MW), Klamath cogeneration plant (502 MW, Avangrid), Port Westward (483 MW) and Port Westward Unit 2 (225.6 MW).
- The baseline file has no unit rows. The researcher on the Update sheet is Amalia Llano, since 2026-09-14.

## State context

See `scopes/us-or/note.md`.

## Access probed (2026-12-10)

- **DEQ Your DEQ Online** is fully scriptable. The Angular portal calls a JSON service at ordeq-edms-service.govonlinesaas.com. The harvester signs in with the portal's built-in public inquiry user (from the portal's public script, not a person's credentials), searches air permits by name, lists the issued documents and downloads the PDF through `/Storage/GetAttachmentBytes/AirNEI/<id>/?token=<token>`. A normal fetch and a Chrome render show only the script shell, so the service was found by reading the app's script and watching its network calls.
- **Legacy DEQ air permit page** (`deqonline.deq.state.or.us/aq/aqpermitsonline`) answers a GET form and lists PDFs from before November 2024.
- **Public Utility Commission eDockets** is server-rendered with no login. The harvester lists the LC, UM, UE, UP and UI dockets and downloads the filings from edocs.puc.state.or.us.
- **Energy Facility Siting Council** project pages open as plain pages.
- **Local records**: CivicPlus agenda centers (Crook County, Prineville, Klamath County) and the Hillsboro CivicWeb folder tree for the Planning and Zoning Hearings Board are scripted. Index pages are read for Umatilla, Boardman, Hermiston, The Dalles, Wasco, Gilliam and the Morrow planning commission.
- **Berkeley Lab queue file** is read by `pull_queues.py --state OR` (20 requests to answer on 2026-12-10).
- **Resource plans**: PGE LC 88, PacifiCorp LC 85, Idaho Power LC 87, Avista, EWEB, Bonneville and the Council's draft Ninth Power Plan are listed in `irp_plans.json` and open.

## Human walls

- PGE, PacifiCorp, Idaho Power and Bonneville queue pages on OATI OASIS: a person lists every gas or oil request.
- Washington County and Hillsboro council agendas: Legistar's web API and calendar answer Akamai "Access Denied" to curl, the browser fingerprint and Chrome. The sweep searches by hand.
- Morrow County's meeting calendar, Columbia County, Deschutes County, Bend, Redmond, Madras and the Port of Morrow: no archive a script reaches.

## Leads to settle

- Carty: amendment 4 (solar and battery, not gas), PGE's UM 2274 waiver and the 2025 all-source request for proposals. The Boardman queue points.
- Klamath Cogeneration amendment 6 (525 or 535 MW): is it the existing plant's repower or a new unit?
- Data center engine fleets: Amazon Boardman permits 25-0007, 25-0059, 25-0067 and 25-0072 and others; STACK and QTS at Hillsboro; Prineville (07-0069-ST-01 and the Meta, Apple and Crusoe campuses); The Dalles; Hermiston. Sum each fleet and add at 50 MW.
- The Big River and Speedway energy facilities (not gas as far as read) and the Muddy Creek Energy Park.
- The cancelled Wind Chaser plant: confirm status and the 2020 start rule.

## Run order

1. Fresh pull and scope filter. `validation_report.py --state Oregon`, `assigned_comments.py`, `no_tracker.py`.
2. `python scopes/us-or/harvest_permits.py` (about 20 to 40 minutes, about 150 PDFs), `data_center_fleets.py --state Oregon`.
3. `python scopes/us-or/harvest_psc.py` (about 10 to 20 minutes), `pull_queues.py --state OR`, `python scopes/us-or/harvest_local.py` (up to an hour), `irp_plans.py --state Oregon`.
4. `access_check.py --scope us-or`, `access_ledger.py --scope us-or`, then briefs, sweep, assemble, gate as in `docs/workflows.md` section 2.

## Stage status

Stage A complete for Oregon on 2026-12-10: scope files written, 18 sources listed, 15 proven by script and 4 carry a human wall, offline tests pass. Stage B (the full harvest) has not run.
