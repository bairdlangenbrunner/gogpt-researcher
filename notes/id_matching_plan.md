# ID matching pass: plan

Rewritten 2026-12-08. The first version (2026-10-27) was written after Amalia Llano said that matching GEM IDs against the Sierra Club and Environmental Integrity Project (EIP) lists takes her the most time on the checklist. This version adds what Dan O'Beirne ruled on November 24, fresh numbers from the December 8 export, and a correction to one claim in the first version. Nothing beyond `match_ids.py` as it stood in October is built yet.

## What Dan has ruled

From his email of 2026-11-24 to Baird and Amalia ("EIP and Sierra Club newest data sets") and his Slack message to Baird the same day:

1. EIP IDs go in the database. EIP has its own option in the Other IDs dropdown. The ID feeds the GEM wiki page, which links to EIP's Oil and Gas Watch page for the plant, and EIP links back.
2. Sierra Club IDs never go in the database. Sierra Club does not publish its data and wants no reference to it in GEM output. GEM keeps an internal crosswalk in the Sierra Club sheet and uses the data for quality checks, for catching in-development plants GEM lacks, and for reviewing new announcements.
3. Texas air permit numbers go in the main Notes box. These are the Texas Commission on Environmental Quality (TCEQ) regulated entity numbers, written "RN" and nine digits. EIP is a handy place to find them. Existing ones can be seen in the tracker.

Dan's ruling on Notes names Texas only. Whether other states' permit numbers get the same treatment is question 1 at the end.

## Where each ID lives

The database's ID dropdown was read on December 8 (table `external_id_system`, read-only). It has EIA, EIP and FERC. It has no option for TCEQ, for the Electric Reliability Council of Texas (ERCOT), or for any state air agency. "Pennsylvania DEP ID" and "TX RRC" exist but belong to the extraction tracker.

| ID | Where it goes | Source | State today (December 8 export, 1,750 US plants) |
|---|---|---|---|
| EIA plant code | Other IDs (location), system EIA | EIA-860M monthly file | 1,267 plants have one |
| EIA generator ID | Other IDs (unit), system EIA | EIA-860M monthly file | 2,954 unit rows have one |
| EIP facility ID | Other IDs (location), system EIP | EIP tracker | 459 plants have one |
| Sierra Club Plant Key and Unit Key | The "MATCHED IDs" tab of the Sierra Club sheet only. Never the database, never a note, never a citation | Sierra Club quarterly drop | 1,424 of 2,121 rows matched, 373 blank, 316 excluded, 95 with a plant but no unit |
| TCEQ regulated entity number | Notes, Texas only | EIP's state facility number column, TCEQ records | 107 of 281 Texas plants have one |
| ERCOT interconnection request number (for example 26INR0560) | Notes in practice | ERCOT monthly interconnection report | 35 Texas plants have one |
| Other states' air permit facility numbers | Undecided, see question 1 | EIP's state facility number column, the scope's permit harvest | None found in Notes outside Texas |

One doc conflict to fix when this is built: `scopes/us-tx/note.md` tells the agent to put the ERCOT number in Other IDs (unit). The dropdown has no ERCOT option, and the 35 existing ones are in Notes. The note should say Notes.

## What the data shows now

**Sierra Club.** Dan added the tab "SC tracker (Nov 26)" with 2,294 unit rows and a status column named "October '26 Status". The "MATCHED IDs" tab still holds the April rows (2,121, status column "April '26 Status"). 219 units in the new drop are not in MATCHED IDs at all: 212 Planned, 6 Under Construction, 1 Terminated. Texas has 37, Missouri 18, Nevada 14, Louisiana 13, Oklahoma 12, Iowa 11. These are the rows most likely to be plants GEM lacks. `match_ids.py` reads only MATCHED IDs, so it does not see them.

**EIP.** The newest tab in GEM's Google sheet is still "EIP 07/28/26 data filtered" (592 rows). Dan's newer EIP file is on EIP's SharePoint, which asks for a Microsoft sign-in, so a script cannot read it. A person has to download it and either add it to the Google sheet as a new tab or save it under `work/ids/`. See question 3.

