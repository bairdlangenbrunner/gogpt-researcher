# ID matching pass: plan

Rewritten 2026-12-08; the December 9 meeting with Dan and Amalia is folded in below. The first version (2026-10-27) was written after Amalia Llano said that matching GEM IDs against the Sierra Club and Environmental Integrity Project (EIP) lists takes her the most time on the checklist. This version adds what Dan O'Beirne ruled on November 24, fresh numbers from the December 8 export, and a correction to one claim in the first version. Nothing beyond `match_ids.py` as it stood in October is built yet.

## What Dan has ruled

From his email of 2026-11-24 to Baird and Amalia ("EIP and Sierra Club newest data sets") and his Slack message to Baird the same day:

1. EIP IDs go in the database. EIP has its own option in the Other IDs dropdown. The ID feeds the GEM wiki page, which links to EIP's Oil and Gas Watch page for the plant, and EIP links back.
2. Sierra Club IDs never go in the database. Sierra Club does not publish its data and wants no reference to it in GEM output. GEM keeps an internal crosswalk in the Sierra Club sheet and uses the data for quality checks, for catching in-development plants GEM lacks, and for reviewing new announcements.
3. Texas air permit numbers go in the main Notes box. These are the Texas Commission on Environmental Quality (TCEQ) regulated entity numbers, written "RN" and nine digits. EIP is a handy place to find them. Existing ones can be seen in the tracker.

Dan's ruling on Notes names Texas only. Whether other states' permit numbers get the same treatment is question 1 at the end.

## What came out of the December 9 meeting

Baird, Dan and Amalia met on 2026-12-09 ("Dan-Baird-Amalia Check-In", Gemini notes and transcript in the work Drive). Times below point into the transcript. What was settled for ID matching:

**Why GEM keeps these lists matched.** The EIP ID matters most, because it puts a link to EIP's Oil and Gas Watch page on the GEM wiki page, and EIP values that (00:21). Beyond that, the point is to keep GEM, EIP and Sierra Club from drifting apart, so their lists can be used to catch the in-development plants where GEM says something very different (00:34). Nothing has to be sent back to Sierra Club; they send their list and GEM uses it internally (00:17). Matching is hard because the lists split units differently and add units GEM does not track, so matching is done at plant level (00:21).

