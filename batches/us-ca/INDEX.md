# California: batch index

One line per batch run: date, mode, what shipped, status.

- **2026-12-08, update**: `gogpt_batch_20261208_2209_ET_us-ca_update_{actions.xlsx,evidence.md}`. First California pass, run unattended for Warda Ajaz (`notes/warda_states_run_plan_2026-12-08.md`). 139 GEM plants read by 52 Sonnet agents; the statewide search split across seven Sonnet agents (large utility plans, a full read of those plans, public utility plans, Bay Area data centers, other data centers, Energy Commission cases and status changes, queues with federal data and news) and merged by Opus; note wording fixed by Haiku. 448 edits, 31 new plants, 8 new units, 115 questions, 11 watch items, 3 entity records. Gate clean. What only a person can do is in `drafts_for_baird.md`. Published to Warda's review page 2026-12-08. **Status: awaiting human review/apply.**
- **2026-12-09, update rebuild**: `gogpt_batch_20261209_1021_ET_us-ca_update_{actions.xlsx,evidence.md}`. Same batch rebuilt after another session removed two battery questions under the new batteries rule (commit c3c92fd); 113 questions. The 2026-12-08 2209 packet is superseded. **Status: awaiting human review/apply.**
