# Indiana update plan

Indiana is a full-state update run for Baird's own list (`notes/baird_states_run_plan_2026-12-10.md`), built on the Kentucky, West Virginia and Minnesota pattern (`scopes/us-ky/`, `scopes/us-wv/`, `scopes/us-mn/`). Every plant in the scoped export gets read and cited or answered. This plan records what Stage A built and found on 2026-12-10.

## What the export shows (2026-12-10 pull)

- 116 unit rows at 57 plants: 64 operating, 27 announced, 17 pre-construction, 6 construction, 1 shelved (F. B. Culley), 1 cancelled. 50 units are in development.
- 20 plants have no county. Eighteen of those are placeholder plants named for a utility resource plan: AES Indiana 2025 IRP power station 1 to 6, Hoosier Energy 2023 IRP power station 1 to 4, IMPA 2023 IRP power station 2 to 4, NIPSCO 2024 IRP power station 1 and 2, WVPA 2023 IRP power station 1 and 2, and Indiana Michigan Power Company IRP EGR Settlement power station (1,650 MW). Edwardsport (240 MW announced) and the Fort Wayne Data Center plant (528.1 MW under construction) also have no county. Placeholders are matched to the plan and the commission cases, never to an air permit.
- Coal sites with gas plans: Cayuga, Gibson, Petersburg (670.9 MW under construction), Schahfer, Merom (515 MW pre-construction), Rockport (690 MW announced), Culley (shelved) and Edwardsport.
- Data center plants: Project Maize (Lavender Fields Holdings, Michigan City, 198 MW under construction), Project Rainier (Amazon, New Carlisle, 654 MW operating), Fort Wayne Data Center (Hatchworks, 528.1 MW).
- Other developments: Malden Project (Porter, 859 MW), Rock Hill (Spencer, 700 MW), Chesco Marshall County (700 MW), Maple Creek Energy Project (Sullivan, 640 MW), Sycamore Riverside (Sullivan, 232.5 MW), Life Cycle Power Lebanon (Boone, 133.9 MW).

## State context the sweep needs

See `scopes/us-in/note.md`, which is inlined into every brief. In short: MISO for most utilities, PJM for Indiana Michigan Power and the Fort Wayne area; the Indiana Utility Regulatory Commission grants certificates of need and takes resource plans every three years; the Department of Environmental Management's Virtual File Cabinet is the complete air permit record and has no facility names, only source ids.

## Stage status

