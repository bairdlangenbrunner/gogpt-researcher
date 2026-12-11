## Integrated resource plans for Idaho (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### Idaho Power (2025 IRP)

Plan files: https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Final.pdf

Notes already on the tab, newest first:

- The IRP and related company materials indicate plans to add new natural-gas generation starting in 2028.

GEM plants in the state tied to this utility:

- Bennett Mountain power station (L100000402007): 2 unit(s), construction, operating; matched by owner; IRP box ticked on 0 of 2 units; its own brief carries an IRP task
- Evander Andrews power Complex (L100000402008): 2 unit(s), operating; matched by owner; IRP box ticked on 0 of 2 units; no task of its own, compare it here
- Idaho Power 2025 IRP power stations (L100001064649): 3 unit(s), announced; matched by operator, owner, plant name; IRP box ticked on 3 of 3 units; its own brief carries an IRP task
- Langley Gulch power plant (L100000402009): 1 unit(s), operating; matched by owner; IRP box ticked on 0 of 1 units; no task of its own, compare it here
- Peregrine Energy Center (L100001083007): 1 unit(s), announced; matched by operator, owner; IRP box ticked on 0 of 1 units; its own brief carries an IRP task
- South Hills Power Plant (L100001084612): 1 unit(s), announced; matched by owner; IRP box ticked on 0 of 1 units; its own brief carries an IRP task

### Avista Electric (2025 IRP)

Plan files: https://web.archive.org/web/20250117132508/https://www.myavista.com/-/media/myavista/content-documents/about-us/our-company/irp-documents/2025/2025-avista-electric-irp.pdf

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

### Pacificorp (2025 IRP)

Plan files: https://web.archive.org/web/20250716134254/https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Vol_1.pdf

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

### Grant PUD (2026 Integrated Resource Plan)

Plan files: https://www.grantpud.org/media/attachments/2026/08/28/2026-irp-for-review-v2-redesign-final.pdf

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

Units with the IRP box ticked that no utility row above matched:

- Rathdrum power station (L100000401736), unit CT3 IRP, announced, owners: blank
- Rathdrum power station (L100000401736), unit CT4 IRP, announced, owners: blank
- Rathdrum power station (L100000401736), unit CT5 IRP, announced, owners: blank

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-id

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## Idaho Power Company: 2025 Integrated Resource Plan, case IPC-E-25-23
Answer key: `plan Idaho Power Company`.
- Document 1: https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Final.pdf (read, 159 pages; text saved at scopes/us-id/work/irp/ipc/1.txt)
- Document 2: https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Appendix%20A.pdf (read, 59 pages; text saved at scopes/us-id/work/irp/ipc/2.txt)
- Document 3: https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Appendix%20C.pdf (read, 133 pages; text saved at scopes/us-id/work/irp/ipc/3.txt)
- Document 4: https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/2025IRP/2025%20IRP%20Appendix%20D.pdf (read, 29 pages; text saved at scopes/us-id/work/irp/ipc/4.txt)
- Pages that name the preferred or recommended plan (document:page): 1:3, 1:8, 1:9, 1:10, 1:11, 1:17, 1:18, 1:19, 1:20, 1:21, 1:22, 1:25, 1:38, 1:39, 1:67, 1:98, 1:116, 1:117, 1:120, 1:122, 1:123, 1:126, 1:127, 1:128, 1:130, 1:133, 1:134, 1:135, 1:137, 1:138
- 147 lines name gas or oil with a megawatt figure. The first ones:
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

