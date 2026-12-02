# Arizona update plan

Arizona is a full-state update for Amalia Llano's review page, prepared 2026-11-24 on the Wisconsin, New Mexico and Kentucky pattern (`scopes/us-wi/plan.md`, `scopes/us-nm/plan.md`, `scopes/us-ky/plan.md`). Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county and city record and news story. Scope tag `us-az`. This is the research prep only: the plan and the state note. Nothing in Stage A has been built yet, and no coverage file, queue settings, plant list, briefs or staging exist.

## Decisions

Settled by the request (Baird 2026-11-24):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`, https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL). Add `batches/us-az/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives (31 priority-1 rows first, then the operating rest, then the 13 cancelled rows).

Answered by Baird 2026-11-25 (these settle the list below): project calls, including the three new siting cases, Desert Sun and Saddleback and the APS placeholders, are the run's to make and go on the review page as staged suggestions under the usual rules, nothing waits for Baird; shared plans are read as often as the state needs; the order is Virginia, Wyoming, Utah, Arizona, Georgia, then North Carolina.

For Baird to confirm before Stage C (the plan takes the default shown unless he says otherwise):

- Nobody appears to be working Arizona now. No note carries "ALQ42026" and no row was edited in November 2026. Default: run it now. Dan O'Beirne edited Coolidge, Desert Sun and Marigold in August 2026 (notes tagged "DOB Aug'26"), so his values on those three are the starting point and change only on a document.
- Should the three new gas plant applications found in the commission docket (Steele Energy Center, Sunridge Power, and the APS Saguaro expansion) be added as `newplants` on one verified source each? Default: yes, as `announced`, under the manual's low add threshold. Their status moves to `pre-construction` only if a permit application is found.
- Desert Sun (APS, Gila Bend) and the EIA plant Saddleback Generation Station (Copia Power, 1,250 MW, same point) look like one site or two competing projects. Default: one question in the `qa` lane on Desert Sun, and Saddleback added as its own plant only if a document shows a different owner and project.
- The seven "APS 2023 IRP power station" placeholders (512, 448, 486, 80, 863, 206 and 79 MW). Default: keep them while the newest APS plan still lists the same capacity and years, restate them in the note when it changes, and never delete one without Baird's say.
- Cazador del Sol is marked `exact` with no dataset point. Default: treat it as a location task like the others and re-check the accuracy.
- The utility rows on the IRP sheet for Tucson Electric Power and UNS matched no plant, although TEP owns Gila River, Springerville, Sundt and Demoss Petrie. Default: Stage A checks the owner alias in `irp_sheet.py` and fixes the match, not the data.

## What the export already shows (2026-11-24 pull)

Scoped export: 128 unit rows at 42 plants. By status: 80 operating, 27 announced, 13 cancelled, 4 mothballed, 2 pre-construction, 2 construction. The roster row counts 31 units in development, 13,492.5 MW. The worklist (`work/worklist_us-az.csv`) has 31 priority-1 rows, 84 priority-5 rows and 13 priority-9 rows. The unfiltered export holds 145 Arizona rows. The extra rows are coal and bioenergy: Cholla units 1 to 4 (retired), Navajo Generating Station units 1 to 3 (retired), Snowflake White Mountain (bioenergy, 27.2 MW), and the coal timepoint 1 rows at Coronado, Springerville, Sundt and Apache.

Who touched the rows: Sarah Clark 54, Andrew Mkali 44, Jenny Martos 16, Dan O'Beirne 6, Amalia Llano 5 (Kyrene, 2025-07-02), Natalia Fretz 2, one blank. Last Updated runs from 2021-10 (48 rows) through 2026-05 (38 rows) to 2026-08-07. Latest Activity is blank on 124 of 128 rows. Notes carry "AM" and "AL" prefixes, "NF 6/4/24" seven times, and one "AM 12/26" that looks like a typo for a date.

Someone working the state now: no. See the first item in Decisions.

In development, plant by plant:

