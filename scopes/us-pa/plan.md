# Pennsylvania update plan

Pennsylvania is a full-state update planned 2026-12-10 on the Georgia and West Virginia pattern (`scopes/us-ga/plan.md`, `scopes/us-wv/`). Scope tag `us-pa`, postal code PA. Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county record and news story. This plan is written so a cheaper session can run it. Every script runs from the repo root unless it says `scripts/`. Pennsylvania is Baird's own state in the run plan (`notes/baird_states_run_plan_2026-12-10.md`), worked on the personal login.

## What the export already shows (2026-12-10 pull)

- 61 plants and 117 unit rows in `scripts/gem_export_gogpt_scoped.csv` (column `State/Province` equal to Pennsylvania): 71 operating, 13 announced, 13 pre-construction, 13 construction, 4 cancelled, 1 mothballed, 1 shelved and 1 retired. That is 39 units in development.
- In development: Homer City Generating Station (Indiana County, construction and pre-construction), Bruce Mansfield (Beaver, construction), Brunner Island (York, announced), Montour (Montour County, pre-construction), Armstrong Gas (Armstrong County), Fort Cherry (Washington County), Project Hummingbird (Greene), Wyalusing Energy Center (Bradford), Amazon Salem Township (Luzerne) and Amazon Falls Township (Bucks), Lancaster Data Center, TECfusions Keystone Connect (Westmoreland), Zediker Station (Washington), Aliquippa and Midland data center campuses (Beaver), Gouldsboro, Project Boson and Dickson City (Lackawanna), Lackawanna Energy Center (shelved) and Project South Mon (no county in the export).
- Several plants have a blank or wrong county or city (Hunlock, Amazon Salem Township, Project South Mon). Fix those in the location step.

## State context the sweep needs

See `scopes/us-pa/note.md`. In short: all of Pennsylvania is in PJM, the electric utilities are wires-only, DEP is the air permit authority except in Allegheny County and Philadelphia, and land use is decided by townships and boroughs.

## Stage status

Stage A (sources built, 2026-12-10): `coverage.json` (23 sources, all proven by `scripts/access_check.py --scope us-pa` except where a human wall is named), `queues.json` and the PJM harvest, `irp_plans.json`, `note.md`, the three harvesters `harvest_permits.py`, `harvest_psc.py` and `harvest_local.py` with offline tests, and `access_attempts.jsonl`. Not started: the per-plant sweep (Stage B), assembly and gates (Stage C).

## Access, probed 2026-12-10

- DEP eFACTS opens (the certificate chain is incomplete, so requests runs with verification off for ahs.dep.pa.gov). The facility search takes a name, pages 12 rows at a time, and needs the Referer header on the pager. Date range searches do not work for a script, so the harvester searches by name and by permit number prefix.
- DEP issued permit documents: an open folder of about 3,900 PDFs at files.dep.state.pa.us. Not complete, but daily.
- Pennsylvania Bulletin: plain issue pages, 101 issues since 2025-01-01.
- Allegheny County: the county site answers 403 to plain curl and opens through the fetch ladder's browser fingerprint route (`cf_impersonate`). The notice PDFs need the same route. The Regulated Entities Portal needs an account.
- Philadelphia Air Management Services: plain curl works.
- PUC document search: GET the page for the `ufprt` token, POST with a title or utility name. The docket search returned nothing and is not used.
- PJM queue: `pull_queues.py --state PA` works (466 Pennsylvania requests, 33 to answer).
- Local sites: county sites open; Luzerne, Lancaster and Westmoreland run CivicPlus Agenda Centers, Allegheny and Lackawanna run Legistar (the Legistar web API refuses this machine, the calendar HTML is read), Beaver, Indiana and Falls Township post PDF links. Lancaster's Agenda Center timed out for several minutes after repeated requests on 2026-12-10 (a rate limit) and then answered again, so the harvester spaces its requests and searches by term.

## Human walls

- Allegheny County Regulated Entities Portal: needs an account; a person asks the Air Quality Program for permit files by installation number.
- Washington County (Laserfiche WebLink) and Greene County: no agenda files a script walked. Listed in `NOT_POSTED` in `scopes/us-pa/harvest_local.py` with the plants in each county.
- Township and borough bodies (Salem, Upper Burrell, Archbald, Dickson City, Gouldsboro, Midland, Aliquippa, Shippingport): several sites did not connect. The leads are found through the county packets, news and DEP notices.

## What a full run fetches

- `python3 scopes/us-pa/harvest_permits.py` reads about 100 Bulletin issues, the Allegheny County and Philadelphia notices, ECHO, eFACTS by name for the plants and leads (the slow step, about 30 to 60 minutes) and the permit documents of every power-like facility. Output in `scopes/us-pa/work/permits/` and `batches/us-pa/harvest/facilities.json`.
- `python3 scopes/us-pa/harvest_psc.py` runs about 90 searches on the PUC document search and reads up to 8 documents per key docket (10 to 20 minutes).
- `python3 scopes/us-pa/harvest_local.py` reads agendas and minutes since 2025-01-01 from eight county and township bodies (30 to 60 minutes; Beaver and Falls Township are the largest).
- `python3 scripts/pull_queues.py --state PA` (done 2026-12-10, rerun at batch start) and `python3 scripts/irp_plans.py --state Pennsylvania` (downloads the three planning reports).

## Known leads the run must settle

- Homer City (Indiana County): the redevelopment site has a plan approval received 2025-04-04 under "HOMER CITY GENERATION LP" in eFACTS and several PJM requests (C01-1097 at 1,736 MW, C01-1250, AH1-734) at the Homer City 345 kV. Read the plan approval and the operating permit changes.
- Susquehanna and Amazon (Luzerne): PJM requests C01-1195 and C01-1592 at Susquehanna 230 and 500 kV and the Amazon Salem Township site.
- Bruce Mansfield (Beaver): C01-1243 at 2,500 MW and the Shippingport site.
- Hatfield 500 kV in Greene and Fayette counties: gas requests with no GEM plant matched.
- Lackawanna 500 kV: Archbald, Dickson City, Gouldsboro and Project Boson.
- Springdale (Allegheny County): a county data center project page, matched to the GEM plant "Allegheny Energy power station".
- PUC large load dockets: PPL Electric P-2026-3065185 and P-2026-3065186, P-2024-3047290, the en banc hearing M-2025-3054271 and the large load model tariff work. They name data center customers.
- Allegheny County notices naming emergency generator fleets.

## Manual rules the run leans on

The rules in `CLAUDE.md` apply as written: the add threshold is low, an owner goes on every add, batteries are never raised, every data center fleet is answered under `data_centers`, the validation report items become edits, and every queue request and resource plan is answered in `coverage.json`.

## What done looks like

`scripts/access_check.py --scope us-pa` shows every source proven or with a human wall sentence, the three harvesters have run and their outputs load in `build_state_brief.py --harvest`, `python3 -m pytest tests -q` passes, and `state_gate.py` gates `access-proof`, `access-ledger` and `permit-system` pass.
