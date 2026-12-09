## Integrated resource plans for California (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### California Public Utilities Comission (CPUC) (2024-2026 IRP Cycle Events and Materials)

Plan files: https://www.cpuc.ca.gov/industries-and-topics/electrical-energy/electric-power-procurement/long-term-procurement-planning/2024-26-irp-cycle-events-and-materials
Updated IRP column: https://www.cpuc.ca.gov/news-and-updates/all-news/cpuc-advances-clean-and-affordable-electricity-with-new-procurement-decision

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

### California Public Utilities Comission (CPUC) (Inputs and Assumptions)

Plan files: https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/energy-division/documents/integrated-resource-plan-and-long-term-procurement-plan-irp-ltpp/2024-2026-irp-cycle-events-and-materials/2025_draft_inputs_and_assumptions_doc_20250220.pdf

Notes already on the tab, newest first:

- California doesn’t have utility-by-utility IRPs like the Midwest, it has the CPUC’s 2024-26 IRP cycle (R.20-05-003), which just put out 2025-26 transmission/portfolio assumptions. Those portfolios still carry some existing gas forward to 2045

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-ca

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## Pacific Gas and Electric: 2026 Integrated Resource Procurement Plan (individual plan, public version), case R.25-06-019
Answer key: `plan Pacific Gas and Electric`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Southern California Edison: 2026 Integrated Resource Plan (public version), case R.25-06-019
Answer key: `plan Southern California Edison`.
- Document 1: https://docs.cpuc.ca.gov/PublishedDocs/Efile/G000/M613/K859/613859311.PDF (read, 199 pages; text saved at scopes/us-ca/work/irp/sce/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:78, 1:142
- 31 lines name gas or oil with a megawatt figure. The first ones:
  - 1:43: • New generation (gas on: considering investment decisions. Although
  - 1:43: and renewables) • New generation (gas SCE did not use all functionalities in this
  - 1:69: gas resources provide optionality: while the portfolio could support the retirement of up to 5 GW
  - 1:69: of gas resources in 2035 and 8 GW in 2045 under modeled assumptions, retaining some or all of
  - 1:100: include any new natural gas resources, but does assume SCE will contract with its bundled load
  - 1:106: While SCE’s Conforming Bundled Portfolio does not include new natural gas generation,
  - 1:108: energy storage, with no proposed new natural gas generation. This transition away from fossil-
  - 1:113: For example, programs that replace fossil fuel vehicles with electric vehicles or natural gas
  - 1:129: contracts returned to the pool and valued at new‑build costs of the same class. For natural gas,
  - 1:167: 003, pursuant to AB 209 (2022), allocated $280 million from the Greenhouse Gas Reduction
  - 1:170: resources and SCE is not proposing to develop any new natural gas generation or recontract with
  - 1:171: customers to convert to electric from gas the IEPR load forecast used in SCE’s IRP
  - 1:189: AES Alamitos Energy, LLC 690 North Studebaker Road, Long Beach, CA, 90803 674.7 Gas Fired 23 Long Beach [GEM: Alamitos energy center L100000402390]
  - 1:189: Blythe Energy Center 385 N Buck Blvd, Blythe, CA, 92225 493.63 Combined Cycle 1 Unincorporated Riverside County area [GEM: Blythe Energy power station L100000401701]
  - 1:189: Delta Energy Center Aggregate 1200 Arcy Ln, Pittsburg, CA, 94565 124.63 Combined Cycle 15 Pittsburg [GEM: Delta energy center L100000401845]
  - 1:189: El Segundo Energy Center 5/6 301 Vista Del Mar, El Segundo, CA, 90245 548.62 Combined Cycle 38 Hawthorne [GEM: El Segundo energy center L100000401543]
  - 1:189: El Segundo Energy Center 7/8 301 Vista Del Mar, El Segundo, CA, 90245 516.48 Combined Cycle 38 Hawthorne [GEM: El Segundo energy center L100000401543]
  - 1:189: Kern River Cogeneration Co. Unit 3 1546 China Grade Loop, Bakersfield, CA, 93306 25 Combustion Turbine 15 Bakersfield [GEM: Kern River cogeneration power station L100000402439]
  - 1:189: La Paloma Generating Plant Unit #1 1760 Skyline Rd, McKittrick, CA, 93251 258.85 Combined Cycle 1 Unincorporated Kern County area [GEM: La Paloma generating plant L100000401841]
  - 1:189: La Paloma Generating Plant Unit #3 1760 Skyline Rd, McKittrick, CA, 93251 256.15 Combined Cycle 1 Unincorporated Kern County area [GEM: La Paloma generating plant L100000401841]
  - 1:189: Malburg Generating Station 4963 S Soto S, Vernon, CA, 90058 85 Combined Cycle 302 Los Angeles [GEM: Malburg power station L100000401525]
  - 1:189: Marsh Landing 3 3201 Wilbur Ave, Antioch, CA, 94509 402.45 Combustion Turbine 9 Antioch [GEM: Marsh Landing generating station L100000402077]
  - 1:189: Mountain View, Unit 3 2492 W San Bernardino Ave, Redlands, CA, 92374 555 Gas Fired 48 San Bernandino and San Manuel Reservation
  - 1:189: Mountain View, Unit 4 2492 W San Bernardino Ave, Redlands, CA, 92374 555 Gas Fired 48 San Bernandino and San Manuel Reservation
  - 1:189: Sycamore Cogeneration Unit 2 1546 China Grade Loop, Bakersfield, CA, 93308 50 Combustion Turbine 15 Bakersfield [GEM: Sycamore cogeneration power station L100000402443]

## San Diego Gas and Electric: 2026 Individual Integrated Resource Plan (public version), case R.25-06-019
Answer key: `plan San Diego Gas and Electric`.
- Document 1: https://www.sdge.com/sites/default/files/regulatory/PUBLICREDACTED_R2506019%20SDGE%202026%20Individual%20IRP%20Plan.pdf (read, 113 pages; text saved at scopes/us-ca/work/irp/sdg-e/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:78
- 6 lines name gas or oil with a megawatt figure. The first ones:
  - 1:43: greenhouse gas emissions reductions of 40 percent from 1990 levels by 2030
  - 1:44: R.24-01-017, San Diego Gas & Electric Company (U 902 E), Draft 2026 Renewables Portfolio
  - 1:51: If the LSE’s Preferred Conforming Portfolio includes new natural gas resources or
  - 1:51: Conforming Portfolio does not include new natural gas resources or the recontracting of existing
  - 1:73: peaking resources. In addition, emerging LDES technologies may utilize battery chemistries and
  - 1:97: A.19-11-003, Monthly Report of San Diego Gas & Electric Company (U 902 M) on Low-Income

## Los Angeles Department of Water and Power: LA100 Plan (formerly the Power Strategic Long-Term Resource Plan)
Answer key: `plan Los Angeles Department of Water and Power`.
- Document 1: https://www.ladwp.com/sites/default/files/2026-06/LA100%20Planr.pdf (read, 667 pages; text saved at scopes/us-ca/work/irp/ladwp/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:39
- 98 lines name gas or oil with a megawatt figure. The first ones:
  - 1:2: complete coal retirement by 2025 and full natural gas phaseout or conversion by 2035. It is
  - 1:24: gas at 32.4%, nuclear at 13.9%, coal at 10.3%, and large hydro at 3.9%.
  - 1:24: generation, adding more efficient gas generation, expanding energy efficiency, and
  - 1:41:  No In-Basin Combustion: Replaces in-basin hydrogen combustion turbines with
  - 1:46: other firm renewables. Coal is retired by 2025, and natural gas units are retired or converted to
  - 1:46: retired by 2025, and all natural gas generation is retired or converted to green hydrogen
  - 1:47: carbon-free resources, reaching 100% by 2035. Coal is retired by 2025, and natural gas is phased out
  - 1:51: 2025 to 2035 as LADWP phases out coal and natural gas under the LA100 Pathway, reaching zero in
  - 1:51: 2025 to zero by 2035, driven by retiring coal, reducing fossil gas, expanding renewables,
  - 1:91: electrification measures (e.g., converting from gas to electric water heating) are
  - 1:96: with the construction of a new combined-cycle generating unit located at the
  - 1:98: natural gas or green hydrogen generating facility will be sufficient to replace IPP’s
  - 1:98: capacity. The goal of converting IPP from a coal-fired to combined-cycle natural gas or
  - 1:98: combined-cycle natural gas generating units totaling 840 MW. The flexible capacity from
  - 1:127: To replace green hydrogen-fueled combustion turbines, the sensitivity models the
  - 1:128: planned hydrogen-fueled combustion turbines within the LA Basin. This could result
  - 1:151: 2-5). This pattern occurs due to a predicted rapid increase in gas rates after 2030. The
  - 1:158: savings due to reduced natural gas cooling loads. However, after 2035, growing
  - 1:204: 1 and 2, which are conventional natural-gas-fired steam boiler generators, to be replaced
  - 1:205: relatively new combined-cycle generation unit at LADWP’s Haynes Generating Station, [GEM: Haynes power station L100000402052]
  - 1:213: proposed hydrogen-ready combined cycle to four non-combustion alternatives. Key
  - 1:214: comparing the proposed hydrogen-ready combined cycle to fuel cells.
  - 1:220:  New Generation Technologies - LADWP believes that hydrogen-fueled gas
  - 1:246: logistics remain the same, involving retiring or repowering aging natural gas plants with
  - 1:247: generating units remain fueled by natural gas and are not converted to hydrogen. Table

