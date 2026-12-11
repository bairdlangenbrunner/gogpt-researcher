# Washington update plan

Washington is a full-state update for Amalia Llano's review page, set up on 2026-12-10 on the Georgia and West Virginia pattern (`scopes/us-ga/plan.md`, `scopes/us-wv/plan.md`). Scope tag `us-wa`. This plan records what the setup found. The run itself follows the Update SOP.

## What the export shows (2026-12-10 pull)

The scoped export holds 20 unit rows at 15 plants: 19 operating, 1 announced (Centralia Power Plant Unit 2, 700 MW). Plants: Centralia, Chehalis generating facility (593 MW, now Portland General Electric), Encogeneration, Ferndale generating station, Frederickson Power and Frederickson (two plants), Fredonia (four units), Goldendale, Grays Harbor energy facility (715 MW), HF Sinclair Puget Sound Refining, Mint Farm, Northeast (WA), River Road, Sumas and Whitehorn (two units). Amalia edited Centralia Unit 2, Chehalis CC1, Fredonia 1 to 4 and Northeast 1 in September 2026 (`batches/us-wa/baseline_rows.json`).

There are no plants in development in the database. The adds will come from the leads below.

## State context

See `note.md`: the Bonneville system, Energy Facility Site Evaluation Council, Ecology and the local clean air agencies, and the Utilities and Transportation Commission.

## Access probed 2026-12-10

Every entry in `coverage.json` was opened by `access_check.py`; the ledger is `access_ledger.md` and every attempt is in `access_attempts.jsonl`. What works without a login:

- Ecology Facility/Site register, data center page, comment notices (all readable, the register by a paged form).
- Southwest agency permit search (POST with a warm cookie), and the notice pages of the Puget Sound, Spokane, Benton, Northwest, Olympic Region and Yakima agencies.
- UTC docket list and docsets, EFSEC facility and document search (Chehalis has 47 documents).
- BPA's interconnection queue workbook (1,475 rows, current to 2026-12-10), Seattle City Light's queue PDF, the Berkeley Lab file.
- Quincy and Pasco CivicWeb, and the agenda pages of Grant, Yakima, Klickitat, Chelan, Benton, Centralia, Richland and Wenatchee.

## Human walls

- Puget Sound Energy, Avista and PacifiCorp queue tables on OATI OASIS load only in a browser. A person exports each. The Berkeley Lab file covers them through 2025-12-24.
- Chelan PUD's website answered 522 on every route (fetch ladder, full Chrome load, Wayback). Retry before reading its 2025 plan.
- Douglas County, Moses Lake, East Wenatchee and Franklin County records could not be opened by a script (522, no reply, 404). A person opens the agenda archive and searches for the plant or lead in that town.
- The newest plans of Douglas, Cowlitz, Franklin, Grays Harbor, Lewis and Klickitat PUDs were not found by search.

## Leads to settle

- **VoltaGrid at Vantage Quincy.** A gas prime power plant to serve the Vantage campus. KUOW (2026-07-30) says VoltaGrid withdrew its Ecology application after more than 500 comments. Find the application and the withdrawal on Ecology's notice list, and check whether a Grant PUD site was later used for 14 gas generators. KUOW also reports a 14 generator project on Grant PUD land in Quincy was canceled. Decide whether either is an add or only a note.
- **Sabey Intergate Quincy.** Permitted for up to 109 generators. Building E adds 13 diesel generators (approval order 26AQ-E016, comment closed 2025-12-14). Sum the fleet and check the threshold.
- **Other Quincy and Wenatchee fleets.** Vantage (Caterpillar 3516E engines), CyrusOne, H5, Microsoft Columbia (25AQ-E009) and MWH, NTT, Oath, and the Wenatchee and East Wenatchee campuses. `data_center_fleets.py` sums each one from the harvest.
- **Moses Lake, Pasco, Tukwila and Seattle, Cle Elum and Olympia** sites on the Ecology data center page.
- **Centralia Unit 2 gas conversion.** Amalia set the announced row in September. Look for the Ecology air permit application, the TransAlta and Puget Sound Energy agreement and the UTC filings.
- **Chehalis generating facility.** Title V operating permit renewal draft with a comment period in November 2026 (EFSEC node 111). Confirm the owner now shown (Portland General Electric).
- **Puget Sound Energy.** The 2026 request for proposals (UTC docket 260073), the PSE-152 gas project (188 MW, Whatcom County, from a third party tracker, confirm on OASIS), queue 113 (218.78 MW, Lewis County, suspended), and the LNG Tacoma permit change notice.
- **Resource plans.** Avista 2025, PacifiCorp 2025, Seattle City Light 2026, Tacoma Power 2026 (recommends no new supply), Snohomish 2025, Grant 2026, Clark 2026 progress report, Benton 2026 and the Northwest Council draft Ninth Plan are listed in `irp_plans.json`.
- **BPA queue.** 71 Washington generator rows with gas, oil, other or no fuel, and 28 large line and load requests (`harvest_bpa_queue.py`).

## The run

Harvest order for the full run: `harvest_permits.py` (about 5 to 10 minutes), `harvest_bpa_queue.py` (under a minute), `harvest_psc.py` (about 20 to 40 minutes with the PDFs), `harvest_local.py` (about 20 to 40 minutes), then the shared steps in the checklist.