**EIP.**
- The ID to enter is the string after `/facility/` in the plant's Oil and Gas Watch address. That is the ID Dan has always used (00:28). EIP's file also has a project ID and a facility ID as separate long strings; the address string decides.
- A row with no Oil and Gas Watch address is usually a shelved, cancelled or retired plant EIP stopped keeping a page for. Not worth chasing. A row EIP still lists as proposed gets its ID added even with no address (00:29 to 00:31, Baird's call, Dan agreed).
- In-development plants come first. Operating and retired plants are nice to have (00:30).
- EIP's newest drop is now a Google sheet, "EIP IDs - Dec 2026", in the same folder as "EIP_GEM IDs matched". Tabs: `OGW_ALLPowerPlants` (594 rows, the full list), `NewforGEM_Plants`, `NewforGEM_Units` and `NewforEIP`. EIP filled in the two "NewforGEM" tabs as their own matching. The plan: work from `OGW_ALLPowerPlants` and reproduce the "NewforGEM" matches independently before trusting them. EIP's sheet already carries GEM location IDs (column BV); Dan says GEM's location ID and project ID are the same thing (00:24 to 00:27).
- Filling in `NewforEIP` and sending it back is optional, a neighborly favor. Do it only if it is cheap and does not create a pile of new checks (00:25 to 00:26).

**Sierra Club.**
- Each drop is worked as a change review, the way Jenny did it: compare the newest drop with the one before (now November 2026 against April 2026) and take only the rows Sierra Club changed. Rows that did not change are not re-matched; a past mismatch on an unchanged row is left alone. What Sierra Club changed is what they think matters (00:32).
- Match the changed rows to GEM, then compare capacity, technology and location (a point 500 m off counts as a difference). Produce the result as a table and sort it by the size of the capacity gap, largest first (00:33).
- Work down the list until the gaps are down to roughly 10 to 100 MW, then stop. Last cycle this caught data centers GEM had at about 500 MW that Sierra Club had at 5,000 or even 30,000 MW (00:33 to 00:34). Each big gap is researched again and either GEM is fixed or GEM is shown to be right.
- "CR club" in the Gemini notes is the transcription of "Sierra Club".

**EIA.** A nice to have, not a need. Treat EIA IDs like any other ID: include one when the EIA is one of the only sources for a plant and the generator file would be worth checking again, but spend no extra time matching plants to the EIA. EIA is often behind the press on gas plants under development (00:35, Dan).

**When to run it.** As a quality check after a state's research, not before. Amalia: doing it first gets too messy (00:37). Baird takes the US-wide run: states already marked done first, the rest as their research finishes. For a state Amalia has not finished, the match suggestions go to her on her review page; for finished states Baird fills the IDs in (Gemini next steps). EIP and Sierra Club are US only.

**Air permit numbers outside Texas.** Superseded by Baird's call later on December 9: Texas only for now (see "Baird's answers" below). What the meeting said, kept for when other states come up: add one to Notes when it is found or easy to find; no sweep of every plant. Jenny wants the Texas numbers because they are so specific. Elsewhere a permit number in Notes is a bookmark: it tells the next researcher where to look first for new documents, so too many of them would bury that signal (00:14 to 00:16). A research agent that sees a permit number in Notes should treat it as a first place to check.

**Beyond Fossil Fuels.** Left for now. Dan keeps his own crosswalk that flags big changes and hands it to his research agent; the agent finds more than the Beyond Fossil Fuels data does. His fallback for Europe is to take whatever Beyond Fossil Fuels changed (00:38 and about 01:03).

## Baird's answers, 2026-12-09

Given after the meeting, in answer to the eight questions in the December 8 version. Where these differ from the meeting notes above, these win.

1. **Permit numbers: Texas only for now.** EIP's sheet is a good source of Texas permit numbers (Dan). Texas research runs first; the EIP match runs after it and fills in the Texas numbers that research did not.
2. **The EIP ID is `facility__id`.** That is the ID recorded in the database's EIP dropdown. See "EIP facility and project IDs" below for what the two columns mean.
3. **The newest EIP file** is the Google sheet "EIP IDs - Dec 2026" (link below).
4. **Sierra Club is a separate exercise, after EIP.** The new data is the "SC tracker (Nov 26)" tab of the Sierra Club sheet.
5. **ERCOT interconnection request numbers:** added to Notes when the researcher comes across one. No search for them. Recorded in `scopes/us-tx/note.md`.
6. **IDs are staged as updates and shown on the review page**, then applied through the supervised browser session like any other edit (section 5 below).
7. **Writing to the sheets:** the question was whether a script should type GEM IDs into the Sierra Club and EIP Google sheets itself, or only produce a table for a person to paste. Default until Baird says otherwise: no script writes to either sheet. The match produces a table, and a person copies it in.
8. **Cadence:** one big run before the end of this update cycle, then again in about six months. Not quarterly.

## Links to the ID sheets

The first two are the links in Dan's email of 2026-11-24. The others are the same sheets' working tabs and the related GEM documents, from `docs/reference/sop_pointers.md`.

- **Sierra Club sheet, "MATCHED IDs" tab** (Dan's link; the file is named "SierraClub_GEM IDs matched (do not share externally)"; IDs never entered in the tracker): https://docs.google.com/spreadsheets/d/11K84v5CPX38qb80ri8EFvPl2k2t7TR2MtWlZFXChAfc/edit?gid=1237763402#gid=1237763402
- **Latest EIP tracker on EIP's SharePoint** (Dan's link; needs a Microsoft sign-in; IDs are entered in the tracker): https://environmentalintegrity.sharepoint.com/:x:/s/SP_Research/IQCWDqikJL5cTpaL8WJePtTnAcMOVUuvXZRkFoHI5kLh8QU?e=gkmspO
- **Sierra Club sheet, "SC tracker (Nov 26)" tab**, the newest raw drop, which Dan added on November 24: https://docs.google.com/spreadsheets/d/11K84v5CPX38qb80ri8EFvPl2k2t7TR2MtWlZFXChAfc/edit?gid=1416498958#gid=1416498958
- **Sierra Club sheet, "GOGPT 02_25_2026" tab**, the GEM export with Sierra Club keys: https://docs.google.com/spreadsheets/d/11K84v5CPX38qb80ri8EFvPl2k2t7TR2MtWlZFXChAfc/edit?gid=1409216614#gid=1409216614
- **"EIP IDs - Dec 2026" Google sheet**, the newest EIP file (Baird, 2026-12-09). Tabs `OGW_ALLPowerPlants` (the full list), `NewforGEM_Plants`, `NewforGEM_Units`, `NewforEIP`. The column names are on row 2; row 1 says "Spreadsheet last updated on 7/28/26": https://docs.google.com/spreadsheets/d/1ao4bNCR29svmxxGQvyuMFCNPEpwHJ1SQIGRM-CGNhD8/edit
- **"EIP_GEM IDs matched" Google sheet, "EIP 07/28/26 data filtered" tab** (the older working copy), GEM's working copy of the EIP data with GEM IDs beside each row: https://docs.google.com/spreadsheets/d/14L3HqKEiP3GhHaWaotuf_pQiXvUT_xQtusokohch4Gg/edit?gid=72386477#gid=72386477
- **Oil and Gas Watch**, EIP's public page for one plant: `https://oilandgaswatch.org/facility/<EIP facility ID>`
- **GOGPT United States Data/Research Guide**, which describes the Sierra Club and EIA matching steps: https://docs.google.com/document/d/1MINDE8Y3rC2q4YCSQHYv2Tvv_M-icVPmOQ0n81sXsN0
- **Dan's email** is in the work inbox under the subject "EIP and Sierra Club newest data sets" (2026-11-24): https://mail.google.com/mail/u/0/#all/1a20f4186facb30b His Slack message of the same day: https://globalenergym-ufz6185.slack.com/archives/D02A7C4LP2N/p1795545258005469

## Where each ID lives

The database's ID dropdown was read on December 8 (table `external_id_system`, read-only). It has EIA, EIP and FERC. It has no option for TCEQ, for the Electric Reliability Council of Texas (ERCOT), or for any state air agency. "Pennsylvania DEP ID" and "TX RRC" exist but belong to the extraction tracker.

| ID | Where it goes | Source | State today (December 8 export, 1,750 US plants) |
|---|---|---|---|
| EIA plant code | Other IDs (location), system EIA | EIA-860M monthly file | 1,267 plants have one |
| EIA generator ID | Other IDs (unit), system EIA | EIA-860M monthly file | 2,954 unit rows have one |
| EIP facility ID | Other IDs (location), system EIP | EIP tracker | 459 plants have one |
| Sierra Club Plant Key and Unit Key | The "MATCHED IDs" tab of the Sierra Club sheet only. Never the database, never a note, never a citation | Sierra Club drop (latest "SC tracker (Nov 26)") | 1,424 of 2,121 rows matched, 373 blank, 316 excluded, 95 with a plant but no unit |
| TCEQ regulated entity number | Notes, Texas only | EIP's state facility number column, TCEQ records | 107 of 281 Texas plants have one |
| ERCOT interconnection request number (for example 26INR0560) | Notes, when the researcher comes across one | ERCOT monthly interconnection report | 35 Texas plants have one |
| Other states' air permit facility numbers | Not recorded for now (Baird, 2026-12-09) | EIP's state facility number column, the scope's permit harvest | None found in Notes outside Texas |

`scopes/us-tx/note.md` used to tell the agent to put the ERCOT number in Other IDs (unit). Fixed on 2026-12-09: it now says Notes.

## What the data shows now

**Sierra Club.** Dan added the tab "SC tracker (Nov 26)" with 2,294 unit rows and a status column named "October '26 Status". The "MATCHED IDs" tab still holds the April rows (2,121, status column "April '26 Status"). 219 units in the new drop are not in MATCHED IDs at all: 212 Planned, 6 Under Construction, 1 Terminated. Texas has 37, Missouri 18, Nevada 14, Louisiana 13, Oklahoma 12, Iowa 11. These are the rows most likely to be plants GEM lacks. `match_ids.py` reads only MATCHED IDs, so it does not see them.

**EIP.** "EIP IDs - Dec 2026" is a Google sheet, so the scripts can read it. Its full list (`OGW_ALLPowerPlants`, 592 rows) holds the same 564 facilities as GEM's July 28 tab, and its newest record is from July 28. So the facts in it are not newer; what is new is EIP's own matching. `NewforGEM_Plants` lists 46 facilities EIP thinks GEM lacks (Texas 16, Ohio 9, South Carolina 3) and `NewforGEM_Units` 11 units (Texas 5). Those are leads for the Texas update and for the run after it. `NewforEIP` lists 8 GEM units added since August 2025 for EIP to pick up.

Of 485 facility IDs the sheet ties to a GEM plant, 32 are on a plant in the export that does not hold that ID (North Carolina 4, Louisiana 4, Indiana 3, Ohio 3, Texas 3). 16 point at a GEM location ID that is not in the scoped US export, which needs a look at the unfiltered export. 8 GEM plants hold more than one EIP ID.

**EIP facility and project IDs.** A facility is the site. A project is one piece of work at that site, such as a phase or an expansion. 28 facilities have more than one project: Creekstone Delta Gigasite Data Center has Phase 1 at 300 MW and Phase 2 at 1,700 MW, and Red Butte Energy Center has an initial build and an expansion. The list has 564 facility IDs and 590 project IDs. The Oil and Gas Watch address is always `oilandgaswatch.org/facility/<facility__id>`, so the facility ID is the one GEM records, which matches Baird's answer 2. It comes in two forms: 332 facilities have an older ID starting `rec_` and 230 have a long hyphenated one. Both are live; 163 of the `rec_` facilities have a working page address. The first version's plan to replace `rec_` IDs is dropped.

What GEM holds today: 467 EIP IDs on US plants. 450 are facility IDs, which is right. 2 are project IDs and should be swapped for the facility ID. 15 match nothing in EIP's list and need a look. In Texas, 131 of 134 are facility IDs and 3 match nothing.

**Texas permit numbers.** EIP gives a TCEQ number for 120 Texas rows. For rows matched to a GEM plant, 104 are already in the plant's Notes, 7 plants have no number in Notes, and 1 has a different number. So EIP alone closes little; the larger gap is the 174 Texas plants with no number at all, most of them older operating plants EIP does not list. Those come from TCEQ's own records.

**Other states.** EIP gives a state facility number for 102 rows outside Texas (Ohio 13, Louisiana 10, Indiana 9, West Virginia 8, Pennsylvania 6). The state permit harvesters in `scopes/us-<st>/` already collect the same numbers for the plants they match.

## What to build

### 1. One national pass per run, sliced by state

Both lists are national, and the match is run twice a year: once before the end of this update cycle and again about six months later (Baird, 2026-12-09). So the unit of work is the run, not the state. `match_ids.py --all` runs every state against the fresh export and writes `work/ids/national_<date>/` with the full result and one slice per state. A state batch reads the national result when it is under a week old and otherwise redoes its own state. This also covers the states whose batches already ran without a useful ID step.

### 2. Read the newest drop, not only the matched tab

- Sierra Club: read the newest "SC tracker (<month> <year>)" tab alongside MATCHED IDs. A unit in the drop and not in MATCHED IDs is a new row. A unit in both whose status, capacity, technology or owner differs between drops is a change, which is what the tab's four "Change in ...?" columns record by hand today.
- Sierra Club against GEM: only the rows that changed between the last two drops (now November 2026 against April 2026). Match them to GEM, compare capacity, technology and location, and list the plants by the size of the capacity gap in MW, largest first. A person works down the list until the gaps reach about 10 to 100 MW (Dan, December 9). In-development plants first.
- Sierra Club: read the "GOGPT 02_25_2026" tab, a GEM export with Sierra Club keys on 970 plant rows and 643 unit rows. It is a ready crosswalk the script ignores.
- EIP: read the `OGW_ALLPowerPlants` tab of "EIP IDs - Dec 2026" (column names on row 2). The ID is `facility__id`, the same string as the end of the Oil and Gas Watch address. `match_ids.py` still points at the older "EIP_GEM IDs matched" sheet and expects the names on row 1, so it needs changing before the run. Reproduce EIP's `NewforGEM_Plants` and `NewforGEM_Units` matches and report where they disagree.

### 3. A matching ladder with a confidence on every row

Plant level, stopping at the first sure hit:

1. The sheets' own crosswalks: an already-matched row with the same Plant Key, the "GOGPT 02_25_2026" keys, EIP's own GEM location ID column, and EIP's GEM wiki link (to find the plant only, never cited).
2. The Sierra Club ORIS code equals a GEM EIA plant code, in the scoped export and the unfiltered one, since coal plants with gas units sit on the coal tracker's side.
3. The ORIS code is in EIA-860M but not in GEM: take the EIA plant's coordinates and name, find the GEM plant by distance and name, and list the EIA code as an ID to add. Script only, no research time (Dan, December 9).
4. For Texas, the TCEQ number in EIP equals one in a GEM plant's Notes.
5. Coordinates within 1 km of a GEM plant, plus name or owner similarity.
6. Name, state, owner and capacity at a lower bar, for proposals with no code and no coordinates.

Unit level: the Sierra Club Unit Code equals the EIA generator ID in Other IDs (unit); then capacity, year and technology. Sierra Club lists a combined-cycle block as separate turbine rows where GEM has one unit, so several sheet rows map to one GEM unit, and the output says so.

Each match is sure (crosswalk, ORIS, generator ID, TCEQ number), likely (coordinates plus name, or name plus owner plus capacity) or a guess (name alone). Each unmatched row gets a verdict: "excluded" under 50 MW; "not in GEM" for a terminated proposal with no GEM plant, since GEM tracks cancellations from 2020 only; "candidate add" for a planned, under-construction or operating unit at 50 MW or more with no GEM plant.

Calibration: the 1,424 rows the team already matched by hand are a labeled set. Run the ladder on them with the GEM ID columns hidden and measure each tier. The sure tier must be right on effectively every row before it feeds anything a person pastes or approves.

### 4. Four outputs, one per destination

1. **Database IDs.** EIA plant codes, EIA generator IDs and EIP facility IDs that GEM lacks, sure tier only. EIA codes are a by-product of the script, never a research task (Dan, December 9). Sierra Club keys are never in this list, and a test asserts it.
2. **Sierra Club crosswalk rows.** For each blank or new row: the sheet row or key, the GEM location ID, the GEM unit ID, the tier and a one-sentence reason, laid out to paste into the sheet. New rows from the drop come with all their Sierra Club columns so they can be appended to MATCHED IDs.
3. **Notes lines for Texas.** For each Texas plant with no TCEQ number in Notes: the number and where it was found. First from EIP (7 plants now), then from a TCEQ Central Registry lookup by plant name and county for the rest. Notes is additive, so this is a new line above the existing text, staged as an ordinary Notes edit with the existing additive rule. A plant whose Notes hold a different number from EIP's becomes a question, not an edit.
4. **Leads and differences.** Candidate adds go to the briefs as named add tasks and are answered in `coverage.json`, the way missing EIA plants are now. Status, capacity and year differences stay research tasks. The capacity gaps come as one national list sorted largest first, with the big discrepancies at the top; each big one becomes a task on the GEM plant's brief and is answered in `coverage.json`. A Sierra Club value is never the citation; the task says what their list shows and asks for a public source.

### 5. How database IDs reach the web form

Decided (Baird, 2026-12-09): IDs are staged as updates and reviewed on the review page. Today a person types every ID from a list. The change: give the two Other IDs columns a place in the updates work so the IDs appear on the review page and go through the supervised browser apply like any other edit. An ID has no Data Source, so the paired-source check exempts those two columns. The staged value adds to the existing IDs and never drops one. Files touched: `schema_constants.py`, `qc_checks.py`, `assemble_state.py`, `build_review_package.py`, the review app's column list in `../gem-review-app`, and the browser apply field map. CLAUDE.md's line "IDs have no Data Source and no staging lane" changes when this is built.

### 6. Writing to the Sierra Club and EIP sheets

No script writes to either sheet (Baird, 2026-12-09, until he says otherwise). The match produces a table laid out to paste, and a person copies it in. Filling `NewforEIP` for EIP is optional and done the same way, if at all.

### 7. Gate and checklist

Checklist row 38 passes for a state when every Sierra Club and EIP row in the state has a GEM ID (in the sheet or the paste block), "excluded", "not in GEM" with the reason, or a candidate add answered in `coverage.json`; and, in Texas, every in-development plant has a TCEQ number in Notes or a sentence saying where it was looked for. `state_gate.py` gate `ids_followup` grows to cover that.

## Order of work

1. Done: profiling, Dan's rulings, the dropdown check, the December 9 answers.
2. Texas research. The research agents record any TCEQ number and ERCOT request number they come across, in Notes (`scopes/us-tx/note.md`). EIP's `NewforGEM_Plants` and `NewforGEM_Units` Texas rows (16 and 5) go to the Texas scope agent as leads.
3. The EIP part of the build: read "EIP IDs - Dec 2026", the ladder for EIP, the database ID output, and Other IDs on the review page and browser apply. Well specified, so a cheaper model can build it against `tests/test_match_ids.py`.
4. The EIP match for Texas, after its research: missing facility IDs, the 2 project IDs and 15 unmatched IDs nationally (3 in Texas), and the TCEQ numbers from EIP that Notes still lacks (7 plants on December 8). Staged as updates on the Texas review page.
5. The EIP match for every other state, before the end of this cycle: states already marked done first, the rest as their research finishes. Suggestions for Amalia's unfinished states go on her review page.
6. Sierra Club, as its own exercise after EIP: the "SC tracker (Nov 26)" rows that changed since April (the 219 new rows among them), the capacity gap list largest first.
7. Docs and tests: `docs/sops/update.md` step 7, `docs/workflows.md` section 2, `docs/country_notes/united_states.md`, `scopes/us-tx/note.md` (ERCOT number goes in Notes), `docs/sops/qc.md`, `review_app/checklist.py` row 38, CLAUDE.md's ID matching bullet.

## Questions

All answered. The meeting's answers are below; Baird's answers above win where they differ (permit numbers are Texas only for now, the ERCOT number is added when found, IDs go through the review page, no script writes to the sheets, and the run is twice a year).

Answered at the meeting on December 9:

1. Other states' air permit numbers: in Notes when found or easy to find, never a sweep. Texas only is required.
2. Which EIP ID: the string after `/facility/` in the Oil and Gas Watch address, whichever form it takes. A `rec_` ID is right when that is what the address uses.
3. The newest EIP file: now in the "EIP IDs - Dec 2026" Google sheet.
4. Sierra Club: nothing goes back to them. Whether new rows are appended to MATCHED IDs by script output is still open, but the change review does not need it.
8. Run mode: one US-wide run by Baird, after each state's research, done states first.
9. Beyond Fossil Fuels: left for now; Dan's own crosswalk covers Europe.
10. Big discrepancy: no fixed bar. Sort by gap and stop around 10 to 100 MW.

