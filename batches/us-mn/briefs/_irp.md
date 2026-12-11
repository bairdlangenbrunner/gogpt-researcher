## Integrated resource plans for Minnesota (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### Minnesota PUC (2025 Integrated Resource Plans)

Plan files: https://mn.gov/puc/activities/economic-analysis/planning/irp/

Notes already on the tab, newest first:

- Electric Integrated Resource Planning (live table with dockets & status) the PUC shows Xcel Energy’s IRP (Order Apr 21, 2025) and Great River Energy’s IRP (Order Jun 11, 2024) completed; Minnesota Power filed its 2025 IRP on Mar 3, 2025 (plans for up to 750 MW of new gas as an option alongside big wind/storage), while Dairyland and Basin Electric filed IRPs mid-2025 and remain pending.

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

### Minnesota power (2025–2039 IRP)

Plan files: https://mn.gov/puc/activities/economic-analysis/planning/minnesota-power-irp/

Notes already on the tab, newest first:

- Minnesota Power filed its 2025–2039 IRP in March 2025, and on January 15, 2026 it filed four Clean Firm Plan scenarios, including cases with no new gas plants and cases removing combined-cycle gas from the plan.

GEM plants in the state tied to this utility:

- Minnesota Power 2025 IRP power station (L100001064650): 1 unit(s), announced; matched by operator, owner, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task

Units with the IRP box ticked that no utility row above matched:

- Xcel IRP power station (L100000407865), unit 1 IRP, announced, owners: Xcel Energy Inc [100%]

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-mn

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## Northern States Power Company, Minnesota (Xcel Energy): 2024-2040 Upper Midwest Integrated Resource Plan (the Commission calls it the Upper Midwest plan; filed Feb. 2024, not 2025), case E002/RP-24-67
Answer key: `plan Northern States Power Company, Minnesota (Xcel Energy)`.
- Document 1: https://efiling.web.commerce.state.mn.us/documents/%7B30F45996-0000-CF1F-80E3-5E41B2F16918%7D/download (NOT READ (status 200): read it by hand; text saved at scopes/us-mn/work/irp/nsp/1.txt)
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Minnesota Power (ALLETE): 2025-2039 Integrated Resource Plan, case E015/RP-25-127
Answer key: `plan Minnesota Power (ALLETE)`.
- Document 1: https://efiling.web.commerce.state.mn.us/documents/%7BA0446195-0000-C339-B88F-8CE00FEBADAA%7D/download?contentSequence=0&rowIndex=1 (NOT READ (status 200): read it by hand; text saved at scopes/us-mn/work/irp/mp/1.txt)
- Document 2: https://www.wpr.org/wp-content/uploads/2025/12/Mn-Power-filing.pdf (read, 10 pages; text saved at scopes/us-mn/work/irp/mp/2.txt)
- 1 lines name gas or oil with a megawatt figure. The first ones:
  - 2:4: The NTEC project is an approximately 550 megawatt (“MW”) combined cycle natural gas

## Otter Tail Power Company: 2027-2041 Integrated Resource Plan, case E017/RP-26-90
Answer key: `plan Otter Tail Power Company`.
- Document 1: https://www.businesswire.com/news/home/20260515440406/en/ (read, 1 pages; text saved at scopes/us-mn/work/irp/otp/1.txt)
- 2 lines name gas or oil with a megawatt figure. The first ones:
  - 1:1: The plan includes proposals to add a 50-megawatt natural gas plant expected to be in service in 2031–2032 and two 50-MW wind projects expected in service in 2035 and 2040.
  - 1:1: More News From Otter Tail Corporation Get RSS Feed Otter Tail Corporation Announces Third Quarter Results and Affirms the Midpoint of Annual Earnings Guidance FERGUS FALLS, Minn.--( BUSINESS WIRE )--O

