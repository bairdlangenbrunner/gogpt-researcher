## Integrated resource plans for South Dakota (checklist rows 34 and 37)

Utilities in this state file integrated resource plans (IRPs) that name the gas units they intend to build, convert or retire. GEM records a planned unit from a plan's preferred portfolio as a project with the utility as owner, and ticks the unit's IRP box. A draft plan counts (Baird, October 2026).

What to do for each utility below:

1. Open the plan links. Download a PDF with curl and read it with pdftotext. Find the preferred, recommended or base portfolio and its table of additions, conversions, co-firing and retirements, with capacity and year.
2. Compare with the GEM plants listed under the utility, and with the whole state list in the briefs. A unit GEM already has: report only a value the plan changes (status, capacity, start year, planned retirement), with the plan page as the source. A plant marked below as carrying an IRP task on its own brief gets its questions from that brief: do not write a question about it here. Put what the plan says about it in meta.irp_summary instead.
3. A named gas unit the plan commits to that GEM lacks: write a new plant record (or a new unit at an existing plant) with the plan as the source, status announced unless the plan says construction has begun, the high end of any capacity range, and the utility as owner. Set irp true on the record.
4. Capacity the plan commits to without a site: GEM's convention is a placeholder plant named "<utility short name> <plan year> IRP power station <n>" (see the existing names below). Write it as a new plant record with irp true. Capacity the plan only studies as an option, outside the preferred portfolio, goes on the watch list as new to the tracker, with the plan as the source and "watch_case": "not_committed".
5. Say what the plan does not contain. A utility whose plan adds no gas gets one sentence in your summary so the tab's Notes can record it.
6. Never stage the IRP column itself. The irp true flag on a finding tells the build which plants need the box ticked in the web form.

### Northwestern Energy's South Dakota 2024 IRP (2024 IRP)

Plan files: https://www.northwesternenergy.com/docs/default-source/default-document-library/about-us/regulatory/south-dakota-irp-2024--12-03-24.pdf

Notes already on the tab, newest first:

- 2 IRP gas plants: GT 50 in 2034 and CC 150 MW in 2035.

GEM has no plant in the state tied to this utility by owner, operator, parent or an IRP placeholder name. Anything the plan commits to is new.

Units with the IRP box ticked that no utility row above matched:

- NorthWestern Energy 2024 IRP power station 1 (L100001047907), unit 1 IRP, announced, owners: NorthWestern Energy Group Inc [100%]
- NorthWestern Energy 2024 IRP power station 2 (L100001082471), unit 1 IRP, announced, owners: NorthWestern Energy Group Inc [100%]

Output: findings on tracked plants go in that plant's shard as usual. New plants, new units and watch items from the plans go in shards/_state.json under newplants, newunits and monitor, each with "irp": true. Then write one plain sentence per utility in meta.irp_summary of _state.json: what the plan adds, what was staged, and the next plan's due date if the plan or the tab gives one.


## Every resource plan, read in full

Read each plan below completely: the preferred plan and every alternative portfolio, the action plan, and the tables of new resources. Every gas or oil addition or option becomes an update on its GEM plant, a new plant, or a watch item. Answer each plan in coverage.json under `irp_plans` (Update SOP §3, step 8); gate `irp-plans` checks it.

# Utility resource plans: us-sd

Read every plan below in full. For each one, find the preferred or recommended portfolio and every alternative portfolio that names a gas or oil plant. Match each gas or oil addition to a GEM unit, stage an update, add it, or put it on the watch list. A plan option that the board has not chosen is a watch item with watch case not_committed. Answer each utility in coverage.json under irp_plans with the key shown.

## Black Hills Power: 2026-2035 Energy Facility Plan with integrated resource plan exhibit
Answer key: `plan Black Hills Power`.
- Document 1: https://puc.sd.gov/commission/commissionaction/10yearplan/BHE2026.pdf (read, 16 pages; text saved at scopes/us-sd/work/irp/bhp/1.txt)
- Document 2: https://puc.sd.gov/commission/commissionaction/10yearplan/BHE2024.pdf (read, 16 pages; text saved at scopes/us-sd/work/irp/bhp/2.txt)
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
  - 1:6: 2. The Lange II facility will consist of six 16.6 MW dual-fuel (natural gas and diesel) [GEM: Lange Generating Station L100001047892]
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