## Los Angeles Department of Water and Power: 2023 Power Integrated Resource Plan (filing with the California Energy Commission), case 18-IRP-01
Answer key: `plan Los Angeles Department of Water and Power`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=254659 (read, 156 pages; text saved at scopes/us-ca/work/irp/ladwp/1.txt)
- A newer plan may exist. Check: https://efiling.energy.ca.gov/GetDocument.aspx?tn=262699 mentions a 2024 plan; https://efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=18-IRP-01 mentions a 2024 plan
- 24 lines name gas or oil with a megawatt figure. The first ones:
  - 1:12: coal‐fired generation, adding more efficient gas generation, expanding energy efficiency, and
  - 1:31: measures (e.g., converting from gas to electric water heating) are provided by the
  - 1:37: combined‐cycle natural gas generating units, initially capable of utilizing 30% green hydrogen
  - 1:51: The construction of new gas‐fired combustion turbines and combined‐cycle plants was
  - 1:75: diesel fueled trucks and gasoline powered cars with electric power. In addition, planned
  - 1:87: retail energy derived from electricity and natural gas end‐uses of double by 2030. The law also
  - 1:110: 73 MW each due to gas turbine wear. Units 12 and 13 have black start capability.
  - 1:111: Capacity of the combined cycle is reduced by 2 MW when Unit 4 is run in a 1+1
  - 1:152: 11a Harbor Natural Gas 403 403 403 403 403 403 403 403 188 188 188 188 188 188 188 188 188 188 188 188 188 188 188 188 [GEM: Harbor power station L100000402051]
  - 1:152: 11b Haynes Natural Gas 1,619 1,619 1,619 1,619 1,619 1,619 1,565 1,565 1,121 1,121 1,121 1,121 1,121 1,121 1,121 1,121 1,121 1,121 1,121 1,121 1,121 1,121 1,121 1,121 [GEM: Haynes power station L100000402052]
  - 1:152: 11c Scattergood Natural Gas 798 798 798 798 798 798 798 798 514 514 514 514 514 514 514 514 514 514 514 514 514 514 514 514 [GEM: Scattergood power station L100000402053]
  - 1:152: 11d Valley Natural Gas 558 558 558 558 558 558 558 558 558 558 558 558 558 558 558 558 558 558 558 558 558 558 558 558
  - 1:152: 11e Apex Natural Gas 500 500 500 500 500 500 500 500 500 500 500 500 500 500 500 500 500 500 500 500 500 500 500 500
  - 1:152: 11h New Thermal Natural Gas 0 0 0 0 0 0 0 346 346 346 346 346 346 346 346 346 346 346 346 346 346 346 346 346
  - 1:152: 11j IPP (New Units) Natural Gas 0 0 0 226 458 458 621 621 621 682 682 682 682 717 717 717 717 717 717 717 717 717 717 717
  - 1:152: 11n Cogen Natural Gas 43 43 43 43 43 43 43 43 43 43 43 43 43 43 43 43 43 43 43 43 43 43 43 43
  - 1:153: 12a Harbor Natural Gas 71,139 46,214 98,335 147,354 172,085 124,036 78,677 42,091 255,733 283,802 248,424 158,086 159,626 143,677 160,190 95,643 92,419 81,135 88,835 79,883 81,335 83,450 78,604 78,792 [GEM: Harbor power station L100000402051]
  - 1:153: 12b Haynes Natural Gas 213,433 221,134 317,141 582,286 647,261 986,422 838,368 537,806 1,264,886 1,379,137 1,264,994 832,951 876,047 831,538 975,074 655,328 680,875 623,931 708,394 678,069 660,659 679 [GEM: Haynes power station L100000402052]
  - 1:153: 12c Scattergood Natural Gas 2,230,069 2,190,889 2,033,342 2,222,382 2,353,531 2,203,147 2,079,962 1,538,633 1,203,543 1,151,640 1,264,890 1,289,041 1,202,857 1,226,911 1,375,674 1,352,487 1,246,927 1, [GEM: Scattergood power station L100000402053]
  - 1:153: 12d Valley Natural Gas 657,536 728,652 704,389 779,079 886,690 926,094 711,276 573,076 478,312 404,697 434,378 461,689 430,924 506,070 688,392 613,713 517,623 534,529 523,808 493,846 441,532 407,925 3
  - 1:153: 12e Apex Natural Gas 1,872,850 2,041,452 1,612,781 1,807,356 2,063,015 2,324,223 1,856,757 1,618,589 1,421,694 1,409,520 1,460,432 1,593,796 1,701,840 1,667,124 1,827,203 1,742,408 1,723,110 1,596,792
  - 1:153: 12h New Thermal Natural Gas 0 0 0 0 0 0 0 1,477,027 1,638,619 1,530,963 1,624,942 1,624,300 1,648,516 1,558,279 1,538,779 1,573,929 1,445,454 1,337,375 1,216,463 1,107,958 1,003,824 868,185 745,470 65
  - 1:153: 12j IPP (New Units) Natural Gas 0 0 0 1,474,660 2,983,821 2,874,176 4,185,684 4,273,119 3,154,293 2,576,194 2,682,767 2,848,518 2,866,843 2,557,476 1,568,277 1,623,888 1,497,118 1,384,237 1,227,154 1,
  - 1:153: 12n Cogen Natural Gas 169,940 169,940 170,410 169,940 169,940 169,940 170,410 169,940 169,940 169,940 170,410 169,940 169,940 169,940 170,410 169,940 169,940 169,940 170,410 169,940 169,940 169,940 17

