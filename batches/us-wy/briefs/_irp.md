## Integrated resource plans for Wyoming (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### Pacificorp (2025 Integrated Resource Plan)

Plan files: https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP-UPDATE-DRAFT_2026-01-30.pdf

Notes already on the tab, newest first:

- Wyoming planning is largely driven by PacifiCorp IRP (multi-state)

GEM plants in the state tied to this utility:

- Dave Johnston Power Plant (L100000104281): 3 unit(s), announced; matched by owner; IRP box ticked on 0 of 3 units; its own brief carries an IRP task
- Jim Bridger Steam Plant (L100000104283): 4 unit(s), operating, shelved; matched by owner; IRP box ticked on 0 of 4 units; its own brief carries an IRP task
- Naughton Power Plant (L100000104285): 3 unit(s), operating, pre-construction; matched by owner; IRP box ticked on 0 of 3 units; its own brief carries an IRP task

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-wy

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## PacifiCorp (Rocky Mountain Power): 2025 IRP and the 2025 IRP Update, case Wyoming Public Service Commission docket for the Rocky Mountain Power 2025 IRP (number to confirm on psc.wyo.gov hot topics)
Answer key: `plan PacifiCorp (Rocky Mountain Power)`.
- Document 1: https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Vol_1.pdf (read, 335 pages; text saved at scopes/us-wy/work/irp/pace/1.txt)
- Document 2: https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Vol_2.pdf (read, 553 pages; text saved at scopes/us-wy/work/irp/pace/2.txt)
- Document 3: https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP-UPDATE-DRAFT_2026-01-30.pdf (read, 181 pages; text saved at scopes/us-wy/work/irp/pace/3.txt)
- Document 4: https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Update.pdf (read, 273 pages; text saved at scopes/us-wy/work/irp/pace/4.txt)
- Pages that name the preferred or recommended plan (document:page): 1:3, 1:7, 1:8, 1:10, 1:11, 1:13, 1:14, 1:15, 1:18, 1:20, 1:21, 1:22, 1:23, 1:24, 1:26, 1:27, 1:29, 1:31, 1:32, 1:33, 1:35, 1:36, 1:37, 1:94, 1:95, 1:100, 1:101, 1:115, 1:120, 1:130
- 610 lines name gas or oil with a megawatt figure. The first ones:
  - 1:3: COAL AND GAS EXITS, RETIREMENTS, AND GAS CONVERSIONS ............................................................................... 9
  - 1:8: COAL AND GAS RETIREMENTS/GAS CONVERSIONS ............................................................................................... 233
  - 1:12: TABLE 9.31 – COAL TO GAS CONVERSION SELECTIONS ............................................................................................. 257
  - 1:13: FIGURE 3.9 – ANNUAL 2022-2023 CHANGE IN US NATURAL GAS PRODUCTION BY REGION (BCF/D) .......................... 35
  - 1:13: FIGURE 3.10 – LOWER 48 WEEKLY WORKING GAS IN UNDERGROUND STORAGE (BCF/D) .......................................... 36
  - 1:18: • Continue the process of coal-to-gas conversion of Naughton Units 1 and 2 in Kemmerer, [GEM: Naughton Power Plant L100000104285]
  - 1:18: • Initiate the process of coal-to-gas conversion of Dave Johnston Units 1 and 2 in Glenrock, [GEM: Dave Johnston Power Plant L100000104281]
  - 1:20: units to convert to gas or to retrofit for carbon capture sequestration, and other planning
  - 1:24: The 2025 IRP preferred portfolio includes 41 MW of renewable peaking by the end of the planning horizon.
  - 1:25: Coal and Gas Exits, Retirements, and Gas Conversions
  - 1:25: available, an option to convert to natural gas was modeled, and is required for continued operations
  - 1:25: converts 562 MW of coal fueled generation to natural gas fueled, exits PacifiCorp’s share in 386
  - 1:26: MW of Naughton gas conversion by the end of the study horizon. Jim Bridger Units 3 and 4 [GEM: Jim Bridger Steam Plant L100000104283, Naughton Power Plant L100000104285]
  - 1:26: conversions, the preferred portfolio continues to operate all existing natural gas units through the
  - 1:29: PacifiCorp will continue the process of converting Naughton Units 1 and 2 to natural gas as initiated in Q2 2023, including [GEM: Naughton Power Plant L100000104285]
  - 1:30: 1j PacifiCorp will initiate the process of converting Dave Johnston Units 1 and 2 to natural gas, including obtaining all required [GEM: Dave Johnston Power Plant L100000104281]
  - 1:39: existing coal-fired and new gas-fired plants, Mercury and Air Toxics Standards (MATS)
  - 1:41: California, the Elkhorn Battery project became fully operational for Pacific Gas & Electric
  - 1:45: gas and coal share is expected to decrease slightly, with non-hydro renewables expected to replace
  - 1:48: that coal-fired baseload units achieve 90% carbon capture and storage (CCS) by 2032. It also
  - 1:48: provides an option for plants scheduled for retirement by 2039 to co-fire up to 40% natural gas as
  - 1:53: In the Permian Basin of western Texas and southeastern New Mexico, natural gas production,
  - 1:53: As we consider the 2025 to 2030 timeframe, our fundamental forecast for natural gas spot prices
  - 1:54: In summary, the natural gas market is poised for significant growth through the 2025–2030
  - 1:58: greenhouse gas emissions from new and reconstructed natural gas-fueled combustion turbines

