# Nevada update plan

Nevada is a follow-on pass on a state marked done for the fourth quarter of 2026 (`notes/warda_states_run_plan_2026-12-08.md`, Wave 4). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county and city record and news story. Scope tag `us-nv`. This file records Stage A: the sources, the harvesters, the coverage and queue settings and the leads. No briefs, staging or deliverable exist yet.

## Decisions

None yet. The run plan's rule applies: Warda Ajaz's edits of 2026-12-04 and 2026-12-07 are the baseline, and a value she changed changes again only when a verified document disagrees, with the card saying so.

## What the export shows

Scoped export: 56 unit rows at 22 plants. By status: 42 operating, 6 pre-construction, 4 announced, 3 mothballed, 1 construction. That is 11 units, 3,614 MW, in development (the run plan's roster row says 9 units and 3,252 MW). Last Updated runs from 2021-10 through 2023-06 (31 rows) to 2026-12 (16 rows, Warda). The unfiltered export adds Mohave and Reid Gardner (coal, retired) and Toquop (cancelled).

The 22 plants: Apex, Chuck Lenzie, Clark, Desert Star, Fort Churchill, Harry Allen, Higgins, Las Vegas generating station, Monarch Data Center, Nevada Cogeneration Associates 1 and 2, Nexus Fulcrum, North Valmy, Peru Ridge, Saguaro, Silverhawk, South Valley, Stella, Sun Peak (mothballed), TS Power Plant, Tracy and Western 102.

## State context

See `note.md` in this folder. In short: no regional market, NV Energy's two utilities, three air permit agencies, a UEPA permit for plants and an open document system at both the commission and NDEP.

## Access, probed 2026-12-09

- NDEP permit records. https://ndep-onbase.nv.gov is a Hyland OnBase Public Access site with a JSON service under `/api` and no sign-in. `POST /api/CustomQuery/KeywordSearch` with query 113 searches by facility name (keyword 198), company (197), facility number (195), permit number (196) and document type (202). A search is capped at 1,500 rows, so the harvester splits by permit prefix. `GET /api/Document/<id>/` returns the PDF, and the id stays valid for over an hour. Result: read in full.
- NDEP notices. https://ndep.nv.gov timed out on every route (plain request, browser fingerprint, real Chrome, other host forms). The Wayback copies of `/posts` work. Result: read from Wayback, a human wall for the live page. Retry at run time.
- Clark County air quality. The Title V page lists 32 permits with the permit and technical support document PDFs. The Active ATOs page lists about 900 sources. Notices are on PublicInput and `esengage.clarkcountynv.gov/V7662`. Result: read. Minor source permit files are by records request.
- Northern Nevada Public Health (Washoe). Notices of proposed action with PDFs are on the public outreach page. Permit files are in the Accela ONE portal behind a session. Result: notices read, permit files a human wall.
- Commission dockets. https://puc-onbase.nv.gov has the same service with query 125. A date window plus docket number lists every filing. A 14-day window returns up to a few thousand rows in about eight seconds. Docket titles are not in the data, so they are read from the first filing, using optical character recognition on scans. Result: read in full.
- EPA ECHO works with no key (33 Nevada electric services facilities).
- Local records. Legistar's web API works for Clark County (`clark`) and Washoe County (`washoe-nv`), and other Nevada Legistar tenants answer Access Denied. PrimeGov's open API works for Reno, Las Vegas and Boulder City. CivicPlus Agenda Centers work for Storey, Nye and Fernley, and Lyon County only through the fetch ladder with the no user agent retry. Granicus works for Humboldt. Henderson and North Las Vegas need the browser fingerprint step. Sparks gave no reply.
- NV Energy queue. OASIS (`oasis.oati.com/NEVP`) gave no reply, and the NV Energy page is built in the browser. The LBNL Queued Up file has 497 NV Energy rows through 2025.

## Human walls

- The live NDEP notice page (`ndep.nv.gov/posts`): read it in a browser for newer notices than the saved copy.
- Clark County minor source permit files: records request.
- Washoe County permit files: Accela search or an email to the permitting section.
- NV Energy's interconnection queue: export it from OASIS in a browser.
- Sparks, North Las Vegas and the small rural bodies: clerk requests.

## New tooling

Built in Stage A, each with an offline test on saved samples in `tests/fixtures/harvest_nv/`:

- `scopes/us-nv/harvest_permits.py` (test `tests/test_harvest_permits_nevada.py`): NDEP OnBase searches and documents, the NDEP notices, Clark County Title V, ATOs and notices, Washoe notices and ECHO. Writes `facilities.json` for the data center step, a per-plant index, `_unmatched.md` and `_notices.md`.
- `scopes/us-nv/harvest_psc.py` (test `tests/test_harvest_psc_nevada.py`): commission dockets since a date, titles read from the first filing, plant matching and the generation dockets that match no plant. `--match-only` rebuilds from saved text.
- `scopes/us-nv/harvest_local.py` (test `tests/test_harvest_local_nevada.py`): Legistar, PrimeGov, Agenda Center and index page records, with `--match-only`.
- Settings: `coverage.json`, `queues.json` (reads the LBNL file for NVE, CAISO, LADWP, WAPA-DSW and N-C), `irp_plans.json`.

## Known leads

Leads only. Each needs a record or an answer in the run.

- Fleet Data Centers, Peru Ridge and South Valley, 362 MW of temporary gas plants at the Tahoe Reno Industrial Center, commission approval 2026-09-17: https://www.govtech.com/artificial-intelligence/amid-data-center-growth-nevada-approves-temporary-gas-plants and https://thenevadaindependent.com/article/why-a-northern-nevada-data-center-wants-to-build-its-own-temporary-natural-gas-power-plant. Both are in GEM at approximate points.
- Nexus Fulcrum, 510 MW (docket 26-06016, granted 2026-11-13), for Switch, with a lateral from the Great Basin pipeline: https://www.newsfromthestates.com/node/434640.
- Monarch Data Center, Copia Power, Lyon County, 500 MW gas: https://thenevadaindependent.com/article/a-massive-data-center-in-rural-nevada-is-one-step-closer-to-being-built/.
- Silverhawk 400 MW peaker, approved March 2023, in-service date slipped: https://www.power-eng.com/gas/turbines/nevada-regulators-approve-400-mw-gas-fired-peaker/ and https://thenevadaindependent.com/article/regulators-approve-nv-energy-gas-plant-despite-criticism-from-clean-energy-groups. Check whether GEM has it as a separate unit.
- North Valmy peakers and the coal-to-gas conversion: https://www.spglobal.com/energy/en/news-research/latest-news/electric-power/030524-nevada-approves-nv-energy-gas-fired-projects-after-solar-plus-storage-delays and https://www.swenergy.org/nevada-public-utilities-commission-authorizes-more-gas/.
- Mark IV Capital modular gas plant, Victory Logistics District, Fernley (250 MW growing to 1.8 GW): https://www.fernleyreporter.com/article/5187,mark-iv-capital-says-proposed-power-plant-would-rival-reno-sparks-output.
- Stella Power (Arroyo Investors) ordered Solar Turbines Titan 130 fleets: https://onestopesg.com/esg-news/stella-power-solar-turbines-gas-fleet-data-centers. NDEP lists Stella Power Assets LLC as facility A2775. The link to the Fernley site is not verified.
- NDEP data center permits found by the AP7374 search: Amazon (TRIC), Vantage, NOVVA Reno, Silver Slate and others. The harvester lists all of them in `_unmatched.md`.
- Found by the permit harvest on 2026-12-09: the NDEP air permit application for South Valley Technology Park (facility A2745) describes a power plant of natural gas engines rated at about 144 MW, liquefied natural gas vaporizers, and data center backup engines rated at about 318 MW, plus substation engines. The backup fleet is over the 50 MW threshold, so it is an add question for the run. Address: https://ndep-onbase.nv.gov/api/Document/AVmFuEXThoAWrGIWo5ZJstJKyryHjt%C3%89RlfMsYDrjuxN4IgtJwEC7zRXVDzuZayjH65b9%C3%81mhSulhn9fuL1P7Zfxc%3D/ (also listed in `scopes/us-nv/work/permits/L100001090335.md`). Peru Ridge (A2622) is the sister site to read the same way.
- Reno Power NR 1, commission docket 25-09008.
- Cleanview planned Nevada gas list: https://cleanview.co/power-projects/planned/natural-gas-power-plants/nevada.
- interconnection.fyi Nevada: https://www.interconnection.fyi/eia/projects/state/NV.
- The commission's "new proposed generation" list (the July 2025 edition address, puc.nv.gov/uploadedFiles/pucnvgov/Content/Utilities/Electric/NewProposedGenerationJuly2025.pdf) now answers 404 because the commission moved to www.puc.nv.gov. Look for a current edition there. The commission's biennial report (https://www.puc.nv.gov/siteassets/puc.nv.gov/content/about/BiennialReport.pdf) lists projects in development.
- A news summary says the 2026 plan holds about 1,223 MW of gas peakers: https://www.utilitydive.com/news/nv-energy-proposes-400-mw-gas-peakers-1-gw-solar-storage/718548/ covers the 2024 plan, and the volumes themselves are at https://www.nvenergy.com/publish/content/dam/nvenergy/brochures_arch/about-nvenergy/rates-regulatory/recent-regulatory-filings/2026-irp/NPC-SPPC-Volume-8.pdf. Verify the figure in the volumes.
- The 2026 NV Energy plan (docket 26-05007): read supply plan volumes 8 and 9 and the generation appendix, volume 10.
- Retirements and conversions to check: Desert Star (2027), Fort Churchill steam units (2028), Tracy, Nevada Cogeneration Associates, Reid Gardner (coal, retired) and Sun Peak (mothballed).

## The run

Pull and filter, validation report, harvests (`harvest_permits.py`, `harvest_psc.py --since 2024-01-01`, `harvest_local.py`), data center step, queues, IRP plans, briefs, state sweep, assemble, gates, build, review, in the order of Update SOP section 3 and `docs/workflows.md`.

## What done looks like

- Every one of the 22 plants has a record or a plain answer, every lead has a record or a coverage answer, every validation item is cleared by an edit, and every queue request and every resource plan is answered.
- The three air agencies each have a `permit_record` answer, and every data center site at the threshold has a `data_centers` answer.
- All gates pass, `--closeout` prints CLOSE-OUT CLEAN and COMMENTS CLEAN, and the deliverable pair is stamped fresh.

## Stage status

- Stage A (2026-12-09): sources probed, three harvesters with tests, coverage, queue and plan settings, plan and note written. Not yet run for a batch.