Stage A finished 2026-12-10 for `us-in`. Built in `scopes/us-in/`: `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `queues.json`, `irp_plans.json`, `coverage.json`, `note.md`, this plan and `access_attempts.jsonl`. Tests: `tests/test_harvest_permits_indiana.py`, `tests/test_harvest_psc_indiana.py`, `tests/test_harvest_local_indiana.py` with `tests/fixtures/harvest_in/`. The access proof is `batches/us-in/access_proof.json`. Not done by design: the per-plant sweep, staging and any publishing.

## Access, probed 2026-12-10

What worked, and how. Every attempt is in `scopes/us-in/access_attempts.jsonl`.

- **IDEM Virtual File Cabinet** (`vfc.idem.in.gov`, served from `ecm.idem.in.gov/cs/idcplg`, Oracle WebCenter Content): open, no sign-in. `IdcService=GET_SEARCH_RESULTS&IsJson=1&SearchQueryFormat=UNIVERSAL` returns JSON. The query is `(xProgram <matches> \`OAQ\`) <AND> (xIDEMDocumentType <matches> \`Permit\`) <AND> (xSourceID <matches> \`165-00001\`)`, with `xDocumentDate >= \`m/d/yyyy\`` for a window. A query returns at most 10,000 hits, so the harvester reads monthly windows (18,006 permit documents since 2025-01-01). A document is `GET_FILE&dID=...&dDocName=...&Rendition=web`, anonymous. Rows carry source id, permit number, type (Application, Draft, Proposed, Final), county, file name and date, and no facility name. File names `NNNNNd.pdf` are drafts, `NNNNNf.pdf` finals, `NNNNNp.pdf` proposed and `NNNNNhc.pdf` applications.
- **Permitted sources workbook** (`in.gov/idem/airpermit/files/permitted_sources.xlsx`): 4,404 sources with company, county, address and permit dates. Column names have leading spaces.
- **IDEM public notices** (`in.gov/idem/public-notices/public-notices-all-regions/`): one table, 33 air notices on 2026-12-10 (RadiusDC in Hendricks County, Amazon Data Services in Tipton County, Microsoft).
- **IDEM CAATS** (`caats.idem.in.gov`): the home page opens, the search page is empty even in Chrome. Not needed, since the Virtual File Cabinet holds the same permits.
- **IURC portal** (`iurc.portal.in.gov`): a Power Apps site with a reCAPTCHA that only the browser checks. Its companion service (`zus1iurcprodd365companionappmaster-appservice.azurewebsites.net`) answers `POST /api/search/advanced` (every field sent, blank when unused, dates need both ends, 10 rows a page, 5,000 cap, about 300 cases a year), `/api/document/filings|orders|exhibits` and `/api/list/hearings|parties` with `{"txtPageNumber": n, "Id": <legalcaseid>}`. The caption is only on the case page. Document links download as PDFs with no sign-in.
- **IURC integrated resource plan page** (`in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans`): every plan, its appendices and the director's report. Plan documents are at `/dA/<id>/<name>.pdf` and `/iurc/files/<name>.pdf`.
- **Queues**: MISO's JSON (443 Indiana rows) and PJM's XML work, read by `pull_queues.py --state IN` (555 entries, 50 matched to GEM plants, 74 fuel-hidden leads, 83 requests to answer).
- **Local records**: CivicPlus AgendaCenter answers for Porter, Hamilton, Lawrence, Henry, St. Joseph (browser-fingerprint route), Allen, Noblesville, Anderson, Plainfield, Avon, Fort Wayne, East Chicago and Morgan; WordPress media for La Porte, Boone, Gibson and Wells; plain index pages for the rest in the list.
- **EPA ECHO** answers for Indiana facilities and is the second list of source ids.

## Human walls

Each is a `human_wall` sentence in `coverage.json`. No script signs in with Baird's credentials.

- **Secretary of State business search** (`bsd.sos.in.gov`): 403 to scripts and to Chrome through `fetch.py`. A person looks up a project company in a browser.
- **Local bodies no script reads**: Tipton and Hendricks counties (document centers) and Plainfield petition files on iWorQ, Marshall County, Lake County, Gary and Hammond, Jasper, Greene and Vigo counties, Sullivan, Warrick, Posey and Vermillion counties, Marion County and Indianapolis (Municode Meetings, 403 and 500), Madison and Dearborn counties and Lawrenceburg and Rockport. Each is in `not_posted` in `local_records.json`.
- **IDEM CAATS**: a convenience only, not a gap.

## What a full run fetches

- `harvest_permits.py`: the workbook, the notices page, the monthly Virtual File Cabinet windows since 2025-07-01 for the sweep (about 18,000 permit rows, 60 to 90 seconds), a search by source id for every GEM plant and lead, and up to 10 documents per matched or power-like facility. A match-only run takes under a minute and a two-plant document test about one minute. Estimated 40 to 60 minutes for a full run.
- `harvest_psc.py`: every case since 2021 (six year lists), a caption for each electric case, then one page of each key case's filings. The no-documents run read 307 electric cases (151 key) in about 30 minutes, because the portal's filings list takes about 9 seconds a page of 20. With documents the whole filings list is read for each key case, so a full run takes several hours; use `--cases` for the key causes (46443, 46489, 46395, 46505, 46301) first. One case with four documents took about two minutes.
- `harvest_local.py`: 34 bodies. Listing alone takes about 5 minutes. Reading is slow: about 15 minutes for the first four bodies at 60 documents each, and scanned minutes need OCR. A full run since 2024 takes 3 to 5 hours; use `--max-docs` and `--since` to cap it. The trial run read only the newest documents of each body.

## Known leads the run must settle (each becomes a record or a coverage answer)

- **Indiana Michigan Power, 1,520 MW Rockport energy center**: certificate petition in IURC cause 46443 filed 2026-07-20, with a proposed order submitted 2026-12-07. It is a later and separate request from the EGR settlement (cause 46301, 1,650 MW, the "IRP EGR Settlement power station" placeholder). Settle how Rockport Plant (690 MW announced), Rock Hill and the placeholder relate.
- **Hoosier Energy 2026 resource plan** (cause 46489, filed 2026-10-30): newer than the 2023 plan the four placeholders came from. Read both. Volume II and appendices F to I are in the case filings.
- **IMPA**: a 2026 plan on the commission's page, a certificate of need (cause 46395, 2026-04-22) and a merger petition (46398). The placeholders say 2023.
- **Wabash Valley**: 2023 plan (cause 46067); its three-year plan is due in late 2026 and was not found; certificate of need cause 46505 filed 2026-11-25.
- **Duke Energy Indiana, NIPSCO, AES Indiana, CenterPoint Energy Indiana South**: newest plans are 2024 and 2025 and are all in `irp_plans.json`. Read every portfolio.
- **Data center sites**: Lavender Fields (091-00195) draft permits 50515 and 50636 for 66-plus diesel generators of 3,490 kW each in Michigan City; Amazon Data Services sources 141-00642 and 141-00650 (St. Joseph County) and 127-00169 (Portage); Hatchworks 003-00530 (Fort Wayne, 143 more diesel generators sought per a December 2025 report); RadiusDC in Hendricks County (permit 063-50614-00131, in public comment until 2026-12-12); Amazon and Microsoft in Tipton County; Boone County data center moratorium of June 2026.
- **Placeholders with no project**: the AES, NIPSCO, IMPA, WVPA and Hoosier placeholders may name a project in the plan portfolio. Decide each as a rename or leave it.

## The run

Follow Update SOP section 3 and `docs/workflows.md` section 2. Order: fresh pull and scope filter, validation report, `check_existing_links.py`, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `pull_queues.py --state IN`, `data_center_fleets.py --state Indiana`, `irp_plans.py --state Indiana`, `captive_lng.py --state Indiana`, `irp_sheet.py --state Indiana`, `match_ids.py --state Indiana`, `build_state_brief.py` with the harvest, then the sweep, assemble, gates and review package.