## Great River Energy: 2026-2040 Integrated Resource Plan, case ET2/RP-26-145
Answer key: `plan Great River Energy`.
- Document 1: https://greatriverenergy.com/wp-content/uploads/2026/05/2026-2040-GRE-IRP-FINAL-4-24-2026.pdf (read, 70 pages; text saved at scopes/us-mn/work/irp/gre/1.txt)
- Document 2: https://greatriverenergy.com/wp-content/uploads/2026/04/2026-2040-GRE-IRP-FINAL-4-1-2026-1.pdf (read, 70 pages; text saved at scopes/us-mn/work/irp/gre/2.txt)
- Pages that name the preferred or recommended plan (document:page): 1:3, 1:6, 1:14, 1:15, 1:16, 1:17, 1:18, 1:19, 1:20, 1:34, 1:36, 1:42, 1:44, 1:46, 1:47, 1:52, 1:53, 1:54, 1:55, 1:56, 1:57, 1:59, 1:60, 1:61, 1:62, 1:66, 1:67, 1:68, 2:3, 2:6
- 70 lines name gas or oil with a megawatt figure. The first ones:
  - 1:2: part of GRE’s system, it is inherently variable. New natural gas-ﬁred resources provide critical dispatchable
  - 1:6: agreements (PPAs) while adding new wind generation, energy storage, and dispatchable natural gas combustion
  - 1:14: 2032 +140 Natural Gas Combustion Turbine with fuel oil backup
  - 1:17:  420 MW of new dispatchable combustion turbines
  - 1:17: development of reliability resources for up to 420 MW of dispatchable combustion turbine capacity. These
  - 1:17: turbines will likely be a mix of highly e icient and ﬂexible aeroderivative and/or large-frame simple-cycle
  - 1:18:  Develop up to an additional 420 MW of natural gas combustion turbine reliability resources with emergency
  - 1:18: fuel oil backup (2031-2032) 11
  - 1:21: wind, natural gas, fuel oil, hydroelectric generation, bilateral contracts, and coal. Figure 7 depicts GRE’s current
  - 1:22: has just over 1,700 MW of peaking generation nameplate capacity in our portfolio – all located within Minnesota.
  - 1:22: While peaking plants supply a small amount of our member-owners’ annual energy needs (historically 1% to 3% of
  - 1:23: HVDC transmission line. As part of the CCS sale, an initial 1,050 MW PPA was also established with Rainbow,
  - 1:42: operates a mix of natural gas combustion turbines with emergency fuel oil back up (NG/FO) in addition to
  - 1:42: combustion turbines and reciprocating engines that operate solely on fuel oil (FO). These resources have a
  - 1:42: MW combined heat and power plant (Spiritwood) which generates using primarily natural gas with the ability to co-
  - 1:44:  Combustion Turbines with Emergency Fuel Oil Backup
  - 1:44: GRE included dispatchable natural gas combustion turbines (CTs) ranging from 50 MW to 250 MW
  - 1:44: selectable increments, including both aeroderivative and frame technologies. All CTs include the addition
  - 1:44: demand is elevated. The addition of fuel oil at these units o ers fuel diversity and expands the availability
  - 1:44:  Combined Cycle
  - 1:44: GRE included combined-cycle natural gas turbines in 600 MW selectable increments. Combined-cycle
  - 1:44: plants integrate a large-frame CT with a heat recovery steam generator (HRSG), harnessing the wasted heat
  - 1:46: addition, because CT output is a function of the mass flow of air through the compressor and combustor,
  - 1:48: Combined Cycle NA NA NA NA 95% 91% 77% 78%
  - 1:48: Dual Fuel Oil/Gas 87% 84% 79% 77% 87% 83% 79% 75%

## Southern Minnesota Municipal Power Agency: 2024 Integrated Resource Plan (Commission lists docket 24-356), case ET9/RP-24-356
Answer key: `plan Southern Minnesota Municipal Power Agency`.
- Document 1: https://efiling.web.commerce.state.mn.us/documents/%7B50F02A99-0000-C51C-82F1-08BECE2D877F%7D/download (NOT READ (status 200): read it by hand; text saved at scopes/us-mn/work/irp/smmpa/1.txt)
- A newer plan may exist. Check: https://mn.gov/puc/activities/economic-analysis/planning/irp/ mentions a 2026 plan
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Minnesota Municipal Power Agency: 2025-2039 Integrated Resource Plan, case ET6133/RP-25-302
Answer key: `plan Minnesota Municipal Power Agency`.
- Document 1: https://www.mmpa.org/wp-content/uploads/2025/08/2025-MMPA-IRP-FINAL-PUBLIC.pdf (read, 83 pages; text saved at scopes/us-mn/work/irp/mmpa/1.txt)
- Document 2: https://efiling.web.commerce.state.mn.us/documents/%7B50A3B09D-0000-C514-824D-3CFEC5AC2786%7D/download?contentSequence=0&rowIndex=1 (NOT READ (status 200): read it by hand; text saved at scopes/us-mn/work/irp/mmpa/2.txt)
- A newer plan may exist. Check: https://mn.gov/puc/activities/economic-analysis/planning/irp/ mentions a 2026 plan
- Pages that name the preferred or recommended plan (document:page): 1:2, 1:4, 1:61, 1:62, 1:63, 1:64, 1:69
- 16 lines name gas or oil with a megawatt figure. The first ones:
  - 1:4: gas (RNG) or hydrogen in 2040.
  - 1:14: In addition to cost, widespread adoption of CCS for electric generation
  - 1:35: MISO’s new methodology does not apply to gas resources that are
  - 1:36: capacity of 293 MW. The plant is capable of operating on fuel oil
  - 1:36: during peak natural gas demand, thus enhancing its reliability. FEP
  - 1:36: Minnesota River Station (MRS) is a simple-cycle gas plant located in [GEM: Minnesota River power station L100001047810, Project River power station L100001089353]
  - 1:40: Provides Needed General Electric, to replace the combustion turbine at FEP. The
  - 1:41: FEP Upgrade The combustion turbine replacement is expected to be hydrogen-
  - 1:48: Combined-Cycle 1.67 13.33 24.99
  - 1:48: Combustion Turbine 2.67 21.38 40.08
  - 1:54: New Capacity essentially the same as a combined-cycle turbine in the base case of
  - 1:55: Combined-Cycle 99.80 140.08 216.70
  - 1:55: Combustion Turbine 160.11 222.26 347.65
  - 1:58: New Capacity is significantly lower cost than a combined-cycle turbine and a
  - 1:66: that apply to new, modified, and reconstructed gas-fired combustion
  - 1:66: MW), frequently operated (capacity factor >50%) gas-fired

