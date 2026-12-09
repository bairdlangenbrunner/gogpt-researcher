# Minnesota update plan

Minnesota is a full-state update prepared 2026-12-09 on the Arizona, Arkansas and Kentucky pattern (`scopes/us-az/plan.md`, `scopes/us-ar/plan.md`, `scopes/us-ky/plan.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county and city record and news story. Scope tag `us-mn`. This is the research plan for the run; Stage A (sources and harvesters) is built and described below.

## Decisions

None yet. Open for Baird before Stage B:

- Whose review page the batch goes onto (no reviewer is named in the request).
- Whether the Minnesota harvesters may open Chrome on the machine that runs the batch. The MPCA permit service and the PUC eFiling site answer only a real Chrome (see Access). `scopes/us-mn/mn_browser.py` starts one with its own profile and takes the shared Chrome lock, so it cannot run beside another Chrome harvest.

## What the export already shows (2026-12-09 pull)

- 46 unit rows at 30 plants, all in the scoped export. Status: 34 operating, 4 retired, 4 announced, 3 pre-construction, 1 shelved. About 6,073 MW operating, 1,965 MW announced, 469 MW pre-construction, 650 MW shelved.
- Plants by owner: Great River Energy 12 rows, Northern States Power (Xcel Energy) 11 plus 3 under Xcel Energy Inc, Minnesota Power or ALLETE 4, Rochester Public Utilities 3, Minnesota Municipal Power Agency 3, Invenergy 2, and one each for Amazon, Flint Hills Pine Bend, Glencoe, Hutchinson, MEC Holdings, Otter Tail, Panamint and the Southern Minnesota Municipal Power Agency.
- In development: Boswell Unit 3 gas refuel (364.5 MW, announced), Lyon power station (2 x 210 MW, pre-construction), Rochester power station (50 MW, announced), Steele Energy Station (49 MW, pre-construction, under the 50 MW threshold), and two placeholder rows, Minnesota Power 2025 IRP (750 MW) and Xcel IRP (800 MW).
- Shelved: the Amazon data center (650 MW of diesel generators at Becker). The PUC docket says up to 600 MW from about 250 generators.
- The unfiltered export holds coal and bioenergy plants at Boswell, Sherco and others; they stay visible for conversions and shared plants.

## State context the sweep needs

- Grid. Almost all of Minnesota is in MISO. Xcel's northwest and a few co-ops touch SPP. The queue reader covers MISO only.
- Regulator. The Public Utilities Commission (PUC) regulates the investor-owned utilities and approves certificates of need (Minn. Stat. 216B.243) and site permits (216I.05). Generation of 50 MW or more at one site, including data center backup generation, needs both. Natural gas gets an environmental assessment. Diesel over 80 MW needs a full impact statement. The Environmental Quality Board and the MPCA run environmental review, and a data center goes through an environmental assessment worksheet or an areawide review before its air permit.
- Air permits. One agency, the Minnesota Pollution Control Agency (MPCA), issues every air permit. The record is What's in My Neighborhood (WIMN). Public notices are on comment.pca.state.mn.us. Permits that go to public notice are a small part of the record, so the permit record is the one to search.
- Resource plans. Xcel Energy and Minnesota Power file with the PUC on a cycle. Great River Energy, Otter Tail, the Southern Minnesota Municipal Power Agency, Minnesota Municipal Power Agency, Missouri River Energy Services, Dairyland, Basin and Minnkota file too. The small municipals file none.
- Data centers. The 2025 data center law defines a data center as 100 MW or more of load and sets very large customer rules. The PUC approved Xcel's large load tariff on 2026-05-15. Backup diesel fleets are the generation in most Minnesota proposals, and the PUC voted on 2025-02-28 that a fleet at this size needs a certificate of need.
- Clean energy law. Utilities must reach 100 percent carbon-free power by 2040, which shapes plans: Boswell Unit 3 gas refuel instead of coal, a rejected 750 MW combined cycle plant, and small peaking plants.

## Access, probed 2026-12-09

Everything was run through `scripts/fetch.py` first, then through real Chrome. Three routes were tried on each site that failed.

Works with plain requests:

- Public notice pages, `https://comment.pca.state.mn.us/projects`. An EngagementHQ site, one page per draft permit, with the notice, draft permit and technical support document PDFs.
- Environmental Quality Board project search, `https://web-api.pca.state.mn.us/eqb-submittal/projects/search/<count>?title=<words>&pub-date-from=<date>`. Plain JSON.
- EPA ECHO air facilities (`get_facilities`, `get_qid`). Plain JSON.
- MISO queue JSON (`https://www.misoenergy.org/api/giqueue/getprojects`), read by `pull_queues.py --state MN`.
- Legistar APIs for Dakota County, Northfield and Olmsted County, AgendaCenter pages (Monticello, Becker, Owatonna, Sherburne County, Wright County, Goodhue County), Farmington's CivicWeb portal and Hermantown's CivicClerk.
- The PUC resource plan page and the PUC power plant projects page (`puc.eip.mn.gov`).

Works only in a real Chrome:

- MPCA WIMN and its data service, `https://services.pca.state.mn.us/api/v1/wimn/`. A Radware bot check. curl, `curl_cffi` and a replayed Chrome cookie all get a captcha page. Chrome driven over the DevTools protocol passes, and so does a PDF download if Chrome's PDF viewer is turned off. `scopes/us-mn/mn_browser.py` does both and the harvester caches every answer.
- PUC eFiling, `https://efiling.web.commerce.state.mn.us`. A Cloudflare Turnstile check, the same route. The docket list service `/api/dockets` and the document table `/documents?doSearch=true&dockets=NN-NNN` both answer inside Chrome, and the files download there too. The old edockets address no longer connects.

Walls (three routes each, none got through):

- Energy Environmental Review and Analysis (EERA), `mn.gov/eera`. The bot check; the eFiling docket carries the same documents.
- MPCA permit application tracker (Tableau). The csv export gives only a count.
- Eleven city and county sites that did not connect or post no archive; each reason is in the `not_posted` list of `local_records.json`: Rosemount, Faribault, Rochester, North Mankato, Cannon Falls, Pine Island, Hampton, Elk River, Lyon County and Marshall, Steele County, St. Louis County, Duluth and Hibbing, Nobles County, and Olmsted County after March 2026 (PrimeGov).

`access_check.py --scope us-mn` on 2026-12-09: 15 of 17 sources proven, 2 behind a person's action (the two Chrome-only services, because the check cannot open Chrome).

## Human walls (expected)

- WIMN and eFiling if Chrome does not start on the batch machine; a person saves the permit or docket PDFs by hand.
- The EERA site and the MPCA application tracker, as above.
- The cities listed above, when a lead sits there (Rosemount for Meta, Cannon Falls for Tract, Pine Island for Google, Hampton for Oppidan, Faribault for Archer, Elk River for CloudHQ).
- The Sierra Club sheet rows and the Update sheet tab, which are Baird's pastes by design (checklist row 38).

## Manual rules the run leans on

The same as Arizona: the add threshold is one verified source, a status change is green only on two independent publishers, Status Detail and Notes are additive, capacity is electrical nameplate, backup fleets are adds at the summed nameplate threshold, every validation item is cleared by an edit, and every queue request and every resource plan is answered.

## New tooling (built in Stage A, each with an offline test on saved sample answers in `tests/fixtures/harvest_mn/`)

- `scopes/us-mn/mn_browser.py`: a small real Chrome driver on the `cf_clearance.py` internals. `get(url)` returns JSON or HTML, `download(url, dest)` saves a PDF, and it restarts Chrome every few pages so the shared browser lock is released between calls.
- `scopes/us-mn/harvest_permits.py` (`tests/test_harvest_permits_minnesota.py`): WIMN by name, owner, city and data center word, activities, permit actions and the newest permit documents; the MPCA public notices; the Environmental Quality Board projects; ECHO. Writes `work/permits/<plant_id>.md`, `_unmatched.md`, `_notices.md`, `index.json` and `batches/us-mn/harvest/facilities.json` and `harvest_summary.md`.
- `scopes/us-mn/harvest_psc.py` (`tests/test_harvest_psc_minnesota.py`): the eFiling docket list by type, year and word, the document table of every power docket, the key filings downloaded and read. Writes `psc_dockets.json` and `.md`. `--match-only` rebuilds from the saved files with no network.
- `scopes/us-mn/harvest_local.py` (`tests/test_harvest_local_minnesota.py`): the Virginia local records harvester with Minnesota bodies, leads and walls. `--match-only` rebuilds from the saved files.
- `scopes/us-mn/queues.json` for `pull_queues.py --state MN`, `coverage.json`, `irp_plans.json`.

## Known leads the run must settle (each becomes a record or a coverage answer)

Found by web search on 2026-12-09. Leads only: nothing here is verified, and several come from search summaries.

Data centers with on-site generation. No Minnesota data center with a described on-site gas plant turned up. The generation in every proposal found is diesel backup.

- Amazon, Becker, Sherburne County. About 250 diesel generators, up to 600 MW, certificate of need docket PT7151/CN-24-435. The PUC voted 4-0 on 2025-02-28 that the fleet needs a certificate. Amazon paused the site in 2025. This is probably the shelved 650 MW row. https://www.startribune.com/microsoft-building-data-center-in-becker-xcel-stress-on-grids/600344079 (Microsoft's neighbor site) and the PUC docket above.
- Microsoft, Becker. About 325 MW per a tracker, stage unknown. https://cleanview.co/data-centers/minnesota/becker-data-center-1987
- Tract, Farmington, Dakota County. Up to 12 buildings, $5 billion, final planned unit development approved. One local source says 708 MW and 236 backup generators. https://blandinonbroadband.org/2026/09/09/coalition-for-responsible-data-center-development-withdraws-lawsuit-due-in-farmington-to-litigation-costs-dakota-county/
- Meta, Rosemount, Dakota County. Operating campus listed at 200 to 999 MW, diesel backup, and a "minor source" air permit route reported in July 2026. https://www.startribune.com/700m-meta-data-center-in-rosemount-can-move-ahead-after-key-approval/600311735
- Google, Hermantown, St. Louis County. Minnesota Power agreement for about 700 MW of new clean resources, city approvals on 2026-10-30. https://www.mprnews.org/story/2026/10/31/hermantown-approves-controversial-google-data-center-during-late-night-meeting
- Google, Pine Island, Goodhue County. Xcel agreement for 1,900 MW of new clean energy, state permits pending, a court halt in May 2026 and a reported settlement in October. https://www.kttc.com/2026/09/30/developers-host-informational-session-state-permits-loom-over-pine-island-data-center/
- Scannell, Monticello, Wright County. 550 acres, 150 MW or more, council vote moved to 2026-12-17. https://www.mprnews.org/story/2026/12/01/monticello-postpones-vote-hyperscale-data-center
- Tract, Cannon Falls, Goodhue County. 240 acres, first building 2029, generator number undisclosed. https://cleanview.co/data-centers/minnesota/tract-cannon-falls-technology-park-2174
- Oppidan, Hampton and North Mankato. Frozen in November 2025 over the 12 to 18 month state backup generator permit timeline. https://www.startribune.com/developer-halts-two-minnesota-data-centers-over-permits-for-backup-generators/601507579
- CloudHQ, Elk River (operating, under 200 MW) and a Geronimo campus in southwest Minnesota with wind, solar and battery. https://www.startribune.com/in-minnesota-farm-country-a-plan-for-a-4-billion-data-center-takes-root-with-vast-wind-solar-and-battery-projects/601512205
- Archer Datacenters in Faribault and the Nobles County AUAR (read through the Environmental Quality Board database).

Large load tariffs and state rules.

- 2025 data center law, Session Laws 2025, 1st Special Session, Chapter 12: 100 MW or more of load, very large customer rules in Minn. Stat. 216B.1622.
- Xcel large load tariff, docket E002/M-25-289 (number from search results), approved by the PUC on 2026-05-15. Very large customer is 100 MW or more of new load, a 15 year default term, 80 percent minimum bill.
- PUC jurisdiction per a state agency slide deck of July 2026: generation over 50 MW at one site, including data center backup, needs a certificate of need and a site permit. Three large load tariff dockets (one per investor-owned utility) are due by December 2026.
- Fresh Energy white paper, 2026-03-16: the 100 percent clean law covers utilities, not private behind-the-meter plants, but the PUC still permits them. https://fresh-energy.org/wp-content/uploads/2026/03/Data-Centers-WhitePaper-031626-Final.pdf

Coal to gas and new utility plants.

- Boswell Unit 3 (Minnesota Power), 355 MW refuel to gas by 2030, approved 2026-09-10 in E015/RP-25-127. Unit 4 deferred to the next plan. https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas
- Minnesota Power 750 MW combined cycle plant. Rejected as premature on 2026-09-10, so the 750 MW placeholder row probably needs a status change. https://www.sierraclub.org/press-releases/2026/09/mn-power-ordered-continue-investigating-alternatives-new-gas-plant
- Xcel Lyon County Generating Station, 2 x 210 MW, certificate of need E002/CN-25-145 and site permit G002/GS-25-154, reported approved in April 2026, in service 2028. The 800 MW Xcel placeholder may duplicate it. https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/
- Great River Energy 2026 to 2040 plan: two new gas combustion turbines with oil backup, 280 MW in 2031 and 140 MW in 2032, sites not chosen. Not in GEM. https://greatriverenergy.com/wp-content/uploads/2026/05/2026-2040-GRE-IRP-FINAL-4-24-2026.pdf
- Otter Tail Power 2027 to 2041 plan: a new 50 MW gas plant for 2031 to 2032, site not named. https://www.businesswire.com/news/home/20260515440406/en/
- SMMPA Austin Energy Station, 49 MW, described in a February 2025 Steele County resolution. It may be the same project as Steele Energy Station. https://www.power-eng.com/gas/turbines/caterpillar-natural-gas-fired-power-plant-planned-for-minnesota/
- Chaska Energy Park, Carver County, up to 50 MW of gas engines proposed in 2016 by the Minnesota Municipal Power Agency. May already be built. https://www.power-eng.com/gas/turbines/minnesota-utility-proposes-50-mw-gas-plant/
- Rochester Public Utilities 2026 supply request for proposals, which may include gas. https://www.acespower.com/wp-content/uploads/2026/08/Rochester-2026-RFP.pdf
- Nemadji Trail Energy Center, 625 MW, Superior, Wisconsin. Outside the state; Minnesota Power dropped its purchase. https://www.startribune.com/northern-minnesota-utility-drops-plan-to-use-energy-from-controversial-wisconsin-gas-plant/601549819
- GRE Cambridge 2 dual fuel conversion, docket ET2/GS-22-122. Cambridge is in GEM.

Industrial and captive generation. None at 50 MW or more found. Check Rapids Energy Center (Grand Rapids, Minnesota Power, on the Blandin mill site), Mesabi Nugget, Flint Hills Pine Bend (in GEM) and the Iron Range taconite plants.

Things to check against the database: Amazon 600 MW versus 650 MW; the 750 MW Minnesota Power row; Boswell Unit 3 approval; the Lyon County status and the Xcel 800 MW row; and the new GRE, Otter Tail, Chaska and Austin items.

## The run

Models: harvesters and the per-plant sweep on Sonnet; the scope-wide agent, resource plan reading and location review on Opus; gates and merge in the main loop.

- Stage A (this one): tools, probes, coverage, plan and note.
- Stage B: a fresh pull and scope filter, then the harvests (`harvest_permits.py`, `harvest_psc.py`, `harvest_local.py`, each with Chrome free), `check_existing_links.py`, `data_center_fleets.py --state Minnesota`, `pull_queues.py --state MN`, `irp_plans.py --state Minnesota`, `dedup_check.py`, `location_candidates.py`, `build_state_brief.py` with every option, `build_sweep_args.py`.
- Stage C: the `state-sweep` skill, one agent per plant or plant group, shards, then the scope-wide agent, the resource plan reading and the location review pass.
- Stage D to F: assemble, repair, add the question fields, `state_gate.py` until clean, `qc_checks.py --staged` at zero errors, build the review package and publish.
- Stage G: the review, then decisions into the build, deliverables and close-out.

## What done looks like

- Every one of the 30 plants has a record or a plain answer, every lead has a record or a coverage answer, every validation item is cleared by an edit, and every queue request and every resource plan is answered.
- The MPCA permit record, the public notice feed and the local records each have a `permit_record`, `permit_notices` and `local_records` answer, and every data center site at the threshold has a `data_centers` answer.
- All gates pass, `--closeout` prints CLOSE-OUT CLEAN and COMMENTS CLEAN, and the deliverable pair is stamped fresh.

## Stage status

- Stage A (2026-12-09): built and tested. See the tooling list. Smoke runs wrote `batches/us-mn/harvest/` (`facilities.json`, `psc_dockets.json`, `local_records.json`, `queues.json`, `irp_plans.json`).
