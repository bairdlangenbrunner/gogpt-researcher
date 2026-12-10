## Integrated resource plans for Ohio (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### AEP Ohio (Electric Security Plan V (ESP V))

Plan files: https://dis.puc.state.oh.us/CaseRecord.aspx?CaseNo=23-23-EL-SSO&x=15&y=10

Notes already on the tab, newest first:

- AEP Ohio has to file resource forecast data, but not necessarily a “traditional IRP document” (like some vertically integrated utilities). AEP Ohio’s Electric Security Plan V (ESP V) was approved by PUCO on April 3, 2024, and runs from June 1, 2024 to May 31, 2028. See "Opinion & Order modifying and approving the Stipulation and Recommendation..." dated 04.03.2024. The plan focuses largely on distribution system investments (aging infrastructure, reliability), not generation.

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-oh

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## PJM Interconnection: 2026 Long-Term Load Forecast Report
Answer key: `plan PJM Interconnection`.
- Document 1: https://www.pjm.com/-/media/DotCom/library/reports-notices/load-forecast/2026-load-report.pdf (read, 37 pages; text saved at scopes/us-oh/work/irp/pjm/1.txt)
- Document 2: https://www.pjm.com/-/media/DotCom/planning/res-adeq/load-forecast/load-forecast-supplement-2026.pdf (read, 62 pages; text saved at scopes/us-oh/work/irp/pjm/2.txt)
- Document 3: https://www.pjm.com/-/media/DotCom/planning/res-adeq/load-forecast/aep-documentation.ashx (read, 5 pages; text saved at scopes/us-oh/work/irp/pjm/3.txt)
- 2 lines name gas or oil with a megawatt figure. The first ones:
  - 1:6: forecast years need “firm” commitments, such as Electric Service Obligation (ESO)/Construction Commitments (CC),
  - 2:23: 8 A Construction Commitment (CC) is a legal obligation that a public utility must discharge in furtherance of its obligation to serve

