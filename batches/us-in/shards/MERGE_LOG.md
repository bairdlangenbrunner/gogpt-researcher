# Indiana scope-wide merge, December 10, 2026

The merge read the five part files in `_state.parts/` (resource plans; data centers and permits; commission and local records; the MISO queue; the PJM queue and the federal generator file), the plant checks for every plant the parts touched, the scope, data center, plan and harvest briefs and the Indiana source list. It wrote `_state.json` and `../coverage.json`, then ran the assembler, the duplicate check and the gate. The script that built the files is kept outside the repo; every call is listed here.

## Counts

- New plants: 22
- New units at plants GEM has: 4
- Questions: 16 in `_state.json`. The assembler folded 11 into the plant check's own question on the same plant, so 5 stand as their own cards.
- Watch items: 1
- New owner entities: 8

## New plants: 22

More than five adds was expected in this run. Each add below was decided on the add rule: one verified public source names a gas or oil generating project, places it in Indiana, and gives a capacity of 50 MW or more, or no capacity.

### Data center backup engine fleets: 6

Each rests on an Indiana Department of Environmental Management (IDEM) permit, draft permit or application in the Virtual File Cabinet, and the permit part counted the generators from the equipment list. Each is diesel, internal combustion, Backup Power yes, captive data center, pre-construction.

1. Amazon Hobart Data Center power station, Lake County. Draft permit of November 13, 2026: 766 generators of 2,750 kWe in sites SBN520 and SBN750 plus 16 smaller, 2,118.85 MW.
2. Amazon Wheatfield Data Center power station, Jasper County. Draft permit of September 24, 2026: 384 generators of 2,750 kWe and 7 smaller, 1,061.25 MW.
3. RadiusDC Plainfield Data Center power station, Hendricks County. Draft permit of November 12, 2026: 23 generators of 2,500 kWe and 2 of 500 kWe, 58.5 MW.
4. Microsoft La Porte Data Center power station. Draft permit of October 29, 2026: 42 of 3,000 kWe and 6 of 500 kWe, 129 MW. Owner changed to the existing entity Microsoft Corp, which the entity lookup found; the part had proposed a new entity.
5. Microsoft Granger Data Center power station, St. Joseph County. Draft permit of October 26, 2026: the same fleet, 129 MW. Owner Microsoft Corp.
6. Fluidstack Sullivan Data Center power station. Application of October 6, 2026: 38 generators, 55.77 MW.

### Gas plants with a permit, an application or zoning: 3

7. Blue Power Brazil Data Center power station, Clay County. Final Part 70 permit of September 24, 2025: seven 57 MW combined cycle turbines and three 5.1 MW pilot turbines, power only for a nearby data center. The word "storage" in its note is the company's natural gas storage site, not a battery.
8. Raeden Pittsboro Data Center power station, Hendricks County. Pittsboro zoning staff report: 36 gas engines, up to 300 MW, approved November 12, 2026. Main power for the campus, so Backup Power no.
9. Kingsbury power station, La Porte County. NiSource Generation Company application of November 4, 2026: two combined cycle and two simple cycle turbines, about 1,800 MW for the plant. Unit capacities stay blank because the application gives only the total.

### Resource plan additions: 5

10. and 11. Hoosier Energy 2026 IRP power stations 5 and 6: the 50 MW turbine of 2039 and the 400 MW turbine of 2044 in Table 22 of the 2026 plan. None of the four 2023 placeholders carries them.
12. AES Indiana 2025 IRP power station 7: the second 700 MW combined cycle by 2045.
13. and 14. CenterPoint Energy Indiana South 2025 IRP power stations 1 and 2: the 1,361 MW combined cycle and the 385 MW turbine of the Alternate Preferred Portfolio. It is one of the plan's two preferred portfolios, so these are adds, the way AES Indiana's Mid Data Center resources were.

