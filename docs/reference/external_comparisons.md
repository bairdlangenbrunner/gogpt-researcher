# Comparisons with other databases

A separate project can compare GEM's GOGPT data with another database and hand the differences to this repo as things to check. The first is Dan O'Beirne's R project comparing GEM with the Beyond Fossil Fuels gasDB (Europe), refreshed each quarter. Nothing from a comparison is ever a source: every point becomes a task for a research agent, who checks it against a public document and cites that document.

## How it runs in a batch

1. The comparison project drops its file in `work/external/` (gitignored), named `<source>compare_<YYYYMMDD>.csv`, for example `bffcompare_20261105.csv`. Keep older files; the newest of each source is read. A capacity auction round's results use the same format and folder as `<round id>awards_<YYYYMMDD>.csv` (`capacity_auctions.md`).
2. At batch start, for any scope the newest file covers: `python scripts/external_compare.py --country "<Country>"` (or `--state <State>`). It writes `work/external_<source>_<tag>.json` and `.md`. Read the `.md`: plants to check, leads, rows set aside, problems.
3. Pass it to the brief builder: `build_state_brief.py ... --external ../work/external_<source>_<tag>.json` (repeatable, one per source). Each plant with differences gets one task on its brief; each lead goes into `briefs/_scope.md` for the scope-wide agent.
4. The gate `external_followup` in `state_gate.py` fails until every lead has a staged record or an answer in `batches/<tag>/coverage.json` under `external_followup`, keyed by lead ID: `add`, `already_in_gem` (with `gem_plant_id`), `below_threshold`, `out_of_scope` or `not_found`, with evidence.
5. After the batch is assembled, `python scripts/external_compare.py --feedback ../batches/<tag>` writes `work/external/feedback_<source>_<tag>_<YYYYMMDD>.csv` for the comparison's author. It lists only rows the comparison's matching script should act on:
   - `ignore`: a structural false alarm (see below), a GEM value the batch confirmed, or a lead answered as below the threshold or out of scope.
   - `crosswalk_fix`: the comparison matched the wrong plant or unit, or a lead turned out to be a GEM plant already.

   Columns: `action`, `pattern`, `other_record_id` (one per row), `gem_location_id`, `gem_unit_id`, `field`, `correct_gem_unit_id`, `reason`. The feedback is for the comparison's author only. It never reaches the review app, the staging files or the workbook.

## Using the feedback in the matching script

The feedback file is written for a plain script, with no research behind it: every column but `reason` is a code or an ID. Keep every quarter's feedback files and read them all on each run.

1. **Suppress list.** Each `ignore` row is a pair the script should stop reporting: drop any output row whose `other_record_id`, GEM ID (`gem_unit_id`, or `gem_location_id` when the unit is blank) and `field` match. A row with a blank `field` (an answered lead) drops the lead for that `other_record_id`.
2. **Crosswalk fixes.** A `crosswalk_fix` row means the pairing of `other_record_id` with that GEM ID is wrong: remove it from the crosswalk. When `correct_gem_unit_id` is filled, pair the record with that unit instead. A `missed_match` row (an answered lead) gives the GEM plant the record should be paired with in `gem_location_id`.
3. **Patterns.** `pattern` names the reason in a fixed list, so a pattern that keeps coming back becomes one general rule in the script instead of many suppressed rows:

| `pattern` | Meaning | Rule to write in the script |
|---|---|---|
| `reserve_counted_operating` | GEM counts a unit in a grid, capacity or security reserve as operating; the other database calls it mothballed | treat the other database's reserve or mothballed status as operating before comparing, where its record marks the reserve |
| `split_or_combined` | the other database splits a GEM unit or combines several | compare totals per GEM unit (sum the other records mapped to it) |
| `component_only` | the other database describes one part of a combined cycle block | skip capacity and technology rows where the other record is only a gas or steam turbine of a GEM combined cycle unit |
| `gross_vs_net` | same unit, gross in one and net in the other | allow the usual gross to net gap (a few percent) before reporting capacity |
| `gem_confirmed` | a source confirmed GEM's value | suppress the pair only |
| `wrong_unit`, `wrong_plant` | the crosswalk pairs the wrong unit or plant | fix the crosswalk (step 2) |
| `within_rounding`, `start_year_on_shelved_or_cancelled`, `same_site`, `hydrogen_field` | set aside by this repo's converter already | build the same filter into the script to keep the file small |
| `missed_match`, `below_threshold`, `out_of_scope` | answers to leads | step 2, or drop the lead |

