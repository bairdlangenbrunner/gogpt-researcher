## Integrated resource plans for Indiana (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

Regulator pages for the state: https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans/

### AES Indiana (Indianapolis Power & Light) (2025 Draft IRP, draft)

Plan files: https://www.aesindiana.com/integrated-resource-plan
Where to look in the file: See 2025 IRP Non-Technical Summary and 2025 IRP Public Report (Volume 1 of 3, p. 181-182, 171, 258) for details

Notes already on the tab, newest first:

- Q2 2026: Still under review. Added more units from the IRP (CT3 240 MW and two RICE units of 54 MW each).
- Q4 2025: AES Indiana's 2025 Integrated Resource Plan was submitted on October 31, 2025. Because of the rise of large-load customers including data centers, AES Indiana is presenting two preferred portfolios: 1. a no data center portfolio designed to service native load growth (no additonal gas generation proposed, DR and EE will be utilized); 2. a data center portfolio that will allow AES Indiana to serve data centers should they commit to locating within the AES service territory includes BSS and gas (up to 700 MW if a large-load customer is contracted) by 2032 plus two GTs of 240 MW each in 2034 and 2035. Potentially, 700 MW capacity can be installed by 2035 depending on the scenario (p.8, 10). According to RFP 2025 (issued in May 2025), AES envisions development of the two CCGT facilities at one or more of the following project sites: Petersburg, Eagle Valley, Harding Street. Added IRP plants. https://aesindianarfp.com/Portals/0/Documents/RFPDocuments/AES_Indiana_2025_Thermal_Requests_for_Proposals_20250521_Final.pdf

GEM plants in the state tied to this utility:

- AES Indiana 2025 IRP power station 1 (L100001062193): 1 unit(s), announced; matched by owner, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- AES Indiana 2025 IRP power station 2 (L100001082571): 1 unit(s), announced; matched by owner, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- AES Indiana 2025 IRP power station 3 (L100001082573): 1 unit(s), announced; matched by owner, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- AES Indiana 2025 IRP power station 4 (L100001083498): 1 unit(s), announced; matched by owner, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- AES Indiana 2025 IRP power station 5 (L100001083499): 1 unit(s), announced; matched by owner, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- AES Indiana 2025 IRP power station 6 (L100001083500): 1 unit(s), announced; matched by owner, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- Eagle Valley Station (L100000103883): 1 unit(s), operating; matched by owner; IRP box ticked on 0 of 1 units; no task of its own, compare it here
- Georgetown power station (L100000401563): 4 unit(s), operating; matched by owner; IRP box ticked on 0 of 4 units; no task of its own, compare it here
- Harding Street power station (L100000402014): 6 unit(s), operating; matched by owner; IRP box ticked on 0 of 6 units; no task of its own, compare it here
- Petersburg Generating Station (L100000103893): 2 unit(s), construction; matched by owner; IRP box ticked on 0 of 2 units; its own brief carries an IRP task

### Duke Energy Indiana (2024 IRP)

Plan files: https://www.duke-energy.com/home/products/indiana-integrated-resource-plan, https://www.in.gov/iurc/files/2024-Duke-Energy-Indiana-Integrated-Resource-Plan-Volume-I.pdf

Notes already on the tab, newest first:

- Released in November 2024. Changes to 3 plants (Preferred Portfolio): Edwardsport - conversion to gas by 2030, Cayuga - retirement of coal units 1 and 2 and construction of two CC gas units (719 MW each), Gibson - units 1 and 2 (co-firing gas up to 50%), retirement of units 3-5 and construction of a CC unit 1438 MW by 2032.

GEM plants in the state tied to this utility:

- Cayuga Generating Station (L100000103880): 3 unit(s), construction, operating; matched by owner, parent; IRP box ticked on 0 of 3 units; its own brief carries an IRP task
- Edwardsport power station (L100000103885): 3 unit(s), announced; matched by owner, parent; IRP box ticked on 0 of 3 units; its own brief carries an IRP task
- Gibson Generating Station (L100000103889): 1 unit(s), announced; matched by owner, parent; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- Henry County power station (L100000401876): 3 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 3 units; no task of its own, compare it here
- Noblesville power station (L100000401878): 1 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 1 units; no task of its own, compare it here
- Vermillion energy facility (L100000401550): 8 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 8 units; no task of its own, compare it here
- Wheatland generating facility (L100000401879): 4 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 4 units; no task of its own, compare it here

### Northern Indiana Public Service Company (NIPSCO) (2024 IRP (p.16))

Plan files: https://www.in.gov/iurc/files/NIPSCO-2024-Integrated-Resource-Plan-Document.pdf

Notes already on the tab, newest first:

- Q2 2026: 1. The maximum capacity of the new units at Schahfer power plant listed in the air permit application is significantly higher than the one mentioned in the 2024 IRP and various media sources: CC plant - 3,985 MW compared to 2,300 MW, and gas peaker GT - 708 MW compared to 400 MW. In addition to that, there are 3 peaker aeroderivative GTs planned - 152 MW in total. 2. "NIPSCO has submitted an 859 MW CCGT at NIPSCO’s Malden site (“Malden Project”) to the ERAS process, which will address a resource adequacy deficiency within LRZ 6 for dispatchable resources, as supported by NIPSCO with its 2024 IRP wherein NIPSCO anticipates up to 2,550-2,800 MW of additional load, for which the expedited review processes are necessary for resource adequacy to serve growing data center, advanced manufacturing, and other economic development project load requirements." I have reduced planned CC capacity 1,950 MW (IRP plant 1) by 859 MW.
- Q4 2025: Incudes a 400 MW gas peaker unit at Schahfer Generating Station. New resource additions (2025-2029) - above IURC approved projects: 2 resources planned only if new hyperscaler data center load is contracted (IRP assumes 2,600 MW of new load in total by 2030), including: Gas CCGT (1,285 MW); Gas Peaking (420 MW). New resource additions (2030-2034) - above IURC approved projects: 2 resources planned only if new hyperscaler data center load is contracted: Gas CCGT (1,950 MW); Gas Peaking (200 MW). In Sept. 2025, 2,300 MW CC project at Schahfer Generating Station was announced to serve data centers. Added 2 IRP plants.

GEM plants in the state tied to this utility:

- Malden Project power station (L100001083527): 1 unit(s), pre-construction; matched by owner; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- NIPSCO 2024 IRP power station 1 (L100001082563): 1 unit(s), announced; matched by owner, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- NIPSCO 2024 IRP power station 2 (L100001082564): 1 unit(s), announced; matched by owner, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- Schahfer Generating Station (L100000103896): 8 unit(s), operating, pre-construction; matched by owner; IRP box ticked on 6 of 8 units; its own brief carries an IRP task
- Sugar Creek power station (L100000402134): 1 unit(s), operating; matched by owner; IRP box ticked on 0 of 1 units; no task of its own, compare it here