Of 485 facility IDs the sheet ties to a GEM plant, 32 are on a plant in the export that does not hold that ID (North Carolina 4, Louisiana 4, Indiana 3, Ohio 3, Texas 3). 16 point at a GEM location ID that is not in the scoped US export, which needs a look at the unfiltered export. 8 GEM plants hold more than one EIP ID.

**Correction to the first version.** It said the newest EIP tab uses new-style IDs and that 262 GEM plants hold stale old-style ones starting `rec_`. That is not what the tab shows: 349 of its 592 rows still carry a `rec_` ID and 241 carry the long hyphenated kind. So a `rec_` ID in GEM is not stale by itself. The "replace 255 stale IDs" task is dropped until someone checks which form the Oil and Gas Watch page address uses for those plants. See question 2.

**Texas permit numbers.** EIP gives a TCEQ number for 120 Texas rows. For rows matched to a GEM plant, 104 are already in the plant's Notes, 7 plants have no number in Notes, and 1 has a different number. So EIP alone closes little; the larger gap is the 174 Texas plants with no number at all, most of them older operating plants EIP does not list. Those come from TCEQ's own records.

**Other states.** EIP gives a state facility number for 102 rows outside Texas (Ohio 13, Louisiana 10, Indiana 9, West Virginia 8, Pennsylvania 6). The state permit harvesters in `scopes/us-<st>/` already collect the same numbers for the plants they match.

## What to build

### 1. One national pass per drop, sliced by state

Both lists are national and arrive on their own schedule, so the unit of work is the drop, not the state. `match_ids.py --all` runs every state against the fresh export and writes `work/ids/national_<date>/` with the full result and one slice per state. A state batch reads the national result when it is under a week old and otherwise redoes its own state. This also covers the states whose batches already ran without a useful ID step.

### 2. Read the newest drop, not only the matched tab

- Sierra Club: read the newest "SC tracker (<month> <year>)" tab alongside MATCHED IDs. A unit in the drop and not in MATCHED IDs is a new row. A unit in both whose status, capacity, technology or owner differs between drops is a change, which is what the tab's four "Change in ...?" columns record by hand today.
- Sierra Club: read the "GOGPT 02_25_2026" tab, a GEM export with Sierra Club keys on 970 plant rows and 643 unit rows. It is a ready crosswalk the script ignores.
- EIP: read the newest "data filtered" tab, and the newer file once it is in reach.

### 3. A matching ladder with a confidence on every row

Plant level, stopping at the first sure hit:

1. The sheets' own crosswalks: an already-matched row with the same Plant Key, the "GOGPT 02_25_2026" keys, EIP's own GEM location ID column, and EIP's GEM wiki link (to find the plant only, never cited).
2. The Sierra Club ORIS code equals a GEM EIA plant code, in the scoped export and the unfiltered one, since coal plants with gas units sit on the coal tracker's side.
3. The ORIS code is in EIA-860M but not in GEM: take the EIA plant's coordinates and name, find the GEM plant by distance and name, and list the EIA code as an ID to add.
4. For Texas, the TCEQ number in EIP equals one in a GEM plant's Notes.
5. Coordinates within 1 km of a GEM plant, plus name or owner similarity.
6. Name, state, owner and capacity at a lower bar, for proposals with no code and no coordinates.

Unit level: the Sierra Club Unit Code equals the EIA generator ID in Other IDs (unit); then capacity, year and technology. Sierra Club lists a combined-cycle block as separate turbine rows where GEM has one unit, so several sheet rows map to one GEM unit, and the output says so.

Each match is sure (crosswalk, ORIS, generator ID, TCEQ number), likely (coordinates plus name, or name plus owner plus capacity) or a guess (name alone). Each unmatched row gets a verdict: "excluded" under 50 MW; "not in GEM" for a terminated proposal with no GEM plant, since GEM tracks cancellations from 2020 only; "candidate add" for a planned, under-construction or operating unit at 50 MW or more with no GEM plant.

Calibration: the 1,424 rows the team already matched by hand are a labeled set. Run the ladder on them with the GEM ID columns hidden and measure each tier. The sure tier must be right on effectively every row before it feeds anything a person pastes or approves.

### 4. Four outputs, one per destination