- APS 2023 IRP power stations 1 to 7 (L100001081907 to L100001081913): placeholders at 512, 448, 486, 80, 863, 206 and 79 MW, announced, start years 2032, 2033, 2035, 2030, 2031, 2036 and 2037. Each unit is named "1 IRP". The APS plan lists 2,674 MW of combined cycle and combustion turbine capacity in 2030 to 2037. Natalia Fretz edited station 2 in January 2026.
- Desert Sun (APS, Gila Bend): CT1 and CT2 at 631 MW each (532 unfired) and a phase 2 at 738 MW, announced, 2029 and 2031. A Title V application is dated 2026-05-14. Overlap with EIA's Saddleback is in Decisions.
- Red Hawk GT, 396.8 MW, APS, construction, 2027.
- Sundance CT11-12, 99.2 MW, APS, pre-construction, 2026. The Sierra Club list shows CT12 operating.
- Coolidge (SRP): COE13-18 at 297 MW operating 2026, COE19-24 at 297 MW construction 2027. The 2-13 to 2-16 units (51 MW) are cancelled. EIA gives unit 1 at 60.5 MW against GEM's 576.
- Marigold Energy Center (SRP): 675 MW, announced, 2033. Commission siting docket L-00000B-26-0375-00268, Pinal County.
- Coronado units 1 and 2, timepoint 2 (SRP): coal-to-gas, 410.9 MW each, announced, 2029. EIA still lists them as coal and operating.
- Springerville (TEP): units 1 and 2 timepoint 2 at 424.8 MW announced 2030, and unit 4 timepoint 2 at 458.1 MW announced 2029 with a planned retirement in 2029. All coal-to-gas. A completed comment thread (January 2026) says SRP plans to convert unit 4 to gas by the end of 2029.
- Apache (AEPCO): GT7 and GT8, 84 MW, pre-construction, 2027. Unit 3 timepoint 2, 204 MW, announced, 2027. GT3, GT4 and ST1 are mothballed. Unit 2 timepoint 2 shows a 2018 start year against EIA's 1979. Unit 3 timepoint 2 holds EIA generator ID ST3, which has no match in EIA.
- Black Mountain (UNS Electric): units 3 to 6 at 50 MW each, announced, 2028.
- Mohave Energy Park (Mohave Electric and AEPCO, 50 percent each): 196 MW, announced, 2026. GEM holds two turbines. EIA plant 69773 lists GT1 and GT2 at 60.5 MW each, so there may be more.
- Gila Bend power generation station (Gila Bend Power Partners): 845 MW, announced. EIA says cancelled or postponed at 170 MW.
- Cazador del Sol (Seguro Energy Partners): 490 MW, announced, 2028.
- Griffin Energy Project (Copia Power Devco, Pinal County): 500 MW, announced.
- Project Baccara (Takanock LLC, Maricopa County): 702 MW, announced, 2030. A data center campus on aeroderivative turbines. The county Board of Supervisors approved it 4 to 1 on 2026-06-05. The county air permit and EPA Region 9 review are pending. Luke Air Force Base conditions apply.
- Vermaland La Osa (Vermaland LLC, Pinal County): 2,000 MW, announced.

Odd things to settle:

- Agua Fria AF7 and AF8 (50 MW, built 2022) show as terminated on the Sierra Club list.
- Sundt unit 4 timepoint 2 has a 2015 start year against EIA's 1967.
- Ocotillo GT3 to GT7 are 162 MW in GEM and 140 MW in EIA.
- Copper Crossing (SRP) has nine cancelled units and two operating (CXGT1, CXGT2, 2024), and no EIA generator ID.
- One row has no researcher name.
- The validation report says 21 of 39 plants have errors: 37 items to fix by research, 0 by hand, 24 ignored as coal-only. Most are "a step in the status history has no date". The rest are CCS sources at Apache unit 3 timepoint 2 and Sundt unit 4 timepoint 2, and the owner and location sources for Coronado and Sundt. Each is cleared by an edit (Update SOP §3, row 7).
- Assigned comments: 0 open, 4 completed.
- No-tracker units: none.

## ID join results to read with care

`match_ids.py` against EIA-860M (September 2026, released 2026-10-23): 42 plants, 30 research tasks, one ID to type (Mohave Energy Park, EIA 69773), four Sierra Club sheet rows to fill (Copper Crossing CXGT1 and CXGT2, Apache GT5 and GT6, unit unresolved), no EIP rows.

- Possible new plants: North Loop (TEP, EIA 6088, 107.8 MW operating, four turbines from 1972 and 2001) and Saddleback Generation Station (EIA 69595, Copia Power, 1,250 MW announced).
- Apache ST3 has no EIA match. Coronado and Springerville matched only without the gas filter, because EIA shows them as coal only. Their timepoint 2 rows read as "operating" in EIA, which is the coal plant. Do not treat that as a status finding.
- EIP lists Red Hawk and Black Mountain as proposed and Coolidge as under construction.
- Coolidge cancelled units 2-13 to 2-16 line up with EIA generators COE13 to COE16, which need a look.
- The IRP sheet rows for TEP and UNS matched no plant (see Decisions).