### Indiana Michigan Power (AEP/I&M) (2024 IRP)

Plan files: https://www.indianamichiganpower.com/community/improving-our-community/projects/irp/, https://www.indianamichiganpower.com/lib/docs/community/projects/IM-irp/2025/IndMich_2024_IN_IRP_Report_032825.pdf

Notes already on the tab, newest first:

- Q2 2026: 1. In April 2026, I&M filed a CPCN with the IURC to acquire the Sycamore Riverside Energy Center. I&M anticipates a decision by the end of 2026 and, if approved, expects to take ownership of the facility in March 2029, once construction and commissioning are complete. The Company’s Preferred Portfolio (2024 IRP) included a total of 2,190 MW CTs by 2031. Sycamore will partially fill this identified need. 2. In Sept 2025, I&M filed an Expedited Generation resource Plan (EGR) with IURC - an accelerated procurement mechanism to act on what the 2024 IRP's preferred portfolio already identified — with the urgency driven by Amazon, Google, and other data center load coming into northeast Indiana faster than a standard IRP cycle could accommodate. In Dec 2025, the EGR Settlement (Cause No. 46301) was reached. It limits I&M to building or acquiring up to 1,650MW of new gas generation (instead of proposed 3,000 MW) and requires to withdraw proposals for new CC units under the Plan (in order to be built they will need individual CPCNs). The 2024 IRP was filed in late 2024 based on load forecasts developed earlier that year. By the time I&M filed the EGR Plan in September 2025, actual hyperscale customer contracts had materially exceeded the IRP's forecast. The IRP modeled the expected load growth; the EGR Plan reflects contracted load growth from Amazon, Google, and other hyperscalers that came in faster and larger than the IRP's base case. By the end of 2030, HSL customers are forecasted to represent approximately 60% of I&M's Indiana peak load, with peak demand growing from ~2,800 MW in 2024 to over 7,000 MW — and the EGR Plan is designed to procure resources to close that gap on an accelerated timeline. Added Indiana Michigan Power Company EGR Settlement power station. https://www.in.gov/iurc/files/ord_46301_012826.pdf
- Q4 2025: Submitted to IURC in March 2025. 690 MW of new GT capacity to be added in 2030 (at coal-fired Rockport power station - added Unit 3). The existing NGCT capacity will be 1500 MW in 2031 and NGCC capacity 4500 MW in 2031 in the preferred scenario (see Table 3 p. 11). "Existing NGCC/NGCT" in Table 3 refers to plants that I&M does not currently own but that are available for procurement through competitive RFPs — specifically third-party-owned NGCC facilities already built and operating in the PJM market that I&M could acquire or contract with.

GEM plants in the state tied to this utility:

- Indiana Michigan Power Company IRP EGR Settlement power station (L100001083480): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- Rockport Plant (L100000103895): 1 unit(s), announced; matched by owner, parent; IRP box ticked on 1 of 1 units; its own brief carries an IRP task

### CenterPoint Energy Indiana South (formerly Vectren South) (2025 Draft IRP, draft)

Plan files: https://www.centerpointenergy.com/en-us/business/services/integrated-resource-plan?sa=in

Notes already on the tab, newest first:

- Q2 2026: Still under review. In an April 2026 quarterly earnings call, Ben Vajello, CenterPoint Energy's vice president of investor relations and corporate planning, said the utility was in talks with a potential customer. https://www.yahoo.com/news/us/articles/data-centers-lot-energy-turn-093424770.html
- Q4 2025: Under review. Target Submission Date: December 5, 2025. The decision on conversion to gas of Unit 3 at F.B. Culley power station will be delayed until the next IRP. Preferred scenario: Units 5 and 6 at A.B. Brown power station might be converted into a CC mode in 2035 to replace Culley 3 with the total capacity of 850 MW (October 23, 2025 presentation).

GEM plants in the state tied to this utility:

- A. B. Brown power station (L100000103878): 6 unit(s), announced, operating; matched by operator, owner, parent; IRP box ticked on 2 of 6 units; its own brief carries an IRP task
- F. B. Culley power station (L100000103886): 1 unit(s), shelved; matched by owner, parent; IRP box ticked on 0 of 1 units; its own brief carries an IRP task

### Hoosier Energy Rural Electric Cooperative (2023 IRP)

Plan files: https://www.in.gov/iurc/files/HoosierEnergy_IntegratedResourcePlan-Volume1-040124.pdf

Notes already on the tab, newest first:

- Q2 2026: The compnay is planing to build a gas unit at Merom power station in 2029 (515 MW), but is not an IRP project. The 2026 Annual Meeting centered on the theme "Bold Moves, Cooperative Priorities," with discussions covering data center demand, energy affordability, and the restart of Palisades NPP and the future of small modular reactors. No new plant announcements were made at the meeting, but Hoosier Energy signaled continued focus on capacity expansion to serve data center load growth in its territory.
- Q4 2025: Submitted in April 2024. Capacity additions in 2029, 2036 and 2040.

GEM plants in the state tied to this utility:

- Hoosier Energy 2023 IRP power station 1 (L100001062351): 1 unit(s), announced; matched by owner, parent; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- Hoosier Energy 2023 IRP power station 2 (L100001062352): 1 unit(s), announced; matched by owner, parent; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- Hoosier Energy 2023 IRP power station 3 (L100001062353): 1 unit(s), announced; matched by owner, parent; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- Hoosier Energy 2023 IRP power station 4 (L100001062354): 1 unit(s), announced; matched by owner, parent; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- Lawrence County Station (L100000401562): 6 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 6 units; no task of its own, compare it here
- St Joseph energy center (L100000402303): 2 unit(s), cancelled, operating; matched by parent; IRP box ticked on 0 of 2 units; no task of its own, compare it here
- Worthington Generation power station (L100000402005): 4 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 4 units; no task of its own, compare it here

### Wabash Valley Power Association (WVPA) (2023 IRP)

Plan files: https://www.in.gov/iurc/files/WVPA-2023-Integrated-Resource-Plan-Redacted.pdf

Notes already on the tab, newest first:

- Q2 2026: WVPA's 360 MW IRP need was satisfied by its 50% ownership share of the 720 MW St. Joseph Energy Center, finalized in March 2025.
- Q4 2025: IRP submitted in May 2024. See p.113 for Preferred Resource Plan. The long-term expansion planning model chooses to purchase a 360 MW combined cycle plant in the first quarter of 2025. Gas generation expansion: CC 200 MW in 2024 and CC 250 MW in 2038. Nameplate capacity of the units is in the IRP Technical Appendix p.3.