## Sacramento Municipal Utility District: 2030 Zero Carbon Plan (adopted as the District's integrated resource plan), case 18-IRP-01
Answer key: `plan Sacramento Municipal Utility District`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=246077 (read, 146 pages; text saved at scopes/us-ca/work/irp/smud/1.txt)
- A newer plan may exist. Check: https://www.smud.org/-/media/Documents/Corporate/About-Us/Board-Meetings-and-Agendas/2026/Apr/2026-04-15_Exhibit-to-Agenda-Item-1.ashx mentions a 2026 plan
- 31 lines name gas or oil with a megawatt figure. The first ones:
  - 1:22: • Study strategic new technology options complementing the Natural Gas Generator
  - 1:24: road map to eliminate greenhouse gas emissions (GHG) from our power supply by 2030. It was
  - 1:26: renewable gas technologies will be needed. We’ll also need to increase investment in new clean
  - 1:27: Madison Gas & Electric 2050 Net zero GHG
  - 1:34: conversion from gas to electric equipment.
  - 1:34: conversion from gas to electric equipment.
  - 1:41: Since 2019 as part of our retrofits, we’ve replaced over 800 natural gas appliances with efficient
  - 1:49: Today, gas power plants are an important part of the reliable foundation of SMUD’s power
  - 1:60: Demand Response program and 30% to replace their gas appliances with electric.
  - 1:61: Repowering gas plants. Several, but not all groups, expressed support for repowering or re-
  - 1:62: biofuels in volumes that are sufficient to fully replace SMUD’s natural gas use.
  - 1:67: RNG, or renewable diesel or developing new technologies, such as carbon capture and long -
  - 1:78: Of particular interest, RNG can be used as direct replacement for the fossil natural gas we
  - 1:79: pipeline quality to replace fossil natural gas. RNG can be produced via biochemical means like
  - 1:79: replace natural gas. Refinement includes removing moisture, carbon dioxide and trace -level
  - 1:80: health contaminant emitted from gas plants. This is a new, high-pressure, oxy-fuel, supercritical
  - 1:81: of time. In this configuration, batteries can also be added to the peaking plants making the gas
  - 1:82: assessment in 2021. Carson Ice and Procter & Gamble will be converted to simple cycle
  - 1:86: from gas generators. However, by 2030, batteries may be a market option.
  - 1:87: also consider how to replace non-energy products provided by the gas plants such as, capacity,
  - 1:91: potential for this gas is about 270 MW. However, future study will be needed to identify these
  - 1:91: locations and assess the viability of collecting the gas.
  - 1:94: generated by natural gas in 2030. This does not mean that we can use the solar energy with
  - 1:96: Within our natural gas generation repurposing strategy, we identified the location of 400 MW of
  - 1:105: a 1-to-2-day turnaround on a heat pump water heater to replace an existing gas water heater

## Imperial Irrigation District: 2024 Integrated Resource Plan (2024 to 2045), case 18-IRP-01
Answer key: `plan Imperial Irrigation District`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=256047 (read, 164 pages; text saved at scopes/us-ca/work/irp/iid/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:4, 1:28
- 82 lines name gas or oil with a megawatt figure. The first ones:
  - 1:9: • Initial builds of RICE units and four-hour storage in 2027 (the earliest allowable build year for any
  - 1:10: 110 MW of RICE thermal units. These builds, especially the storage and thermal capacity, help IID to establish a
  - 1:11: New RICE Units (Amortized)
  - 1:16: The Baseline Scenario adds 113 MW of new RICE units, 465 MW of energy storage, 100 MW of wind, and 370
  - 1:16: new resources in 2024. The focus should be on the RICE units, new solar and wind projects, and storage. The
  - 1:21: Figure 16. SoCal Citygate Gas Forward price Forecast, 2024-2045......................................................................... 73
  - 1:27: profiles, power prices, gas prices, PPAs for renewables and storage, and new transmission infrastructure. As its
  - 1:34: El Centro 2 (Repower) El Centro, CA 1993 1x1 CC Dual Fuel 105.2 [GEM: El Centro power station L100000402010]
  - 1:34: El Centro 3 (Repower) El Centro, CA 2012 2x1 CC Natural Gas 120.2 [GEM: El Centro power station L100000402010]
  - 1:34: Yucca Steam Yuma, AZ 1959 Steam Natural Gas 74 [GEM: Yucca power station L100000401526]
  - 1:35: four General Electric MS-5000 (Frame 5) gas turbine units. Each unit has a summer operating capacity of about 21
  - 1:35: MW, depending on ambient air temperature8 as higher temperatures adversely affect gas turbine performance.
  - 1:35: 25, 1949 with a 20 MW dual-fuel capable steam unit coming online10. The El Centro plant has since been expanded [GEM: El Centro power station L100000402010]
  - 1:35: and, more recently, repowered. Unit 2 was added in 1952 and repowered in 1993 as a 1x1 combined-cycle with a
  - 1:35: in October 2012 as a 2x1 combined-cycle with a nameplate capacity of 152 MW (120 MW operating capacity).
  - 1:35: PD SPRINT NxGen combustion turbine generators with inlet air chiller coils and a zero liquid discharge (ZLD)
  - 1:35: 44 MW. Niland operates as a peaking generator, with an annual limit of 6,000 hours of operating time shared [GEM: Niland Gas Turbine Plant L100000402011]
  - 1:36: is black start capable. Unit 2 came online in 1980 and runs on diesel. Both units are Pratt & Whitney FT4C-3F gas
  - 1:36: turbines, each having a nameplate capacity of 26 MW and an operating capacity of 23 MW. Natural gas for the
  - 1:36: facility is supplied by a SoCal Gas transmission pipeline. Rockwood operates as peaking capacity within the IID
  - 1:36: capacity) and typically operates on natural gas supplied by the Yuma Lateral of TC Energy’s North Baja pipeline
  - 1:36: MW operating capacity) gas turbine which was put into service in December 1979. Running exclusively on diesel,
  - 1:53: 350 also requires greenhouse gas reductions of 40% below 1990 levels by 2030 and 80% by 2050 and imposes
  - 1:53: • AB 32 (2006) – Established a greenhouse gas emission reduction goal of 1990 levels by 2020.20 It also institutes
  - 1:53: greenhouse gas emissions by 2045 and to maintain net negative emissions thereafter.21

## Silicon Valley Power (City of Santa Clara): 2023 Integrated Resource Plan, case 18-IRP-01
Answer key: `plan Silicon Valley Power (City of Santa Clara)`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=256106 (read, 180 pages; text saved at scopes/us-ca/work/irp/svp/1.txt)
- 104 lines name gas or oil with a megawatt figure. The first ones:
  - 1:9: Figure 51. Natural Gas Price Forecast, 2022 $/MMBtu .............................................................................. 88
  - 1:14: includes the zero-emission fuel conversion of existing gas resources and other emerging technologies. The
  - 1:14: emerging technologies, such as building new hydrogen plants and converting existing gas plants to burn
  - 1:15: higher system cost. Furthermore, the cost of converting some of the existing gas resources to zero-
  - 1:18: The emerging technologies, such as building new hydrogen plants and converting existing gas
  - 1:25: H. Greenhouse Gas “requires POUs to adopt an IRP to ensure the utility meets, by 2030, Sections 6, 8,
  - 1:38: Ameresco Forward is a landfill gas generator located in Manteca, CA. Ameresco Vasco is a landfill gas
  - 1:39: In 2005, Santa Clara commissioned the Donald R. Von Raesfeld (DVR) natural gas combined cycle power
  - 1:39: plant located within the City of Santa Clara. DVR is a 122 MW nominal / 147 MW peaking generator. SVP
  - 1:39: In 2009, Santa Clara signed a PPA for the G2 landfill gas project in Wheatland, CA. G2 has a nameplate
  - 1:39: City of Santa Clara. Gianera consists of two dual-fuel (natural gas and fuel oil) combustion turbines, each
  - 1:42: NCPA owns and operates the Combustion Turbine Project Number One (CT 1) (the Combustion Turbine
  - 1:42: Project), originally consisting of five CT units, each nominally rated 25 MW. Two of the units are in the City
  - 1:42: NCPA owns and operates the Lodi Energy Center (LEC), a 302 MW natural gas-fired, combined-cycle power
  - 1:42: NCPA is planning a transition of natural gas units to hydrogen beginning with LEC’s conversion to a 45%
  - 1:47: of natural gas of 7,500 MMBtu daily (or 2,730,500 MMBtu annually) through December 31, 2012, and
  - 1:47: 12,500 MMBtu daily (or 4,562,500 MMBtu annually) thereafter until September 30, 2039. The Gas Supply
  - 1:55: in funding for the conversion of a natural gas boiler to an electric boiler at multifamily
  - 1:55: charger and an appliance converted from natural gas to electricity. A bonus incentive is
  - 1:81: The GHG constraint is enforced starting in 2030. Gas-fired thermal generators are assumed to generate
  - 1:81: 30 CARB, “Senate Bill 350 - Integrated Resource Planning Electricity Sector Greenhouse Gas Planning Targets: 2020 Update”
  - 1:82: 2 convert to renewable natural gas (RNG) in the Zero Emissions Scenario, the lifecycle carbon emissions
  - 1:85: Gas Plant converted to converted to
  - 1:85: *Gas plant conversions are discussed in Section 7.1.
  - 1:92: are allowed to be procured. These include new combined cycle gas turbines (CCGTs), CTs, and