1. **Database IDs.** EIA plant codes, EIA generator IDs and EIP facility IDs that GEM lacks, sure tier only. Sierra Club keys are never in this list, and a test asserts it.
2. **Sierra Club crosswalk rows.** For each blank or new row: the sheet row or key, the GEM location ID, the GEM unit ID, the tier and a one-sentence reason, laid out to paste into the sheet. New rows from the drop come with all their Sierra Club columns so they can be appended to MATCHED IDs.
3. **Notes lines for Texas.** For each Texas plant with no TCEQ number in Notes: the number and where it was found. First from EIP (7 plants now), then from a TCEQ Central Registry lookup by plant name and county for the rest. Notes is additive, so this is a new line above the existing text, staged as an ordinary Notes edit with the existing additive rule. A plant whose Notes hold a different number from EIP's becomes a question, not an edit.
4. **Leads and differences.** Candidate adds go to the briefs as named add tasks and are answered in `coverage.json`, the way missing EIA plants are now. Status, capacity and year differences stay research tasks. A Sierra Club value is never the citation; the task says what their list shows and asks for a public source.

### 5. How database IDs reach the web form

Today a person types every ID from a list. Recommendation, unchanged from the first version: give the two Other IDs columns a place in the updates work so the IDs appear on the review page and go through the supervised browser apply like any other edit. An ID has no Data Source, so the paired-source check exempts those two columns. The staged value adds to the existing IDs and never drops one. Files touched: `schema_constants.py`, `qc_checks.py`, `assemble_state.py`, `build_review_package.py`, the review app's column list in `../gem-review-app`, and the browser apply field map. CLAUDE.md's line "IDs have no Data Source and no staging lane" changes with it. This is question 6.

### 6. Writing to the Sierra Club and EIP sheets

The repo never writes to either sheet today. Recommendation: the paste block first; then, once calibration numbers are in, a tab the script owns in each sheet ("GEM matches <date>"), written with Baird's OK each run, from which a person copies rows across. No direct writes into the team's columns unless Dan or Amalia asks. No standing authorization.

### 7. Gate and checklist

Checklist row 38 passes for a state when every Sierra Club and EIP row in the state has a GEM ID (in the sheet or the paste block), "excluded", "not in GEM" with the reason, or a candidate add answered in `coverage.json`; and, in Texas, every in-development plant has a TCEQ number in Notes or a sentence saying where it was looked for. `state_gate.py` gate `ids_followup` grows to cover that.

## Order of work

1. Done: profiling, Dan's rulings, the dropdown check.
2. The ladder, tiers, national mode, newest-drop reading and the four outputs, with the blind calibration. Well specified, so a cheaper model can build it against `tests/test_match_ids.py` and the cached sheets.
3. A national run on the Nov 26 Sierra Club drop and the newest EIP tab. The 219 new Sierra Club rows first, since they are the likeliest missing plants and the January release closes on December 31.
4. The Texas Notes output, starting with the 7 EIP gaps and the 1 conflict, then the TCEQ lookup for in-development plants, then operating plants if time allows.
5. Other IDs on the review page and browser apply, and the script-owned sheet tab, after questions 6 and 7.
6. Docs and tests: `docs/sops/update.md` step 7, `docs/workflows.md` section 2, `docs/country_notes/united_states.md`, `scopes/us-tx/note.md` (ERCOT number goes in Notes), `docs/sops/qc.md`, `review_app/checklist.py` row 38, CLAUDE.md's ID matching bullet.

## Questions

For Dan:

1. Do other states' air permit facility numbers go in Notes the way Texas RN numbers do, or is that Texas only? If yes, is there a wanted format per state?
2. When GEM holds an EIP ID starting `rec_`, is that still the right ID, or should it be the long hyphenated one where EIP's file gives it? The newest tab has both kinds.
3. Can the newest EIP file be added to the "EIP_GEM IDs matched" Google sheet as a new tab, as earlier drops were? The SharePoint link needs a Microsoft sign-in the scripts do not have.
4. Should new rows from each Sierra Club drop be appended to MATCHED IDs by the script's output, or does Dan do that merge himself?
5. Is the ERCOT interconnection request number wanted in Notes on every Texas in-development plant, or only when a researcher happens to have it?

For Baird:

6. May Other IDs edits go through the review page and browser apply, or stay a typed list?
7. Which sheet-write mode: paste block only, a script-owned tab with an OK per run, or direct writes into blank cells?
8. Quarterly national run with state slices, or only the per-state step inside each batch?
