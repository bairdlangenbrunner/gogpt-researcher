# Evidence — gogpt batch 20261209_1814_ET (us-mn, update)

Each section below is one group of the GOGPT QC/Country checklist. The records in it are the evidence for ticking that group's boxes; the row numbers are the checklist tab's own.

## Utility resource plans (checklist row 37)

The IRP step read 2 utility rows of the US IRPs tab for this state. The records below come from a plan; the actions workbook's irp_box sheet says which units need the IRP box ticked, and its irp_notes_draft sheet has a draft line per utility for the tab's Notes column.

- Minnesota PUC: 2025 Integrated Resource Plans
- Minnesota power: 2025–2039 IRP. Tracked plants matched: 1

Records from a plan:
- G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP: change to an existing unit, from the Minnesota power plan
- G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP: change to an existing unit, from the Minnesota power plan
- G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP: change to an existing unit, from the Minnesota power plan
- G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP: change to an existing unit, from the Minnesota power plan
- G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP: change to an existing unit, from the Minnesota power plan
- Faribault energy park: question about existing data
- Minnesota River power station: question about existing data
- Great River Energy 2026 plan reliability combustion turbines: watch item, new to the tracker
- Otter Tail Power 2027-2041 plan combustion turbine: watch item, new to the tracker
- Xcel Energy Sherco generation tie line combustion turbine: watch item, new to the tracker

## Checklist group 1. Validation report

Edits and questions that fix an error from the GEM validation report.

### G100001054752 / Amazon Data Center power station / 1
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 24 (Presumed cancelled or shelved units have a Latest Activity date and source), 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** In the unit's Milestone Timeline, add this dated step: shelved, May 2025. Put the link in the entry's source.
- milestone `shelved`: May 2025 (https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker)
- confidence: high (independent: False)
- notes: Amazon told the city on May 23, 2025 that it was suspending development in Minnesota including Becker The date is in https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker.

### G100001054401 / Boswell Energy Center / Unit 3, timepoint 2
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 10 (Every unit in development updated, with a Last Updated entry), 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** In the unit's Milestone Timeline, add this dated step: announced, March 2025. Put the link in the entry's source.
- milestone `announced`: March 2025 (https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html; https://web.archive.org/web/20250919225843/https://investor.allete.com/node/22976)
- confidence: high (independent: True)
- notes: Minnesota Power filed its 2025 resource plan on Monday, March 3, 2025. It proposed refueling Boswell Unit 3 with natural gas by 2030. The date is in https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html. The date is in https://web.archive.org/web/20250919225843/https://investor.allete.com/node/22976.

### G100000401633 / High Bridge power station / HBR0
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 25 (Location data for every entry), 42 (Exact location for approximate operating units (optional))*
**Action:** Leave the point of unit HBR0 (G100000401633) as it is. Add the 2 links below to the Location Data Source box. Keep the links already there.
- `Latitude`: `44.9314570` -> `44.9314570`
- `Longitude`: `-93.1113890` -> `-93.1113890`
- `Location accuracy`: `exact` -> `exact`
- location now: 44.9314570, -93.1113890 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.93146,-93.11139&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.93146,-93.11139)
- location proposed: 44.9314570, -93.1113890 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.93146,-93.11139&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.93146,-93.11139)
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=44.93146,-93.11139 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Location: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 1912, High Bridge. - It gives latitude 44.9314 and longitude -93.1117, about 20 meters from the database point 44.93146, -93.11139. - The EIA values match the database, so this adds the missing source only.

### G100001054575 / Lyon power station / 1
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** In the unit's Milestone Timeline, add this dated step: construction, August 2026; pre-construction, March 2025. Put the link in the entry's source.
- milestone `construction`: August 2026 (https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/; https://pgjonline.com/news/2026/august/xcel-energy-kicks-off-construction-on-key-southwest-minnesota-energy-projects)
- milestone `pre-construction`: March 2025 (https://puc.eip.mn.gov/web/project/16322)
- confidence: high (independent: True)
- notes: Work was reported under way at a groundbreaking on Monday, August 3, 2026. The Marshall Independent story is dated August 3, 2026 and the Xcel Energy release ran on August 7, 2026. This is the earliest report of work under way. No earlier start date was found. Xcel Energy filed its certificate of need application for the Lyon County Generating Station with the Public Utilities Commission on March 14, 2025, docket E002/CN-25-145. The state project page at https://puc.eip.mn.gov/web/project/16322 lists this docket. The date is in https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/. The date is in https://pgjonline.com/news/2026/august/xcel-energy-kicks-off-construction-on-key-southwest-minnesota-energy-projects. The date is in https://puc.eip.mn.gov/web/project/16322.

### G100001071896 / Lyon power station / 2
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** In the unit's Milestone Timeline, add this dated step: construction, August 2026; pre-construction, March 2025. Put the link in the entry's source.
- milestone `construction`: August 2026 (https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/; https://pgjonline.com/news/2026/august/xcel-energy-kicks-off-construction-on-key-southwest-minnesota-energy-projects)
- milestone `pre-construction`: March 2025 (https://puc.eip.mn.gov/web/project/16322)
- confidence: high (independent: True)
- notes: Work was reported under way at a groundbreaking on Monday, August 3, 2026. The Marshall Independent story is dated August 3, 2026 and the Xcel Energy release ran on August 7, 2026. This is the earliest report of work under way. No earlier start date was found. Xcel Energy filed its certificate of need application for the Lyon County Generating Station with the Public Utilities Commission on March 14, 2025, docket E002/CN-25-145. The state project page at https://puc.eip.mn.gov/web/project/16322 lists this docket. The date is in https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/. The date is in https://pgjonline.com/news/2026/august/xcel-energy-kicks-off-construction-on-key-southwest-minnesota-energy-projects. The date is in https://puc.eip.mn.gov/web/project/16322.

### G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 10 (Every unit in development updated, with a Last Updated entry), 37 (IRP box ticked on every IRP project (US only))*
**Action:** In the unit's Milestone Timeline, add this dated step: announced, March 2025. Put the link in the entry's source.
- milestone `announced`: March 2025 (https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html; https://www.mnpower.com/energyforward)
- confidence: high (independent: True)
- notes: Minnesota Power filed its 2025 resource plan on Monday, March 3, 2025. It proposed adding about 750 megawatts of new natural gas. The date is in https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html. The date is in https://www.mnpower.com/energyforward.

### G100001054587 / Rochester power station / 1
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** In the unit's Milestone Timeline, add this dated step: announced, 2023. Put the link in the entry's source.
- milestone `announced`: 2023 (https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf)
- confidence: high (independent: False)
- notes: The July 22, 2025 board presentation says it evaluates the 2023 resource plan recommended path, which includes a new simple cycle gas plant. The date is in https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf.

### G100001017919 / Syl Laskin Energy Center / Unit 1, timepoint 2
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Owner(s) of all 2 units of Syl Laskin Energy Center as ALLETE Inc [100%]. It is still correct. Add the link below to the Owners Data Source box on each unit. Keep the links already there.
- `Owner(s)`: `ALLETE Inc [100%]` -> `ALLETE Inc [100%]`
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=False)
- confidence: high (independent: False)
- notes: The EIA table names the entity that owns the plant as ALLETE, Inc., which is the parent company of Minnesota Power. GEM's value matches. Where to find it: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, column Entity Name. Both Syl Laskin rows, plant 1891, read 'ALLETE, Inc.'. The table writes the name with a comma, so a plain text match on 'ALLETE Inc' does not hit.

### G100001017919 / Syl Laskin Energy Center / Unit 1, timepoint 2
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 25 (Location data for every entry), 42 (Exact location for approximate operating units (optional))*
**Action:** Leave the point of all 2 units of Syl Laskin Energy Center as it is. Add the 2 links below to the Location Data Source box on each unit. Keep the links already there.
- `Latitude`: `47.5299530` -> `47.5299530`
- `Longitude`: `-92.1620000` -> `-92.1620000`
- `Location accuracy`: `exact` -> `exact`
- location now: 47.5299530, -92.1620000 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=47.52995,-92.16200&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=47.52995,-92.16200)
- location proposed: 47.5299530, -92.1620000 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=47.52995,-92.16200&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=47.52995,-92.16200)
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=False)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=47.52995,-92.16200 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA table places the plant at almost the same point as GEM, about 100 meters north. Where to find it: - Operating sheet, plant 1891, columns Latitude and Longitude read 47.5306 and -92.1619. GEM has 47.5299530 and -92.1620000. Both are the same plant site at Hoyt Lakes, so I left GEM's point alone. See the Latitude note. The EIA table reads -92.1619 for the longitude, within about 10 meters of GEM's value. The government's EIA table gives coordinates for the plant that agree with GEM's point within about 100 meters. That supports an exact point.

### G100000410560 / Xcel IRP power station / 1 IRP
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** In the unit's Milestone Timeline, add this dated step: announced, May 2023. Put the link in the entry's source.
- milestone `announced`: May 2023 (https://www.xcelenergy.com/company/rates_and_regulations/filings/nsp_2023_firm_dispatchable)
- confidence: high (independent: False)
- notes: Xcel Energy filed its notice petition for up to 800 MW of firm dispatchable generation on May 24, 2023 The date is in https://www.xcelenergy.com/company/rates_and_regulations/filings/nsp_2023_firm_dispatchable.

### G100000401632 / Black Dog Generating Station / BDS0
*question about existing data; checklist rows 7 (Validation report errors fixed), 12 (Conversions carry "timepoint" in the unit name), 13 (Coal-to-gas conversions have gas fuel and technology)*
- about: conversion-link
- question: Which unit did BDS0 replace at Black Dog?
- finding: A 2002 repowering replaced the original coal Units 1 and 2 with the combined cycle unit. In GEM the matching retired coal unit is G100000100948, named Unit 2, 81 MW, started 1952 and retired 2002.
- recommendation: Set the replacement link on BDS0 to G100000100948, GEM's retired coal Unit 2. The original Unit 2 steam turbine was kept and now runs on the new unit's steam, so no separate GEM unit exists for it.
  - links: https://www.powermag.com/xcel-energy-to-close-minnesota-coal-plant/ (ok=None, contains_value=None)
  - links: https://www.power-eng.com/emissions/black-dog-demolition-close-up-and-precise/ (ok=None, contains_value=None)
- notes: Open the Power Magazine story at https://www.powermag.com/xcel-energy-to-close-minnesota-coal-plant/. It says 'A repowering project completed in 2002 replaced the original Units 1 and 2 with a 162-MW natural gas combined cycle plant; steam from Unit 5's steam generator powers the original Unit 2 steam turbine.' The EIA-860M table for October 2026 shows retired coal generator 1 at 81 MW, 1952 to June 2002. The 2019 Power Engineering story at https://www.power-eng.com/emissions/black-dog-demolition-close-up-and-precise/ says the conversion began in 1999 when two units were replaced with gas units. GEM's coal row named Unit 2 matches the 81 MW and 1952 to 2002 dates, so it is the best fit. Looked at the Power Magazine story, the Power Engineering story and the EIA-860M retired sheet for a GEM unit ID; none gives one, so the ID is matched from the GEM export by size and dates.

### G100000414304 / Blue Lake power station / 1
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Is there a document stating Backup Power for Blue Lake unit 1?
- finding: The EIA-860M table for October 2026 lists plant 8027 as an electric utility generating plant, but no table or permit text I could open says whether the unit is backup power. The Minnesota Pollution Control Agency permit pages for Xcel Energy Blue Lake sit behind a bot check and the saved index only gave equipment sizes.
- recommendation: Leave Backup Power as no. I looked in the EIA-860M table for October 2026 and the harvested air permit index for site 1860 and found no document that states it.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Looked at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and the harvested permit index at scopes/us-mn/work/permits/L100000402137.md. The permit PDF 13900010-106 dated September 25, 2026 was not read in full. Nothing was found that states Backup Power.

### G100000414303 / Blue Lake power station / 2
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Is there a document stating Backup Power for Blue Lake unit 2?
- finding: The EIA-860M table for October 2026 lists plant 8027 as an electric utility generating plant, but no table or permit text I could open says whether the unit is backup power. The Minnesota Pollution Control Agency permit pages for Xcel Energy Blue Lake sit behind a bot check and the saved index only gave equipment sizes.
- recommendation: Leave Backup Power as no. I looked in the EIA-860M table for October 2026 and the harvested air permit index for site 1860 and found no document that states it.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Looked at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and the harvested permit index at scopes/us-mn/work/permits/L100000402137.md. The permit PDF 13900010-106 dated September 25, 2026 was not read in full. Nothing was found that states Backup Power.

### G100000414302 / Blue Lake power station / 3
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Is there a document stating Backup Power for Blue Lake unit 3?
- finding: The EIA-860M table for October 2026 lists plant 8027 as an electric utility generating plant, but no table or permit text I could open says whether the unit is backup power. The Minnesota Pollution Control Agency permit pages for Xcel Energy Blue Lake sit behind a bot check and the saved index only gave equipment sizes.
- recommendation: Leave Backup Power as no. I looked in the EIA-860M table for October 2026 and the harvested air permit index for site 1860 and found no document that states it.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Looked at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and the harvested permit index at scopes/us-mn/work/permits/L100000402137.md. The permit PDF 13900010-106 dated September 25, 2026 was not read in full. Nothing was found that states Backup Power.

### G100000414301 / Blue Lake power station / 4
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Is there a document stating Backup Power for Blue Lake unit 4?
- finding: The EIA-860M table for October 2026 lists plant 8027 as an electric utility generating plant, but no table or permit text I could open says whether the unit is backup power. The Minnesota Pollution Control Agency permit pages for Xcel Energy Blue Lake sit behind a bot check and the saved index only gave equipment sizes.
- recommendation: Leave Backup Power as no. I looked in the EIA-860M table for October 2026 and the harvested air permit index for site 1860 and found no document that states it.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Looked at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and the harvested permit index at scopes/us-mn/work/permits/L100000402137.md. The permit PDF 13900010-106 dated September 25, 2026 was not read in full. Nothing was found that states Backup Power.

### G100000403254 / Blue Lake power station / 7
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Is there a document stating Backup Power for Blue Lake unit 7?
- finding: The EIA-860M table for October 2026 lists plant 8027 as an electric utility generating plant, but no table or permit text I could open says whether the unit is backup power. The Minnesota Pollution Control Agency permit pages for Xcel Energy Blue Lake sit behind a bot check and the saved index only gave equipment sizes.
- recommendation: Leave Backup Power as no. I looked in the EIA-860M table for October 2026 and the harvested air permit index for site 1860 and found no document that states it.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Looked at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and the harvested permit index at scopes/us-mn/work/permits/L100000402137.md. The permit PDF 13900010-106 dated September 25, 2026 was not read in full. Nothing was found that states Backup Power.

### G100000403255 / Blue Lake power station / 8
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Is there a document stating Backup Power for Blue Lake unit 8?
- finding: The EIA-860M table for October 2026 lists plant 8027 as an electric utility generating plant, but no table or permit text I could open says whether the unit is backup power. The Minnesota Pollution Control Agency permit pages for Xcel Energy Blue Lake sit behind a bot check and the saved index only gave equipment sizes.
- recommendation: Leave Backup Power as no. I looked in the EIA-860M table for October 2026 and the harvested air permit index for site 1860 and found no document that states it.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Looked at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and the harvested permit index at scopes/us-mn/work/permits/L100000402137.md. The permit PDF 13900010-106 dated September 25, 2026 was not read in full. Nothing was found that states Backup Power.

### G100001054401 / Boswell Energy Center / Unit 3, timepoint 2
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Is there any document that states Boswell Unit 3 has no carbon capture?
- finding: No source I opened mentions carbon capture for the Unit 3 gas refuel. The plan pages, the news stories and the utility page only describe a refuel to natural gas.
- recommendation: Leave Carbon capture as no. I looked at the sources listed and found no document that states it either way.
  - links: https://www.mnpower.com/energyforward (ok=None, contains_value=None)
  - links: https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html (ok=None, contains_value=None)
  - links: https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas (ok=None, contains_value=None)
- notes: Where I looked:
- The utility's EnergyForward page at https://www.mnpower.com/energyforward.
- The Mesabi Tribune article at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html.
- The KAXE story at https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas.
None of the three mentions carbon capture. The commission's order itself sits behind a captcha page and was not opened in full.

### G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Does any document place the Minnesota Power 750 MW plant at a named site in Cohasset?
- finding: No document I opened gives a site for the 750 MW. The utility page and news article only say the new gas is part of the Boswell Energy Center plan.
- recommendation: Leave the City as Cohasset for now and look again when Minnesota Power files a site permit.
  - links: https://www.mnpower.com/energyforward (ok=None, contains_value=None)
  - links: https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html (ok=None, contains_value=None)
- notes: I read the utility page at https://www.mnpower.com/energyforward and the Mesabi Tribune article at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html. The commission's resource plan itself, docket E015/RP-25-127, sits behind a bot check and its saved text did not load.

### G100000401634 / Riverside (MN) power station / RIV0
*question about existing data; checklist rows 7 (Validation report errors fixed), 25 (Location data for every entry)*
- about: location
- question: Should the Riverside (MN) power station point move about 630 meters to the plant buildings at 45.0203, -93.2753?
- finding: GEM's point sits on a lawn and ball field about 630 meters north of the plant. The EIA-860M file for October 2026 gives 45.0203, -93.2753 for plant 1927, and a satellite picture of that point shows the plant buildings and stacks on the river bank.
- recommendation: Move the point to 45.0203, -93.2753 and set Location accuracy to exact, citing the EIA-860M file, Operating sheet, plant 1927.
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=45.0203,-93.2753 (ok=None, contains_value=None)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=45.02030,-93.27530 (ok=None, contains_value=None)
- notes: The research places the plant at 45.02030, -93.27530, about 632 m from GEM's point. Location: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, Plant ID 1927 Riverside (MN). Latitude reads 45.0203 and Longitude reads -93.2753 on every row. - GEM's point of 45.02592, -93.27650 sits on an open lawn about 630 meters north of the plant. A satellite picture of that point shows grass and a ball field, with no plant. - A satellite picture of the EIA point shows the plant buildings and stacks on the river bank. The imagery date is unknown. - The EIA file is a government dataset, so the point is exact. Still operating in the October 2026 EIA table. Backup Power: the current value is no. The EIA table and the plant permit records opened for this check do not state whether the unit is backup power. The Pollution Control Agency permit pages need a real browser and were not reachable by plain request. No document was found that states the value, so no source is added. The plant-wide leads in the brief (Amazon Becker, Boswell 3, Lyon County, Great River Energy, Otter Tail, SMMPA and MMPA plans) concern other sites, not this plant. They are answered in the statewide search and need no edit here.

### G100001054590 / Steele Energy Station / 1
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Should Steele Energy Station get a dated pre-construction step of February 2026 from the Commission docket ET9/M-26-146?
- finding: The Commission notice of April 2, 2026 in docket ET9/M-26-146 says the agency filed its applicability request for the Steele Energy Station on February 12, 2026. It describes three 15 MW Solar gas turbines that can burn natural gas or diesel, 45 MW nominal, with software that holds the plant to 49.9 MW, and it finds the plant needs no Commission site permit.
- recommendation: Add a pre-construction step dated February 2026 in the Status Detail and milestone boxes, citing docket ET9/M-26-146, after opening the notice in a browser. Keep the capacity at 49 MW.
  - links: https://www.house.mn.gov/comm/docs/Lnw9_SXvn0egkDabxBDW7g.pdf (ok=None, contains_value=None)
  - links: https://assets.senate.mn/committees/2025-2026/1019_Committee_on_Taxes/SF2615-SES%20Tax%20Exemption%20Memo%20Map%20Sen%20Tax%20(002).pdf (ok=None, contains_value=None)
  - links: https://www.lrl.mn.gov/archive/minutes/senate/2025/taxes/20250327/Taxes_20250327_SF2615-Summary.pdf (ok=None, contains_value=None)
- notes: Where to find it:
- The Commission notice of applicability determination, issued April 2, 2026, eFiling document 20264-229957-01 in docket ET9/M-26-146, Background paragraph: "three new 15 MW (nominal) solar gas turbine generating units, for a combined total nominal capacity of 45 MW". The first paragraph gives the filing date of February 12, 2026.
- The agency's request, document 20263-229174-01 of March 12, 2026, holds the Solar Turbines Titan 130 performance sheets, dual fuel, natural gas and diesel.
- I read both through a real Chrome browser. The eFiling site blocks the link checker and no saved copy exists in the Wayback Machine, so neither is cited as a link.
- Searched the agency fact sheet at https://www.house.mn.gov/comm/docs/Lnw9_SXvn0egkDabxBDW7g.pdf, the Senate tax memo and summary, the Owatonna public utility commission records and the Wayback Machine for a citable copy of the filing date. No citable document gives it.

## Checklist group 2. Blanks and unknowns

Empty or unknown cells that the research filled, and the ones it could not.

### G100001054752 / Amazon Data Center power station / 1
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled)*
**Action:** Set Latitude of unit 1 (G100001054752) to 45.36565, Longitude to -93.84403 and Location accuracy to approximate. They now say 45.3656520, -93.8440250 and approximate, about 0 m away. Add the 2 links below to the Location Data Source box. Keep the links already there. Also set City to Becker, Local area (taluk, county) to Sherburne.
- `Latitude`: `45.3656520` -> `45.36565`
- `Longitude`: `-93.8440250` -> `-93.84403`
- `Location accuracy`: `approximate` -> `approximate`
- `City`: `` -> `Becker`
- `Local area (taluk, county)`: `Becker` -> `Sherburne`
- location now: 45.3656520, -93.8440250 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=45.36565,-93.84403&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=45.36565,-93.84403)
- location proposed: 45.36565, -93.84403 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=45.36565,-93.84403&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=45.36565,-93.84403)
- moved: 0 m
  - Location Data Source: https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=45.36565,-93.84403 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The city comes from the MPR News story at https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker, which names the Becker site near the Sherco plant. Becker is in Sherburne County. The story places the site near the Sherco plant in Becker. The project is still shelved. Amazon paused in May 2025 and I found nothing newer. The petition says about 250 diesel generators from 250 kilowatts to 2.75 MW. No permit from the Pollution Control Agency was found for the fleet.