## State context the sweep needs

Full detail goes in `scopes/us-az/note.md`. In short:

- No ISO or RTO. There is no queue file to read. Queues are each utility's open-access transmission queue.
- The Arizona Corporation Commission (ACC) regulates APS, TEP and UNS. It does not regulate SRP, the electric cooperatives (AEPCO, Mohave Electric and others) or the federal Western Area Power Administration. Any plant of 100 MW or more or any line of 115 kV or more needs a Certificate of Environmental Compatibility (CEC) from the commission's Power Plant and Transmission Line Siting Committee.
- Air permits are split four ways: ADEQ for the state, Maricopa County Air Quality Department, Pima County DEQ, and Pinal County Air Quality. Maricopa and Pinal are where the data center fleets are.
- Resource plans: APS (2023 IRP and any newer one), TEP and UNS (2023 plans and any newer), SRP's own Integrated System Plan (not filed with the ACC), AEPCO and the Arizona co-ops, and WAPA.

## Access, probed 2026-11-24

Everything below was run through `scripts/fetch.py` unless noted. A status of 000 means the connection failed and gets a retry in Stage A (www versus bare host, `--render`, Wayback) before it is called anything.

Works, no wall:

- ACC eDocket. `edocket.azcc.gov` is a script-built page, but it calls an open, anonymous JSON service at `https://efiling.azcc.gov/api/edocket/`. `POST searchByDocketDetailRequest` with a JSON body works, for example `{"searchAsString":true,"descriptionContains":"Certificate of Environmental Compatibility","currentPageIndex":0,"rowsPerPage":25,"rowsToSkip":0}`, or `{"docketNumber":"..."}`. Without `searchAsString` the description match is fuzzy (357 hits for "Desert Sun"). `GET docket/<numeric docketID>` returns the documents (with `imageNumber`, `filedBy`, `filedDate`), events and decisions. A docket number string returns 400, so go through the search first to get the numeric ID. `GET getCaseTypes` lists case types. A document PDF is a plain GET at `https://docket.images.azcc.gov/<imageNumber>.pdf` (a 17 MB file and an 87 KB file both came down). The edocket `GetDocumentFile` route returns only the page shell, so do not use it. This needs one new harvester, not a human.
- ADEQ (`azdeq.gov`, Drupal). Plain curl gets 403. `fetch.py` loads it through `cf_impersonate`. The public notice list is `https://azdeq.gov/PublicNotices` (also `/notices`) and works that way. It showed an Agua Fria recycled water notice dated 2026-11-17. A web search also turned up air notices for an Apache Generating Station permit revision (posted May 2026), an AEPCO Mohave Energy Park permit (hearing 2026-08-06) and a Yuma Cogeneration renewal (posted 2026-08-27). Those come from search snippets and each needs opening.
- Pinal County (`pinal.gov`, CivicEngage). Plain curl gets 403 and `fetch.py` loads it through `cf_impersonate`. The Air Quality page address is not yet found (two guesses gave 404). Find it from the home page links.
- Maricopa County Air Quality Department (`maricopa.gov`, CivicEngage). Plain fetch works. The public notice page `https://www.maricopa.gov/1624/Public-Notices` lists each notice with a facility number, proposed permit number, permittee and a "View Documents" link (about ten rows were on the page). The Title V page is `https://www.maricopa.gov/2434/Title-V-Permit-Information` and Permit Engineering is `https://www.maricopa.gov/1817/Food` (the slug is odd but it is the real page). Guessed paths 1824, 5651, 1850, 1851, 1862, 5001 and 5333 all returned 404, so follow links, do not guess. The county's permit record search (the full set of issued permits, not only the notices) is not yet found.
- EPA ECHO (`echodata.epa.gov`). The air facility service answers without a key: `air_rest_services.get_facilities?output=JSON&p_st=AZ&p_sic=4911&p_act=Y` returned a query ID and 34 active electric utility facilities, which `get_qid?qid=<id>&pageno=1` pages through. Use it as a cross-check on the permit lists, never as a citation for a plant value.
- LBNL Queued Up (`emp.lbl.gov/queues`) loads through `cf_impersonate`. The entity codes for Arizona utilities (APS, SRP, TEP, UNS, and others) still need reading from the workbook's "03. Complete Queue Data" tab before `queues.json` can be written.
- SRP (`srpnet.com`) home and Integrated System Plan pages load. The transmission page guess returned 404, so find it from links.
- `azcc.gov` and `wapa.gov` load with plain curl. `tep.com` loads, but the IRP path guess returned 404 (the plan itself is at `docs.tep.com`, see the IRP sheet).

