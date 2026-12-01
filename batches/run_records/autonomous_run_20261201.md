# Unattended run: Virginia, Wyoming, Utah, Arizona (started 2026-12-01)

Plan: `notes/autonomous_run_plan_2026-12-01.md`. Sections 1 to 7 are written at the end of the run.

## 1. Where things stand

## 2. What went right

## 3. What went wrong

## 4. Decisions made without you

## 5. What only a person can do

## 6. Cost and effort

## 7. Suggested rule changes

## 8. Decision log

- 2026-12-01 10:00 ET. Fresh database pull taken (108 Virginia unit rows). Amalia's new and edited Virginia data center rows since 2026-11-24 are treated as the baseline and cited around, not redone. To change: say which of her rows to research again.
- 2026-12-01 10:03 ET. The Amalia, Dan and Baird review pages were rebuilt on the fresh pull and republished (Amalia version 198, Dan 164, Baird 186). The live Dan and Baird pages matched their last builds, so nothing was merged.
- 2026-12-01. Surry and Orange county records read from CivicClerk instead of AgendaCenter, which stopped updating in May 2021. A Sonnet agent is fixing the Strasburg, Warrenton, Greensville, Chesapeake, Hanover and EnerGov readers under the three-attempt limit.
- 2026-12-01. Wyoming, Utah and Arizona Stage A builds started on Sonnet, one agent each, in the background while Virginia continues.
- 2026-12-01 10:20 ET. Virginia access proof renewed (36 of 36 sources pass), queue file and existing link check rerun (24 queue requests to answer; 116 links, 109 live, 5 dead, 1 of those with a verified saved copy), data center list rerun on the fresh pull: 158 sites, 92 at 50 MW or more not in GEM, 29 of unknown size, 19 already in GEM, 14 with no documents.
- 2026-12-01 10:25 ET. The data center census is staged inside the Virginia batch, not left for a later `us-va-dc` batch. The run plan put the census outside this run, but the data center gate and the workflow notes require every site at 50 MW to be an add or already in GEM before the Virginia batch can pass, and a build without a clean gate is not allowed. The adds come from the air permits already downloaded, worked by Sonnet agents in groups of sites. To reverse: reject the data center cards on the page; nothing else in the batch depends on them.
- 2026-12-01 10:28 ET. The per-plant briefs were built from the 2026-11-30 local records harvest (49 bodies) instead of waiting hours for the rerun with the fixed readers. The bodies the fix adds (Strasburg, Warrenton, Greensville, Chesapeake permits, Hanover paging, EnerGov keyword search) go to the scope-wide local records agent, which reads the rerun output. To change: rebuild the briefs and rerun the affected plants.
- 2026-12-01 10:32 ET. Virginia scope-wide search split across 16 Sonnet agents instead of one: four resource plan readers (Dominion main volume, Dominion appendices, Appalachian Power, Kentucky Utilities with the two cooperatives), six source families (queues, federal and company sources with the three EIA plants GEM lacks, commission dockets, local records, state permits other than data centers, news) and six data center groups of about 26 sites each. They share one written contract (`batches/us-va/shards/_state.parts/CONTRACT.md`) and each writes its own part file; an Opus merge then writes `_state.json` and `coverage.json`. Sites for one campus may land in two groups; the merge removes duplicates and the duplicate check runs before the gate.
- 2026-12-01 11:05 ET. Virginia gate round 1. Record shapes fixed in place by script (unit verifications, milestones, not_found as sentences, unit names). The contract for later states was corrected so Wyoming, Utah and Arizona agents write the right shapes from the start.
- 2026-12-01 11:10 ET. Digital Dulles staged as announced, not pre-construction. The Loudoun County special exception record could not be read by any route, so the add rests on a Piedmont Environmental Council article of June 22, 2026. To reverse: if the county record is read, change the status card to pre-construction.
- 2026-12-01 11:10 ET. Amazon IAD-175, IAD-310 to 312, IAD-319, Skyward Holdings and Twin Creeks kept as watch items (no generation named). Their public application pages name no engines or capacity, so fuel and technology cannot be verified. The gate's advisory says backup fleets are never watch items; this is the case where no fleet is named at all. To reverse: open the permit files and turn each into an add.
- 2026-12-01 11:15 ET. Remington Data Center question recommends 534 MW, the sum of the 178 main generators in the air permit, in place of 503.1 MW.
- 2026-12-01 11:25 ET. Virginia gate round 2 clean (orphan link on Digital Dulles dropped, two chase sentences rewritten, five access notes answered with saved copies read: PointOne Remington and Vantage Fredericksburg). Plain-language pass on notes. Advisory lines left: 60 status edits without a milestone, 40 notes with leftover words, 18 lead-only values.
- 2026-12-01 11:30 ET. Virginia packet `gogpt_batch_20261201_1129_ET_us-va_update` built. Amalia (version 199), Dan (165) and Baird (187) pages republished and marked published.
- 2026-12-01 12:00 ET. The data center permit table reader was repaired a second time: counts pair with their own row, fire pumps and horsepower figures are skipped, a de-rated figure is not a second engine, and either-size rows keep the larger size. The Virginia rerun disagrees with the batch on six sites by more than a few engines and on nine by one to three. The batch's cards stay as built, since their agents read each permit by hand. The list for the follow-up batch is in `scopes/us-va/plan.md` under Engine totals to recheck. To change: hold the six data center cards named there until the follow-up batch settles them.
- 2026-12-01 12:30 ET. Utah briefs built with every flag (14 plants, 328 tasks, all plants briefed) while the full county records harvest was still running; the statewide agents wait for it before their last pass over the county records. Task list for the scope written from the plan's known leads (`batches/us-ut/extra_tasks.json`). Per-plant sweep started on Sonnet in 6 groups. Statewide search split across 4 Opus agents (resource plans, data centers, state and county records, queues with federal sources and news), sharing `batches/us-ut/shards/_state.parts/CONTRACT.md` adapted from Virginia's. To change: rebuild the briefs after the county harvest and rerun the affected plants.
- 2026-12-01 14:00 ET. Utah merged without waiting for the county records harvester, which was still running after three hours; its finds go to a follow-on batch. The statewide agents read the county records already harvested and the public notice site directly.
- 2026-12-01 14:00 ET. Central Utah Agri-Park changed from a new-to-tracker watch item to a duplicate check, since it may be the Currant Creek expansion or queue request C2-02 at Clover. To reverse: if a document separates them, turn it into an add.
- 2026-12-01 14:00 ET. Aligned West Valley City answered as under the bar at 24 MW from approval order DAQE-AN160640001-21 (eight 3,000 kilowatt generators), overriding the harvester's 51-generator figure from the 2021 project file. To reverse: if a later order permits more engines, add it.
- 2026-12-01 14:00 ET. Fairfield cites the Division of Air Quality project file in place of the scanned approval order, which the verifier cannot read; the project file states 53,900 and the emergency engines.
- 2026-12-01 14:00 ET. Baccara accepted as exact from the location review.
- 2026-12-01 14:50 ET. Utah gate clean after three fix rounds (unit numbering, owner and backup power sources, queue keys and decisions, data center fleet answers, plan owners listed as not planners, chase wording). QC zero errors. Packet `gogpt_batch_20261201_1451_ET_us-ut_update` built; Amalia's page republished (version 200) and marked published.
- 2026-12-01 14:30 ET. Arizona merged. Cholla's coal-to-gas units came from two agents; the resource plan agent's Unit 1 and Unit 3 timepoint 2 (116 and 271 MW) were kept and the other agent's sources moved onto them. Saguaro GT3 and GT4 came from both a plant agent and the docket agent; the docket agent's records were kept. Apache GT5 and GT6 were written in the wrong record shape and would have staged as watch items; they were reshaped so they stage as new units.
- 2026-12-01 14:45 ET. The assembler and gate were changed so a location card that sets the accuracy or the place fields without a new point keeps the current point and is not held to the distance rule (`location_point_kept`). To reverse: revert the two small edits in `scripts/assemble_state.py` and `scripts/state_gate.py`.
- 2026-12-01 14:45 ET. Watch item ids in the Arizona coverage file were remapped to the ids the assembler gives statewide watch items, so the resource plan answers point at real records. The same step will be needed for later states until the merge script writes the final ids itself.
- 2026-12-01 15:00 ET. Apache GT5 and GT6 kept as adds: EIA lists them operating since 2025 and they are a different pair from GEM's GT7/8. EIA now lists GT7 and GT8 as Canceled or Postponed, so a question on GT7/8 asks whether the status should change. It stays a question because a status change needs two sources. To reverse: if the cooperative confirms GT7/8 are going ahead, reject the question.
- 2026-12-01 15:15 ET. Arizona gate clean after three fix rounds (record shapes, saved copy cited for the TEP Sundt release, commission-wide cases listed as other cases, plan sheet names matched to the IRP tab, resource plan owners that do not plan listed as not planners, queue decision words, chase wording). QC zero errors. Packet `gogpt_batch_20261201_1514_ET_us-az_update` built; Amalia's page republished (versions 201 and 202, the second after local paths were removed from the staged files) and marked published.

