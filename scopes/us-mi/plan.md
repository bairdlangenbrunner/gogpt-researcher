# Michigan update batch plan (Q4 2026)

Drafted 2026-10-23. Scope `us-mi`, all 32 plants (61 units in the 2026-10-23 10:33 export; the roster row says 60). Built the same way as the Mississippi plan (`scopes/us-ms/plan.md`) and on the same lessons from Kansas and Illinois. Checked against the export only so far; the Editing Manual, kickoff doc, United States data guide, QC/Country checklist tab and possible-updates sheet are read in step A.

## Decisions (Baird 2026-10-23)

- Amalia Llano finished her own Michigan pass on 2026-10-23. This batch is a full update of every plant and unit on a fresh pull taken after her edits, to find what she has not caught yet. Her edits are the starting point, not something to redo.
- Michigan goes on the shared review page for Amalia, https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL.
- Queue tooling: a new `pull_queues.py --state MI` that takes the state as an argument (MISO plus PJM), so later states reuse it. `scopes/us-ms/pull_queues_mississippi.py` and its Mississippi output stay as they are.
- Models: same split as Mississippi. Sonnet for the per-plant sweep and scripted harvesting, Opus for the statewide agent and the second location look, the main loop for gate and merge calls.

## What the export already shows

- Status mix: 6 pre-construction, 1 construction, 1 mothballed, 53 operating. No announced, shelved or cancelled units.
- Possible duplicate: "48th Street power station" (L100000401789, unit 9, 84 MW, 2000, City of Holland) and "491 E 48th Street power station" (L100000409227, unit 9, 83.5 MW, 2000, City of Holland). Run the upstream duplicate scan and settle it first; a merge is a web form fix for a person.
- Midland Cogeneration Venture unit 2 is a 380 MW fuel oil unit marked mothballed, last touched December 2023. Unit 1 is 1849 MW combined cycle. Check the mothball date (tracked from 2020 only) and whether unit 2 still exists.
- Dan E Karn units 3 and 4 (693 and 710 MW steam, Consumers Energy) have a planned retirement of 2031. Check it against the newest Consumers Energy resource plan.
- Belle River: the coal to gas conversion is already in the database as timepoint 2 units (unit 1 operating on gas from 2026, unit 2 in construction). Check the conversion fields pair up on the coal side (row 12) and that unit 2's coal row still says operating with a 2026 planned retirement.
- New since the last cycle and all marked approximate location: Bay County (450 MW), Genesee County (900 MW), Handy Township (1400 MW, DTE) and Milan Township (700 MW, DTE). Technology is unknown on Bay County and Genesee County. These four are the location step's whole list (rows 25, 42). The IRP box is yes on three of them; Milan Township says no, check it (rows 34, 37).
- MEC North and MEC South (500 MW each, Development Partners Group, 2034, Siemens H class) were last edited by Dan O'Beirne on 2026-08-04. Confirm with a primary source; the owner looks like a single-purpose developer.
- Turbine make and model is blank on 58 of 61 rows (row 15). This is the biggest fill job.
- No unit has a Latest Activity entry.
- Other IDs (unit) is blank on 5 rows: the four new plants and the Delta RICE set (row 38). `match_ids.py` should cover them.
- 30 of 61 rows were last touched in October 2021. Operating units come after the priority work.
- Ownership to check, from memory, not yet verified: Consumers Energy may now own New Covert (listed as New Covert Generating Co LLC), and the Dearborn Industrial Generation owner should be checked against EIA-860.
- Coal side, from the unfiltered export: Campbell, Monroe, Karn 1 and 2, Presque Isle, Eckert, Erickson, Shiras, River Rouge, Harbor Beach, Marysville, Cobb, Endicott and the cancelled Karn/Weadock expansion. Watch Campbell and Monroe for gas replacements or conversions, and check the Escanaba mill's gas share (rows 12, 13).
- Grid: most of the Lower Peninsula is MISO Zone 7 (DTE Electric, Consumers Energy), the Upper Peninsula is MISO Zone 2 (Upper Michigan Energy Resources, UPPCO, Marquette), and the southwest corner is in PJM through Indiana Michigan Power. Check which plants sit in PJM (Indeck Niles and New Covert are the likely ones). The United States research tab needs a Michigan line that names both markets (row 35).

