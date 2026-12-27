# United Kingdom — batch index

One line per batch run: date, mode, what shipped, status.

- **2026-12-22 — update, full country sweep** — first UK run (scope tag `united-kingdom`, scope folder `scopes/united-kingdom/`). Capacity Market rule ruled by Dan O'Beirne on 2026-12-21: a GB Capacity Market agreement or NI capacity award goes into Status Detail only, never a status change by itself. Dan also ruled that all 109 new plants go to the review page, although that is far above the usual five per country before talking (2026-12-22).
  - **Briefs:** 130 of 148 plants with tasks (589 tasks: 187 validation report fixes, 60 location, 35 Beyond Fossil Fuels comparison, dead links in the database), 51 Sonnet research agents, and one scope-wide agent.
  - **Staged:** 622 unit edits (256 values confirmed with a new link, 140 fills, 226 changes), 181 questions, 2 watch items (Aldbrough gas storage; Haldane Energy Projects 1 to 6, 21,000 MW from one grid register entry with no site), 109 new plants, 1 new unit (Deeside second engine unit), 67 owner entities.
  - **Status changes (17):**
    - Connah's Quay CC1 and CC2 to cancelled (consent withdrawn 4 December 2026).
    - Net Zero Teesside to construction.
    - Deeside 2 and Hirwaun 1 to operating.
    - Knowsley IC to pre-construction.
    - Walpole CC1 to cancelled.
    - Pencoed IC from shelved to pre-construction.
    - Grangemouth Unit 1 to mothballed.
    - Inferred steps: Wrexham, Gateway (three units), Grangemouth GBTron and NEP, Maidenhead and Meaford.
  - **New plants (109 at first, 104 after the 23 December correction):**
    - 46 data center backup diesel fleets from Environment Agency permits (capacity blank because the permits give thermal input only; kVA estimates in the notes).
    - Five large gas projects: Nursling 1,500 MW, Protos 910 MW, Drakelow 380 MW, Didcot, Severn Road.
    - About 55 gas or diesel engine sites of 20 to 60 MW from the grid and Capacity Market registers.
    - Gas plants next to data centers: Curtis Hall Cardiff, Quest Park, Pinewood Nurseries.
    - Ashford Peaking, Fort Dunlop, Devonport, Stornoway, and Fishcross (cancelled).
  - **The Equinix Slough lead was wrong.** The harvest summary gave 41 generators and 190 MW; the permit says 89 diesel generators and 495.5 MW thermal input.
  - **South Hook CHP is not an add.** It was cancelled in 2016, before the 2020 cut-off.
  - **Linmere Island Data Centre is under the bioenergy tracker.** Its fixes are questions on the review page: the fuel order, 42 or 43 engines, and the February 2025 pre-construction date.
  - **Not open from here (human walls):** the Northern Ireland Environment Agency register (answers only UK connections), the SSE, SP Energy Networks, UK Power Networks and Electricity North West embedded capacity registers (sign-in or no data rows), the Ofgem licence register (sign-in), the Northern Ireland planning register (its data service answers but returned nothing for any plant), several council portals (Buckinghamshire, Durham, Inverclyde, Westmorland, Epping), and archive.ph (CAPTCHA). Full record in `scopes/united-kingdom/access_ledger.md`.
  - **Gate:** clean (`gate_report.txt`), `qc_checks.py --staged` clean on all six files, Beyond Fossil Fuels feedback written (`work/external/feedback_bff_united-kingdom_20261222.csv`, 17 rows, for Dan's R script only).
  - **Follow-ups:** found by the access ledger pass after assembly and not yet used, see `followups.md`.
  - **Correction, 23 December 2026 (after a reviewer's feedback).** Four of the five large gas adds rested on a single row of the national grid's connection register, which shows a grid agreement and not a project. The UK scope note had told the agents to treat a "Scoping" row as an announced add, copied from the US queue rule; Dan ruled that in the UK a register row is never an add by itself (UK only; the rule elsewhere is unchanged). Nursling (1,500 MW) and Protos (910 MW) became watch items with no project found; Didcot High Impact Green Energy Hub and Severn Road became watch items because their rows mix gas with storage, solar and wind and give no gas figure. Drakelow became a question: its 2018 consent had to be started by 12 January 2021 (consent page 6, condition 3) and no work has been reported, so it should not go in as pre-construction. Now 104 new plants, 6 watch items, 182 questions. The gate gained an advisory check, `grid-register-only`, for an unbuilt new plant whose only source is the GB register. Gate clean again.
  - **Status: ready for Dan's review in the local review app** (`review_app/server.py --scope united-kingdom`); no deliverable built yet.