## Idaho Power: 2025 IRP, case IPC-E-25-23
Answer key: `plan Idaho Power`.
- Document 1: https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Final.pdf (read, 159 pages; text saved at scopes/us-wy/work/irp/ipc/1.txt)
- Document 2: https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Appendix%20C.pdf (read, 133 pages; text saved at scopes/us-wy/work/irp/ipc/2.txt)
- Pages that name the preferred or recommended plan (document:page): 1:3, 1:8, 1:9, 1:10, 1:11, 1:17, 1:18, 1:19, 1:20, 1:21, 1:22, 1:25, 1:38, 1:39, 1:67, 1:98, 1:116, 1:117, 1:120, 1:122, 1:123, 1:126, 1:127, 1:128, 1:130, 1:133, 1:134, 1:135, 1:137, 1:138
- 146 lines name gas or oil with a megawatt figure. The first ones:
  - 1:15: 611 MW of converted coal to gas, 550 MW of new gas, 344 MW of energy efficiency,
  - 1:16: select an exit from or a conversion to natural gas for existing coal generation units, as well as
  - 1:16: • Natural gas pipeline reservation and new natural gas pipeline infrastructure costs
  - 1:18: hour storage), 700 MW of wind, 550 MW of natural gas, 344 MW of incremental energy
  - 1:18: Portfolio includes conversions of multiple coal-fired generation units to natural gas and adds a
  - 1:18: net total of 611 MW of natural gas via coal conversions through 2045. In total, the Preferred
  - 1:20: • Conversion of Valmy units 1 and 2 from coal to natural gas by summer 2026 (conversions
  - 1:21: Summer 2026 Convert Valmy units 1 and 2 from coal to natural gas No
  - 1:21: plant through 2042 and then retire. Idaho Power has identified a gas conversion of Bridger units
  - 1:21: the natural gas conversion is the cost-effective choice for Idaho Power. Should the 111(d) rule be
  - 1:21: reverted, additional analysis will be required between a natural gas conversion and a Powder
  - 1:22: of firm, flexible resources like new natural gas, the buildout of interregional transmission like
  - 1:30: (PTC) for new clean electricity generation with zero or negative greenhouse gas (GHG)
  - 1:30: retirement date of coal units and the capacity factor of existing and new natural gas units.
  - 1:39: downward as Idaho Power converts coal generation facilities to natural gas and adds clean
  - 1:51: PacifiCorp and Idaho Power converted units 1 and 2 from coal to natural gas. Units 3 and 4
  - 1:51: natural gas instead of coal. After conversion, both companies will be participating in and
  - 1:52: natural gas simple-cycle combustion turbine (SCCT) located in Mountain Home, Idaho.
  - 1:52: operates one 176 MW 20 SCCT and two 39 MW 21 SCCTs at the facility. The two smaller turbines
  - 1:52: gas combined-cycle combustion turbine (CCCT). The plant also has duct burners that provide an
  - 1:52: Idaho Power owns and operates two diesel generation units in Salmon, Idaho. The Salmon units
  - 1:54: projects, cogeneration projects, wind projects, solar projects, anaerobic digesters, landfill gas,
  - 1:62: natural gas pipelines. All new natural gas resources are assumed to be hydrogen convertible.
  - 1:63: Coal Conversion to Natural Gas
  - 1:63: The most common method to convert an existing coal power plant to natural gas is to convert

## Black Hills Energy (Cheyenne Light, Fuel and Power, and Black Hills Power): 2023 IRP (filed April 2023, amended May 31, 2023, final plan approved September 19, 2024), with the South Dakota ten-year facility plans that restate the Black Hills Power plan, case Wyoming Public Service Commission dockets 20003 (Cheyenne Light) and 30026 (Black Hills Power), numbers not confirmed
Answer key: `plan Black Hills Energy (Cheyenne Light, Fuel and Power, and Black Hills Power)`.
- Document 1: https://puc.sd.gov/commission/commissionaction/10yearplan/BHE2026.pdf (read, 16 pages; text saved at scopes/us-wy/work/irp/bhe/1.txt)
- Document 2: https://puc.sd.gov/commission/commissionaction/10yearplan/BHE2024.pdf (read, 16 pages; text saved at scopes/us-wy/work/irp/bhe/2.txt)
- 21 lines name gas or oil with a megawatt figure. The first ones:
  - 1:4: Combustion 25 MW 20 MW Diesel Fuel Oil
  - 1:4: Turbine 4 each each Natural Gas
  - 1:4: Internal Combustion 2 MW 2 MW Diesel
  - 1:4: Diesels 5 each each Fuel Oil
  - 1:5: combustion turbines used a total of 1,722 gallons in 2024 and 15,012 gallons in 2025.
  - 1:5: The Internal combustion diesels consumed a total of 4,535 gallons in 2024 and 5,699
  - 1:5: diesels, are planned to be retired in 2027. These units have been in service for 50 to 60
  - 1:5: Combustion Turbine 1 40 MW 38 MW Natural Gas
  - 1:5: Combustion Turbine 115,379 144,457
  - 1:6: Border Station. The combustion turbines consumed 1,180,444 MCF in 2024 and
  - 1:6: 2. The Lange II facility will consist of six 16.6 MW dual-fuel (natural gas and diesel)
  - 1:6: reciprocating internal combustion engine (“RICE”) generating units. The
  - 1:6: 7. A metal prefabricated building will be constructed to house the RICE engines as
  - 2:4: Combustion 25 MW 20 MW Diesel Fuel Oil
  - 2:4: Turbine 4 each each Natural Gas
  - 2:4: Internal Combustion 2 MW 2 MW Diesel
  - 2:4: Diesels 5 each each Fuel Oil
  - 2:5: combustion turbines used a total of 128,315 gallons in 2022 and 2,879 gallons in 2023.
  - 2:5: The Internal combustion diesels consumed a total of 6,576 gallons in 2022 and 2,695
  - 2:5: Combustion Turbine 27,683 38,170
  - 2:5: Border Station. The combustion turbines consumed 289,646 MCF in 2022 and 415,076

## City of Gillette electric utility: 2025 Integrated Resource Plan, draft (a Western Area Power Administration customer plan), case none (a customer plan filed with the Western Area Power Administration, not the commission)
Answer key: `plan City of Gillette electric utility`.
- Document 1: https://www.gillettewy.gov/files/assets/public/v/1/utilities/electrical-services/documents/2025-integrated-resource-plan-irp-draft.pdf (read, 25 pages; text saved at scopes/us-wy/work/irp/gil/1.txt)
- 2 lines name gas or oil with a megawatt figure. The first ones:
  - 1:9: In 2014 the City acquired a 40 MW simple-cycle gas-fired combustion turbine for
  - 1:9: meeting its peaking requirements. The unit, referred to as CT2, entered

## Basin Electric Power Cooperative: Integrated resource plan and ten-year plan (filed in North Dakota and South Dakota, and with the Western Area Power Administration), case North Dakota case 25-0086 (to confirm that it is the Basin plan)
Answer key: `plan Basin Electric Power Cooperative`.
- Document 1: https://www.psc.nd.gov/webdocs/case/25-0086/001-020.pdf (read, 345 pages; text saved at scopes/us-wy/work/irp/bepc/1.txt)
- Document 2: https://www.psc.nd.gov/webdocs/case/26-0210/001-010.pdf (read, 19 pages; text saved at scopes/us-wy/work/irp/bepc/2.txt)
- Pages that name the preferred or recommended plan (document:page): 1:75
- 127 lines name gas or oil with a megawatt figure. The first ones:
  - 1:13: In addition to the power generation and emissions control equipment, an electrical substation, natural gas
  - 1:13: the Project. WBI Energy Transmission Inc. (WBI Energy) will construct a new natural gas pipeline to supply the new
  - 1:13: The gas pipeline and new high-voltage electrical transmission lines will be addressed in separate applications.
  - 1:16: combustion turbine generators (CTGs), two HRSGs, and two STGs. The Project is an approximately 1,490 MW
  - 1:16: combined-cycle power plant that is a highly efficient electric generation facility.
  - 1:16: conversion efficiencies and low emissions. Additionally, natural gas can be fired in the HRSG to produce additional
  - 1:18: The plant will receive natural gas via a new pipeline to be installed and permitted separately by WBI. The facility
  - 1:20: Local Roads 0 250 500 1,000 Combined Cycle Plant
  - 1:21: Sections 0 250 500 1,000 Combined Cycle Plant
  - 1:28: converted to electric power by a coupled generator, and to also use the hot exhaust gases from the gas turbine to
  - 1:28: results in high conversion efficiencies and low emissions. Additionally, natural gas can be fired in the HRSG to
  - 1:28: The internal combustion, reciprocating engine operates on a four-stroke cycle for the conversion of pressure into
  - 1:30: converted to burn natural gas with few modifications. However, each boiler is unique and may present different
  - 1:30: the boiler type and the specific burner, the existing boilers maybe convertible using gas guns or new burners. A
  - 1:30: pipeline, this can be a costly addition. The gas will be brought onsite into the gas yard where it will be metered and
  - 1:31: proceeded with the construction of a single 2x1 combined cycle facility, which more optimally met Basin Electric’s
  - 1:33: currently siting up to a 1,400 MW natural gas generation facility in northwestern North Dakota in response to
  - 1:50: construction, which may serve as additional backup power during operation. The natural gas supply will be
  - 1:51: construction cranes, CCGT stacks, HRSG buildings, and the communications tower, as applicable. No adverse
  - 1:51: Construction of the Project would not negatively impact the existing electrical or gas service in the area. No
  - 1:51: mitigation for electrical and gas services is proposed in this application.
  - 1:54: materials such as diesel fuel, gasoline, and lubricating oils during construction and fuel, and anhydrous ammonia
  - 1:54: used oil generated at the proposed Project site and any other potentially hazardous materials would be collected
  - 1:57: Combined-cycle turbines are a “listed source” per federal PSD regulations (40 CFR Part 52.21). Therefore, the
  - 1:57: State-of-the-art pollution control equipment has been proposed as BACT for the combined-cycle combustion

## Tri-State Generation and Transmission Association: 2023 Electric Resource Plan, with the Phase II implementation report of April 10, 2025, case Colorado Public Utilities Commission proceeding 23A-0585E
Answer key: `plan Tri-State Generation and Transmission Association`.
- Document 1: https://www.powermag.com/wp-content/uploads/2023/12/tri-state-2023-erp-hearing-exhibit-101-lkt-1-erp-report.pdf (read, 88 pages; text saved at scopes/us-wy/work/irp/tsg/1.txt)
- Document 2: https://tristate.coop/tri-state-files-ERP-implementation-plan (read, 1 pages; text saved at scopes/us-wy/work/irp/tsg/2.txt)
- Pages that name the preferred or recommended plan (document:page): 1:6, 1:7, 1:10, 1:13, 1:16, 1:83, 2:1
- Named sites in gas lines that match no GEM plant (document:page): J.M. Shafer Station (2:1)
- 34 lines name gas or oil with a megawatt figure. The first ones:
  - 1:6: • 290 MW of combined-cycle natural gas in 2028 (with carbon capture and sequestration in 2031);
  - 1:20: 2028 NGCC with CCS54 West Colorado 290 1 290
  - 1:20: NGCC installed in 2028 and CCS conversion startup anticipated in 2031.
  - 1:22: GG-300-1x1-7FA05-CCS-wco 0% 0% 0% 0% 28% 28% 19% 49%
  - 1:28: 2028 290 Gas $1.50 $4.20
  - 1:31: NGCC installed in 2028 and CCS conversion startup anticipated 2031.
  - 1:33: GG-300-1x1-7FA05-CCS-wco 0% 0% 0% 0% 27% 25% 19% 49%
  - 1:39: 2028 290 Gas $1.50 $4.20
  - 1:43: NGCC installed in 2028 and CCS conversion startup anticipated in 2031.
  - 1:46: GG-300-1x1-7FA05-CCS-wco 0% 0% 0% 0% 29% 28% 20% 49%
  - 1:51: 2028 290 Gas $1.50 $4.20
  - 1:52: 3 – ESPV3, 250 MW of 4-hr storage, 100 MW of long-duration storage, and a 290 MW combined cycle
  - 1:54: 2029 NGCC with CCS98 West Colorado 290 1 290
  - 1:54: NGCC installed in 2029 and CCS conversion startup anticipated in 2031.
  - 1:56: GG-300-1x1-7FA05-CCS-wco 0% 0% 0% 0% 0% 29% 24% 49%
  - 1:62: 2029 290 Gas $1.50 $4.20
  - 1:63: 4 – SWER, 50 MW of short duration storage and a 290 MW combined cycle resource are included within
  - 1:65: 2030 NGCC with CCS113 West Colorado 290 1 290
  - 1:65: NGCC installed in 2030 and CCS conversion startup anticipated in 2031.
  - 1:67: GG-300-1x1-7FA05-CCS-wco 0% 0% 0% 0% 0% 0% 16% 49%
  - 1:73: 2030 290 Gas $1.50 $4.20
  - 1:74: 5 – ACER, 100 MW of 4-hr storage and a 290 MW combined cycle resource are included within the RAP.
  - 1:77: 2026 and result in the new gas plant not being utilized until 2030. Market sales are also reduced during
  - 1:78: as Colorado greenhouse gas reduction levels are similar (roughly a 2 percent difference) in 2030; and from
  - 1:80: As shown in Table 108 below, all scenarios selected a 290 MW gas plant during the RAP (in 2028, 2029, or

## Utility owners in the export with no plan listed

- Lincoln Electric System (L100000104284)
- Missouri River Energy Services (L100000104284)
- Power Company of Wyoming (L100001047645)
- North American Power Group Ltd (L100000104287)
- Cheyenne Light Fuel & Power (L100000104290)

## Corrections for the US IRPs tab

- Pacificorp: next plan due 2027-03; The January 30, 2026 draft and the March 31, 2026 final update are both listed so the change between them is visible. The Utah run reads the same plan from the Utah commission's copies (scopes/us-ut/irp_plans.json)..