### G100001054401 / Boswell Energy Center / Unit 3, timepoint 2
*change to an existing unit*
**Action:** Leave Fuel of unit Unit 3, timepoint 2 (G100001054401) as fossil gas: natural gas. It is still correct. Add the link below to the Fuel Data Source box. Keep the links already there.
- `Fuel`: `fossil gas: natural gas` -> `fossil gas: natural gas`
  - Fuel Data Source: https://www.mnpower.com/energyforward (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Fuel: - The utility's EnergyForward page at https://www.mnpower.com/energyforward lists 'Refuel Boswell Unit 3 to natural gas by 2030—355 megawatts'. - The value is the same as GEM's.

### G100001054401 / Boswell Energy Center / Unit 3, timepoint 2
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched)*
**Action:** Set Operator(s) of unit Unit 3, timepoint 2 (G100001054401) to Minnesota Power. The box is empty now. Add the link below to the Operators Data Source box. Keep the links already there.
- `Operator(s)`: `` -> `Minnesota Power`
  - Operators Data Source: https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Operator: - The Mesabi Tribune article at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html says the Minnesota Power resource plan keeps Boswell Energy Center providing baseload power. Minnesota Power runs the plant.

### G100001054550 / Glencoe power station / 1
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled), 42 (Exact location for approximate operating units (optional))*
**Action:** Set Latitude of unit 1 (G100001054550) to 44.77090, Longitude to -94.15820 and Location accuracy to exact. They now say 44.7709000, -94.1582000 and exact, about 0 m away. Add the 2 links below to the Location Data Source box. Keep the links already there. Also set City to Glencoe.
- `Latitude`: `44.7709000` -> `44.77090`
- `Longitude`: `-94.1582000` -> `-94.15820`
- `Location accuracy`: `exact` -> `exact`
- `City`: `` -> `Glencoe`
- location now: 44.7709000, -94.1582000 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.77090,-94.15820&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.77090,-94.15820)
- location proposed: 44.77090, -94.15820 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.77090,-94.15820&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.77090,-94.15820)
- moved: 0 m
- method: taken from a dataset point
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=44.77090,-94.15820 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: City: - The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 1975, is named Glencoe and sits in McLeod County at 44.7709, -94.1582. - The geocoder places the city of Glencoe at 44.76919, -94.15157, about 0.6 km from the plant point, so the plant is in the city. - Pin: https://www.google.com/maps/search/?api=1&query=44.77090,-94.15820 Operating and unchanged. The capacity of 39.5 MW matches the sum of the eight EIA rows. The location is already marked exact, so the coordinates were left alone. The city was filled from the EIA table and the map. The major area could not be filled. The statewide leads in the plan are answered in the statewide search; this plant's file covers only the points below. They belong to the scope-wide pass.

### G100001054511 / Inver Hills power station / 1
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled), 42 (Exact location for approximate operating units (optional))*
**Action:** Set Latitude of unit 1 (G100001054511) to 44.78100, Longitude to -93.04200 and Location accuracy to exact. They now say 44.7810000, -93.0420000 and exact, about 0 m away. Add the link below to the Location Data Source box. Keep the links already there. Also set City to Inver Grove Heights.
- `Latitude`: `44.7810000` -> `44.78100`
- `Longitude`: `-93.0420000` -> `-93.04200`
- `Location accuracy`: `exact` -> `exact`
- `City`: `` -> `Inver Grove Heights`
- location now: 44.7810000, -93.0420000 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.78100,-93.04200&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.78100,-93.04200)
- location proposed: 44.78100, -93.04200 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.78100,-93.04200&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.78100,-93.04200)
- moved: 0 m
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=44.78100,-93.04200 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The Minnesota Pollution Control Agency What's in My Neighborhood record for site 2343, https://webapp.pca.state.mn.us/wimn/site/2343, lists Xcel Energy - Inver Hills Generating Plant in Inver Grove Heights, Dakota County. That page needs a real browser, so I read it from the harvested permit index. The pin link is the location reference. EIA also lists generators 7 and 8 at this plant, two 1.8 MW diesel standby engines, which are below the threshold and are not added. The state air permit file lists small engines only and gives no backup-power statement for the gas turbines.

### G100001054575 / Lyon power station / 1
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled)*
**Action:** Set Latitude of all 2 units of Lyon power station to 44.22617, Longitude to -95.75362 and Location accuracy to approximate. They now say 44.4275950, -95.8845710 and approximate, about 24.7 km away. Add the 5 links below to the Location Data Source box on each unit. Keep the links already there. Also set City to Garvin.
- `Latitude`: `44.4275950` -> `44.22617`
- `Longitude`: `-95.8845710` -> `-95.75362`
- `Location accuracy`: `approximate` -> `approximate`
- `City`: `` -> `Garvin`
- location now: 44.4275950, -95.8845710 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.42759,-95.88457&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.42759,-95.88457)
- location proposed: 44.22617, -95.75362 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.22617,-95.75362&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.22617,-95.75362)
- moved: 24.7 km
- method: placed from a site reference in a document
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=44.226167,-95.75362 (ok=True, contains_value=True)
  - Location Data Source: https://puc.eip.mn.gov/web/project/16322 (ok=True, contains_value=True)
  - Location Data Source: https://www.marshallindependent.com/news/local-news/2026/04/garvin-generator-plant-moves-forward/ (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=44.22617,-95.75362 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Location: - GEM's point of 44.42759, -95.88457 is about 25 km from the site, near Marshall. - The EIA-860M file for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Planned, plant 69537, gives 44.226167, -95.75362. That is about 1.2 km north of Garvin. - The site permit findings in docket G002/GS-25-154, read from the saved harvest, place the plant about one mile north of Garvin in Section 23 of Custer Township, next to the Garvin substation. The federal point fits that. - No satellite picture was taken of this point, so the accuracy stays approximate. City: - The state project page at https://puc.eip.mn.gov/web/project/16322 says the plant is adjacent to the proposed Garvin Substation. - The Marshall Independent story at https://www.marshallindependent.com/news/local-news/2026/04/garvin-generator-plant-moves-forward/ says the plant 'will be located next to the Garvin substation'. The state air permit gives the address as Corner of Highway 59th and 120th St, Garvin. Both units are one project, two F-class simple cycle turbines of about 210 MW each. Construction began in 2026 and operation is planned for December 2028. The commission found the plant in service date to be December 2028 in its April 2026 order. The move of about 25 km is from a point near Marshall to the federal file's point next to the Garvin substation site. No satellite picture was taken.

### G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled), 37 (IRP box ticked on every IRP project (US only))*
**Action:** Set Latitude of unit Unit 1 IRP (G100001074416) to 47.26209, Longitude to -93.65300 and Location accuracy to approximate. They now say 46.2807000, -94.3053000 and approximate, about 119.9 km away. Add the 2 links below to the Location Data Source box. Keep the links already there. Also set City to Cohasset.
- `Latitude`: `46.2807000` -> `47.26209`
- `Longitude`: `-94.3053000` -> `-93.65300`
- `Location accuracy`: `approximate` -> `approximate`
- `City`: `` -> `Cohasset`
- location now: 46.2807000, -94.3053000 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=46.28070,-94.30530&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=46.28070,-94.30530)
- location proposed: 47.26209, -93.65300 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=47.26209,-93.65300&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=47.26209,-93.65300)
- moved: 119.9 km
- method: placed from a site reference in a document
- needs a second look: yes
  - Location Data Source: https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=47.26209,-93.65300 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Location: - GEM's point of 46.2807, -94.3053 is in central Minnesota and not tied to any named site. - The Mesabi Tribune article at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html places the 750 MW of new gas with the Boswell Energy Center plan. The exact site on the Boswell grounds is not named, so I used the plant point of Boswell Energy Center, 47.26209, -93.65300, which GEM already holds as exact for the Boswell record. This plant stays approximate. See the Latitude note. The point is the existing Boswell plant, not a chosen site for the new unit. City: - The Mesabi Tribune article at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html says the plan adds about 1,000 megawatts of natural gas capacity at Boswell Energy Center, 355 MW by refueling Unit 3 and 750 MW of new gas. Boswell Energy Center is in Cohasset, Itasca County. - So the nearest city is Cohasset. The pin link is https://www.google.com/maps/search/?api=1&query=47.26209,-93.65300. This row is the 750 MW new gas plant from the Minnesota Power resource plan. The commission rejected it as premature on September 10, 2026. The 2035 start year is the plan's own date and is no longer approved. The move is over 100 km. It rests on a news article that puts the 750 MW with the Boswell plan, and the plan reading found the company named the Boswell site in June 2026. The Commission has denied the plant and its order tells the company to look first at the Boswell and Hibbard sites for any new plant.

### G100001054544 / Minnesota River power station / 1
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled), 42 (Exact location for approximate operating units (optional))*
**Action:** Set Latitude of unit 1 (G100001054544) to 44.79523, Longitude to -93.58101 and Location accuracy to exact. They now say 44.7952300, -93.5810100 and exact, about 0 m away. Add the 2 links below to the Location Data Source box. Keep the links already there. Also set City to Chaska.
- `Latitude`: `44.7952300` -> `44.79523`
- `Longitude`: `-93.5810100` -> `-93.58101`
- `Location accuracy`: `exact` -> `exact`
- `City`: `` -> `Chaska`
- location now: 44.7952300, -93.5810100 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.79523,-93.58101&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.79523,-93.58101)
- location proposed: 44.79523, -93.58101 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.79523,-93.58101&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.79523,-93.58101)
- moved: 0 m
  - Location Data Source: https://www.mmpa.org/power-supply/minnesota-river-station/ (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=44.79523,-93.58101 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: City. Where to find it: - The agency page at https://www.mmpa.org/power-supply/minnesota-river-station/ says the station 'consists of an electric generation plant and a distribution substation located in Chaska, Minnesota'. - Pin for the existing point: https://www.google.com/maps/search/?api=1&query=44.79523,-93.58101. - Major area: I found no document naming a district, so it stays blank. Still operating. No retirement, mothballing or completed sale found. The owner and fuel questions are raised separately.

### G100001054547 / Shakopee Energy Park power station / 1
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled), 42 (Exact location for approximate operating units (optional))*
**Action:** Set Latitude of unit 1 (G100001054547) to 44.78361, Longitude to -93.48111 and Location accuracy to exact. They now say 44.7836100, -93.4811100 and exact, about 0 m away. Add the 2 links below to the Location Data Source box. Keep the links already there. Also set City to Shakopee.
- `Latitude`: `44.7836100` -> `44.78361`
- `Longitude`: `-93.4811100` -> `-93.48111`
- `Location accuracy`: `exact` -> `exact`
- `City`: `` -> `Shakopee`
- location now: 44.7836100, -93.4811100 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.78361,-93.48111&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.78361,-93.48111)
- location proposed: 44.78361, -93.48111 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.78361,-93.48111&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.78361,-93.48111)
- moved: 0 m
  - Location Data Source: https://www.mmpa.org/power-supply/shakopee-energy-park/ (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=44.78361,-93.48111 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: City: - Open the Minnesota Municipal Power Agency page at https://www.mmpa.org/power-supply/shakopee-energy-park/. It describes Shakopee Energy Park, natural gas reciprocating engines, as in commercial operation. - The geocoder places 'Shakopee Energy Park' in Shakopee, Scott County, 0 km from GEM's point. - The air permit record at https://webapp.pca.state.mn.us/wimn/site/151265 also lists the site in Shakopee. That page needs a real browser, so it is not cited. Still operating in the October 2026 EIA table. No retirement, mothballing or owner change was found there. Backup Power: the current value is no. The EIA table and the plant permit records opened for this check do not state whether the unit is backup power. The Pollution Control Agency permit pages need a real browser and were not reachable by plain request. No document was found that states the value, so no source is added. Major area was left blank because no document gives one.

### G100001054590 / Steele Energy Station / 1
*change to an existing unit; checklist rows 25 (Location data for every entry)*
**Action:** Set Latitude of unit 1 (G100001054590) to 44.08430, Longitude to -93.26720 and Location accuracy to approximate. They now say 44.0886730, -93.2240230 and approximate, about 3.5 km away. Add the 2 links below to the Location Data Source box. Keep the links already there.
- `Latitude`: `44.0886730` -> `44.08430`
- `Longitude`: `-93.2240230` -> `-93.26720`
- `Location accuracy`: `approximate` -> `approximate`
- location now: 44.0886730, -93.2240230 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.08867,-93.22402&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.08867,-93.22402)
- location proposed: 44.08430, -93.26720 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.08430,-93.26720&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.08430,-93.26720)
- moved: 3.5 km
- method: placed from a site reference in a document
- needs a second look: yes
  - Location Data Source: https://www.house.mn.gov/comm/docs/Lnw9_SXvn0egkDabxBDW7g.pdf (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=44.08430,-93.26720 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: This moves the point about 3.1 km west of the current point, to the corner named in the fact sheet. Location: - Open https://www.house.mn.gov/comm/docs/Lnw9_SXvn0egkDabxBDW7g.pdf page 1. Under Location & Site Plan it reads 'NW 32nd Ave. & SW 8th St. in Owatonna'. - The existing Owatonna Energy Station sits at 44.08525, -93.26237 in the EIA-860M table for October 2026, and 32nd Avenue Northwest geocodes near longitude -93.267. The satellite picture at that corner shows a road crossing and industrial lots. Imagery date is unknown. The exact parcel is not shown, so the point is approximate. This is the longitude of the road corner named in the fact sheet. See the Latitude note. The fact sheet names a road corner, not a parcel or an address, and no coordinates are published. So the point stays approximate. The unit stays pre-construction. The newest document is an April 6, 2026 agency memo to the state House that calls the plant a new 49 MW plant to be built in Owatonna and says it is in the early design stage. I found no start year, turbine model or later construction report. No document I read says whether the plant is for backup power, so I left Backup Power alone. The corner could not be tied to a parcel, and GEM's current point is 3.1 km away on the east side of Owatonna.

### G100001054752 / Amazon Data Center power station / 1
*question about existing data; checklist rows 25 (Location data for every entry)*
- about: location
- question: Where exactly is the Amazon Becker parcel?
- finding: GEM's point at 45.36565, -93.84403 sits inside a solar array near the Sherco plant, not on a data center parcel. The petition and news say only that Amazon bought about 350 acres next to the Sherco plant in Becker.
- recommendation: Leave the point approximate until the Becker or Sherburne County parcel record names the site.
  - links: https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker (ok=None, contains_value=None)
- notes: Sources: https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker and the December 27, 2024 commission petition, which says the data center is 'adjacent to Xcel Energy's Sherburne County Generating Facility (Sherco Plant)'. I looked at satellite imagery of the current point. A search for the parcel address found nothing. Imagery date is unknown.

### Cambridge Station power plant
*question about existing data*
- about: Fuel
- question: Should the fuel of Cambridge unit GT2 now list fuel oil as well as natural gas?
- finding: Great River Energy told the commission on June 15, 2026 that the Cambridge 2 unit now has a dual fuel system for natural gas and ultra-low-sulfur diesel, commissioned in fall 2025, and that it burned diesel for 74.42 hours in November 2025 during testing. GEM lists natural gas only.
- recommendation: Change the fuel of GT2 to natural gas and fuel oil, and cite the June 15, 2026 filing in docket ET2/GS-22-122 for the dual fuel system.
- notes: The filing is in the commission eFiling system, which the document verifier cannot read, so it is not cited as a link. It was read from the saved copy. The first page has the report and Table 1. The 2022 application of March 11, 2022 describes the dual fuel burner conversion, a 500,000 gallon fuel oil tank and a 450,000 gallon water tank on page 2. The commission approved the alteration by order dated December 7, 2023.
- Great River Energy's compliance filing of June 15, 2026 in docket ET2/GS-22-122, eFiling document 20266-232923-01, says the Cambridge Unit 2 peaking plant ran on ultra-low-sulfur diesel only during November 2025, using its new dual-fuel system. Read through a real Chrome browser; the eFiling site blocks the link checker and no saved copy is in the Wayback Machine, so it is not cited as a link.

### Cannon Falls energy center
*question about existing data*
- about: Capacity (MW)
- question: Is Cannon Falls 357 MW rather than 346 MW, and is a 45 to 70 MW upsizing planned?
- finding: Xcel Energy documents give the plant as 356 or 357 MW. GEM has two units of 173 MW, 346 MW in all. A December 2025 Xcel petition proposes upsizing the plant by 45 to 70 MW.
- recommendation: Check the unit nameplates in the plant's air permit and, if they total 357 MW, correct the unit capacities. Add a Notes line about the proposed 45 to 70 MW upsizing and do not add a unit until the Commission approves it.
  - links: https://www.xcelenergy.com/staticfiles/xe-responsive/Company/Rates%20&%20Regulations/Resource%20Plans/02%202024%20to%202040%20Upper%20Midwest%20IRP%20Appendices%20A%20thru%20N.pdf (ok=True, contains_value=True)
- notes: The Xcel plan appendices at the link list Cannon Falls in the existing fleet table, which gives 356 MW. The order of April 21, 2025 says '357 MW natural gas combustion-turbine facility located in Cannon Falls'. The December 3, 2025 expedited study petition, PDF page 14, says the project 'involves upsizing the existing 357 MW natural gas facility to add between 45 and 70 MWs'. Both documents are on the eFiling site. This is an upsizing of an existing plant, not a new plant.

### G100001054575 / Lyon power station / 1
*question about existing data*
- about: Fuel
- question: Should Lyon unit fuel drop diesel and read natural gas only?
- finding: The state air permit describes two simple cycle turbines that burn pipeline natural gas, with diesel only for two emergency generators and a fire pump. No source says the turbines burn diesel.
- recommendation: Change fuel on units 1 and 2 to fossil gas: natural gas, unless a person finds a document that names fuel oil for the turbines.
  - links: https://puc.eip.mn.gov/web/project/16322 (ok=None, contains_value=None)
- notes: Open the state air permit 08300074-101 dated April 16, 2026, section 3, the facility description, which says 'capable of firing pipeline natural gas and pipeline natural gas/hydrogen blends up to 30 percent hydrogen by volume, two diesel-fired emergency generators, one diesel-fired emergency fire pump'. The state project page at https://puc.eip.mn.gov/web/project/16322 lists 'diesel backup generators' under supporting equipment. The permit is behind a bot check, so it has no public link here. Great River Energy's plan names fuel oil backup for its own new turbines, not these.

### G100001054544 / Minnesota River power station / 1
*question about existing data*
- about: Fuel
- question: Should fuel oil be added as a second fuel for the Minnesota River power station?
- finding: The agency page lists the plant as dual fuel, natural gas and fuel oil, but the 2024 air permit says the turbine only operates on natural gas, and EIA lists natural gas only.
- recommendation: Keep the fuel as fossil gas: natural gas. The permit allows fuel oil only after a notice and a test that no document shows has happened.
  - links: https://www.mmpa.org/power-supply/minnesota-river-station/ (ok=None, contains_value=None)
- notes: Open https://www.mmpa.org/power-supply/minnesota-river-station/ and see the fact list that shows 49 MW and Dual-fuel (natural gas and fuel oil). The EIA-860M file at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx shows only NG for generator UOO1. The Pollution Control Agency permit of September 25, 2024, 01900059-102, facility description, read from the saved harvest copy of the record at https://webapp.pca.state.mn.us/wimn/site/52601, says: "At the time of permit issuance, the turbine only operates on natural gas." Burning No. 2 fuel oil needs a notice to the agency and a performance test first. The record site blocks the link checker, so the permit is not cited as a link.

