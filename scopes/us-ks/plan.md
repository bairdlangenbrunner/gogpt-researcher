# Kansas update plan

Kansas is a full-state update re-run for Amalia Llano's review page. The October 2026 run (`batches/us-ks/staging/`, left untouched) was built under older rules, and Amalia entered edits in the database from 2026-10-21. This plan brings the scope up to the Stage A standard of `batches/run_records/amalia_stage_a_brief.md` and says what the next full run does. Scope tag `us-ks`. Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission docket, county record and news story.

## Decisions

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`). The October staging stays as the audit trail; the new run is assembled as a follow-on batch and the review page shows only what differs from what Amalia entered.
- Mode is `update`, every plant, in the order `worklist.py` gives.
- Models follow `docs/workflows.md`. The harvesters and the per-plant sweep run on Sonnet. The scope-wide agent, the resource plan reading and the location review run on Opus. Gates and merge calls stay in the main loop.
- A data center backup fleet at 50 MW summed nameplate, and a data center plant, are adds with Backup Power yes, never a watch item (the October coverage entry said watch item with case `data_center_hold`; that rule is gone). A site with generators and unknown capacity is an add with capacity blank. The team may hold backup power out of the database update, but research stages every fleet and the human decides at review.
- Batteries and storage are never raised (the Iron Horse Storage order in docket 27-EKCE-0149-PRE is storage and is skipped).
- A value Amalia set this cycle changes only when a verified document disagrees, and the card says so (see the baseline list below).

## What the export shows (2026-12-10 pull)

- 55 unit rows at 30 plants in the scoped export. By owner: Evergy Kansas Central 16 rows, Sunflower Electric 9, Kansas City Board of Public Utilities 8, Evergy Metro 5, City of McPherson 4, Evergy Kansas South 3, then Coffeyville, Chanute, Midwest Energy, Empire District, Kansas Power Pool and Sherlock Generation LLC.
- Three placeholder plants remain from Evergy Kansas Central's 2025 plan update: "Evergy Kansas Central 2025 IRP power station" 3, 4 and 5 (L100001063351, L100001063352, L100001063353). Stations 1 and 2 are gone from the export, resolved to real plants. The 2026 update (June 2026) changes the portfolio, so the three placeholders are read against it before they are kept.
- Real plants that came from placeholders or leads in the last cycle: Chisholm Trail Energy Center (L100001043000, the old Viola), McNew Generating Station (L100001023601), Sherlock Generation Project (L100001088900), Crooked Creek Energy Center (L100001088911) and Walnut Energy Center (L100001023564).

## Baseline units Amalia Llano edited this cycle (batches/us-ks/baseline_rows.json, since 2026-09-14)

18 unit rows, last updated 2026-10-21 or 2026-10-22: CML&P Generating Facility No. 2 (IC, operating); Chisholm Trail Energy Center (unit 1, construction); Clifton power station (unit 1 operating, unit 2 pre-construction); Crooked Creek Energy Center (unit 1, pre-construction); Evergy Kansas Central 2025 IRP power station 3, 4 and 5 (unit 1 IRP, announced); Hutchinson energy center (GT4, operating); Jeffrey Energy Center (Unit 2, timepoint 2, announced); Kaw power station (units 1, 2 and 3, retired); Lawrence Energy Center (Kansas) (Unit 4 and Unit 5, timepoint 2, shelved); McNew Generating Station (unit 1, construction); Sherlock Generation Project (unit 1, pre-construction); Walnut Energy Center power station (unit 1, pre-construction). A staged change to any of these says in its note that Amalia set the value and which document disagrees.

## State context the sweep needs

- Almost all of Kansas is in the Southwest Power Pool (SPP). Projects in its queue are named GEN, ERAS or ASGI with a year and number. The queue reader is a plain GET of the open CSV (`scripts/pull_queues.py --state KS`).
- The utility regulator is the Kansas Corporation Commission (KCC). Dockets are numbered like 27-EKCE-0149-PRE: year, utility code (the fourth letter E marks an electric company), number, type code. PRE is a petition for rate treatment of new generation under K.S.A. 66-1239, STG a siting permit (mostly transmission lines), CPL a compliance filing including the resource plan dockets, COC a certificate. Evergy's triennial resource plan docket is 24-EKCE-387-CPL.
- Air permits come from the Kansas Department of Health and Environment (KDHE) Bureau of Air, through KEIMS. KEIMS Data Explorer is open to scripts if every request carries a Referer header (see Access below).
- Evergy's two new combined cycle plants are Chisholm Trail (the old Viola, Sumner County, PSD construction permit CSD00088 final 2025-11-25) and McNew (Reno County). Evergy asked for rate treatment of more generation in 27-EKCE-0149-PRE (opened 2026-09-01) and 27-EKCE-0207-PRE (2026-11-24); the plants in those petitions are read in full.

## Access, probed 2026-12-10

Every attempt is in `scopes/us-ks/access_attempts.jsonl`.

- **KEIMS Data Explorer (`keims.kdhe.ks.gov/nsuite/nsite/ss/explorersites`)**: works with no sign-in when every request carries `Referer: https://keims.kdhe.ks.gov/nsuite/nsite/default/map/results`. Without it the service answers 400 with "Value cannot be null (uriString)"; the October note read that as a server failure and wrongly called the permit record unreachable. Responses are gzip. The profile services (`/nsuite/nsite/ss/api/nsite-explorer/default-mode/profiles/<path>`) and `/nsuite/ncore/downloadpdf/<id>` follow. The Air program has 5,950 sites; 162 with SIC 4911, 234 with NAICS 221112, 19 with NAICS 518210 (data processing).
- **KEIMS notice list (`/nsuite/ncore/ss/publicnoticeslist`)**: open. Nine air notices on 2026-12-10, including Edgerton Data Center CSP03389 (comment to 2026-12-14), Sunflower Electric Clifton OPAR00026 (to 2026-12-14) and Evergy Chisholm Trail Title V OPAR00027 (to 2026-12-21). The old KEIMS site search at `/nsuite/ncore/ss/` still answers 401.
- **KCC (`estar.kcc.ks.gov`)**: did not answer from this machine by any route. The secure and plain addresses time out, a real-Chrome render times out, and Wayback has no copy of the search page.
- **KCC-Connect (`kcc-connect.kcc.ks.gov/s/`)**: the commission's new case system, a Salesforce Experience site open to guests. Its own Aura calls give case search, case fields, filing lists and order lists; each filing and order has a public springcm download link that returns the PDF with a plain GET. This is the route `harvest_psc.py` uses. `Document_Href__c` answers 401; use `PreviewUrl__c`.
- **SPP queue**: the open CSV, 185 Kansas entries on 2026-12-10, 10 needing an answer.
- **sunflower.net** answers 403 to plain curl and loads through the fetch ladder (browser fingerprint). The sites of the commission, Kansas Power Pool, KMEA, BPU, Midwest Energy and KEPCO load with plain curl.
- **Evergy investor pages**: `https://investors.evergy.com/2026IRPUpdate` and `/2025IRPUpdate` are PDFs.
- **County and city sites**: seven bodies read through script (see "What a full run fetches"). The rest are listed in `local_records.md` with a reason and a clerk to ask.