## Avista Corporation: 2025 Electric Integrated Resource Plan, case AVU-E-24-13
Answer key: `plan Avista Corporation`.
- Document 1: https://www.myavista.com/-/media/myavista/content-documents/about-us/our-company/irp-documents/2025/2025-avista-electric-irp.pdf (read, 366 pages; text saved at scopes/us-id/work/irp/ava/1.txt)
- Document 2: https://myavista.com/-/media/myavista/content-documents/about-us/our-company/irp-documents/2025/appendix-m.pdf (read, 39 pages; text saved at scopes/us-id/work/irp/ava/2.txt)
- A newer plan may exist. Check: https://puc.idaho.gov/Case/Details/7474 mentions a 2025 plan
- Pages that name the preferred or recommended plan (document:page): 1:17, 1:26, 1:31, 1:32
- 184 lines name gas or oil with a megawatt figure. The first ones:
  - 1:5: assumed retirement of the 66 MW Northeast Combustion Turbines (CTs) in Spokane, [GEM: Northeast Power Station L100000104002]
  - 1:7: gas CTs and wind, while Washington’s strategy selects only clean energy resources,
  - 1:7: resource acquisition begins in 2029 with wind followed by a natural gas CT in 2030. Avista
  - 1:8: the Palouse and Rattlesnake Flat Wind facilities. The 185 MW of natural gas CTs are the
  - 1:8: firing hydrogen produced using clean energy blended with natural gas at Coyote Springs [GEM: Coyote Springs power station L100000402207]
  - 1:8: 2, a 320 MW natural gas facility capable of co-firing 30% hydrogen. The second change
  - 1:9: Natural Gas CT - - - - 90 - 95 - - - 185
  - 1:9: Power to Gas CT (Ammonia) - - - - 90 - 210 - - - 300
  - 1:15: Figure 9.13: 2022 and 2045 Greenhouse Gas Emissions .......................................................244
  - 1:18: Table 10.11: No Power to Gas Resources ..............................................................................270
  - 1:19: Table 10.37: Portfolio #14: Power to Gas Unavailable ............................................................306
  - 1:45: • Added a natural gas LDC module with the ability to move natural gas
  - 1:57: and Boulder Park CT by the end of 2039, and Rathdrum CT by the end of 2044. The [GEM: Rathdrum power station L100000401736]
  - 1:57: Lancaster PPA concludes at the end of 2041, and Coyote Springs 2, the final natural gas [GEM: Coyote Springs power station L100000402207]
  - 1:57: Boulder Park Natural Gas 2039 24.6
  - 1:57: Kettle Falls CT Natural Gas 2039 10.9 [GEM: Kettle Falls power station L100000407431]
  - 1:57: Lancaster Natural Gas 2041 281.7
  - 1:57: Rathdrum CTs Natural Gas 2044 174.5 [GEM: Rathdrum power station L100000401736]
  - 1:58: natural gas combustion turbine (CT) is selected. This resource replaces the expected lost
  - 1:58: third unit at the Rathdrum CT site. Table 2.4 summarizes the capacity addition plan [GEM: Rathdrum power station L100000401736]
  - 1:59: Natural Gas CT 2030 Idaho 90 86
  - 1:59: 100% clean energy target approaches, the deadline to replace natural gas resources,
  - 1:59: resources after 2040. Idaho resource needs follow load growth and natural gas resource
  - 1:59: but also technologies new to Avista, including power-to-gas combustion turbines (CTs),
  - 1:60: With the addition of natural gas resources to meet Idaho needs, adequate fuel supply is

## PacifiCorp (Rocky Mountain Power): 2025 IRP and the 2025 IRP Update, case PAC-E-24-13
Answer key: `plan PacifiCorp (Rocky Mountain Power)`.
- Document 1: https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Vol_1.pdf (read, 335 pages; text saved at scopes/us-id/work/irp/pace/1.txt)
- Document 2: https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Vol_2.pdf (read, 553 pages; text saved at scopes/us-id/work/irp/pace/2.txt)
- Document 3: https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2025-irp/2025_IRP_Update.pdf (read, 273 pages; text saved at scopes/us-id/work/irp/pace/3.txt)
- Pages that name the preferred or recommended plan (document:page): 1:3, 1:7, 1:8, 1:10, 1:11, 1:13, 1:14, 1:15, 1:18, 1:20, 1:21, 1:22, 1:23, 1:24, 1:26, 1:27, 1:29, 1:31, 1:32, 1:33, 1:35, 1:36, 1:37, 1:94, 1:95, 1:100, 1:101, 1:115, 1:120, 1:130
- 468 lines name gas or oil with a megawatt figure. The first ones:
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
  - 1:26: MW of Naughton gas conversion by the end of the study horizon. Jim Bridger Units 3 and 4 [GEM: Jim Bridger Steam Plant L100000104283]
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

