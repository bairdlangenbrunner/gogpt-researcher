# Louisiana update plan

Louisiana is a full-state update planned 2026-12-10 for Baird's own run (`notes/baird_states_run_plan_2026-12-10.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, parish record and news story. Scope tag `us-la`, postal code LA. This file covers Stage A only: the sources and the harvesters. The research is a later stage.

## What the export already shows (2026-12-10 pull)

The scoped export holds 122 unit rows at 65 plants. The status counts are 76 operating, 21 pre-construction, 9 announced, 7 construction, 4 retired, 3 mothballed and 2 cancelled. So 37 rows are in development. Louisiana has a very large captive fleet (refineries, petrochemical complexes and LNG terminals) and the biggest new load is data centers.

- Data center gas plants are in the export: Richland Parish power station (4 units, 3,121 MW), Franklin Farms and Pointe Coupee. The Meta Hyperion campus in Richland Parish is served by three Entergy combined cycle plants.
- Seven placeholder plants carry Cleco or SWEPCO plan names ("2025 IRP power station"). They are matched to a real project only when a filing names one, and they are left out of the plant name patterns on purpose.
- LNG export terminals: Plaquemines, Calcasieu Pass, CP2, Woodside Louisiana LNG (Driftwood), Cameron, Sabine Pass, Commonwealth and Lake Charles. Their power plants are in scope only as electrical nameplate, never compressor drives.

## State context

- **Grid.** Most of Louisiana is in MISO South (Entergy Louisiana, Cleco, the cooperatives). Northwest Louisiana is in SPP (SWEPCO). Entergy New Orleans is in MISO but is regulated by the New Orleans City Council, not the state.
- **Regulator.** The Louisiana Public Service Commission. Docket numbers start with U- (applications and certificates), I- (resource plans) and R- (rulemakings). The Valence portal at lpscpubvalence.lpsc.louisiana.gov answers anonymous searches. The New Orleans council uses UD- dockets.
- **Air permits.** The Department of Environmental Quality (LDEQ) issues air permits. Everything is in the Electronic Document Management System (EDMS), keyed by an agency interest (AI) number. The public notice table and the quarterly Air Permits Issued workbooks are statewide lists.
- **Tax breaks.** The Industrial Tax Exemption Program applications go to the Board of Commerce and Industry. Agendas name projects months ahead of permits.

## Access probed (2026-12-10)

- LDEQ EDMS: open JSON for facility and document search, no captcha. Page images of a scanned permit download from the viewer and are read with tesseract. The whole-PDF download needs a Google reCAPTCHA check.
- Public notices and quarterly workbooks: open.
- LPSC Valence: open form posts and PDF downloads.
- New Orleans council docket pages: open.
- MISO and SPP queues: open.
- Parish sites: Ascension (CivicClerk), East Baton Rouge, Plaquemines, St. James, Jefferson, Lafayette, Cameron, Bossier, St. Charles, Terrebonne and Caddo open. St. Charles, Jefferson and St. John need the browser-fingerprint step.
- Entergy Louisiana plan pages: blocked to a plain request, open through the fetch ladder.

## Human walls

- Calcasieu Parish Police Jury: no connection by any route tried, including the host variants, Wayback and archive.today. A person reads the agendas in a browser.
- Richland Parish Police Jury: the domain is parked and no site was found. A person asks the clerk.
- EDMS whole-PDF download: reCAPTCHA. Not needed, the page images carry the text.
- LDEQ Check Permit Status: loads rows by script and is not scripted. EDMS holds the same applications.

## Leads to settle

- Meta Hyperion, Richland Parish: the three Entergy combined cycle plants, the power station in the export, and the behind-the-meter question.
- Franklin Farms (LDEQ AI 248165 and 245286) and Pointe Coupee: the owner, unit count and permit status.
- The Entergy Louisiana 2027 plan cycle (the I- docket the company links is 32573; the December 2025 minutes name I-37764) and the Cleco interim plan of September 2025.
- MISO gas requests (18 gas or oil, 6 not matched to a GEM plant) and 28 requests that do not show a fuel, plus 4 SPP gas or oil requests.
- Data center sites found in the permit sweep at 50 MW or with generators and no capacity.
- LNG projects with new electric generation (CP2, Commonwealth, Woodside Louisiana LNG, Plaquemines expansion).

## Stage status

Stage A built 2026-12-10: sources, three harvesters, queues, resource plan list and tests are in place. The permit, commission and local harvests have been run in samples only; the full runs belong to Stage B. Resource plans for the cooperatives other than those listed in `irp_plans.json` still need a search by hand.