## Glendale Water and Power: 2024 Integrated Resource Plan, case 18-IRP-01
Answer key: `plan Glendale Water and Power`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=256053 (NOT READ (status 200): read it by hand; text saved at scopes/us-ca/work/irp/gwp/1.txt)
- A newer plan may exist. Check: https://efiling.energy.ca.gov/GetDocument.aspx?tn=265877 mentions a 2024 plan
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Burbank Water and Power: 2024 Integrated Resource Plan, case 18-IRP-01
Answer key: `plan Burbank Water and Power`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253560 (read, 19 pages; text saved at scopes/us-ca/work/irp/bwp/1.txt)
- Document 2: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253561 (read, 17 pages; text saved at scopes/us-ca/work/irp/bwp/2.txt)
- Document 3: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253562 (read, 12 pages; text saved at scopes/us-ca/work/irp/bwp/3.txt)
- Document 4: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253563 (read, 43 pages; text saved at scopes/us-ca/work/irp/bwp/4.txt)
- Document 5: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253564 (read, 30 pages; text saved at scopes/us-ca/work/irp/bwp/5.txt)
- Document 6: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253565 (read, 39 pages; text saved at scopes/us-ca/work/irp/bwp/6.txt)
- Document 7: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253559 (read, 43 pages; text saved at scopes/us-ca/work/irp/bwp/7.txt)
- A newer plan may exist. Check: https://efiling.energy.ca.gov/GetDocument.aspx?tn=260490 mentions a 2024 plan; https://efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=18-IRP-01 mentions a 2024 plan
- 56 lines name gas or oil with a megawatt figure. The first ones:
  - 1:11: 2 Net Zero by 2030 natural gas could be secured for Magnolia and Lake One [GEM: Lake One power station L100000401780, Magnolia power project L100000401540]
  - 1:12: sources of renewable natural gas (RNG) made the "Net Zero by 2030" scenario significantly more
  - 1:16: conversion of IPP from coal to natural gas, the total capacity of IPP is decreasing from 1,800
  - 1:17: necessary to achieve the greenhouse gas reductions necessary to get BWP to its 2040 zero-
  - 1:17: and trucks be zero-emission post-2035 and the elimination of natural gas appliances, will
  - 2:8: customers to invest in the replacement of equipment that burns natural gas with more
  - 2:15: Magnolia Combined-Cycle Baseload & Load Following 75.6** / 244 2005 [GEM: Magnolia power plant L100000402322, Magnolia power project L100000401540]
  - 2:15: BWP is investigating options to replace Olive 1 & 2 with combustion turbines similar to Lake One, [GEM: Lake One power station L100000401780, Olive power station L100000401781]
  - 2:15: The Lake One unit is a 47 MW General Electric LM-6000 simple-cycle combustion turbine that [GEM: Lake One power station L100000401780]
  - 2:16: In 2002, BWP participated in the construction of combined-cycle generating plant that was built in
  - 2:16: how the plant recycles the waste heat from the combustion turbine by using it to boil water to
  - 3:3: Ameresco Chiquita Landfill Gas CT 10 1.7 11/23/2029 PPA Offtaker
  - 3:7: be retired and replaced with 840 MW of natural gas-fired capacity.
  - 3:7: gas (July 2025 to June 2027) Sales Contract for IPP coal)
  - 3:7: future conversion of the new natural gas-fired capacity at IPP to run on green hydrogen. The
  - 3:7: possible conversion of IPP to be fueled by hydrogen gas would represent an important opportunity
  - 3:8: In 2010, BWP began to receive almost 1.7 MW from the Ameresco Landfill Gas to Energy project
  - 3:8: pursuant to a long-term contract. This project produces energy by using landfill gas (methane)
  - 3:11: 2 Net Zero by 2030 natural gas could be secured for Magnolia and Lake One [GEM: Lake One power station L100000401780, Magnolia power project L100000401540]
  - 4:2: Intermountain is converted from coal to natural gas in mid-2025 which causes the capacity dip in
  - 4:3: All existing natural gas resources are converted to run on hydrogen in 2040. This is needed to
  - 4:3: for BWP. In addition to the natural gas-to-hydrogen conversions, new hydrogen-fueled combustion
  - 4:3: It will be important for new technologies, such as hydrogen-fueled turbines/engines, to come to
  - 4:3: ■ Natural Gas 126 126 154 154 154 154 154 154 154 154 154 154 154 154 154 154 154
  - 4:3: growth, lower market purchases, and lower CO2 emissions through lower gas generation. Post-2040

## Pasadena Water and Power: 2023 Power Integrated Resource Plan, case 18-IRP-01
Answer key: `plan Pasadena Water and Power`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253767-1 (read, 259 pages; text saved at scopes/us-ca/work/irp/pwp/1.txt)
- A newer plan may exist. Check: https://efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=18-IRP-01 mentions a 2024 plan
- 42 lines name gas or oil with a megawatt figure. The first ones:
  - 1:20: 50 MW of natural gas, which will then terminate mid-year in 2027. By 2031, the carbon-free scenarios showed that PWP
  - 1:24: historical peak load of approximately 320 MW. PWP has a portfolio of diverse resources including natural gas,
  - 1:24: hydroelectric, coal, nuclear, solar, wind, geothermal, and landfill gas. PWP owns natural gas-fired units at the Glenarm, a [GEM: Glenarm power station L100000401801]
  - 1:27: and oil, and approves licenses for hydroelectric projects. FERC oversees related environmental matters. In addition, FERC
  - 1:66: For 2023 through 2027, the 2023 IRP uses power and natural gas prices based on market quotes with a trade date of
  - 1:68: https://gasfoundation.org/2019/12/18/renewable-sources-of-natural-gas/
  - 1:68: https://gasfoundation.org/2019/12/18/renewable-sources-of-natural-gas/
  - 1:71: consists of City-owned natural gas generation and a variety of contracted energy, capacity, and renewable resources. In
  - 1:71: 2023, PWP’s portfolio included approximately 200 MW of City-owned natural gas generation and 247 MW of other
  - 1:71: IPP Natural Contracted 6/30/2027 Natural Gas 54 System, None
  - 1:71: Glenarm Owned Not Applicable Natural Gas – 197 System, Local, None [GEM: Glenarm power station L100000401801]
  - 1:72: Magnolia Contracted 7/1/2036 Natural Gas 14 System, Local, None [GEM: Magnolia power project L100000401540]
  - 1:72: Chiquita Contracted 11/22/2030 Landfill Gas 6 System, Local, PCC0
  - 1:72: Puente Hills Contracted 12/31/2030 Landfill Gas 10 System, Local, PCC1
  - 1:73: IPP will transition from coal-fired generation to natural gas-combined cycle in July 2025 and PWP has contracted for 54
  - 1:73: MW of the combined cycle output through the end of June 2027. The repowered facility will provide approximately 375
  - 1:74: 10.1.2. Natural Gas
  - 1:74: PWP both owns and contracts for a combined total of 264 MW of natural gas energy and capacity.
  - 1:74: PWP owns 197 MW of natural gas capacity from the Glenarm in Pasadena, which is comprised of four combustion turbines [GEM: Glenarm power station L100000401801]
  - 1:74: and one combined-cycle unit. These resources are located on the PWP-side of the Goodrich. Goodrich is PWP’s
  - 1:74: As mentioned above, PWP will begin receiving 54 MW of natural gas-fired generation output from IPP after its conversion
  - 1:74: 10.1.4. Landfill Gas
  - 1:74: PWP has contracted for 16 MW of landfill gas from the Puente Hills and Chiquita facilities. [GEM: Total Energy Facilities power station L100001048388]
  - 1:89: which is 16 MW. All but six use natural gas for the hydrogen source. 107 Fuel cells are an earlier stage generation
  - 1:103: renewable gas) is replaced with a system using electricity. Replacements under these programs are not yet committed,