GEM plants in the state tied to this utility:

- St Joseph energy center (L100000402303): 2 unit(s), cancelled, operating; matched by parent; IRP box ticked on 0 of 2 units; no task of its own, compare it here
- Vermillion energy facility (L100000401550): 8 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 8 units; no task of its own, compare it here
- Wabash River Generating Station (L100000103899): 1 unit(s), operating; matched by owner, parent; IRP box ticked on 0 of 1 units; no task of its own, compare it here
- WVPA 2023 IRP power station 1 (L100001062359): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- WVPA 2023 IRP power station 2 (L100001062360): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task

### Indiana Municipal Power Agency (IMPA) (2023 IRP)

Plan files: https://www.impa.com/integrated-resource-plans/

Notes already on the tab, newest first:

- Submitted in February 2024. See p. 2-15 for IRP Expansion Plan - Preferred Plan

GEM plants in the state tied to this utility:

- Anderson power station (L100000402012): 2 unit(s), operating, pre-construction; matched by owner, parent; IRP box ticked on 1 of 2 units; its own brief carries an IRP task
- IMPA 2023 IRP power station 2 (L100001062401): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- IMPA 2023 IRP power station 3 (L100001083504): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task
- IMPA 2023 IRP power station 4 (L100001083505): 1 unit(s), announced; matched by owner, parent, plant name; IRP box ticked on 1 of 1 units; its own brief carries an IRP task

Units with the IRP box ticked that no utility row above matched:

- Sycamore Riverside Energy Center (L100001023645), unit 1, pre-construction, owners: Invenergy LLC [100%]
- Sycamore Riverside Energy Center (L100001023645), unit 2, pre-construction, owners: Invenergy LLC [100%]
- Sycamore Riverside Energy Center (L100001023645), unit 3, pre-construction, owners: Invenergy LLC [100%]
- Sycamore Riverside Energy Center (L100001023645), unit 4, pre-construction, owners: Invenergy LLC [100%]

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-in

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## Duke Energy Indiana, LLC: 2024 IRP, case 46155
Answer key: `plan Duke Energy Indiana, LLC`.
- Document 1: https://www.in.gov/dA/ebd4c7b201/2024-Duke-Energy-Indiana-Integrated-Resource-Plan-Volume-I.pdf?language_id=1 (read, 548 pages; text saved at scopes/us-in/work/irp/duke-indiana/1.txt)
- Document 2: https://www.in.gov/dA/dbc008e077/2024-IRP-Attachments-Volume-II.pdf?language_id=1 (read, 663 pages; text saved at scopes/us-in/work/irp/duke-indiana/2.txt)
- Document 3: https://www.in.gov/dA/2417607447/2024-dei-irp-executive-summary.pdf?language_id=1 (read, 20 pages; text saved at scopes/us-in/work/irp/duke-indiana/3.txt)
- A newer plan may exist. Check: https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans mentions a 2025 plan; https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans mentions a 2026 plan
- Pages that name the preferred or recommended plan (document:page): 1:2, 1:5, 1:6, 1:7, 1:13, 1:14, 1:19, 1:25, 1:38, 1:39, 1:40, 1:42, 1:44, 1:53, 1:54, 1:57, 1:93, 1:101, 1:121, 1:138, 1:139, 1:150, 1:151, 1:152, 1:153, 1:154, 1:155, 1:156, 1:159, 1:160
- 641 lines name gas or oil with a megawatt figure. The first ones:
  - 1:6: gas, and battery energy storage assets. Figure 1 hours, or 29,500,000 megawatt-hours (“MWh”),
  - 1:7: Edwardsport IGCC is converted to natural gas fuel by 2030 and included with gas for both energy and capacity in 2044. [GEM: Edwardsport power station L100000103885]
  - 1:10: Note: Natural gas (“NG”) conversion involves modifying existing infrastructure to use 100% natural gas fuel instead of
  - 1:14: flexible, equally reliable natural gas baseload deadline for CAA Section 111(d). In this window,
  - 1:14: with affordability top of mind. The Company has combined cycle generation, nearly 500 MW of solar,
  - 1:15: Additions 1x1 CC 1x1 CC 2x1 CC EE/DR Solar Battery
  - 1:16: Combined Cycle Generation at Cayuga cycle generators will add over 400 MW of flexible, [GEM: Cayuga Generating Station L100000103880]
  - 1:17: capability. Adding natural gas as a fuel option Similarly, the Company could delay action on
  - 1:17: addition to the natural gas upgrade, certain rule, the cost of new combined cycle generation to
  - 1:17: 2x1 combined cycle generator by 2032. times for new generation projects, preserving the
  - 1:18: options described herein. Duke Energy Indiana of deploying CCS at Edwardsport by 2032, and [GEM: Edwardsport power station L100000103885]
  - 1:18: value of which will continue to increase as with a natural gas conversion project at the plant.
  - 1:18: natural gas operations or the addition of carbon plant on coal would all make a reversal highly [GEM: Carbon Power Plant L100000104221]
  - 1:20: ■ 2024-2025: File CPCN for two Cayuga 1x1 CCs, 719 MW each, to be in-service by [GEM: Cayuga Generating Station L100000103880]
  - 1:20: ■ 2025–2026: File CPCN for Gibson 2x1 CC at 1,438 MW to be in-service by 2032, [GEM: Gibson Generating Station L100000103889]
  - 1:20: Conversion/ ■ 2025-2026: Complete Gibson 1-4 boiler studies for natural gas co-firing, conversion. [GEM: Gibson Generating Station L100000103889]
  - 1:20: ■ 2026-2027: Determination of Edwardsport natural gas conversion or CCS path and timing. [GEM: Edwardsport power station L100000103885]
  - 1:25: Gallagher coal plants, and replaced them with the dual-fuel Edwardsport integrated gasification [GEM: Edwardsport power station L100000103885, Gallagher Generating Station L100000103888]
  - 1:28: reliably replace aging coal sequestration (“CCS”)
  - 1:30: by the addition of flexible new natural gas generation. At the same time, the state of Indiana has placed
  - 1:34: natural gas generation to replace aging coal facilities,
  - 1:34: Fuel assurance includes natural gas pipeline build-out, firm
  - 1:50: • Existing coal and new natural gas generation facilities are regulated by EPA CAA Section 111
  - 1:50: Rule. In addition, existing natural gas combustion turbines are regulated by stringent
  - 1:52: level, the options include: (1) retirement by January 1, 2032, (2) conversion to 100% natural gas by

