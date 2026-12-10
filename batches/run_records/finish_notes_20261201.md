# Finish notes for the 2026-12-01 run (shared-file lines to apply at the end)

Every item below was applied or settled on 2026-12-02; the status line under each section says how. The run report is `autonomous_run_20261201.md`.

## Arizona Stage A (agent done, 30 tests pass, access 12 of 15 proven, 3 human walls)
- Status 2026-12-02: site access rows, routes and aliases added. Maricopa County had been reread in the run (120 documents); Navajo County posts nothing after 2024 online and is listed for a records request. The plans were indexed and read in the run.
- site_access.md and work/fetch_routes.json: azdeq.gov, legacy.azdeq.gov, megasearch.azdeq.gov cf_impersonate (MegaSearch also cf_clearance); pinal.gov, maricopa.gov, air.azdeq.gov cf_impersonate; pima.gov rendered page load; efiling.azcc.gov plain curl, JSON at /api/edocket/docket/<numeric id>; docket.images.azcc.gov plain curl, /<imageNumber>.pdf.
- irp_sheet.py ALIASES: "tuscon electric power": ["tucson electric power"], "unisource energy services": ["uns electric", "unisource energy"]. Check the gate first; owners_unlisted is answered in scopes/us-az/irp_plans.json, the alias only fixes sheet matching.
- Stage B: re-run harvest_local for Maricopa County and Navajo (0 documents and address warnings in the last run); run irp_plans.py on scopes/us-az/irp_plans.json.

## Utah Stage A
- Status 2026-12-02: site access row added; the 13 owners were already listed as not planners. The county records harvest never wrote its output on 2026-12-01; it was rerun, read in full on 2026-12-02, and its follow-on is in packet `gogpt_batch_20261202_1950_ET_us-ut_update`.
- site_access and fetch_routes: daqpermitting.utah.gov plain requests, POST /ajax_report_data with csrf; psc.utah.gov curl 403, use fetch_page, WP JSON 40 per page; pscdocs.utah.gov plain GET; www.utah.gov/pmn POST search with csrf; deq.utah.gov fetch.py.
- Stage C: add 13 owners to scopes/us-ut/irp_plans.json under utilities or not_planners (Bridger Valley, Dixie Power, Garkane, Moon Lake, Mt. Wheeler cooperatives; Creekstone, Will-Power OH, Enyo, Mosida, BrightNight, NEVCO project companies).

## Virginia
- Status 2026-12-02: site access row added.
- site_access.md row for the SCC: document endpoints work at /docketsearch/DOCS/<File> with ! written as %21.

## Wyoming Stage A (agent done, 17 tests pass, access 23 of 24, OASIS queue human wall)
- Status 2026-12-02: site access rows added; dockets and dates confirmed from the documents (Basin's case 25-0086 is a siting application, not a plan); the Cheyenne Light 2026 plan was found in docket 20003-275-EA-26 and read; the Google Sheets entries now name the real sheets, which access_check already reads through the work profile.
- fetch_routes and site_access: openair.wyo.gov session plain; dms.wyo.gov (dms.psc.wyo.gov dead); www.cheyennecity.org cf_impersonate; cheyenne.granicus.com plain; blackhillsenergy.com blocked on every route including real Chrome (try Wayback for the 2023 Black Hills plan in Stage B); laramiecounty.com dead, use Legistar.
- Stage B: confirm the PSC docket numbers marked "to confirm" in scopes/us-wy/irp_plans.json (PacifiCorp 2025, Black Hills 20003 and 30026); open the two Basin Electric plan links and the Black Hills South Dakota plans; fix the Tri-State and Gillette dates from the documents.
- The Google Sheets entries prove only Google sign-in; access_check should use the work gws route for them. Check how other scopes mark these before changing the checker.
- irp_sheet names used: "PacifiCorp / Rocky Mountain Power", "Idaho Power", "Black Hills Energy", "Basin Electric", "Tri-State"; check against the US IRPs tab when irp_sheet.py runs.

## data_center_fleets.py sums (Virginia), fixed 2026-12-02
- Status 2026-12-02: rerun done; every disagreement with the batch hand-counted and three sites corrected (see `scopes/us-va/plan.md`, Engine totals to recheck).
- dc_group1, dc_group2 and dc_group6 all found the harvest's engine counts and MW sums wrong for many permits (examples: Aligned IAD03 51 engines and 149 MW against 50 and 146 by hand; DCA-51 3 MW against 44.5; Vantage VA1 2 engines against 38 MW; Scout 198 against 272).
- Fixed in the Virginia table reader: it now reads 42 of the 43 permits the agents recounted exactly. The 43rd, Stack NVA06A (74269), and Vantage 74171, Amazon IAD-180 (74323), IAD-870 (74329) and QTS Manassas (74161) differ from the agents' figures on purpose: the permits give de-rated or limited ratings, and the reader keeps nameplate (manual M603). The staged records that used the lower figures are a few tenths of a megawatt low; check them in review.
- Still read wrong, before and after the fix, all above 50 MW either way: Title V permits that list one row per engine (73370-13, 73670-14), the long multi-building 73370-12, and tables that put a bare "(14)" count inside the reference column (73946), plus a few megawatts off on 74189 and 74216. These need a separate reader for one-row-per-engine permits; until then the batch agent recounts them by hand.
- The Virginia _data_centers.json was built before the fix. Re-run data_center_fleets.py --state Virginia before the follow-on Virginia batch.

## Virginia local records rerun (committed 4d5bd55)
- Status 2026-12-02: the added records were read by a follow-on agent; two adds, one watch item, three questions, Cumberland confirmed as the same project.
- The fixed readers now list documents for Greensville County (151), Town of Warrenton (278), Town of Strasburg (323), City of Chesapeake (123) and Hanover County (147, all pages), and the EnerGov land use modules no longer refuse the search. The Virginia batch agents read the earlier, shorter harvest. A follow-on Virginia batch should read the "Records that name a lead" and "Other power or data center mentions" sections of batches/us-va/harvest/local_records.md for these bodies. One example: Cumberland County minutes of May 5 and May 12, 2026 authorize talks with Dominion Energy Virginia on "the location of a power generating facility in Cumberland" (Cumberland Energy Center is already in GEM, L100001080156; check it is the same project).
- Email addresses from the documents are replaced with "[email removed]" in both files. harvest_lib.sentences now does this for every harvester (0617eb1); quotes written before that commit in other scopes may still carry addresses, so grep before committing a harvest file.