These five use the shared placeholder point of the other Hoosier Energy placeholder, so the duplicate check finds them at zero distance from Hoosier Energy 2023 IRP power station 3; each duplicate answer says the point is a placeholder.

### Queue requests and other announcements: 8

15. and 16. Cortex Sycamore DeKalb County power station (PJM C01-1952) and Cortex Sycamore Marshall County power station (PJM C01-2020), 976.1 MW each, announced, low. The part had made one plant with Marshall as an alternative point. As in Ohio and Pennsylvania, each county is one plant, so they were split.
17. RWE St. Joseph County power station, PJM C01-1707, 250 MW, announced, low (call 4).
18. Trotman Energy Center power station, Sullivan County: two dual-fuel gas combustion turbines, 510 MW, MISO expedited request E0063 (call 3).
19. Sullivan County MISO J4005 power station: a 500 MW gas combined cycle, owner blank, low (call 3).
20. Morgan County MISO J3666 power station: a 263.7 MW gas simple cycle turbine, owner blank, low. The two MISO adds rest only on MISO's open queue file, which verified, with the owner blank and a county seat point; they are kept as adds at low and their notes say so. Both were renamed from names built on the line ("Petersburg-Sullivan 345 kV"), which made the duplicate check match them to Petersburg Generating Station in Pike County.
21. Solar Prairie Energy Campus power station, Sullivan County: about 500 MW of gas in Copia Power's campus, announced. Its note no longer mentions the campus's other parts.
22. Portside Energy power station, Porter County: a 61 MW gas combined cycle block serving U.S. Steel Midwest, operating since 1997, EIA plant 55096.

## New units: 4

1. and 2. Fort Wayne Data Center power station units 2 and 3: 208 generators of 3,015 kW, 627.1 MW, from the application of September 21, 2026, and 20 Cub generators of 1,910 kW, 38.2 MW, from the draft permit. These answer the plant check's question on whether permits 50788 and 51022 add generators.
3. and 4. Rockport Plant units CC1 and CC2: two 760 MW combined cycle blocks of the 1,520 MW Rockport energy center, cause 46443, pre-construction (call 2).

## The calls

### 1. Gas turbines under 50 MW each are not adds

GOGPT's threshold is 50 MW per unit, or per engine or aeroderivative set summed. Frame turbines in simple cycle are counted one by one. GEM keeps very few separate gas turbines under 50 MW in the United States, and GEM's Anderson plant holds only its 86 MW turbine and not its two 41 MW turbines. So these were dropped:

- Richmond. The permit part's Richmond power station (two 38.7 MW turbines, final permit of August 27, 2025) and the federal part's Richmond Combustion Turbine power station (EIA plant 7335, two 41.4 MW turbines) are the same plant. Neither was kept. The permit's heat input of 431.2 MMBtu per hour for 38.7 MW is the heat rate of a frame turbine, not an aeroderivative set. The answer is in `ids_followup` 7335 as below threshold.
- Anderson ACT1 and ACT2, two 41.4 MW turbines from 1992: the two new units were dropped for the same reason.
- Primient Lafayette (EIA plant 64854): two Siemens SGT-700 turbines of 30.9 MW with heat recovery and no steam turbine. Dropped, below threshold.
- Ironside Energy CHP GEN7 and GEN8, gas steam turbines of 32 and 40 MW: the federal part's question was dropped for the same reason. GEM holds only GEN9 at 55 MW.
- Whiting Refinery (EIA plant 52130): the federal part called it out of scope as refinery fuel gas. GEM does track refinery power plants that burn gas, entering refinery gas as fossil gas: unknown, so the fuel alone does not rule it out. But its five steam turbines are 10 to 30 MW each, 83.8 MW in all, and they are separate boiler and turbine sets, not a combined cycle block. The answer is below threshold, with that reason.

### 2. Rockport

