# United States — Texas

Scope: the largest single GOGPT research assignment anywhere (Q4 2026: 15
researcher-days, priority **high**, ~122 GW in development per the assignments
tab). ERCOT-dominant, deregulated, data-center-driven gas boom. The
air-permit route (TCEQ) is the distinctive Texas source and is already
established in the data: TCEQ is the second most-cited domain in Texas Data
Source cells after EIA.

Snapshot from the scoped export of 2026-12-10: 281 plants, 605 unit rows, 210 rows in development. The table below is the older 2026-08-05 profile; re-derive at batch start.

Snapshot from the scoped export (pull of 2026-08-05; re-derive at batch start):

| | |
|---|---|
| unit rows / plants | 587 / 277 |
| operating | 344 |
| pre-construction / announced / construction | 155 / 36 / 8 |
| cancelled / retired / shelved / mothballed | 31 / 8 / 3 / 2 |
| rows flagged captive ("power" or "both") | 102 |
| rows with an ERCOT or EIA unit ID in Other IDs (unit) | 384 |

## State context

- Grid operator: **ERCOT** (≈90% of Texas load; not FERC-jurisdictional —
  regulated by the PUCT and the Legislature). Panhandle and East Texas edges
  sit in SPP and MISO; a plant's ISO matters for which interconnection queue
  it appears in.
- Regulator stack: **PUCT** (generator registration, CCNs, Texas Energy Fund
  loans), **TCEQ** (air permits — NSR, PSD, Title V), **RRC** (gas supply
  side only).
- Policy signals this cycle: **SB 6** (2025) — data centers co-locating with
  existing plants need PUCT approval; **SB 388** (passed Senate) would require
  half of new capacity to be dispatchable non-battery; the **Texas Energy
  Fund** In-ERCOT Loan Program is financing new dispatchable gas (PUCT
  control number 56896).
- Large state — research by status group first (in-development is ~200 rows),
  then by ISO edge cases; consider splitting operating-unit sweeps by region
  (Gulf Coast industrial / DFW / Permian / Panhandle) if a batch is split.

## Source ladder (Texas-specific; tiers per `docs/reference/source_roster.md`)

**Tier 1 — stand-alone for green**