The research agents pick the pattern from the first seven codes (`external_checks` in each shard); the converter fills the rest.

Work these rows during the country's normal Update batch, as with the possible-updates backlog, not as a separate pass.

## The CSV contract

One row per finding, UTF-8, comma separated, header row. `record_type` is `disagreement` (a plant GEM has, where the other database gives a different value) or `lead` (a plant or unit GEM seems to lack).

| Column | Notes |
|---|---|
| `record_type` | `disagreement`, `lead`, or `award` (one bid or award in a capacity auction round; `docs/reference/capacity_auctions.md`) |
| `country`, `state` | GEM's country name; full state name for US rows, blank elsewhere |
| `gem_location_id`, `gem_unit_id` | GEM IDs. A whole-plant row leaves the unit blank. A row covering two GEM plants lists both, comma separated |
| `gem_plant_name`, `gem_unit_name` | for a person checking the match |
| `field` | the exact export header (`GOGPT_EXPECTED_COLUMNS` in `gem-db-ops/gem_colmap.py`) |
| `gem_value`, `other_value` | values in GEM's units and words |
| `lead_name`, `lead_unit_name`, `lead_capacity_mw`, `lead_fuel`, `lead_status`, `lead_start_year`, `lead_owner`, `lead_county`, `lead_city`, `lead_latitude`, `lead_longitude` | lead rows only |
| `other_source`, `other_record_id`, `other_record_url`, `other_data_date` | the other database, its record, a link if there is one, its as-of date |
| `match_method` | `crosswalk` (or `shared_id`, same meaning), `name_and_county`, `name_and_distance`, `distance_only`, `none` |
| `match_confidence` | `high`, `medium`, `low` |
| `note` | plain sentences. For a whole-plant row, name the GEM units covered (`G...` IDs); the converter totals their current capacity |

## What the converter sets aside

All in one settings block at the top of `scripts/external_compare.py`, so they are easy to tune:

| Reason | Rule | Reported back as structural |
|---|---|---|
| `within_rounding` | capacity within 1 MW or 1 percent of GEM's | yes |
| `start_year_on_shelved_or_cancelled` | GEM never records a start year on a shelved or cancelled unit | yes |
| `same_site` | the two points are under 1 km apart | yes |
| `hydrogen_field` | GEM does not research the hydrogen columns | yes |
| `gem_already_matches` | GEM's current value already equals the other database's (an edit since the comparison ran) | no |
| `low_confidence` | a low-confidence row that is not a status change or a capacity gap over 20 percent | no |

Rows whose GEM ID is no longer in the scoped export, or whose field is not an export column, are listed as problems.

Leads are sorted three ways: `new_plant`, `missing_unit` (units at a plant GEM has, grouped into one lead per plant) and `possible_duplicate` (the comparison names a GEM plant it may already be). A new-plant lead under the add threshold (50 MW, 20 MW in the EU and UK) is listed apart and needs no answer.

## Beyond Fossil Fuels gasDB

- First file: `bffcompare_20261105.csv`, data of 2026-10-26, 781 rows across 34 European countries (Germany 235, Italy 75, United Kingdom 66). After the converter: 365 plants to check (675 points), 45 leads, 17 rows set aside (all start years on shelved or cancelled units), no problems.
- The gasDB rows carry no links, so they are leads only.
- The gasDB often splits a GEM unit (a combined-cycle block, an engine set) into several records; the converter collapses repeated rows, and the note says when values are totals.
- Status differences against a GEM inferred status are framed as "find a dated document since the inference"; GEM's inferred status is date arithmetic, not a source.

## Log

| Date | File | Notes |
|---|---|---|
| 2026-11-06 | `bffcompare_20261105.csv` | First file. Converter, brief option, gate and feedback built. |
