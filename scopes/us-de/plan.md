# Delaware update plan

Delaware is a full-state update prepared 2026-12-09 on the Arizona, Arkansas and South Dakota pattern (`scopes/us-az/plan.md`, `scopes/us-ar/`, `scopes/us-sd/`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, local record and news story. Scope tag `us-de`. Stage A (sources and harvesters) is built; the run itself has not started. The tooling is shared with New Jersey (`scopes/us-nj/njde_lib.py`).

## Decisions

None yet. Open for Baird (the plan takes the default shown):

- Starwood's Project Washington: add the backup generator fleet as a `newplants` record even though DNREC denied the Coastal Zone Act status on 2026-02-03 and the appeal is pending? Default: yes, as `announced`, if a document gives the generator count and size, with the denial in the note.
- Indian River gas request (1,450 MW in PJM's first transition cycle): add as a new plant on one verified source? Default: yes, as `announced`, once PJM's own queue entry or an NRG or state document names it.

## What the export already shows (2026-12-09 pull)

Scoped export: 13 unit rows at 7 plants: 11 operating, 1 mothballed, 1 retired. No development rows. Plants: Hay Road (1,193 MW), Edge Moor (698 MW), Garrison (361 MW), Delaware City (259 MW, one unit mothballed), Energy Center Dover (118 MW), McKee Run (114 MW, retired) and Beasley (51 MW). The unfiltered export holds 20 rows, adding retired coal units.

## State context

See `scopes/us-de/note.md` (inlined into every brief).

## Access probed 2026-12-09

| Source | Result |
|---|---|
| DNREC public notices (WordPress feed, dnrec.delaware.gov/wp-json) | Open, whole feed paged. 206 air and Coastal Zone notices since 2025-06-01. Read by `harvest_permits.py`. |
| DNREC document store (documents.dnrec.delaware.gov, docs.dnrec.delaware.gov) | Open PDFs. |
| DNREC Environmental Navigator (apps.dnrec.delaware.gov) | Connect timeout on curl, curl_cffi chrome and the fetch ladder; Wayback has a 404. Human wall. |
| EPA ECHO | Open. 16 facilities. |
| PSC DelaFile (delafile.delaware.gov) | Needs a browser-impersonating session. Then the docket search, GetDockets paging, docket sheets and PDFs open. Read by `harvest_psc.py`. |
| PSC electric regulation page | Open. Lists Delmarva's 2016 plan. |
| New Castle County, Kent County, Sussex County, Dover, Delaware City, Smyrna, Millsboro | Agenda centers open (New Castle needs the browser-impersonating session). Read by `harvest_local.py`. |
| Wilmington, Coastal Zone Industrial Control Board, publicmeetings.delaware.gov | Not scripted. Human wall. |
| PJM queue | Open. Read by `pull_queues.py --state DE`. |
| DEMEC and Delaware Electric Cooperative sites | Open. No resource plan beyond the 2021 cooperative Clean Energy Plan. |

## Human walls (expected)

- DNREC Environmental Navigator: a person from a network that reaches it saves each plant's permit and equipment list.
- Wilmington, the Control Board and the state meeting calendar.

## New tooling (built in Stage A, each with an offline test on saved pages)

- `scopes/us-de/harvest_permits.py`: notice feed and ECHO reader. Flags `--since` (default 2025-01-01), `--docs`, `--max-doc-notices`, `--max-pages`. Tests: `tests/test_harvest_permits_delaware.py`.
- `scopes/us-de/harvest_psc.py`: DelaFile reader. Flags `--match-only`, `--utilities`, `--since`, `--max-dockets`, `--docs`, `--no-docs`. A full run downloads at most 40 dockets and reads 5 filings each. Tests: `tests/test_harvest_psc_delaware.py`.
- `scopes/us-de/harvest_local.py`: agenda center reader. Flags `--match-only`, `--only`, `--max-files`. Tests: `tests/test_harvest_local_delaware.py`.
- `scopes/us-de/queues.json`: PJM settings and patterns for the Delmarva zone.

## Known leads the run must settle (leads only; nothing here is verified)

- Starwood Digital Ventures Project Washington, Delaware City: 1.2 GW data center, 516 diesel tanks for backup generators, DNREC denial and appeal. Links: [Delaware Business Times on the denial](https://delawarebusinesstimes.com/news/project-washington-denied-environmental-permit/), [Delaware Business Times on the appeal](https://delawarebusinesstimes.com/news/starwood-appeals-coastal-zone-permit-denial/), [WHYY](https://whyy.org/articles/data-center-delaware-city-energy-water/), [DNREC notice](https://dnrec.delaware.gov/public-notices/cce20250425/).
- Indian River site gas restart: senators and NRG talks, 1,450 MW in PJM's first cycle. Links: [Spotlight Delaware](https://spotlightdelaware.org/2026/04/03/could-the-indian-river-power-plant-be-restarted/), [Delmarva Public Media](https://www.delmarvapublicmedia.org/local-news/2026-03-09/delaware-republicans-seek-to-reopen-the-old-indian-river-power-plant), [Delaware Business Now](https://www.delawarebusinessnow.com/news/green_biz/indian-river-gas-fired-site-makes-list-of-proposed-power-plants/article_a35727ab-62d1-4a53-8434-7cbccb298688.html).
- Delmarva large load docket 25-0826, which paused new hookups of 25 MW or more: [Public Advocate comments](https://publicadvocate.delaware.gov/2026/04/09/joint-state-agency-comments-in-delmarvas-large-load-docket/).
- PJM queue C01-1793 (65.7 MW gas at Reybold 138 kV, in service 2029) and C01-1214 (4 MW at Kent 69 kV). Source: `batches/us-de/harvest/queues.json`.
- DNREC notice for Delmarva emergency generators at New Castle, Wilmington and Townsend: [AQ20250396](https://dnrec.delaware.gov/public-notices/aq20250396/).
- A bill requiring data centers to bring their own generation (reported as HB 445, August 2026; one aggregator only, not confirmed): check the General Assembly site.
- DNREC grid analysis (July 2026), which discusses retirements and new capacity: [Grid Analysis Final Report](https://documents.dnrec.delaware.gov/energy/office/Grid-Analysis-Final-Report-20260730.pdf).

## The run

As New Jersey: pull and scope, validation report, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `pull_queues.py --state DE`, `data_center_fleets.py --state Delaware`, `irp_plans.py`, `match_ids.py`, `captive_lng.py`, then `build_state_brief.py` with every flag, the sweep, assemble and gate (`docs/workflows.md` section 7).

## What done looks like

- All 7 plants have a record or a plain answer, every lead has a record or a coverage answer, every validation item is cleared by an edit, and every queue request and resource plan is answered.
- All gates pass, `--closeout` prints CLOSE-OUT CLEAN and COMMENTS CLEAN, and the deliverable pair is stamped fresh.

## Stage status

- Stage A (2026-12-09): sources probed, harvesters and tests built, smoke runs written to `batches/us-de/harvest/`. Stages B to F not started.