### G100001054587 / Rochester power station / 1
*question about existing data; checklist rows 25 (Location data for every entry)*
- about: location
- question: Where is the Mt Simon site that this Rochester row stands for?
- finding: No document I opened gives an address or point for Mt Simon Station. GEM's point is only the Rochester area.
- recommendation: Leave the point alone. Look for the air permit application or the board packet that names the site, then set the point and make it exact.
  - links: https://web.archive.org/web/20250701051007/https://cms.cws.net/content/rpu.org/files/Power%20Supply%20Resource%20Plan%20-Mt%20Simon%20Station%20%20Update%20May%202025%20R1.pdf (ok=None, contains_value=None)
  - links: https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf (ok=None, contains_value=None)
  - links: https://web.archive.org/web/20251105041857/https://cms.cws.net/content/rpu.org/files/5_C_%20Authorization%20for%20Mt_%20Simon%20Station%20Development%20Activities.pdf (ok=None, contains_value=None)
- notes: Looked at: the three board presentations at https://web.archive.org/web/20250701051007/https://cms.cws.net/content/rpu.org/files/Power%20Supply%20Resource%20Plan%20-Mt%20Simon%20Station%20%20Update%20May%202025%20R1.pdf, https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf and https://web.archive.org/web/20251105041857/https://cms.cws.net/content/rpu.org/files/5_C_%20Authorization%20for%20Mt_%20Simon%20Station%20Development%20Activities.pdf, and the state air permit harvest, which has no Mt Simon record. The existing source https://web.archive.org/web/20250724151542/https://www.sierraclub.org/minnesota/blog/2024/06/pass-gas-stop-pollution-inside-and-out, a saved Sierra Club page from June 2024, says only that the utility 'is considering including a 50-megawatt gas peaker plant'.

### G100000414073 / St Bonifacius power station / 1
*question about existing data*
- about: Capacity (MW)
- question: Should St Bonifacius stay one unit at 61.2 MW when the air permit describes two turbines?
- finding: The air permit of January 17, 2025 says the plant has two identical diesel fired combustion turbines that drive a single electric generator of about 72 MW. The EIA-860M file for October 2026 lists one generator with a nameplate of 61.2 MW.
- recommendation: Keep one unit at 61.2 MW, the EIA nameplate. The two turbines drive one generator, so they are one unit.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Where to find it:
- The Pollution Control Agency permit 01900010-102 of January 17, 2025, facility description: "two identical simple cycle diesel fired combustion turbines (EQUI 2 and EQUI 3). The turbines power a single electric generator with an output capacity of approximately 72 megawatt (MW)". Read from the saved harvest copy of the record at https://webapp.pca.state.mn.us/wimn/site/721, which blocks the link checker.
- The EIA-860M file at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 6824 St Bonifacius, generator 1, nameplate 61.2 MW, net summer 59 MW, net winter 76 MW.
- The Great River Energy plan lists the unit at 75 MW, a winter rating.

### G100001054590 / Steele Energy Station / 1
*question about existing data; checklist rows 11 (Every unit has a unit name)*
- about: identity
- question: Is EIA plant 2003 Owatonna the same site as Steele Energy Station?
- finding: No. EIA plant 2003 is the older Owatonna power plant, with a 19 MW combustion turbine from 1982 and two retired steam units. Steele Energy Station is a new 49 MW plant that the 2026 agency memo and the 2025 Senate summary say is still to be built, so it has no EIA plant code yet.
- recommendation: Do not link plant 2003 to Steele Energy Station. Leave Other IDs blank until EIA lists the new plant.
  - links: https://www.house.mn.gov/comm/docs/Lnw9_SXvn0egkDabxBDW7g.pdf (ok=None, contains_value=None)
  - links: https://www.lrl.mn.gov/archive/minutes/senate/2025/taxes/20250327/Taxes_20250327_SF2615-Summary.pdf (ok=None, contains_value=None)
- notes: Sources:
- The fact sheet at https://www.house.mn.gov/comm/docs/Lnw9_SXvn0egkDabxBDW7g.pdf page 1 calls Steele a new plant and separates it from the existing Owatonna Energy Station.
- The March 26, 2025 Senate summary at https://www.lrl.mn.gov/archive/minutes/senate/2025/taxes/20250327/Taxes_20250327_SF2615-Summary.pdf says SF 2615 gives a tax exemption for 'a proposed power plant to be built in Owatonna'.
- The EIA-860M table for October 2026 lists plant 2003 Owatonna with generator 7 as operating, and plant 60254 Owatonna Energy Station with four 9.7 MW engines. Neither is Steele.

## Checklist group 3. Status and timeline

Status changes, start and retirement years, planned retirements, Latest Activity.

### G100001054752 / Amazon Data Center power station / 1
*change to an existing unit; checklist rows 24 (Presumed cancelled or shelved units have a Latest Activity date and source)*
**Action:** Set Latest Activity of unit 1 (G100001054752) to Year: 2025, Month: 5, Day: 23. The box is empty now. Add the link below to the Latest Activity Data Source box. Keep the links already there.
- `Latest Activity`: `` -> `Year: 2025, Month: 5, Day: 23`
  - Latest Activity Data Source: https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The newest dated report I found is more than a year old. Latest Activity: - Open https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker. A May 23, 2025 MPR News story says 'Amazon is pausing plans to build a large data center' in Becker and is 'suspending its development activities in Minnesota'. - A web search found no 2026 news of a revival. The city's 2026 records say Amazon halted the project.

### G100001054752 / Amazon Data Center power station / 1
*change to an existing unit; checklist rows 24 (Presumed cancelled or shelved units have a Latest Activity date and source), 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Set Status Detail of unit 1 (G100001054752) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

Amazon paused the Becker data center in May 2025. The Public Utilities Commission had found in February 2025 that the 250 backup diesel generators needed a certificate of need.

https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker
https://www.datacenterfrontier.com/energy/article/55269574/minnesota-puc-says-no-to-amazons-bid-to-fast-track-250-diesel-generators-for-data-center
- `Status Detail`: `` -> `Amazon paused the Becker data center in May 2025. The Public Utilities Commission had found in February 2025 that the 250 backup diesel generators needed a certificate of need.

https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker
https://www.datacenterfrontier.com/energy/article/55269574/minnesota-puc-says-no-to-amazons-bid-to-fast-track-250-diesel-generators-for-data-center`
  - Status Detail: https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker (ok=True, contains_value=True)
  - Status Detail: https://www.datacenterfrontier.com/energy/article/55269574/minnesota-puc-says-no-to-amazons-bid-to-fast-track-250-diesel-generators-for-data-center (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: This is a new line for the top of Status Detail. What the sources say: - https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker is dated May 23, 2025 and says Amazon told the city it is suspending development, including the Becker site. Amazon keeps the land. - https://www.datacenterfrontier.com/energy/article/55269574/minnesota-puc-says-no-to-amazons-bid-to-fast-track-250-diesel-generators-for-data-center reports that regulators denied the exemption request at the end of February 2025.

