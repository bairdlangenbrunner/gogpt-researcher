# West Virginia update plan

Scope tag `us-wv`. Stage A written 2026-12-08 from the export as pulled that day: 27 unit rows at 14 plants. The batch goes onto the review page the main loop picks, in `update` mode, every plant, in `worklist.py` order.

## Decisions

None yet. Defaults the run takes unless Baird says otherwise are listed under the leads below.

## What the export shows

- 27 unit rows at 14 plants: 12 pre-construction (20,042 MW), 9 operating (948 MW), 2 announced (2,454 MW), 2 shelved (4,000 MW), 1 construction (600 MW) and 1 cancelled (842 MW).
- Plants and counties: Fort Martin and Longview (Monongalia), Harrison (Harrison), Wolf Summit Energy (Harrison), Pleasants Energy (Pleasants), Ceredo (Wayne), ESC Brooke County power I (Brooke), Axiall Natrium (Marshall), Moundsville (Marshall), CPV Shay (Doddridge), Ridgeline Facility (Tucker), Power Pleasant Campus (Mason), Adams Fork Harless and Adams Fork (Mingo).
- Fort Martin is both pre-construction and shelved because it carries a unit for the new combined cycle and an older shelved unit. Reconcile it with the commission case below.

## State context

See `scopes/us-wv/note.md`. PJM covers the whole state. The commission handles utility plants, DEP handles air permits, counties handle land use.

## Access, probed 2026-12-08

Every probe ran through `scripts/fetch.py` or the harvesters. `access_check.py --scope us-wv` proves 11 of 11 sources (2026-12-08 17:49).

- **DEP NSR applications page and published sheet.** Plain fetch works. The page lists the active applications and the sheet is the same data as CSV with the facility ID, which gives the county.
- **DEP document folders.** `apps.dep.wv.gov/Documents/DAQ/NSRPermits/<facility id>/Draft|Final/` list as plain index pages and the PDFs download. Older projects sit at `dep.wv.gov/daq/permitting/Documents/<project>/` and answer 401 when listed, but a direct file link works.
- **Title V page.** Works with plain fetch.
- **ESS public query.** A GET of `publicLogin.cfm` sets a cookie, then a POST to `ApQuery.cfm` with the applicant name returns the rows. It holds general permits and emergency generators, not R13 or R14 projects.
- **DEP public notice archive.** `apps.dep.wv.gov/listserv/api.cfc?method=searchArchive` returns JSON (query, listID=1, startDate, endDate, offset, count up to 500). The harvester pages it for every Air Quality notice. It was found by reading the page's own script, since the search form is built in the browser.
- **PSC WebDocket.** Case search by GET (`viewCaseForWebList.cfm`), activity lists (`tblCaseActivitiesList.cfm`) and filed PDFs (`ViewDocument.cfm?CaseActivityID=...&NotType=WebDocket`) all work with plain fetch. The folder root answers 403, so the proof uses a case search address. `ViewText.cfm` fails and is not used.
- **EPA ECHO.** The air facility service works without a key.
- **PJM.** `pull_queues.py --state WV` works. 44 serial and 11 cycle gas entries, 13 requests to answer.
- **County records.** Readable for Tucker, Monongalia, Mason, Grant and Wayne. See human walls.

## Human walls

- **Application Enhancer (`documents.dep.wv.gov`).** Documents behind an ESS row need a sign-in. DEP posts a shared guest login on its own pages. No script signs in. A person opens it only for a plant whose ESS row is the only record.
- **Old DEP project folders.** Listing answers 401. A person asks DEP records, or follows a link from a notice.
- **County records not posted.** Mingo (site under construction), Doddridge, Harrison, Marshall (schedule PDFs only), Brooke and Pleasants (no site reached), Putnam (one event page per meeting) and Hancock (separate portal), plus the Tucker planning commission and zoning board. Each is in `not_posted` in `local_records.json` with who to ask. Mingo and Putnam first.

## New tooling (built in Stage A, each with an offline test and saved sample pages in `tests/fixtures/`)

- `scopes/us-wv/harvest_permits.py`: NSR page and sheet, document folders, Title V, public notice archive, ESS and ECHO, matched to the export by facility ID, county and name. Writes `work/permits/*.md` and `.json`, `batches/us-wv/harvest/facilities.json` and `harvest_summary.md`. Smoke run: 8 plants matched.
- `scopes/us-wv/harvest_psc.py`: case search and filings, known cases pinned to plants (26-0108-E-CN to Fort Martin and Longview). Writes `batches/us-wv/harvest/psc_dockets.json` and `.md`.
- `scopes/us-wv/harvest_local.py`: reads county agenda and minutes files since 2024, and lists what it could not read. Writes `local_records.json` and `.md`.
- `scopes/us-wv/queues.json` and `irp_plans.json`: settings for `pull_queues.py` and `irp_plans.py`.
- Tests: `tests/test_harvest_permits_west_virginia.py`, `test_harvest_psc_west_virginia.py`, `test_harvest_local_west_virginia.py`.

## Known leads to settle (leads only, nothing staged; facts are from news and the DEP sheet and need a document)

