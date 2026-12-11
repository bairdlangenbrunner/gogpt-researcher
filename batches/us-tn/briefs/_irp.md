## Integrated resource plans for Tennessee (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### TVA (2025 Draft IRP, 2026 IRP, draft)

Plan files: https://www.tva.com/environment/2026-integrated-resource-plan, https://www.tva.com/environment/integrated-resource-plan, https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2025/draft-2025-irp-volume-1-092324.pdf?sfvrsn=26f01b64_1
Updated IRP column: Ongoing.

Notes already on the tab, newest first:

- Q2 2026: The 2025 IRP was never finalized due to the Board quorum issue, and TVA appears to have transitioned to a 2026 IRP process. The TVA Board of Directors was expected to vote on the 2026 IRP at the May 2026 board meeting, though they have not held a formal public comment period and have not released a final draft for stakeholders to review. See gas additions in the 2026 IRP presentation (slide 20). As the 2025 IRP was not finalized, I updated the IRP plants based on the 2026 Draft IRP.
- Q4 2025: The draft was released in Sept 2024. As of October 2025, the final version has not been released yet. TVA operated in TN and KY (research together).

GEM plants in the state tied to this utility:

- Allen Fossil Plant (L100000104184): 6 unit(s), construction, operating, retired; matched by owner, parent; IRP box ticked on 1 of 6 units; its own brief carries an IRP task
- Brownsville Peaking power station (L100000402314): 4 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 4 units; no task of its own, compare it here
- Cheatham County power plant (L100001025926): 1 unit(s), shelved; matched by owner, parent; IRP box ticked on 0 of 1 units; its own brief carries an IRP task
- Cumberland Steam Plant (L100000104186): 2 unit(s), construction; matched by owner, parent; IRP box ticked on 0 of 2 units; its own brief carries an IRP task
- Gallatin Fossil Plant (L100000104187): 8 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 8 units; no task of its own, compare it here
- Gleason Generating Facility (L100000402317): 3 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 3 units; no task of its own, compare it here
- John Sevier Fossil Plant (L100000104188): 1 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 1 units; no task of its own, compare it here
- Johnsonville Combustion Turbine Plant 2 (L100001023646): 10 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 10 units; no task of its own, compare it here
- Johnsonville Fossil Plant (L100000104189): 20 unit(s), operating, retired; matched by owner, parent; IRP box ticked on 0 of 20 units; no task of its own, compare it here
- Kingston Energy Complex (L100001047059): 17 unit(s), construction, operating; matched by owner, parent; IRP box ticked on 0 of 17 units; its own brief carries an IRP task
- Lagoon Creek power station (L100000402321): 17 unit(s), operating, pre-construction; matched by owner, parent; IRP box ticked on 0 of 17 units; its own brief carries an IRP task
- TVA 2026 IRP power station 1 (L100001061896): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- TVA 2026 IRP power station 2 (L100001061898): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- TVA 2026 IRP power station 3 (L100001061899): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- TVA 2026 IRP power station 4 (L100001061900): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-tn

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## Tennessee Valley Authority: Final 2026 Integrated Resource Plan, case Board approval 2026-08-20
Answer key: `plan Tennessee Valley Authority`.
- Document 1: https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-final-irp/3---tva-final-2026-irp_incremental-capacity-tables_r1.xlsx (read, 1 pages; text saved at scopes/us-tn/work/irp/tva/1.txt)
- Document 2: https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-irp/data-files/4---tva-final-2026-irp_total-capacity-tables.xlsx (read, 1 pages; text saved at scopes/us-tn/work/irp/tva/2.txt)
- Document 3: https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-final-irp/final-2026-irp-(vol-1).pdf (read, 246 pages; text saved at scopes/us-tn/work/irp/tva/3.txt)
- Document 4: https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-final-irp/final-2026-irp-eis-(vol-2).pdf (read, 498 pages; text saved at scopes/us-tn/work/irp/tva/4.txt)
- Document 5: https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-final-irp/final-2026-irp---executive-summary.pdf (read, 16 pages; text saved at scopes/us-tn/work/irp/tva/5.txt)
- Document 6: https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/2026-final-irp/final-2026-irp-overview.pdf (read, 5 pages; text saved at scopes/us-tn/work/irp/tva/6.txt)
- A newer plan may exist. Check: docket tva-irp-2026: TVA Final 2026 Integrated Resource Plan, approved by the Board in August 2026 (plan, environmental impact statement, data tables)
- Pages that name the preferred or recommended plan (document:page): 3:7, 3:10, 3:12, 3:13, 3:14, 3:15, 3:18, 3:20, 3:22, 3:35, 3:39, 3:52, 3:61, 3:66, 3:103, 3:104, 3:105, 3:107, 3:110, 4:3, 4:4, 4:6, 4:52, 4:53, 4:54, 4:56, 4:344, 4:345, 4:346, 4:353
- 294 lines name gas or oil with a megawatt figure. The first ones:
  - 1:1: Gas CC 0 1.431 2.1459999999999999 2.1459999999999999 2.1459999999999999 2.1459999999999999 2.1459999999999999 4.2910000000000004 4.2910000000000004 6.4359999999999999 6.4359999999999999 6.435999999999
  - 1:1: Gas CC 0 1.431 2.1459999999999999 2.1459999999999999 2.1459999999999999 2.1459999999999999 2.1459999999999999 2.1459999999999999 2.1459999999999999 6.4359999999999999 6.4359999999999999 6.435999999999
  - 1:1: CT 0 0.19979998779296876 1.5397999877929687 1.5397999877929687 1.8677999877929687 1.8677999877929687 4.5197999877929691 5.4037999877929686 6.2877999877929689 8.0557999877929696 8.0557999877929696 8.05
  - 1:1: Gas CC 0 1431 2146 2146 2146 2146 2146 4291 4291 6436 6436 6436 6436 6436 8581 8581 8581 8581 10726 10726 10726 10726 12156 12156 12156
  - 1:1: Frame CT 0 0 492 492 820 820 2588 2588 2588 4356 4356 4356 4356 4356 4356 4356 4356 4356 4356 4356 4356 4356 4356 4356 4798
  - 1:1: RICE 0 0 0 0 0 0 0 0 0 0 36 36 36 36 36 36 36 36 36 36 36 36 36 36 36
  - 1:1: Gas CC 0 1431 2146 2146 2146 2146 2146 2146 2146 4291 4291 4291 4291 4291 4291 4291 4291 4291 6436 7151 7151 7151 8581 8581 8581
  - 1:1: Frame CT 0 0 492 492 820 820 2588 4356 4356 5240 5240 5240 5240 5240 5240 5240 5240 5240 5240 5240 5240 5240 5240 5240 5240
  - 1:1: Gas CC 0 1431 2146 2146 2146 2146 2146 2146 2146 6436 6436 6436 6436 6436 6436 6436 6436 6436 8581 8581 8581 8581 8581 10011 10011
  - 1:1: Frame CT 0 0 492 492 820 820 1704 2588 2588 2588 2588 2588 2588 2588 2588 2588 2588 2588 2588 2588 2588 2588 3251 3251 3251
  - 1:1: RICE 0 0 0 0 0 0 0 432 432 432 432 432 648 1080 1080 1080 1080 1080 1080 1080 1080 1116 1116 1116 1116
  - 1:1: Gas CC 0 1431 2146 2146 2146 2146 4291 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436
  - 1:1: Frame CT 0 0 492 492 820 820 3472 4356 5240 7008 7008 7008 7008 7008 7008 7008 7008 7008 7671 8555 8555 9439 10323 10323 11207
  - 1:1: RICE 0 0 0 0 0 0 0 0 0 0 0 0 0 0 36 36 36 36 36 36 36 36 36 252 252
  - 1:1: Gas CC 0 1431 2146 2146 2146 2146 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436
  - 1:1: Frame CT 0 0 492 492 820 820 1704 3472 4356 6124 6124 6124 6124 6124 6124 6124 6124 6124 6124 6124 7008 7008 8776 8776 9660
  - 1:1: RICE 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 108 108 108 108 108 108 108
  - 1:1: Gas CC 0 1431 2146 2146 2146 2146 4291 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436 6436
  - 1:1: Frame CT 0 0 492 492 820 820 2588 2588 2588 4356 4356 4356 4356 4356 4356 4356 4356 4356 5240 5240 5240 6124 6787 6787 7671
  - 1:1: RICE 0 0 0 0 0 0 0 0 0 648 648 648 648 1296 1296 1296 1296 1296 1296 1296 1296 1296 1296 1296 1296
  - 1:1: Gas CC 0 1431 2146 2146 2146 2146 2861 5006 5006 5006 5006 5006 5006 5006 5006 5006 5006 5006 5006 5006 5006 5006 5006 5006 5006
  - 1:1: Frame CT 0 0 492 492 820 820 820 820 820 2588 2588 2588 2588 2588 2588 2588 2588 2588 2588 3472 3472 3472 4356 4356 5240
  - 1:1: Gas CC 0 1431 2146 2146 2146 2146 2146 4291 4291 4291 4291 4291 4291 4291 4291 4291 4291 4291 4291 4291 4291 4291 4291 4291 4291
  - 1:1: Frame CT 0 0 492 492 820 820 820 820 820 2588 2588 2588 2588 2588 3030 3030 3030 3030 3030 3030 3030 3030 3914 3914 4577
  - 1:1: RICE 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 36 36 36 36 36 36 36