### 15:22 ET, Wyoming stage C

- Contract written from the Arizona one, with a section of lessons from the Arizona and Utah gates.
- Plant sweep started on Sonnet: 11 plants in 7 groups. Evanston and Prometheus share a group so one agent answers the open comment on whether they are the same project.
- Four statewide agents started on Opus: resource plans, data center permits read by hand (the permit table parser found no engine counts), state and local record systems, and queues with federal sources. The Berkeley Lab queue file turned three Cheyenne Light request numbers into dates; the queue agent reads the Black Hills queue directly for the real numbers.

### 15:36 ET, Wyoming plant results

- All 11 plant agents finished. Four said the link checker could not open Wyoming air permit files, which answer only after the site's disclaimer is accepted. fetch.py now opens that disclaimer first for these files (578c122, with a test and a site_access row), and the checker passes on a Cheyenne Prairie permit.
- A Sonnet follow-up agent is re-checking the 14 permit links in five plant files and opening the leads two agents left unopened (Dave Johnston's Windstar queue lead and Deer Creek agenda; Naughton's two 48 MW queue rows and the Oil and Gas Watch page).
- Plant agents also raised: Prometheus withdrew its Casper project on October 28, 2026; a January 2026 filing shows a dual fuel burner project placed in service at Neil Simpson, which conflicts with its cancelled status (a question for the reviewer).
- Harvest quotes no longer carry email addresses (0617eb1); Kentucky, Wisconsin and Virginia harvest files cleaned (7515ead, 4d5bd55).

