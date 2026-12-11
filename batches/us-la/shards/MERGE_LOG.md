# Louisiana scope-wide merge, December 10, 2026

The merge read the four part files in `_state.parts/` (plans, data centers and permits, local and commission records, queues and the federal generator file), the plant checks for every plant the parts touched, and the briefs. It wrote `_state.json` and `../coverage.json`. The script that built them is kept outside the repo; every call is listed here.

## New plants: 11

Each add names its main source.

1. Meta Richland Parish Data Center power station. Diesel backup fleet, 75.5 MW: 24 generators of 3 MW and 7 of 500 kW. Source: the state air permit 2460-00035-00 of July 23, 2025 (document 14862865, pages 3 and 8 to 10). Backup Power yes.
2. Hut 8 River Bend Data Center power station. Diesel backup fleet, 78 MW: 26 generators of 3,000 kilowatts. Source: the permit change application of October 23, 2026 (document 15414935, section 1.4). Backup Power yes.
3. Amazon Benton Data Center power station. Diesel backup fleet, 434.75 MW: 164 generators. Source: the air permit application received November 25, 2026 (document 15444007, Table 1 on page 4). Backup Power yes.
4. Amazon Shreveport Stateline Data Center power station. Diesel backup fleet, 436.4 MW: 166 generators. Source: the air permit application received October 13, 2026 (document 15418357, Table 1 on page 4). Backup Power yes.
5. RDIV West Richland Data Center power station. 1,368 gas engines that run the data center until grid power comes, so Backup Power no. Capacity is blank. The application gives only engine horsepower, 1,057,605 in all, which is shaft power, and the reason is in `not_found`. Source: the Title V application of September 2026 (document 15371277, pages 39 and 69). The owner, RDIV Renewables Resource Development LLC, is not yet a GEM entity.
6. Venture Global Cameron Campus Data Center No. 1 power station. One 720 MW combined cycle power island. Source: the Title V and PSD application of October 15, 2026 (document 15395109, section 1.2.1).
7. Venture Global Cameron Campus Data Center No. 2 power station. Three 720 MW power islands, 2,160 MW, feeding Data Center No. 1. Source: the application of October 15, 2026 (document 15394113, section 1.2.1).
8. Venture Global Plaquemines Campus Data Center No. 1 power station. Four 720 MW power islands, 2,880 MW. Source: the application of October 30, 2026 (document 15429117, section 1.1). City changed from Point Celeste to Port Sulphur, the town the application names.
9. Benton power station. SWEPCO's combined cycle in Bossier Parish, 1,300 MW, announced, start 2031. Sources: AEP's release of May 18, 2026, SWEPCO's gas supply request of June 15, 2026, and the air modeling protocol of August 26, 2026 (document 15337410, page 6, about 1.3 GW gross).
10. Project Cayman power station. One Nuclear Energy's 2,880 MW gas plant in Ascension Parish, announced. Source: a POWER magazine article of September 2, 2026.
11. Lafayette Rork-Sellers Road power station. A 400 MW simple cycle gas turbine, announced. Source: MISO queue request J4110.

## The calls

### 1. Delta Forge is an update of the Cleco placeholder, not a new plant

The queue part had staged "Cleco Delta Forge power station", 756 MW, as a new plant. The merge dropped it. Cleco's application of July 1, 2026 in docket U-38035 says its interim resource plan of September 2025 shows the need for new dispatchable generation, and that the data center reinforces the need but does not create it. It also says the combined cycle is needed regardless of the data center and serves the whole system. The plan's preferred portfolio has one combined cycle before 2039: 665 MW in 2033, which is GEM's Cleco Power 2025 IRP power station 1 (L100001064292). The testimony gives March 2033 as the earliest operation date. Cleco also pushed back its 2027 plan schedule because this docket changes its plan. So the docket plant and the placeholder are the same resource.

The scope-wide file cannot carry an edit to an existing plant, so the update is one question on L100001064292. It recommends: rename to Cleco Delta Forge power station and keep the old name as an Other Name; set capacity to 756 MW; set status to pre-construction with a July 2026 milestone; keep start year 2033; move the point to Boyce in Rapides Parish; keep Cleco Power LLC as owner; and add the application, testimony and news story as sources. The plant check on this placeholder confirmed the plan values at 665 MW because it did not have the docket. The reviewer should take the question's values over that check's capacity and status cards.

### 2. Benton: one record, an add

The records part found Benton with capacity blank. The permits part found it at 1,300 MW from the modeling protocol. The merge kept one record that uses the records part's location and dates and the permits part's capacity. Benton is not one of GEM's SWEPCO 2024 IRP placeholders (L100001063526, 27 and 28). Those are simple cycle gas turbine blocks of 240, 240 and 480 MW for 2037 to 2040, taken from a system-wide plan that names no Louisiana site. Benton is a 1.3 GW combined cycle for 2031. The placeholders stay as they are.

### 3. Bossier Parish Longwood (SPP GEN-2024-379) is very likely Benton

The queue part staged this request as a separate 1,694 MW plant with no owner. The merge folded it into Benton. The request is for a gas plant in Bossier Parish with AEP as the transmission owner, and SWEPCO is an AEP utility. Its requested capacity of 1,350 MW matches Benton's 1.3 GW. Its in-service date of May 1, 2030 is one day after the date SWEPCO's gas request gives for test fuel, April 30, 2030. No document names the request as Benton, so the queue's 1,694 MW nameplate is not used. The queue answer points to the Benton add, and the Benton notes explain the link.

