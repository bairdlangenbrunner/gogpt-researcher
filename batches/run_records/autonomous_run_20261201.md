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