## Human walls

- **estar.kcc.ks.gov**: unreachable from this machine; everything it held is in KCC-Connect. A person opens it from another network only for an old document link KCC-Connect lacks.
- **KCC filings that are not public**: no download. A person asks the commission's Docket Room.
- **Local bodies no script read**: Sumner (certificate failure), Wilson (no address answers), Reno, Finney, Lyon, McPherson, Labette, Sedgwick, Douglas, Wyandotte, Johnson, and the cities of Hutchinson, Winfield, Wichita, Lawrence and Garden City. A person asks the clerk (contacts in `local_records.md`).

## Known leads the run must settle

- **Evergy 2026 IRP update (June 2026)**: Kansas Central preferred plan adds gas combined cycle blocks around 2029 to 2032 (355, 355 and 710 MW) and Metro adds 440 MW of turbines; Missouri West adds 795 and 355 MW. Match each to a placeholder or a real plant; read all alternative portfolios.
- **27-EKCE-0149-PRE and 27-EKCE-0207-PRE**: Evergy Kansas Central petitions for rate treatment of "certain electric generation facilities". Read both petitions and their testimony for the plants named, and compare with the placeholders and with Chisholm Trail and McNew. Also 25-EKCE-207-PRE (all three Evergy companies).
- **Edgerton Data Center**: KDHE draft permit CSP03389 (31800 W 196th St, Edgerton, Johnson County, comment to 2026-12-14). Read the draft permit, the application and the Edgerton council records; a generator fleet at 50 MW or more is an add.
- **Chisholm Trail Title V draft OPAR00027** (comment to 2026-12-21) and PSD permit CSD00088: compare turbine count, model and megawatts with GEM.
- **Sunflower Clifton draft OPAR00026**: the three Titan 350 replacement turbines; check against Clifton unit 2 as Baird arranged it.
- **SPP queue**: GEN-2024-129 (969 MW gas, Labette County, new lead), ERAS-2025-006 (Reno County, McNew), ERAS-2025-008 (Viola), ERAS-2025-017 (623 MW turbine, Holcomb, Sherlock), GEN-2024-249 (737 MW gas, Jeffrey), ERAS-2025-031 (166 MW diesel, Quindaro), ASGI-2024-020 (124 MW gas, McPherson), GEN-2020-003 (58 MW, Winfield, Kansas Power Pool).
- **Data center leads from the October coverage**: Flint Hills Digital Campus, Beale Infrastructure, Digital Realty, Meta, Google, Panasonic; read `data_center_fleets.py` output and the KEIMS NAICS 518210 sites.
- **Retirements**: Kaw (retired status rests on EIA alone), Quindaro (EIA 2024 and GEM 2019), Lawrence conversion status, Hutchinson GT4 (70 MW in GEM, 129 MW in EIA).

