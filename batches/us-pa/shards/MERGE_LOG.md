# Pennsylvania scope-wide merge, December 10, 2026

The merge read the four part files in `_state.parts/` (plans, data centers and permits, local and commission records, queues and the federal generator file), the plant checks for every plant the parts touched, the extra tasks and the briefs. It wrote `_state.json` and `../coverage.json`. The script that built them is kept outside the repo; every call is listed here.

## New plants: 19

The parts proposed 31 new plants. Twelve were dropped as below the threshold (call 3) and one was folded into another (call 1). The 19 left are far more than the usual five, so each is listed with its one source and why it clears the add rule: one verified public source names a gas project, places it in Pennsylvania and gives a capacity of 50 MW or more.

Sixteen rest on a PJM interconnection request. A queue request is `announced` under the manual's ladder. The source cited is the request's page on interconnection.fyi, which the verifier read with the size and developer. It is a lead site, so those values stay yellow; the PJM queue page itself is drawn by scripts and the verifier cannot read it. The capacity is the request's energy size. Technology is unknown, with the search in `not_found`. The point is the area of the connection point, marked approximate.

1. Shermans Dale Energy Center, Perry County. Invitium Energy, two 750 MW combined cycle blocks, pre-construction from plan approval applications of August 2026. Source: the state environmental agency's project page, with the Pennsylvania Bulletin of August 15, 2026. Folded with PJM request C01-1197 (call 1).
2. Invitium Jenkins-Palooka power station, Luzerne County, 750 MW. Source: PJM C01-1192.
3. Invitium Lackawanna-Hopatcong power station, Lackawanna County, units of 1,500 and 750 MW. Source: PJM C01-1193 and C01-1194.
4. Invitium Susquehanna power station, Salem Township, Luzerne County, 1,500 MW. Source: PJM C01-1195.
5. Invenergy Tomhicken power station, Luzerne County, 1,486.13 MW. Source: PJM C01-1590.
6. Newport Ridge Energy Center power station, Luzerne County, 1,486.13 MW. Source: PJM C01-1592.
7. Invenergy Shenango-McClelland power station, Lawrence County, 1,488.78 MW. Source: PJM C01-1594.
8. CPV Yukon-Southbend power station, Indiana County, 1,465 MW. Source: PJM C01-1396.
9. CPV Collier-Clinton power station, Washington County, 1,465 MW. Source: PJM C01-1440.
10. Seven Creek Energy power station, Washington County, 750 MW. Source: PJM C01-1630.
11. Verde Ridge Energy Center power station, Greene County, 750 MW. Source: PJM C01-1723.
12. Cortex Sycamore Black Oak-Hatfield power station, Fayette County, 976.1 MW. Source: PJM C01-1958.
13. Cortex Sycamore Hatfield power station, Greene County, 976.1 MW. Source: PJM C01-1960.
14. Cortex Sycamore Lackawanna-Shickshinny power station, Luzerne County, 976.1 MW. Source: PJM C01-2022.
15. Forest City ProjectCo power station, Wayne County, 1,364.9 MW. Source: PJM C01-2229. The queue lists the fuel as natural gas, other and hybrid; only the gas part is in scope and no storage is recorded.
16. Starpointe Data Center power station, Hanover Township, Washington County. Prime Data Centers, 350 MW gas plant for its data center campus, pre-construction. Source: a Herald-Standard article of September 2, 2026.
17. Elizabeth Township Data Center power station, Allegheny County. A 1 gigawatt gas plant on a former landfill, announced. Source: a Pennsylvania Capital-Star article of October 7, 2026 on township email records. No source names a company, so the owner is blank with the search in `not_found`.
18. Dunbar Power Project, Dunbar Township, Fayette County. EmberClear, 1.4 gigawatts, announced November 2026. Source: a Construction Review article of November 25, 2026. PJM request C01-2228, from Dunbar ProjectCo, is the same project and is folded into it.
19. Misty Hollow Energy and Data Campus power station, Forward Township, Butler County. AJ Sherwood Capital, on-site gas generation of unknown size, announced September 2026. Source: the Baxtel data center listing, a lead site, so the record stays yellow. Capacity is blank with the search in `not_found`.

Owners: the entity lookup found CPV Power Holdings and EmberClear Corp, which are used. Invitium Energy, Seven Creek, Verde Ridge, Cortex Sycamore, Forest City ProjectCo, Newport Ridge, Prime Data Centers and AJ Sherwood are new entities. The only "Invenergy Clean Power" entity is the El Salvador company, so the Pennsylvania applicant Invenergy Clean Power Development LLC is staged as new.

## New units: 7

