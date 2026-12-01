# Finish notes for the 2026-12-01 run (shared-file lines to apply at the end)

## Arizona Stage A (agent done, 30 tests pass, access 12 of 15 proven, 3 human walls)
- site_access.md and work/fetch_routes.json: azdeq.gov, legacy.azdeq.gov, megasearch.azdeq.gov cf_impersonate (MegaSearch also cf_clearance); pinal.gov, maricopa.gov, air.azdeq.gov cf_impersonate; pima.gov rendered page load; efiling.azcc.gov plain curl, JSON at /api/edocket/docket/<numeric id>; docket.images.azcc.gov plain curl, /<imageNumber>.pdf.
- irp_sheet.py ALIASES: "tuscon electric power": ["tucson electric power"], "unisource energy services": ["uns electric", "unisource energy"]. Check the gate first; owners_unlisted is answered in scopes/us-az/irp_plans.json, the alias only fixes sheet matching.
- Stage B: re-run harvest_local for Maricopa County and Navajo (0 documents and address warnings in the last run); run irp_plans.py on scopes/us-az/irp_plans.json.

## Utah Stage A
- site_access and fetch_routes: daqpermitting.utah.gov plain requests, POST /ajax_report_data with csrf; psc.utah.gov curl 403, use fetch_page, WP JSON 40 per page; pscdocs.utah.gov plain GET; www.utah.gov/pmn POST search with csrf; deq.utah.gov fetch.py.
- Stage C: add 13 owners to scopes/us-ut/irp_plans.json under utilities or not_planners (Bridger Valley, Dixie Power, Garkane, Moon Lake, Mt. Wheeler cooperatives; Creekstone, Will-Power OH, Enyo, Mosida, BrightNight, NEVCO project companies).

## Virginia
- site_access.md row for the SCC: document endpoints work at /docketsearch/DOCS/<File> with ! written as %21.

## Wyoming Stage A (agent done, 17 tests pass, access 23 of 24, OASIS queue human wall)
- fetch_routes and site_access: openair.wyo.gov session plain; dms.wyo.gov (dms.psc.wyo.gov dead); www.cheyennecity.org cf_impersonate; cheyenne.granicus.com plain; blackhillsenergy.com blocked on every route including real Chrome (try Wayback for the 2023 Black Hills plan in Stage B); laramiecounty.com dead, use Legistar.
- Stage B: confirm the PSC docket numbers marked "to confirm" in scopes/us-wy/irp_plans.json (PacifiCorp 2025, Black Hills 20003 and 30026); open the two Basin Electric plan links and the Black Hills South Dakota plans; fix the Tri-State and Gillette dates from the documents.
- The Google Sheets entries prove only Google sign-in; access_check should use the work gws route for them. Check how other scopes mark these before changing the checker.
- irp_sheet names used: "PacifiCorp / Rocky Mountain Power", "Idaho Power", "Black Hills Energy", "Basin Electric", "Tri-State"; check against the US IRPs tab when irp_sheet.py runs.

## data_center_fleets.py sums (Virginia)
- dc_group1, dc_group2 and dc_group6 all found the harvest's engine counts and MW sums wrong for many permits (examples: Aligned IAD03 51 engines and 149 MW against 50 and 146 by hand; DCA-51 3 MW against 44.5; Vantage VA1 2 engines against 38 MW; Scout 198 against 272). The sums count only the newly permitted set or misread the equipment table. Look at the parser in scripts/data_center_fleets.py (Virginia permit table reader) and add a test from one of these permits before the next state.
