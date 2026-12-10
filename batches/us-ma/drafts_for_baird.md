# Massachusetts: what only a person can do

Batch of 2026-12-09, run unattended for Warda Ajaz. Packet `gogpt_batch_20261210_0817_ET_us-ma_update`. Review page: Warda's page (https://claude.ai/artifact/B9g8VUdugkTsH36djPwqzU), Massachusetts section. No Massachusetts row was updated this cycle, so there was no earlier work of Warda's to protect.

## Synced with the database on 2026-12-10

Rebuilt 2026-12-10 against that morning's export. Warda added MATEP power station on 2026-12-09 (five units, 60.8 MW), so the watch item on the Medical Area Total Energy Plant was taken out (kept in `shards/_state.parts/synced_out_20261210.json`); it had counted only the 38.8 MW of gas turbines, under the threshold, and she counted the steam turbines too. GEM's old name for plant L100000402130, Toronto Pearson Airport cogeneration complex, is now Bellingham cogeneration power station, and the batch uses the new name.

## Most important

1. Markley Group Lowell Data Center is an add: 27 diesel generators, 20 of them 3 MW, so at least 60 MW; the size of the first 7 is not stated, so that unit's capacity is blank. It is a separate parcel from Tanner Street Generation, about 0.6 km away.
2. Servistar Westfield data center is an add as cancelled, capacity blank: the 2021 application names gas emergency generation, and the planning board denied the extension on 2026-10-13. This is a judgment call; undoing it is in the merge log.
3. Waters River and the MMWEC Peabody turbine: one card answering Hannah Howell's open comment on whether they are duplicates. The retired 1971 turbine is added as a new unit.
4. Canal: ISO New England request C2026-L-045, a 350 MW gas turbine, is treated as an uprate of unit 3; one card.
5. Stony Brook 3A goes to cancelled by the four-year rule; the combined cycle set gets one card.

## Searches only a person can run

- Department of Public Utilities filings do not download on any scripted route, so those docket answers rest on titles and applicants.
- The Clean Energy and Climate Plan was read in full only for its electricity chapters.
- Milford's town site failed on every route. Many other town bodies are not scripted.
- The business registry search needs a person.

## Typing into the web form

- Other IDs, from `work/ids_us-massachusetts.md`: Exelon Medway unit GT 3, add "EIA: GT2"; Salem Harbor Station, add "EIA: 60903" next to the existing 1626.
- IRP checkboxes and Notes lines: the `irp_box` and `irp_notes_draft` sheets of the actions workbook.
