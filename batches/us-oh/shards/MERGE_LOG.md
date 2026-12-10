# Ohio scope-wide merge, December 10, 2026

The merge read the four part files in `_state.parts/` (plans, data centers and permits, Power Siting Board and local records, queues and the federal generator file), the plant checks for every plant the parts touched, the data center brief and the Ohio source list. It wrote `_state.json` and `../coverage.json`, then ran the assembler, the duplicate check and the gate. The script that built the files is kept outside the repo; every call is listed here.

## New plants: 35

Ohio has far more than the usual five adds. That is expected in this run. Each add below has its one source and the reason it clears the add rule: one verified public source names a gas or oil generating project, places it in Ohio, and gives a capacity of 50 MW or more, or no capacity at all.

### Data center backup engine fleets: 25

Each rests on an Ohio Environmental Protection Agency air permit or letter in the eDocument portal (h14221.hylandcloudgov.com), and the permit part counted the generators from the permit's equipment table. Each fleet is diesel, internal combustion, Backup Power yes, captive data center, with one unit row per engine size. Status is pre-construction, because a permit alone is on record.

1. Aligned Pataskala, Licking County. Permit P0140511 of August 31, 2026: 126 generators of 3,000 kWe and 3 of 1,500 kWe, 382.5 MW.
2. CyrusOne New Albany, Licking County. Permit P0138459 of November 18, 2025: 140 of 2,250 kW and 5 of 1,500 kW, 322.5 MW.
3. Vantage New Albany, Licking County. Permit P0136801 of October 31, 2024: 132 Caterpillar 3516E of 2,750 kWe, 363 MW.
4. QTS New Albany 785 Beech Road, Licking County. Permit P0134869 of January 4, 2024: 62 of up to 2,500 kWe and 2 of 1,250 kWe, 157.5 MW at the high end of the permit's range.
5. QTS New Albany 1225 Beech Road, Licking County. Permit P0134868 of January 4, 2024: 102 of up to 2,500 kWe, 255 MW at the high end.
6. CyrusOne Lebanon, Warren County. Permit P0136107 of August 12, 2024: 32 generators, 67 MW. The permit gives mechanical kilowatts only. The electrical ratings come from the model numbers, which carry them, and the note says so (call 6).
7. Amazon Jeffersonville CMH220, Fayette County. Permit P0138603 of October 29, 2025: 226 generators, no rating given, so capacity is blank (call 6).
8. Amazon Jeffersonville CMH205, Fayette County. Permit P0138469 of November 12, 2025: 425 generators, capacity blank.
9. Amazon Licking County CMH050. Permit P0138467 of August 13, 2025: 95 of 2,500 ekW, 237.5 MW.
10. Amazon Franklin County CMH051. Administrative change P0138183 of June 25, 2025: 95 of 2,500 kWe, 237.5 MW.
11. Amazon Franklin County CMH052. Administrative change P0138186 of July 1, 2025: 95 of 2,500 kWe, 237.5 MW.
12. Amazon New Albany CMH070, Licking County. Title V permit P0137357 of September 9, 2025: 127 generators, 321.8 MW.
13. Amazon Licking County CMH082. Title V permit P0138729 of February 19, 2026: 139 generators, 359.1 MW.
14. Amazon Hilliard CMH091, Franklin County. Title V permit P0137488 of October 14, 2025: 112 generators, 279.3 MW. A different campus from CMH072, which GEM already has as Amazon Hilliard.
15. Amazon Johnstown CMH116, Licking County. Permit P0137625 of July 29, 2025: 303 generators, 825 MW.
16. Amazon Union County CMH086. Title V permit P0137358 of July 29, 2025: 131 generators, 333 MW.
17. Amazon Union County CMH071. Administrative change P0139083 of January 9, 2026: 92 generators, 232.6 MW.
18. Amazon Johnstown CMH098, Licking County. Permit P0139005 of February 10, 2026: 388 generators, capacity blank.
19. Amazon Marysville CMH170, Union County. Permit P0140211 of June 2, 2026: 58 generators, capacity blank.
20. Amazon Shelby County CMH232. Draft permit P0141118 of November 9, 2026: 184 of 2.75 MW and three smaller, 513.1 MW.
21. Amazon Canton CMH175, Stark County. Canton City Public Health letter of September 25, 2026 on application A0082296: 96 of 2.75 MW and two smaller, 265.9 MW. The letter does not name the fuel; diesel is taken from the other Amazon permits and the note says so.
22. Vantage Millersport OH2, Fairfield County. Permit P0138518 of December 16, 2025, held by Sierra Realty Investments: 617 diesel generators of 2,750 kW, 1,696.75 MW. This is the backup fleet of the Vantage campus that Fairfield Energy Center will feed; it is a separate plant from that gas plant and from the shelved Millersport Energy Center.
23. Aligned Conesville, Coshocton County. Permit P0138243 of September 8, 2025: 37 of 3,000 ekW and 4 of 1,500 ekW, 117 MW.
24. Edged New Albany, Franklin County. Permit P0136456 of December 11, 2024: 80 non-emergency diesel engines of 685 kW mechanical, 54.8 MW mechanical, and 2 emergency engines. No electrical rating, so capacity is blank (call 6). The 80 engines run as main power, so their row has Backup Power no.
25. Cologix Columbus, Franklin County. Permit P0136214 of August 30, 2024 and change P0136314: 25 of 2,250 kW, 56.25 MW.