## Xcel Energy (Northern States Power Company, Minnesota): 2026 ten-year plan; Upper Midwest Resource Plan filed in Minnesota
Answer key: `plan Xcel Energy (Northern States Power Company, Minnesota)`.
- Document 1: https://puc.sd.gov/commission/commissionaction/10yearplan/Xcel2026.pdf (read, 32 pages; text saved at scopes/us-sd/work/irp/xcel/1.txt)
- 0 lines name gas or oil with a megawatt figure. The first ones:

## NorthWestern Energy South Dakota: 2026 ten-year plan; 2024 electric supply resource plan, case EL26-031
Answer key: `plan NorthWestern Energy South Dakota`.
- Document 1: https://puc.sd.gov/commission/commissionaction/10yearplan/NWE2026.pdf (read, 17 pages; text saved at scopes/us-sd/work/irp/nwe/1.txt)
- 4 lines name gas or oil with a megawatt figure. The first ones:
  - 1:3: The ABD3 generating station is a proposed simple cycle natural gas-fired generation facility
  - 1:3: proximity to (i) the 115 kV electric transmission backbone, (ii) strong natural gas supply, and (iii)
  - 1:3: three combustion turbines, and it is expected to provide approximately 91 MW of accredited
  - 1:10: natural gas turbines for a total of 33MW (net increase of 5 MW). This work is expected to be

## Otter Tail Power Company: 2027-2041 Integrated Resource Plan (Minnesota), 2026 ten-year plan (South Dakota)
Answer key: `plan Otter Tail Power Company`.
- Document 1: https://puc.sd.gov/commission/commissionaction/10yearplan/OTP2026.pdf (read, 27 pages; text saved at scopes/us-sd/work/irp/otp/1.txt)
- 4 lines name gas or oil with a megawatt figure. The first ones:
  - 1:6: 2. Natural Gas Fuel Oil Fuel Oil Natural Gas / Fuel Oil
  - 1:21: demand controllers, commercial time of use rates, small dual fuel heating systems, and
  - 1:21: large dual fuel (industrial and bulk interruptible loads). The radio load management
  - 1:21: heaters, large dual fuel loads, and cooling systems. Otter Tail continues to add customers

## Montana-Dakota Utilities Co: 2026 ten-year plan, case EL25-032
Answer key: `plan Montana-Dakota Utilities Co`.
- Document 1: https://puc.sd.gov/commission/commissionaction/10yearplan/mdu2026.pdf (read, 17 pages; text saved at scopes/us-sd/work/irp/mdu/1.txt)
- 20 lines name gas or oil with a megawatt figure. The first ones:
  - 1:4: • Type and nameplate capacity: Combustion Turbine; 88 MW nameplate capacity; 83.1,
  - 1:4: o 2024 – 322,000 dekatherms of natural gas
  - 1:4: o 2025 – 311,973 dekatherms of natural gas
  - 1:4: • Type and nameplate capacity: Combustion Turbine; 88 MW nameplate capacity; 80.9,
  - 1:4: o 2024 – 195,177 dekatherms of natural gas
  - 1:4: o 2025 – 496,290 dekatherms of natural gas
  - 1:5: • Type and nameplate capacity: Reciprocating Internal Combustion Engine; 18.7 MW
  - 1:5: o 2024 – 34,810 dekatherms of natural gas
  - 1:5: o 2025 – 104,467 dekatherms of natural gas
  - 1:5: • Type and nameplate capacity: Combustion Turbine: Base; 34.8 MW or 34.2 MW
  - 1:5: nameplate capacity for natural gas and diesel respectively; 22.7, 27.4, 35.8, and 29.7 MW
  - 1:5: o 2024 – 18,704 dekatherms of natural gas; 470 gallons of diesel
  - 1:5: o 2025 – 11,192 dekatherms of natural gas; 1,131 gallons of diesel
  - 1:5: • Type and nameplate capacity: Combustion Turbine; 40.7 MW nameplate capacity; 30.0,
  - 1:6: o 2024 – 27,373 dekatherms of natural gas; 38,327 gallons of diesel
  - 1:6: o 2025 – 169,375 dekatherms of natural gas; 14,004 gallons of diesel
  - 1:6: • Type and nameplate capacity: Combustion Turbine: Base; 23.2 MW or 23.8 MW
  - 1:6: nameplate capacity for natural gas or diesel respectively; 16.9, 19.8, 24.3, and 20.6 MW
  - 1:7: o 2024 – 7,677 dekatherms of natural gas; 1,664 gallons of diesel
  - 1:7: o 2025 – 38,120 dekatherms of natural gas; 897 gallons of diesel