## PJM Interconnection (transmission plan): 2025 Regional Transmission Expansion Plan
Answer key: `plan PJM Interconnection (transmission plan)`.
- Document 1: https://www.pjm.com/-/media/DotCom/library/reports-notices/2025-rtep/2025-rtep-report.pdf (read, 362 pages; text saved at scopes/us-oh/work/irp/pjm-rtep/1.txt)
- Document 2: https://www.pjm.com/-/media/DotCom/library/reports-notices/state-specific-reports/2025/ohio.pdf (read, 36 pages; text saved at scopes/us-oh/work/irp/pjm-rtep/2.txt)
- Document 3: https://www.pjm.com/-/media/DotCom/committees-groups/committees/teac/2026/20260106/20260106-2025-rtep-window-1-reliability-analysis-report.pdf (read, 180 pages; text saved at scopes/us-oh/work/irp/pjm-rtep/3.txt)
- Pages that name the preferred or recommended plan (document:page): 3:118, 3:119, 3:120, 3:121
- 172 lines name gas or oil with a megawatt figure. The first ones:
  - 1:11: overtaken natural gas in PJM’s New Service
  - 1:12: availability and reduces dispatch price volatility. Oil, 5,717 MW
  - 1:12: in solar Generation Interconnection Requests is Natural Gas, 88,398 MW
  - 1:12: Na tura l Gas, 11,082 MW
  - 1:12: nameplate capacity totaling 54,991 MW. generator’s rated full power output capability. Oil, 50 MW
  - 1:13: Diesel 0 0.0 0 0.0 0 0.0 6 60.3 16 56.5 22 116.8
  - 1:13: Natural Gas 50 6,572.5 1 1,235.0 11 3,274.5 398 58,422.0 731 266,681.6 1,191 336,185.6
  - 1:13: Oil 0 0.0 0 0.0 1 50.0 23 525.8 23 2,314.0 47 2,889.8
  - 1:24: fueled by coal, natural gas and oil by 2030. NOTE:
  - 1:27: commitments such as an Electric Service Obligation (ESO) or Construction Commitment (CC), while longer-term projects will be considered “non‑firm” and will
  - 1:33: The projects consist of 39 uprates and 12 new construction proposals. The uprates apply to existing natural gas, nuclear, coal and onshore wind resources.
  - 1:33: projects, six are gas, five are batteries and one is nuclear. The new projects would contribute 9,305 MWE, for a combined total of 11,793 MWE.
  - 1:52: horizon. The PJM 2030 RTO-wide summer peak is Baltimore Gas and Electric 6,544 6,993 0.7% 5,897 6,508 1.0%
  - 1:52: adjustments for distributed solar and battery Public Service Electric & Gas Company (PSE&G) 10,341 11,785 1.3% 7,329 10,833 4.0%
  - 1:53: Baltimore Gas and Electric 222 289 60 547 3 75
  - 1:53: Public Service Electric & Gas Company (PSE&G) 443 528 87 742 5 89
  - 1:54: Baltimore Gas and Electric 6,582 6,652 0.1% 6,414 6,350 -0.1% 6,474 6,060 -0.7% 6,491 6,931 0.7% 6,544 6,993 0.7%
  - 1:54: Public Service Electric & Gas Company (PSE&G) 9,871 10,407 0.5% 9,543 9,857 0.3% 9,904 9,499 -0.4% 10,068 11,193 1.1% 10,341 11,785 1.3%
  - 1:80: Sidney Unit 5 2.0 AES Ohio Diesel 57 10/8/2025 10/8/2025 10/8/2025
  - 1:80: FE Dovetail 1 CT 0.0 ATSI Biomass 25 9/24/2025 9/24/2025 9/24/2025
  - 1:80: Warren Evergreen CT1 5.0 ATSI Natural Gas 44 5/29/2025 7/2/2026 7/1/2026
  - 1:81: Buchanan Units 1 40.0 AEP Natural Gas 23 3/14/2025 7/1/2025 7/1/2025
  - 1:81: Buchanan Unit 2 40.0 AEP Natural Gas 23 3/14/2025 7/1/2025 7/1/2025
  - 1:81: Elwood CT 9 150.0 ComEd Natural Gas 25 3/21/2025 6/1/2025 6/1/2025 [GEM: Elwood Energy power station L100000401554]
  - 1:81: Elwood CT 8 150.0 ComEd Natural Gas 25 3/21/2025 6/1/2025 6/1/2025 [GEM: Elwood Energy power station L100000401554]