- **Monarch Cloud Campus, Point Pleasant, Mason County.** 864 gas engines, about 2.16 GW, DEP permit R14-0042 issued about 2026-12-04, facility 053-00136. GEM has it as Power Pleasant Campus (pre-construction). Check capacity and owner against the permit. https://www.wvgazettemail.com/news/energy_and_environment/dep-issues-key-permit-for-mason-county-gas-fired-plant-to-support-data-center-campus/article_211c0687-bb27-4ebd-969e-77361d0b24f4.html and https://oilandgaswatch.org/alert/61882d74-36ba-45e4-9dc4-7f751b3ff572. The DEP notice archive also lists a Putnam County virtual hearing for the same company on 2026-11-19, so check the county.
- **Ridgeline Facility (Fundamental Data), Tucker County.** About 785 to 800 MW gas, DEP permit R13-3713 (facility 093-00034) issued August 2025, upheld by the Air Quality Board in February 2026, appeals dismissed 2026-08-26, opponents going to the state Supreme Court. GEM has it. Update status detail. https://westvirginiawatch.com/2026/08/31/advocacy-groups-to-ask-state-supreme-court-to-decide-jurisdiction-in-tucker-gas-plant-permit-appeals/ and https://wvpublic.org/story/energy-environment/regulators-reaffirm-approval-for-microgrid-generator-data-center-in-tucker-county/
- **TransGas Adams Fork, Mingo County.** Harless (R13-3714, near Holden) and Wharncliffe (R13-3715, facility 059-00134, also called Twisted Gun), about 2.4 GW each. GEM has both. Permit: https://dep.wv.gov/daq/permitting/Documents/Transgas-Adams-Fork/059-00134_PERM_13-3715.pdf
- **Fort Martin combined cycle, Maidsville, Monongalia County.** Mon Power and Potomac Edison, 1,200 MW, commission case 26-0108-E-CN approved 2026-11-17, petition for reconsideration filed 2026-11-30. GEM has Fort Martin and Longview units. Reconcile which GEM unit is the new plant and what the shelved row is. https://westvirginiawatch.com/2026/11/18/west-virginia-public-service-commission-approves-mon-power-plant-raises-electric-bills/ and https://www.utilitydive.com/news/firstenergy-utilities-get-approval-for-25b-gas-plant-in-west-virginia/875646/
- **Dominion Mount Storm combined cycle, Grant County.** 2.6 GW, four turbines, DEP application R14-0043 received 2026-07-24, facility 023-00003. GEM lacks it. Default: add as `newplants`, `pre-construction`, one source. https://governor.wv.gov/article/governor-morrisey-announces-26-gw-natural-gas-power-plant-grant-county-existing-coal. TerraSpark WV Energy Campus (coal, Grant County) is a different project.
- **Cumulus Group, Buffalo, Putnam County.** DEP application R13-3782, facility 079-00208, a data center with 288 diesel emergency generators. Add only if the summed nameplate reaches 50 MW (the data center rule). https://dep.wv.gov/daq/permitting/Pages/NSR-Permit-Applications.aspx
- **Appalachian Power, about 3 GW of new gas in three plants by 2031, sites not named.** GEM has two placeholder stations at 1,227 MW. Read the 2025 plan and any certificate case. https://www.newsfromthestates.com/article/gov-morrisey-announces-multi-billion-dollar-investment-west-virginia-power-plants
- **Mountaineer and Amos, Putnam and Mason counties.** Coal, possible gas conversion (Appalachian Power studied 40 and 100 percent gas by 2030). Settle in the Appalachian Power plan.
- **CPV Shay, Doddridge County.** DEP application R14-0041 (PSD, received 2026-01-09). GEM has it. Check status.
- **Empire Green Generation, Follansbee, Brooke County (R13-3555B).** Looks like a medical waste pyrolysis plant, not gas. Confirm from the permit and drop.
- **Longview, Monongalia County.** Permit R14-0024H on the DEP sheet. Check whether it covers the unit GEM lists.
- **Appalachian Power Point Pleasant emergency generator (G65-D595, 2025).** From the ESS query. Probably below the threshold. Confirm.
- **Off-grid law filings.** The first microgrid application was the Mason County project. Putnam and Berkeley data centers were certified without microgrids. Program: https://westvirginia.gov/wp-content/uploads/2026/04/Certified-Microgrid-Development-Program-2.pdf and https://westvirginiawatch.com/2026/06/11/wv-data-center-head-says-state-received-first-application-for-microgrid-certification-this-week/. Re-read the DEP notice archive for new generation notices in Stage B.

Defaults the run takes: every lead above that a verified source names, places in scope and sizes is added on one source under the low add threshold. Nothing waits for Baird.

## The run

Models: harvesters and the per-plant sweep on Sonnet; the scope-wide agent, resource plan reading and location review on Opus; gates and merge in the main loop.

- Stage A: done (this file and the tools above). Shared-file lines for `docs/reference/site_access.md` and `scripts/irp_sheet.py` are in the Stage A report for the main loop to apply.
- Stage B: fresh pull and scope filter, `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, `check_existing_links.py`, `data_center_fleets.py --state "West Virginia"`, `pull_queues.py --state WV`, `irp_plans.py`, `dedup_check.py`, `location_candidates.py`, `build_state_brief.py` with every option, `build_sweep_args.py`.
- Stage C: `state-sweep`, one agent per plant, then the scope-wide agent, resource plan reading and the location review pass.
- Stages D to G: as in `scopes/us-az/plan.md`.

## What done looks like

- Every one of the 14 plants has a record or a plain answer, every lead above has a record or a coverage answer, every validation item is cleared by an edit, and every queue request and resource plan is answered.
- The permit record, permit notice and local records entries in `coverage.json` each have an answer, and every data center site at the threshold has a `data_centers` answer.
- All gates pass and `--closeout` prints CLOSE-OUT CLEAN and COMMENTS CLEAN.

## Stage status

- Stage A (2026-12-08): tools, tests, coverage, queues and resource plan list written. Access proof 11 of 11. Nothing staged.