- **ERCOT monthly GIS Report** (Generator Interconnection Status; EMIL product
  `pg7-200-er`, https://www.ercot.com/mp/data-products/data-product-details?id=pg7-200-er)
  — the backbone for in-development units. Use the *Project Details – Large
  Gen* tab, filter Fuel = Gas; record the IRN (`xxINRxxxx`) in Notes
  (the database has no ERCOT option in Other IDs). **JS-gated**: the monthly `docLookupId` rotates and hard-coded
  mirror URLs 404; download the latest xlsx in a browser or via the ERCOT
  Public API for `pg7-200-er`. Also the **CDR** (Capacity, Demand and
  Reserves) report for planned units with signed IAs.
- **TCEQ air permits** — RN (regulated entity) is the join key. **Every Texas plant gets its RN in the Notes box** (Dan O'Beirne 2026-11-24, see "TCEQ numbers go in Notes" below).
  - Central Registry / Records Online search by RN:
    https://records.tceq.texas.gov/cs/idcplg?IdcService=TCEQ_SEARCH
  - NSR permit search (Initial Permit Review → Electric Generating
    Facilities lists RNs): https://www2.tceq.texas.gov/airperm/index.cfm
  - NSR pending permits:
    https://www.tceq.texas.gov/assets/public/permitting/air/reports/applications/nsr-pending-permits.html
  - Title V operating permit notices:
    https://www.tceq.texas.gov/assets/public/permitting/air/Title_V/announcements/pnwebrpt.htm
  - Public notices search:
    https://www14.tceq.texas.gov/epic/eNotice/index.cfm?fuseaction=main.PublicNoticeShortResults
- **PUCT Interchange** filings (https://interchange.puc.texas.gov) — Texas
  Energy Fund NOI list (June 2024) and due-diligence list (Aug 2024), loan
  agreements, generator registrations.
- **EIA-860M** monthly inventory — status backbone for operating / retired /
  under-construction; EIA plant code → Other IDs (location), generator ID →
  Other IDs (unit). EIA-860 annual for ownership shares.
- **EPA CAMPD / ECHO** — unit-level CEMS emissions are the strongest
  "actually operating" evidence; ICIS-Air for federal permit status.

**Tier 2 — validates alone only if it names the plant and states the value; corroborate when cheap**

- Owner/developer IR and press releases; trade press (Power Engineering,
  Utility Dive, Data Center Dynamics); PRNewswire; local news.
- **Oil & Gas Watch** (Environmental Integrity Project) — its record IDs
  (`EIP: rec_…`) are already in Other IDs (location) for many plants; a good
  finder for permit-stage projects, cite the underlying TCEQ document.
- Data-center trackers (wattbridge, DCD) — finder only.

## Permit semantics → GEM status (proposed; confirm against the manual before staging)

| evidence | supports at most |
|---|---|
| air permit **application** filed / public notice | `announced` (moving toward `pre-construction` if land/financing also evidenced) |
| NSR/PSD permit **issued** | `pre-construction` — a permit is an approval, not construction |
| ERCOT IA signed + financial security posted | `pre-construction` |
| notice of construction start, TCEQ construction-commencement notice, CEMS certification | `construction` |
| first CEMS data / EIA-860M "operating" / ERCOT commercial operations | `operating` |
| permit **voided / expired / withdrawn** with no successor | evidence for `shelved`/`cancelled` clocks (record in Latest Activity) |
| permit **renewal / amendment** | "still alive" evidence — resets the 2y/4y inferred clock |

Permits state **heat input (MMBtu/hr) or turbine ISO ratings**, not net MWe.
Never copy a permit MW into Capacity without a generating-MW source; Gulf
Coast cogeneration permits mix steam and electric output.

## TCEQ numbers go in Notes

Dan O'Beirne ruled on 2026-11-24 that Texas air permit numbers are entered in the main Notes box. The database's Other IDs dropdown has no TCEQ option (checked 2026-12-08), so the number never goes in Other IDs.

- The number is the TCEQ regulated entity number: "RN" and nine digits, for example RN112095989. One site has one RN whatever the number of permits.
- For every Texas plant in the batch, existing or new, look for the RN and compare it with what Notes already holds. 107 of 281 Texas plants had one on 2026-12-08.
- Where to find it during research: the plant's own TCEQ permit documents and notices, and the TCEQ Central Registry search by name and county. The EIP match runs after the Texas research and fills in the numbers research did not find from EIP's state facility number column (Baird 2026-12-09), so research does not need to read the EIP sheet for this.
- A missing RN is a Notes edit. Notes is additive, so the staged text is the RN on a new line above the existing text, which stays word for word. Follow the form already in the tracker: the RN on its own line, then an air permit number or ERCOT request number on its own line when one is known (for example "RN112358460", "permit 182795").
- The note for the reviewer says where the RN was read: the link, the page and the line.
- A new plant gets its RN in Notes at the time it is added. If no RN exists yet, say where it was looked for.
- If Notes already holds a different RN from the one found, do not edit. Raise a question that names both numbers and where each came from.
- **ERCOT interconnection request number** (for example 26INR0560): when the researcher comes across one for a plant, add it to Notes the same way, on its own line. Do not search for it (Baird 2026-12-09). 35 Texas plants have one already.
- Leads from EIP: the "EIP IDs - Dec 2026" sheet's `NewforGEM_Plants` tab lists 16 Texas facilities and `NewforGEM_Units` 5 Texas units that EIP thinks GEM lacks. They go to the scope-wide agent as leads, researched like any lead; the EIP sheet is never the citation.
- Permit numbers are recorded for Texas only for now (Baird 2026-12-09). In other states do not add them.

## Harvesters and where the sources are (built 2026-12-10, `scopes/us-tx/plan.md` has the access detail)

- **TCEQ was in a cyber incident on 2026-12-10**: `www.tceq.texas.gov` showed a temporary homepage, and `records.tceq.texas.gov`, `www2`, `www14` and `www15` timed out. The harvester reads the newest Wayback copy of each TCEQ list and leans on the Central Registry open data on `data.texas.gov` (five regional datasets, JSON, up the whole time), which gives every plant's RN, every air permit number (program `AIRNSR`) and Title V permit (`AIROP`) by site and customer name. Rerun `harvest_permits.py` when TCEQ is back to list and read the Records Online documents.
- `harvest_permits.py` writes `scopes/us-tx/work/permits/<plant id>.md` (with the RNs found by name, ready for the Notes line once confirmed), `_rn_table.md` (every Texas plant and its matched RNs), `_unmatched.md`, `_leads.md`, `_applications.md` and `batches/us-tx/harvest/facilities.json`. A name match is a lead: confirm the county and the owner before an RN goes in Notes.
- `harvest_psc.py` reads the Public Utility Commission's Interchange (case style and utility name searches, filing lists, PDFs) into `psc_dockets.json`. Texas Energy Fund projects: 54999 (program), 55812 (completion bonus grant), 55826 (In-ERCOT loan program rule and reports), 56896. Each loan applicant's own case is found by the "Texas Energy Fund" search.
- `harvest_local.py` reads the Comptroller's state-wide Chapter 313 list and its JETI list (the JETI "Fossil Fuel Electric Power Generation" rows are gas plant leads: NRG THW GT, NRG Cedar Bayou 5, NRG Greens Bayou 6, Energy Forge One in Pecos-Barstow-Toyah ISD) and the county agendas it can walk. Chapter 312 abatements are county and city matters with no state list.
- Queues: ERCOT (the reader in `pull_queues.py`), SPP, MISO, and El Paso Electric by hand from its active queue PDF (three El Paso County gas requests with no GEM plant on 2026-12-10, 3,000 MW, 516.8 MW and 1,033.6 MW). ERCOT request numbers go in Notes, never Other IDs.
- Registry search by name over-matches retail sites (Walmart and H-E-B standard permit registrations for Enchanted Rock backup fleets show up as "EGUS" entities). A fleet is an add only at the summed nameplate threshold (50 MW).

## Where the date of an earlier status step comes from (built 2026-12-22)

Every undated step in the validation report is looked for in these sources, in this order, before a "not found" question is written. Pre-construction is dated by the day the air permit was applied for, never the day it was issued.

- **The state's gas turbine list**: https://www.tceq.texas.gov/downloads/permitting/air/memos/turbine-lst.xlsx, sheet "Issued Turbine Air Permits". The Received column holds the application date, and amendments are written in the same cell ("amend 7/12/24" is the one that added Elk Station unit ELK4).
- **The Central Registry open data** on data.texas.gov: `https://data.texas.gov/resource/<dataset>.json?additional_id_text=<permit number>`, tried in each regional dataset (`9iad-hrn8`, `msah-s2rv`, `t34q-qzi3`, `tzyg-j7q4`, `5eqq-7nad`). `affil_begin_dt` is the day the permit was tied to the site. It is close to the application date (the same at 30 of 34 new sites checked, a little earlier at 4), so it needs a `period_note`. `status_dt` is not a received date.
- **The ERCOT monthly report**, Project Details tab: the study and agreement date columns date an announced step.
- The state air permit search at `www2.tceq.texas.gov/airperm/` answers again, but its search page says the page does not exist (tried 2026-12-22), so it is still down for research.

## Research tips

- Start every plant from its IDs: EIA plant code and generator IDs in Other IDs, ERCOT request number and TCEQ RN in Notes. If any is missing, adding it is in scope (US-only rule: match GEM IDs to EIA-860M, EIP, Sierra Club).
- CC blocks: EIA lists CTG-1/CTG-2/STG-1 separately with a shared Unit Code;
  GEM tracks the block as one unit (`docs/reference/unit_conventions.md`).
  The existing Other IDs (unit) cells already hold the comma-joined EIA
  generator IDs for the block — keep that pattern.
- Data-center gas: mark **captive** + industry type Data Centre; the
  Emergency/Backup checkbox is unit-level and only for true backup gensets.
  Many Texas announcements are behind-the-meter — still in scope if ≥50 MW
  generating.
- TCEQ Records Online URLs are query/session links that rot — cite the
  stable document URL and let `url_verifier.py` capture a Wayback snapshot.
- Similarly named plants elsewhere in the US carry the state abbreviation in
  the plant name (`Riverside (OK) power station`).

## Gotchas

- Export `State/Province` is `Texas` (never `TX`); the assignments tab uses
  `United States - Texas`.
- Capacity: shaft/mechanical-drive turbines at compressor stations and LNG
  terminals show up in TCEQ permits — out of scope unless they generate.
- Many pre-construction rows date from the 2024–2025 data-center rush and
  may already be stale; the 2y inferred-shelved clock will start biting in
  Q4 2026–Q2 2027. Check ERCOT GIS withdrawal before inferring.
- Another researcher's tooling (Supabase / Xata storage URLs) appears in some
  2026 Data Source cells — they are file mirrors, not independent sources.

## Open items

- Resolved 2026-12-08: the database has no Other IDs option for TCEQ or ERCOT, so both numbers go in Notes. Resolved 2026-12-09: the ERCOT number is added when the researcher comes across it, not searched for.
- Texas-specific discovery escalation threshold (the default "more than ~5
  candidates → stop and talk" will trip on the ERCOT queue alone).
- The calibration pilot is dropped (Baird 2026-12-10, the pipeline has matured); Texas runs the full state in four chunks, see `scopes/us-tx/plan.md`.

## Update notes

- *2026-09-15* — created from the Q4 2026 Update sheet's "United States
  research" Texas row, the GOGPT US Data/Research Guide, and the 2026-08-05
  scoped export profile. Texas is scheduled 2026-11-05 → 2026-12-01 on the
  assigned researcher's weekly plan; this repo's pilot runs ahead of that.
