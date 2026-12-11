# New Jersey update plan

New Jersey is a full-state update prepared 2026-12-09 on the Arizona, Arkansas and South Dakota pattern (`scopes/us-az/plan.md`, `scopes/us-ar/`, `scopes/us-sd/`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, local record and news story. Scope tag `us-nj`. Stage A (sources and harvesters) is built; the run itself has not started.

## Decisions

None yet. Open for Baird (the plan takes the default shown):

- Should the Vineland DataOne generator fleet (about 62 gas engines, 123 MW) be added as a `newplants` record on one verified source, with the Bloom fuel cells noted but not counted? Default: yes, as `operating` with an unpermitted note, if a document gives the count and size.
- Three cancelled units (Deepwater, Middlesex) may be live again. Default: check each in the PJM queue and the EIA planned sheet and raise a question only if a document shows revival.

## What the export already shows (2026-12-09 pull)

Scoped export: 63 unit rows at 31 plants. By status: 54 operating, 5 retired, 3 cancelled, 1 mothballed. No unit is announced, pre-construction or construction, so there is no development row to work. The unfiltered export holds 79 New Jersey rows. Largest plants: Bergen (1,401 MW), PSEG Linden (1,740 MW, 6 units), Linden cogeneration (974 MW), Red Oak (821 MW), West Deptford (755 MW), Newark energy center (735 MW), Bayonne (644 MW, 10 units) and Kearny (610 MW, 10 units).

## State context

See `scopes/us-nj/note.md` (inlined into every brief). New Jersey is all PJM, its utilities own no plants, nothing is licensed by the BPU, and NJDEP air permits are the plant record.

## Access probed 2026-12-09

| Source | Result |
|---|---|
| NJDEP Air Program Interest registry, ArcGIS layer 15 (mapsdep.nj.gov) | Open. 16,985 rows with coordinates. Read by `harvest_permits.py`. |
| NJDEP DataMiner and NJEMS (njems.nj.gov/DataMiner) | Home page opens with a cleared cookie. Every search POST is refused by the bot wall on four routes (plain requests, curl_cffi chrome and chrome124, GET with a query string, the cleared cookie). Human wall. |
| NJDEP air notices (nj.gov/dep/aqpp, dep.nj.gov) | Refused on every route. The newest Wayback copy is 2023. Human wall. |
| EPA ECHO air facility service | Open. 49 SIC 4911 facilities. |
| BPU Public Access (publicaccess.bpu.state.nj.us) | Needs a browser-impersonating session. Then open: keyword search, case page, document PDFs. Read by `harvest_psc.py`. |
| Pinelands Commission and Highlands Council (nj.gov/pinelands, nj.gov/njhighlands) | Open with a browser-impersonating session. Meeting pages under /pinelands/home/meetings/. Read by hand. |
| Vineland, Monroe, Millville, Sayreville, Camden, Lakewood, Bayonne agenda centers | Open. Read by `harvest_local.py`. |
| Woodbridge, Kearny, Linden, Newark, West Deptford, Pennsville, Burlington, Elmwood Park, Gloucester County planning | Not scripted (viewer pages or refusals). Human wall. |
| PJM interconnection queue | Open. Read by `pull_queues.py --state NJ`: 293 New Jersey rows. |
| Energy Master Plan and BPU capacity market report | Open (PDF). |

## Human walls (expected)

- NJDEP DataMiner: a person searches by program interest ID and saves the permit PDFs.
- NJDEP notice pages: a person copies the open notices.
- The eight local bodies listed in `harvest_local.py` under not scripted.

## New tooling (built in Stage A, each with an offline test on saved pages)

- `scopes/us-nj/njde_lib.py`: shared helpers for both Stage A states (plant matching, docket records, local record readers, harvest writers).
- `scopes/us-nj/harvest_permits.py`: registry and ECHO reader; writes `work/permits/<plant_id>.md`, `_unmatched.md`, `_notices.md` and `batches/us-nj/harvest/facilities.json`. Tests: `tests/test_harvest_permits_new_jersey.py`.
- `scopes/us-nj/harvest_psc.py`: BPU keyword search and case reader. Flags `--match-only`, `--terms`, `--docs`, `--max-dockets`, `--since`, `--no-docs`. A full run reads at most 60 dockets in full and 5 filings each. Tests: `tests/test_harvest_psc_new_jersey.py`.
- `scopes/us-nj/harvest_local.py`: agenda center reader. Flags `--match-only`, `--only`, `--max-files`. Capped at 30 files per body, newest first. Tests: `tests/test_harvest_local_new_jersey.py`.
- `scopes/us-nj/queues.json`: PJM settings and hand-set patterns for the NJ plants.

## Known leads the run must settle (leads only; nothing here is verified)

- Vineland DataOne and Nebius data center, Cumberland County: about 62 gas generators of 1.98 MW with no air permit, fined $1.07 million on 2026-09-22; 300 MW of Bloom fuel cells approved by the planning board on 2026-08-17. Links: [ENR on the fine](https://www.enr.com/articles/63694-nj-fines-data-center-1m-over-123-mw-of-unpermitted-generation), [WHYY on the stop-work orders](https://whyy.org/articles/vineland-data-center-stop-work-orders/), [SNJ Today](https://snjtoday.com/vineland-data-center/), [Floodlight](https://floodlightnews.org/new-jersey-data-center-federal-violation/).
- Reliability Resource Initiative uprates: 309 MW at Linden and 53 MW at Bergen (PJM Transition Cycle 2). Link: [PJM selection notice](https://insidelines.pjm.com/pjm-chooses-51-generation-resource-projects-to-address-near-term-electricity-demand-growth/).
- Live PJM gas requests: Sewaren C01-1086 (1,389 MW) and C01-1493 (45 MW), Linden C01-1495 (750 MW), AH1-715 and AH1-722, Bergen AH1-703 and AB2-092, Parlin C01-1075, Mickleton C01-1397, Valero Paulsboro AH1-701 (20 MW). Source: `batches/us-nj/harvest/queues.json`.
- PSEG Sewaren 7 (about 540 MW) construction lawsuit: check the in-service date and unit capacity. Link: [PSEG 10-Q](https://www.sec.gov/Archives/edgar/data/0000788784/000119312526332943/peg-20260630.htm).
- A Sayreville peaker restarted under an NJDEP consent order tied to new solar (October 2026 council hearing). Link: [Citizen Portal](https://citizenportal.ai/articles/11041967/New-Jersey/Middlesex-County/Sayreville/Council-hears-how-DEP-consent-order-ties-new-solar-projects-to-peaker-plant-emissions-reduction).
- Retirements delayed under the carbon rule and PJM deactivation notices. Links: [PJM deactivation study](https://www.pjm.com/-/media/DotCom/committees-groups/state-commissions/isac/2026/20260316/20260316-item-01---deactivation-study-report.pdf), [Oilprice on delayed peaker retirements](https://oilprice.com/Latest-Energy-News/World-News/US-Fossil-Fuel-Peaker-Plants-Delay-Retirement-as-AI-Power-Demand-Soars.html).
- Microsoft fuel cell campus coverage: [Measured AI](https://measuredai.substack.com/p/microsoft-new-jersey-ai-data-center). Fuel cells are not in the tracker.
- The Data Center Fair Share Act case at the BPU (EO26080463), read as a seed. Source: `batches/us-nj/harvest/psc_dockets.json`.

## The run

Pull and scope the export, run the validation report, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `pull_queues.py --state NJ`, `data_center_fleets.py --state "New Jersey"`, `irp_plans.py`, `match_ids.py`, `captive_lng.py`, then `build_state_brief.py` with every flag, the sweep, assemble and gate, per `docs/workflows.md` section 7.

## What done looks like

- Every one of the 31 plants has a record or a plain answer, every lead has a record or a coverage answer, every validation item is cleared by an edit, and every queue request and every resource plan is answered.
- The NJDEP permit record has a `permit_record` answer for every plant and every data center site at the threshold.
- All gates pass, `--closeout` prints CLOSE-OUT CLEAN and COMMENTS CLEAN, and the deliverable pair is stamped fresh.

## Stage status

- Stage A (2026-12-09): sources probed, harvesters and tests built, smoke runs written to `batches/us-nj/harvest/`. Stages B to F not started.
