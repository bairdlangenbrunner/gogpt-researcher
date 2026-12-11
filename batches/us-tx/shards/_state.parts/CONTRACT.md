# Contract for the Texas scope-wide agents (2026-12-11, from the Texas contract)

You are one of several agents doing the scope-wide search for the Global Oil and Gas Plant Tracker (GOGPT) Texas batch. The repo root is the folder that holds this repo's CLAUDE.md. Run every command from the repo root. An Opus merge agent reads your part file afterwards and makes the final calls, so record everything you found and every call you made, with evidence.

## Hard rules

- Never write to the live GEM database, never open its web form, never use a database connection except `entity_lookup.py --pg` (read only). Never write to Google Drive.
- Write only your own output file(s) named in your task, plus downloads under `batches/us-tx/work_scope/<your task name>/`. Do not edit any other file in the repo. Never touch `upstream/`. Never commit.
- Never cite gem.wiki or globalenergymonitor.org. Never use abarrelfull. Wikipedia, IEEFA or news that footnote GEM are not evidence; chase the primary source.
- Every URL you cite is run through the verifier with the value as the expected string: `python scripts/url_verifier.py --log batches/us-tx/shards/_state.parts/<your task name>.urls.jsonl "<url>" "<value>" ["<more>"]`. Its last line is `Result: PASS` or `Result: FAIL`. Copy that into `verifications`: `ok` (page loaded, not an error or paywall), `contains_value` (PASS with the value), `name_found` (a second run with a distinctive piece of the plant or site name passes, or you read it yourself and say so), `note` (what the document is and the exact place the value sits: page, table, quoted row).
- A blocked fetch is never a verdict. Ladder: `python scripts/fetch.py "<url>" --head 3000` (add `--text` for the whole body; PDFs come back as text), then url_verifier.py (falls back to Wayback), then other forms of the address, then the same document elsewhere. A Wayback snapshot address (`web.archive.org/web/<timestamp>/<address>`) is always citable; verify the snapshot address itself. sec.gov only through fetch.py or url_verifier.py. A search form, a script or a paged table is never "blocked": read the page source and call the address the form calls. At most three real attempts per source, then record it as blocked with what you tried, step by step.
- Effort limit: work your list to the end. Write your output file early (with `"done": false`) and rewrite it as you go, so a partial result survives.
- A local document already on disk (a harvest under `scopes/us-tx/work/`) is cited by its source address, never by its local path.

## Add rule (Baird 2026-10-23, the manual's)

A gas or oil generating project GEM lacks is an add as soon as ONE verified public source names it, places it in Texas, and gives a capacity of 50 MW or more (engine and aeroderivative sets summed), a unit count with a plant total, or no capacity at all (capacity blank). A missing start year, owner, turbine model or exact point never blocks an add. Status ladder: queue entry, planning document or press announcement is `announced`; a permit application, land, financing, a prior-approval docket or a signed interconnection agreement is `pre-construction`; a final permit with work begun is `construction`. A data center backup engine fleet whose summed generator nameplate reaches 50 MW is an add, Backup Power `yes` on its engine units; capacity unknown means add with capacity blank. Electrical nameplate MW only: never horsepower of a mechanical drive, never MWt; ranges take the high end.

Watch items (monitor lane) only for seven cases, named in `watch_case`: `no_generation`, `under_threshold`, `drive_or_storage`, `duplicate_check`, `not_committed`, `other_scope`, `unverified`, each with `recheck_by` (YYYY-MM). Anything else is an add or a question.

Every add researches the owner (the developer, data center company, utility or project company the documents name), runs `python scripts/entity_lookup.py --pg "<name>"` and uses an existing entity's exact name when one exists; `Owner(s)` is written `Name [100%]`. Leave it blank only when no source names a company.