## Riverside Public Utilities: 2023 Integrated Resource Plan, case 18-IRP-01
Answer key: `plan Riverside Public Utilities`.
- Document 1: https://RiversideCA.gov/utilities/sites/riversideca.gov.utilities/files/pdf/2023%20Riverside%20Public%20Utilties%20Integrated%20Resource%20Plan_Final.pdf (read, 329 pages; text saved at scopes/us-ca/work/irp/rpu/1.txt)
- Document 2: https://efiling.energy.ca.gov/GetDocument.aspx?tn=256831 (read, 330 pages; text saved at scopes/us-ca/work/irp/rpu/2.txt)
- 56 lines name gas or oil with a megawatt figure. The first ones:
  - 1:12: 16.3 Estimated Changes in Greenhouse Gas Emissions 16-19
  - 1:16: meet new regulatory mandates, particularly the need to achieve specific greenhouse gas (GHG)
  - 1:18: these with a single 840 MW combined cycle natural gas (CCNG) unit. This IPP “repowering project” will
  - 1:18: and secured to replace the final 64 MW of natural gas energy (ending after June 2027). Additionally, the
  - 1:56: IPP-CCNG Conversion Nat.gas, combined-cycle 66 Jun-2027 Entitlement/PPA
  - 1:56: Hoover Hydro, daily peaking 18-28 Sep-2067 PPA (SCPPA)
  - 1:57: plants by June 2025 and build a 875 MW Combined Cycle Natural Gas (CCNG) plant on the site. While
  - 1:59: Clearwater has a combined-cycle Pmax heat rate of 8,600 (Btu/kWh) and a net output of 28 [GEM: Clearwater Power Plant L100001048104]
  - 1:79: greenhouse gas (GHG) emissions to 1990 levels by calendar year 2020. On September 8, 2016, the
  - 1:82: beginning June 1, 2016, Southern California Gas Company (SoCalGas) implemented new Operational
  - 1:127: IPP NGCC-decking 0.00 63.69 186.58 109.51 0.00
  - 1:129: Total gas burns (MMBtu) 1,274,148 1,284,002 1,165,668 1,068,562 1,017,657
  - 1:130: Note that the factor of 10 for the NGas component is used to convert MMBtu natural gas amounts into
  - 1:136: Gas Burns + Net Hedge Cost or (Revenue) $ 6,276 $ 7,920 $ 7,785 $ 8,328 $ 7,243 $ 6,067
  - 1:138: Electricity Sector Greenhouse Gas Planning targets for 2030. Originally, the Electricity Sector’s overall
  - 1:141: • The IPP coal plant retires on June 30, 2025 and is replaced with a combined cycle natural gas
  - 1:145: 3, Riverside owns 258 MW of local natural gas generation assets that counts as local RA. Given the
  - 1:148: retired, and a new IPP natural gas plant begins operation.
  - 1:148: • RPU stops receiving the 64 MW capacity credit from the IPP natural gas plant in June 2027,
  - 1:150: MW natural gas combined cycle (NGCC) plant. When this occurs, RPU’s capacity credit from IPP will
  - 1:150: will exit the IPP NGCC plant and lose the 64 MW of capacity credit from its portfolio.
  - 1:161: reduction goals. Battery energy storage resources are considered as replacements for RPU’s gas-fired
  - 1:174: annual basis. By 2040, with all of its natural gas-fired generation retired, RPU achieves carbon
  - 1:199: standards will likely reduce and end the use of natural gas appliances in new homes.
  - 1:245: Other Indicators,” October 26, 2022. https://ww2.arb.ca.gov/sites/default/files/classic/cc/inventory/2000-

## Anaheim Public Utilities: 2023 Integrated Resource Plan, case 18-IRP-01
Answer key: `plan Anaheim Public Utilities`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=250613 (read, 209 pages; text saved at scopes/us-ca/work/irp/apu/1.txt)
- A newer plan may exist. Check: https://efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=18-IRP-01 mentions a 2024 plan
- Pages that name the preferred or recommended plan (document:page): 1:31, 1:32, 1:89
- 34 lines name gas or oil with a megawatt figure. The first ones:
  - 1:10: in greenhouse gas (GHG) emissions. In addition to reliability
  - 1:12: Upon the Intermountain Power Project (IPP) conversion to natural gas, which is scheduled for mid-2025,
  - 1:15: replace natural gas, and the Zero
  - 1:16: shutdown, fuel conversion, or “stranding,” of a reliable and efficient baseload natural gas resource Magnolia [GEM: Magnolia power project L100000401540]
  - 1:16: customers in addition to replacement renewable resources. The gradual reduction of the reliance of natural gas
  - 1:28: 2 Conversion to natural gas in 2025 11,866 Distribution Transformers
  - 1:29: natural gas energy efficiency savings statewide by 2030. In 2019, the passage of SB 100 increased the SB 350
  - 1:30: savings in the electricity and natural gas sector final end uses by 2030. The energy efficiency target
  - 1:34: electricity and natural gas end uses by 2030. Amended by SB 100
  - 1:35: September 27, Assembly Bill 32 (Núñez, Chapter 488, gas emissions levels in 1990 to be achieved by 2020. ARB shall adopt
  - 1:40: comprehensive plan outlines APU’s activities to meet a 60% RPS by 2030 and greenhouse gas (GHG) emission
  - 1:54: gas end uses by 2030.
  - 1:71: converted into a natural gas power plant in 2025, at which time APU will have divested itself of coal resources.
  - 1:72: 20 Table 1, POU 2030 GHG Emissions Targets, “Staff Report: Senate Bill 350 Integrated Resource Planning Electricity Sector Greenhouse Gas
  - 1:73: In summer 2025, IPP will be converted into a natural gas unit. By mid-summer 2027, APU will fully exit
  - 1:73: the IPP natural gas power plant. APU system emissions remain consistent between 2026 and 2030 except
  - 1:76: remaining baseload energy demand supplied by the natural gas and renewable generation facilities. The [GEM: Total Energy Facilities power station L100001048388]
  - 1:78: at both sites for onsite CCS implementation. In addition, the technology is costly, at $100 to
  - 1:84: increased even further in 2022 at an average of $91.60, along with natural gas
  - 1:90: 255 MW of natural gas and baseload renewable power plants located within the LA Basin Area.
  - 1:97: wholesale purchase is required after the natural gas plants are decommissioned in 2037 and 2041. The
  - 1:99: addition, resource dispatch and market prices are heavily influenced by gas prices.
  - 1:99: Two standard deviations were added to the expected gas price to develop the high gas price scenario.
  - 1:102: Costs start to decrease after APU exits the natural gas power plants. In 2041 and in 2042, the overall
  - 1:103: Portfolio. When the natural gas price is two standard deviations higher than expected through 2042,

## Turlock Irrigation District: 2023 Integrated Resource Plan (2024 to 2030), case 18-IRP-01
Answer key: `plan Turlock Irrigation District`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=254925 (read, 119 pages; text saved at scopes/us-ca/work/irp/tid/1.txt)
- Pages that name the preferred or recommended plan (document:page): 1:6, 1:11, 1:77, 1:83, 1:93, 1:98
- 17 lines name gas or oil with a megawatt figure. The first ones:
  - 1:11: ■ Don Pedro el Existing Natural Gas ■ Existing Solar Planned NorCal Solar
  - 1:12: To meet the CARB 2030 carbon emissions target range, TID’s natural gas-fired power plants will
  - 1:16:  Reduces greenhouse gas (GHG) emissions by 40 percent from 1990 levels by 2030 as required by
  - 1:24: (GW) offshore wind and no new gas generation goals, and SB 100’s 2030 RPS and 2045 zero-carbon
  - 1:25: PG&E’s recently approved 2023 GRC application (A.21-06-021) adjusts 2023 all-volumetric gas
  - 1:27: 2.9 million fewer new gas-powered vehicles will be sold in California, rising to 9.5 million fewer
  - 1:29: nitrogen emissions from space and water heaters, which would effectively limit new sales of gas
  - 1:33: 6000PG gas turbines for a total capacity of 174 MW. The three turbines are equipped with a water
  - 1:34: The Walnut Power Plant consists of two CT generating units each with a capacity of 24.8 MW, for a [GEM: Walnut energy center L100000402334]
  - 1:34: CTs and one steam turbine (ST)
  - 1:53: Adding to the pressure on natural gas resources, the cost of carbon emissions is expected to continue
  - 1:74: Service (under 35 kW); CT: Commercial Service (time-of-use under 35 kW); ID- Small Industrial Service (demand 35–499 kW); IT: Small Industrial Service
  - 1:83: rely less on natural gas generation over the planning period, helping TID meet its 2030 carbon
  - 1:84: • Don Pedro ■ Existing Natural Gas • Existing Solar Planned NorCal Solar
  - 1:85: Don Pedro Existing Natural Gas Existing Solar Planned NorCal Sol,
  - 1:100: efficient electric end uses. of three gas turbines for a total capacity of 174 MW.
  - 1:111: System Advisor Model (SAM) of two combustion turbines and one steam turbine

## Modesto Irrigation District: 2024 Integrated Resource Plan, case 18-IRP-01
Answer key: `plan Modesto Irrigation District`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=255421 (read, 108 pages; text saved at scopes/us-ca/work/irp/mid/1.txt)
- A newer plan may exist. Check: https://efiling.energy.ca.gov/GetDocument.aspx?tn=263805 mentions a 2024 plan; https://efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=18-IRP-01 mentions a 2024 plan
- 36 lines name gas or oil with a megawatt figure. The first ones:
  - 1:10: Nat ural Gas Capacit y
  - 1:16: natural gas plant emissions of 850 pounds of CO2 per megawatt-hour. The proposed rule
  - 1:17: Solutions Act of 2006 gas emissions to 1990 levels by 2020, representing a 25% reduction statewide. In
  - 1:18: in electric and natural gas end uses by January 1, 2030. This bill also requires POUs to
  - 1:18: gas emissions and on the ratio of the utility’s peak demand to the total statewide peak demand) of 125 MW
  - 1:43: Woodland 1 1993 Gas Turbine Natural Gas 50 50 [GEM: Woodland power station L100000402101]
  - 1:43: Woodland 2 (CTG:50 MW) Combined Cycle [GEM: Woodland power station L100000402101]
  - 1:43: 2003 Natural Gas 83 83
  - 1:43: Woodland 3 (6 Units Total) 2011 Reciprocating Natural Gas 49 49 [GEM: Woodland power station L100000402101]
  - 1:43: McClure 1 1980 Gas Turbine Natural Gas/Diesel 53.5 53.5 [GEM: McClure power station L100000402099]
  - 1:43: McClure 2 1981 Gas Turbine Natural Gas/Diesel 53.5 53.5 [GEM: McClure power station L100000402099]
  - 1:43: Ripon 1 2006 Gas Turbine Natural Gas 48 48
  - 1:43: Ripon 2 2006 Gas Turbine Natural Gas 46 46
  - 1:43: 2012 Natural Gas 30 30
  - 1:43: Claribel Generation* 2028 - Natural Gas 48 48
  - 1:62: 11a Woodland1 Natural Gas 43 43 50 50 50 50 50 50 50 50
  - 1:62: 11b Woodland2 Natural Gas 83 83 83 83 83 83 83 83 83 83
  - 1:62: 11c Woodland3 Natural Gas 49 49 49 49 49 49 49 49 49 49
  - 1:62: 11d Ripon1 Natural Gas 48 48 48 48 48 48 48 48 48 48
  - 1:62: 11e Ripon2 Natural Gas 46 46 46 46 46 46 46 46 46 46
  - 1:62: 11f McClure1 Natural Gas 54 54 54 54 54 54 54 54 54 54
  - 1:62: 11g McClure2 Natural Gas 54 54 54 54 54 54 54 54 54 54
  - 1:62: 11i Lodi Energy Center Natural Gas 30 30 30 30 30 30 30 30 30 30
  - 1:62: 11j Claribel Natural Gas 0 0 0 0 0 0 0 12 24 36
  - 1:63: 12a Woodland1 Natural Gas 71,520 94,400 14,805 37,467 49,883 43,900 31,238 74,433 17,916 29,932