### Gas plants from Power Siting Board records: 3

26. Socrates the Younger Power Generation Facility, New Albany, Licking County. Will-Power OH, 250 MW, approved June 25, 2026 in case 26-0169-EL-BLN. Source: a Public Utilities Commission of Ohio bulletin of June 26, 2026. Pre-construction. The Socrates North plant check had found Williams lists a separate STY Power Generation Facility; this is it.
27. PORTS Energy Center I, Piketon, Pike County. Portsmouth Gas DevCo, 1,700 MW from 48 simple-cycle GE Vernova aeroderivative turbines, case 26-0746-EL-BGN, application in effect October 15, 2026. Source: a citizens group slide deck that quotes the case and the totals; the docketing system cannot be read by the link checker. Pre-construction (call 3).
28. PORTS Energy Center II, Pike County. Same developer, up to 5,000 MW, pre-application letter of October 15, 2026, case 26-1070-EL-BGN. Same source. Announced. Technology is unknown because the letters name simple and combined cycle with no split.

### PJM interconnection requests and a developer announcement: 7

A queue request is announced under the manual's ladder. Except for Tenaska, the source is the request's page on interconnection.fyi, a lead site, so those values stay yellow; PJM's own cycle queue file cannot be read by the link checker. Technology is unknown with the search in `not_found`, and the point is the middle of the county, marked approximate.

29. Tenaska Tri-State Energy Hub power station, Saline Township, Jefferson County. Tenaska news release of May 7, 2026: combined cycle up to 1,700 MW. Two units of 850 MW, PJM requests C01-2114 and C01-2121.
30. Seminary Ridge Energy Center power station, Licking County, 458.1 MW. Source: PJM C01-1308. The Socrates South plant check found this request is not Socrates South.
31. Rolling Hills Energy Center Carroll County power station, 650 MW. Source: PJM C01-1487. Not the Rolling Hills Generating plant in Vinton County. Chestnut Run, already in GEM in Carroll County, is a different developer; the duplicate answer says so.
32. to 35. Cortex Sycamore in Columbiana, Muskingum, Carroll and Perry counties, 976.1 MW each (call 2). Perry adds a second unit of 250 MW from C01-2024 at Junction City 138 kV.

Owners: the entity lookup found Aligned Data Centers, CyrusOne, Vantage Data Centers, QTS Realty Trust, Amazon Data Services, Edged, Tenaska Energy and Will-Power, OH LLC, and those exact names are used. No match exists for Cologix, Portsmouth Gas DevCo LLC, Seminary Ridge Energy Center LLC, Rolling Hills Energy Center LLC or Cortex Sycamore LLC, so each is a new entity (Cortex Sycamore LLC is also new in the Pennsylvania batch; one entity should serve both). Sierra Realty Investments, the Vantage OH2 permit holder, has no match and is not used as owner; the permit's facility record names Vantage Data Centers. The five new owners are entity records in _state.json; the assembler reads them since this run.

## New units: 4