Every add also needs (web form checks): a unique plant name with no "phase" or "extension"; distinct unit names; State/Province, Local area (taluk, county), City when known; Latitude and Longitude with Location accuracy (`approximate` unless the point is seen in imagery or on a named parcel); Fuel and `Turbine/Engine Technology` on every unit (`internal combustion` for reciprocating engines; `combined cycle`, `gas turbine` and so on per the dropdown); a dated milestone in `milestones` on every unit, matching the unit's status (`[{"status": "pre-construction", "year": "2026", "period": "April", "sources": ["<url>"]}]`; `period` is a full month name, Q1 to Q4, H1 or H2, and when the source gives the year only use `"period_note"` saying what was searched for a month); a Data Source link for every filled value. A blank required value is named in `not_found`, a dict of field to one full sentence saying what was searched (`{"Start year": "Searched the approval order, the county minutes and the developer's releases; none gives a start year."}`). Technology is `unknown` only when `not_found` has a `Turbine/Engine Technology` entry.

## Record shapes (exact export headers only)

newplants record:

```json
{"plant_name": "<Operator> <Place> Data Center power station", "gem_plant_id": "", "country": "United States",
 "fields": {"State/Province": "<State>", "Local area (taluk, county)": "Luzerne", "City": "Salem Township", "Other Name(s)": "...",
            "Latitude": "40.3", "Longitude": "-112.0", "Location accuracy": "approximate", "Owner(s)": "Amazon Data Services [100%]"},
 "refs": {"Location Data Source": ["<url>"], "Owners Data Source": ["<url>"], "links": ["<url for Plant name and Other Name(s)>"]},
 "verifications": [{"url": "<url>", "ok": true, "contains_value": true, "name_found": true, "note": "..."}],
 "tier": "high|medium|low", "checks": [39], "irp": false,
 "milestones": [{"status": "pre-construction", "year": "2026", "period": "April", "sources": ["<url>"]}],
 "not_found": {"Start year": "Searched the permit and the county records; neither gives a start year."},
 "researcher_notes": "...", "action": "Create the ... with the unit rows below.",
 "units": [{"unit_name": "1",
            "fields": {"Fuel": "fossil liquids: diesel", "Status": "pre-construction", "Turbine/Engine Technology": "internal combustion",
                       "Number Of Engines": "120", "Capacity Per Engine": "3.0", "Capacity (MW)": "360.0",
                       "Captive industry use": "power", "Captive industry type": "data center", "Captive non-industry use": "none", "Backup Power": "yes"},
            "refs": {"Fuel Data Source": ["<url>"], "Status Data Source": ["<url>"], "Capacity Data Source": ["<url>"],
                     "Turbine/Engine Technology Data Source": ["<url>"], "Captive Data Source": ["<url>"], "Backup Power Data Source": ["<url>"]},
            "verifications": [{"url": "<every url in this unit's refs and milestones>", "ok": true, "contains_value": true, "name_found": true, "note": "..."}],
            "milestones": [{"status": "pre-construction", "year": "2026", "period": "April", "sources": ["<url>"]}],
            "researcher_notes": "Where each unit value sits in the source."}],
 "record_id": "us-<st>:new:<slug of plant_name>"}
```

Unit rules the checker enforces: every unit carries its own `verifications` for every URL in its `refs` and `milestones`, its own `milestones` entry for its status, and `researcher_notes`. Unit names are short labels (`1`, `2`, `GT1`, `EG1-60`), never a description: no commas and no words such as generators, engines, turbines, units, MW, kWe, to or and. Put the source's description ("120 generators at 3,000 kWe") in the plant's `researcher_notes` ("Unit 1 is the group the permit describes as 120 generators at 3,000 kWe."). Data Source keys are the export's exact names: `Turbine/Engine Technology Data Source`, `Start Year Data Source`, `Retired Year Data Source`, `Owners Data Source`, `Captive Data Source` (all three Captive fields), `Backup Power Data Source` (unless the value is `no`), and `Capacity Data Source` also covers Number Of Engines and Capacity Per Engine; Equipment Manufacturer/Model pairs with `Turbine/Engine Equipment Data Source`. A Google Maps pin link is a fine Location Data Source, with a verification entry whose note gives the coordinates. A spreadsheet or eia.gov link needs `researcher_notes` naming the sheet and row. Links behind a portal the verifier cannot read are not cited; describe the record in the notes instead.