## Basin Electric Power Cooperative: 2023 integrated resource plan; 2024 ten-year plan; optional plan docket 25-266 in Minnesota
Answer key: `plan Basin Electric Power Cooperative`.
- Document 1: https://puc.sd.gov/commission/commissionaction/10yearplan/BasinElectric2024.pdf (read, 31 pages; text saved at scopes/us-sd/work/irp/basin/1.txt)
- 29 lines name gas or oil with a megawatt figure. The first ones:
  - 1:6: 2. The station is composed of two combustion turbines, fired with number 2 fuel oil
  - 1:6: 3. Spirit Mound Station was constructed primarily as a peaking unit to be used as [GEM: Spirit Mound Station L100000408874]
  - 1:6: 5. Spirit Mound Station consumed 787,486 gallons of fuel oil during 2022 and 896,899 [GEM: Spirit Mound Station L100000408874]
  - 1:6: 2. The station is composed of two gas fired combustion turbines for a total winter rated
  - 1:7: Basin Electric is currently siting up to a 1400 MW natural gas generation facility in
  - 1:7: a natural gas combined cycle facility in Superior, Wisconsin. The proposed plant is
  - 1:14: Greenhouse Gas Rule: The EPA finalized a new rule to regulate greenhouse gas
  - 1:14: units and new natural gas fired turbines. In the final rule EPA determines that
  - 1:14: natural gas by 2030. Units that are planned to operate on or after January 1, 2039,
  - 1:14: EPA breaks new and reconstructed fossil fuel-fired combustion turbines into three
  - 1:15: an emission rate of 800-900 lb CO2/MWh-g and 90% CCS by January 1, 2032, and
  - 1:17: two fuel oil-fired combustion turbines. The combined net winter rating of
  - 1:18: Cooperative to build the 80 MW natural gas peaking unit near Spencer,
  - 1:18: 80 MW combustion turbine.
  - 1:18: 2006 and Unit 2 in 2008. These LMS 100 natural gas units provide
  - 1:18: peaking power. Unit 1 has a net winter rating of 95 MW and Unit 2 has a
  - 1:18: Unit 1 in 2010. The LMS 100 natural gas unit provides peaking power.
  - 1:18: in August 2012. The unit is a combined-cycle natural gas facility that
  - 1:18: MW of net generating capability and the twelve RICE units have a net
  - 1:19: Units 4 and 5, are F-class simple cycle CTs with a net generating capability
  - 1:19: projected to be 240 MW each. The additional RICE units, Units 31-36, are
  - 1:19: LM 6000 natural gas combustion turbine and provides peaking power.
  - 1:19: the combustion turbine and generator allowing the generator rotor to spin
  - 1:19: MW of winter peaking capacity at load and for Basin Electric to return a
  - 1:21: iii) Peaking Purchases:

## Missouri River Energy Services: Minnesota resource plan order February 2022, next due 2026; ten-year plans in North Dakota
Answer key: `plan Missouri River Energy Services`.
- The next plan was due 2026-07. Look for it before using this one.
- 0 lines name gas or oil with a megawatt figure. The first ones:

## Corrections for the US IRPs tab

- Northwestern Energy's South Dakota 2024 IRP: the tab shows 2024 IRP, but the newest plan is the 2026 ten-year plan; 2024 electric supply resource plan, filed 2026 in case EL26-031 (https://puc.sd.gov/commission/commissionaction/10yearplan/NWE2026.pdf); next plan due 2028; GEM's two NorthWestern 2024 IRP placeholder plants (55 MW 2034 and 150 MW 2035) come from the 2024 electric supply resource plan; the 2024 plan itself is on NorthWestern's site and was not located in the time allowed..