## Roseville Electric: 2023 Integrated Resource Plan, case 18-IRP-01
Answer key: `plan Roseville Electric`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253830-1 (read, 145 pages; text saved at scopes/us-ca/work/irp/roseville/1.txt)
- A newer plan may exist. Check: https://efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=18-IRP-01 mentions a 2024 plan
- Pages that name the preferred or recommended plan (document:page): 1:12, 1:13
- 21 lines name gas or oil with a megawatt figure. The first ones:
  - 1:23: the economy-wide greenhouse gas emissions reductions of 40 percent from 1990 levels by 2030. (2) Ensures procurement of at least 50
  - 1:32: All market prices used a quote date of September 13, 2022. For the study period, 2023 – 2035, both natural gas
  - 1:60: REP Natural Gas Own BANC 168 MW
  - 1:60: RPP2 Natural Gas Own BANC 48 MW
  - 1:60: STIG (CT2) Natural Gas PPA | 36.5% CAISO 18 MW
  - 1:62: The REP is owned and operated by Roseville. REP is a Combined Cycle Generator Turbine capable of 120 MW
  - 1:62: base load and up to 168 MW when duct fired. REP is a highly efficient natural gas plant. The REP is comprised of
  - 1:62: two Siemens SGT 800 combustion turbine units and a Siemens SST 900 steam turbine. REP utilizes duct firing
  - 1:62: CTs were purchased to provide local capacity and reserves for Roseville.
  - 1:62: plant is primarily utilized as a peaking capacity resource, providing energy during peak load. RPP2 is constrained
  - 1:62: NCPA’s Combustion Turbine Project No. 2, more commonly known as STIG, is a 49.9 MW steam-injected natural
  - 1:62: gas turbine generator located in Lodi, which is in the CAISO BAA. STIG’s operating range is 35 – 49.9 MW,
  - 1:62: capacity, 6 MW of ramping capacity, and varying amounts of energy. The energy depends on natural gas and
  - 1:106: adequacy requirements and replace conventional peaking capacity to provide short-term power needs
  - 1:139: 11a Roseville Energy Park Natural Gas 79 155 155 155 155 155 155 155 155 155 155 155 155 155
  - 1:139: 11b Roseville Power Plant 2 Natural Gas 24 48 48 48 48 48 48 48 48 48 48 48 48 48
  - 1:139: 11l Steam Injected Gas Turbine (STIG) Natural Gas 18 18 18 18 18 18 18 18 18 18 0 0 0 0
  - 1:140: 12a Roseville Energy Park Natural Gas 24,707 251,337 292,469 307,853 511,649 115,050 461,365 328,358 269,781 200,230 175,826 160,334 169,031 159,755
  - 1:140: 12b Roseville Power Plant 2 Natural Gas 1,438 2,981 1,648 2,505 10,438 307 8,656 5,500 4,778 3,267 2,846 2,598 2,946 2,777
  - 1:140: 12l Steam Injected Gas Turbine (STIG) Natural Gas 4,391 4,678 4,513 13,091 11,153 43 3,498 2,152 1,979 0 0 0 0 0
  - 1:141: 1h Steam Injected Gas Turbine (STIG) 0.4810 2,112 2,250 2,171 6,297 5,365 21 1,683 1,035 952 0 0 0 0 0