Needs more work:

- `air.azdeq.gov` (an ADEQ air permits site that search results point to, for example `/node/11263`) answers with a Cloudflare "Just a moment" page, even after `fetch.py` opened real Chrome. Treat that as unfinished, not as a wall. Stage A retries it with `--render`, a visible Chrome session, the same route under `azdeq.gov`, and the Wayback lookup. Only if all fail is it a human wall (Baird signs in or clears the challenge).
- Pima County. `pima.gov` loads, but guessed air quality addresses redirect to unrelated pages and `deq.pima.gov` failed to connect. Find the Pima DEQ permit page from the home page links or from the EPA Region 9 Arizona permitting page, which lists the permitting authorities.
- APS (`aps.com`) loads, but its resource planning page gave status 000 through `fetch.py`. The 2023 IRP PDF address is on the IRP sheet. The newest APS plan and the APS and TEP all-source request for proposals are found through the ACC docket search, not the utility site.
- AEPCO (`aepco.coop`) gave status 000. Retry.
- Utility queues. The APS transmission queue on the OATI OASIS site (`oasis.oati.com`) gave status 000 from the guessed address. The APS, SRP and TEP queue pages need finding. If a queue turns out to be a login or a form, script it (never a wall). If a queue has no public listing, LBNL is the fallback.
- Arizona Corporation Commission business records (`ecorp.azcc.gov`, owners of project companies) not yet probed. If a CAPTCHA appears it is a human wall.
- County and city planning records (Maricopa, Pinal, Mohave, Yuma, La Paz, Cochise, Navajo and Pima counties, Gila Bend, Buckeye, Casa Grande, Coolidge, Florence, Eloy and Mesa) not yet probed. Identify each platform (Legistar, CivicPlus, Granicus, Municode) in Stage A.

New host tricks to record in `docs/reference/site_access.md` when Stage A confirms them: the ACC eDocket JSON service and image host, and `cf_impersonate` for `azdeq.gov` and `pinal.gov`.

## Human walls (expected)

None proven. Candidates, each only after the full ladder fails:

- `air.azdeq.gov` challenge page.
- ACC corporate search, if it puts a CAPTCHA in front of an owner lookup.
- The Sierra Club sheet rows and the Update sheet tab, which are Baird's pastes by design (checklist row 38).

## Manual rules the run leans on

- Add threshold is one verified source and a low bar (Discovery SOP §3.1). Missing start year, owner, turbine model or exact point never block an add.
- A data center backup engine fleet at 50 MW summed nameplate is an add, never a skip. Capacity unknown means add with capacity blank (`data_center_fleets.py`, gate `data-centers`).
- Status change is green only on two independent publishers. Status Detail and Notes are additive, newest on top.
- Capacity is electrical nameplate, never compressor-drive or MWt. Coal-to-gas conversions are separate timepoint rows (`docs/reference/lifecycle_rules.md`).
- Shelved and cancelled units never get a start year. A mothballed unit never gets a retired year.
- Never cite gem.wiki, globalenergymonitor.org or abarrelfull. A Wayback copy is citable. The Sierra Club list is reference only. Cleanview, interconnection.fyi and everydatacenter.com are leads and never the only support for a value.
- Every add clears the web form checks (`docs/reference/web_form_validation.md`, gate `add-basics`), including Technology and a dated milestone.
- Every validation item is cleared by an edit (row 7). Coal-only units are ignored.

## Guardrails (all exist; nothing to build)

`state_gate.py` gates: `access-proof`, `statewide-coverage`, `permit-system`, `local-records`, `chase`, `ids_followup`, `dedup`, `queues`, `data-centers`, `irp-plans`, `validation`, `location`, `add-basics`, `additive`, `questions`, `watch-case`, `access`, `unit-names`, `headers`. `qc_checks.py --staged` must pass with zero errors. `--closeout` must print CLOSE-OUT CLEAN and COMMENTS CLEAN.

