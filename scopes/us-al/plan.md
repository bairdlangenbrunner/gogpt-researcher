# Alabama update plan

Alabama is a full-state update for Amalia Llano's review page, on the Georgia, Wisconsin, New Mexico and Kentucky pattern (`scopes/us-ga/plan.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county record and news story. Scope tag `us-al`. This plan is written so a cheaper session can run it: it names every file and command. Stage A (tooling and access) is built and described here; Stage B on (the harvest, the sweep, the review page) has not run.

## Decisions

Settled by the request (2026-12-10):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`). Add `batches/us-al/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives.
- Models follow `docs/workflows.md`: the harvesters and the per-plant sweep run on Sonnet; the scope-wide agent, the resource plan reading and the location review run on Opus; gates and merge calls stay in the main loop.
- Amalia marked Alabama done in the Q4 2026 cycle. This is a second pass on the same state, so her edits are the baseline.

The baseline: 17 units were edited by Amalia Llano on 2026-10-21 (`batches/us-al/baseline_rows.json`, researcher since 2026-09-14). Her values stand. A value she set changes only when a verified document disagrees, and the card says so. The 17 units are:

- Alabama Power 2022 IRP power station, 12 units CC1 IRP to CC5 IRP and CT1 IRP to CT7 IRP (all announced)
- Barry Steam Plant, "Unit 5, timepoint 2" (pre-construction)
- Charles R. Lowman Power Plant, LEC3 (pre-construction)
- Gaston Steam Plant, "Unit 5, timepoint 2" (pre-construction)
- Longleaf Energy Hub, unit 1 (announced)
- Tenaska Lindsay Hill generating station, STG1 (operating)

Re-pull at run time and compare the Last Updated dates again before Stage C, because anyone may have edited since.

For Baird to confirm before Stage B (defaults given, nothing waits):