1. Fairfield Energy Center unit TG1-24: 24 Solar Titan 130 gas turbines of 16.5 MW, 396 MW, pre-construction, from Ohio EPA draft permit P0140492 of October 8, 2026. GEM has only the 16 Siemens turbines. The Fairfield plant check asked the same question from the Power Siting Board order; this unit answers it, so that question should be dismissed at review. The equipment source key was renamed to the export's Turbine/Engine Equipment Data Source.
2. Apollo Power Generation Facility unit P003-P008: six Caterpillar G3520 gas engines from final permit P0139272 of June 2, 2026, at 2.5 MW each, 15 MW (call 4). Renamed from EG1-6 to match GEM's other Apollo rows, which are named by permit unit numbers. Status changed from pre-construction to construction to match the rest of the plant, citing the BG Independent News article the plant check verified. The 2.5 MW comes from the same company's Neo permit for the same model, so the row is marked low. It answers the plant check's question on whether six rows match 27 machines.
3. and 4. FirstEnergy West Lorain units 7A and 7B: steam turbine sections that turn the existing turbines into combined cycle, from the PJM AG1-500 impact study and the interconnection agreement accepted May 16, 2025. Pre-construction. Capacity is blank because the 406.4 MW request includes uprates to units 2 to 5. The manual treats a steam turbine added to older gas turbines as a separate new unit, with a Status Detail line saying it will run in combined cycle.

## The calls

### 1. Fuel cells are out

GOGPT does not track fuel cells. The records part's Hilliard fuel cell watch item (72.9 MW of Bloom Energy fuel cells for Amazon, case 25-0649-EL-BLN) and the permits part's question on the AEP Ohio Hilliard fuel cell facility were dropped. The watch item had also misused `other_scope`, which means another state. The data center answer for the fuel cell site is `no_generators` with that reason.

### 2. Cortex Sycamore: one plant per county

Cortex Sycamore LLC filed ten nearly identical gas requests of about 931 MW in four counties in April 2026. As in Pennsylvania, each county is one add, and requests in the same county are folded into that plant: C01-1950 and 1951 in Columbiana, 1964 and 1965 in Muskingum, 1970 and 1971 in Carroll, 1977 and 1978 in Perry. Each note says the requests look like alternative sites for one project. In Perry, C01-2024 is a different size at a different line, so it stays a second unit of 250 MW.

### 3. Portsmouth

PORTS Energy Center I and II are adds. The question that recommends cutting GEM's 9,200 MW Portsmouth Powered Land Project to the remaining 2,500 MW is kept, with concern type duplicate. The Portsmouth plant check had asked to keep the single unit until the applications state capacity; the PORTS I application is filed and has a staff report of December 4, 2026, so that question is answered by the adds and should be dismissed at review. Its status question becomes moot for the same reason.

### 4. Neo engines: no new unit

The Neo air permit lists four Caterpillar G3520 gas engines of 2,500 kW, 10 MW, as part of the plant's main supply, not backup. On its own, an engine set of 10 MW is under the manual's 50 MW engine set threshold. GEM carries Neo as one unit holding the turbines only, 682 MW. The manual's rule of December 9 puts a modular fleet in one row per machine group, but says a past entry that lumps a fleet stays as it is and the difference is raised in a question. So the engines are not a new unit. They are written into the Neo capacity question, which also gives the siting case's 500 MW net output, and that question folded into the plant check's own capacity question. Apollo is the opposite case: GEM already splits Apollo by machine group, so the missing engine group is a new row there.

### 5. Data center sites

Every site in the data center brief is answered under its own site id, and the gate's data center check passes: 20 of 28 sites needed an answer. Extra sites the permits part found carry `extra-` keys: the 19 other adds, three Microsoft campuses (CMH02, CMH18, CMH47; `no_generators`, watch items) and the below-threshold Cologix, Amazon OOH9 and fuel cell sites. EdgeConneX New Albany North's draft permit also lists about 10.8 MW of diesel emergency, black start and fire pump engines; that is under the 50 MW backup threshold, so they are not added, and the permits part's question on them was dropped because the plant check already proposes the new engine rating. Two brief sites, Amazon CAK4 (apparel printers) and Ohio University's heating plant, are closed as not data centers on the permit alone; no city or county record was opened for them, and their notes say so.

### 6. Blank capacity and model-number ratings

The four Amazon adds with no rating in the permit (CMH220, CMH205, CMH098, CMH170) and Edged New Albany stay adds with capacity blank and the search in `not_found`. CyrusOne Lebanon keeps 67 MW from the model numbers, with the note saying the permit gives mechanical kilowatts only.

