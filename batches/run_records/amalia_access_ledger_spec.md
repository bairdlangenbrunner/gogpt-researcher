# Build spec: the access ledger (`scripts/access_ledger.py` and gate `access-ledger`)

Design is in `notes/amalia_states_run_plan_2026-12-09.md`, section "The access ledger: one standard place per scope". Read it first. This file is the build detail.

## Inputs (all optional; the script works with whatever exists)

- `scopes/<tag>/coverage.json`: the source list (ids, names, urls, `human_wall`, `read`, `date`).
- `batches/<tag>/access_proof.json`: `access_check.py` results per source (route, time, size, sample path).
- `batches/<tag>/access_retry.json`: `access_audit.py --retry` results per address.
- `batches/<tag>/shards/*.json` `source_log` entries with outcome `blocked`, `dead` or similar give-ups, and `shards/*.urls.jsonl`.
- `work/fetch_failures.jsonl` rows tagged with this scope (`GEM_BATCH`, see `harvest_lib.tag_batch`).
- `scopes/<tag>/downloads.jsonl`: every saved document (from `harvest_lib.log_download`).
- `scopes/<tag>/access_attempts.jsonl`: hand-recorded attempts, one per line: `date`, `source_id`, `url`, `route` (`fetch_ladder|render|host_variant|site_api|harvester|wayback|archive_today|other_copy|search`), `result` (`ok|partial|fail`), `detail`, `by`.
- `batches/<tag>/coverage.json` (the run's answers, `read` lists).

Read `scripts/access_check.py`, `scripts/access_audit.py`, `scripts/harvest_lib.py` (`log_download`) and `scripts/state_gate.py` for the exact shapes. Check real files in `batches/us-va`, `batches/us-wv`, `batches/us-ar`, `scopes/us-wv`, `scopes/us-mn` for what they hold in practice.

## Outputs

- `scopes/<tag>/access_ledger.json` and `scopes/<tag>/access_ledger.md`, newest result per address, three sections: Opened; Opened only in part; Could not open. Each row: source name, address, what was read (counts of documents or pages where known), the route that worked or every route tried with result and date, archive result, other copies looked for, the `human_wall` sentence, and which plants or leads depend on it where known.
- `--rollup`: `campaigns/q4-2026/access_walls.md`, every open "could not open" row across all scopes that have a ledger, one table, plus the person step.
- `--add`: append one row to `scopes/<tag>/access_attempts.jsonl` from the command line (`--source --url --route --result --detail`).
- The markdown is written for Baird: plain sentences, no repo jargon, no em-dashes, no hard-wrapped lines (`docs/reference/notes_style.md`).

## The route rule

A "could not open" row is complete only when its attempts cover every applicable route: `fetch_ladder` (the full fetch.py ladder counts when the failure record shows the ladder ran), `render`, `host_variant`, `site_api`, `wayback` (CDX lookup), `archive_today`, `other_copy`. `harvester` is also required when the source is a portal, search form or paged table (coverage `role` of `permit_record`, `local_records`, a docket system, or an entry whose `proof.kind` is a table or API). A route may be marked not applicable only with a `detail` saying why (for example "no host variants: single https host, www does not resolve").

## Gate `access-ledger` in `scripts/state_gate.py`

Fails when: the ledger is missing; it is more than one day older than the newest file in `batches/<tag>/staging/`; a "could not open" row lacks a required route; a source in `scopes/<tag>/coverage.json` appears in no section. Hard for batches whose staging was assembled on or after 2026-12-10 (use the same date mechanism the other dated gates use), advisory before. Follow how the existing gates are registered, named and tested.

## Tests

`tests/test_access_ledger.py` with small fixtures: merge from each input, newest-per-address, route completeness, portal requires harvester, not-applicable with a reason, rollup, gate hard vs advisory by date. The full suite must pass.

## Also

- Add a short entry to `docs/workflows.md` (where the access check and audit steps are described) and one line to the CLAUDE.md routing notes near "Access is proven before it is relied on", saying where the ledger lives and that the gate exists. One unbroken line each.
- Run it on `us-va`, `us-wy`, `us-ut` and report what each ledger shows (counts per section, how many give-up rows are incomplete). Do not change those batches' staging.
- Do not commit. Report the files changed.