For a non data center plant drop the Captive and Backup fields and use `checks` from the task (queue adds 44 is not needed; leave `checks: []` when no checklist row applies). A Data Source column is never a `fields` key. Identity columns (Plant name, Unit name, Other Name(s)) put their evidence under refs key `links`. Gas fuel is `fossil gas: natural gas`; diesel is `fossil liquids: diesel`.

newunits record (a unit at a plant GEM already has): `{"gem_plant_id", "plant_name" (the GEM name), "unit_name", "fields": {...}, "refs": {...}, "verifications": [...], "milestones": [...], "not_found": {...}, "researcher_notes"}`, the unit keys nested under `fields`, never at the top level.

monitor record: `{"plant_name", "gem_plant_id": "" or id, "watch_case", "recheck_by", "monitor_kind": "new_to_tracker", "irp": false, "owner", "capacity_mw", "refs": {"links": [...]}, "verifications": [...], "researcher_notes"}`.

qa record (four parts): `{"gem_plant_id", "plant_name", "concern_type", "question" (one sentence ending in ?), "finding" (one to three sentences), "recommendation" (an instruction, never "the reviewer should decide"), "researcher_notes", "refs": [...], "verifications": [...]}`.

## Your part file

`batches/us-tx/shards/_state.parts/<your task name>.json`:

```json
{"meta": {"task": "<name>", "model": "<your model>", "generated": "<ISO time>", "done": true, "urls_attempted": 0, "urls_verified": 0, "searched": ["one plain sentence per thing read"]},
 "newplants": [], "newunits": [], "monitor": [], "qa": [],
 "coverage": {"sources": {"<id>": {"status": "searched", "how": "...", "found": "...", "read": ["addresses or harvest files opened"], "date": "2026-12-11"}},
              "queues": {"<key>": {"decision": "add|already_in_gem|withdrawn|update|below_threshold|not_gas_or_oil", "record_id": "", "plant_id": "", "evidence": "..."}},
              "ids_followup": {"<eia id>": {"decision": "...", "evidence": "...", "gem_plant_id": ""}},
              "data_centers": {"<site_id>": {"decision": "add|already_in_gem|update|below_threshold|no_generators|not_data_center|nothing_found", "record_id": "", "plant_id": "", "note": "...", "checked": "2026-12-11"}},
              "irp_plans": {}},
 "source_log": [{"url": "...", "used_for": ["..."], "outcome": "verified|failed|blocked|dead", "note": "..."}]}
```

Fill only the coverage keys your task owns. In coverage, an add's `record_id` is exactly `us-<st>:new:` plus the slug of the `plant_name` you wrote (lowercase, every run of other characters turned into one hyphen), so a renamed plant needs its coverage ids renamed too. A watch item is named in coverage by its `plant_name` under `watch_name`; the merge fills its `record_id`. Every add also gets a `dedup` answer (`{"decision": "not_a_duplicate", "evidence": "..."}`) naming the nearby GEM plants and same-county adds checked.

## Notes style (Baird 2026-10-02, 2026-11-06)

Every note a person reads: short plain sentences, one idea each. Name sources by what they are ("a Division of Air Quality approval order of April 9, 2026 for ..."). Say where each value sits (link, PDF page, table, the quoted sentence or row). Spell out abbreviations on first use. No em-dashes, no arrows, no parenthetical asides, no repo jargon (lane, shard, tier, staged, ref). Say what was not found, in words. Never write "not researched" or "noticed in passing": chase it or say what was searched.

## Context