## Northern Indiana Public Service Company LLC: 2024 IRP, case 46172
Answer key: `plan Northern Indiana Public Service Company LLC`.
- Document 1: https://www.in.gov/dA/df7ab11f8e/NIPSCO-2024-Integrated-Resource-Plan-Document.pdf?language_id=1 (read, 359 pages; text saved at scopes/us-in/work/irp/nipsco/1.txt)
- Document 2: https://www.in.gov/dA/af53610b3b/NIPSCO-2024-IRP-Appendix-A.pdf?language_id=1 (read, 676 pages; text saved at scopes/us-in/work/irp/nipsco/2.txt)
- Document 3: https://www.in.gov/dA/1db517928f/NIPSCO-2024-IRP-Appendix-B.pdf?language_id=1 (read, 100 pages; text saved at scopes/us-in/work/irp/nipsco/3.txt)
- A newer plan may exist. Check: https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans mentions a 2025 plan; https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans mentions a 2026 plan
- Pages that name the preferred or recommended plan (document:page): 1:9, 1:15, 1:16, 1:25, 1:35, 1:36, 1:37, 1:38, 1:43, 1:46, 1:47, 1:48, 1:49, 1:52, 1:59, 1:282, 1:316, 1:317, 1:318, 1:319, 1:320, 1:321, 1:322, 1:323, 1:324, 1:325, 2:14, 2:29, 2:30, 2:41
- 389 lines name gas or oil with a megawatt figure. The first ones:
  - 1:12: NIPSCO also expects a new Gas Peaking resource to come
  - 1:13: GAS PEAKING 2027 PRE-
  - 1:13: R.M. SCHAHFER 722 MW + 155 MW COAL + NATURAL GAS JASPER [GEM: Schahfer Generating Station L100000103896]
  - 1:13: SUGAR CREEK 563 MW NATURAL GAS VIGO [GEM: Sugar Creek power station L100000402134]
  - 1:15: 400 MW gas peaker. Additionally, NIPSCO’s two vintage gas peaking units (Schahfer 16A/B) will also retire [GEM: Schahfer Generating Station L100000103896]
  - 1:15: in 2027, with the addition of the previously planned gas peaker at the Schahfer site. [GEM: Schahfer Generating Station L100000103896]
  - 1:16: load. These include new combined cycle gas
  - 1:17: • 400 MW gas peaker
  - 1:17: • To meet hyperscaler data center load with new gas CCGT and peaking resources
  - 1:17: • Gas CCGT (1,285 MW)
  - 1:17: • Gas Peaking (420 MW)
  - 1:17: • To meet hyperscaler data center load with new gas CCGT and peaking resources,
  - 1:17: • Gas CCGT (1,950 MW)
  - 1:17: • Gas Peaking (200 MW)
  - 1:18: • Carbon capture retrofits on any new CCGT units
  - 1:18: 2600MW DATA CENTER LOAD • Gas CCGT (1,950MW) 2600MW DATA CENTER LOAD
  - 1:18: • Gas CCGT (1,285MW) • Gas Peaking (200MW) • Solar (525MW)
  - 1:18: • Gas Peaking (420MW) • CCGT Retrofits - CCUS
  - 1:18: • 400MW Gas Peaker • Add additional
  - 1:18: ~900MW of storage data center load and gas
  - 1:18: dependent on file MISO peaking investment as
  - 1:18: capture; Nuclear ~400MW Gas Peaker
  - 1:22: 4.2.3 Electric Generation Gas Supply Request for Proposal Process ......115
  - 1:33: in-service between now and 2028: ~1,700 of renewable projects and the 400 MW gas peaker.
  - 1:33: Additionally, NIPSCO’s two vintage gas peaking units (Schahfer 16A/B) will also retire in 2027, [GEM: Schahfer Generating Station L100000103896]

## AES Indiana (Indianapolis Power & Light Company): 2025 IRP, case 46317
Answer key: `plan AES Indiana (Indianapolis Power & Light Company)`.
- Document 1: https://www.in.gov/dA/49575773ca/IPL-2025-IRP-Vol-I.pdf?language_id=1 (read, 283 pages; text saved at scopes/us-in/work/irp/aes-indiana/1.txt)
- Document 2: https://www.in.gov/dA/db47838a54/IPL-2025-IRP-Vol-II.pdf?language_id=1 (read, 456 pages; text saved at scopes/us-in/work/irp/aes-indiana/2.txt)
- Document 3: https://www.in.gov/dA/74e4da5d60/IPL-2025-IRP-Vol-III.pdf?language_id=1 (read, 326 pages; text saved at scopes/us-in/work/irp/aes-indiana/3.txt)
- Document 4: https://www.in.gov/dA/c696fd65bb/2025-IRP-Non-Technical-Summary_Final.pdf?language_id=1 (read, 13 pages; text saved at scopes/us-in/work/irp/aes-indiana/4.txt)
- A newer plan may exist. Check: https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans mentions a 2026 plan
- Pages that name the preferred or recommended plan (document:page): 1:16, 1:17, 1:30, 1:261, 1:266, 2:6, 2:7, 2:12, 2:13, 2:358, 2:364, 2:435, 2:441, 4:4, 4:5, 4:10, 4:11
- 387 lines name gas or oil with a megawatt figure. The first ones:
  - 1:2: locates in our service territory, we will add up to 700 megawatts of natural gas and up to 820
  - 1:12: Figure 9-42: Gas Infrastructure Challenges Demand-Side Resource Selections .....................189
  - 1:12: Figure 9-61: Wind versus Natural Gas Energy in 2035............................................................201
  - 1:17: MW combined cycle by 2032, when data center load is modeled at about 1 GW.
  - 1:18: capacity factor limit on new combined-cycle units.
  - 1:20: No Data Gas Infrastructure Challenges $149 $162 $5,154 $10,161 21% 13% 8% 111% 90% 17% 18% $237 4% 146 766
  - 1:20: Low Data Gas Infrastructure Challenges $148 $153 $6,400 $13,047 21% 11% 10% 118% 98% 12% 15% $970 7% 177 777
  - 1:20: Mid Data Gas Infrastructure Challenges $139 $140 $8,220 $18,499 17% 10% 7% 117% 99% 11% 15% $1,217 6% 232 763
  - 1:20: High Data Gas Infrastructure Challenges $135 $133 $10,132 $24,032 14% 8% 7% 125% 109% 10% 14% $1,851 5% 292 770
  - 1:21: Gas Infrastructure Challenges 56 92 143 177 203 226
  - 1:21: Gas Infrastructure Challenges Storage 20 20 20 20 40
  - 1:21: Gas Infrastructure Challenges Solar 50 50 50 50 50
  - 1:21: Gas Infrastructure Challenges 56 92 143 177 203 226
  - 1:21: Gas Infrastructure Challenges 140 320 320 320 380
  - 1:21: Gas Infrastructure Challenges 700 700 700
  - 1:76: to natural gas (IURC Cause No. 46022), and to build an additional storage resource, Pike County
  - 1:76: For potential replacement resources, AES Indiana examined natural gas, wind, solar, solar plus
  - 1:77: result of the 2019 IRP. Units 3 and 4 are scheduled to be repowered to natural gas in 2026 as a
  - 1:77: Harding Street ST7 Combustion turbine 420 1973 2040 [GEM: Harding Street Station L100000103890, Harding Street power station L100000402014]
  - 1:79: Existing Gas CT Existing Wind Existing/Planned Solar
  - 1:82: Gas CCGT 94% 95% 85% 85%
  - 1:82: Gas CT 85% 85% 85% 85%
  - 1:82: Gas ST 75% 75% 75% 75%
  - 1:82: Oil 70% 70% 80% 80%
  - 1:87: modeled new generic CCGTs after AES Indiana’s Eagle Valley CCGT, a 2x1 configuration with [GEM: Eagle Valley Station L100000103883, Valley Power Plant L100000104279]