### 16:40 ET, Wyoming finished

- fetch.py's disk cache held the Open Air disclaimer page for one permit file from before the session route existed, so the checker kept failing on it. A cached Open Air file that is not a PDF is now ignored and fetched again. To reverse: drop the two lines after `cached = _cache_get(url)` in `scripts/fetch.py`.
- The Microsoft main campus diesel sets (61 engines) stage with capacity blank and a not-found sentence, because the permits give horsepower for most engines and no electrical rating. The Microsoft unit names were changed to 1 to 5 as the manual does.
- Cheyenne Prairie 02A (40 MW, EIA plant 57703, operating since October 2014) was written as a watch item by its agent because of its record shape; it was reshaped and stages as a new unit.
- The Wayback copy of the Black Hills docket page and the FERC agreement listing were opened; neither holds values, so both are recorded as not relevant, and the FERC files are listed for a person.
- Wyoming gate clean after two fix rounds (Microsoft data sources, unit names and milestones, saved copies, queue keys, data center totals, duplicate answers, local record notes, question lengths, the Neil Simpson validation item). Packet `gogpt_batch_20261201_1636_ET_us-wy_update` built: 108 edits, 55 questions, 6 new plants, 1 new unit, 4 watch items, 6 entity records. Amalia's page republished (version 203) and marked published.