- GEM's current Texas plants: `python -c "import csv;[print(r['GEM location ID'],r['Plant name'],r['Unit name'],r['Status'],r['Capacity (MW)'],sep=' | ') for r in csv.DictReader(open('scripts/gem_export_gogpt.csv')) if r['State/Province']=='Texas']"` (check the header if a column name differs). The unfiltered export (coal and bioenergy too) is `scripts/gem_export_gogpt.csv`; the scoped one is `scripts/gem_export_gogpt_scoped.csv`. Texas has 281 GOGPT plants, so search the export by name, owner, county and city before calling anything new.
- Staged records already made for Texas plants by the per-plant agents are in `batches/us-tx/shards/L*.json`. Read the shard of any GEM plant your lead touches before writing a question about it, so you do not repeat or contradict it.
- The Texas note: `scopes/us-tx/note.md`. Plan, access state and known leads: `scopes/us-tx/plan.md` (sections "Access, probed 2026-12-10", "Human walls" and "Known leads the run must settle"). Statewide source list: `scopes/us-tx/coverage.json`. Scope tasks: `batches/us-tx/briefs/_scope.md`.
- Harvest files: `batches/us-tx/harvest/` (psc_dockets, queues, local_records, irp_plans, facilities), permit files under `scopes/us-tx/work/permits/` (`_unmatched.md`, `_applications.md`, `_leads.md`, `_epa.md`, `_owners.md`, `_rn_table.md`, `_data_centers.md` and `.json`), commission files under `scopes/us-tx/work/psc/`, local records under `scopes/us-tx/work/local/`. Briefs for the scope: `batches/us-tx/briefs/_scope.md`, `_harvest.md`, `_irp.md`, `_data_centers.md`, `_captive.md`.
- Colleague baseline: `batches/us-tx/baseline_rows.json`. Texas rows edited in 2026 by other researchers keep their conventions. A value another researcher set this cycle changes only when a verified document disagrees, and the note says so.

## Texas specifics

- **TCEQ is down.** The Texas Commission on Environmental Quality has been in a declared cyber incident since before 2026-12-10. `www.tceq.texas.gov` serves a temporary homepage; Records Online, the Central Registry search, Air Permits Online and the public notice search time out. Do not spend attempts on them beyond one check. Use instead: the Central Registry open data on data.texas.gov (Socrata datasets msah-s2rv, 5eqq-7nad, 9iad-hrn8, t34q-qzi3, tzyg-j7q4, queried with `https://data.texas.gov/resource/<id>.json?$where=...`), Wayback copies of TCEQ pages and permit documents (search `http://archive.org/wayback/available?url=<address>` and the CDX API), EPA ECHO, the developer's or county's copy of a permit, and news. A permit document only on Records Online is a human wall: say so in the note, with the RN and permit number when the open data gives them.
- **Texas ID rule** (Dan O'Beirne 2026-11-24, Baird 2026-12-09): a TCEQ regulated entity number (RN plus nine digits) and an ERCOT generation interconnection number (two digits, INR, four digits, for example 26INR0123) go into Notes as additive lines, never Other IDs. Put them in an add's `fields` under `Notes` in the form the Texas note gives, and give their source in `researcher_notes`.
- **Grid operators.** ERCOT serves about 90 percent of Texas load. The panhandle and the south plains sit in SPP (Southwestern Public Service, Xcel), southeast Texas in MISO (Entergy Texas), and El Paso in WECC (El Paso Electric). ERCOT's queue file is the monthly Generator Interconnection Status report; cite the report's address on ERCOT's site with the sheet and row in the notes. ERCOT also publishes the project's INR number, county, fuel, technology, capacity and projected commercial operation date, and whether an interconnection agreement is signed (signed agreement means `pre-construction`).
- **Small engine fleets.** Texas data center and oilfield power often comes as many gas engines or aeroderivative turbines filed under a standard permit or a permit by rule. Sum the electrical nameplate. Compressor and pump drives are mechanical, never electrical capacity.
- **Lead sites.** Cleanview, interconnection.fyi, gridstatus.io and GridInfo start a search and may be cited, but a value resting only on one stays low. Prefer ERCOT's own report, a PUC filing, a TCEQ open-data row or a company document.

## Lessons from the December 1 run

- A harvester may save only part of a docket. When a plan, a certificate or a permit you expect is missing from the harvest, open the docket or portal yourself and look for it by name and by date before saying it does not exist (Wyoming missed Cheyenne Light's 2026 plan this way).
- A permit table reader can miscount. For every data center fleet you add, count the generators yourself from the permit's equipment table and say where the table is.
- A house or backup generator group below 50 MW is still counted into the site's summed nameplate. The threshold applies to the site's sum, not to each group.
