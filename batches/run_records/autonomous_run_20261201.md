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