### 4. Project Cayman and the Venture Global campus power islands are new plants

Project Cayman is in Ascension Parish, about 7 km from Clean Hydrogen Works and 11 km from Geismar cogeneration. It has nothing to do with an LNG terminal.

Each of the three Venture Global campus applications says in section 1.4 that the campus is a separate source from the LNG terminal next to it. Each campus has its own industry code, and neither the campus nor the terminal supports the other. The power islands supply the data centers, not the liquefaction plants. So they are new plants, not new units of Plaquemines LNG (L100001063717), CP2 LNG (L100001048547) or Calcasieu Pass LNG (L100001063643). CP2's own Phase 3 power island, 720 MW in the CP2 expansion application of July 2026, is a different block and is already in GEM.

### 5. Data center backup fleets

Meta, Hut 8 and both Amazon sites are adds with Backup Power yes, as the parts staged them. RDIV is prime power, so Backup Power is no, and its capacity is blank as explained above. The three Venture Global campuses have only one emergency generator each, so Backup Power is no. Before keeping each figure, the merge checked the generator counts against the saved text of each permit table.

### 6. BASF Geismar (federal plant 10319) and Formosa Plastics (54518) stay below the threshold

The federal generator file of October 2026 codes every turbine at both plants as a simple cycle gas turbine (code GT) and every steam unit as a separate steam turbine (code ST). No row carries the combined cycle codes CT and CA or a shared unit code. So the file shows no combined cycle block, every unit is under 50 MW, and both stay below_threshold. The rows are cited in `coverage.json` under `ids_followup`.

### 7. Capacity questions: one per plant, matched to the plant checks

- Pointe Coupee: one question recommends 780.3 MW per unit, the federal generator nameplate, and the Mitsubishi M501JAC model from the air application. It agrees with the plant check's own question. The commission figure of 754 MW and the air application's 750 MWe are given as context.
- Richland Parish: one question recommends keeping 780.3 MW and adding a Notes line with Entergy's 754 MW. This matches the Franklin Farms and Richland figures from the federal file.
- Franklin Farms: no question. The permit's 1,500 MW is a rounded figure for the whole station, and the plant check keeps 780.3 MW per unit from the federal file. The answer is recorded under `data_centers`.
- Magnolia: one question recommends 722.9 MW for unit 1, the federal nameplate, and 730 MW for unit 2 from the May 2026 permit. It settles the plant check's open question on 694 versus 722.9 MW in favor of nameplate.
- Plaquemines LNG: one question recommends 710 MW for Phase I and Phase II. The August 2026 modification application, section 1.1, says so. The plant check raised no capacity question.

### 8. Cleco sale

There is no owner change, and there is one question, on Brame. The commission approved the sale in Order U-37963 on November 18, 2026, and no closing has been announced. The question says it covers every Cleco plant and updates the plant checks' earlier sale questions, which were written before the vote.

### 9. Verification of the state permit documents

The state document viewer at `edms.deq.louisiana.gov/app/doc/view?doc=...` shows page images. Its download address, `edmsv2/doc/download?docid=` followed by the document number in hex, opens the viewer application, which asks for a reCAPTCHA check before it gives any file. The merge tried it on document 15444007. The address checker therefore cannot read these documents. Each value that rests on one of them stays at medium confidence. Its verification is marked as loaded with the value not machine-found, and its note names the page and the row, read by text recognition. The merge re-read the saved text of every cited permit and found each value where the note says. The `verified` gate accepts this form. The one Meta owner link with no readable mention of Meta (document 15060187) was dropped; the Louisiana Illuminator story carries the owner.

## Other changes to part records

- MISO J4110: the queue names Cleco Power only as the transmission owner, and MISO does not publish who asked for the connection. The plant was renamed for its place and the owner left blank. The add also answers the Bonin plant check's question about J4110. Bonin's own request, J2791, connects at Doc Bonin 69 kV with Lafayette Utilities System as owner, so J4110 is not a Bonin unit.
- Owners use the entity names the lookup returned: Meta Platforms, Hut 8, Amazon Data Services, Venture Global LNG, Southwestern Electric Power and One Nuclear Energy.
- Project Cayman: the storage part of the announcement was removed from the notes, because GOGPT does not track storage.
- Plans questions: the Nelson 6 gas conversion question was kept. The Little Gypsy question was reworded to keep 2029, the date the plant check confirmed from the federal file, and to add a Notes line about Entergy's 2030 planning assumption. The Bonin question was dropped. Its capacity, start year and status points are already covered by the Bonin plant check, and the 2025 report's "underway" refers to work before the June 2026 air permit application, not to construction.
- ExxonMobil-NextEra: the permits part's location question was dropped. The plant check already asks the same thing.
- Coverage: the Calcasieu and Richland local sources now say which fetch.py steps and archive lookups were tried. The four data center sites closed without an add now name the parish records opened or why none exist. The merge opened the Tangipahoa Parish Council agendas page itself; it posts files only through February 2023.

## Watch items

None. Every lead was either added or answered in `coverage.json`.