1. The 12 "Alabama Power 2022 IRP" placeholder units. Default: resolve each to a real project when the commission filings, the 2025 plan or the request for proposals name one (Lindsay Hill and Barry are already real plants; the placeholders are the 2022 plan's combustion turbines and combined cycle blocks, which the 2025 plan dropped). Where one matches nothing, keep it and answer it in a question.
2. The 11 paper mill and bioenergy plants in the unfiltered export (Alabama River Pine, Alabama River Pulp, Boise Cascade, Brewton, Coosa Pines, Mead Coated Board, Naheola, Pine Hill, Prattville, Riverdale, WestRock Demopolis) are out of scope unless a unit's primary fuel is gas. Default: read them only to find gas units.
3. Lindsay Hill still shows Tenaska Alabama Partners LP as owner, but the sale to Alabama Power closed on 2025-09-30. Amalia's STG1 row is the baseline, so the owner change goes on the card as a verified disagreement.

## What the export already shows (2026-12-10 pull)

Scoped export (`scripts/gem_export_gogpt_scoped.csv`, State/Province Alabama): 23 plants, 77 unit rows. Status counts: 59 operating, 13 announced, 3 pre-construction, 2 retired. The unfiltered export (`scripts/gem_export_gogpt.csv`) has 134 Alabama rows, which adds the coal plants Gorgas (retired), Miller (operating, Jefferson County), Mobile Energy Power Plant (retired) and Widows Creek (retired, TVA, Jackson County), and the mill plants above. Coal-to-gas conversions and the shared Barry, Gaston and Colbert sites need the coal side visible.

| Plant | GEM id | Units and status | Owner and place |
|---|---|---|---|
| Alabama Power 2022 IRP power station | L100001064035 | 12 announced (baseline) | Alabama Power, placeholder |
| Barry Steam Plant | L100000103776 | 6 operating, unit 5 pre-construction (baseline) | Alabama Power, Mobile County |
| Calhoun energy center | L100000401530 | 4 operating | Alabama Power, Calhoun County |
| Charles R. Lowman Power Plant | L100000103777 | 1 operating, LEC3 pre-construction (baseline) | PowerSouth, Washington County |
| Colbert Fossil Plant | L100000103778 | 11 operating | TVA, Colbert County |
| Decatur energy center | L100000401843 | 1 operating | merchant, Morgan County |
| E B Harris Electric generating plant | L100000402284 | 2 operating | Southern Power, Autauga County |
| Gadsden Steam Plant | L100000103779 | 2 retired | Alabama Power |
| Gaston Steam Plant | L100000103780 | 4 operating, unit 5 pre-construction (baseline) | Alabama Power and Georgia Power (units 1 to 4 through Southern Electric Generating Company), Shelby County |
| General Electric Plastic power station | L100000401697 | 1 operating | industrial, Mt. Vernon area |
| Greene County Steam Plant | L100000103782 | 11 operating | Alabama Power and Mississippi Power |
| H Allen Franklin Combined Cycle power station | L100000402286 | 3 operating | Southern Power, Lee County |
| Hillabee energy center | L100000401944 | 1 operating | merchant, Tallapoosa County |
| Hog Bayou energy center | L100000402098 | 1 operating | merchant, Mobile County |
| Longleaf Energy Hub | L100001088870 | 1 announced (baseline) | Tenaska, Mobile County |
| McIntosh (AL) power station | L100000402210 | 4 operating | PowerSouth, Washington County |
| McWilliams power station | L100000402211 | 2 operating | PowerSouth, Covington County |
| Morgan energy center | L100000402522 | 1 operating | merchant, Morgan County |
| Tenaska Central Alabama generating station | L100000401620 | 1 operating | Alabama Power since 2022 purchase, Autauga County |
| Tenaska Lindsay Hill generating station | L100000401621 | STG1 operating (baseline) | Alabama Power since 2025-09-30, Autauga County |
| Theodore cogeneration facility | L100000401698 | 1 operating | industrial, Mobile County |
| Walton Discover power facility | L100000402366 | 2 operating | merchant |
| Washington County cogeneration facility (AL) | L100000401699 | 1 operating | industrial, Washington County |

The 17 baseline units are the placeholder block, Barry unit 5, Lowman LEC3, Gaston unit 5, Longleaf unit 1 and Lindsay Hill STG1. The plants that need a hard look first are the in-development ones: Barry 5, Gaston 5, Lowman LEC3, Longleaf, the placeholder block and Lindsay Hill (ownership).

## State context the sweep needs

The state note is `scopes/us-al/note.md` and is inlined into every brief. In short:

- No regional market. Alabama Power (a Southern Company subsidiary) plans every three years (the 2025 plan is `2025-irp.pdf`), and the commission is the Alabama Public Service Commission. PowerSouth Energy Cooperative owns Lowman, McIntosh and McWilliams. TVA serves north Alabama, so Colbert and Widows Creek have no commission orders.
- New generation needs a certificate of convenience and necessity from the commission, which the Public Access system lists (docket 32953 for the 2019 certificate; Alabama Power's 2025 certificate petitions are in the docket a filing lookup puts at 33513; 33709 is the 2025 data center contract proceeding). Alabama has no siting board for a power plant of any size and most counties have no zoning, so local agendas matter.
- Air permits come from three agencies: ADEM (the whole state except Jefferson County and the City of Huntsville), the Jefferson County Department of Health, and the City of Huntsville Natural Resources air program. A source must be checked at all three.
- The commission's contract proceeding for data center customers (Act 610, contracts of 150 MW or more, docket 33709) and Alabama Power's 2025 capacity request for proposals are the two data center leads at the utility level.

## Stage status

Stage A finished 2026-12-10. Built: `al_lib.py`, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `pull_queues_alabama.py`, `queues.json`, `irp_plans.json`, `coverage.json` and three offline test files with saved samples in `tests/fixtures/harvest_al/`. The access proof is in `batches/us-al/access_proof.json` after `access_check.py --scope us-al`. Not yet run in full: the three harvesters (see "What a full run fetches" below). `scopes/us-al/access_attempts.jsonl` logs every probe.

## Access, probed 2026-12-10

What worked, and how. Every attempt is in `scopes/us-al/access_attempts.jsonl`.

- **ADEM eFile (`app.adem.alabama.gov/eFile/`)**: open, no sign-in. An ASP.NET form that works as a plain post of the hidden fields plus the `ctl00$ContentPlaceHolder1$` fields: Air library box, facility name, permit number (the first three digits are the county code), county (codes 001 to 133), and File Name (a "contains" search; the document type is in the file name, so a File Name of PSDP, PSDA, T5PERM, SMOP or ENGA lists that kind of document statewide). Results are 25 rows a page, newest first, with "N Documents Found", paged by postback. The PDF is `https://lf.adem.alabama.gov/WebLink/ElectronicFile.aspx?docid=<id>&dbid=0`. The server gives a 503 for minutes after a burst and broad queries take 4 to 30 seconds, so the harvester pauses and retries. The Master ID search times out and the direct `Results.aspx?MasterID=` address returns 503 for a script, so the harvester never uses them.
- **ADEM static pages**: `/public-notices` (26 notice pages) and `/permit-applications` (98 applications in the last 30 days, each linked to its eFile master record). The Barry unit 5 draft permit is `adem.alabama.gov/sites/default/files/2026-05/06-26barrysteam-pd.pdf`.
- **Jefferson County Department of Health**: 209 regulated facilities and a notices grid on the air pollution control pages (loads through the fetch ladder). The A to Z public record postbacks are not scripted yet.
- **City of Huntsville**: an open ArcGIS layer `maps.huntsvilleal.gov/server/rest/services/NaturalResources/AirPermits/MapServer/0` with 82 permits and attachments (Huntsville Utilities P395, DC Blox P441).
- **Alabama PSC Public Access (`www.pscpublicaccess.alabama.gov/pscpublicaccess/`)**: open. The search form posts a docket, a filing tracking number (TR number gives its docket), a company and a date. The RSS feed `/RSS/PSC/DocumentSearchRssfeed.aspx` returns every match in one request with the date (Alabama Power since 2025-01-01 is 241 filings; 23 have generation or certificate titles). A filing page lists its files at `/ViewFile.aspx?Id=<guid>`, which plain GET serves as a PDF. The bare host gives an IIS start page; use the full path.
- **Alabama Power**: `alabamapower.com` documents open with plain curl: the 2025 plan (3.7 MB), the 2022 plan (1.3 MB), the 2025 capacity request for proposals and the preliminary environmental compliance plan.
- **TVA**: `tva.com` pages need the fetch ladder (TLS impersonation); `scopes/us-tn/tva_lib.py` is reused by import.
- **Southern Company queue**: `pull_queues_alabama.py` reuses the Mississippi Power BI reader and keeps the rows located in Alabama (438 entries, 70 gas or oil, 57 matched to plants, 16 to answer, on 2026-12-10).
- **SEC**: `data.sec.gov/submissions/CIK0000003153.json` (Alabama Power) works with the declared user agent.
- **ECHO**: `echodata.epa.gov/echo/air_rest_services.get_facilities?output=JSON&p_st=AL&p_sic=4911` returns a query id and a paged table (47 power rows).
- **Local records**: six CivicClerk tenants answer the open JSON call (mobileal, decatural, tuscaloosaal, opelikaal, vestaviahillsal, madisonal) and five index pages list files (Shelby, Calhoun, Autauga, Mobile County, Florence); details in `harvest_local.py`.
- **News**: Alabama Reflector opens with plain curl; AL.com and Utility Dive need the fetch ladder.

## Human walls

Each is a `human_wall` sentence in `coverage.json`. No script signs in with Baird's credentials.

- **TVA queue and PowerSouth queue**: both sit inside OATI OASIS applications with no public file. The PowerSouth site itself was down on 2026-12-10 (Cloudflare error 526, an invalid origin certificate, on every host variant and in a Chrome render); a Wayback copy of 2026-10-20 loads. A person opens each queue in a browser and saves it, or asks the owner. The Southern queue covers Alabama Power and the Berkeley Lab file covers TVA to 2025.
- **EPA RBLC**: the old address returns 404 and the dashboard is a script application with no data address found. Baird exports the Alabama table.
- **Local bodies no script reads**: Madison County, Jefferson County and Bessemer, Montgomery, the Washington, Covington, Lee, Tallapoosa, Greene and Limestone county commissions, Jackson County with Bridgeport and Stevenson, the Huntsville Planning Commission and the county industrial development boards. Several have no working address found by search. The full list is in the harvest's not-scripted section, with what to ask the clerk.

## What a full run fetches

- `harvest_permits.py`: the File Name sweeps for the power and data center permit types since 2023-01-01 (about 14 sweeps of 4 to 30 seconds a page), the 98 applications, the Jefferson County and Huntsville lists, and the permit PDFs for every matched plant and power or data center facility. Estimate 30 to 60 minutes, mostly the pause after 503 answers.
- `harvest_psc.py`: the RSS scan for Alabama Power, PowerSouth, Southern Power and Energy Southeast since 2024-01-01, up to 150 key filings read as PDFs, the three seed dockets, and the TVA environmental reviews and board pages. Estimate 20 to 40 minutes.
- `harvest_local.py`: 11 bodies with up to 30 files each. Estimate 20 to 30 minutes.

## Manual rules the run leans on

Everything in `docs/reference/` and `CLAUDE.md` applies. The Alabama points: capacity is electrical nameplate; Gaston units 1 to 4 belong to Southern Electric Generating Company (Alabama Power and Georgia Power half each); a power purchase agreement or entitlement is not ownership; Barry unit 8 is one combined cycle block; the baseline rule above.

## Known leads the run must settle (each becomes a record or a coverage answer)

- **Lindsay Hill**: 895 MW purchase, commission approved August 2025, Alabama Power says it needs the capacity by 2029 for two large data center projects. Owner on the STG1 row.
- **Barry unit 5 gas conversion**: ADEM draft permit May and June 2026, construction planned from October 2026.
- **Docket 33709**: the data center contract rules (150 MW or more). Read every filing.
- **Alabama Power capacity request for proposals** (issued 2025-11-14) and Southern's roughly 10 GW of new company-owned generation: any selected gas plant is an add or an update of a placeholder.
- **Alabama Power 2022 IRP power station placeholder**: 12 units.
- **Longleaf Energy Hub** (Tenaska, Mobile County, announced).
- **Lowman LEC3** (PowerSouth's second Mitsubishi M501JAC turbine, announced 2026-06-03) and the USDA Rural Development environmental assessment dated 2026-01-31.
- **Gaston units 1 to 4**: filing to extend to 2034; GEM has gas "timepoint 2" rows with no owner.
- **Data centers**: Meta Huntsville, Google at Bridgeport and Widows Creek, DC Blox Huntsville (city permit P441), a Bessemer data center campus (unverified), Huntsville Utilities P395 SMOP engines, TVA turbines at Colbert. Each is checked for on-site generation in the three air permit systems and in local records. Nothing here is verified until a document says it.

## The run

A. **Start and build.**
   - From `scripts/`: fresh pull, `pull_gem_db.py --map-only`, `scope_filter.py`, `export_to_dump.py`.
   - Re-check the notes columns and Last Updated dates for activity after 2026-10-21.
   - Run `worklist.py --state Alabama`, `validation_report.py --state Alabama`, `assigned_comments.py`, `no_tracker.py`, `eia860m.py`, `match_ids.py --state Alabama`, `irp_sheet.py --state Alabama`, `captive_lng.py --state Alabama` and `location_candidates.py`.
   - Write `batches/us-al/extra_tasks.json` (the leads above).
   - Run `access_check.py --scope us-al`.
B. **Harvest.** `scopes/us-al/harvest_permits.py`, `harvest_psc.py` and `harvest_local.py`; `scopes/us-al/pull_queues_alabama.py` then `pull_queues.py --state AL` (TVA through Berkeley Lab); `data_center_fleets.py --state Alabama`; `irp_plans.py --state Alabama`; `check_existing_links.py --state Alabama --batch batches/us-al`; `access_audit.py batches/us-al --retry`.
C. **Briefs and sweep.** `build_state_brief.py` with the harvest, validation, ID, IRP, captive and location inputs, `build_sweep_args.py --batch batches/us-al`, then the `state-sweep` workflow. Group the 23 plants: one Opus group for the placeholder block; one plant each for Barry, Gaston, Colbert, Greene County and Lowman; the rest in groups of about four by owner (Alabama Power, PowerSouth, Southern Power, merchants and industrial). The scope-wide agent reads `briefs/_irp.md`, every plan in `irp_plans.json`, the queue answers, the data center list, the local records index and the commission docket index.
D. **Location.** The weak or missing plants through `docs/reference/location.md`, then the short Opus pass.
E. **Assemble and gate.** `assemble_state.py`, `dedup_check.py`, `state_gate.py --strict-questions --strict-proof`, `qc_checks.py --staged` with zero errors, `entity_lookup.py` for every new owner.
F. **Deliverables and page.** `build_review_package.py ... --irp` with a fresh stamp, then the `amalia` page rebuild and publish from the work profile.
G. **Drafts for a person.** IDs to type, IRP boxes and tab lines (Alabama Power, PowerSouth, TVA, Energy Southeast), clerk emails for bodies with nothing posted, the RBLC export, and the close-out checks (`validation_report.py --closeout`, `assigned_comments.py --closeout`).

## What done looks like

- Every one of the 77 rows has a record or a re-verification, and every in-development unit has a dated status step and a Latest Activity.
- Every baseline unit is either left alone or carries a card that names the document that disagrees.
- Every lead above is a record or a coverage answer, and every `coverage.json` entry carries `read` and `date` or a human wall.
- Every queue request, missing EIA plant, data center site, resource plan and dedup hit is answered.
- The gates pass with `--strict-proof`, `qc_checks.py --staged` is clean, and the deliverable pair and Amalia's page are rebuilt with a fresh stamp.