Three Amazon permits (CMH050, CMH051, CMH052) replace earlier permits for the same campuses, so some generators may already be installed. No source read says so, so they stay pre-construction, and each note says this. The reviewer may want to check these three for operating status.

### 7. Socrates North and South status

- Socrates South: the plant check already proposes operating from two news sources with no month. The records part's question would have repeated it. It now asks only to date the operating step August 2026 from Will-Power's in-service notice of July 22, 2026.
- Socrates North: one status question. The in-service notice of November 3, 2026 is in the unreadable docketing system, and a web search found only a news item saying the plant was on track for mid-November. The recommendation keeps construction and adds a Status Detail line until a source says it runs.
- The permits part's single engine-count question for both plants was split into one question per plant, on each plant's engine unit: the August 4, 2026 permits for Plato North and Plato South list 7 Caterpillar G3520 engines, where GEM has 15. The South question answers the plant check's question on whether 284.5 MW matches what was built. These two cannot fold into the plant checks' capacity questions, because those sit on one unit of a four-unit plant.

### 8. Questions merged, dropped and kept

- Folded into the plant's own question: Neo capacity (call 4).
- Merged with each other: the two PowerConneX I and II questions (the records part's case numbers and the permits part's engine rating of 19.26 MW) became one question.
- Dropped as duplicates of a plant check: the Mone owner question (the Mone plant check asks the same from the federal generator file), the PowerConneX Ashville certificate question (the plant check already adds the November 19, 2026 certificate to Status Detail and asks about 800 MW), and the EdgeConneX North rating question (call 5).
- Reworded: Bluegrass now says the plant check's 28 turbines plus 4 standby match the permit's 32 GE option. Amazon Hilliard CMH072 keeps pre-construction, since a Title V permit alone does not show the generators are installed. New Albany 3 asks about the 450 MW net output.
- Kept as written: Apollo certificate of 350 MW and its amendments.

### 9. Other cross-checks with the plant checks

- The Millersport plant check asks whether Fairfield Energy Center is a new plant GEM lacks. GEM already has it (L100001083782), so that question should be dismissed at review.
- Battery and storage mentions were removed from the Socrates the Younger record and from every question, under the rule that batteries are never raised.
- Socrates the Younger's single unit holds twenty Solar PGM 130 turbines and four Caterpillar 3520 engines. No readable source gives each machine's rating, so it stays one row with the plant total, and the note says so.

## Watch items: 5

- Buckeye Power new combined cycle or combustion turbine: `not_committed`, recheck June 2027. A February 2026 cooperative slide deck says one is likely within ten years, with no site or size.
- Microsoft CMH02, CMH18 and CMH47, Licking County: `no_generation`, recheck March 2027. Ohio EPA letters of December 7, 2026 say each application is complete and name no generators. The notes now say which New Albany council minutes and planning packets were read.
- Bowling Green 5 MW Data Center: `no_generation`, recheck March 2027. The 5 MW is the data center's size, not a generator, so the capacity was cleared. The applicant's Excelsior, Minnesota address matches the developer Oppidan.

## Coverage

- `coverage.json` holds all 20 Ohio sources, 36 queue answers, one federal generator file answer (Yankee Street, seven turbines under 50 MW each), 54 data center answers, 8 resource plans and a duplicate answer for every add.
- The Ohio EPA notice site is blocked behind an OHID sign-in. Its answer now records what fetch.py returned and that the only Wayback snapshot is from July 2024.
- PJM AG1-500 now points to the West Lorain new units by their real record ids.
- `scopes/us-oh/coverage.json`: the Ohio EPA air permit page entry now says its permits are read through eDocument with the harvester, searched by name for every GEM plant and every lead, as the permit-system check requires.

## Gate result after the merge

The merge's own records pass every gate. What still fails belongs to other steps:

- verified and build: 48 Fairfield Energy Center plant check values cite a docketing system document the link checker cannot read.
- access: 22 plant check give-ups and 3 scope addresses are not yet retried; run `access_audit.py --retry`.
- validation: the undated construction steps on three Socrates South units and one Chillicothe Paper unit have no answering record in the plant checks.
- chase: eight plant check notes say a field was not checked.
- questions: five plant check questions have a three-sentence recommendation, including the Neo capacity question this merge folded into.

Advisory only: the PJM queue adds rest on interconnection.fyi, a lead site, so their values stay yellow; the word "green" flagged in the Bowling Green watch item is part of the city's name.