## Plan cases not in the plan list

- AVU-E-25-13: AVISTA -- ANNUAL COMPLIANCE FILING TO UPDATE THE LOAD FORECAST, NATURAL GAS FORECAST, AND CONTRACT INFORMATION COMPONENTS OF THE INCREMENTAL COST INTEGRATED RESOURCE PLAN AVOIDED COST METHODOLOGY
- AVU-E-26-12: AVISTA -- ANNUAL COMPLIANCE FILING TO UPDATE THE LOAD AND GAS FORECASTS IN THE INCREMENTAL COST INTEGRATED RESOURCE PLAN AVOIDED COST MODEL TO BE USED FOR AVOIDED COST CALCULATIONS
- IPC-E-24-23: IDAHO POWER COMPANY -- APPLICATION FOR APPROVAL OF AMENDMENTS TO THE ENERGY SERVICES AGREEMENTS WITH MICRON AND BRISBIE AND REQUEST FOR UPDATED PRICING ELEMENTS BASED ON 2023 IRP
- IPC-E-24-40: IDAHO POWER COMPANY -- ANNUAL COMPLIANCE FILING TO UPDATE THE LOAD AND GAS FORECASTS IN THE INCREMENTAL COST INTEGRATED RESOURCE PLAN AVOIDED COST MODEL
- IPC-E-25-33: IDAHO POWER COMPANY -- ANNUAL COMPLIANCE FILING TO UPDATE THE LOAD AND GAS FORECASTS IN THE INCREMENTAL COST INTEGRATED RESOURCE PLAN AVOIDED COST MODEL
- PAC-E-24-12: PACIFICORP -- APPLICATION TO UPDATE LOAD AND GAS FORECASTS USED IN THE INTEGRATED RESOURCE PLAN AVOIDED COST MODEL
- PAC-E-25-19: PACIFICORP -- APPLICATION TO UPDATE LOAD AND GAS FORECASTS USED IN THE INTEGRATED RESOURCE PLAN AVOIDED COST MODEL

## Utilities on the US IRPs tab missing from the plan list

- Grant PUD

## Corrections for the US IRPs tab

- Idaho Power: next plan due 2027-06; The commission acknowledged the plan on 2026-02-17 (Order 36937). The GEM placeholder plant 'Idaho Power 2025 IRP power stations' (Units 1 to 3, 150, 650 and 100 MW for 2029) stands for the gas in this plan; read every alternative portfolio, and settle which of the placeholder units are now Peregrine (430 MW, 2030) and South Hills (122.4 MW of engines, 2029) from IPC-E-26-04..
- Avista Electric: next plan due 2027-12; The commission acknowledged the plan by Order 36826 on 2025-11-05. The preferred strategy has a 90 MW gas turbine in Idaho and a two-stage upgrade of the north Idaho turbines (2027 and 2029). GEM lists Rathdrum CT3 to CT5 IRP units of 90, 90 and 95 MW for 2030, 2040 and 2042; check each against the plan's resource table and the alternative portfolios..
- Pacificorp: next plan due 2027-03; PacifiCorp's Idaho service area is small and it owns no gas plant in Idaho. Read the plan only for gas in Idaho or in the Power County area (the Power County Plant lead, owned by Utah Associated Municipal Power Systems in GEM). The Wyoming and Utah runs already read this plan (scopes/us-wy/irp_plans.json and scopes/us-ut/irp_plans.json); this run reads it again..