### G100000403253 / Black Dog Generating Station / 6-1
*change to an existing unit; checklist rows 21 (Planned retirements searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Planned retire of unit 6-1 (G100000403253) as 2058. It is still correct. Add the link below to the Planned Retire Data Source box. Keep the links already there.
- `Planned retire`: `2058` -> `2058`
  - Planned Retire Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The plan still holds. Planned retire: - The EIA-860M table for October 2026, Operating sheet, plant 1904 Black Dog, generator 6-1: status operating, nameplate 238.0 MW, operating April 2018, planned retirement December 2058. Still operating with the 2058 retirement unchanged. I found no owner change or mothballing. No document states Backup Power, so it is left as is.

### G100000401632 / Black Dog Generating Station / BDS0
*change to an existing unit; checklist rows 21 (Planned retirements searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Planned retire of unit BDS0 (G100000401632) as 2031. It is still correct. Add the link below to the Planned Retire Data Source box. Keep the links already there.
- `Planned retire`: `2031` -> `2031`
  - Planned Retire Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The plan still holds. Planned retire: - The EIA-860M table for October 2026, Operating sheet, plant 1904, generators 2 (136.9 MW, steam) and 5 (187.9 MW, turbine), unit code BDS0: both operating with planned retirement December 2031. Still operating with the 2031 retirement unchanged. I found no owner change or mothballing. No document states Backup Power, so it is left as is.

### G100001054401 / Boswell Energy Center / Unit 3, timepoint 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** Leave Status of unit Unit 3, timepoint 2 (G100001054401) as announced. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `announced` -> `announced`
  - Status Data Source: https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: The unit stays announced. Status: - A Mesabi Tribune article from March 4, 2025 at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html says Unit 3 would be refueled from coal to natural gas by 2030 under the plan filed Monday with the Public Utilities Commission. - A KAXE radio news story from September 11, 2026 at https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas says the commission approved the Unit 3 gas refuel on Thursday, September 10, 2026. No construction or permit application is reported, so the unit is not yet pre-construction. Why the federal table reads differently: - The brief pointed to plant 2020 in the October 2026 federal generator table. That plant code is Wells IC, not Boswell. Boswell is plant 1893. There, Unit 3 is a 364.5 MW coal steam unit, status operating, operating year 1973. That is the coal unit, which GEM tracks in its coal tracker. This record is the planned gas conversion, so announced is correct. The Unit 3 gas refuel was approved by the commission on September 10, 2026 and is still announced. No turbine or boiler maker, no construction start and no air permit for the gas work were found in the sources read. The existing Notes text says retirement of Unit 3 was planned for 2029 or 2030 and Unit 4 for 2035. The new plan keeps Unit 4 on coal for now, so a person should read that note again.

### G100001054401 / Boswell Energy Center / Unit 3, timepoint 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** Set Status Detail of unit Unit 3, timepoint 2 (G100001054401) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

September 10, 2026: the Minnesota Public Utilities Commission approved Minnesota Power's plan to refuel Boswell Unit 3 with natural gas by 2030. It put the decision on Unit 4 off to the next resource plan. March 3, 2025: Minnesota Power filed its 2025 to 2039 resource plan proposing to refuel Unit 3 with natural gas by 2030.

https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas
https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html
- `Status Detail`: `` -> `September 10, 2026: the Minnesota Public Utilities Commission approved Minnesota Power's plan to refuel Boswell Unit 3 with natural gas by 2030. It put the decision on Unit 4 off to the next resource plan. March 3, 2025: Minnesota Power filed its 2025 to 2039 resource plan proposing to refuel Unit 3 with natural gas by 2030.

https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas
https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html`
  - Status Detail: https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas (ok=True, contains_value=True)
  - Status Detail: https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Status Detail: - The KAXE story at https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas says the commission approved the refuel on September 10, 2026 and moved the Unit 4 decision to the next plan. - The Mesabi Tribune article at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html says the plan was filed on Monday, and the article is dated March 4, 2025.

### G100001054401 / Boswell Energy Center / Unit 3, timepoint 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Start year of unit Unit 3, timepoint 2 (G100001054401) as 2030. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `2030` -> `2030`
  - Start Year Data Source: https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Start year: - The KAXE story at https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas says 'The PUC approved Minnesota Power's plan to refuel Unit 3 with gas by 2030.' - The Mesabi Tribune article at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html says Unit 3 would be refueled to run on natural gas by 2030. - The source year for the scheduled event is 2026. The person applying it adds a new scheduled event and does not change an existing one.

### G100001054401 / Boswell Energy Center / Unit 3, timepoint 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Owner(s) of unit Unit 3, timepoint 2 (G100001054401) as ALLETE Inc [100%]. It is still correct. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `ALLETE Inc [100%]` -> `ALLETE Inc [100%]`
  - Owners Data Source: https://web.archive.org/web/20250919225843/https://investor.allete.com/node/22976 (ok=True, contains_value=True)
  - Owners Data Source: https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html (ok=True, contains_value=True)
- confidence: medium (independent: True)
- notes: Owner: - A saved copy of an ALLETE press release at https://web.archive.org/web/20250919225843/https://investor.allete.com/node/22976 announces the Minnesota Power resource plan and says the plan ceases coal use at the Boswell Energy Center in Cohasset. Minnesota Power is the ALLETE utility that holds Boswell. - The release does not use the word owner.

### G100001054575 / Lyon power station / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 50 (Other last-minute status changes checked)*
**Action:** Set Status of unit 1 (G100001054575) to construction. It now says pre-construction. Add the 2 links below to the Status Data Source box. Keep the links already there.
- `Status`: `pre-construction` -> `construction`
- milestone `construction`: August 2026 (https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/; https://pgjonline.com/news/2026/august/xcel-energy-kicks-off-construction-on-key-southwest-minnesota-energy-projects)
- milestone `pre-construction`: March 2025 (https://puc.eip.mn.gov/web/project/16322)
  - Status Data Source: https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ (ok=True, contains_value=True)
  - Status Data Source: https://pgjonline.com/news/2026/august/xcel-energy-kicks-off-construction-on-key-southwest-minnesota-energy-projects (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: The unit has moved from pre-construction to construction. Status: - A Marshall Independent story from August 3, 2026 at https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ says 'Work is now underway for a pair of major energy projects in Lyon County' and names the Lyon County Generating Station, a 420 megawatt natural gas peaking plant near Garvin. - An Xcel Energy release printed by Pipeline and Gas Journal on August 7, 2026 at https://pgjonline.com/news/2026/august/xcel-energy-kicks-off-construction-on-key-southwest-minnesota-energy-projects says Xcel Energy 'broke ground' on the Lyon County Generating Station. - A radio story from April 30, 2026 at https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/ says construction would start this summer, after the commission approved the plant that week. - The two reports come from separate publishers. The release is also printed by Transmission and Distribution World at https://www.tdworld.com/overhead-transmission/news/55398612/xcel-energy-breaks-ground-on-minnesota-transmission-generation-projects and counts as one source. Both units are one project, two F-class simple cycle turbines of about 210 MW each. Construction began in 2026 and operation is planned for December 2028. The commission found the plant in service date to be December 2028 in its April 2026 order.

### G100001054575 / Lyon power station / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Set Status Detail of unit 1 (G100001054575) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

August 3, 2026: Xcel Energy held a groundbreaking and work was reported under way on the Lyon County Generating Station near Garvin, with completion planned in 2028. April 2026: the Minnesota Public Utilities Commission approved the plant. March 14, 2025: Xcel Energy filed its certificate of need application.

https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/
https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/
https://puc.eip.mn.gov/web/project/16322
- `Status Detail`: `` -> `August 3, 2026: Xcel Energy held a groundbreaking and work was reported under way on the Lyon County Generating Station near Garvin, with completion planned in 2028. April 2026: the Minnesota Public Utilities Commission approved the plant. March 14, 2025: Xcel Energy filed its certificate of need application.

https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/
https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/
https://puc.eip.mn.gov/web/project/16322`
  - Status Detail: https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ (ok=True, contains_value=True)
  - Status Detail: https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/ (ok=True, contains_value=True)
  - Status Detail: https://puc.eip.mn.gov/web/project/16322 (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Status Detail: - The Marshall Independent story at https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ gives the August 3, 2026 groundbreaking and the 2028 completion plan. - The radio story at https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/ is dated April 30, 2026 and says the commission gave approvals that week. - The state project page at https://puc.eip.mn.gov/web/project/16322 lists docket 25-145. The filing letter dated March 14, 2025 is in the commission's electronic docket, which sits behind a bot check and was read from the saved copy.

### G100001054575 / Lyon power station / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 18 (Unknown start year rechecked)*
**Action:** Set Start year of unit 1 (G100001054575) to 2028. The box is empty now. Add the 2 links below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `` -> `2028`
  - Start Year Data Source: https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ (ok=True, contains_value=True)
  - Start Year Data Source: https://www.marshallindependent.com/news/local-news/2025/04/a-closer-look-at-planned-garvin-power-plant/ (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Start year: - The Marshall Independent story at https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ says both the transmission line and the Lyon County peaking plant 'are planned to be completed in 2028'. - An earlier story from April 2025 at https://www.marshallindependent.com/news/local-news/2025/04/a-closer-look-at-planned-garvin-power-plant/ gives the same goal, operation in 2028. - The commission order of April 2026 says December 2028. The person applying it adds a new scheduled event with source year 2026.

### G100001054575 / Lyon power station / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 17 (Unknown technology rechecked)*
**Action:** Set Turbine/Engine Technology of unit 1 (G100001054575) to gas turbine. It now says combined cycle. Add the 2 links below to the Turbine/Engine Technology Data Source box. Keep the links already there.
- `Turbine/Engine Technology`: `combined cycle` -> `gas turbine`
  - Turbine/Engine Technology Data Source: https://puc.eip.mn.gov/web/project/16322 (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Technology: - GEM shows combined cycle. The state project page at https://puc.eip.mn.gov/web/project/16322 describes only 'two combustion turbines' with no steam turbine or heat recovery unit. - The Marshall Independent story at https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ calls the plant a natural gas peaking plant. - The state air permit of April 16, 2026, number 08300074-101, says in section 3, the facility description, that the plant is composed of 'two F-Class General Electric simple cycle combustion turbines'. That permit sits behind a bot check and could not be linked here. The commission's April 2026 report from the administrative law judge says in its findings that the units are simple cycle. - So the correct value is gas turbine, not combined cycle. The permit names the turbine make as General Electric, F-class. The model is not given, so I did not report a model.

### G100001054575 / Lyon power station / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Owner(s) of unit 1 (G100001054575) as Xcel Energy Inc [100%]. It is still correct. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Xcel Energy Inc [100%]` -> `Xcel Energy Inc [100%]`
  - Owners Data Source: https://puc.eip.mn.gov/web/project/16322 (ok=True, contains_value=True)
  - Owners Data Source: https://www.marshallindependent.com/news/local-news/2026/04/garvin-generator-plant-moves-forward/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Owner: - The state project page at https://puc.eip.mn.gov/web/project/16322 names the applicant as 'Northern States Power DBA Xcel Energy' and says 'Xcel Energy will own the parcels on which the Project will be constructed'. - The Marshall Independent story from April 2026 at https://www.marshallindependent.com/news/local-news/2026/04/garvin-generator-plant-moves-forward/ attributes the plant to Xcel Energy. - The legal owner is probably Northern States Power Company, the Minnesota Xcel subsidiary. I leave GEM's value as it stands.

### G100001054575 / Lyon power station / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Fuel of unit 1 (G100001054575) as it is. Add the 1 link below to the Fuel Data Source box. Keep the links already there.
- `Fuel`: `fossil gas: natural gas, fossil liquids: diesel` -> `fossil gas: natural gas, fossil liquids: diesel`
  - Fuel Data Source: https://web.archive.org/web/20250602170440/https://apps.commerce.state.mn.us/web/project/16322 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The value is unchanged. The source box already holds a link to a page that is gone from its old address (https://apps.commerce.state.mn.us/web/project/16322). The Internet Archive kept a saved copy of that page, which was read and states the value. The saved copy is added to the box next to the old link.

### G100001054575 / Lyon power station / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Capacity (MW) of unit 1 (G100001054575) as it is. Add the 1 link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `210.0` -> `210.0`
  - Capacity Data Source: https://web.archive.org/web/20250602170440/https://apps.commerce.state.mn.us/web/project/16322 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The value is unchanged. The source box already holds a link to a page that is gone from its old address (https://apps.commerce.state.mn.us/web/project/16322). The Internet Archive kept a saved copy of that page, which was read and states the value. The saved copy is added to the box next to the old link.

### G100001071896 / Lyon power station / 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 50 (Other last-minute status changes checked)*
**Action:** Set Status of unit 2 (G100001071896) to construction. It now says pre-construction. Add the 2 links below to the Status Data Source box. Keep the links already there.
- `Status`: `pre-construction` -> `construction`
- milestone `construction`: August 2026 (https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/; https://pgjonline.com/news/2026/august/xcel-energy-kicks-off-construction-on-key-southwest-minnesota-energy-projects)
- milestone `pre-construction`: March 2025 (https://puc.eip.mn.gov/web/project/16322)
  - Status Data Source: https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ (ok=True, contains_value=True)
  - Status Data Source: https://pgjonline.com/news/2026/august/xcel-energy-kicks-off-construction-on-key-southwest-minnesota-energy-projects (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: The unit has moved from pre-construction to construction. Status: - A Marshall Independent story from August 3, 2026 at https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ says 'Work is now underway for a pair of major energy projects in Lyon County' and names the Lyon County Generating Station, a 420 megawatt natural gas peaking plant near Garvin. - An Xcel Energy release printed by Pipeline and Gas Journal on August 7, 2026 at https://pgjonline.com/news/2026/august/xcel-energy-kicks-off-construction-on-key-southwest-minnesota-energy-projects says Xcel Energy 'broke ground' on the Lyon County Generating Station. - A radio story from April 30, 2026 at https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/ says construction would start this summer, after the commission approved the plant that week. - The two reports come from separate publishers. The release is also printed by Transmission and Distribution World at https://www.tdworld.com/overhead-transmission/news/55398612/xcel-energy-breaks-ground-on-minnesota-transmission-generation-projects and counts as one source. Both units are one project, two F-class simple cycle turbines of about 210 MW each. Construction began in 2026 and operation is planned for December 2028. The commission found the plant in service date to be December 2028 in its April 2026 order.

### G100001071896 / Lyon power station / 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Set Status Detail of unit 2 (G100001071896) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

August 3, 2026: Xcel Energy held a groundbreaking and work was reported under way on the Lyon County Generating Station near Garvin, with completion planned in 2028. April 2026: the Minnesota Public Utilities Commission approved the plant. March 14, 2025: Xcel Energy filed its certificate of need application.

https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/
https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/
https://puc.eip.mn.gov/web/project/16322
- `Status Detail`: `` -> `August 3, 2026: Xcel Energy held a groundbreaking and work was reported under way on the Lyon County Generating Station near Garvin, with completion planned in 2028. April 2026: the Minnesota Public Utilities Commission approved the plant. March 14, 2025: Xcel Energy filed its certificate of need application.

https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/
https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/
https://puc.eip.mn.gov/web/project/16322`
  - Status Detail: https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ (ok=True, contains_value=True)
  - Status Detail: https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/ (ok=True, contains_value=True)
  - Status Detail: https://puc.eip.mn.gov/web/project/16322 (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Status Detail: - The Marshall Independent story at https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ gives the August 3, 2026 groundbreaking and the 2028 completion plan. - The radio story at https://radiomankato.com/xcel-energy-gains-approval-for-natural-gas-plant-in-southwest-minnesota/ is dated April 30, 2026 and says the commission gave approvals that week. - The state project page at https://puc.eip.mn.gov/web/project/16322 lists docket 25-145. The filing letter dated March 14, 2025 is in the commission's electronic docket, which sits behind a bot check and was read from the saved copy.

### G100001071896 / Lyon power station / 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 18 (Unknown start year rechecked)*
**Action:** Set Start year of unit 2 (G100001071896) to 2028. The box is empty now. Add the 2 links below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `` -> `2028`
  - Start Year Data Source: https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ (ok=True, contains_value=True)
  - Start Year Data Source: https://www.marshallindependent.com/news/local-news/2025/04/a-closer-look-at-planned-garvin-power-plant/ (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Start year: - The Marshall Independent story at https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ says both the transmission line and the Lyon County peaking plant 'are planned to be completed in 2028'. - An earlier story from April 2025 at https://www.marshallindependent.com/news/local-news/2025/04/a-closer-look-at-planned-garvin-power-plant/ gives the same goal, operation in 2028. - The commission order of April 2026 says December 2028. The person applying it adds a new scheduled event with source year 2026.

### G100001071896 / Lyon power station / 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 17 (Unknown technology rechecked)*
**Action:** Set Turbine/Engine Technology of unit 2 (G100001071896) to gas turbine. It now says combined cycle. Add the 2 links below to the Turbine/Engine Technology Data Source box. Keep the links already there.
- `Turbine/Engine Technology`: `combined cycle` -> `gas turbine`
  - Turbine/Engine Technology Data Source: https://puc.eip.mn.gov/web/project/16322 (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Technology: - GEM shows combined cycle. The state project page at https://puc.eip.mn.gov/web/project/16322 describes only 'two combustion turbines' with no steam turbine or heat recovery unit. - The Marshall Independent story at https://www.marshallindependent.com/news/local-news/2026/08/building-stronger-energy-system/ calls the plant a natural gas peaking plant. - The state air permit of April 16, 2026, number 08300074-101, says in section 3, the facility description, that the plant is composed of 'two F-Class General Electric simple cycle combustion turbines'. That permit sits behind a bot check and could not be linked here. The commission's April 2026 report from the administrative law judge says in its findings that the units are simple cycle. - So the correct value is gas turbine, not combined cycle. The permit names the turbine make as General Electric, F-class. The model is not given, so I did not report a model.

### G100001071896 / Lyon power station / 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Owner(s) of unit 2 (G100001071896) as Xcel Energy Inc [100%]. It is still correct. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Xcel Energy Inc [100%]` -> `Xcel Energy Inc [100%]`
  - Owners Data Source: https://puc.eip.mn.gov/web/project/16322 (ok=True, contains_value=True)
  - Owners Data Source: https://www.marshallindependent.com/news/local-news/2026/04/garvin-generator-plant-moves-forward/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Owner: - The state project page at https://puc.eip.mn.gov/web/project/16322 names the applicant as 'Northern States Power DBA Xcel Energy' and says 'Xcel Energy will own the parcels on which the Project will be constructed'. - The Marshall Independent story from April 2026 at https://www.marshallindependent.com/news/local-news/2026/04/garvin-generator-plant-moves-forward/ attributes the plant to Xcel Energy. - The legal owner is probably Northern States Power Company, the Minnesota Xcel subsidiary. I leave GEM's value as it stands.

### G100001071896 / Lyon power station / 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Fuel of unit 2 (G100001071896) as it is. Add the 1 link below to the Fuel Data Source box. Keep the links already there.
- `Fuel`: `fossil gas: natural gas, fossil liquids: diesel` -> `fossil gas: natural gas, fossil liquids: diesel`
  - Fuel Data Source: https://web.archive.org/web/20250602170440/https://apps.commerce.state.mn.us/web/project/16322 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The value is unchanged. The source box already holds a link to a page that is gone from its old address (https://apps.commerce.state.mn.us/web/project/16322). The Internet Archive kept a saved copy of that page, which was read and states the value. The saved copy is added to the box next to the old link.

### G100001071896 / Lyon power station / 2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Capacity (MW) of unit 2 (G100001071896) as it is. Add the 1 link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `210.0` -> `210.0`
  - Capacity Data Source: https://web.archive.org/web/20250602170440/https://apps.commerce.state.mn.us/web/project/16322 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The value is unchanged. The source box already holds a link to a page that is gone from its old address (https://apps.commerce.state.mn.us/web/project/16322). The Internet Archive kept a saved copy of that page, which was read and states the value. The saved copy is added to the box next to the old link.

### G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 37 (IRP box ticked on every IRP project (US only))*
**Action:** Set Status Detail of unit Unit 1 IRP (G100001074416) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

September 10, 2026: the Minnesota Public Utilities Commission rejected the 750 MW gas plant in Minnesota Power's resource plan as premature and told the utility to keep studying alternatives. March 3, 2025: Minnesota Power filed its 2025 to 2039 resource plan proposing about 750 MW of new natural gas.

https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html
https://cleantechnica.com/2026/09/10/mn-power-ordered-to-continue-investigating-alternatives-to-new-gas-plant/
- `Status Detail`: `` -> `September 10, 2026: the Minnesota Public Utilities Commission rejected the 750 MW gas plant in Minnesota Power's resource plan as premature and told the utility to keep studying alternatives. March 3, 2025: Minnesota Power filed its 2025 to 2039 resource plan proposing about 750 MW of new natural gas.

https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html
https://cleantechnica.com/2026/09/10/mn-power-ordered-to-continue-investigating-alternatives-to-new-gas-plant/`
  - Status Detail: https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html (ok=True, contains_value=True)
  - Status Detail: https://cleantechnica.com/2026/09/10/mn-power-ordered-to-continue-investigating-alternatives-to-new-gas-plant/ (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Status Detail: - The Mesabi Tribune article of March 4, 2025 at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html says the plan 'Add[s] 750 megawatts of modern new natural gas generation technology' and was filed Monday. - A Sierra Club news release reposted by CleanTechnica on September 10, 2026 at https://cleantechnica.com/2026/09/10/mn-power-ordered-to-continue-investigating-alternatives-to-new-gas-plant/ says 'the Minnesota Public Utilities Commission rejected Minnesota Power's request to build a costly new gas plant' and ordered continued study of alternatives. This is an advocacy group's account of the decision. The commission's own order was not opened. This row is the 750 MW new gas plant from the Minnesota Power resource plan. The commission rejected it as premature on September 10, 2026. The 2035 start year is the plan's own date and is no longer approved.

### G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 37 (IRP box ticked on every IRP project (US only))*
**Action:** Leave Capacity (MW) of unit Unit 1 IRP (G100001074416) as 750.0. It is still correct. Add the 2 links below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `750.0` -> `750.0`
  - Capacity Data Source: https://www.mnpower.com/energyforward (ok=True, contains_value=True)
  - Capacity Data Source: https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Capacity: - The utility's EnergyForward page at https://www.mnpower.com/energyforward says 'Add about 750 megawatts of new natural gas'. - The Mesabi Tribune article at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html says 'Adding 750 megawatts of modern new natural gas generation technology'.

### G100001054587 / Rochester power station / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Set Status Detail of unit 1 (G100001054587) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

July 22, 2025: the Rochester Public Utilities board saw a financial plan that includes a 50 MW combustion turbine plant at the Mt Simon site, planned for 2029, with its cost up from $120 million to $170 million. The utility's 2023 resource plan had recommended the plant.

https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf
https://web.archive.org/web/20251105041857/https://cms.cws.net/content/rpu.org/files/5_C_%20Authorization%20for%20Mt_%20Simon%20Station%20Development%20Activities.pdf
- `Status Detail`: `` -> `July 22, 2025: the Rochester Public Utilities board saw a financial plan that includes a 50 MW combustion turbine plant at the Mt Simon site, planned for 2029, with its cost up from $120 million to $170 million. The utility's 2023 resource plan had recommended the plant.

https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf
https://web.archive.org/web/20251105041857/https://cms.cws.net/content/rpu.org/files/5_C_%20Authorization%20for%20Mt_%20Simon%20Station%20Development%20Activities.pdf`
  - Status Detail: https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf (ok=True, contains_value=True)
  - Status Detail: https://web.archive.org/web/20251105041857/https://cms.cws.net/content/rpu.org/files/5_C_%20Authorization%20for%20Mt_%20Simon%20Station%20Development%20Activities.pdf (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Status Detail: - Open the board presentation of July 22, 2025, saved at https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf. Under Recent Key Developments, item 4 reads 'Mt Simon CT 50MW CT plant cost increase from $120M to $170M'. The page on Background and Future Generation Adjustments lists '50 MW CT plant (2029)'. The scope page says the engagement evaluates 'the 2023 Resource Plan recommended path'. - The board presentation of August 26, 2025 at https://web.archive.org/web/20251105041857/https://cms.cws.net/content/rpu.org/files/5_C_%20Authorization%20for%20Mt_%20Simon%20Station%20Development%20Activities.pdf shows Mt Simon progress, including an air permit application as a short term task and hiring an engineering contractor as a long term task. - No state air permit record for Mt Simon turned up in the harvest, so the unit stays announced. The Mt Simon Station of Rochester Public Utilities matches this row. It is planned at 50 MW in the board documents, and the May 2025 equipment comparison gives 46.4 or 47.0 MW. The site address was not found. The owner is Rochester Public Utilities, shown in each presentation, but no document states ownership in words.

### G100001054587 / Rochester power station / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 18 (Unknown start year rechecked)*
**Action:** Set Start year of unit 1 (G100001054587) to 2029. The box is empty now. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `` -> `2029`
  - Start Year Data Source: https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Start year: - The July 22, 2025 presentation at https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf lists '50 MW CT plant (2029)' under new generation online 2027 to 2033. - The source year is 2025. The person applying it adds a new scheduled event.

### G100001054587 / Rochester power station / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 17 (Unknown technology rechecked)*
**Action:** Leave Turbine/Engine Technology of unit 1 (G100001054587) as gas turbine. It is still correct. Add the 2 links below to the Turbine/Engine Technology Data Source box. Keep the links already there.
- `Turbine/Engine Technology`: `gas turbine` -> `gas turbine`
  - Turbine/Engine Technology Data Source: https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://web.archive.org/web/20250701051007/https://cms.cws.net/content/rpu.org/files/Power%20Supply%20Resource%20Plan%20-Mt%20Simon%20Station%20%20Update%20May%202025%20R1.pdf (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Technology: - The July 22, 2025 presentation at https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf calls it the 'Mt Simon CT 50MW CT plant', where CT means combustion turbine. - The May 20, 2025 presentation at https://web.archive.org/web/20250701051007/https://cms.cws.net/content/rpu.org/files/Power%20Supply%20Resource%20Plan%20-Mt%20Simon%20Station%20%20Update%20May%202025%20R1.pdf compares two choices, three Titan 130 gas turbines of 15.4 MW each, 46.4 MW in all, or five 9.4 MW reciprocating engines, 47.0 MW in all. The gas turbine choice is the one the later documents call a CT plant. Engines are not ruled out in the documents I read, so this stays medium.

### G100001054590 / Steele Energy Station / 1
*change to an existing unit; checklist rows 8 (No blanks for fuel, status, technology, country, coordinates, accuracy, owner), 10 (Every unit in development updated, with a Last Updated entry), 17 (Unknown technology rechecked)*
**Action:** Set Turbine/Engine Technology of unit 1 (G100001054590) to gas turbine. It now says unknown. Add the link below to the Turbine/Engine Technology Data Source box. Keep the links already there.
- `Turbine/Engine Technology`: `unknown` -> `gas turbine`
  - Turbine/Engine Technology Data Source: https://www.house.mn.gov/comm/docs/Lnw9_SXvn0egkDabxBDW7g.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: This is the technology of the planned plant. Technology: - Open the Southern Minnesota Municipal Power Agency fact sheet at https://www.house.mn.gov/comm/docs/Lnw9_SXvn0egkDabxBDW7g.pdf and go to page 1. Under Steele Energy Station, Overview, the first paragraph says 'a new 49 MW natural gas combustion turbine power plant on the west side of Owatonna'. A combustion turbine is a gas turbine. - The turbine maker and model are not named in the fact sheet or in the state Senate memo. I did not find them. The unit stays pre-construction. The newest document is an April 6, 2026 agency memo to the state House that calls the plant a new 49 MW plant to be built in Owatonna and says it is in the early design stage. I found no start year, turbine model or later construction report. No document I read says whether the plant is for backup power, so I left Backup Power alone.

### G100000410560 / Xcel IRP power station / 1 IRP
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Set Status Detail of unit 1 IRP (G100000410560) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

The Public Utilities Commission opened the process for up to 800 MW of firm dispatchable generation in 2023. In February 2025 it approved a settlement that selected the Lyon County Generating Station, and on April 30, 2026 it granted that plant a certificate of need.

https://www.xcelenergy.com/company/rates_and_regulations/filings/nsp_2023_firm_dispatchable
https://mn.gov/oah/assets/2500-39923-xcel-energy-puc-competitive-resource-acquisition-process-order-granting-invenergy-renewables-petition-intervene_tcm19-625371.pdf
- `Status Detail`: `` -> `The Public Utilities Commission opened the process for up to 800 MW of firm dispatchable generation in 2023. In February 2025 it approved a settlement that selected the Lyon County Generating Station, and on April 30, 2026 it granted that plant a certificate of need.

https://www.xcelenergy.com/company/rates_and_regulations/filings/nsp_2023_firm_dispatchable
https://mn.gov/oah/assets/2500-39923-xcel-energy-puc-competitive-resource-acquisition-process-order-granting-invenergy-renewables-petition-intervene_tcm19-625371.pdf`
  - Status Detail: https://www.xcelenergy.com/company/rates_and_regulations/filings/nsp_2023_firm_dispatchable (ok=True, contains_value=True)
  - Status Detail: https://mn.gov/oah/assets/2500-39923-xcel-energy-puc-competitive-resource-acquisition-process-order-granting-invenergy-renewables-petition-intervene_tcm19-625371.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: This is a new line for the top of Status Detail. What the sources say: - Open the Xcel Energy page at https://www.xcelenergy.com/company/rates_and_regulations/filings/nsp_2023_firm_dispatchable. The heading is 'Northern States Power Company 2023 Firm Dispatchable Proceeding', docket E002/CN-23-212. - Open the administrative law judge order at https://mn.gov/oah/assets/2500-39923-xcel-energy-puc-competitive-resource-acquisition-process-order-granting-invenergy-renewables-petition-intervene_tcm19-625371.pdf and read the Memorandum on page 2. It says the process seeks 'a need for 800 megawatts (MW) of generic firm dispatchable resources between 2027 and 2029'. - The February 2025 approval and the April 30, 2026 order come from commission filings in docket E002/CN-25-145 that I read as saved files. The eFiling site would not load them for the checking tool, so those two dates are not backed by a checked link. This row is a placeholder for Xcel Energy's 800 MW firm dispatchable need, not a real plant. The newest evidence shows the process selected the Lyon County Generating Station, two combustion turbines of about 420 MW, and the commission granted it a certificate of need on April 30, 2026. No document says whether this row is backup power.

### G100000410560 / Xcel IRP power station / 1 IRP
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 17 (Unknown technology rechecked)*
**Action:** Leave Turbine/Engine Technology of unit 1 IRP (G100000410560) as it is. Add the 1 link below to the Turbine/Engine Technology Data Source box. Keep the links already there.
- `Turbine/Engine Technology`: `gas turbine` -> `gas turbine`
  - Turbine/Engine Technology Data Source: https://web.archive.org/web/20220118235603/https://www.xcelenergy.com/staticfiles/xe-responsive/Company/Rates%20&%20Regulations/Resource%20Plans/Upper%20Midwest%20Energy%20Plan%20-%20Reply%20Comments.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The value is unchanged. The source box already holds a link to a page that is gone from its old address (https://www.xcelenergy.com/staticfiles/xe-responsive/Company/Rates%20&%20Regulations/Resource%20Plans/Upper%20Midwest%20Energy%20Plan%20-%20Reply%20Comments.pdf). The Internet Archive kept a saved copy of that page, which was read and states the value. The saved copy is added to the box next to the old link.

### G100000410560 / Xcel IRP power station / 1 IRP
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Owner(s) of unit 1 IRP (G100000410560) as it is. Add the 1 link below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Xcel Energy Inc [100%]` -> `Xcel Energy Inc [100%]`
  - Owners Data Source: https://web.archive.org/web/20220118235603/https://www.xcelenergy.com/staticfiles/xe-responsive/Company/Rates%20&%20Regulations/Resource%20Plans/Upper%20Midwest%20Energy%20Plan%20-%20Reply%20Comments.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The value is unchanged. The source box already holds a link to a page that is gone from its old address (https://www.xcelenergy.com/staticfiles/xe-responsive/Company/Rates%20&%20Regulations/Resource%20Plans/Upper%20Midwest%20Energy%20Plan%20-%20Reply%20Comments.pdf). The Internet Archive kept a saved copy of that page, which was read and states the value. The saved copy is added to the box next to the old link.

### Amazon Data Center power station
*question about existing data; checklist rows 50 (Other last-minute status changes checked)*
- about: Status
- question: Should the Amazon Data Center power station at Becker move from shelved to cancelled?
- finding: A Star Tribune article of November 15, 2025 says Amazon abandoned its plans for the Becker data center in May 2025 after the Commission ruled that its 250 diesel generators need a certificate of need. MPR News reported in May 2025 that Amazon was suspending its development in Minnesota. The Commission docket PT7151/CN-24-435 has no filing after July 16, 2025, and Amazon never applied for the certificate.
- recommendation: Change the status to cancelled with cancellation year 2025, citing the Star Tribune article and the MPR News story. The capacity change from 650 MW to 600 MW is a separate edit on this unit and should be applied either way.
  - links: https://www.startribune.com/developer-halts-two-minnesota-data-centers-over-permits-for-backup-generators/601507579 (ok=True, contains_value=True)
  - links: https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker (ok=True, contains_value=True)
- notes: Where to find it:
- Star Tribune, https://www.startribune.com/developer-halts-two-minnesota-data-centers-over-permits-for-backup-generators/601507579, the paragraph on Amazon near the top: Amazon abandoned plans for a multibillion dollar data center in Becker in May after regulators ruled it must get a major permit for its 250 diesel generators.
- MPR News, https://www.mprnews.org/story/2025/05/23/amazon-pulls-back-on-plans-for-large-data-center-in-becker: Amazon is pausing plans to build a large data center in Becker and suspending its development activities in Minnesota. Amazon keeps the land.
- The eFiling document list for docket PT7151/CN-24-435, read through a real Chrome browser on December 9, 2026: 24 filings, the last a minutes filing of July 16, 2025. The petition of December 27, 2024 says about 250 Tier 4 diesel generators from 250 kW to 2.75 MW, totaling up to 600 MW. The order of April 1, 2025 requires a certificate of need.
- The two news outlets differ: one says paused, the later one says abandoned. The later report and the silent docket favor cancelled. The status change has two publishers but one of them says only paused, so it is a question, not an edit.
- Three statewide searches asked about this row. This one card answers them all.

### Blue Lake power station
*watch item at an existing plant*
- what to watch: Three new gas engines at Blue Lake total about 29 MW, under the 50 MW bar.
- check again by: 2027-06
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant 8027, lists generators BLL09, BLL10 and BLL11 as natural gas internal combustion engines of 9.8 MW each, operating since December 2025. The air permit index says three dual-fuel engine generators rated 9.37 MW each. Together they are under 50 MW, so they are not added.

### Boswell Energy Center
*question about existing data; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 50 (Other last-minute status changes checked)*
- about: Status
- question: Should Boswell Unit 3, timepoint 2 move to pre-construction at 355 MW now that the Commission has approved the gas refuel?
- finding: The Commission's order of October 21, 2026 in docket E015/RP-25-127, voted September 10, 2026, directs Minnesota Power to refuel Boswell Unit 3 with gas and cease coal by 2030. Minnesota Power's plan summary gives the refueled unit as 355 MW. GEM has the gas row as announced at 364.5 MW, the coal unit's figure.
- recommendation: Change the status of Unit 3, timepoint 2 to pre-construction with a step dated October 2026, citing the local radio report of September 11, 2026, and set its capacity to 355 MW from the plan summary. Leave the Unit 4 rows alone; the Commission put that decision off to the next plan.
  - links: https://minnesotapower.blob.core.windows.net/content/Content/Images/Environment/EnergyForward/2025IRP.pdf (ok=True, contains_value=True)
  - links: https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas (ok=True, contains_value=True)
- notes: Where to find it:
- The order, eFiling document 202610-237873-01, Order Approving Modified Integrated Resource Plan, order point 4: "Minnesota Power must cease coal operations at Boswell Unit 3 and convert Boswell Unit 3 by 2030." Read through a real Chrome browser; the eFiling site blocks the link checker, so it is not cited as a link.
- The KAXE report at https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas says the Commission approved converting Unit 3 to natural gas by 2030.
- The plan summary at https://minnesotapower.blob.core.windows.net/content/Content/Images/Environment/EnergyForward/2025IRP.pdf gives Boswell Unit 3 after refueling as 355 megawatts.
- A Commission approval of the refuel is a prior approval, which the status ladder places at pre-construction. The plant research kept the row announced and added a Status Detail line for the approval; this card asks for the status step on top of that line.
- The plan reading and the queue and federal search both asked about this row. This one card answers both.

### G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP
*question about existing data; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 20 (No start year on cancelled or shelved projects), 37 (IRP box ticked on every IRP project (US only)), 50 (Other last-minute status changes checked)*
- about: Status
- question: Should the 750 MW Minnesota Power combined cycle plan row be cancelled now that the Public Utilities Commission denied it?
- finding: The Commission voted on September 10, 2026 and its written order of October 21, 2026 in docket E015/RP-25-127 denies Minnesota Power's request to pursue and construct a combined cycle gas plant. Two news reports say the same: a trade news report and a Sierra Club release reposted by CleanTechnica.
- recommendation: Change the status of Unit 1 IRP to cancelled with cancellation year 2026, citing the trade news report and the CleanTechnica repost. The reconsideration petition set for December 17, 2026 is about the size of the wind and storage requests, not the gas plant, so it does not hold this back.
  - links: https://enerknol.com/minnesota-commission-rejects-gas-plant-addition-in-minnesota-powers-resource-plan/ (ok=None, contains_value=None)
  - links: https://cleantechnica.com/2026/09/10/mn-power-ordered-to-continue-investigating-alternatives-to-new-gas-plant/ (ok=None, contains_value=None)
- notes: Where to find it:
- The order of October 21, 2026, Order Approving Modified Integrated Resource Plan, on the Commission eFiling site as document 202610-237873-01. Order point 8, under the heading New Combined-Cycle Natural Gas Plant, reads: "the Commission denies Minnesota Power's request to pursue and construct a combined-cycle gas plant. Minnesota Power must re-evaluate its 2035 capacity need in its next IRP." The eFiling site blocks the link checker, so the order is not cited as a link. I read it through a real Chrome browser.
- Order point 41 tells the company to look first at the Boswell and Hibbard sites for any new plant, so no site was chosen.
- The trade news report at https://enerknol.com/minnesota-commission-rejects-gas-plant-addition-in-minnesota-powers-resource-plan/ says the Commission rejected the gas plant.
- The CleanTechnica repost of the Sierra Club release at https://cleantechnica.com/2026/09/10/mn-power-ordered-to-continue-investigating-alternatives-to-new-gas-plant/ says the Commission "rejected Minnesota Power's request to build a costly new gas plant".
- The Sierra Club's own address redirects and its saved copy of September 11, 2026 did not pass the link checker, so it is not cited.
- The Minnesota Department of Commerce letter of November 20, 2026 in the same docket lists the reconsideration as being about the wind and storage request sizes.

### G100000401634 / Riverside (MN) power station / RIV0
*watch item at an existing plant*
- what to watch: A 55 MW gas queue entry at the Riverside substation may be an addition or battery hybrid and no document names the equipment.
- check again by: 2027-06
- notes: MISO queue entry J3213, gas, 55.0 MW, active, in service 2026-12-31, at https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/. No permit or filing was found that names a unit. It may be a duplicate of existing equipment.

### G100001054587 / Rochester power station / 1
*question about existing data; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
- about: Capacity (MW)
- question: Should Rochester capacity stay 50 MW when the design is 46.4 or 47 MW?
- finding: The board documents call the plant 50 MW. The May 2025 equipment comparison gives three Titan 130 turbines at 46.4 MW or five engines at 47.0 MW.
- recommendation: Leave the capacity at 50 MW for now. Ask the project manager whether a plant under 50 MW stays on the tracker, and check again when the equipment is chosen.
  - links: https://web.archive.org/web/20250701051007/https://cms.cws.net/content/rpu.org/files/Power%20Supply%20Resource%20Plan%20-Mt%20Simon%20Station%20%20Update%20May%202025%20R1.pdf (ok=None, contains_value=None)
  - links: https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf (ok=None, contains_value=None)
- notes: Open the May 20, 2025 presentation at https://web.archive.org/web/20250701051007/https://cms.cws.net/content/rpu.org/files/Power%20Supply%20Resource%20Plan%20-Mt%20Simon%20Station%20%20Update%20May%202025%20R1.pdf and read the table that starts 'Prime Mover 3 x Titan 130 5 x 20V34DF'. Plant output reads 46.4 and 46.9 MW. The text slide before it gives 47.0 MW for the engines. The July 2025 presentation at https://web.archive.org/web/20250814190643/https://cms.cws.net/content/rpu.org/files/5_A%2020-Year%20Financial%20Projection%20-%20Electric%20Utility.pdf calls the plant 50 MW.

### G100000410560 / Xcel IRP power station / 1 IRP
*question about existing data; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 50 (Other last-minute status changes checked)*
- about: Status
- question: Should the 800 MW Xcel IRP placeholder be cancelled now that the need it stood for went to Lyon County and two purchase extensions?
- finding: The 800 MW row stands for the firm dispatchable need of docket E002/CN-23-212. The Commission's order of April 21, 2025 filled it with the 420 MW Lyon County Generating Station, which GEM holds as Lyon power station, and extensions of the Mankato Energy Center and Cannon Falls purchase agreements. No other plant was chosen, and the 374 MW Sherco tie line turbine was not approved.
- recommendation: Change the placeholder's status to cancelled with cancellation year 2025 and add a Notes line saying 420 MW became Lyon power station and the rest became two purchase extensions at existing plants. Leave the point as it is, since the row has no site.
  - links: https://www.xcelenergy.com/company/rates_and_regulations/filings/nsp_2023_firm_dispatchable (ok=None, contains_value=None)
  - links: https://mn.gov/oah/assets/2500-39923-xcel-energy-puc-competitive-resource-acquisition-process-order-granting-invenergy-renewables-petition-intervene_tcm19-625371.pdf (ok=None, contains_value=None)
- notes: Sources:
- Open https://www.xcelenergy.com/company/rates_and_regulations/filings/nsp_2023_firm_dispatchable for the 800 MW proceeding.
- In the commission's saved filing in docket E002/CN-25-145, dated March 28, 2025, the Department of Commerce comments say the project 'consists of two combustion turbines totaling approximately 420 megawatts (MW)'. The same file says the commission approved the settlement and selected the project in February 2025.
- The May 8, 2026 commission order in the same docket, item 5, 'Granted a Certificate of Need to Xcel Energy for the Lyon County Project'. The eFiling links would not open for the checking tool.
- The current point at 44.40123, -95.83784 is near Marshall. The Lyon site is about 17 miles south of Marshall, one mile north of Garvin, so the placeholder point is not the plant site. I did not move it.
- The Commission's order of May 8, 2026 in docket E002/CN-25-145, item 5, granted the certificate of need for the Lyon County project. The eFiling copy is read from the saved harvest; the site blocks the link checker.
- The Xcel 2024-2040 plan, Chapter 4 page 9, PDF page 99, says up to 800 MW of firm dispatchable resources were sought in the competitive process.
- The same row was asked about from three directions (the plan reading, the local records search and the Lyon power station research). This one card answers all of them.

## Checklist group 4. Conversions

Coal-to-gas and other conversions: unit naming, fuel and technology, replacement links.

### G100001054401 / Boswell Energy Center / Unit 3, timepoint 2
*change to an existing unit; checklist rows 13 (Coal-to-gas conversions have gas fuel and technology)*
**Action:** Leave Conversion/replacement? of unit Unit 3, timepoint 2 (G100001054401) as conversion. It is still correct. Add the 2 links below to the Conversion/replacement Data Source box. Keep the links already there.
- `Conversion/replacement?`: `conversion` -> `conversion`
  - Conversion/replacement Data Source: https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html (ok=True, contains_value=True)
  - Conversion/replacement Data Source: https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Conversion: - The Mesabi Tribune article at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html says Unit 3 'would be refueled from coal to run on natural gas by 2030'. That is a conversion of the existing coal unit. - The KAXE story at https://www.kaxe.org/local-news/2026-09-11/commission-approves-plan-to-partially-convert-boswell-energy-center-to-natural-gas says the same.

### G100001017919 / Syl Laskin Energy Center / Unit 1, timepoint 2
*change to an existing unit; checklist rows 13 (Coal-to-gas conversions have gas fuel and technology)*
**Action:** Leave Conversion/replacement? of unit Unit 1, timepoint 2 (G100001017919) as conversion. It is still correct. Add the link below to the Conversion/replacement Data Source box. Keep the links already there.
- `Conversion/replacement?`: `conversion` -> `conversion`
  - Conversion/replacement Data Source: https://www.duluthnewstribune.com/business/minnesota-power-celebrates-conversion-of-laskin-plant-to-natural-gas (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: A Duluth News Tribune article from July 2, 2015 confirms the plant was converted from coal to natural gas. Where to find it: - Open https://www.duluthnewstribune.com/business/minnesota-power-celebrates-conversion-of-laskin-plant-to-natural-gas. The headline reads 'Minnesota Power celebrates conversion of Laskin plant to natural gas'. The summary says the ceremony marked 'the conversion of its Laskin Energy Center in Hoyt Lakes from coal to natural gas'.

### G100001017920 / Syl Laskin Energy Center / Unit 2, timepoint 2
*change to an existing unit; checklist rows 13 (Coal-to-gas conversions have gas fuel and technology)*
**Action:** Leave Conversion/replacement? of unit Unit 2, timepoint 2 (G100001017920) as conversion. It is still correct. Add the link below to the Conversion/replacement Data Source box. Keep the links already there.
- `Conversion/replacement?`: `conversion` -> `conversion`
  - Conversion/replacement Data Source: https://www.duluthnewstribune.com/business/minnesota-power-celebrates-conversion-of-laskin-plant-to-natural-gas (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: A Duluth News Tribune article from July 2, 2015 confirms the plant was converted from coal to natural gas. Where to find it: - Open https://www.duluthnewstribune.com/business/minnesota-power-celebrates-conversion-of-laskin-plant-to-natural-gas. The headline reads 'Minnesota Power celebrates conversion of Laskin plant to natural gas'. The summary says the ceremony marked 'the conversion of its Laskin Energy Center in Hoyt Lakes from coal to natural gas'.

### G100000401633 / High Bridge power station / HBR0
*question about existing data; checklist rows 12 (Conversions carry "timepoint" in the unit name), 13 (Coal-to-gas conversions have gas fuel and technology)*
- about: conversion-link
- question: Should unit HBR0 at High Bridge be linked to the retired coal units as their replacement?
- finding: A February 2008 news story says the new High Bridge gas plant replaced the old coal plant. It names no unit numbers. The database holds two retired coal units at this plant, Unit 5 and Unit 6, both retired in 2007.
- recommendation: Link HBR0 to Unit 6 (G100000114565), the larger coal unit, and add a Notes line saying it replaced the whole coal plant, Units 5 and 6.
  - links: https://www.mprnews.org/story/2008/02/18/xcel (ok=None, contains_value=None)
- notes: Open the MPR News story of February 18, 2008 at https://www.mprnews.org/story/2008/02/18/xcel, headline "Xcel Energy fires up new High Bridge plant". It says the gas plant replaces the old coal plant. The unit numbers come from the GEM export, not from the story: Unit 5 (G100000114564) and Unit 6 (G100000114565), coal, retired 2007.

### G100000401634 / Riverside (MN) power station / RIV0
*question about existing data; checklist rows 12 (Conversions carry "timepoint" in the unit name)*
- about: Unit name
- question: What should the Riverside gas unit and coal units be named?
- finding: The gas unit is named RIV0 with no timepoint, though it is a conversion. The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx lists the combined cycle unit code RIV0 and a retired coal unit 8 at plant 1927.
- recommendation: Rename the gas unit to 'RIV0, timepoint 2' and the coal units 7 and 8 to '7, timepoint 1' and '8, timepoint 1' if the project manager agrees.
- notes: The naming pattern comes from the instructions for conversion units. No document was needed because this is a naming question.

## Checklist group 6. Owners and entities

Owner, operator and parent changes, and new owners or operators to create.

### G100000403253 / Black Dog Generating Station / 6-1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 6-1 (G100000403253) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Still operating. Status: - The EIA-860M table for October 2026, Operating sheet, plant 1904, generator 6-1 reads 'Operating'.

### G100000401632 / Black Dog Generating Station / BDS0
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit BDS0 (G100000401632) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Still operating. Status: - The EIA-860M table for October 2026, plant 1904, generators 2 and 5 read 'Operating'.

### G100000402964 / Cambridge Station power plant / GT2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit GT2 (G100000402964) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 2038, generator GT2, nameplate 169.2 MW, natural gas, prime mover GT, operating year 2007, month 5. The status column reads (OP) Operating, and no planned retirement year is shown, so the unit is still operating with no retirement announced. Searched for a retirement, mothballing or owner change and found none. Still operating in the EIA-860M table for October 2026. The Minnesota Public Utilities Commission approved adding fuel oil capability in 2023, which does not change the status.

### G100000402964 / Cambridge Station power plant / GT2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Owner(s) of unit GT2 (G100000402964) as Great River Energy Cooperative [100%]. It is still correct. Add the link below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Great River Energy Cooperative [100%]` -> `Great River Energy Cooperative [100%]`
  - Owners Data Source: https://web.archive.org/web/20220128021018/https://greatriverenergy.com/making-electricity/cambridge-station/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The old Great River Energy page for Cambridge Station is gone from its live address. The saved copy at https://web.archive.org/web/20220128021018/https://greatriverenergy.com/making-electricity/cambridge-station/ (a Wayback Machine copy from January 2022) names Great River Energy as the owner and operator of Cambridge Station. This is a saved copy, so the live link stays in the database and this copy is added as the replacement. The saved copy shows the owner but not the percentage, so 100 percent is carried from the existing value.

### G100000403019 / Cannon Falls energy center / UNT1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit UNT1 (G100000403019) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 56241, generator UNT1, nameplate 173.4 MW, natural gas, prime mover GT, operating year 2008, month 4. The status column reads (OP) Operating, and no planned retirement year is shown, so the unit is still operating with no retirement announced. Searched for a retirement, mothballing or owner change and found none. Still operating in the EIA-860M table for October 2026.

### G100000403020 / Cannon Falls energy center / UNT2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit UNT2 (G100000403020) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 56241, generator UNT2, nameplate 173.4 MW, natural gas, prime mover GT, operating year 2008, month 4. The status column reads (OP) Operating, and no planned retirement year is shown, so the unit is still operating with no retirement announced. Searched for a retirement, mothballing or owner change and found none. Still operating in the EIA-860M table for October 2026.

### G100000409496 / Cascade Creek power station / 2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 2 (G100000409496) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 6058, generator 2, nameplate 49.9 MW, natural gas, prime mover GT, operating year 2002, month 4. The status column reads (OP) Operating, and no planned retirement year is shown, so the unit is still operating with no retirement announced. Searched for a retirement, mothballing or owner change and found none. Still operating in the EIA-860M table for October 2026. The air permit for the site (number 10900020) runs to December 2026 and is being reissued. Unit 1 at the site is 35 MW from 1975 and is under the 50 MW threshold.

### G100000402965 / Elk River power station / CT
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CT (G100000402965) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 2039, generator CT, nameplate 191.3 MW, natural gas, prime mover GT, operating year 2009, month 7. The status column reads (OP) Operating, and no planned retirement year is shown, so the unit is still operating with no retirement announced. Searched for a retirement, mothballing or owner change and found none. Still operating in the EIA-860M table for October 2026. Retired municipal waste steam units 1 to 3 at the same site (retired March 2019) are not gas or oil units.

### G100000402004 / Faribault energy park / G861
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit G861 (G100000402004) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. - Plant 56164, generator EU01, status OP, combined cycle, nameplate 212.5 MW, operating 2005, and generator HRSG, nameplate 122.0 MW, operating 2007. Together 334.5 MW. Owner Minnesota Municipal Power Agency. - The unit is listed as operating, with no retirement date. No retirement, mothballing or sale was found in this table. Operating and unchanged. The EIA table sums to 334.5 MW, which matches the 335 MW in the database. The database Status Detail already mentions the 2025 request to add 60 MW of interconnection for a turbine upgrade. No retirement or owner change was found. The statewide leads in the plan are answered in the statewide search; this plant's file covers only the points below. They belong to the scope-wide pass. The Archer data center lead in Faribault was not opened here.

### G100000411211 / Flint Hills Pine Bend power station / CHP1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CHP1 (G100000411211) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. - Plant 65405, generators CTG 60.5 MW and STG 12.9 MW, status OP, combined cycle, operating May 2019. Together 73.4 MW. Owner Flint Hills Resources Pine Bend, LLC. The same plant also lists a 45 MW solar array, which GOGPT does not track. - The unit is listed as operating, with no retirement date. No retirement, mothballing or sale was found in this table. Operating and unchanged. The EIA table sums to 73.4 MW, which matches 73 MW in the database. The queue entry J863 from the plan, a 220 MW gas request at Rosemount that was withdrawn, is not an add because it is withdrawn and the plant already exists. The refinery use of this plant suggests the captive fields could be filled, but no document was read for that, so it was not reported. The statewide leads in the plan are answered in the statewide search; this plant's file covers only the points below. They belong to the scope-wide pass.

### G100001054550 / Glencoe power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100001054550) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. - Plant 1975, eight generators 5, 7, 8, 9, 10, 11, 12 and 14, status OP, petroleum liquids, distillate fuel oil, nameplate 1.3, 4.1, 5.6, 7.1, 7.0, 4.8, 4.8 and 4.8 MW, total 39.5 MW, operating 1957 to 2006. Owner Glencoe Light and Power Commission. - The unit is listed as operating, with no retirement date. No retirement, mothballing or sale was found in this table. Operating and unchanged. The capacity of 39.5 MW matches the sum of the eight EIA rows. The location is already marked exact, so the coordinates were left alone. The city was filled from the EIA table and the map. The major area could not be filled. The statewide leads in the plan are answered in the statewide search; this plant's file covers only the points below. They belong to the scope-wide pass.

### G100000401633 / High Bridge power station / HBR0
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit HBR0 (G100000401633) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. - Plant 1912, generators 7 and 8 at 197.0 MW each and 9 at 250.0 MW, status OP, combined cycle, operating May 2008. Together 644 MW. Owner Northern States Power Co - Minnesota. - The unit is listed as operating, with no retirement date. No retirement, mothballing or sale was found in this table. Operating and unchanged. The EIA table sums to 644 MW, matching the database. The location now has the EIA table as its source. The replaced unit is raised as a question. The county is also blank in the database, and the table gives Ramsey, which a reviewer can fill. The statewide leads in the plan are answered in the statewide search; this plant's file covers only the points below. They belong to the scope-wide pass.

### G100000402128 / Hutchinson Plant-2 power station / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000402128) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. - Plant 6358, generator 2 at 54.0 MW and generator 3 at 11.5 MW, status OP, combined cycle, operating November 1994. Together 65.5 MW. Owner Hutchinson Utilities Comm. - The unit is listed as operating, with no retirement date. No retirement, mothballing or sale was found in this table. Operating and unchanged. The EIA table sums to 65.5 MW against 66 MW in the database. The same table also lists generator 9 at this plant, a 25 MW gas combustion turbine from May 2001. It is under the 50 MW threshold and is not in the database, so it is mentioned here only. The statewide leads in the plan are answered in the statewide search; this plant's file covers only the points below. They belong to the scope-wide pass.

### G100001054511 / Inver Hills power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100001054511) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026, Operating sheet, plant 1913, generators 1 to 6 all read Status (OP) Operating. No retirement, mothballing or owner change appears. EIA also lists generators 7 and 8 at this plant, two 1.8 MW diesel standby engines, which are below the threshold and are not added. The state air permit file lists small engines only and gives no backup-power statement for the gas turbines.

### G100000401777 / LSP-Cottage Grove power station / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000401777) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Operating status check. Status: - Open the EIA-860M file for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 55010, generators CTG1 and STG1 both read Status OP, Operating Year 1997, and no planned retirement year. - A Stark Power press release from October 8, 2026 at https://www.prnewswire.com/news-releases/stark-power-to-acquire-cottage-grove-energy-campus-in-minnesota-302902157.html calls the plant an operating 262 MW natural gas-fired combined-cycle power plant. Still operating. No retirement, mothballing or completed sale found. A sale to Stark Power was announced in October 2026 and has not been reported closed. Combined EIA nameplate for the two generators is 283.5 MW, matching the 284 MW in GEM.

### G100000401777 / LSP-Cottage Grove power station / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Owner(s) of unit CC1 (G100000401777) as Panamint Capital LLC [100%]. It is still correct. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Panamint Capital LLC [100%]` -> `Panamint Capital LLC [100%]`
  - Owners Data Source: https://panamintcapital.com/portfolio/power-generation (ok=True, contains_value=True)
  - Owners Data Source: https://www.prnewswire.com/news-releases/ultra-capital-and-panamint-capital-complete-165-9-million-refinancing-for-cottage-grove-cogeneration-302470250.html (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Replacement source for the dead Panamint link. Owner: - Open Panamint's portfolio page at https://panamintcapital.com/portfolio/power-generation. It lists Cottage Grove Cogeneration as a Power Generation holding. The home page https://www.panamintcapital.com/ shows the same entry. - A Panamint press release from June 2, 2025 at https://www.prnewswire.com/news-releases/ultra-capital-and-panamint-capital-complete-165-9-million-refinancing-for-cottage-grove-cogeneration-302470250.html says LSP-Cottage Grove, L.P. closed a $165.9 million refinancing for the Cottage Grove Cogeneration facility, a joint deal of Ultra Capital and Panamint Capital. - The sources name Ultra Capital as a partner, so the 100 percent share is not confirmed by them. I left the value as it stands.

### G100000402966 / Lakefield Junction power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100000402966) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - The EIA-860M generator table for October 2026 (released November 24, 2026) lists this unit in the Operating sheet. Row read: Plant 7925, generator 1, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - No planned retirement date, retirement, mothballing or owner change is shown for this unit. Great River Energy is still the listed owner. The unit is still operating in the October 2026 EIA table. EIA shows 89.3 MW against GEM's 89.0 MW, which is rounding and was left alone.

### G100000402967 / Lakefield Junction power station / 2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 2 (G100000402967) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - The EIA-860M generator table for October 2026 (released November 24, 2026) lists this unit in the Operating sheet. Row read: Plant 7925, generator 2, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - No planned retirement date, retirement, mothballing or owner change is shown for this unit. Great River Energy is still the listed owner. The unit is still operating in the October 2026 EIA table. EIA shows 89.3 MW against GEM's 89.0 MW, which is rounding and was left alone.

### G100000402968 / Lakefield Junction power station / 3
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 3 (G100000402968) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - The EIA-860M generator table for October 2026 (released November 24, 2026) lists this unit in the Operating sheet. Row read: Plant 7925, generator 3, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - No planned retirement date, retirement, mothballing or owner change is shown for this unit. Great River Energy is still the listed owner. The unit is still operating in the October 2026 EIA table. EIA shows 89.3 MW against GEM's 89.0 MW, which is rounding and was left alone.

### G100000402969 / Lakefield Junction power station / 4
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 4 (G100000402969) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - The EIA-860M generator table for October 2026 (released November 24, 2026) lists this unit in the Operating sheet. Row read: Plant 7925, generator 4, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - No planned retirement date, retirement, mothballing or owner change is shown for this unit. Great River Energy is still the listed owner. The unit is still operating in the October 2026 EIA table. EIA shows 89.3 MW against GEM's 89.0 MW, which is rounding and was left alone.

### G100000402970 / Lakefield Junction power station / 5
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 5 (G100000402970) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - The EIA-860M generator table for October 2026 (released November 24, 2026) lists this unit in the Operating sheet. Row read: Plant 7925, generator 5, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - No planned retirement date, retirement, mothballing or owner change is shown for this unit. Great River Energy is still the listed owner. The unit is still operating in the October 2026 EIA table. EIA shows 89.3 MW against GEM's 89.0 MW, which is rounding and was left alone.

### G100000402971 / Lakefield Junction power station / 6
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 6 (G100000402971) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - The EIA-860M generator table for October 2026 (released November 24, 2026) lists this unit in the Operating sheet. Row read: Plant 7925, generator 6, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - No planned retirement date, retirement, mothballing or owner change is shown for this unit. Great River Energy is still the listed owner. The unit is still operating in the October 2026 EIA table. EIA shows 89.3 MW against GEM's 89.0 MW, which is rounding and was left alone.

### G100000402000 / Mankato energy center / MKST
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit MKST (G100000402000) as operating. It is still correct. Add the 2 links below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://comment.pca.state.mn.us/mankato-energy-center-air-permit (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Operating status check. Status: - Open the EIA-860M file for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 56104, generators CTG1, CTG2 and STG1 read Status OP and no planned retirement year. - The Minnesota Pollution Control Agency public notice at https://comment.pca.state.mn.us/mankato-energy-center-air-permit describes a draft air permit that reissues the permit for the facility, whose main processes are combined cycle gas turbines. Still operating. No retirement, mothballing or sale found. EIA capacities of 188.7, 192.1 and 360.0 MW sum to 740.8 MW, matching GEM.

### G100000402000 / Mankato energy center / MKST
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Owner(s) of unit MKST (G100000402000) as MEC Holdings LLC [100%]. It is still correct. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `MEC Holdings LLC [100%]` -> `MEC Holdings LLC [100%]`
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://puc.eip.mn.gov/web/project/26158 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Replacement source for the dead Onward Energy link. Owner: - In the EIA-860M file at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, the Entity Name for plant 56104 reads MEC Holdings, LLC. - A Public Utilities Commission project page at https://puc.eip.mn.gov/web/project/26158, in the Applicant field and the project description, says Mankato Energy Center, LLC is a wholly owned subsidiary of Onward Energy Holdings, LLC. That page is about a battery project at the site, but it shows who controls the entity. - No single document names MEC Holdings LLC and states the 100 percent share, so this is medium.

### G100001054544 / Minnesota River power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100001054544) as operating. It is still correct. Add the 2 links below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.mmpa.org/power-supply/minnesota-river-station/ (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Operating status check. Status: - Open the EIA-860M file for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 7844, generator UOO1 reads Status OP, Operating Year 2001, and no planned retirement year. - The Minnesota Municipal Power Agency page at https://www.mmpa.org/power-supply/minnesota-river-station/ describes the plant as running at times of peak demand. Still operating. No retirement, mothballing or completed sale found. The owner and fuel questions are raised separately.

### G100000402972 / Pleasant Valley (MN) power station / 11
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 11 (G100000402972) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check. Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 7843, generator 11, status OP, nameplate 167.5 MW, operating year 2001. The status column reads '(OP) Operating' and no planned retirement year is listed. This matches the current value, so nothing changes. Still operating in the October 2026 EIA table. No retirement, mothballing or owner change was found there. Backup Power: the current value is no. The EIA table and the plant permit records opened for this check do not state whether the unit is backup power. The Pollution Control Agency permit pages need a real browser and were not reachable by plain request. No document was found that states the value, so no source is added. The plant-wide leads in the brief (Amazon Becker, Boswell 3, Lyon County, Great River Energy, Otter Tail, SMMPA and MMPA plans) concern other sites, not this plant. They are answered in the statewide search and need no edit here.

### G100000402973 / Pleasant Valley (MN) power station / 12
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 12 (G100000402973) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check. Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 7843, generator 12, status OP, nameplate 167.5 MW, operating year 2001. The status column reads '(OP) Operating' and no planned retirement year is listed. This matches the current value, so nothing changes. Still operating in the October 2026 EIA table. No retirement, mothballing or owner change was found there. Backup Power: the current value is no. The EIA table and the plant permit records opened for this check do not state whether the unit is backup power. The Pollution Control Agency permit pages need a real browser and were not reachable by plain request. No document was found that states the value, so no source is added.

### G100000402974 / Pleasant Valley (MN) power station / 13
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 13 (G100000402974) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check. Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 7843, generator 13, status OP, nameplate 132.8 MW, operating year 2002. The status column reads '(OP) Operating' and no planned retirement year is listed. This matches the current value, so nothing changes. Still operating in the October 2026 EIA table. No retirement, mothballing or owner change was found there. Backup Power: the current value is no. The EIA table and the plant permit records opened for this check do not state whether the unit is backup power. The Pollution Control Agency permit pages need a real browser and were not reachable by plain request. No document was found that states the value, so no source is added.

### G100000401634 / Riverside (MN) power station / RIV0
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit RIV0 (G100000401634) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check. Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 1927, generators 9, 10 and ST7 (unit code RIV0), status OP, nameplate 210.6, 210.6 and 164.7 MW, combined cycle, operating year 2009 for the turbines. The status column reads '(OP) Operating' and no planned retirement year is listed. This matches the current value, so nothing changes. Still operating in the October 2026 EIA table. Backup Power: the current value is no. The EIA table and the plant permit records opened for this check do not state whether the unit is backup power. The Pollution Control Agency permit pages need a real browser and were not reachable by plain request. No document was found that states the value, so no source is added. The plant-wide leads in the brief (Amazon Becker, Boswell 3, Lyon County, Great River Energy, Otter Tail, SMMPA and MMPA plans) concern other sites, not this plant. They are answered in the statewide search and need no edit here.

### G100001054547 / Shakopee Energy Park power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100001054547) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check. Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 60647, generators SQA01 to SQA05, status OP, 9.3 MW each, internal combustion, operating year 2017. The status column reads '(OP) Operating' and no planned retirement year is listed. This matches the current value, so nothing changes. Still operating in the October 2026 EIA table. No retirement, mothballing or owner change was found there. Backup Power: the current value is no. The EIA table and the plant permit records opened for this check do not state whether the unit is backup power. The Pollution Control Agency permit pages need a real browser and were not reachable by plain request. No document was found that states the value, so no source is added. Major area was left blank because no document gives one.

### G100000403352 / Solway CT power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100000403352) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 still lists the unit as operating. Where to find it: - Plant 7947, Solway CT, generator 1, status (OP) Operating, nameplate 50.0 MW, Natural Gas Fired Combustion Turbine, energy source NG, operating year 2003. The row's status is Operating, not Standby/Backup, so the unit serves the grid and is not a backup unit. No retirement, planned retirement date, mothballing or owner change was found. The EIA table lists no planned retirement month or year for generator 1, and the Otter Tail Power 2027 to 2041 resource plan news release found in the project files does not mention a retirement of Solway CT. I did not find a Minnesota docket on a retirement.

### G100000414073 / St Bonifacius power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100000414073) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 still lists the unit as operating. Where to find it: - Plant 6824, St Bonifacius, generator 1, status (OP) Operating, nameplate 61.2 MW, Petroleum Liquids, energy source DFO, prime mover GT, operating year 1978, owner Great River Energy. The row is Operating, not Standby/Backup. No retirement, planned retirement date, mothballing or owner change was found. The EIA table shows no planned retirement. The Minnesota Pollution Control Agency air permit reissued on January 17, 2025 (site 721 at https://webapp.pca.state.mn.us/wimn/site/721, document 01900010-102-AQPERMIT.PDF) is active to January 2030 and still lists the turbines.

### G100001017919 / Syl Laskin Energy Center / Unit 1, timepoint 2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit Unit 1, timepoint 2 (G100001017919) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 still lists the unit as operating. Where to find it: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 1891, Syl Laskin, generator 1, status (OP) Operating, nameplate 58.0 MW, Natural Gas Steam Turbine, energy source NG, operating month June, operating year 1953, entity ALLETE, Inc. No retirement, planned retirement date, mothballing or owner change was found. The EIA table shows no planned retirement. The Minnesota Power resource plan order docket E015/RP-25-127 still lists Laskin Units 1 and 2 as running units with a maximum dispatch of 49 MW each.

### G100001017920 / Syl Laskin Energy Center / Unit 2, timepoint 2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit Unit 2, timepoint 2 (G100001017920) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 still lists the unit as operating. Where to find it: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 1891, Syl Laskin, generator 2, status (OP) Operating, nameplate 58.0 MW, Natural Gas Steam Turbine, energy source NG, operating month September, operating year 1953, entity ALLETE, Inc. No retirement, planned retirement date, mothballing or owner change was found. The EIA table shows no planned retirement. The Minnesota Power resource plan order docket E015/RP-25-127 still lists Laskin Units 1 and 2 as running units with a maximum dispatch of 49 MW each.

### G100001054573 / Westside Energy Station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100001054573) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 still lists all five engines as operating. Where to find it: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet. Plant 60564, Westside Energy Station, generators WES1, WES2, WES3, WES4 and WES5, each status (OP) Operating, nameplate 9.3 MW, Natural Gas Internal Combustion Engine, operating year 2018, entity Rochester Public Utilities. Five times 9.3 is 46.5 MW. No retirement, planned retirement date, mothballing or owner change was found. The EIA table shows no planned retirement for any engine.

### Boswell Energy Center
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: ALLETE Inc (owner); lookup: entity_lookup.py 'ALLETE': appears on 2 units in the United States. Reuse the existing entity.

### Boswell Energy Center
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Minnesota Power (operator); lookup: entity_lookup.py 'Minnesota Power': appears on 1 unit in the United States. Reuse the existing entity.

### G100000401777 / LSP-Cottage Grove power station / CC1
*question about existing data; checklist rows 19 (Missing or unknown owner searched)*
- about: attribution
- question: Should the pending Stark Power purchase of Cottage Grove be added to the possible-updates sheet?
- finding: A Stark Power press release from October 8, 2026 says Stark signed a definitive agreement to buy the Cottage Grove energy campus from Ultra Capital and Panamint Capital. I found no report that the sale has closed.
- recommendation: Leave the owner as Panamint Capital LLC [100%] and add a Notes line about the pending sale to Stark Power. List the sale on the possible-updates sheet and recheck when a closing is announced.
  - links: https://www.prnewswire.com/news-releases/stark-power-to-acquire-cottage-grove-energy-campus-in-minnesota-302902157.html (ok=None, contains_value=None)
- notes: Open the press release at https://www.prnewswire.com/news-releases/stark-power-to-acquire-cottage-grove-energy-campus-in-minnesota-302902157.html. The first paragraph says 'announced a definitive agreement to acquire the Cottage Grove energy campus'. The release names Ultra Capital as a co-seller, so the 100 percent owner share may also need checking.

### Lyon power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Xcel Energy Inc (owner); lookup: entity_lookup.py 'Xcel Energy' found nothing locally. Northern States Power appears on 3 operator rows. No new entity staged; GEM's value is unchanged.

### Minnesota Power 2025 IRP power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Minnesota Power (operator); lookup: entity_lookup.py 'Minnesota Power': appears on 1 unit in the United States. Reuse it.

### G100001054544 / Minnesota River power station / 1
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Owner(s)
- question: Is the City of Chaska the owner of the Minnesota River power station instead of the municipal power agency?
- finding: The agency page says 'The City of Chaska owns and financed the project, and MMPA manages the plant and purchases the electricity'. GEM lists Minnesota Municipal Power Agency at 100 percent. The Pollution Control Agency record also lists the owner as the City of Chaska.
- recommendation: Change the owner to City of Chaska [100%] if the reviewer agrees that the page shows a municipal owner. Keep the agency as the operator.
  - links: https://www.mmpa.org/power-supply/minnesota-river-station/ (ok=None, contains_value=None)
- notes: Open https://www.mmpa.org/power-supply/minnesota-river-station/ and read the paragraph that starts 'The City of Chaska owns and financed the project'. The EIA-860M file at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx names Minnesota Municipal Power Agny as the entity, which may be the reason for the difference. A change of owner needs two independent publishers, and only one document was found.

### Rochester power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Rochester Public Utilities (owner); lookup: entity_lookup.py 'Rochester Public Utilities': appears on 4 units in the United States. Reuse it.

### Xcel IRP power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Xcel Energy Inc (owner); lookup: Not run. The owner is unchanged and already in the record.

## Checklist group 7. IDs, IRPs and data centers

United States only: EIA and other IDs, utility resource plans, data center power (gas or diesel, routine or backup; a backup engine fleet counts and is added at the summed nameplate threshold).

### G100001054752 / Amazon Data Center power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Set Capacity (MW) of unit 1 (G100001054752) to 600. It now says 650.0. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `650.0` -> `600`
  - Capacity Data Source: https://www.datacenterfrontier.com/energy/article/55269574/minnesota-puc-says-no-to-amazons-bid-to-fast-track-250-diesel-generators-for-data-center (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The sources give 600 MW, not 650 MW. Capacity: - Open https://www.datacenterfrontier.com/energy/article/55269574/minnesota-puc-says-no-to-amazons-bid-to-fast-track-250-diesel-generators-for-data-center. The article says 'the potential to produce up to 600 megawatts collectively'. - The December 27, 2024 petition to the commission, read as a saved file, says about 250 Tier 4 generators from 250 kilowatts to 2.75 MW 'totaling up to 600 MWs at a single site'. - I did not find 650 MW in any document I read. A 650 figure may come from the sum of the largest sizes. The project is still shelved. Amazon paused in May 2025 and I found nothing newer. The petition says about 250 diesel generators from 250 kilowatts to 2.75 MW. No permit from the Pollution Control Agency was found for the fleet.

### G100001054752 / Amazon Data Center power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Set Backup Power of unit 1 (G100001054752) to yes. It now says no. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `yes`
  - Backup Power Data Source: https://www.datacenterfrontier.com/energy/article/55269574/minnesota-puc-says-no-to-amazons-bid-to-fast-track-250-diesel-generators-for-data-center (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The generators are emergency backup. Backup Power: - Open https://www.datacenterfrontier.com/energy/article/55269574/minnesota-puc-says-no-to-amazons-bid-to-fast-track-250-diesel-generators-for-data-center. It says Amazon asked to exempt '250 backup diesel generators' and that their use would be 'fewer than 15 hours per year for testing and maintenance, plus any power outages'. - The petition title reads 'Emergency Backup Generators at Becker, Minnesota'.

### G100000403254 / Blue Lake power station / 7
*change to an existing unit; checklist rows 21 (Planned retirements searched), 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Planned retire of unit 7 (G100000403254) to 2029. The box is empty now. Add the link below to the Planned Retire Data Source box. Keep the links already there.
- `Planned retire`: `` -> `2029`
  - Planned Retire Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 8027, generator 7, status OP, nameplate 166.3 MW, operating year 2005, planned retirement month 12 and year 2029. GEM already shows 166.0 MW, so capacity is left alone. Planned retirement: - The EIA row gives December 2029. The human adds a new scheduled retirement event with Event Year 2029 and Source Year 2026. Still operating: - The same row shows status operating, so no retirement or mothballing is reported. I found no ownership change. Still operating per the EIA table for October 2026, with planned retirement December 2029. I found no Xcel document that states the retirement plan, so the 2029 date rests on the EIA table alone.

### G100000403255 / Blue Lake power station / 8
*change to an existing unit; checklist rows 21 (Planned retirements searched), 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Planned retire of unit 8 (G100000403255) to 2029. The box is empty now. Add the link below to the Planned Retire Data Source box. Keep the links already there.
- `Planned retire`: `` -> `2029`
  - Planned Retire Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 8027, generator 8, status OP, nameplate 166.3 MW, operating year 2005, planned retirement month 12 and year 2029. GEM already shows 166.0 MW, so capacity is left alone. Planned retirement: - The EIA row gives December 2029. The human adds a new scheduled retirement event with Event Year 2029 and Source Year 2026. Still operating: - The same row shows status operating, so no retirement or mothballing is reported. I found no ownership change. Still operating per the EIA table for October 2026, with planned retirement December 2029. I found no Xcel document that states the retirement plan, so the 2029 date rests on the EIA table alone.

### G100001054401 / Boswell Energy Center / Unit 3, timepoint 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit Unit 3, timepoint 2 (G100001054401) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The Mesabi Tribune article at https://www.mesabitribune.com/news/boswell-energy-center-would-convert-to-natural-gas/article_54bc0b58-f860-11ef-b071-731026bf638c.html says Boswell 'would continue providing reliable baseload electrical power' to taconite plants and other customers. A baseload grid unit is not backup power, so no stays. - No document uses the words backup power for this unit.

### G100000402964 / Cambridge Station power plant / GT2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit GT2 (G100000402964) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://greatriverenergy.com/electricity-sources/natural-gas-and-generation-stations/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The current value is no. No document found uses the word backup for this plant. The Great River Energy page at https://greatriverenergy.com/electricity-sources/natural-gas-and-generation-stations/ lists Cambridge Station Unit 2 under 'Natural gas and generation stations' with 170 MW summer capability, natural gas fuel and a Siemens SGT6-4000F turbine. It describes a utility peaking plant that sells to the grid, not a backup unit at a data center or factory, so no is kept. This is implied by the page, not stated in those words.

### G100000403019 / Cannon Falls energy center / UNT1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit UNT1 (G100000403019) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://invenergy.com/news/invenergy-commences-commercial-operation-at-350-mw-natural-gas-fueled-power-project-in-minnesota (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The current value is no. No document found uses the word backup for this plant. The Invenergy press release at https://invenergy.com/news/invenergy-commences-commercial-operation-at-350-mw-natural-gas-fueled-power-project-in-minnesota says the Cannon Falls Energy Center began commercial operation in May 2008 as a 350 MW natural gas peaking project that sells power to Xcel Energy under a long-term contract. That is grid power, not backup at a data center or factory, so no is kept. The page implies this and does not use the words backup power.

### G100000403020 / Cannon Falls energy center / UNT2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit UNT2 (G100000403020) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://invenergy.com/news/invenergy-commences-commercial-operation-at-350-mw-natural-gas-fueled-power-project-in-minnesota (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The current value is no. No document found uses the word backup for this plant. The Invenergy press release at https://invenergy.com/news/invenergy-commences-commercial-operation-at-350-mw-natural-gas-fueled-power-project-in-minnesota says the Cannon Falls Energy Center began commercial operation in May 2008 as a 350 MW natural gas peaking project that sells power to Xcel Energy under a long-term contract. That is grid power, not backup at a data center or factory, so no is kept. The page implies this and does not use the words backup power.

### G100000409496 / Cascade Creek power station / 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 2 (G100000409496) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The current value is no. No document found uses the word backup for this plant. The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx lists plant 6058 Cascade Creek, generator 2, under Rochester Public Utilities in the Electric Utility sector. A municipal utility plant that sells to its own customers is a grid plant, not backup power at a data center or factory, so no is kept. This is implied by the sector column, not stated in words.

### G100000402965 / Elk River power station / CT
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CT (G100000402965) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://greatriverenergy.com/electricity-sources/natural-gas-and-generation-stations/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The current value is no. No document found uses the word backup for this plant. The Great River Energy page at https://greatriverenergy.com/electricity-sources/natural-gas-and-generation-stations/ lists the Elk River Peaking Station with 175 MW summer capability, natural gas with fuel oil as backup fuel, and a Siemens SGT6-5000F4 turbine that started in 2009. It is a grid peaking plant, so no is kept for Backup Power. The word backup on the page refers to the fuel, not the use.

### G100000402004 / Faribault energy park / G861
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit G861 (G100000402004) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, and find the rows for this plant. - The unit is listed as an operating generator, not as standby or backup. The table has no backup power column, so this only implies the value and no document states it outright. - The existing Status Detail text about a 60 MW interconnection upgrade request is a plan for a turbine upgrade, not a backup role.

### G100000411211 / Flint Hills Pine Bend power station / CHP1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CHP1 (G100000411211) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, and find the rows for this plant. - The unit is listed as an operating generator, not as standby or backup. The table has no backup power column, so this only implies the value and no document states it outright. - The plant serves a refinery, so the gas turbine runs as routine combined heat and power, not as backup.

### G100001054550 / Glencoe power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100001054550) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, and find the rows for this plant. - The unit is listed as an operating generator, not as standby or backup. The table has no backup power column, so this only implies the value and no document states it outright. - These are municipal diesel engines that EIA lists as regular operating generators. They may in practice serve as peaking or emergency power, so the reviewer may want to check.

### G100000401633 / High Bridge power station / HBR0
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit HBR0 (G100000401633) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, and find the rows for this plant. - The unit is listed as an operating generator, not as standby or backup. The table has no backup power column, so this only implies the value and no document states it outright. - No sign of a standby role was found.

### G100000402128 / Hutchinson Plant-2 power station / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000402128) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, and find the rows for this plant. - The unit is listed as an operating generator, not as standby or backup. The table has no backup power column, so this only implies the value and no document states it outright. - No sign of a standby role was found.

### G100001054511 / Inver Hills power station / 1
*change to an existing unit; checklist rows 21 (Planned retirements searched), 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Planned retire of unit 1 (G100001054511) to 2030. The box is empty now. Add the link below to the Planned Retire Data Source box. Keep the links already there.
- `Planned retire`: `` -> `2030`
  - Planned Retire Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 lists plant 1913, Inver Hills. Where to find it: - Open the file at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. - Plant 1913, generators 1 to 6 each read Status "(OP) Operating", nameplate 46.8 MW, Planned Retirement Month 12 and Planned Retirement Year 2030. - I read the rows myself in the file. I did not find a separate Xcel Energy plan or commission order that names this date. The human adds a new scheduled retirement event for 2030 with source year 2026.

### G100000401777 / LSP-Cottage Grove power station / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000401777) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.prnewswire.com/news-releases/stark-power-to-acquire-cottage-grove-energy-campus-in-minnesota-302902157.html (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power. What the document says: - The Stark Power press release at https://www.prnewswire.com/news-releases/stark-power-to-acquire-cottage-grove-energy-campus-in-minnesota-302902157.html says the plant is contracted with Northern States Power Company, and from December 2027 moves to a 15-year tolling agreement with Basin Electric Power Cooperative. So the plant sells routine power to the grid and is not a backup fleet for one site. - No document says the word no. The value is an inference from how the plant sells power.

### G100000402966 / Lakefield Junction power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100000402966) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The same EIA-860M row lists the unit under the Electric Utility sector as a natural gas fired combustion turbine, not an emergency or backup engine. Row: Plant 7925, generator 1, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - The 2025 Minnesota Pollution Control Agency air permit 09100058-101 (permit file 4468348, https://webapp.pca.state.mn.us/wimn/site/6363) lists units 001 to 006 as natural gas combustion turbines at base load. That page could not be loaded by the checking tool, so it is background only. - The table does not use the word backup, so this implies the value rather than stating it.

### G100000402967 / Lakefield Junction power station / 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 2 (G100000402967) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The same EIA-860M row lists the unit under the Electric Utility sector as a natural gas fired combustion turbine, not an emergency or backup engine. Row: Plant 7925, generator 2, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - The 2025 Minnesota Pollution Control Agency air permit 09100058-101 (permit file 4468348, https://webapp.pca.state.mn.us/wimn/site/6363) lists units 001 to 006 as natural gas combustion turbines at base load. That page could not be loaded by the checking tool, so it is background only. - The table does not use the word backup, so this implies the value rather than stating it.

### G100000402968 / Lakefield Junction power station / 3
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 3 (G100000402968) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The same EIA-860M row lists the unit under the Electric Utility sector as a natural gas fired combustion turbine, not an emergency or backup engine. Row: Plant 7925, generator 3, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - The 2025 Minnesota Pollution Control Agency air permit 09100058-101 (permit file 4468348, https://webapp.pca.state.mn.us/wimn/site/6363) lists units 001 to 006 as natural gas combustion turbines at base load. That page could not be loaded by the checking tool, so it is background only. - The table does not use the word backup, so this implies the value rather than stating it.

### G100000402969 / Lakefield Junction power station / 4
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 4 (G100000402969) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The same EIA-860M row lists the unit under the Electric Utility sector as a natural gas fired combustion turbine, not an emergency or backup engine. Row: Plant 7925, generator 4, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - The 2025 Minnesota Pollution Control Agency air permit 09100058-101 (permit file 4468348, https://webapp.pca.state.mn.us/wimn/site/6363) lists units 001 to 006 as natural gas combustion turbines at base load. That page could not be loaded by the checking tool, so it is background only. - The table does not use the word backup, so this implies the value rather than stating it.

### G100000402970 / Lakefield Junction power station / 5
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 5 (G100000402970) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The same EIA-860M row lists the unit under the Electric Utility sector as a natural gas fired combustion turbine, not an emergency or backup engine. Row: Plant 7925, generator 5, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - The 2025 Minnesota Pollution Control Agency air permit 09100058-101 (permit file 4468348, https://webapp.pca.state.mn.us/wimn/site/6363) lists units 001 to 006 as natural gas combustion turbines at base load. That page could not be loaded by the checking tool, so it is background only. - The table does not use the word backup, so this implies the value rather than stating it.

### G100000402971 / Lakefield Junction power station / 6
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 6 (G100000402971) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The same EIA-860M row lists the unit under the Electric Utility sector as a natural gas fired combustion turbine, not an emergency or backup engine. Row: Plant 7925, generator 6, status operating, nameplate 89.3 MW, Natural Gas Fired Combustion Turbine, operating year 2001. - The 2025 Minnesota Pollution Control Agency air permit 09100058-101 (permit file 4468348, https://webapp.pca.state.mn.us/wimn/site/6363) lists units 001 to 006 as natural gas combustion turbines at base load. That page could not be loaded by the checking tool, so it is background only. - The table does not use the word backup, so this implies the value rather than stating it.

### G100001054575 / Lyon power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100001054575) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://puc.eip.mn.gov/web/project/16322 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The state project page at https://puc.eip.mn.gov/web/project/16322 lists 'an emergency diesel fire pump, and diesel backup generators' as supporting equipment on site. These serve the plant itself. - The two 210 MW turbines serve the grid as a peaking plant, so Backup Power stays no. No document calls the turbines backup power for another site.

### G100001071896 / Lyon power station / 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 2 (G100001071896) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://puc.eip.mn.gov/web/project/16322 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The state project page at https://puc.eip.mn.gov/web/project/16322 lists 'an emergency diesel fire pump, and diesel backup generators' as supporting equipment on site. These serve the plant itself. - The two 210 MW turbines serve the grid as a peaking plant, so Backup Power stays no. No document calls the turbines backup power for another site.

### G100000402000 / Mankato energy center / MKST
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit MKST (G100000402000) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://comment.pca.state.mn.us/mankato-energy-center-air-permit (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power. What the document says: - The Minnesota Pollution Control Agency notice at https://comment.pca.state.mn.us/mankato-energy-center-air-permit says the facility is a power generation facility whose main processes are combined cycle gas turbines. It does not describe any use as backup power for a single site. - The earlier air permit lists a small 2.5 MW emergency diesel engine, which serves the plant itself. - No document says the word no. The value is an inference.

### G100001074416 / Minnesota Power 2025 IRP power station / Unit 1 IRP
*change to an existing unit; checklist rows 37 (IRP box ticked on every IRP project (US only)), 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit Unit 1 IRP (G100001074416) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mnpower.com/energyforward (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The utility page at https://www.mnpower.com/energyforward describes the 750 MW as new natural gas capacity at Boswell to replace the last coal baseload generation. That is grid supply and not backup power for another site.

### G100001054544 / Minnesota River power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100001054544) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mmpa.org/power-supply/minnesota-river-station/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power. What the document says: - The Minnesota Municipal Power Agency page at https://www.mmpa.org/power-supply/minnesota-river-station/ says the agency manages the plant and buys the electricity under a long term contract, and that it runs at times of peak demand. That is grid power, not backup for one site. - No document says the word no. The value is an inference.

### G100001054587 / Rochester power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100001054587) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://web.archive.org/web/20250701051007/https://cms.cws.net/content/rpu.org/files/Power%20Supply%20Resource%20Plan%20-Mt%20Simon%20Station%20%20Update%20May%202025%20R1.pdf (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The May 20, 2025 presentation at https://web.archive.org/web/20250701051007/https://cms.cws.net/content/rpu.org/files/Power%20Supply%20Resource%20Plan%20-Mt%20Simon%20Station%20%20Update%20May%202025%20R1.pdf names the project 'Firm Dispatchable Capacity' for the utility's own supply. It is a grid peaking plant and not backup for another site.

### G100000403352 / Solway CT power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100000403352) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The table for October 2026 does not mark generator 1 as standby or backup. Where to find it: - Plant 7947, Solway CT, generator 1, status (OP) Operating, nameplate 50.0 MW, Natural Gas Fired Combustion Turbine, energy source NG, operating year 2003. The row's status is Operating, not Standby/Backup, so the unit serves the grid and is not a backup unit. - The same plant has a separate 1.3 MW diesel engine, generator D1, status (SB) Standby/Backup. That small engine is not this unit.

### G100000414073 / St Bonifacius power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100000414073) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The table for October 2026 does not mark the unit as standby or backup. Where to find it: - Plant 6824, St Bonifacius, generator 1, status (OP) Operating, nameplate 61.2 MW, Petroleum Liquids, energy source DFO, prime mover GT, operating year 1978, owner Great River Energy. The row is Operating, not Standby/Backup.

### G100001017919 / Syl Laskin Energy Center / Unit 1, timepoint 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit Unit 1, timepoint 2 (G100001017919) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The EIA table for October 2026 lists the unit as Operating, not standby or backup. Where to find it: - Plant 1891, Syl Laskin, generator 1, status (OP) Operating, nameplate 58.0 MW, Natural Gas Steam Turbine, energy source NG, operating month June, operating year 1953, entity ALLETE, Inc.

### G100001017920 / Syl Laskin Energy Center / Unit 2, timepoint 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit Unit 2, timepoint 2 (G100001017920) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The EIA table for October 2026 lists the unit as Operating, not standby or backup. Where to find it: - Plant 1891, Syl Laskin, generator 2, status (OP) Operating, nameplate 58.0 MW, Natural Gas Steam Turbine, energy source NG, operating month September, operating year 1953, entity ALLETE, Inc.

### G100001054573 / Westside Energy Station / 1
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** Leave Capacity (MW) of unit 1 (G100001054573) as 46.5. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `46.5` -> `46.5`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Keep 46.5 MW. The brief said the table gives 37.2 MW for four engines. The Operating sheet in fact lists five engines, WES1 to WES5, at 9.3 MW each, so the nameplate total is 46.5 MW. GEM's engine ids list WES1, WES2, WES4 and WES5 only, so engine WES3 is missing from GEM's Other IDs (unit). Where to find it: - Plant 60564, Westside Energy Station, generators WES1, WES2, WES3, WES4 and WES5, each status (OP) Operating, nameplate 9.3 MW, Natural Gas Internal Combustion Engine, operating year 2018, entity Rochester Public Utilities. Five times 9.3 is 46.5 MW. - The air permit application text in the project files says 'five Wartsila 20V34SG non-emergency natural gas-fired engines with a total generating capacity of 48 megawatts'. The 48 MW is the permit's rounded figure, so I kept the EIA nameplate.

### G100001054573 / Westside Energy Station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100001054573) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The table lists the engines as Operating, not standby or backup. The permit calls them peaking engines. Where to find it: - Plant 60564, Westside Energy Station, generators WES1, WES2, WES3, WES4 and WES5, each status (OP) Operating, nameplate 9.3 MW, Natural Gas Internal Combustion Engine, operating year 2018, entity Rochester Public Utilities. Five times 9.3 is 46.5 MW.

### Tract Farmington Technology Park Data Center power station
*new plant; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
**Action:** Create the plant Tract Farmington Technology Park Data Center power station with one unit row for the diesel backup generator group, status pre-construction. Leave capacity blank.
- `State/Province`: `` -> `Minnesota`
- `Local area (taluk, county)`: `` -> `Dakota`
- `City`: `` -> `Farmington`
- `Other Name(s)`: `` -> `Farmington Technology Park`
- `Latitude`: `` -> `44.62404`
- `Longitude`: `` -> `-93.12137`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `Tract [100%]`
- milestone `pre-construction`: March 2026 (https://webapi.legistar.com/v1/dakota/Matters/6422/Attachments/7830/File)
- unit 1 `Fuel`: `fossil liquids: diesel`
- unit 1 `Status`: `pre-construction`
- unit 1 `Turbine/Engine Technology`: `internal combustion`
- unit 1 `Captive industry use`: `power`
- unit 1 `Captive industry type`: `data center`
- unit 1 `Captive non-industry use`: `none`
- unit 1 `Backup Power`: `yes`
- unit 1 milestone `pre-construction`: March 2026 (https://webapi.legistar.com/v1/dakota/Matters/6422/Attachments/7830/File)
- location now: none in GEM
- location proposed: 44.62404, -93.12137 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.62404,-93.12137&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.62404,-93.12137)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=44.62404,-93.12137 (ok=True, contains_value=True)
  - Owners Data Source: https://web.archive.org/web/20261013145134id_/https://www.farmingtonmn.gov/DocumentCenter/View/1234/Farmington-Tech-Park-Final-AUAR-PDF?bidId= (ok=True, contains_value=True)
  - links: https://web.archive.org/web/20261013145134id_/https://www.farmingtonmn.gov/DocumentCenter/View/1234/Farmington-Tech-Park-Final-AUAR-PDF?bidId= (ok=True, contains_value=True)
  - links: https://webapi.legistar.com/v1/dakota/Matters/6422/Attachments/7830/File (ok=True, contains_value=True)
- confidence: medium (independent: )
- notes: Tract Management Company, LP proposes a data center campus on about 347 acres in Farmington, Dakota County. The Final Alternative Urban Areawide Review (AUAR) of October 2024, saved by the Wayback Machine, says in the item on hazardous materials that Scenario 1 could include several hundred diesel-powered backup generators, each with a 6,100 gallon belly tank. Several hundred generators reach 50 MW at any generator size in use at data centers, so this is an add with the capacity left blank. A Sierra Club blog post reports 236 generators and 708 MW. 708 MW is the campus load, and the 236 count is not in any city, county or state document, so neither is used. The status is pre-construction. The AUAR is final, and a Dakota County board presentation of April 7, 2026 lists the project with a development contract with the city, which is a prior approval. The owner is Tract, an entity already in the GEM entity list. No air permit for the site is in the Pollution Control Agency record, and the Public Utilities Commission has no docket for it. The Farmington city council and planning commission packets from 2024 to December 2026 were opened; they hold plats and the development contract terms and give no generator count. The December 2026 council minutes direct staff to draft a moratorium on future data center projects; this project already has its approvals.

### Faribault energy park
*question about existing data; checklist rows 37 (IRP box ticked on every IRP project (US only))*
- about: other
- question: Should Faribault energy park carry a Notes line about the planned 2030 combustion turbine replacement?
- finding: The Minnesota Municipal Power Agency plan says it is working with General Electric to replace the combustion turbine at the park by 2030, adding about 62 MW of summer accredited capacity, with a hydrogen ready unit. GEM has one 335 MW combined cycle unit.
- recommendation: Add a Notes line at the top of the Notes box with the planned replacement and do not change the unit until the agency names a new capacity.
  - links: https://www.mmpa.org/wp-content/uploads/2025/08/2025-MMPA-IRP-FINAL-PUBLIC.pdf (ok=True, contains_value=True)
- notes: Open the agency plan at the link, PDF pages 40 and 41, section on the Faribault Energy Park. It says 'MMPA is working with the original equipment manufacturer, General Electric, to replace the combustion turbine at FEP. The upgrade is anticipated to be complete in 2030.' The plan gives the park as 263 MW summer and 293 MW winter, and GEM has 335 MW. The 335 MW may be nameplate. Notes are additive and newest on top.

### Great River Energy 2026 plan reliability combustion turbines
*watch item, new to the tracker; checklist rows 37 (IRP box ticked on every IRP project (US only)), 51 (Newly announced projects checked)*
- what to watch: Open the Great River Energy 2026-2040 plan at the link.
- check again by: 2027-06
  - links: https://greatriverenergy.com/wp-content/uploads/2026/05/2026-2040-GRE-IRP-FINAL-4-24-2026.pdf (ok=True, contains_value=True)
- notes: Open the Great River Energy 2026-2040 plan at the link. Table 2 on PDF page 14 adds 280 MW of natural gas combustion turbines with fuel oil backup in 2031 and 140 MW in 2032, 420 MW in all. PDF page 17 says the teams are still evaluating sites. The plan names no site and does not say the turbines will be in Minnesota. Great River Energy is a Minnesota cooperative, so a site in the state is likely. The Commission has not yet ruled on the plan. Searched the Commission docket for a site permit or certificate of need application and found none. Check again after the Commission rules on the plan.

### Minnesota River power station
*question about existing data; checklist rows 37 (IRP box ticked on every IRP project (US only))*
- about: Capacity (MW)
- question: Is the Minnesota River Station 44 MW rather than 49 MW?
- finding: The Minnesota Municipal Power Agency plan lists the Minnesota River Station in Chaska at 44 MW, a summer accredited figure. The 2024 air permit describes one 48.7 MW simple cycle combustion turbine.
- recommendation: Keep the capacity at 49 MW, the permit's 48.7 MW rounded. The 44 MW in the plan is an accredited rating, not nameplate.
  - links: https://www.mmpa.org/wp-content/uploads/2025/08/2025-MMPA-IRP-FINAL-PUBLIC.pdf (ok=True, contains_value=True)
- notes: Open the agency plan at the link, section on the Minnesota River Station. The plan gives summer accredited figures, so the nameplate may be higher than 44 MW. The Pollution Control Agency permit of September 25, 2024, 01900059-102, facility description, read from the saved harvest copy of the record at https://webapp.pca.state.mn.us/wimn/site/52601: "MRS produces electricity with one 48.7 megawatt (MW) simple cycle combustion turbine." The record site blocks the link checker, so the permit is not cited as a link.

### Otter Tail Power 2027-2041 plan combustion turbine
*watch item, new to the tracker; checklist rows 37 (IRP box ticked on every IRP project (US only)), 51 (Newly announced projects checked)*
- what to watch: The Otter Tail 2027-2041 plan, filed May 15, 2026 in Commission docket E017/RP-26-90, adds one 50 MW natural gas combustion turbine in about 2031 to 2032.
- check again by: 2027-06
  - links: https://www.businesswire.com/news/home/20260515440406/en/ (ok=True, contains_value=True)
- notes: The Otter Tail 2027-2041 plan, filed May 15, 2026 in Commission docket E017/RP-26-90, adds one 50 MW natural gas combustion turbine in about 2031 to 2032. The petition, PDF pages 6 and 10, says the unit could be engines, aeroderivative or frame turbines, and names no site. The plan does not say the unit will be in Minnesota, and Otter Tail also serves North Dakota and South Dakota. Appendix L, PDF page 3, tests a 47 MW turbine against a 50 MW or 100 MW battery. The Commission documents sit on the eFiling site, which the verifier cannot reach, so the news release is the cited link. Check again after the Commission rules on the plan.

### G100001017919 / Syl Laskin Energy Center / Unit 1, timepoint 2
*question about existing data; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
- about: Start year
- question: Should the Laskin conversion units keep start year 2015?
- finding: The EIA-860M table lists operating year 1953 for both units, which is the original boiler. A Duluth News Tribune article from July 2, 2015 reports the conversion to natural gas.
- recommendation: Leave the start year at 2015 for both units, as the rule for conversion units says.
  - links: https://www.duluthnewstribune.com/business/minnesota-power-celebrates-conversion-of-laskin-plant-to-natural-gas (ok=None, contains_value=None)
- notes: Where to find it:
- EIA row: Plant 1891, generators 1 and 2, operating year 1953, in https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx.
- Article: https://www.duluthnewstribune.com/business/minnesota-power-celebrates-conversion-of-laskin-plant-to-natural-gas.

### Xcel Energy Sherco generation tie line combustion turbine
*watch item, new to the tracker; checklist rows 37 (IRP box ticked on every IRP project (US only)), 51 (Newly announced projects checked)*
- what to watch: Open the Xcel Energy 2024-2040 plan chapters at the link, Chapter 4 page 9, PDF page 99.
- check again by: 2027-06
  - links: https://www.xcelenergy.com/staticfiles/xe-responsive/Company/Rates%20&%20Regulations/Resource%20Plans/01%202024%20to%202040%20Upper%20Midwest%20IRP_Cover%20Letter,%20Chapters%201%20thru%206,%20Service%20Lists.pdf (ok=True, contains_value=True)
- notes: Open the Xcel Energy 2024-2040 plan chapters at the link, Chapter 4 page 9, PDF page 99. It says about 374 MW of the 2028 firm dispatchable need sits on the re-optimized Sherco generation tie line and awaits approval. The plan does not say the unit is a gas turbine in the text of that sentence, but the firm peaking resources modeled are 374 MW gas turbines (Chapter 5 page 6, PDF page 120). The April 21, 2025 order chose the Lyon County Generating Station and two purchase agreement extensions to fill the 2028 need. It did not approve a Sherco unit. Searched the docket list for a certificate of need or site permit for a Sherco turbine and found none. Check again when the 2027-2042 plan is filed.

## Checklist group 8. New to the tracker

New plants and units ready to add, candidates to watch, and the possible-updates rows.

### New Ulm power station
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the New Ulm power station with the four unit rows below, owner New Ulm Public Utilities Commission at 100 percent.
- `State/Province`: `` -> `Minnesota`
- `Local area (taluk, county)`: `` -> `Brown`
- `City`: `` -> `New Ulm`
- `Latitude`: `` -> `44.3159`
- `Longitude`: `` -> `-94.4581`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `New Ulm Public Utilities Commission [100%]`
- milestone `operating`: 1965 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx; https://www.interconnection.fyi/eia/plant/2001)
- unit ST4 `Fuel`: `fossil gas: natural gas`
- unit ST4 `Status`: `operating`
- unit ST4 `Turbine/Engine Technology`: `steam turbine`
- unit ST4 `Capacity (MW)`: `15.0`
- unit ST4 `Start year`: `1965`
- unit ST4 milestone `operating`: 1965 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx; https://www.interconnection.fyi/eia/plant/2001; https://web.archive.org/web/20260606060419/https://www.newulmmn.gov/325/Electric)
- unit GT5 `Fuel`: `fossil liquids: diesel`
- unit GT5 `Status`: `operating`
- unit GT5 `Turbine/Engine Technology`: `gas turbine`
- unit GT5 `Capacity (MW)`: `24.0`
- unit GT5 `Start year`: `1975`
- unit GT5 milestone `operating`: 1975 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx; https://www.interconnection.fyi/eia/plant/2001; https://web.archive.org/web/20260606060419/https://www.newulmmn.gov/325/Electric)
- unit ST6 `Fuel`: `fossil gas: natural gas`
- unit ST6 `Status`: `operating`
- unit ST6 `Turbine/Engine Technology`: `steam turbine`
- unit ST6 `Capacity (MW)`: `6.0`
- unit ST6 `Start year`: `1997`
- unit ST6 milestone `operating`: 1997 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx; https://www.interconnection.fyi/eia/plant/2001; https://web.archive.org/web/20260606060419/https://www.newulmmn.gov/325/Electric)
- unit GT7 `Fuel`: `fossil liquids: diesel`
- unit GT7 `Status`: `operating`
- unit GT7 `Turbine/Engine Technology`: `gas turbine`
- unit GT7 `Capacity (MW)`: `27.5`
- unit GT7 `Start year`: `2001`
- unit GT7 milestone `operating`: 2001 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx; https://www.interconnection.fyi/eia/plant/2001; https://web.archive.org/web/20260606060419/https://www.newulmmn.gov/325/Electric)
- location now: none in GEM
- location proposed: 44.3159, -94.4581 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=44.31590,-94.45810&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=44.31590,-94.45810)
  - Location Data Source: https://www.google.com/maps?q=44.3159,-94.4581 (ok=True, contains_value=True)
  - Owners Data Source: https://web.archive.org/web/20260606060419/https://www.newulmmn.gov/325/Electric (ok=True, contains_value=True)
- confidence: medium (independent: )
- notes: This is an operating municipal power plant that GEM does not hold. The EIA-860M file for October 2026, sheet Operating, plant 2001, and the interconnection.fyi page that copies it list five units at federal plant 2001 for 78.5 MW in total. Generator 3, a 6 MW gas steam turbine from 1957, is marked out of service and not expected to return, so it is left out. The four units in this record add up to 72.5 MW. The two oil-fired turbines alone are 51.5 MW. The owner is the New Ulm Public Utilities Commission, which already exists as an entity. The point is the federal file's point for the plant; no satellite picture was taken, so it is approximate. The plant burns only natural gas for steam, per the city page. The plant is 72.5 MW in total, over the 50 MW threshold. The city Electric page says the plant now burns natural gas and keeps two combustion turbines for peak load; the federal file lists both turbines on distillate oil, so the turbine fuel follows the federal file.

### Archer Faribault Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: Archer's own sales memorandum for 15339 Acorn Trail in Faribault, prepared by JLL, says on-site natural gas generation is optional and that evaluated solutions are up to 200 MW from Enchanted Rock gen
- check again by: 2027-04
  - links: https://images.loopnet.ca/d2/4Ca4DO8F0H0SOserBMnB6-eeYHQu9WlzsD4bbTE-6ic/JLL%20Offering%20Memorandum.pdf (ok=True, contains_value=True)
  - links: https://blandinonbroadband.org/2026/07/19/faribault-city-still-has-questions-about-environmental-impact-of-proposed-and-delayed-data-center-rice-county/ (ok=True, contains_value=True)
- notes: Archer's own sales memorandum for 15339 Acorn Trail in Faribault, prepared by JLL, says on-site natural gas generation is optional and that evaluated solutions are up to 200 MW from Enchanted Rock generators or simple cycle turbines. It is an option studied, not a project, so it is a plan option watch item. The site has up to 120 MW of grid power through an on-site substation. The Faribault city agenda page was opened and lists no files. News of July 2026 says the city council gave Archer until March 2027 to submit a revised environmental assessment worksheet. The state environmental review database page for that worksheet has no attached files. The Pollution Control Agency permit record has no site for Archer in Faribault, and the Public Utilities Commission has no docket. Check the revised worksheet and any air permit when they are posted.

### G100000402964 / Cambridge Station power plant / GT2
*question about existing data; checklist rows 51 (Newly announced projects checked)*
- about: existence
- question: Should GEM add Cambridge Station Unit 1, a 25 MW fuel oil turbine?
- finding: The EIA-860M table for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating) lists plant 2038 generator GT1 at 25.1 MW burning distillate fuel oil since May 1978. GEM holds only Unit 2.
- recommendation: Leave it out. It is under the 50 MW threshold and burns oil only.
  - links: https://greatriverenergy.com/electricity-sources/natural-gas-and-generation-stations/ (ok=None, contains_value=None)
- notes: The Great River Energy page at https://greatriverenergy.com/electricity-sources/natural-gas-and-generation-stations/ also lists Cambridge Station Unit 1 at 21 MW summer capability on fuel oil.

### G100000403019 / Cannon Falls energy center / UNT1
*question about existing data; checklist rows 51 (Newly announced projects checked)*
- about: existence
- question: Is the Sierra Club row for a terminated 209 MW Cannon Falls unit 3 a real project GEM should hold?
- finding: I found no record of a third unit at Cannon Falls. The EIA-860M table for October 2026 lists only UNT1 and UNT2, and the Invenergy release at https://invenergy.com/news/invenergy-commences-commercial-operation-at-350-mw-natural-gas-fueled-power-project-in-minnesota describes two turbines totaling 350 MW. The Minnesota Commerce Department docket page at https://mn.gov/commerce/energyfacilities/Docket.html?Id=7679 was not readable by the verifier, so I could not check it for a third unit.
- recommendation: Leave GEM as is with two units. If the project manager wants certainty, check the Commerce Department siting docket for a proposed third turbine.
  - links: https://invenergy.com/news/invenergy-commences-commercial-operation-at-350-mw-natural-gas-fueled-power-project-in-minnesota (ok=None, contains_value=None)
- notes: The Sierra Club data is reference only and is not cited. A terminated third unit would be cancelled before 2020 and so outside what GEM tracks.

### Franklin Heating Station
*question about existing data; checklist rows 51 (Newly announced projects checked)*
- about: existence
- question: Should Mayo Clinic's Franklin Heating Station in Rochester be added now that its operating and planned units reach 55.1 MW?
- finding: The EIA-860M file for October 2026 lists plant 54224 with 27.5 MW operating, gas steam turbines and standby diesel engines, and 27.6 MW under construction or approved, a 7.5 MW gas turbine and six diesel engines, 55.1 MW in all. Most units are 2 to 7.5 MW standby engines or steam turbines at a clinic heat plant.
- recommendation: Add Franklin Heating Station as a new plant once the planned units are built, with the gas and diesel units from the EIA rows, owner Mayo Clinic. Until then leave it out, since the operating units alone are 27.5 MW.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - links: https://burnsmcd.com/projects/utility-master-plan-franklin-heating-station-updates (ok=True, contains_value=True)
- notes: Open the EIA-860M file at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. Sheet Operating, plant 54224: DG4 and DG5 at 2 MW, DG8 and DG10 at 3.1 MW, EG1 to EG3 at 2 MW, diesel; GEN1 and GEN2 at 2.5 MW and GEN3 at 6.3 MW, gas steam turbines; GEN6 at 6.5 MW, steam on purchased steam. Sheet Planned: CTG1, a 7.5 MW gas turbine, and EG11 to EG15 at 3.4 MW, diesel, under construction; DG9, 3.1 MW, approved. The Pollution Control Agency record holds the site as site 1829, air permit 10900019; the harvest saved no permit document for it. A Burns and McDonnell project page says Mayo Clinic hired it for a utility master plan that includes upgrades at the station. This is a different plant from GEM's Rochester power station, which is Rochester Public Utilities' planned Mt Simon turbine plant, per the utility's 2025 board presentations.

### Geronimo Power Nobles County Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: A trade site factsheet says the campus would have diesel generators on site.
- check again by: 2027-06
  - links: https://constructionreviewonline.com/inside-the-4b-data-center-plan-in-rural-southwestern-minnesota/2/ (ok=True, contains_value=True)
- notes: A trade site factsheet says the campus would have diesel generators on site. It gives no count or size. The Nobles County board voted against a zoning change that would let data centers go in farmland areas in April 2026, according to news reports found in a search. The agency database lists a Nobles County Data Center AUAR with 959 acres. Check the AUAR text and any air permit when the project moves.

### Google Hermantown Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: The Updated Hermantown Industrial AUAR in the Hermantown City Council packet of October 5, 2026 models at most 16 diesel generators of 2.75 MW each, 44 MW.
- check again by: 2027-06
  - links: https://hermantownmn.api.civicclerk.com/v1/Meetings/GetMeetingFileStream(fileId=6345,plainText=false) (ok=True, contains_value=True)
- notes: The Updated Hermantown Industrial AUAR in the Hermantown City Council packet of October 5, 2026 models at most 16 diesel generators of 2.75 MW each, 44 MW. Two site entrance generators of 0.56 MW and two fire pump engines of 0.186 MW add about 1.5 MW. The sum is about 45.5 MW, under the 50 MW threshold. An earlier city planning presentation of August 18, 2026 showed a second scenario of up to 20 generators, which would be about 55 MW; the October 2026 council packet and the final review settle on 16. The review says the proposer has not decided whether diesel backup will be used, and that more than 50 MW would need a certificate of need from the Public Utilities Commission. The council approved the project on October 30, 2026. Google's 700 MW agreement with Minnesota Power is grid supply, not on-site generation. No air permit for the site is in the Pollution Control Agency record. Check again when an air permit or a larger generator count appears.

### Google Pine Island Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: The KTTC report says air permits from the state pollution agency are still ahead.
- check again by: 2027-06
  - links: https://www.kttc.com/2026/09/30/developers-host-informational-session-state-permits-loom-over-pine-island-data-center/ (ok=True, contains_value=True)
- notes: The KTTC report says air permits from the state pollution agency are still ahead. No generator count or size is stated. The Goodhue County board records read for this run mention no generators for the project. The city of Pine Island does not post its records online. Check again when an air permit application appears.

### Meta Rosemount Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: The Meta data center in Rosemount holds an Option D registration air permit of May 2, 2024 under the name Jimnist LLC, Pollution Control Agency site 258472.
- check again by: 2027-06
  - links: https://www.startribune.com/700m-meta-data-center-in-rosemount-can-move-ahead-after-key-approval/600311735 (ok=True, contains_value=True)
- notes: The Meta data center in Rosemount holds an Option D registration air permit of May 2, 2024 under the name Jimnist LLC, Pollution Control Agency site 258472. The permit application of February 2024 lists three diesel emergency generators and one diesel fire pump: Cummins engines of 4,286, 2,922 and 732 horsepower and a 121 horsepower pump engine, on page 29 of the PDF. That is about 3 MW, 2 MW and 0.5 MW, about 5.5 MW in all, far under the 50 MW threshold. A Star Tribune article gives the grid load as 10 MW rising to at least 75 MW. The Rosemount city meeting page loads without file links, so the city packets could not be read; the Dakota County board presentation of April 7, 2026 on data centers names no larger generator fleet. The July 2026 report of a Meta minor source permit is about Meta's Louisiana site, not Rosemount. Check the agency record again for a permit amendment.

### Monticello Tech Edmonson Business Center Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: The applicant is Monticello Tech, LLC.
- check again by: 2027-06
  - links: https://www.monticellomn.gov/AgendaCenter/ViewFile/Agenda/_11302026-1405?packet=true (ok=True, contains_value=True)
- notes: The applicant is Monticello Tech, LLC. The city draft ordinance caps backup generation at less than 25 MW for the whole 547 acre district, and the application says the same. A staff note in the packet says 25 to 50 MW would need an environmental assessment worksheet and more than 50 MW would need a certificate of need. The city has not been given a generator count, fuel or size. Check again after the council vote and the first air permit filing.

### Oppidan Hampton Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: Oppidan paused the Hampton data center in November 2025 because the state would take 12 to 18 months to permit its backup generators, per the Star Tribune.
- check again by: 2027-06
  - links: https://www.startribune.com/developer-halts-two-minnesota-data-centers-over-permits-for-backup-generators/601507579 (ok=True, contains_value=True)
- notes: Oppidan paused the Hampton data center in November 2025 because the state would take 12 to 18 months to permit its backup generators, per the Star Tribune. The article gives no generator count or size. The Hampton city council and planning records are not posted online. The Dakota County board presentation of April 7, 2026 lists a Hampton Industrial AUAR and no generator count. No air permit for the site is in the Pollution Control Agency record and the Public Utilities Commission has no docket. Check with the Hampton city clerk and the agency record when work restarts.

### Oppidan North Mankato Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: Oppidan paused the North Mankato data center in November 2025 because the state would take 12 to 18 months to permit its backup generators, per the Star Tribune.
- check again by: 2027-06
  - links: https://www.startribune.com/developer-halts-two-minnesota-data-centers-over-permits-for-backup-generators/601507579 (ok=True, contains_value=True)
- notes: Oppidan paused the North Mankato data center in November 2025 because the state would take 12 to 18 months to permit its backup generators, per the Star Tribune. The article gives no generator count or size. The North Mankato city council agenda pages were opened; they are static pages with no date index and no generator item was found. The state environmental review database lists a North Mankato Industrial AUAR with Project Deacon, LLC as proposer. No air permit for the site is in the Pollution Control Agency record and the Public Utilities Commission has no docket. Check again when work restarts.

### Southern Minnesota Municipal Power Agency Austin Energy Station
*watch item, new to the tracker; checklist rows 51 (Newly announced projects checked)*
- what to watch: A Southern Minnesota Municipal Power Agency flyer and House committee memo of April 6, 2026 on bill HF4709 says the agency is exploring a new 49 MW natural gas combustion turbine plant in Austin, to b
- check again by: 2027-06
  - links: https://www.house.mn.gov/comm/docs/Lnw9_SXvn0egkDabxBDW7g.pdf (ok=True, contains_value=True)
  - links: https://www.lrl.mn.gov/archive/minutes/house/Lnw9_SXvn0egkDabxBDW7g.pdf (ok=True, contains_value=True)
- notes: A Southern Minnesota Municipal Power Agency flyer and House committee memo of April 6, 2026 on bill HF4709 says the agency is exploring a new 49 MW natural gas combustion turbine plant in Austin, to be known as the Austin Energy Station, on the site of the former Northeast Power Plant, and that it is in early design. The agency describes it as a plant separate from the Steele Energy Station in Owatonna, which GEM already holds at 49 MW. At 49 MW it is under the 50 MW threshold. The agency's 2025-2039 resource plan names no site and adds about 55 MW of dual fuel generation in all, which fits Steele alone. Austin is a municipal utility project, so its local record is the Austin Utilities board. The board page on the utility website, opened on December 9, 2026, posts no agenda files, and the Pollution Control Agency record holds the old Austin Utilities Northeast Power Station site, site 437, with no new permit. The Public Utilities Commission has no docket for it. The MISO queue has no request for it. Check again when the agency files its next plan, due December 2027, or applies for a permit.

### Tract Cannon Falls Technology Park Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: An opponent comment letter says the AUAR does not give the number or output of diesel generators.
- check again by: 2027-06
  - links: https://legalectric.org/f/2025/06/Overland-AUAR-Comment.-and-Attachmentsdocx.pdf (ok=True, contains_value=True)
- notes: An opponent comment letter says the AUAR does not give the number or output of diesel generators. The Dakota County presentation of April 2026 lists the Cannon Falls Industrial AUAR with a development contract. The proposer is MNLCO Dakota County Two and Three, LLC. The Farmington AUAR for the same developer says several hundred generators, so a similar fleet is likely, but no Cannon Falls document says so. The city of Cannon Falls records are not posted online. Check the city clerk and the air permit record.

## Checklist group Other

### Lyon power station
*question about existing data*
- about: other
- question: Should EIA plant code 69537 be added to the Other IDs of Lyon power station?
- finding: The EIA-860M file for October 2026 lists plant 69537, Lyon County Generating Station, with two 210 MW gas turbines in Lyon County. It is the same plant as GEM's Lyon power station.
- recommendation: Type EIA: 69537 into Other IDs for Lyon power station in the web form, keeping anything already there.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- notes: Open the EIA-860M file at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Planned, rows for plant 69537, generators 1 and 2. The point in that file, 44.226167, -95.75362, is the new location proposed for this plant.

### G100001054573 / Westside Energy Station / 1
*question about existing data*
- about: other
- question: Should Other IDs (unit) for Westside also list engine WES3?
- finding: The EIA-860M table for October 2026 lists five engines, WES1 to WES5. GEM's Other IDs (unit) names WES1, WES2, WES4 and WES5, and the unit already counts five engines.
- recommendation: Add EIA: WES3 to Other IDs (unit) by hand in the web form.
- notes: Where to find it:
- https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant 60564, generator WES3, 9.3 MW, operating.

## Checklist group 9. Close-out

Not record-level: the sheet and doc updates, research status, and the two database checks. These boxes are ticked by hand after the edits are applied: validation_report.py --closeout must print CLOSE-OUT CLEAN (row 54) and no_tracker.py lists the units with no tracker (row 56).
