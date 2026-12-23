# Capacity auctions

Several countries pay power plants to be available through capacity auctions or tenders. A project that bids in or wins one is a real, dated sign of activity, and in some countries an award is enough to set GEM's status. This page explains how the research covers them. The list itself, one entry per country, is `docs/reference/capacity_auctions.json`.

## What an entry holds

| Key | Meaning |
|---|---|
| `mechanism`, `runs_it` | the auction and who runs it |
| `pages` | where results are published, with the date each link was last checked |
| `derated` | auction MW are almost always derated (obligation) MW. They are never staged as capacity; nameplate comes from the owner, the permit or a register |
| `award_status` | what an award means for GEM's status in that country: `confirmed`, `minimum_status`, `rule` and `ruling` (whose rule and when) |
| `rounds` | each round with its `results_date`, `results_url` and `read_in` (the batch that read it, or null) |
| `coverage_id` | the id of the source in the scope's coverage list, when the scope already names it (Germany: `stromvkg-tenders`); default `capacity-auctions` |

## Status rules

| Country | Rule | Ruling |
|---|---|---|
| Germany | An award under the StromVKG tenders makes a plant or unit at least pre-construction, dated by the award. A conversion award is a new gas unit at the coal plant. | GOGPT team practice, recorded 2026-11-06 |
| Ireland | An award is important Status Detail, with the results report as the link, but never by itself a reason to change the status: Irish auctions are a weaker sign of progress than Germany's tenders. The status follows the usual ladder from other evidence. | Dan O'Beirne, 2026-11-17 |
| United Kingdom | As in Ireland: a GB Capacity Market agreement goes in Status Detail, with the Capacity Market Register entry or the results document as the link, and never by itself changes the status. Northern Ireland plants are in the all-island auctions under the Ireland rule. | Dan O'Beirne, 2026-12-21 |
| Poland, Italy, Belgium, France | To confirm with the GOGPT leads. Until then an award is a sign of activity: it goes in Status Detail with the results document, and the status follows the usual ladder. | none yet |

When a rule is agreed for a country, set `confirmed: true`, `ruling` and, if an award sets a status, `minimum_status` in the JSON, and add the row here. A confirmed rule with no `minimum_status` keeps the award in Status Detail only.

## How a batch uses it

Nothing needs a flag. In an update batch for a country in the list, `build_state_brief.py`:

1. puts one task on every plant's brief: the country's mechanism and its status rule, so any agent that finds a bid or award reports it;
2. writes a "Capacity auctions" block in `briefs/_scope.md` for the scope-wide agent: the results pages, and every round whose results are out and that no batch has read yet;
3. records the auction source in the batch index, so `state_gate.py` gate `statewide-coverage` fails until `coverage.json` says what was read.

A round's award list is matched to GEM through the comparison step (`docs/reference/external_comparisons.md`):

1. Write the round's results as `work/external/<round id>awards_<YYYYMMDD>.csv`, for example `de-stromvkg-2026-09awards_20261103.csv`, one row per bid or award with `record_type` `award`, `other_value` `awarded` or `not awarded`, the GEM IDs where the project matches a GEM plant, the project's name, place and owner in the `lead_` columns, the results document in `other_record_url` and the results date in `other_data_date`.
2. `python scripts/external_compare.py --country "<Country>"` reads it with any other comparison file and prints the `--external` arguments for the brief builder. An awarded GEM plant gets a task carrying the country's rule; a GEM plant that bid and lost gets a check that the project is still going ahead; a project GEM lacks becomes a lead the scope-wide agent must answer (gate `external_followup`).
3. Once the batch is assembled, `python scripts/capacity_auctions.py --mark-read <round id> --batch <tag>` so the round stops showing as due. A round already marked read is skipped by `external_compare.py`.

`python scripts/capacity_auctions.py --due` lists every round with results out and not yet read, across countries; triage runs it.

## Adding a country or a round

Add the entry or the round to the JSON, check each link with `python scripts/fetch.py <url> --head 2000` and set `checked`. A round with a known results date shows as due on that date; one without a date relies on the scope-wide agent checking the results pages each batch.