## Duke Energy Kentucky: 2024 Integrated Resource Plan, case 2024-00197
Answer key: `plan Duke Energy Kentucky`.
- Document 1: https://psc.ky.gov/order_vault/Orders_2025/202400197_04072025.pdf (read, 47 pages; text saved at scopes/us-oh/work/irp/duke-kentucky/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:31, 1:34, 1:35, 1:36, 1:41, 1:42, 1:43, 1:45
- 40 lines name gas or oil with a megawatt figure. The first ones:
  - 1:6: 5 2024 IRP at 2. Duke Kentucky also provides natural gas service to approximately 104,500
  - 1:7: • 564 MW of natural gas-fired peaking capacity at Woodsdale Station, [GEM: Woodsdale power station L100000401880]
  - 1:25: • 564 MW of natural gas-fired peaking capacity at Woodsdale Station, [GEM: Woodsdale power station L100000401880]
  - 1:26: • Dual fuel/full natural gas conversion of East Bend Station [GEM: East Bend Generating Station L100000103938]
  - 1:27: EFOR for a new combined cycle natural gas-powered plant is 1.7 percent. Duke
  - 1:32: capacity factor), 2x1 NGCC (1,282 MW, with 70 percent capacity factor), 1x1 NGCC (636
  - 1:32: MW, with 70 percent capacity factor), 1x1 NGCC with CCS (535 MW, with 70 percent
  - 1:32: capacity factor), CT (791 MW, with ten percent capacity factor), wind (150 MW, 43 percent
  - 1:33: 2. Convert to full natural gas operation by January 1, 2030;
  - 1:33: 3. Convert to at least 40 percent gas co-firing by January 1, 2030; or
  - 1:33: 4. Add CCS by January 1, 2032.81
  - 1:33: Bend Dual Fuel Operation (DFO) by 2030, East Bend natural gas conversion by 2030, [GEM: East Bend Generating Station L100000103938]
  - 1:33: included East Bend Dual Fuel Operation (DFO) by 2030, East Bend natural gas [GEM: East Bend Generating Station L100000103938]
  - 1:34: Bend NGCC replacement by 2039, East Bend DFO conversion with SMR replacement [GEM: East Bend Generating Station L100000103938]
  - 1:34: by 2039, East Bend DFO Conversion with NGCC with CCS replacement by 2036, East [GEM: East Bend Generating Station L100000103938]
  - 1:34: Bend DFO conversion with NGCC replacement by 2039 and accelerated renewables,
  - 1:34: and East Bend retirement by 2032 with NGCC replacement.86 Six alternate optimization [GEM: East Bend Generating Station L100000103938]
  - 1:34: with NGCC replacement by 2039, East Bend DFO conversion with SMR replacement by [GEM: East Bend Generating Station L100000103938]
  - 1:34: 2039, East Bend DFO conversion with NGCC replacement by 2036, East Bend DFO [GEM: East Bend Generating Station L100000103938]
  - 1:34: conversion with NGCC replacement by 2039 and accelerated renewables, East Bend [GEM: East Bend Generating Station L100000103938]
  - 1:34: generation to dual fuel (coal and natural gas co-firing) by 2030 and then replacing with a
  - 1:34: NGCC in 2039 and accelerating solar generation throughout the forecast period
  - 1:34: CTs 564 564 564 564 564 564 564 564 564 564 564 564 564 564 564 564
  - 1:34: 6.15 at 48. These portfolios represent the East Bend DFO Conversion with NGCC replacement by 2039 [GEM: East Bend Generating Station L100000103938]
  - 1:34: by 2032 with NGCC replacement portfolio is the least cost alternative in the early years and the East Bend [GEM: East Bend Generating Station L100000103938]

## Duke Energy Indiana: 2024 Integrated Resource Plan, case 46155
Answer key: `plan Duke Energy Indiana`.
- Document 1: https://in.gov/iurc/files/2024-dei-irp-executive-summary.pdf (read, 20 pages; text saved at scopes/us-oh/work/irp/duke-indiana/1.txt)
- Document 2: https://www.in.gov/iurc/files/2024-IRP-Attachments-Volume-II.pdf (read, 663 pages; text saved at scopes/us-oh/work/irp/duke-indiana/2.txt)
- A newer plan may exist. Check: https://in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans/ mentions a 2025 plan; https://in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans/ mentions a 2026 plan
- Pages that name the preferred or recommended plan (document:page): 1:4, 1:5, 1:6, 1:12, 1:13, 1:18, 2:7, 2:16, 2:36, 2:72, 2:77, 2:111, 2:139, 2:241, 2:363, 2:420, 2:452, 2:453, 2:458, 2:459, 2:461, 2:462, 2:464, 2:466, 2:467, 2:468, 2:469, 2:470, 2:471, 2:480
- 245 lines name gas or oil with a megawatt figure. The first ones:
  - 1:5: gas, and battery energy storage assets. Figure 1 hours, or 29,500,000 megawatt-hours (“MWh”),
  - 1:6: Edwardsport IGCC is converted to natural gas fuel by 2030 and included with gas for both energy and capacity in 2044.
  - 1:9: Note: Natural gas (“NG”) conversion involves modifying existing infrastructure to use 100% natural gas fuel instead of
  - 1:13: flexible, equally reliable natural gas baseload deadline for CAA Section 111(d). In this window,
  - 1:13: with affordability top of mind. The Company has combined cycle generation, nearly 500 MW of solar,
  - 1:14: Additions 1x1 CC 1x1 CC 2x1 CC EE/DR Solar Battery
  - 1:15: Combined Cycle Generation at Cayuga cycle generators will add over 400 MW of flexible,
  - 1:16: capability. Adding natural gas as a fuel option Similarly, the Company could delay action on
  - 1:16: addition to the natural gas upgrade, certain rule, the cost of new combined cycle generation to
  - 1:16: 2x1 combined cycle generator by 2032. times for new generation projects, preserving the
  - 1:17: options described herein. Duke Energy Indiana of deploying CCS at Edwardsport by 2032, and
  - 1:17: value of which will continue to increase as with a natural gas conversion project at the plant.
  - 1:17: natural gas operations or the addition of carbon plant on coal would all make a reversal highly [GEM: Carbon Power Plant L100000104221]
  - 1:19: ■ 2024-2025: File CPCN for two Cayuga 1x1 CCs, 719 MW each, to be in-service by
  - 1:19: ■ 2025–2026: File CPCN for Gibson 2x1 CC at 1,438 MW to be in-service by 2032,
  - 1:19: Conversion/ ■ 2025-2026: Complete Gibson 1-4 boiler studies for natural gas co-firing, conversion.
  - 1:19: ■ 2026-2027: Determination of Edwardsport natural gas conversion or CCS path and timing.
  - 2:9: and have still identified the need for a natural gas CC to replace coal. We are
  - 2:11: 4. Question: Will new CPCN include option for dual fuel?
  - 2:12: 5. Question: Does DEI’s permit for the new plant include a provision for dual fuel
  - 2:13: highlighting compliance pathways for coal, existing natural gas, and new natural gas resources.
  - 2:13: 18% emission rate reduction based on 40% gas co-firing, and plants operating beyond 2039
  - 2:13: existing natural gas units of more than 300 MW and operating above a 50% capacity factor,
  - 2:13: reducing capacity factor, green hydrogen or CCS. For new natural gas, she discussed that units
  - 2:40: CC 1,360 1,360 1,360 1,636 1,636 312 1,636 1,636 3,073 3,073

## Buckeye Power: Resource planning presentations (no filed plan)
Answer key: `plan Buckeye Power`.
- Document 1: https://ohioec.org/sites/default/files/2026-02/Kevin_Resouce%20Planning_Winter_Conferece_26.pdf (read, 30 pages; text saved at scopes/us-oh/work/irp/buckeye/1.txt)
- Document 2: https://ohioec.org/sites/default/files/2026-02/Grooms%20Charging%20Ahead%20with%20Q%26A%202.10.26.pdf (read, 13 pages; text saved at scopes/us-oh/work/irp/buckeye/2.txt)
- 5 lines name gas or oil with a megawatt figure. The first ones:
  - 1:24: New Build CC/CT Capital Costs ($/kW)
  - 2:2: • Natural Gas (650 MW)
  - 2:7: • Build / Buy: new resources (CC/CT) / PPA’s / PJM
  - 2:7: • Several companies are developing new generation (CC) in
  - 2:7: • Likely CC/CT: Build / Buy / PPA

## American Municipal Power: 2025 Annual Report, strategic priorities (integrated resource planning under way)
Answer key: `plan American Municipal Power`.
- Document 1: https://www.amppartners.org/wp-content/uploads/2026/07/AMP-2025-Annual-Report.pdf (read, 19 pages; text saved at scopes/us-oh/work/irp/amp/1.txt)
- Document 2: https://www.pjm.com/-/media/DotCom/committees-groups/cifp-rbp/2026/20260630/20260630-item-02d---american-municipal-power---cm-and-rbp---executive-summary.pdf (read, 4 pages; text saved at scopes/us-oh/work/irp/amp/2.txt)
- 1 lines name gas or oil with a megawatt figure. The first ones:
  - 1:8: The plant’s planned fall outage took place Oct. 18 to Nov. 2, 2025. Combustion Turbine 1 was removed

## City of Hamilton (Ohio) electric utility: No resource plan found
Answer key: `plan City of Hamilton (Ohio) electric utility`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Ohio Power Company (AEP Ohio): Electric Security Plan V, the rate plan the US IRPs tab lists. AEP Ohio is a wires-only utility under Ohio's retail choice law and owns no generation, so it files no resource plan; the scope-wide plans agent reads the security plan for any generation it names.
Answer key: `plan Ohio Power Company (AEP Ohio)`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