## Memphis Light, Gas and Water Division: Integrated Resource Plan (Siemens PTI report R108-20), case MLGW board report
Answer key: `plan Memphis Light, Gas and Water Division`.
- Document 1: https://www.mlgw.com/images/content/files/pdf/MLGW-IRP-Final-Report_Siemens-PTI_R108-20.pdf (read, 419 pages; text saved at scopes/us-tn/work/irp/mlgw/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:6, 1:7, 1:28, 1:47, 1:48, 1:56, 1:142, 1:148, 1:154, 1:170, 1:184, 1:195, 1:198, 1:202, 1:217, 1:243, 1:265, 1:267
- 120 lines name gas or oil with a megawatt figure. The first ones:
  - 1:12: Exhibit 55: Advanced Combined Cycle Capital Cost Forecast, 2018 $/kW ............................ 80
  - 1:12: Exhibit 56: Simple Cycle CT Capital Cost Forecast, 2018 $/kW ............................................ 81
  - 1:12: Exhibit 57: Supercritical Coal with CCS Capital Cost Forecast, 2018 $/kW ........................... 82
  - 1:13: Exhibit 71: Annual Henry Hub Natural Gas Forecast (2018 $/MMBtu)................................. 99
  - 1:13: Exhibit 73: Monthly Forecast Gas Basis to Henry Hub (2018 $/MMBtu)............................. 100
  - 1:13: Exhibit 89: Fault at New Allen 230 kV (2025 summer peak) – PV and C. Chapel CC [GEM: Allen Fossil Plant L100000104184]
  - 1:13: Exhibit 90: Fault at C. Chapel CC (2025 summer peak) – Bus Voltage [p.u.]. ..................... 127
  - 1:13: Exhibit 103: Natural Gas (Henry Hub) Price Distribution (2018 $/MMBtu) ........................... 152
  - 1:14: Exhibit 109: Advanced 2x1 Combined Cycle Capital Costs Distribution (2018 $/kW)............ 156
  - 1:14: Exhibit 110: Advanced Simple Cycle Frame CT Capital Costs Distribution (2018 $/kW) ........ 157
  - 1:22: • Natural gas prices increasing in real terms from current levels through 2039.
  - 1:25: Portfolio Final Gas Battery MISO Cap 950 MW 450 MW 237 MW 343 MW Weighted
  - 1:25: ID Portfolio Price 2039 2039 CC CC CT CT NPV
  - 1:25: The S3S1 LTCE from AURORA had one combustion turbine (CT) installed in 2039 in the
  - 1:25: with three combined cycle turbines (CCGTs) was being selected. So, we identified least
  - 1:26: requirement so one more CT was added mainly for capacity (S3S1_2CT in Exhibit 2) and
  - 1:26: consists of 3 CCGTs and no CT. This expansion plan was selected as Portfolio 4 for
  - 1:26: base. S3S5 did produce a unique expansion plan with only one CCGT and four CTs in the
  - 1:27: As with Portfolio 7, one more CT was added in 2025 to ensure resource adequacy.
  - 1:27: this scenario, we did not offer the option to build any CT units to see if any BESS will be
  - 1:27: When CTs were not offered as options, 475 MW of BESS were selected, which is equal
  - 1:27: to the capacity of 2 CTs (S3S6_N). However, due to the relatively high capital cost of
  - 1:27: preferred option. In addition to the above BESS also provides local reserves and peaking service that the
  - 1:28: ID Portfolio 2039 2039 CC CC CT
  - 1:29: of 2,579 MW for cases with strong local generation (e.g. 3 CCGTs + 1 CT), to a maximum

## Plan cases not in the plan list

- tva-irp-2026: TVA Final 2026 Integrated Resource Plan, approved by the Board in August 2026 (plan, environmental impact statement, data tables)

## Corrections for the US IRPs tab

- TVA: The US IRPs tab still says the 2025 plan was never finalized and the Board was expected to vote in May 2026. The Board approved the Final 2026 plan on August 20, 2026: 11 to 32 GW of new capacity needed through 2040, with gas and storage recommended first and nuclear for the long term. The August 2026 budget funds about 4,120 MW of TVA-owned new generation and the May 2026 meeting affirmed 3,770 MW under construction. GEM holds four placeholder stations for this plan (TVA 2026 IRP power station 1 to 4: 1,430, 1,430, 884 and 2,145 MW). The 2026 plan reverses the planned retirement of Kingston and Cumberland coal units (February 2026 supplemental statements). Update the tab row and its notes to the 2026 plan..