## New tooling (build in Stage A, each with an offline test on saved sample pages)

Follow `scopes/us-wi/harvest_*.py` and `tests/test_harvest_*_wisconsin.py`, built on `scripts/harvest_lib.py` (`get`, `wayback_url`, `harvest_out`, `docket_cache`, `report_failure`, `tag_batch`).

1. `scopes/us-az/harvest_acc.py`, the commission docket harvester. Search `searchByDocketDetailRequest` for every GEM plant name, owner and county, for case types CEC (siting), resource planning, all-source request for proposals and utility rate or data center dockets. For every hit fetch the numeric docket, list the documents and download the PDFs from the image host into `scopes/us-az/work/` (a docket copy cache). Output a per-docket summary. Offline test: a saved search response and a saved docket response. Seeds:
   - E-99999A-25-0058 (resource planning 2024 to 2026, docketID 29496).
   - E-99999A-22-0046.
   - E-00000A-25-0227 (transmission assessment review, docketID 29682).
   - RE-00000A-22-0029 (all-source request for proposals and IRP rulemaking).
   - E-00000A-25-0069 (data center rate classes).
   - E-01345A-16-0131 (APS and Aligned Data Centers).
   - The siting dockets under Known leads.
2. `scopes/us-az/harvest_permits.py`, the air permit harvester. One reader per agency, each its own `permit_record` entry in `coverage.json`:
   - ADEQ: the notice list, the air permit record site once access is settled, and the facility pages for every GEM plant and lead.
   - Maricopa: the public notice table (facility number, permit number, permittee) plus the county's permit record search once found. Every notice for a generating or data center facility gets its documents read.
   - Pima DEQ and Pinal County: their notice lists and permit records, same method.
   - EPA ECHO paging as a cross-check list of active power facilities by county.
   Offline test: a saved Maricopa notice table, a saved ADEQ notice page and a saved ECHO page.
3. `scopes/us-az/harvest_local.py`, the local records harvester, with `role: local_records` entries per county and city (agendas, packets, rezonings, special use permits, development agreements, tax abatements) for Maricopa, Pinal, Mohave, Yuma, La Paz and Cochise counties and Gila Bend, Buckeye, Casa Grande, Coolidge, Florence, Eloy, Mesa and Queen Creek. Start with each lead and in-development plant. Offline test on one saved agenda page per platform type found.
4. `scopes/us-az/queues.json` for `pull_queues.py`. It has MISO, PJM and SPP readers, none of which cover Arizona. Use the `lbnl_entities` map (as in `scopes/us-ky/queues.json`) for the Arizona utility entities once the codes are read from the workbook, with the `owner` regex for APS, SRP, TEP, UNS and AEPCO and `known` for the matched GEM plants. Then add a utility reader if one of the OATI queues can be read in full (APS first). A queue with no reader is answered by hand as `market <name>` in `coverage.json`. Offline test: the LBNL mapping on a saved sample.
5. `scopes/us-az/coverage.json` listing every statewide source, with the `permit_record`, `permit_notices` and `local_records` roles, and `scopes/us-az/irp_plans.json` listing every plan: APS, TEP, UNS, SRP, AEPCO, Mohave Electric, Trico, Sulphur Springs Valley, Navopache, Duncan Valley, Arizona G&T co-ops, Salt River Project's ISP and progress report, WAPA, Tri-State where it serves Arizona, and the city utilities (Mesa, Safford and others).

## Known leads the run must settle (each becomes a record or a coverage answer)

New gas plant applications in the commission siting docket (found 2026-11-24, none in GEM):

- L-21424A-26-0431-00271, Steele Energy Center, LLC, filed 2026-10-15. About 1,400 MW gas combined cycle tied to the permitted RioSol 500 kV line. docketID 30177, 21 documents. Siting Committee hearing 2026-11-30.
- L-21419A-26-0314-00266, Sunridge Power LLC, filed 2026-07-24. 1,360 MW gas combined cycle and a 5-mile 500 kV line, Pinal County.
- L-00000D-26-0441-00272, APS Saguaro Power Plant Expansion Project, filed 2026-10-27. Check against the GEM Saguaro plant.
- L-00000B-26-0375-00268, SRP Marigold Thermal Plant Project, filed 2026-08-18. Matches GEM's Marigold.
- Fuel not yet read: L-21323A-26-0244-00263 (Eagl, LLC "Eagle Eye Energy Center", La Paz County), L-21422A-26-0416-00270 (Pegasus Generation, Navajo County), L-21418A-26-0282-00265 (Mariposa Energy Park, Maricopa County), L-00000B-26-0363-00267 (SRP 230 kV lines, Pinal County), the two UNS Electric dockets L-00000F-24-0056-00230 and L-00000F-24-0270-00242 (one involves a combustion turbine), and the Harquahala dockets L-21304A-24-0098 and L-21304A-25-0169.