## Stage status

Stage A finished 2026-12-10. Built: `ks_keims.py` (the KEIMS Explorer reader), `harvest_permits.py` (upgraded with the Explorer and `log_download`), `harvest_psc.py` (new, KCC-Connect), `harvest_local.py` (new), `queues.json` (SPP patterns checked against `pull_queues.py`), `irp_plans.json` (9 utilities or agencies), `coverage.json` and three offline test files with saved samples in `tests/fixtures/harvest_ks/`. The access proof is in `batches/us-ks/access_proof.json`. Not yet run in full: the three harvesters.

## What a full run fetches

- `harvest_permits.py`: the KDHE notice page and the KEIMS notice list, then the Explorer: about 400 searches to list candidate air sites (SIC, NAICS and name terms in four-way box splits), the profile of each power or data center site (about 6 calls each, a few hundred sites) and the permit and application PDFs since 2022 for each. Estimate 60 to 90 minutes. A 40-site trial took under 5 minutes.
- `harvest_psc.py`: about 40 case searches, then the fields, filings and orders of each docket since 2022 with a key type code or generation words in its synopsis (about 170 dockets) and up to 12 filings per key docket (30 for resource plan dockets). Estimate 40 to 60 minutes. A listing-only trial (`--no-docs`) took 4 minutes.
- `harvest_local.py`: 7 bodies, about 1,100 documents listed since 2024; the run reads each one, saved under `scopes/us-ks/work/local/`. Estimate 30 to 60 minutes (a listing-only dry run takes 3 minutes).

## What done looks like

`state_gate.py --state Kansas` passes, every coverage entry is answered, every lead above is a record or a coverage answer, and the baseline units are changed only on a verified disagreement.
