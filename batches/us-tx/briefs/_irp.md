## Integrated resource plans for Texas (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### CPS Energy (Vision 2027 Generation Plan)

Plan files: https://www.cpsenergy.com/en/about-us/energizing-progress-together.html, https://www.cpsenergy.com/content/dam/corporate/en/Documents/CAC-Meetings/CIC_Generation_Plan_Refresh_Presentation_10625_ADA.pdf

Notes already on the tab, newest first:

- Released in January 2023 (Portolio 2 was the preferred portfolio, but I could not find the full document). Gas additions - 4,184 MW by 2030. Generation Plan Refresh Overview was published in October 2025. So far, gas additions were implemented through purchases. Added 2 peaking in untis for 2027 and 2030 as per the October 2025 update. Capacity estimate calculation: 4184 MW (total announced gas additions in 2023) - 1,710 MW (acquired from Talen Energy in 2024 https://newsroom.cpsenergy.com/cps-energy-acquires-gas-plants-in-corpus-christi-and-laredo-from-talen-energy-as-part-of-approved-generation-plan/ - 1,632 MW acquired from Proenergy in 2025 https://newsroom.cpsenergy.com/cps-energy-enters-agreement-with-proenergy-to-acquire-1632-megawatt-power-generation-portfolio-in-southeast-texas/) Split into two 421-MW units with commissioning in 2027 and 2030.

GEM plants in the state tied to this utility:

- Arthur Von Rosenberg power station (L100000401804): 1 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 1 units; no task of its own, compare it here
- Barney M Davis power station (L100000402152): 2 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 2 units; no task of its own, compare it here
- CPS Energy IRP 2023 power station 1 (L100001081904): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- CPS Energy IRP 2023 power station 2 (L100001081905): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- J. K. Spruce Station (L100000104200): 1 unit(s), announced; matched by operator, owner, parent; IRP box ticked on 0 of 1 units; its own brief carries an IRP task
- Laredo power station (L100000402153): 2 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 2 units; no task of its own, compare it here
- Leon Creek power station (L100000401805): 4 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 4 units; no task of its own, compare it here
- Nueces Bay power station (L100000402154): 1 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 1 units; no task of its own, compare it here
- O W Sommers power station (L100000401806): 2 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 2 units; no task of its own, compare it here
- Rio Nogales power project (L100000401807): 1 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 1 units; no task of its own, compare it here
- V H Braunig power station (L100000401808): 7 unit(s), operating, retired; matched by owner, parent; IRP box ticked on 0 of 7 units; no task of its own, compare it here

Units with the IRP box ticked that no utility row above matched:

- SWEPCO 2024 power station 7 (L100001063529), unit 1 IRP, announced, owners: Southwestern Electric Power Co [100%]
- SWEPCO 2024 power station 8 (L100001063530), unit 1 IRP, announced, owners: Southwestern Electric Power Co [100%]

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-tx

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## El Paso Electric Company: 2025 IRP (New Mexico), case 24-00260-UT
Answer key: `plan El Paso Electric Company`.
- Document 1: https://www.epelectric.com/el-paso-electric/uploads/2025/24-00260-UT-2025-09-02-EPE-Integrated-Resource-Plan-Report.pdf (read, 1234 pages; text saved at scopes/us-tx/work/irp/epe/1.txt)
- A newer plan may exist. Check: https://gridworks.org/initiatives/epe-irp/ mentions a 2026 plan
- Pages that name the preferred or recommended plan (document:page): 1:121
- 57 lines name gas or oil with a megawatt figure. The first ones:
  - 1:9: Table 48: New Mexico Nameplate Resource Additions - Least-Cost + REA vs CC with Carbon
  - 1:9: Table 50: New Mexico Accredited Resource Additions - Least-Cost + REA vs CC with Carbon
  - 1:9: Table 51: New Mexico Nameplate Resource Additions – Least-Cost + REA vs Low Natural Gas
  - 1:9: Table 52: New Mexico Nameplate Resource Additions - Least-Cost + REA vs High Natural Gas
  - 1:9: Table 53: New Mexico Accredited Resource Additions - Least-Cost + REA vs Low Natural Gas &
  - 1:9: Table 54: New Mexico Accredited Resource Additions - Least-Cost + REA vs High Natural Gas
  - 1:24: Combined Cycle with Up to 200 MW Up to 200 MW
  - 1:33: MPS - Unit El Paso, TX 83 Natural Gas Fuel Oil Mar-2015 Dec-2060
  - 1:33: MPS - Unit El Paso, TX 83 Natural Gas Fuel Oil Mar-2015 Dec-2060
  - 1:33: MPS - Unit El Paso, TX 83 Natural Gas Fuel Oil May-2016 Dec-2061
  - 1:33: MPS - Unit El Paso, TX 83 Natural Gas Fuel Oil Sep-2016 Dec-2061
  - 1:33: Rio Grande Sunland 40 Natural Gas N/A Jun-1957 Dec-2021
  - 1:33: Rio Grande Sunland 40 Natural Gas N/A Jun-1958 Dec-2022
  - 1:33: Rio Grande Sunland 124 Natural Gas N/A Jul-1972 Dec-2033
  - 1:33: Rio Grande Sunland 78 Natural Gas N/A May-2013 Dec-2058
  - 1:33: Newman - El Paso, TX 68 Natural Gas N/A May-1960 Dec-2022 [GEM: Newman power station L100000401902]
  - 1:33: Newman - El Paso, TX 52 Natural Gas N/A Jun-1963 Dec-2027 [GEM: Newman power station L100000401902]
  - 1:33: Newman - El Paso, TX 84 Natural Gas N/A Mar-1966 Dec-2031 [GEM: Newman power station L100000401902]
  - 1:33: Newman - El Paso, TX 191 Natural Gas N/A Jun-1975 Dec-2031 [GEM: Newman power station L100000401902]
  - 1:33: Newman - El Paso, TX 207 Natural Gas N/A May-2009 Dec-2061 [GEM: Newman power station L100000401902]
  - 1:33: Newman - El Paso, TX 207 Natural Gas N/A Dec-2023 Dec-2063 [GEM: Newman power station L100000401902]
  - 1:33: Copper - El Paso, TX 59 Natural Gas N/A Jul-1980 Dec-2030 [GEM: Copper power station L100000401900]
  - 1:40: Service, on file with the NMPRC. This facility utilized two 1.6 MW internal combustion engines
  - 1:66: interconnections providing added reliability and mitigating the potential for gas fuel supply
  - 1:106: • Natural-Gas Fired CTGs: While not considered as part of the New Mexico most cost-

## Southwestern Public Service Company: 2026 IRP (filed in New Mexico for its New Mexico and Texas customers), case 25-00076-UT
Answer key: `plan Southwestern Public Service Company`.
- Document 1: scopes/us-nm/work/psc/25-00076-UT/DOC-000532299-26_2026_INTEGRATED_RESOURCE_PLAN.txt (read, 2426 pages; text saved at scopes/us-tx/work/irp/sps/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:48, 1:136, 1:211, 1:215, 1:218, 1:226, 1:302, 1:303, 1:308, 1:347, 1:501, 1:641, 1:665, 1:695, 1:696, 1:697, 1:699, 1:709, 1:717, 1:726, 1:1548, 1:2080, 1:2081, 1:2090, 1:2091, 1:2151, 1:2153
- Named sites in gas lines that match no GEM plant (document:page): Blackhawk Station 2 (1:50)
- 428 lines name gas or oil with a megawatt figure. The first ones:
  - 1:8: 9.7 (b) Quay Replacement with Combustion Turbine .................................................... 208
  - 1:25: HC Gas-to-Hydrogen Conversion
  - 1:32: natural gas and market-energy prices, the model selects more thermal generation and fewer renewable
  - 1:32: approximately 14,039 MW. Under higher gas and market-energy prices, the model shifts toward
  - 1:49: Dispatchable Gas Self-build 232.5 Bailey County, Texas Dec 2029
  - 1:50: Blackhawk Station 224 1999 2040 Gas
  - 1:50: Hobbs Generating Station 604 2008 2033 Gas [GEM: Hobbs generating station L100000402045]
  - 1:52: QF resources, approximately 107.5 MW are from six wind facilities, and 40 MW are from two gas facilities
  - 1:91: Station has been converted from coal to natural gas, where a 24-inch transport line was commissioned
  - 1:91: in 2025 that provides all gas requirements to reach full load on all three units. This new pipeline has
  - 1:93: can operate at 132 MW while burning 132 gallons per minute (“GPM”) of fuel oil and a small amount of
  - 1:94: maximum dispatchable rate of 180 MW, 140 GPM of fuel oil with 69% oil and 31% gas flow. Jones 2 can [GEM: Jones power station L100000402298]
  - 1:94: operate at a maximum dispatchable rate of 190 MW with 170 GPM with 72.5% oil and 27.5% gas flow.
  - 1:94: Jones Station burned 628,925 gallons of fuel oil, Plant X4 burned 587,727 gallons of fuel oil, Plant X2 [GEM: Jones power station L100000402298]
  - 1:102: territory, continued expansion and electrification of the oil and gas industry in southeastern New
  - 1:115: to data centers, 1,169 MW to oil and gas, and 187 MW to other load types, with the largest other loads
  - 1:120: and gas activity and the contracted addition of large data center loads, rather than modeling growth as
  - 1:126: Combined Cycle 721 717 713 709 702 694 694 207 207 207
  - 1:126: Combustion Turbine 585 586 2,490 2,491 2,490 2,486 2,487 2,485 2,472 2,472
  - 1:126: Combined Cycle 207 207 207 0 0 0 0 0 0 0 0
  - 1:127: Combined Cycle 727 730 734 738 725 721 714 176 176 176
  - 1:127: Combustion Turbine 562 566 1,573 2,431 2,423 2,414 2,406 2,406 2,406 2,395
  - 1:128: Combined Cycle 176 176 176 0 0 0 0 0 0 0 0
  - 1:128: Combustion Turbine 2,395 2,395 2,395 2,395 2,395 2,234 2,234 2,185 2,185 2,185 2,185
  - 1:129: Combined Cycle 721 717 713 709 702 694 694 207 207 207

## Entergy Texas, Inc.: Strategic Resource Plan (filed with the Legend and Lone Star certificate application, no stand-alone IRP), case 56693
Answer key: `plan Entergy Texas, Inc.`.
- Document 1: https://interchange.puc.texas.gov/Documents/56693_2_1400290.PDF (read, 24 pages; text saved at scopes/us-tx/work/irp/eti/1.txt)
- Document 2: https://interchange.puc.texas.gov/Documents/56693_3_1400292.PDF (read, 35 pages; text saved at scopes/us-tx/work/irp/eti/2.txt)
- Document 3: https://interchange.puc.texas.gov/Documents/56693_434_1525194.PDF (read, 64 pages; text saved at scopes/us-tx/work/irp/eti/3.txt)
- Document 4: https://interchange.puc.texas.gov/Documents/56693_473_1538229.PDF (read, 27 pages; text saved at scopes/us-tx/work/irp/eti/4.txt)
- Document 5: https://interchange.puc.texas.gov/Documents/56693_484_1564460.PDF (read, 28 pages; text saved at scopes/us-tx/work/irp/eti/5.txt)
- Document 6: https://rfp.entergy.com/ENTRFP/SEND/2026eticcctrfp/Documents/Notice%20of%20Intent%20to%20Issue%20a%20Request%20for%20Proposals.pdf (read, 4 pages; text saved at scopes/us-tx/work/irp/eti/6.txt)
- Pages that name the preferred or recommended plan (document:page): 2:16
- 51 lines name gas or oil with a megawatt figure. The first ones:
  - 1:2: Power Station ("Legend"), a 754 megawatt ("MW") combined-cycle combustion turbine [GEM: Legend power station L100001023653]
  - 1:2: ("CCCT") resource, which will be enabled with carbon capture and storage ("CCS") and hydrogen
  - 1:2: ("Lone Star"V a 453 MW simple-cycle combustion turbine ("CT"), which will be enabled with
  - 1:6: Lone Star will be a nominally sized 453 MW simple-cycle CT generation resource located
  - 1:13: proceeding a proposed voluntary tariff for recovery of CCS-related costs from
  - 1:19: Station, a combined-cycle combustion turbine generating unit with a nameplate rating of 754 MW
  - 1:19: to be located in Jefferson County, Texas, and the Lone Star Power Station, a simple-cycle
  - 1:19: combustion turbine generating unit with a nameplate rating of 453 MW to be located in Liberty
  - 2:6: 14 Legend Power Station ("Legend"), a proposed 754 megawatt ("MW") combined-cycle [GEM: Legend power station L100001023653]
  - 2:13: 1 control of greenhouse gas emissions from new and certain existing fossil fuel-fired
  - 2:19: 9 requires new, baseload (combined-cycle) gas-fired combustion turbines to achieve specific
  - 2:19: 12 EPA' s final rule, this CCS-based emission limitation will apply to the proposed Legend [GEM: Legend power station L100001023653]
  - 2:19: 19 value to customers for decades to come. CCS would mitigate the risk of a new dispatchable
  - 2:20: 17 agreement (i.e., a contract) for CCS as a service from a third-party vendor that constructs,
  - 2:21: 21 A. Lone Star is a proposed 453 MW CT facility to be built in Liberty County, Texas in ETI' s
  - 2:29: 5 proceeding a proposed voluntary tariff for recovery of CCS-related costs from
  - 2:32: 5 Portfolio includes the Legend facility, a 754 MW CCCT enabled with CCS and hydrogen [GEM: Legend power station L100001023653]
  - 2:32: 7 It will also include Lone Star, 453 MW CT enabled with hydrogen co-firing optionality
  - 3:8: market prices . New combined cycle costs are quoted at $ 2 , 400 /kW compared to $ 1 , 900 /kW for
  - 3:8: Legend, and there is a tremendous backlog on obtaining new combustion turbines ("CTs") and [GEM: Legend power station L100001023653]
  - 3:8: If we wanted to build that same gas-fired combined cycle unit today it would cost $2,400 a kilowatt
  - 3:23: worldwide demand for the maj or equipment required to construct CCCT and CT proj ects, any
  - 3:24: inability to procure the required equipment to construct their natural-gas fired simple-cycle and
  - 3:28: SRI? modeling included CT capacity, and once selected, that CT capacity was called on to
  - 3:28: projected to operate at a lower capacity factor after the CT is added because they are less

## Southwestern Electric Power Company: 2024 Arkansas IRP report and 2026 midcycle report (no Texas plan), case 07-011-U
Answer key: `plan Southwestern Electric Power Company`.
- Document 1: https://apps.apsc.arkansas.gov/olsv2/viewdoc/pdfview.asp?document=07-011-U_75_1.pdf (NOT READ (status 200): read it by hand; text saved at scopes/us-tx/work/irp/swepco/1.txt)
- Document 2: https://apps.apsc.arkansas.gov/olsv2/viewdoc/pdfview.asp?document=07-011-U_75_2.pdf (read, 183 pages; text saved at scopes/us-tx/work/irp/swepco/2.txt)
- Document 3: https://apps.apsc.arkansas.gov/olsv2/viewdoc/pdfview.asp?document=07-011-U_81_1.pdf (read, 6 pages; text saved at scopes/us-tx/work/irp/swepco/3.txt)
- Document 4: https://www.swepco.com/lib/docs/community/projects/SWEPCO_AR_2024_IRP_Final_Draft_Report_2-14-2025.pdf (read, 183 pages; text saved at scopes/us-tx/work/irp/swepco/4.txt)
- A newer plan may exist. Check: https://www.swepco.com/lib/docs/community/projects/LA_IRP_Updated_Schedule_February_2026.pdf mentions a 2026 plan
- Pages that name the preferred or recommended plan (document:page): 2:4, 2:5, 2:6, 2:7, 2:8, 2:10, 2:11, 2:12, 2:13, 2:14, 2:16, 2:50, 2:56, 2:58, 2:61, 2:106, 2:108, 2:121, 2:122, 2:123, 2:124, 2:160, 2:162, 2:163, 2:165, 2:180, 2:181, 4:4, 4:5, 4:6
- 201 lines name gas or oil with a megawatt figure. The first ones:
  - 2:5: Figure 37: Capital Cost Assumptions for New Build CCS ....................................................................... 77
  - 2:7: Table 17: Operating and Heat Rate Assumptions for New Build CCS ................................................... 77
  - 2:8: gas-steam plants. In addition, SWEPCO’s IRP considers the impacts of the evolving Southwest Power [GEM: SWEPCO 2024 power station 7 L100001063529, SWEPCO 2024 power station 8 L100001063530]
  - 2:12: This plan includes two resources, the Hallsville gas combustion turbine project and the gas conversion [GEM: Hallsville Natural Gas Plant L100000104209]
  - 2:12: approvals. Hallsville is represented by the New CT shown as being added in time for it to be counted in [GEM: Hallsville Natural Gas Plant L100000104209]
  - 2:14: • Seek regulatory approval for the Hallsville CT and the Welsh Gas Conversion in all of [GEM: Hallsville Natural Gas Plant L100000104209, Welsh Power Plant L100000104218]
  - 2:14: • If the Hallsville CT is approved by regulators, evaluate adding a steam turbine to convert it to a [GEM: Hallsville Natural Gas Plant L100000104209]
  - 2:37: Harry D. Mattison 1 Gas (CT) 2007 70 AR 1/1/2053
  - 2:37: Harry D. Mattison 2 Gas (CT) 2007 71 AR 1/1/2053
  - 2:37: Harry D. Mattison 3 Gas (CT) 2007 71 AR 1/1/2053
  - 2:37: Harry D. Mattison 4 Gas (CT) 2007 71 AR 1/1/2053
  - 2:37: J Lamar Stall Gas (CC) 2010 511 LA 1/1/2051 [GEM: J Lamar Stall Unit power station L100000402293, Lamar power project L100000402063]
  - 2:42: existing coal and natural gas steam units, as well as new gas combustion turbine units. States will have
  - 2:42: Facilities utilizing this option must have the CCS system in service by January 1, 2032. The CCS option
  - 2:43: 100% natural gas conversion. Facilities utilizing this option must have the natural gas conversion in
  - 2:43: Regarding gas units, EPA finalized CO2 emissions standards for existing gas steam units and new gas
  - 2:43: For new gas combustion turbine units, EPA established three emission standards, depending on the
  - 2:63: future resources. Likewise, fixed costs for all new gas resources included an additional firm gas
  - 2:64: on a short-run variable cost basis, subject to any operational constraints. Three NGCC configurations in
  - 2:68: addition, AD units are more efficient in a simple cycle operation than NGCTs for capacity less than
  - 2:69: RICE units are modeled in PLEXOS® in 20MW units as a standard dispatch resource, assigned to run
  - 2:69: The RICE overnight capital cost assumptions are shown in Figure 32. The first operating year FOM,
  - 2:77: In PLEXOS®, CCS is modeled as new build options. CCS plants are treated as standard dispatch
  - 2:77: One new build CCS configuration is available for selection in PLEXOS®, as a 390MW H-class single
  - 2:77: shaft, combined-cycle natural gas turbine with 90% carbon capture. The assumption on overnight capital

## Austin Energy: Resource, Generation and Climate Protection Plan to 2035, case Austin City Council action of 2024-12-12
Answer key: `plan Austin Energy`.
- Document 1: https://austinenergy.com/-/media/Project/Websites/AustinEnergy/About/PDFs/Austin-Energy-Resource-Generation-and-Climate-Protection-Plan-2035.pdf?rev=e5b94823f2b44098af37946e8bd1dd21&sc_lang=en&hash=BE389C117D22951C25B67AA618ED3661 (read, 69 pages; text saved at scopes/us-tx/work/irp/austin-energy/1.txt)
- Document 2: https://austinenergy.com/-/media/Project/Websites/AustinEnergy/About/PDFs/Austin-Energy-Resource-Generation-and-Climate-Protection-Plan-2025--Appendix.pdf?rev=f383478051da463f955d4d56a93054e3&sc_lang=en&hash=7B8131F1D8C6BA08082F603EE1B6D99F (read, 213 pages; text saved at scopes/us-tx/work/irp/austin-energy/2.txt)
- 116 lines name gas or oil with a megawatt figure. The first ones:
  - 1:5: tracking avoided greenhouse gas for our energy efficiency programs. We will continue to
  - 1:6: 2035 Plan allows Austin Energy to consider adding natural gas generation, only as that relates to more
  - 1:24: Wind Solar Natural Gas Coal Nuclear Biomass Storage
  - 1:35: during extreme weather, coal, gas, nuclear, less renewables, build more power plants.
  - 1:52: Portfolio #2 by 2027. It retired existing local natural gas generation in 2034 and procured new wind and solar power purchase
  - 1:52: Portfolio #4 and a mix of DSM, as well as new and existing local natural gas generation.
  - 1:52: This portfolio studied a future with local peaker units that can run on carbon-free fuel alternatives. It also increased new
  - 1:52: This portfolio was similar to #9 except it kept existing local natural gas generation running through 2035 instead of adding
  - 1:52: This portfolio studied a future where FPP continues running through 2028 and is then replaced with local natural gas
  - 1:53: This portfolio maxed out DSM projections and then added in just enough local storage and natural gas peaker units to reach
  - 1:53: This matched #12 except it kept local natural gas generation through 2035. The levels for both DSM and local storage were
  - 1:54: keep existing local natural gas generation and when those new resources are brought on at a pace
  - 1:56: forward by three years. In 2027, we will shift to tracking avoided greenhouse gas for our energy efficiency
  - 1:57: Beneficial electrification replaces fossil fuel use with electricity to reduce greenhouse gas emissions
  - 1:58: two older, gas-powered steam generators at Decker. Decker Steam Unit 1 (300 MW) retired in September
  - 1:59: New peaker units will significantly reduce load zone price separation risk and provide voltage support
  - 1:62: as gas heating, cooking, and/or transportation, the utility should propose moving to goals that seek to
  - 2:14: transmission, solar and batteries, the plan proposes adding limited natural gas peaker units to
  - 2:19: less control over when they produce power or each. It is useful to think of a peaker plant like
  - 2:45: Today, AE has a total adjusted generation capacity15 of 2,560 MW, with coal, natural gas, and
  - 2:54: did not include the possibility that gas stovetops would be regularly replaced by electric
  - 2:61: natural gas with electricity or adding CCUS technologies provides distinct environmental
  - 2:96: When I’ve seen presentations at City Council, I’ve heard we need a new gas plant or to
  - 2:135: 2 2030 Current Plan 100% Carbon-Free by 2035, 65% Renewables by 2027, existing DSM commitments, REACH on gas
  - 2:135: 3 Local Gen/Storage + Margin 575 MW new local peakers and combined cycle starting 2027, 275 MW local storage, 100% DNV projections*, replace PPAs,

## CPS Energy: Generation Plan Refresh (update of the January 2023 Vision 2027 Generation Plan), case CPS Energy Board of Trustees vote of 2026-06-22
Answer key: `plan CPS Energy`.
- Document 1: https://www.cpsenergy.com/content/dam/corporate/en/Documents/Trustees/2026.06.22_Revised_JuneBoardBook_(APPROVEDPOSTINGVERSION)_V2.pdf (read, 91 pages; text saved at scopes/us-tx/work/irp/cps/1.txt)
- Document 2: https://www.cpsenergy.com/content/dam/corporate/en/Documents/CAC-Meetings/CIC_051326_GenPlanPresentation.pdf (read, 33 pages; text saved at scopes/us-tx/work/irp/cps/2.txt)
- Document 3: https://www.cpsenergy.com/content/dam/corporate/en/Documents/CAC-Meetings/CIC_Generation_Plan_Refresh_Presentation_10625_ADA.pdf (read, 16 pages; text saved at scopes/us-tx/work/irp/cps/3.txt)
- Document 4: https://www.cpsenergy.com/content/dam/corporate/en/Documents/CAC-Meetings/CIC_GenerationPlanUpdate_3626_ADA.pdf (read, 21 pages; text saved at scopes/us-tx/work/irp/cps/4.txt)
- Document 5: https://www.cpsenergy.com/content/dam/corporate/en/Documents/Trustees/Resolution-Approving-Generation-Planning-Portfolio.pdf (NOT READ (status 200): read it by hand; text saved at scopes/us-tx/work/irp/cps/5.txt)
- Pages that name the preferred or recommended plan (document:page): 1:35, 2:6, 2:11, 2:14
- 14 lines name gas or oil with a megawatt figure. The first ones:
  - 1:4: Gas revenue 24,572,699.80
  - 1:4: City Payment reduction per gas customer billing adjustment MOU (12,500.00)
  - 1:6: Gas revenue 21,965,806.79
  - 1:6: City Payment reduction per gas customer billing adjustment MOU (12,500.00)
  - 1:9: Gas revenue 27,946,673.23
  - 1:10: City Payment reduction per gas customer billing adjustment MOU (12,500.00)
  - 1:21: Mansfield Oil Company 77 $10,000,000 3080168 Incumbent supplier for
  - 1:51: Spruce to Pawnee and build activities for Releases 1 Spruce 2 Natural Gas Conduct an updated cost of
  - 1:63: Gas 85.7 113.1 27.4
  - 1:63: Electric fuel, distribution gas and regulatory 510.1 383.9 (126.2)
  - 1:78: Primarily Natural Gas $226 $$$ 526 612
  - 2:19: Primarily Natural Gas $226 $$$ 526 612
  - 3:3: CPS Energy’s community Rate Advisory Committee presenting to Board of Trustees • Addition of Solar, Wind, Storage, and Gas
  - 3:9: Natural Gas 3,921 MW 83%

## Electric Reliability Council of Texas (system planner): 2025 Regional Transmission Plan, Report on Existing and Potential Electric System Constraints and Needs; 2025 Long-Term Load Forecast; December 2025 Capacity, Demand and Reserves report, case PUCT project 58777 (load forecast)
Answer key: `plan Electric Reliability Council of Texas (system planner)`.
- Document 1: https://www.ercot.com/files/docs/2025/12/23/2025-Report-on-Existing-and-Potential-Electric-System-Constraints-and-Needs.pdf (read, 23 pages; text saved at scopes/us-tx/work/irp/ercot/1.txt)
- Document 2: https://www.ercot.com/files/docs/2026/01/16/2025_RTP_Final_Update_January_2026_RPG.pdf (read, 14 pages; text saved at scopes/us-tx/work/irp/ercot/2.txt)
- Document 3: https://www.ercot.com/files/docs/2025/01/27/2024-regional-transmission-plan-rtp-345-kv-plan-and-texas-765-kv-strategic-transmission-expans.pdf (read, 41 pages; text saved at scopes/us-tx/work/irp/ercot/3.txt)
- Document 4: https://www.ercot.com/files/docs/2025/12/19/CapacityDemandandReservesReport_December2025.pdf (read, 89 pages; text saved at scopes/us-tx/work/irp/ercot/4.txt)
- Document 5: https://www.ercot.com/files/docs/2025/04/08/ERCOT-2025-Long-Term-Load-Forecast-Report.pdf (read, 21 pages; text saved at scopes/us-tx/work/irp/ercot/5.txt)
- Document 6: https://www.ercot.com/files/docs/2026/08/14/10.-2026-LTSA-Current-Trends_Gen-Siting-RPG-August-2026.pdf (read, 8 pages; text saved at scopes/us-tx/work/irp/ercot/6.txt)
- The next plan was due 2026-12. Look for it before using this one.
- 1782 lines name gas or oil with a megawatt figure. The first ones:
  - 1:10: • Over 7,300 MW of coal and natural gas generation has retired since 2018. ERCOT anticipates 8.8 GW of new
  - 1:10: gas-fired generation by the end of 2029, driven by incentives from the Texas Energy Fund. Supply chain
  - 4:5: Thermal (Natural Gas and Diesel) 1,119 1,335 2,009 3,309 3,309
  - 4:11: COLETO CREEK COLETO_COLETOG1 ST GAS OPER-UNFC CONV GOLIAD SOUTH 7/1/2027 655.0 - 655.0 655.0 655.0 655.0 [GEM: Coleto Creek power station L100000104195]
  - 4:11: J K SPRUCE U2 CALAVERS_JKS2 ST GAS OPER-UNFC CONV BEXAR SOUTH 6/1/2028 922.0 - - 785.0 785.0 785.0 [GEM: J. K. Spruce Station L100000104200]
  - 4:11: ARTHUR VON ROSENBERG 1 CTG 1 BRAUNIG_AVR1_CT1 CC GAS OPER CONV BEXAR SOUTH 6/2/2000 189.0 178.2 178.2 178.2 178.2 178.2 [GEM: Arthur Von Rosenberg power station L100000401804]
  - 4:11: ARTHUR VON ROSENBERG 1 CTG 2 BRAUNIG_AVR1_CT2 CC GAS OPER CONV BEXAR SOUTH 6/2/2000 189.0 178.2 178.2 178.2 178.2 178.2 [GEM: Arthur Von Rosenberg power station L100000401804]
  - 4:11: ARTHUR VON ROSENBERG 1 STG BRAUNIG_AVR1_ST CC GAS OPER CONV BEXAR SOUTH 6/2/2000 222.0 197.5 197.5 197.5 197.5 197.5 [GEM: Arthur Von Rosenberg power station L100000401804]
  - 4:11: ATKINS CTG 7 ATKINS_ATKINSG7 GT GAS OPER CONV BRAZOS NORTH 1/1/1973 21.0 18.0 18.0 18.0 18.0 18.0
  - 4:11: BARNEY M DAVIS CTG 3 B_DAVIS_B_DAVIG3 CC GAS OPER CONV NUECES COASTAL 3/26/2010 189.6 157.0 157.0 157.0 157.0 157.0 [GEM: Barney M Davis power station L100000402152]
  - 4:11: BARNEY M DAVIS CTG 4 B_DAVIS_B_DAVIG4 CC GAS OPER CONV NUECES COASTAL 3/26/2010 189.6 157.0 157.0 157.0 157.0 157.0 [GEM: Barney M Davis power station L100000402152]
  - 4:11: BARNEY M DAVIS STG 1 B_DAVIS_B_DAVIG1 ST GAS OPER CONV NUECES COASTAL 4/15/1974 352.8 292.0 292.0 292.0 292.0 292.0 [GEM: Barney M Davis power station L100000402152]
  - 4:11: BARNEY M DAVIS STG 2 B_DAVIS_B_DAVIG2 CC GAS OPER CONV NUECES COASTAL 3/1/1976 351.0 319.0 319.0 319.0 319.0 319.0 [GEM: Barney M Davis power station L100000402152]
  - 4:11: BASTROP ENERGY CENTER CTG 1 BASTEN_GTG1100 CC GAS OPER CONV BASTROP SOUTH 3/13/2002 188.0 171.0 171.0 171.0 171.0 171.0 [GEM: Bastrop County Power Plant L100001045975, Bastrop energy center L100000401742]
  - 4:11: BASTROP ENERGY CENTER CTG 2 BASTEN_GTG2100 CC GAS OPER CONV BASTROP SOUTH 3/13/2002 188.0 171.0 171.0 171.0 171.0 171.0 [GEM: Bastrop County Power Plant L100001045975, Bastrop energy center L100000401742]
  - 4:11: BASTROP ENERGY CENTER STG BASTEN_ST0100 CC GAS OPER CONV BASTROP SOUTH 3/13/2002 242.0 233.0 233.0 233.0 233.0 233.0 [GEM: Bastrop County Power Plant L100001045975, Bastrop energy center L100000401742]
  - 4:11: BEACHWOOD POWER STATION U1 BCH_UNIT1 GT GAS OPER CONV BRAZORIA COASTAL 11/9/2022 60.5 44.6 44.6 44.6 44.6 44.6
  - 4:11: BEACHWOOD POWER STATION U2 BCH_UNIT2 GT GAS OPER CONV BRAZORIA COASTAL 11/9/2022 60.5 44.6 44.6 44.6 44.6 44.6
  - 4:11: BEACHWOOD POWER STATION U3 BCH_UNIT3 GT GAS OPER CONV BRAZORIA COASTAL 11/9/2022 60.5 44.6 44.6 44.6 44.6 44.6
  - 4:11: BEACHWOOD POWER STATION U4 BCH_UNIT4 GT GAS OPER CONV BRAZORIA COASTAL 11/9/2022 60.5 44.6 44.6 44.6 44.6 44.6
  - 4:11: BEACHWOOD POWER STATION U5 BCH_UNIT5 GT GAS OPER CONV BRAZORIA COASTAL 11/9/2022 60.5 44.6 44.6 44.6 44.6 44.6
  - 4:11: BEACHWOOD POWER STATION U6 BCH_UNIT6 GT GAS OPER CONV BRAZORIA COASTAL 11/9/2022 60.5 44.6 44.6 44.6 44.6 44.6
  - 4:11: BEACHWOOD POWER STATION U7 BCH_UNIT7 GT GAS OPER CONV BRAZORIA COASTAL 12/13/2024 60.5 44.5 44.5 44.5 44.5 44.5
  - 4:11: BEACHWOOD POWER STATION U8 BCH_UNIT8 GT GAS OPER CONV BRAZORIA COASTAL 12/13/2024 60.5 44.5 44.5 44.5 44.5 44.5
  - 4:11: BOSQUE ENERGY CENTER CTG 1 BOSQUESW_BSQSU_1 CC GAS OPER CONV BOSQUE NORTH 6/1/2000 188.7 143.0 143.0 143.0 143.0 143.0 [GEM: Bosque County Peaking power station L100000401760]

## Southwest Power Pool (system planner): 2025 Integrated Transmission Plan, case SPP Board of Directors approval of 2025-11-05
Answer key: `plan Southwest Power Pool (system planner)`.
- Document 1: https://www.spp.org/media/2429/2025-itp-report-v10.pdf (read, 278 pages; text saved at scopes/us-tx/work/irp/spp/1.txt)
- Document 2: https://www.spp.org/documents/75194/2025%20itp%20fact%20sheet%20final.pdf (read, 3 pages; text saved at scopes/us-tx/work/irp/spp/2.txt)
- The next plan was due 2026-11. Look for it before using this one.
- Pages that name the preferred or recommended plan (document:page): 1:25, 1:165, 1:189, 1:219, 1:220, 1:221, 1:223, 1:233, 1:241, 1:250
- 8 lines name gas or oil with a megawatt figure. The first ones:
  - 1:44: of solar generation, 240 MW of Combustion Turbine (CT), 128 MW of battery storage, and 10
  - 1:44: MW of Internal Combustion (IC) gas, was added to the MEMs.
  - 1:74: Combined Cycle 58.80% 39.27% 39.61%
  - 1:74: CT Gas 14.10% 9.93% 11.86%
  - 1:74: ST Gas 17.10% 6.56% 7.65%
  - 1:75: Combined Cycle $29.96 $38.82
  - 1:75: CT (Combined Turbine) Gas $42.60 $53.59
  - 1:75: ST Gas $36.06 $53.84

## Corrections for the US IRPs tab

- CPS Energy: next plan due unknown; CPS Energy has no stand-alone integrated resource plan document. The board approved the Generation Plan Refresh on 2026-06-22 (agenda item XII; the June board book is 90 pages and carries the agenda and the minutes of the item). The detail is in the community advisory committee decks: October 2025 overview, March 2026 update and May 13, 2026 recommendation (the second to fourth addresses). The fifth address is the January 2023 board resolution that approved the earlier portfolio (about 4,184 MW of gas by 2030, mostly built by buying plants in 2024 and 2025). The full refresh plan text and the January 2023 preferred portfolio report were not found as separate documents; the sheet note from the research team says the same. The newsroom story of the June vote is at https://newsroom.cpsenergy.com/board-approves-generation-plan-cps-energy-prepared-for-summer/..

