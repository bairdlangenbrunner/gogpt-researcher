# GEM document hub + SOP index

**This is the one place for links to every GEM team document this repo relies on.**
Edit it freely — add a row when a new doc appears, mark a row superseded when a
cycle rolls over. Drive links need GEM Workspace access: read them via `gws-gem`
(read-only), never the Drive MCP connector; this repo never modifies Drive files. The
Editing Manual and the current cycle's Update sheet are **referenced, not
copied** — the repo's `docs/reference/` distillations carry only the working
rules an agent needs at batch time, and the live doc always wins on conflict.

## Current cycle — Q4 2026 (Sep 14 – Dec 24, 2026)

| document | what it is for | link |
|---|---|---|
| **Q4 2026 GOGPT Update V2** (Sheet) | researcher assignments, weekly schedule, country tips, QC checklist — the coordination source of truth | https://docs.google.com/spreadsheets/d/1xTcMPmwDfB1z3EcP6v3lg3y7Hcmo1wL_U8EJFQc9EtY |
| ↳ Researcher Country Assignments | per-country / per-US-state rows: assignee, in-dev MW + unit counts, priority level, days allocated, status (cols M–N are researcher-maintained) | `gid=0` |
| ↳ Weekly schedule | one column pair per researcher, one row per working day, the states/countries scheduled that day | `gid=752345112` |
| ↳ United States research | one row per US state: ISO/RTO, data sources, data-center gas, state notes, tips (the US "country tips") | `gid=136658633` |
| ↳ US IRPs | per-utility Integrated Resource Plan links and notes, grouped by state (Natalia's notes; Amalia pairs the tab with a web search for new IRPs and the plants they name, per state) | `gid=560668239` |
| ↳ Country tips trends | one row per country per cycle (Q4 2026 row is required output) | `gid=332853261` |
| ↳ QC/Country checklist | the mandatory per-country close-out checklist (DURING / Q4 docs / USA-only / OPTIONAL / END-OF-UPDATE blocks); how it maps onto this repo is planned in `notes/qc_checklist_plan.md` | `gid=1911792199` |
| ↳ Researcher Country Assignments, columns M and N | M = "Best Estimate for NEXT update (days)", N = "Q4 2026 status" (to do / in progress / done); the two columns the checklist asks researchers to fill | `gid=0` |
| ↳ Presentation Sign Ups, days_assigned, Researcher Allocations Q4 2026 | meeting + capacity bookkeeping | `gid=629176799`, `gid=741303039`, `gid=1070249029` |
| **Q4 2026 GOGPT Kickoff/Guide** (Doc) | cycle priorities, reminders, the important-links list, DB changes this cycle | https://docs.google.com/document/d/1WOw82iZp2yjJmckjHRjLXhBrrF7I_oHejwY3fOy869s |
| Q4 2026 GOGPT Update (Sheet, **superseded by V2**) | the kickoff doc still links this earlier copy; V2 above is the live one | https://docs.google.com/spreadsheets/d/1FPzJlFXKgOZ2uf5BU0CTGGkOGquXm9VrbrzM3Xx1Qms |

## Methodology (authoritative; distilled into `docs/reference/`)

| document | type | link |
|---|---|---|
| **GOGPT Editing Manual — September 2026** (current; last modified 2026-09-23). Has the update procedure: Starting Research, the status priority ladder under General Guidelines, Finishing Research incl. the Validation Report step | Doc | https://docs.google.com/document/d/1qUlWDDGLb0vX-bdsmB3gdFlqg-A-lv6wAIKjOAstSKE |
| GOGPT Editing Manual — March 2026 (**superseded** by the September 2026 doc above; distillations below were checked against this one) | Doc | https://docs.google.com/document/d/1CCtz2ITRpYkAaupEO7K-FuB3KXMv18mg_W6NpJNV9h8 |
| **Status Timeline Training** — milestone vs scheduled-event entry model (new in 2026) | Doc | https://docs.google.com/document/d/13lcRwK-gCg0Z5s_Qd-VjRnjvlsaragrRltRlxfXvdOk |
| ↳ status-timeline test database (practice only, not live) | web app | https://testdata2-gem-project-db-9960d182aa9b.herokuapp.com/units/ |
| GOGPT Editing Manual folder (a.k.a. GOGPT Training Center) — manual + supporting docs | Drive folder | https://drive.google.com/drive/folders/1JF6qrF8e5-q86v8qrdlVrTSzc29v5XLu |
| Introduction to Gas and Oil Power Plants (incl. list of common aeroderivative GTs) | docx | https://docs.google.com/document/d/12uC6OKq0_gx7zcg2Jgk7Cq5y28iSF2wK |
| Guide to GEM Documents (GOGPT) | Doc | https://docs.google.com/document/d/1wUg57Nw6Dum28wuMcw4LYnLu0OP6dU19k6mECjQTZjc |
| GEM Project Database Manual | Doc | https://docs.google.com/document/d/1mXWow4Q_7qU3s5KPHw34RvnZ_SjEhYNAB5ygS2oaNTs |
| GOGPT Wiki Pages Manual | docx | https://docs.google.com/document/d/1kj9VKwASLicxiJhuV8soe4WhlLoC_DXy |
| Immediate Ownership Guide | Doc | https://docs.google.com/document/d/1Eqat408hLd1o7OKBdNZoT5QUwYQ24mlUIn_-ubEBxeg |
| Subnational Standard Names (2026-03-05) — the only allowed State/Province spellings | Sheet | https://docs.google.com/spreadsheets/d/1UfbyoSNg5wuJelWybLJPffnb7wsxY55OmNdZqeNFjHU |
| Subnational manual cases (2026-03-31 DB dump; PM-decision dropdown) | xlsx | https://docs.google.com/spreadsheets/d/1BWOp3CPNhdIa-uSzk3l3qzzcJsUUEgNG |
| Europe Workflow Map (Europe researchers only) | Doc | https://docs.google.com/document/d/1ojXKNpdwH2l1B7obXA_MC86QkSF7mJtEEd9045DPh0U |

## United States

| document | type | link |
|---|---|---|
| **GOGPT United States Data/Research Guide** — EIA-860/860M field mapping, Sierra Club matching, RTO primer, Texas TCEQ pointer | Doc | https://docs.google.com/document/d/1MINDE8Y3rC2q4YCSQHYv2Tvv_M-icVPmOQ0n81sXsN0 |
| United States research tab / US IRPs tab | Sheet tabs | see Current cycle above |
| EIA-860 annual + EIA-860M monthly files | Drive folders | linked from the US Guide (folder links live there); the repo keeps the newest 860M file itself in `work/eia/` via `scripts/eia860m.py` from https://www.eia.gov/electricity/data/eia860m/ |
| **EIP IDs - Dec 2026** — newest EIP (Oil and Gas Watch) file: `OGW_ALLPowerPlants` (full list, column names on row 2), `NewforGEM_Plants`, `NewforGEM_Units`, `NewforEIP`. The ID GEM records is `facility__id` | Sheet | https://docs.google.com/spreadsheets/d/1ao4bNCR29svmxxGQvyuMFCNPEpwHJ1SQIGRM-CGNhD8 |
| **EIP_GEM IDs matched** — EIP (Oil and Gas Watch) gas plant projects with GEM location and unit ids; older working copy; superseded by EIP IDs - Dec 2026 | Sheet | https://docs.google.com/spreadsheets/d/14L3HqKEiP3GhHaWaotuf_pQiXvUT_xQtusokohch4Gg (`gid=72386477`) |
| **Sierra Club GEM-IDs-matched sheet** — "MATCHED IDs" tab | Sheet | https://docs.google.com/spreadsheets/d/11K84v5CPX38qb80ri8EFvPl2k2t7TR2MtWlZFXChAfc — **reference only, never cite or share outside GEM** |

## Source-finding and backlogs

| document | type | link |
|---|---|---|
| Gas/oil power plant data sources — by country | Doc | https://docs.google.com/document/d/1J4JHu_Sy5190nMGCUqw8B_0UQwVgopcNo8UJTXE-cRw |
| GEM trackers — possible updates (backlog; "gas/oil plants" tab) | Sheet | https://docs.google.com/spreadsheets/d/1GAXwGdI0UFeW9mFSxJhhR6MRBW7VDtlWBqsooVZyUzs |
| GEM data sources on energy projects | Doc | https://docs.google.com/document/d/1pBY78P2lEZb9cXnTXuwLl6JXKHwM5ZldX8UtFnTH9LI |
| Local terminology for power stations | Sheet | https://docs.google.com/spreadsheets/d/1nPNQJrJLRkDlFhPfMZMu6cuMEmSee4g3NQSqXnFShCw |
| GOGPT country files | Drive folder | https://drive.google.com/drive/folders/1M1kpE8dLJapU-I653A2r1ZuzxwWHrkX- |
| GEM National Reports | Drive folder | https://drive.google.com/drive/folders/1dedvh40sWY7N2VE2g1LVWhBYdLZU0Xsh |
| Research Resources | Drive folder | https://drive.google.com/drive/folders/1mLM0yBlrLbhFBiAoImTAWPMAjtZ23jgr |
| GOGPT project folder | Drive folder | https://drive.google.com/drive/folders/1UebqU-Rw70CvO5Vv81fPqovs5k827TRl |
| Captive power at LNG terminals — notes | Doc | https://docs.google.com/document/d/16icG8I27tQkttpq_dUseIARfE7-Rbnrk_ew7M1g2EQ8 |
| **Captive LNG sheet** ("Use this - Captive PPs_All Regions_08.03.2026.xlsx", linked from checklist row 6; xlsx on Drive; `scripts/captive_lng.py` downloads it through the work profile into `work/captive/` and reads it; 14 tabs: per region, Qualifying (>=50MW, or >=20MW for the EU) vs Excluded; columns Terminal, Terminal ID, Country and State on most regions, Hardware Type, Individual Unit MW, Aggregate MW, Qualifying Basis, Turbine class, References) | xlsx | https://docs.google.com/spreadsheets/d/19YvVT918PYHq_DkdvKWtoXYJ2Xl7l7R3 |
| LNG tracker 2026-03-13 download (captive-power-at-LNG input; the sheet's Terminal ID is this file's Project ID, so it supplies each row's country, state, status, owner, coordinates and the "Captive gas power plant GEM ID" the LNG team linked; `captive_lng.py` reads it alongside the sheet) | xlsx | https://docs.google.com/spreadsheets/d/1iOrpj-498jLR7QSkNRljUsgmfzRYNUfO |

## Team coordination

| document | type | link |
|---|---|---|
| GOGPT Team Meetings Rolling Agenda/Notes | Doc | https://docs.google.com/document/d/1Zlr0ev9K-YDHyjqY3CgK117eCFlyO0WA0Jhp6O_UC20 |
| `#gogpt-q-a` (researcher questions) | Slack | https://globalenergym-ufz6185.slack.com/archives/C02KS3JHJLQ |
| Database asks (minor DB changes) | Asana | https://app.asana.com/1/1200305284526705/project/1204455496936499/task/1212480375845024 |
| Database improvements | Asana | https://app.asana.com/1/1200305284526705/project/1204455496936499/task/1211902381685309 |
| Status timelines (DB feature) | Asana | https://app.asana.com/1/1200305284526705/project/1204455496936499/task/1208146381366636 |
| Linkages (DB feature) | Asana | https://app.asana.com/1/1200305284526705/project/1204455496936499/task/1211182222665162 |

## Prior cycles

| document | type | link |
|---|---|---|
| Q2 2026 GOGPT Update (assignments + checklists) | Sheet | https://docs.google.com/spreadsheets/d/1kZ2jettyoWW7GaSbZvQyJ_gvfa6AzHsIPtrVcBxjdAI |
| Q2 2026 Kickoff deck | Slides | https://docs.google.com/presentation/d/1ogHGPaDdJfXlg9P2ViVe-zyRUGSf9GKWh4fZs8DUst4 |

## SOPs in this repo (`docs/sops/`)

| SOP | file | run when |
|---|---|---|
| Update | `update.md` | working a country's (or US state's) existing plants/units in a cycle pass |
| Discovery | `discovery.md` | hunting plants/units missing from the tracker |
| Triage | `triage.md` | turning a fresh scoped pull into a prioritized worklist (incl. the 2y/4y inferred-status sweep) |
| QC | `qc.md` | batch gate before deliverables; country close-out |

Reference docs supporting them all live in `docs/reference/`; country-specific
source knowledge in `scopes/<tag>/note.md` (US states and Germany so far) and
`docs/country_notes/` (countries not yet moved, and `united_states.md`).

## Which distillation came from which doc

Distillations record the fetch date; when a distilled rule and the live doc
disagree, the live doc wins — update the distillation.

| repo file | source document(s) | last checked |
|---|---|---|
| `lifecycle_rules.md`, `unit_conventions.md`, `controlled_vocab.md` | GOGPT Editing Manual; Status Timeline Training | 2026-10-27 against the September 2026 manual; the alignment landed 2026-10-27, see `notes/manual_audit_2026-10-27.md` |
| `datasource_conventions.md` | GEM Project Database Manual (+ Editing Manual datasource sections) | 2026-07-27 |
| `wiki_pages.md` | GOGPT Wiki Pages Manual | 2026-07-27 |
| `source_roster.md`, `docs/country_notes/*` | Gas/oil power plant data sources — by country; United States research tab; US Data/Research Guide | 2026-09-15 (US) |
| `docs/sops/update.md` §3 cycle priorities, `docs/sops/qc.md` §6 checklist | Q4 2026 Kickoff/Guide; QC/Country checklist tab | 2026-09-15 |
| `campaigns/<quarter>/roster.csv` | the cycle's Update sheet (Researcher Country Assignments tab) | per refresh |