## Missouri River Energy Services: 2026 integrated resource plan, case ET10/RP-26-241
Answer key: `plan Missouri River Energy Services`.
- Document 1: https://www.psc.nd.gov/webdocs/case/26-0210/001-010.pdf (read, 19 pages; text saved at scopes/us-mn/work/irp/mres/1.txt)
- 2 lines name gas or oil with a megawatt figure. The first ones:
  - 1:6:  Exira Station: 140 MW natural gas peaking plant located near Atlantic, Iowa [GEM: Exira power station L100000402371]
  - 1:6:  Watertown Power Plant: 45 MW oil-fired combustion turbine located in Watertown,

## Dairyland Power Cooperative: Optional integrated resource plan, case ET3/RP-25-271
Answer key: `plan Dairyland Power Cooperative`.
- Document 1: https://efiling.web.commerce.state.mn.us/documents/%7B60DD189F-0000-C318-A5FC-63BBB6F3413A%7D/download?contentSequence=0&rowIndex=1 (NOT READ (status 200): read it by hand; text saved at scopes/us-mn/work/irp/dpc/1.txt)
- A newer plan may exist. Check: https://mn.gov/puc/activities/economic-analysis/planning/irp/ mentions a 2026 plan
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Basin Electric Power Cooperative: Interim optional integrated resource plan; full plan delayed, case ET6125/RP-25-266
Answer key: `plan Basin Electric Power Cooperative`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Minnkota Power Cooperative / Northern Municipal Power Agency: Integrated resource plan, case ET6/RP-25-417
Answer key: `plan Minnkota Power Cooperative / Northern Municipal Power Agency`.
- A newer plan may exist. Check: https://mn.gov/puc/activities/economic-analysis/planning/irp/ mentions a 2026 plan
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Plan cases not in the plan list

- ET2/RP-22-75: 2022-2036 Integrated Resource Plan.
- ET3/RP-22-313: 2022 OPTIONAL INTERGRATED RESOURCE PLAN (IRP).
- ET3/RP-23-259: OPTIONAL INTEGRATED RESOURCE PLAN (O-IRP)
- ET3/RP-24-233: 2024 INTEGRATED RESOURCE PLAN
- ET6125/RP-22-311: Optional Integrated Resource Plan (IRP).
- G002/RP-26-168: 2026 Integrated Resource Plan.

## Utilities on the US IRPs tab missing from the plan list

- Minnesota PUC

## Corrections for the US IRPs tab

- Minnesota power: next plan due Next plan due by 2027-12-31.; The plan proposed about 750 MW of new gas capacity and fuel-flexible gas at Boswell to replace coal by 2035. On 2026-09-10 the Commission approved gas refueling of Boswell Unit 3 by 2030, held the Unit 4 gas question for the next plan and rejected the 750 MW combined-cycle plant as premature (from news reports; written order not confirmed). Later supplements and alternative portfolios are in the docket and were not fetched..