## Guardrails (already built for Mississippi, carried over)

1. Statewide coverage gate. Write `scopes/us-mi/coverage.json` before the sweep. Sources: EGLE Air Quality Division permits to install and the MiEnviro portal, Michigan Public Service Commission electronic dockets (DTE Electric and Consumers Energy integrated resource plans and certificates of necessity, Wolverine Power, Michigan Public Power Agency and Lansing Board of Water and Light filings), the MISO queue and ERAS entries, the PJM queue for southwest Michigan, EIA-860M and EIA-860, the DTE, Consumers Energy, Wolverine and Upper Michigan Energy Resources newsrooms, the possible-updates sheet, the captive LNG sheet (likely nothing for Michigan) and data center campuses (Saline Township and any others with on-site gas, watch list only).
2. Existing-link check before the sweep (`check_existing_links.py --state Michigan`).
3. Chase gate, lead-site rule, two-publisher rule for status changes, every missing EIA plant a named brief task. No changes needed.

## New tooling

1. `scopes/us-mi/harvest_permits.py`. Scout EGLE first: the MiEnviro portal, the older permit to install search and the Air Quality Division public notice pages. Script whatever search form or paged table the portal uses and read every document for each GEM plant and every unmatched power or data center facility. Write the unmatched list for the coverage entry, as Mississippi does.
2. `scopes/us-mi/harvest_psc.py`. Scout the Commission's docket site and script its search. Priority dockets: the current DTE Electric and Consumers Energy resource plans and any certificate of necessity cases for the four new plants.
3. `pull_queues.py --state MI`, built from `scopes/us-ms/pull_queues_mississippi.py` (MISO JSON plus the PJM queue file), with the state's utilities and markets as settings rather than hard-coded.
4. Tests for each, following the Mississippi tests.

## The run

A. Start. Assignment set to in progress (person). Fresh pull, `pull_gem_db.py --map-only`, `scope_filter.py`, `export_to_dump.py`. Then `validation_report.py --state Michigan` (row 7), `assigned_comments.py --state Michigan`, `no_tracker.py --state Michigan` (row 56), `worklist.py`, the four upstream scans (the duplicate scan settles 48th Street), `irp_sheet.py --state Michigan` (row 34), `captive_lng.py --state Michigan` (rows 6, 39, 44), `match_ids.py --state Michigan` (row 38), `location_candidates.py`. Draft `scopes/us-mi/note.md` with the grid structure and the regulators (rows 29, 35, 36).

B. Harvest. Start the EGLE harvester first, since it will be slow. Then the Commission harvester, the queue pull and `check_existing_links.py --state Michigan`, plus EIA-860M and EIA-860.

C. Briefs and sweep. `build_state_brief.py --scope all` with `--validation --irp --captive --ids --location --existing-links ../batches/us-mi/existing_links.json --harvest ../batches/us-mi/harvest`. Brief tasks: the 48th Street duplicate, Midland unit 2, Karn 3 and 4 retirement year, the Belle River coal side, technology for Bay County and Genesee County, MEC North and South, owners at New Covert and Dearborn, turbine make and model on every unit (row 15), Latest Activity, 2026 scheduled events and the December rule, retirements and planned retirements (rows 21 to 23). Sweep order: in development, planned retirements, mothballed, then the operating fleet.

D. Statewide agent on Opus. Newly announced projects (row 51), especially utility plants named in the DTE and Consumers Energy plans and queue entries in MISO and PJM; data centers to the watch list only (row 39); the `match_ids.py` leftovers; the Campbell and Monroe replacement checks.

