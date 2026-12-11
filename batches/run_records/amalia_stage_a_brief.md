# Stage A brief for the Amalia run (one agent per state)

You build one US state's sources for the GOGPT research run in `notes/amalia_states_run_plan_2026-12-09.md`. Read that plan, `CLAUDE.md`, and the state's `scopes/<tag>/plan.md` if one exists. Your state, tag and any extra notes are in the prompt that sent you here.

## What to deliver, all under `scopes/<tag>/`, `tests/` and `tests/fixtures/harvest_<st>/`

1. `plan.md` (if none exists) in the shape of `scopes/us-ga/plan.md`: what the export shows, state context, access probed, human walls, leads to settle. If one exists, update its "Access" and "Human walls" sections with what you found and add a "Stage status" line.
2. `note.md`: the state note inlined into every brief (model: `scopes/us-wv/note.md`, `scopes/us-mn/note.md`). Keep an existing one; add to it.
3. `coverage.json`: every statewide source the research must search, with `role` entries for `permit_record` (the complete permit record system, searched by name for every plant and lead), `permit_notices`, `local_records` (city, county and township agendas, minutes, packets, staff reports, rezonings, special use permits, development agreements, tax abatements), commission dockets, queues and plans. Each entry carries a `proof` block that `scripts/access_check.py` can check (see its docstring). Model: `scopes/us-wv/coverage.json`, `scopes/us-nj/coverage.json`.
4. `queues.json` for `scripts/pull_queues.py` (model: `scopes/us-ar/queues.json`, `scopes/us-wv/queues.json`; MISO, SPP and PJM readers exist; for a market with no reader say so and name the public file to read by hand).
5. `irp_plans.json`: every utility, cooperative, municipal utility, agency and system planner's newest resource plan, found by a very comprehensive search. Model: `scopes/us-wv/irp_plans.json`. Planners only; co-owners go in `not_planners`.
6. Harvesters: `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py` built on `scripts/harvest_lib.py`, each calling `harvest_lib.log_download` after every save. Models: `scopes/us-wv/`, `scopes/us-mn/` (including `mn_browser.py` for a site that only opens in real Chrome), `scopes/us-nj/`. Their outputs must load in the downstream readers: `scripts/build_state_brief.py` (permit index, commission cases, local records) and `scripts/data_center_fleets.py` (facility list). Warda's run lost time when Arkansas and California wrote their own shapes; write the shared shapes and prove they load with an offline rebuild.
7. Offline tests on saved sample pages: `tests/test_harvest_permits_<state>.py`, `tests/test_harvest_psc_<state>.py`, `tests/test_harvest_local_<state>.py`. The full suite (`python3 -m pytest tests -q`) must pass. Your module names must not clash with other states' when loaded in one run (West Virginia's local records script once overwrote Arizona's lead patterns).
8. Run `python3 scripts/access_check.py --scope <tag>` and fix until every entry is proven or carries a `human_wall` sentence that says what a person must do.

## Access: be relentless

Baird's standing rule: assume every source is reachable. A search form, a session, a paged table or a JavaScript portal is never "blocked": script it. Before you give up on any source, try every route that applies, and record each attempt:

1. `python3 scripts/fetch.py <url> --head 2000` (curl, browser fingerprint, Chrome clearance cookie), then `--render` (full Chrome load).
2. Host variants: `www.` and bare, `http` and `https`, trailing slash, the canonical address from a web search, print views.
3. The site's own machinery: the JSON or XHR call the page makes (read the page's scripts), an API, RSS, sitemap, bulk download, a direct document address built from the naming pattern.
4. A scripted harvester, up to three real attempts with different routes.
5. Archives: Wayback CDX for the exact address and the prefix (`http://web.archive.org/cdx/search/cdx?url=<prefix>*&output=json&limit=50`), and archive.today.
6. Another copy: EPA (ECHO, regional permit pages), FERC eLibrary, EIA, the grid operator, the utility's own site, the county or city site, a news story that attaches the document, a filing that quotes it.

Record every attempt, success or failure, one JSON object per line, in `scopes/<tag>/access_attempts.jsonl`:

    {"date": "2026-12-10T09:12:00-05:00", "source_id": "<coverage id or a short name>", "url": "...", "route": "fetch_ladder|render|host_variant|site_api|harvester|wayback|archive_today|other_copy|search", "result": "ok|partial|fail", "detail": "one plain sentence: what came back, or why it failed", "by": "stage-a <tag>"}

The access ledger script (`scripts/access_ledger.py`, being built in parallel) reads this file. A source given up on without every applicable route in this file will fail the new `access-ledger` gate.

## Shared files: do not edit, return patches

Do not edit `work/fetch_routes.json`, `docs/reference/site_access.md`, `scripts/irp_sheet.py` (aliases), `scripts/*.py` in general, or another state's folder. Return the lines to add in your final report; the main loop applies them. Other agents are building other states at the same time.

## Limits

- One Chrome at a time is shared by every agent on this machine. If a Chrome step waits on a lock, move on and come back.
- Cap a full harvest test run at about an hour; the main loop runs the full harvest afterwards.
- Do not run the per-plant sweep, write staging, publish anything, commit, push, or write to Google Drive or the GEM database.
- Disk is tight (about 40 GB free). Keep downloads under `scopes/<tag>/work/`, which is gitignored.

## Final report (your last message, plain language, short)

1. Sources: how many in `coverage.json`, how many proven by `access_check.py`, and each wall with the routes tried.
2. Harvesters built and what a full run will fetch, with an estimated run time.
3. Leads found while probing (projects, data center sites, plans) that the research must settle.
4. Patches for shared files, as exact lines.
5. Test result (count passed).