## Redding Electric Utility: 2024 Integrated Resource Plan, case 18-IRP-01
Answer key: `plan Redding Electric Utility`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253368 (read, 191 pages; text saved at scopes/us-ca/work/irp/reu/1.txt)
- A newer plan may exist. Check: https://efiling.energy.ca.gov/GetDocument.aspx?tn=261721 mentions a 2024 plan; https://efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=18-IRP-01 mentions a 2024 plan
- Pages that name the preferred or recommended plan (document:page): 1:4, 1:5, 1:16, 1:19, 1:20, 1:28, 1:31, 1:33, 1:39, 1:53, 1:68, 1:74, 1:75, 1:76, 1:117, 1:129, 1:130, 1:131, 1:132, 1:133, 1:138, 1:140
- 33 lines name gas or oil with a megawatt figure. The first ones:
  - 1:24:  Redding Power Plant – a 183.1 MW natural gas power plant consisting of combined cycle and [GEM: Redding power station L100000402468]
  - 1:24: simple cycle generators owned by REU
  - 1:31: $8,000,000 over the 20-year planning horizon. Due to increasing carbon and gas prices, integrating
  - 1:50: natural gas subsidies for new construction The following sections detail the studies and
  - 1:55: savings by converting natural gas savings to an electricity-equivalent and subtracting the electricity
  - 1:60: programs to support the conversion of fossil-fueled appliances (natural gas, propane) with electric heat
  - 1:61: residential ratepayers to replace natural gas or propane-fueled appliances with heat pump technology.
  - 1:61: residential ratepayers to replace natural gas or propane-fueled appliances with heat pump technology.
  - 1:67: The Plant is comprised of: one (1) two-on-one combined cycle power generating station with two Siemens
  - 1:67: SGT-800 gas turbines (nameplate capacities of 42.5 MW and 40 MW) coupled with a 26.8 MW nameplate
  - 1:67: capacity GE steam turbine, and three GE Frame 5 simple cycle combustion turbines (combined nameplate
  - 1:67: The first SGT-800 gas turbine (Unit 5) was placed into commercial operation in June 2002. The second SGT-
  - 1:68: The initial steam unit (Unit 4) was acquired and converted from biomass fuel to gas in 1991. Both generator
  - 1:85: of natural gas of 5,000 Dth daily (or 1,825,000 Dth annually) through September 30, 2039. The Gas Supply
  - 1:85: In addition to natural gas procured through the M-S-R EA Gas Prepay Project, REU also enters fixed price
  - 1:86: natural gas storage. At the end of the contract term in 2038, the cushion gas will be returned.
  - 1:94: to electrify new building stocks while gas appliance bans have the ability to electrify all building types – new
  - 1:118: capacity was comprised of 25 MW generated from natural gas with carbon capture and sequestration (CCS)
  - 1:128: With the dispatchable thermal CCS and hydrogen resources added in the 100% Zero Carbon 2045, the
  - 1:132: 1x1 (Combined Cycle 5 or 6 w/ 4) NG CC 147 147 136 146 140 140 138 139 136 146 133 134 136 132 132 137 99 - - - - - -
  - 1:132: 2x1 (Incremental Combined Cycle) NG CC 140 139 129 142 133 136 132 132 130 141 128 129 133 127 126 131 96 - - - - - -
  - 1:162: electric new construction codes have the ability to electrify new building stocks while gas appliance bans
  - 1:183: 11a Unit 1 Natural Gas 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0 16.0
  - 1:183: 11b Unit 2 Natural Gas 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0
  - 1:183: 11c Unit 3 Natural Gas 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0 23.0

## City of Vernon Light and Power (Vernon Public Utilities): 2023 Integrated Resource Plan, case 18-IRP-01
Answer key: `plan City of Vernon Light and Power (Vernon Public Utilities)`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=253268 (read, 200 pages; text saved at scopes/us-ca/work/irp/vernon/1.txt)
- A newer plan may exist. Check: https://efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=18-IRP-01 mentions a 2024 plan
- Pages that name the preferred or recommended plan (document:page): 1:4, 1:6, 1:8, 1:14, 1:15, 1:16, 1:17, 1:18, 1:19, 1:27, 1:68, 1:69, 1:88, 1:124, 1:136, 1:144, 1:145, 1:147, 1:149, 1:155, 1:157, 1:194
- 29 lines name gas or oil with a megawatt figure. The first ones:
  - 1:13: ▪ Reduces greenhouse gas (GHG) emissions by 40 percent from 1990 levels by 2030 (as
  - 1:16: biomass. Resources that were not selected include hydrogen, geothermal, and CCS.
  - 1:18: Landfill Gas (10 MW), Astoria II Solar PV (30 MW), and Antelope DSR 1 Solar PV (25 MW) [GEM: Astoria Energy II power station L100000401729]
  - 1:22: a 139 MW combined-cycle natural gas-fired plant and two H. Gonzales units is a combined
  - 1:22: 11.5 MW natural gas plant. VPU has 119 miles of distribution lines and 27 miles of 66 kV
  - 1:47: ▪ The Governor’s 20 gigawatt (GW) offshore wind and no new natural gas generation goals.
  - 1:49: natural gas-powered and nuclear-powered generation.
  - 1:56: Malburg Combined Cycle 139.0 139.0 105.0 [GEM: Malburg power station L100000401525]
  - 1:56: H Gonzales 1 & 2 Combustion Turbines 11.5 11.5 11.5
  - 1:85: with the equivalent emissions from the gas-powered vehicles they replace.
  - 1:86: natural gas end uses by 2030. In addition, Executive Orders N-79-20 and B-32-15 established
  - 1:105: Sulfur Hexafluoride (SF6) Gas Removal $500 $900 $1,100 $1,500 $1,500 $5,500
  - 1:110: Puente Hills Landfill Gas LA Sanitation District 46.0 10.0 37,863 RPS Eligible 2030
  - 1:111: resources, and the two dark gold represent its natural gas resources. By 2030, the renewable
  - 1:112: MGS is a 139 MW combined-cycle (CC)
  - 1:112: Allison 571-KA combustion turbines (CTs),
  - 1:112: peaking units. Both CT units began
  - 1:114: The Puente Hills Landfill Gas-to-Energy
  - 1:114: Cycle Steam Power Plant that uses landfill gas
  - 1:114: Gas-to-Energy facility was constructed by the
  - 1:114: capacity from the Puente Hills Landfill Gas-to-Energy facility. VPU, through SCPPA, is
  - 1:128: close to a new natural gas CT (10 MMBtu/MWh). A hydrogen powered generator was
  - 1:132: gas, nuclear, hydroelectric, landfill gas, and solar. The largest generator, MGS, provides
  - 1:135: ▪ In January 2036, two 45 MW CTs burning green hydrogen are installed at MGS to replace
  - 1:135: the existing gas-fired CTs.

## City of Colton (Colton Electric Utility): 2019 Integrated Resource Plan
Answer key: `plan City of Colton (Colton Electric Utility)`.
- Document 1: https://www.coltonca.gov/DocumentCenter/View/8579/011619-2019-integrated-resource-plan-final (read, 90 pages; text saved at scopes/us-ca/work/irp/colton/1.txt)
- 19 lines name gas or oil with a megawatt figure. The first ones:
  - 1:7: In addition, in order to meet California’s new greenhouse gas (GHG) and renewable energy portfolio (RPS)
  - 1:7: landfill gas generation to replace the SJ3 capacity that was lost in 2017. However, the landfill gas
  - 1:9: Puente Hills Landfill Gas Project 7.0 MW
  - 1:14: replacement of SJ4 and another 10 MW of peaking resources. CED has identified a 15 MW
  - 1:14: Iberdola wind project, and the Puente Hills Landfill Gas projects will all expire. CED will need to
  - 1:20: Magnolia is a 310 MW combined cycle generator. A combined-cycle generator captures exhaust heat in a [GEM: Magnolia power project L100000401540]
  - 1:22: the Prepaid Natural Gas Sales Agreements is approximately 135 billion cubic feet (or 135,000,000
  - 1:24: The AMPP is a 43 MW (net) GE LM-6000 natural gas fired generating facility located in Colton. The AMPP
  - 1:30: In addition to its solar projects, CED is a participant in the Puente Hills Gas-to-Energy Facility that provides
  - 1:30: up to 10 MW of baseload renewable energy. The Puente Hills Gas-to-Energy facility is owned by the
  - 1:30: resulted in the decline of landfill gas (fuel) that is produced during the life of this PPA. Because of this
  - 1:31: construction of the landfill gas facilities and the sale. There are a number of other uses of natural gas in [GEM: Total Energy Facilities power station L100001048388]
  - 1:36: operating requirements on electric utilities. While the new legislation will reduce Greenhouse Gas (GHG)
  - 1:63: in natural gas costs of 50 percent will result in an increase of about $1,500,000 in total power supply costs,
  - 1:71: generation and some seasonal peaking generation. The renewable resources that best meet CED’s
  - 1:71: requirements, leaving CED only 10 – 15 MW of peaking resources short.
  - 1:76: daily gas requirements. CED receives about 75,000 MWh per year of energy from Magnolia so converting [GEM: Magnolia power project L100000401540]
  - 1:77: needed funding to construct the landfill gas treatment facility needed to clean and mix biogas to the
  - 1:83: additional 10 – 15 MW of peaking resources in the 2023 time period as the MWD, Puente Hills and

## City of Palo Alto Utilities: 2023 Electric Integrated Resource Plan, case 18-IRP-01
Answer key: `plan City of Palo Alto Utilities`.
- Document 1: https://efiling.energy.ca.gov/GetDocument.aspx?tn=256094 (read, 75 pages; text saved at scopes/us-ca/work/irp/cpau/1.txt)
- A newer plan may exist. Check: https://efiling.energy.ca.gov/GetDocument.aspx?tn=266465 mentions a 2025 plan; https://efiling.energy.ca.gov/Lists/DocketLog.aspx?docketnumber=18-IRP-01 mentions a 2024 plan
- Pages that name the preferred or recommended plan (document:page): 1:5, 1:19, 1:40, 1:41, 1:42, 1:43, 1:44, 1:45, 1:49
- 18 lines name gas or oil with a megawatt figure. The first ones:
  - 1:9: Ban on new natural gas-powered
  - 1:10: contract and all five landfill-gas-to energy contracts expire in the late 2020’s or early 2030’s, while the
  - 1:16: wind, solar, bioenergy (landfill gas), and small hydro. In addition, approximately half of Palo Alto's load
  - 1:16: with less wind and landfill gas; these resources would be replaced with another (as yet undetermined)
  - 1:18: construction requirement to include nonresidential buildings and has also prohibited new gas
  - 1:18: rebates to encourage homeowners to replace their gas water heaters with heat pump water heaters
  - 1:18: gas-powered space and water heaters in California by 2030. This is an important step to help California
  - 1:23: Gas Packs Converted 0% 0% 0% 0% 0% 75% 0% 75% 100%
  - 1:27: toilets as well as air source heat pump systems to replace gas furnaces.
  - 1:27: program that provides end-to-end service to replace a gas water heater with a HPWH in single
  - 1:33: Palo Alto currently has five long-term contracts with Ameresco for the output of landfill gas electricity
  - 1:34: water districts, and Pacific Gas and Electric (PG&E) own the California-Oregon Transmission Project
  - 1:72: 13k Santa Cruz (Buena Vist Landfill) Landfill Gas 9,853 8,961 8,961 8,986 8,961 8,961 8,961 8,985 8,961 1,449 0 0 0 0
  - 1:72: 13l Ox Mountain (Half Moon Bay) Landfill Gas 43,880 42,459 42,459 42,575 42,459 42,459 42,459 42,570 42,459 42,459 42,459 42,575 13,959 0
  - 1:72: 13m Keller Canyon Landfill Gas 14,894 13,827 13,827 13,865 13,827 13,827 13,827 13,863 13,827 13,827 13,827 13,865 9,205 0 [GEM: Canyon power plant L100000401539]
  - 1:72: 13n Johnson Canyon (Ameresco) Landfill Gas 10,433 9,200 9,200 9,225 9,200 9,200 9,200 9,224 9,200 9,200 9,200 9,225 9,200 9,200 [GEM: Canyon power plant L100000401539]
  - 1:72: 13… San Joaquin (Ameresco) Landfill Gas 30,283 27,468 27,468 27,544 27,468 27,468 27,468 27,540 27,468 27,468 27,468 27,544 27,468 27,468
  - 1:73: 8d Emissions intensity (portfolio gas/short-term and spot market purchases) 0.428 0.428 0.428 0.428 0.428 0.428 0.428 0.428 0.428 0.428 0.428 0.428 0.428 0.428

## Plumas-Sierra Rural Electric Cooperative: None
Answer key: `plan Plumas-Sierra Rural Electric Cooperative`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Northern California Power Agency: None
Answer key: `plan Northern California Power Agency`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Southern California Public Power Authority: None
Answer key: `plan Southern California Public Power Authority`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Alameda Municipal Power: None
Answer key: `plan Alameda Municipal Power`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Lodi Electric Utility: None
Answer key: `plan Lodi Electric Utility`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Central Valley Financing Authority (Carson Ice-Gen Project): None
Answer key: `plan Central Valley Financing Authority (Carson Ice-Gen Project)`.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Utility owners in the export with no plan listed

- DCO Energy LLC (L100000103798)
- ArcLight Capital Partners LLC (L100000103798, L100000401590)
- Harbert Power LLC (L100000103798)
- Algonquin Power Sanger LLC (L100000402531)
- Algonquin Power & Utilities Corp (L100000402531)
- Blue Lake Power LLC (L100001083220)
- Brea Power II LLC (L100001048486)
- California Ethanol & Power LLC (L100000407482)
- California Power Holdings LLC (L100000409215, L100001048103)
- Korea Electric Power Corp (L100000409215, L100001048103, L100001048361)
- Greenleaf Power LLC (L100000201327, L100000201354)
- Greenleaf Power (L100000201327, L100000201354)
- Clean Energy Systems Inc (L100000200397, L100001047676, L100001047707)
- Clean Energy Systems (L100000200397)
- Southeast Resource Recovery Facility Joint Powers Authority (L100000201333)
- Creed Energy Center LLC (L100001048081)
- Constellation Energy Corp (L100000401761, L100000401762, L100000401764)
- Hull Street Energy LLC (L100000401645, L100001048040)
- W Power LLC (L100000401641, L100000407470)
- Luminant Power Generation Inc (L100000401887)
- Wellhead Electric Company Inc (L100000401641, L100000407370, L100000407460)
- Merced Power LLC (L100001083234)
- Ellwood Power LLC (L100000401965)
- DG Fairhaven Power LLC (L100001048361)
- Fresno Power Investors LP (L100000401647, L100000407399)
- Goose Haven Energy Center LLC (L100001048089)
- Greenleaf Energy Unit 2 LLC (L100000407445)
- SCS Energy LLC (L100000103799)
- Constellation NewEnergy Inc (L100001048387)
- General Electric Co (L100000402015)
- NRG Energy Inc (L100000401643, L100000407435, L100000407436)
- BrightSource Energy Inc (L100000407435, L100000407436, L100000407437)
- Capital Power Corp (L100000401841)
- Gilroy Energy Center LLC (L100001048088)
- Madera Power LLC (L100001047676)
- Community Renewable Energy Services (L100001047676)
- PBF Energy Inc (L100000407418)
- Mesquite Lake Water and Power LLC (L100001047686)
- AERA Energy LLC (L100000401643)
- MacPherson Power Co (L100000103800)
- DTE Energy Services Inc (L100000103800)
- DTE Energy Co (L100000103800, L100000103803, L100001047577)
- MacPherson Energy LLC (L100000103800)
- Orange Grove Energy LP (L100000402176)
- Electric Power Development Co Ltd (L100000402176)
- Kyuden Energy Partners Corp (L100000103801, L100000103802, L100001047602)
- Kyushu Electric Power Co Inc (L100000103801, L100000103802, L100001047602)
- Onward Energy Parent LLC (L100000402202)
- North American Power Group Ltd (L100001047613, L100001047614)
- Abu Dhabi National Energy Company PJSC (L100000407395, L100000407396)
- Chevron Power Holdings Inc (L100000402443)
- SJ Power Holdings LLC (L100000402106)
- Valero Energy Corp (L100000402456)
- High Rock Energy LLC (L100001047705)
- HR Energy GP (L100001047705)
- Camino Energy LLC (L100000401654)
- Woodland Biomass Power LLC (L100001047577)

## Utilities on the US IRPs tab missing from the plan list

- California Public Utilities Comission (CPUC)
- California Public Utilities Comission (CPUC)