E. Assemble and gate. `assemble_state.py`, `qc_checks.py --staged` with zero errors, `state_gate.py` with every gate, `access_audit.py --retry`, `validation_report.py --closeout` must print CLOSE-OUT CLEAN (row 54), last-minute status pass (rows 49, 50).

F. Deliverables. `build_review_package.py --irp` for the actions and evidence pair, then add Michigan to the shared review page for Amalia.

G. Drafts for a person, never written to Drive by the repo: research status per unit (row 53), columns M and N time estimate (row 30), the United States research tab line for Michigan (row 35), possible-updates notes (rows 31, 55), the Q4 2026 country tips row, IRP Notes lines (row 37), the "used AI" tick (row 52).

## Stage status

Stage A rebuilt 2026-12-10 for the Amalia run (the October scripts and staging are kept; this brings the scope up to today's rules). Built or updated: `coverage.json` (25 sources, 25 proven by `access_check.py`, the proof is in `batches/us-mi/access_proof.json`), `queues.json` (checked against `scripts/pull_queues.py`, known patterns added for the four new plants, MEC and Dearborn), `irp_plans.json` (13 planners, 9 with documents, 6 owners in `not_planners`), `mi_lib.py` and `harvest_local.py` (new: CivicClerk, eScribe, Legistar and township index readers), `harvest_permits.py` (now saves each document's text under `work/permits/docs/` and logs it with `harvest_lib.log_download`), the existing `harvest_psc.py` (already logged downloads), `access_attempts.jsonl` (34 attempts) and tests (`tests/test_harvest_local_michigan.py`, and a new test in `tests/test_harvest_permits_michigan.py`). Not run in full: the three harvesters (see "What a full run fetches"). The October staging under `batches/us-mi/staging/` is untouched.

## Access, probed 2026-12-10

Every attempt is in `scopes/us-mi/access_attempts.jsonl`.

- **EGLE MiEnviro**: the Map Explorer (`/nsite/ss/explorersites`, a POST that needs a `Referer` header) and the public notice list answer JSON with no login. The `ncore` site search, permit list and document list answer 401. `harvest_permits.py` reads the first two and every document by a plain GET of `/ncore/downloadpdf/<id>`.
- **EGLE file server** (`www.egle.state.mi.us/aps/downloads/`): open. The Active PTI list (2.6 MB) and the three notice lists load by plain curl; Wayback holds the older copies.
- **MPSC E-Dockets** (`mi-psc.my.site.com`): open to the site's own Aura calls and a plain GET of each filing. `harvest_psc.py` read 2,004 cases opened since 2019 in October; 109 were generation cases.
- **Queues**: MISO's JSON and PJM's two XML files open. Queue settings carry over; new patterns are in `queues.json`.
- **Local records**: CivicClerk answers an open JSON call for Washtenaw, St. Clair, Monroe, Calhoun, Eaton, Van Buren, Cass, Kalamazoo, Oakland, Macomb and Lenawee counties and the cities of Marquette, Jackson, Lansing, Marshall, Midland and Bay City. Livingston County is on eScribe (a calendar POST). Genesee County and Detroit are on Legistar (the Web API needs a browser User-Agent and an `Accept: application/json` header). Hampton, Thetford, Handy, Milan and Saline townships and Bay County post files on their own sites. Corrected addresses: `hamptontownshipmi.gov`, `thetfordtwpmi.gov`, `baycountymi.gov`, `chinatwp.net`, `milivcounty.gov`, `mpower.org` (the Michigan Public Power Agency).
- **Resource plans**: the MPSC copies of the Consumers (U-22127) and DTE (U-22168) 2026 plans are open; Lansing BWL, Holland BPW and Zeeland BPW post theirs on their own sites. Wolverine, MPPA and Marquette BLP have no public plan document that was found.

## Human walls

Each is a `human_wall` or `gap` sentence in `coverage.json`. No script signs in with Baird's credentials.