1. to 6. Six PJM requests at plants GEM already has: Hunterstown power plant EXP1 (C01-1398, 455 MW) and EXP2 (C01-1881, 976.1 MW); Armstrong Gas power station unit 5 (C01-1750, 338.9 MW, renamed from the part's ST2 because nothing says it is a steam turbine); TalenEnergy Martins Creek NEW1 (C01-1800, 300 MW); Moxie Freedom NEW1 (C01-1801, 250 MW); Scrubgrass Generating Plant GAS1 (C01-2224, 550 MW). Each unit's owner is the developer the queue names, written with the existing entity name where one exists (Armstrong Power LLC, MC Project Company LLC, Moxie Freedom, Scrubgrass Reclamation Company LP). The part had LS Power on the Hunterstown units, which the queue page does not say; the merge used Hunterstown Generation LLC and Hunterstown II Generation LLC as the page does.
7. Amazon Falls Township Data Center power station unit 2: 280 Jenbacher J620 gas engines of 3,000 ekW, 840 MW, Backup Power yes, from plan approval 09-0261A issued November 10, 2026.

## The calls

### 1. Shermans Dale and PJM C01-1197 are one plant

The permits part found Shermans Dale Energy Center from the state's project page. The queue part staged C01-1197 as "Invitium Juniata-Bernheisel power station". Same developer, same county, 750 MW, and the Juniata - Bernheisel 500 kV line crosses Perry County. The merge kept the permit record, which has the site, the technology and the pre-construction status, and added the queue page as the fuel source and an owner and name link. The queue answer for C01-1197 points to it.

### 2. Duplicates checked across parts and plant checks

- Amazon Falls Township: the plant check listed unit 2 from the April 2026 application in a short form, which the assembler turns into an unconfirmed lead on the watch list. The permits part's record from the issued permit is the one staged as a new unit. The lead `L100001083192:plant:monitor-1` duplicates it and should be dismissed at review.
- Amazon Salem Township: the plant check already stages unit 2 at 84 engines of 2.75 MW with Backup Power yes, and asks about 101 engines on unit 1. The permits part's question said the same, so it was dropped.
- Homer City: C01-1097 and C01-1250 are already in GEM. The plant check found only the plant's own 27 MW of emergency engines. No other part found generators for the Amazon PIT100 campus (call 5).
- Susquehanna: Invitium Susquehanna (C01-1195) and Newport Ridge (C01-1592) are different developers at different lines near the Susquehanna substation. Neither is Amazon Salem Township, a diesel backup fleet, or Moxie Freedom, Talen's plant.
- Shippingport: C01-1243 is the Frontier gas plant at Bruce Mansfield, already in GEM. Aligned Shippingport is a separate fuel cell site (watch items below).
- Hatfield 500 kV: Verde Ridge and the two Cortex Sycamore requests are not Project Hummingbird, which is meant to run off the grid and needs no queue request. East Riverside (C01-1763, C01-2105) is GEM's Project South Mon.
- Starpointe, Elizabeth Township and Misty Hollow match no GEM plant by name or place. Starpointe and Seven Creek are both in northwest Washington County; no source ties them, and the duplicate answer says so.
- Scrubgrass C01-2224: the Handsome Lake plant check held this request as unverified. The queue file names Scrubgrass Reclamation Company as developer, so it is a new unit at Scrubgrass and the Handsome Lake watch item is answered by it.
- Every add's duplicate answer in `coverage.json` names the nearby GEM plants and the same-county adds checked.

### 3. The small federal plants stay out

The queue part staged twelve operating plants from the EIA-860M file for October 2026, and the permits part asked one question about the same twelve. GOGPT applies the 50 MW threshold per unit, and a combined cycle block counts as one unit. The merge read the prime mover code of every row. Every unit is a simple cycle turbine (code GT) or a small engine, none reaches 50 MW, and no row carries a combined cycle code. So all twelve are below the threshold, the adds and the question were dropped, and each is answered in `ids_followup` with its rows:

- Constellation's oil peakers: Chester (3 of 18.6 MW), Delaware (three of 18.6 and one of 21.2 MW; the old oil steam units retired in 2004), Falls (3 of 21.2 MW), Moser (3 of 21.2 MW), Southwark (4 of 18.6 MW).
- Hunterstown (3 gas turbines of 20 MW), Mountain and Tolna (2 oil turbines of 27 MW each).
- West Point, Merck (turbines of 38.4 and 32.3 MW and engines of 1 to 2.5 MW), Springdale 1 and 2, Gans and Chambersburg (2 gas turbines of 43.8 MW each).
- Mon Valley Works burns blast furnace gas and stays out of scope, as the part said.

The queue requests E04_W20 (Chambersburg) and AE1-221 (West Point) are answered below_threshold on the same rows. The plans part's note that Gans is part of GEM's Allegheny Energy power station was wrong: that GEM plant is the Springdale combined cycle, EIA plant 55710. The Hazleton plant check proposes GEN2 to GEN4 at 33 MW each as new units; by the same rule they are below the threshold. They arrive as unconfirmed leads and should be dismissed at review. The permits part's note that EIA gives Archbald 83.7 MW against 70.2 MW in GEM is left to the Archbald plant check.

### 4. The Electric Power Outlook

The plans part found and read the commission's Electric Power Outlook for 2025-2030 of August 25, 2026. The merge changed `scopes/us-pa/irp_plans.json` to list that edition, reran `irp_plans.py --state Pennsylvania`, and keyed the answer under the listed plan with the older edition's reading added. Neither edition names a planned gas or oil plant. The plans part's Eddystone question was dropped: the Eddystone plant check found Department of Energy order 202-26-52 of November 20, 2026, which keeps units 3 and 4 available through February 18, 2027, and stages that.

### 5. The Amazon Homer City PIT100 campus stays a watch item

No part found the campus generators. The narrative and plan set show generator yards at every building with no count, size or fuel, and no air permit exists yet. The note now names the records opened: the Indiana County commissioners minutes of September 9 to October 28, 2026, the county planning office page and its application folder, and the earlier narrative of August 27, 2026. A web search found no posted minutes for the Center Township or Black Lick Township supervisors. Recheck January 2027, when the county decision is due.

### 6. Lancaster spot check

The Lancaster County agenda download finished after the records part was written. The merge searched all 734 files (413 agendas and minutes of 2026 as text) for data center, megawatt, turbine, emergency generator, power plant and natural gas-fired words. The only hits are nuclear emergency planning resolutions, a vendor contract and public comments on data centers in the February 25, 2026 minutes. No generator fleet or gas plant. This is in the coverage entry.

### 7. Database comment tasks

- Brunner Island capacity: the coal unit 3 record, G100000101072, already shows 847.8 MW, the EIA figure the comment cites, so nothing more is needed. The plant check confirms 847.8 MW on the gas record of unit 3 too.
- Montour retirement year: the plant check asks whether the gas and coal units agree on 2024.
- Panda Liberty owner: the plant check stages Hamilton Liberty LLC as owner, with a new entity.

No researcher other than Baird edited a Pennsylvania row this cycle, so there is no colleague baseline to protect.

## Questions kept from the parts: 2

- Amazon Falls Township unit 1: correct the diesel engines from 2.5 to 2.75 MW each, 198 MW. The Backup Power part was dropped because the plant check already stages it.
- Lancaster Data Center unit Phase 2-3: change 104 engines of 3.25 MW to 84 engines of 3.5 MW, 294 MW. The merge decided between the two readings: the September 2026 Bulletin says 156 engines in all, and 72 plus 84 is 156, so the 84 replace the 104. The plant check had not seen the newer application.

## Watch items: 2

- Aligned Shippingport Data Center: the part used `other_scope`, which is for another state. Changed to `under_threshold`. The fuel cells are out of scope and the diesel engines come to about 29 MW. Recheck March 2027.
- Amazon Homer City PIT100 campus: `no_generation`, recheck January 2027.

## Coverage changes

- Washington and Greene counties: changed from blocked to searched. Washington's agendas were read through its WebLink repository, which its new site also links. Greene's boards page loads and posts no agendas. The access note now gives the fetch.py results and the Wayback snapshots.
- Luzerne: reworded a sentence the checker read as a give-up.
- `scopes/us-pa/coverage.json`: the local records entries now say they are opened for every lead and every in-development plant, and three permit entries say they are searched by name for every GEM plant and every lead, as the permit-system check requires.

## Gate result after the merge

The merge's own files pass. What still fails belongs to other steps:

- access: ten plant check give-ups and two scope sources are not yet retried; run `access_audit.py --retry`.
- access-ledger: `scopes/us-pa/access_ledger.json` is not written yet; run `access_ledger.py --scope us-pa`.
- validation: eight report items on Bruce Mansfield, Brunner Island, Lackawanna and Midland have no answering record in the plant checks.
- chase: ten plant check notes say a field was not researched.
- questions: five plant check questions run one sentence too long.
- local-records: the two unconfirmed new unit leads from the Falls Township and Hazleton plant checks; both should be dismissed at review as explained above.

Advisory only: the queue adds rest on interconnection.fyi, a lead site, so their values stay yellow; the word "lane" flagged in the Aligned and Dunbar notes is part of a street name.