The commission records part staged CC1 and CC2. The federal part asked to raise Unit 3 from 690 MW to 1,520 MW, and the plant check asked whether Unit 3 should become two combined cycle units. One answer was made: the new units CC1 and CC2 at 760 MW each, and one question asking to set the 690 MW Unit 3 placeholder to cancelled with a Status Detail line saying the cause 46443 plant replaced the 2024 plan entry. That question folded into the plant check's capacity question on Unit 3. It also says to reject the plant check's separate change of Unit 3 to pre-construction if CC1 and CC2 are accepted. PJM C01-1156 now points to CC1.

### 3. Sullivan County

- Trotman Energy Center is MISO expedited request E0063 by Trotman Energy Center LLC, read in MISO's own list of these requests: two dual-fuel gas combustion turbines, 510 MW at most, on the Sullivan to Petersburg 345 kV line with AES Indiana as transmission owner. The merge verified that list with the link checker.
- The MISO part's two 470 MW simple cycle requests on the same line with the same transmission owner, J3331 (April 2024) and J4021 (May 2025), show no developer. The county tracker gives Trotman's Indiana business number as a registration of May 2025, the month J4021 was filed. They were folded into Trotman as one project, and the note says J3331 should become its own plant if a later document shows another developer.
- J4005, the 500 MW combined cycle with Hoosier Energy as transmission owner, and Copia Power's Solar Prairie gas plant of about 500 MW are the same size, but no document ties the two, so both stay as adds and each duplicate answer says so.
- Fluidstack Sullivan is a diesel backup fleet at a data center and stays its own plant. MISO's record says Trotman would serve a large load in Sullivan County, which may be this campus, but no document says so.

### 4. RWE C01-1707

Kept as an add at low, not a watch item. PJM's own fuel field says natural gas, and one queue entry is enough to add a project. The doubt rests only on RWE's other published Indiana work, which is solar. An `unverified` watch item is only for a lead whose source did not verify, and this one did.

### 5. Duplicates checked

- Raeden Pittsboro and RadiusDC Plainfield are different sites about 17 km apart, under different companies and documents.
- Cortex Sycamore Marshall County is not the Chesco Marshall County Plant, a 700 MW peaker of another developer.
- Project Maize unit 2 (230.3 MW) was in both the permit part and the Project Maize plant check. The plant check's unit was kept and the part's was dropped.
- Every add with a hit in the duplicate check has an answer under `dedup` in coverage.

### 6. Watch items

- Kept: Duke Energy Indiana Gibson second combined cycle option, `not_committed`. It names a site.
- Dropped and logged under `irp_plans` options instead: the AES Indiana High Data Center portfolio, the CenterPoint large load variants, the Indiana Michigan Power alternative combined cycles, the IMPA data center sensitivity and the Wabash Valley Bold Economic Growth plan. Each is generic alternative portfolio capacity with no site or project.
- Dropped: NIPSCO GenCo supply for Microsoft La Porte. The contract in cause 46504 names no plant, and the Kingsbury add is NiSource Generation Company's new gas plant in the same county. The Kingsbury note now says this and that no document links the two.
- Dropped: NSI-Holding, Posey County. `other_scope` means another state or country only. The application describes a steel complex whose power comes from boilers burning rotary hearth furnace off gas with coal or biomass, which is not a gas or oil fuel GOGPT tracks; that fuel is neither blast furnace gas nor coke oven gas. Its natural gas engines are emergency generators for water systems, about 2 MW each by the application's text. Nothing reaches the add rule. The coal and bioenergy trackers may want the steam plant.

### 7. Questions folded and dropped

Folded by setting the concern to the plant check's own:

- Hoosier Energy 2023 IRP power stations 1 to 4 and IMPA 2023 IRP power station 2, into each plant's status question.
- IMPA 2023 IRP power stations 3 and 4, into each plant's question on whether it still exists.
- The Indiana Michigan Power expedited plan placeholder: the plans part and the records part asked the same thing; one question was made and folded into the plant's question on how the placeholder relates to Rockport and Sycamore.
- Rockport (call 2), Rock Hill's start year and status, and Project Maize's engine rating.