## Southern Indiana Gas and Electric Company d/b/a CenterPoint Energy Indiana South: 2025 IRP, case 46333
Answer key: `plan Southern Indiana Gas and Electric Company d/b/a CenterPoint Energy Indiana South`.
- Document 1: https://www.in.gov/iurc/files/CEIS_2025_IRP_Volume_1_of_2.pdf (read, 261 pages; text saved at scopes/us-in/work/irp/centerpoint-indiana-south/1.txt)
- Document 2: https://www.in.gov/iurc/files/CEIS_2025_IRP_Volume_2_of_2.pdf (read, 1150 pages; text saved at scopes/us-in/work/irp/centerpoint-indiana-south/2.txt)
- Document 3: https://www.in.gov/iurc/files/CEIS_2025_IRP-Non-Technical_Summary.pdf (read, 32 pages; text saved at scopes/us-in/work/irp/centerpoint-indiana-south/3.txt)
- A newer plan may exist. Check: https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans mentions a 2026 plan
- Pages that name the preferred or recommended plan (document:page): 1:5, 1:6, 1:10, 1:13, 1:16, 1:17, 1:18, 1:19, 1:20, 1:21, 1:22, 1:23, 1:33, 1:34, 1:35, 1:42, 1:45, 1:50, 1:51, 1:52, 1:54, 1:57, 1:62, 1:66, 1:69, 1:73, 1:126, 1:147, 1:148, 1:164
- 409 lines name gas or oil with a megawatt figure. The first ones:
  - 1:5: Convert F.B. Culley 3 to Natural Gas by 2035 .......................................... 152
  - 1:5: F.B. Culley 3 Gas Conversion with Renewables ...................................... 157
  - 1:6: Posey Solar and Two New CTs ................................................................ 189
  - 1:9: Figure 3-13 – Reference Case Natural Gas Price Forecast (2025$/MMBtu) .................................. 90
  - 1:10: Figure 4-10 – Convert F.B. Culley to Natural Gas by 2035 Results Dashboard ........................... 153
  - 1:10: Figure 4-15 – F.B. Culley 3 Gas Conversion with Renewables Results Dashboard ..................... 158
  - 1:11: Figure 8-41 – 1x1 J Class Unfired CCGT Capital Costs Alternate Scenarios (620 MW) ($/kW) 225
  - 1:13: d/b/a CenterPoint Energy Indiana South’s (“CEI conversion of F.B. Culley 3 from coal to natural gas,
  - 1:15: natural gas combustion turbines (~$287 million). A.B. to abandon this project in an effort to avoid additional
  - 1:15: considering near-term affordability within the context of the plan to convert F.B. Culley 3 to natural gas, to be
  - 1:16: converting F.B. Culley 3 to natural gas by 2030 with To maintain maximum flexibility
  - 1:19: new CTs to a CCGT by 2030 could save customers battery storage unit by the end of 2028. CEI South
  - 1:19: planned to convert F.B. Culley 3 to natural gas by 2027 by allowing F.B. Culley 3 to continue to run on coal,
  - 1:19: with a continued renewables build out. However, just allowing time to reevaluate if conversion to natural gas
  - 1:21: aggressive greenhouse gas regulation could The replacement of F.B. Culley 2 with a battery
  - 1:22: focusing on CEI South’s operations. a large natural gas combined cycle unit by 2032 to
  - 1:22: 2030s. Conversion of the new A.B. Brown CTs to a to accommodate a potential customer’s business
  - 1:24: A.B. Brown 3 80 Gas 1991 N/A 34
  - 1:24: A.B. Brown 4 80 Gas 2002 N/A 23
  - 1:25: These resources have been replaced with a diverse mix of wind, solar, energy efficiency, demand response, and gas
  - 1:26: storage, and natural gas resources to replace existing
  - 1:28: 3 coal unit, conversion of F.B. Culley 3 coal unit to natural gas, various
  - 1:28: other natural gas resources, conversion of A.B. Brown combustion turbines
  - 1:42: 147 MW Galesburg Wind (approved PPA), 150 MW MISO DLOL, EPA greenhouse gas regulations, cost of
  - 1:44: resources. Since that time two new quick start, fast ramping natural gas combustion

## Indiana Michigan Power Company: 2024 IRP (revised October 2025), case 46215
Answer key: `plan Indiana Michigan Power Company`.
- Document 1: https://www.in.gov/dA/312a6f3fe5/IndMich_2024-IN-IRP-Report-Revised_10.07.25.pdf?language_id=1 (read, 243 pages; text saved at scopes/us-in/work/irp/i-m/1.txt)
- Document 2: https://www.in.gov/dA/e0034768f4/IndMich_2024-IN-IRP-Appendix-1-Revised_100725.pdf?language_id=1 (read, 163 pages; text saved at scopes/us-in/work/irp/i-m/2.txt)
- Document 3: https://www.in.gov/dA/ad102be546/IndMich_2024-IN-IRP-Appendix-2_032825.pdf?language_id=1 (read, 1006 pages; text saved at scopes/us-in/work/irp/i-m/3.txt)
- Document 4: https://www.in.gov/dA/c7aad4fe43/IndMich_2024-IN-IRP-PUBLIC-REDACTED-Appendix-3_032825.pdf?language_id=1 (read, 15 pages; text saved at scopes/us-in/work/irp/i-m/4.txt)
- Document 5: https://www.in.gov/dA/477d385576/IndMich_2024-IN-IRP-Appendix-4_032825.pdf?language_id=1 (read, 320 pages; text saved at scopes/us-in/work/irp/i-m/5.txt)
- A newer plan may exist. Check: https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans mentions a 2026 plan
- Pages that name the preferred or recommended plan (document:page): 1:5, 1:6, 1:8, 1:9, 1:10, 1:15, 1:16, 1:18, 1:19, 1:23, 1:24, 1:25, 1:26, 1:27, 1:28, 1:32, 1:34, 1:35, 1:36, 1:37, 1:42, 1:75, 1:99, 1:138, 1:213, 1:215, 1:223, 1:224, 1:226, 1:227
- 395 lines name gas or oil with a megawatt figure. The first ones:
  - 1:9: Table 18. First Year New NGCC Operating Cost and Heat Rate Assumptions .............................................. 92
  - 1:21: Lawrenceburg Lawrenceburg, IN Gas 2028 2033/34 697 (4) [GEM: Lawrenceburg power station L100000401568]
  - 1:21: Montpelier West Poneto, IN Gas 2027 2033/34 172 (4) [GEM: Montpelier Electric generating station L100000402036]
  - 1:23: amounts of natural gas resources were selected to meet Indiana’s future capacity needs. This
  - 1:35: proposals (RFP). These supply-side resources include natural gas resources, renewable energy
  - 1:77: Lawrenceburg Lawrenceburg, IN Gas 2028 2033/34 697 (4) [GEM: Lawrenceburg power station L100000401568]
  - 1:77: Montpelier West Poneto, IN Gas 2027 2033/34 172 (4) [GEM: Montpelier Electric generating station L100000402036]
  - 1:84: new gas units and existing coal and gas steam sources. The rule relies on carbon capture and
  - 1:84: CO2 emissions from new gas turbines. The rule also offers early retirement of coal plants in lieu of
  - 1:95: Gas Combined Cycle 79% 80% 81% 83% 83% 85% 85% 84% 82%
  - 1:95: Gas Combustion Turbine 61% 63% 66% 68% 70% 71% 74% 76% 78%
  - 1:96: Diesel Utility 0.84 0.98 1.01 1.04 1.05
  - 1:96: Gas Combined Cycle 0.60 0.98 1.01 1.05 1.08
  - 1:96: Gas Combustion Turbine 0.47 0.92 1.04 1.14 1.20
  - 1:96: Gas Combustion Turbine Dual 0.73 0.95 1.04 1.06 1.09
  - 1:102: New NG Combined Cycle (2x1) 2031 N/A 1,030 N/A
  - 1:102: New NG Combined Cycle (1x1) 2031 N/A 420 N/A
  - 1:102: New NG Combined Cycle w/ CCS 2035 N/A 380 N/A 3,800
  - 1:102: Existing NG Combined Cycle 2028 2031 1,800 3,600 5,400
  - 1:102: New Combustion Turbine 2030 N/A 920 920 6,670
  - 1:102: Combustion Turbines Aeroderivative 2031 N/A 330 N/A 1,320
  - 1:102: Existing NG Combustion Turbine 2028 2031 1,000 3,000 4,000
  - 1:103: Gas Combined Cycle 79% 80% 81% 83% 83% 85% 85% 84% 82%
  - 1:103: Gas Combustion Turbine 61% 63% 66% 68% 70% 71% 74% 76% 78%
  - 1:103: Gas Combustion Turbine 79% 79% 80% 80% 81% 82% 83% 83% 83%

## Hoosier Energy Rural Electric Cooperative, Inc.: 2026 IRP, case 46489
Answer key: `plan Hoosier Energy Rural Electric Cooperative, Inc.`.
- Document 1: https://iurc.portal.in.gov/_entity/sharepointdocumentlocation/b710c4b5-d5d6-f111-a05c-001dd80bcf22/bb9c6bba-fd52-45ad-8e64-a444aef13c39?file=HEIRPV-Part%201.pdf (read, 131 pages; text saved at scopes/us-in/work/irp/hoosier/1.txt)
- Document 2: https://iurc.portal.in.gov/_entity/sharepointdocumentlocation/d9270197-d9d6-f111-a05c-001dd80bcf22/bb9c6bba-fd52-45ad-8e64-a444aef13c39?file=HEIRPV-%20Part%202.pdf (read, 121 pages; text saved at scopes/us-in/work/irp/hoosier/2.txt)
- Document 3: https://iurc.portal.in.gov/_entity/sharepointdocumentlocation/9012a127-dbd6-f111-a05c-001dd80bcf22/bb9c6bba-fd52-45ad-8e64-a444aef13c39?file=HoosierEnergy_IntegratedResourcePlan_TechnicalAppendices_Volume2_103026.pdf (read, 278 pages; text saved at scopes/us-in/work/irp/hoosier/3.txt)
- Document 4: https://iurc.portal.in.gov/_entity/sharepointdocumentlocation/60ef514d-d3d6-f111-a05c-001dd80bcf22/bb9c6bba-fd52-45ad-8e64-a444aef13c39?file=HoosierEnergy_IntegratedResourcePlan_Petition_103026.pdf (read, 7 pages; text saved at scopes/us-in/work/irp/hoosier/4.txt)
- Pages that name the preferred or recommended plan (document:page): 1:5, 1:6, 1:8, 1:12, 1:15, 1:16, 2:48, 2:61, 2:62, 2:93, 2:98, 2:112, 2:114, 2:116, 2:118, 2:119, 3:6, 3:59
- 124 lines name gas or oil with a megawatt figure. The first ones:
  - 1:92: fuel types. Penetration ranged from 5% to 60% for natural gas, 30% to 63% for
  - 1:105: Natural Gas 19.6% 19.5% 20.4% 20.6% 21.5% 20.8%
  - 1:105: Propane/Bottled Gas 29.8% 29.5% 30.0% 29.8% 28.4% 28.0%
  - 1:105: (FT 2) Natural Gas Availability (Question 1) 2015 2017 2019 2021 2023 2025
  - 1:106: Propane/Bottled Gas 9.3% 9.8% 10.2% 10.8% 10.6% 10.9%
  - 1:107: Natural Gas 13.5% 14.3% 15.4% 15.4% 16.6% 15.7%
  - 1:107: Propane/Bottled Gas 10.8% 11.4% 11.9% 12.6% 12.6% 13.0%
  - 1:107: Natural Gas 13.3% 14.2% 15.3% 15.5% 16.6% 15.6%
  - 1:107: Propane/Bottled Gas 10.6% 11.1% 11.7% 12.6% 12.4% 12.8%
  - 1:108: LP/Bottled Gas/Propane NA NA 14.2% 13.2% 12.7% 12.9%
  - 1:109: •LP/Propane/Bottled Gas 8.0% 12.2% 16.2% 20.3% 22.8% 24.6%
  - 2:36: • Purchase of 220 MW of capacity from the Gibson City, Illinois CTs through a PPA. [GEM: Gibson City energy center L100000402074, Gibson Generating Station L100000103889]
  - 2:37: gas-fired capacity and 20 MW of renewable resource capacity.
  - 2:37: The Worthington facility comprises four General Electric LM6000 combustion turbines with a
  - 2:37: I 0,000 Btu per kWh, these units are more efficient than frame-type combustion turbines. Their
  - 2:37: LM6000 combustion turbines with a net summer capacity of 258 MW. Hoosier Energy owns two-
  - 2:37: Carlisle, Indiana. The facility began commercial operations in 2018 and features two Siemens gas
  - 2:37: by landfill methane gas. Hoosier Energy acquired the plant in November 201 l, refurbished it, and
  - 2:38: Holland Gas 336 308 204 326
  - 2:38: Worthington Gas 184 167 154 178
  - 2:38: Lawrence Gas 190 167 151 178 [GEM: Lawrence County Station L100000401562]
  - 2:38: St. Joseph Gas 360 353 270 270
  - 2:39: Earthrise - Gibson City Gas 2033 220 220 220 [GEM: Gibson City energy center L100000402074, Gibson Generating Station L100000103889]
  - 2:43: gas (GHG) emissions standards for new and existing fossil fuel-fired generating units.7 The rules
  - 2:53: of CTs include low capital costs, quick start capability, short construction time and somewhat high variable

## Indiana Municipal Power Agency: 2026 IRP
Answer key: `plan Indiana Municipal Power Agency`.
- Document 1: https://www.in.gov/iurc/files/2026%20IMPA%20IRP.pdf (read, 185 pages; text saved at scopes/us-in/work/irp/impa/1.txt)
- Document 2: https://www.in.gov/iurc/files/2026%20IMPA%20IRP%20Appendix%20Documents.pdf (read, 131 pages; text saved at scopes/us-in/work/irp/impa/2.txt)
- Pages that name the preferred or recommended plan (document:page): 1:60
- 80 lines name gas or oil with a megawatt figure. The first ones:
  - 1:7: Figure 20 Delivered Natural Gas and Market Implied Heat Rates ........................................................... 12-77
  - 1:7: Figure 40 Delivered Natural Gas and Market Implied Heat Rates – Trade Normalization .................. 13-104
  - 1:8: Figure 63 Macroeconomic Downdraft Delivered Natural Gas Prices and Market Implied Heat Rates 14-128
  - 1:8: Figure 83 Regional Growth Delivered Natural Gas Prices and Market Implied Heat Rates ................. 15-149
  - 1:10: the construction of a roughly 250 MW simple cycle combustion turbine. This filing was made on August 21,
  - 1:16: constraints requiring either conversion to natural gas co-firing by 2032 and retirement by 2039, or
  - 1:20: Convenience and Necessity (CPCN) for a new combustion turbine.
  - 1:45: situated to construct, own, and operate smaller generating facilities such as peaking plants, solar plants,
  - 1:45: and landfill gas plants, IMPA would expect to participate with others in the development of any new large
  - 1:50: hydrochloric acid for coal and oil-fired generating units greater than 25 MW. On December 27, 2018, the
  - 1:51: In May 2023, EPA proposed new regulations under the CAA that would establish greenhouse gas emission
  - 1:51: limits based on pollution control technology or lower-carbon fuels for new gas plants, existing gas plants
  - 1:51: and new natural gas-fired power plants that was designed to ensure that all coal-fired plants that plan to
  - 1:51: run beyond 2039 and all new baseload gas-fired plants control 90% of their carbon pollution by 2032 based
  - 1:51: performance standards (NSPS) regulating new combustion turbines. While these NSPS will apply to future
  - 1:51: fired power plants and proposed to rescind all remaining greenhouse gas emissions standards for power
  - 1:63: included: +25% Natural Gas Shock, -25% Natural Gas Shock, Extreme Weather Shock, +1 GW of data center
  - 1:65: limits were also placed on natural gas burning units. With the change in administration, new EPA
  - 1:65: Administrator Lee Zeldin has proposed to repeal all greenhouse gas emissions standards under Section 111
  - 1:66: (CCS) to make fossil fuel units viable, and with CCS adding a significant premium to overnight costs of new
  - 1:73: self-build combined cycle, which was modeled as a full 380 MW resource.
  - 1:79: As mentioned in the preface, IMPA was able to enter the MISO ERAS queue for its new combustion turbine
  - 1:80: accreditation for winter months. IMPA, with its dual fuel strategy at the new CT site, IMPA is expecting
  - 1:80: 2046. This is in addition to the retirement of Gibson (5). A combined cycle is built as the replacement [GEM: Gibson Generating Station L100000103889]
  - 1:81: (ICAP) of a combustion turbine. This sensitivity could also be viewed as the build requirement if IMPA was

## Wabash Valley Power Association, Inc.: 2023 IRP, case 46067
Answer key: `plan Wabash Valley Power Association, Inc.`.
- Document 1: https://www.in.gov/dA/1560d0abe2/WVPA-2023-Integrated-Resource-Plan-Redacted.pdf?language_id=1 (read, 164 pages; text saved at scopes/us-in/work/irp/wvpa/1.txt)
- Document 2: https://www.in.gov/dA/8a64fb26b2/WVPA-2023-Integrated-Resource-Plan-Technical-Appendix-Redacted.pdf?language_id=1 (read, 145 pages; text saved at scopes/us-in/work/irp/wvpa/2.txt)
- Document 3: https://www.in.gov/dA/7913fde689/WVPA-2023-Integrated-Resource-Plan-Executive-Summary.pdf?language_id=1 (read, 14 pages; text saved at scopes/us-in/work/irp/wvpa/3.txt)
- A newer plan may exist. Check: https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans mentions a 2025 plan; https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans mentions a 2026 plan
- The next plan was due 2026-11. Look for it before using this one.
- Pages that name the preferred or recommended plan (document:page): 1:7, 1:121, 1:122, 1:123, 1:125, 1:126, 1:127, 1:128, 1:131, 1:132, 1:133, 1:144, 1:155, 1:158, 1:160, 1:161, 3:10
- 106 lines name gas or oil with a megawatt figure. The first ones:
  - 1:30: owner. Holland Energy is an approximately 627 MW combined cycle
  - 1:30: generating facility comprised of two GE Frame 7FA combustion turbines, two
  - 1:30: equipped with SCRs and with large natural gas-fired duct burners to
  - 1:31: occurred in the spring of 2022, Wabash River Highland CT now has a capacity [GEM: Wabash River Generating Station L100000103899]
  - 1:31: combustion turbine is in Vigo County, Indiana.
  - 1:31: The Vermillion generating station consists of eight (80 MW) gas-fired GE [GEM: Vermillion energy facility L100000401550]
  - 1:31: two-thirds of the facility. Each of these gas-fired units has a summer capacity
  - 1:32: party purchases the MBtu landfill gas, converts it into pipeline quality
  - 1:32: Valley plans to convert the engine-generators at all three sites to run on
  - 1:35: Zimmerman Energy Landfill Gas 2039 5.6
  - 1:39: was converted from syngas to natural gas-fired.
  - 1:47: Residential customers are offered a rebate to install a new dual fuel air
  - 1:92: (AFUDC), for a new build simple cycle F-class 233 MW natural gas combustion
  - 1:92: The installed capital cost, including AFUDC, for a new build H-class combined cycle
  - 1:105: avoided cost for capacity approaches the incremental cost of a new peaking unit and
  - 1:112: 2024 Duke Indiana Unit Peaking PPA (50 MW)-
  - 1:120: overwhelmingly preferred selection. Furthermore, additional combined cycle units
  - 1:120: combined cycle and a combustion turbine being very close. With the added
  - 1:123: 2034-2037, 760 MW of generation is added to the WVPA portfolio; 360 MWs of NGCC
  - 1:123: All coal is retired, and gas units are limited to 50% capacity factor after 2034. All
  - 1:125: plan chooses to purchase a 360 MW combined cycle plant in the first quarter of 2025
  - 1:128: MWs in 2030. Plus, the dispatchable availability of the combined cycle makes it a good
  - 1:137: retired, and gas units are limited to 50% capacity factor after 2034. EE, DR. EV and DG
  - 1:140: Natural Gas 50.2% 47.1% 47.8% 48.6%
  - 1:141: High Natural gas $94.9 $93.8 $94.6 $100.6

## Plan cases not in the plan list

- 45564: PETITION OF SOUTHERN INDIANA GAS AND ELECTRIC COMPANY d/b/a CENTERPOINT ENERGY INDIANA SOUTH (“CEI SOUTH”) FOR (1) ISSUANCE OF A CERTIFICATE OF PUBLIC CONVENIENCE AND NECESSITY PURSUANT TO IND. CODE CH. 8-1-8.5 FOR THE CONSTRUCTION OF TWO NATURAL GAS COMBUSTION TURBINES (“CTs”) PROVIDING APPROXIMATELY 460 MW OF BASELOAD CAPACITY (“CT PROJECT”); (2) APPROVAL OF ASSOCIATED RATEMAKING AND ACCOUNTING TREATMENT FOR THE CT PROJECT; (3) ISSUANCE OF A CERTIFICATE OF PUBLIC CONVENIENCE AND NECESSITY PURSUANT TO IND. CODE CH. 8-1-8.4 FOR COMPLIANCE PROJECTS TO MEET FEDERALLY MANDATED REQUIREMENTS (“COMPLIANCE PROJECTS”); (4) AUTHORITY TO TIMELY RECOVER 80% OF THE FEDERALLY MANDATED COSTS OF THE COMPLIANCE PROJECTS THROUGH CEI SOUTH’S ENVIRONMENTAL COST ADJUSTMENT MECHANISM (“ECA”); (5) AUTHORITY TO CREATE REGULATORY ASSETS TO RECORD (A) 20% OF THE FEDERALLY MANDATED COSTS OF THE COMPLIANCE PROJECTS AND (B) POST-INSERVICE CARRYING CHARGES, BOTH DEBT AND EQUITY, AND DEFERRED DEPRECIATION ASSOCIATED WITH THE CT PROJECT AND COMPLIANCE PROJECTS UNTIL SUCH COSTS ARE REFLECTED IN RETAIL ELECTRIC RATES; (6) IN THE EVENT THE CPCN IS NOT GRANTED OR THE CTS OTHERWISE ARE NOT PLACED IN SERVICE, AUTHORITY TO DEFER, AS A REGULATORY ASSET, COSTS INCURRED IN PLANNING PETITIONER’S 2019/2020 IRP AND PRESENTING THIS CASE FOR CONSIDERATION FOR FUTURE RECOVERY THROUGH RETAIL ELECTRIC RATES; (7) ONGOING REVIEW OF THE CT PROJECT; AND (8) AUTHORITY TO ESTABLISH DEPRECIATION RATES FOR THE CT PROJECT AND COMPLIANCE PROJECTS ALL UNDER IND. CODE §§ 8-1-2-6.7, 8-1-2-23, 8-1-8.4-1 ET SEQ., AND 8-1-8.5-1 ET SEQ.

## Corrections for the US IRPs tab

- AES Indiana (Indianapolis Power & Light): next plan due 2028-10.
- Duke Energy Indiana: next plan due 2027-11.
- Northern Indiana Public Service Company (NIPSCO): next plan due 2027-12.
- Indiana Michigan Power (AEP/I&M): next plan due 2027-03; The 1,520 MW Rockport energy center (IURC cause 46443, certificate petition filed 2026-07-20) and the EGR settlement (cause 46301) post-date the plan and are read in the commission harvest..
- CenterPoint Energy Indiana South (formerly Vectren South): next plan due 2028-12.
- Hoosier Energy Rural Electric Cooperative: the tab shows 2023 IRP, but the newest plan is the 2026 IRP, filed 2026-10-30 in case 46489 (https://iurc.portal.in.gov/_entity/sharepointdocumentlocation/b710c4b5-d5d6-f111-a05c-001dd80bcf22/bb9c6bba-fd52-45ad-8e64-a444aef13c39?file=HEIRPV-Part%201.pdf); next plan due 2029-10; The 2026 plan was filed after the 2023 plan that the four Hoosier Energy 2023 IRP placeholder plants in GEM came from. Appendices F to I are Excel workbooks in the case filings..
- Wabash Valley Power Association (WVPA): next plan due 2026-11; A plan is due on the three-year cycle in late 2026; none was found by December 10, 2026. WVPA filed a certificate petition on 2026-11-25 (cause 46505), read in the commission harvest..
- Indiana Municipal Power Agency (IMPA): the tab shows 2023 IRP, but the newest plan is the 2026 IRP, filed 2026 (https://www.in.gov/iurc/files/2026%20IMPA%20IRP.pdf); next plan due 2029; The commission page carries a 2026 IMPA plan; the placeholders in GEM are named 2023 IRP. IMPA's certificate case is cause 46395 (filed 2026-04-22). The filing date comes from the portal case list; confirm it..