- **MiEnviro documents behind the portal sign-in**: a person asks the EGLE Air Quality Division for any permit document that exists only there.
- **China Township**: minutes sit in a Documents-On-Demand tree with a Cloudflare Turnstile script. Tried: the fetch ladder (a page shell with no file list), a render (same shell), the page's script (no data address named), Wayback (empty). A person asks the clerk.
- **Howell Township, Fowlerville, Wayne County, Allegan County, Holland BPW packets**: no site found, a timeout, a 403 and a CivicWeb file tree. A person emails the clerks.
- **Press that blocks scripts** (mlive.com 403, freep.com 402): read through the full ladder and Wayback first.

## What a full run fetches

- `harvest_permits.py`: the MiEnviro site list (about 500 power and data center sites by code and name), each kept site's profile and key documents, the three AQD lists and their Wayback copies (about 15 copies each). Estimate 60 to 90 minutes.
- `harvest_psc.py`: the case list since 2022, the generation cases and their filings (about 430 filings in October). Estimate 40 to 60 minutes.
- `harvest_local.py`: 25 CivicClerk, eScribe and Legistar bodies and 7 township and county sites, up to 30 files each (`--max-files`). Estimate 30 to 45 minutes.

## Baseline: units Amalia Llano edited this cycle

From `batches/us-mi/baseline_rows.json` (13 unit rows on 12 plants, all last updated 2026-10-22 or 2026-10-23, per the Q4 baseline rule). A value she set changes only when a verified document disagrees, and the card says so: 491 E 48th Street unit 9, A.J. Mihm IC, Bay County 1, Belle River units 1 and 2 timepoint 2, Delta energy park RICE set, F.D. Kuester IC, Genesee County 1, Handy Township 1, MEC North MECN, MEC South MECS, Marquette Energy Center IC and Milan Township 1.

## Leads found while probing (the research must settle each)

1. **Consumers 2026 plan (U-22127, filed 2026-09-03)**: a 456 MW simple-cycle plant at the Karn site (Bay County power station, GEM 450 MW) and a 919 MW plant at Thetford (Genesee County power station, GEM 900 MW), both in service 2031. Hampton Township's supervisor spoke in support. Settle capacity, technology (simple cycle), owner and the township approvals.
2. **DTE 2026 plan (U-22168, filed 2026-09-24)**: the Livingston County Project (1,400 MW combined cycle, Handy Township, end of 2031) and the Monroe County Project (700 MW, Milan Township, end of 2032), the 2030 purchase of the 138 MW Michigan Power plant in Ludington, Belle River's whole-plant gas peaker status and 2039 retirement.
3. **MISO J3922**: 1,445 MW gas, Branch County, point of interconnection HIPLE, METC, pending revision approval, in service 2030. No GEM plant matches. Settle the sponsor and whether it is an add.
4. **Data centers**: Saline Township (Oracle and Related Digital, about 1.4 GW DTE contract in U-21990, township litigation, EGLE dewatering review) and Van Buren Township (Google, about 1 GW, U-22058). The commission says neither names its own plant. Lima Township passed a 12-month moratorium on new power-generating facilities on June 12. Run `data_center_fleets.py` and read every township's records for backup generator fleets.
5. **Lansing BWL**: the 2026 IRP and a 110 MW gas engine unit at Delta Energy Park (EGLE permit 2024). GEM holds a 260 MW plant there; settle whether the 110 MW unit is a new unit.
6. **MEC North and South**: the Marshall project (Development Partners Group). Search the Marshall and Calhoun County records, the CivicClerk tenants and EGLE for an application.
7. **Michigan Public Power Agency and Zeeland BPW**: Zeeland's June 2026 packet says it needs about 30 MW more capacity in 2030 and up to 125 MW by 2050 and started site assessments for on-system generation. Read the packet in full.
8. **Wolverine**: no public plan found; read its 2025 annual report and news for a new gas plant.
9. The October watch items (48th Street duplicate, Midland unit 2, Karn 3 and 4, Belle River coal side, nine EIA plants GEM lacks) stand in the sections above.