Other leads:

- Phoenix-area data centers with backup engine fleets (Maricopa and Pinal counties, plus Pima). Run `data_center_fleets.py --state Arizona` after the permit harvest. Project Baccara is the known case. Every site at the threshold is answered under `data_centers`.
- Coronado and Springerville conversions: SRP and TEP announcements, the 2025 SRP progress report and each utility's newest plan. Settle capacity, start year and the unit 4 date.
- Apache: the permit revision, the GT7 and GT8 build, the mothballed units and the ST3 ID problem.
- Mohave Energy Park: the ADEQ permit (hearing 2026-08-06) names the turbine count, which settles the 196 MW and the EIA 69773 ID.
- Desert Sun versus Saddleback (see Decisions), and North Loop (TEP, possible add).
- Sundance CT11-12 and CT12 status, Red Hawk start, Coolidge unit 1 capacity and the cancelled units, Agua Fria AF7 and AF8, Ocotillo capacity, Sundt unit 4 start year, Copper Crossing IDs, Black Mountain, Gila Bend 845 MW, Cazador del Sol, Griffin and Vermaland (owner, county records and any permit).
- The APS 2023 placeholders against the newest APS resource plan and the APS all-source request for proposals results. TEP's and SRP's all-source awards in the same way.
- Captive LNG sheet: no Arizona row. The data center block of `work/captive_us-arizona.md` applies.
- News to sweep: Arizona Republic, Arizona Mirror, KJZZ, Cronkite News, Phoenix Business Journal, Data Center Dynamics, Utility Dive.

## The run

Models: harvesters and the per-plant sweep on Sonnet; the scope-wide agent, resource plan reading and location review on Opus; gates and merge in the main loop.

- Stage A (cheaper session): build the five tools above with offline tests. Run `access_check.py --scope us-az`, record the human walls, add `batches/us-az/staging` to the `amalia` page dirs. Add the `site_access.md` lines.
- Stage B: start script chain re-run with a fresh pull and scope filter (the 2026-11-24 files will be a week old by then), harvests (`harvest_acc.py`, `harvest_permits.py`, `harvest_local.py`), `check_existing_links.py`, `data_center_fleets.py`, `pull_queues.py`, `irp_plans.py`, `dedup_check.py`, `location_candidates.py`, `build_state_brief.py` with every option, `build_sweep_args.py`.
- Stage C: the `state-sweep` skill, one agent per plant or plant group, shards, then the scope-wide agent, the resource plan reading and the location review pass.
- Stage D: assemble, repair, add the question fields.
- Stage E: `state_gate.py` until clean, `qc_checks.py --staged` at zero errors.
- Stage F: build the review package, add Arizona to the `amalia` page, run `build_all.py --only amalia`, publish with the Artifact tool from the work profile, then `--mark-published amalia`.
- Stage G: Baird's review, then decisions into the build, deliverables, close-out checks, roster row to done.

## What done looks like

- Every one of the 42 plants has a record or a plain answer, every lead has a record or a coverage answer, every validation item is cleared by an edit, and every queue request and every resource plan is answered.
- The four air agencies each have a `permit_record` answer, and every data center site at the threshold has a `data_centers` answer.
- All gates pass, `--closeout` prints CLOSE-OUT CLEAN and COMMENTS CLEAN, the deliverable pair is stamped fresh, and the `amalia` page is rebuilt and republished.

## Stage status

- Stages A to F (2026-12-01): see `batches/us-az/INDEX.md` and `batches/run_records/autonomous_run_20261201.md`. Packet `gogpt_batch_20261201_1514_ET_us-az_update`.
- 2026-12-02: Maricopa County records were already reread in the run (120 documents). Navajo County posts no 2024 or later board or planning agendas a script can reach; its clerk is listed in the drafts file and in the harvester's not-posted list. The Tucson Electric Power and UniSource name variants were added to `irp_sheet.py`.