Dropped because the plant check already asks the same question on a plant with several units, where the assembler cannot fold:

- Sycamore Riverside owner and capacity (records part): the plant check asks both.
- Edwardsport comment thread: the plant check's planned retirement question.
- Montpelier owner: the plant check's owner question.

Kept as their own cards:

- Sycamore Riverside status: one card, from the federal part. Construction started per Invenergy's November 30, 2026 announcement and PJM's queue; two independent publishers. It notes that the plant check reverified pre-construction.
- Rock Hill and PJM request AG2-072 of Bluegrass Power LLC.
- Anderson new turbine start year of 2029 from the commission order.
- Schahfer: whether the four 996.4 MW rows match the two 1,300 MW blocks in cause 46362, as a unit structure question. The battery mention was removed.
- Project Rainier: narrowed to the Phase 2 row's typed year, on that unit. The Phase 1 permit number is the plant check's own question.

### 8. Batteries

Battery and storage mentions were removed from Solar Prairie's note and source notes, from the Schahfer question and from the IMPA questions' quotes. The RWE note now says RWE's other published Indiana work is solar.

### 9. Entities

The entity lookup found existing entities for Microsoft Corp, Amazon Data Services, Copia Power Devco, Primary Energy Recycling Holdings, Indiana Michigan Power Co, Hoosier Energy Rural Electric Cooperative Inc, AES Indiana Co and Southern Indiana Gas and Electric Co, and those names are used. New entities, in `entities`: RadiusDC, Fluidstack Indiana OpCo LLC, Blue Power LLC (not Blue Power Partners), NiSource Generation Company LLC (parent NiSource), Raeden Acquisitions LLC, Cortex Sycamore LLC (also new in Ohio and Pennsylvania; one entity should serve all three), RWE Clean Energy Land LLC (parent RWE AG) and Trotman Energy Center LLC.

## Coverage

- `coverage.json` holds the 21 sources the parts searched (the two answers for Indiana Michigan Power merged into one) plus three the parts read without naming them: `idem-vfc-document` (the permit PDFs, with the addresses the verifier passed), `idem-permitted-sources` (the 68 unmatched sources the permit part went through) and `data-centers`. It also holds 84 queue answers (every one of the 83 the harvest listed, plus E0063), 4 federal generator file answers, 20 data center answers, 8 resource plans and a duplicate answer for every add.
- The `industrial-cogeneration` answer was reworded: the plants it names are under the unit threshold, not out of scope.

## Gate result after the merge

The merge's own records pass every hard gate. Advisory only: the Cortex Sycamore, RWE and Portside values rest on interconnection.fyi, Cleanview or GridInfo, lead sites, so they stay yellow. What still fails belongs to other steps:

- statewide-coverage: 15 sources on the Indiana list have no answer because no part searched them: IDEM CAATS, IDEM permit pages, EPA ECHO, commission weekly filings, commission retirement reports, the consumer counselor, EPA CAMPD, EIA-860, SEC EDGAR, Oil and Gas Watch, the possible updates sheet, the captive LNG sheet, INBiz, Indiana public notices and the economic development corporation. Several of these list entries still say Kentucky.
- irp-plans: commission case 45564, CenterPoint's two turbines of about 460 MW, is not in `scopes/us-in/irp_plans.json`.
- access-ledger: `scopes/us-in/access_ledger.json` is missing; run `access_ledger.py --scope us-in`.
- access: 13 plant check give-ups not yet retried; run `access_audit.py --retry`.
- orphans and headers: the Project Maize plant check's new unit 2 uses Number Of Engines and Capacity Per Engine Data Source keys, which are not export columns; both belong under Capacity Data Source.
- chase: nine plant check notes say a value was not chased.
- questions: four plant check questions run long, including the expedited plan placeholder question the merge folded into.
