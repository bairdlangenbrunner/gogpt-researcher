# Evidence — gogpt batch 20261209_1808_ET (us-ak, update)

Each section below is one group of the GOGPT QC/Country checklist. The records in it are the evidence for ticking that group's boxes; the row numbers are the checklist tab's own.

## Utility resource plans (checklist row 37)

The US IRPs tab has no row for this state, so no plan was read. The IRP box stays as it is on every unit.


## Checklist group 1. Validation report

Edits and questions that fix an error from the GEM validation report.

### G100000402555 / Beluga power station / 3
*change to an existing unit; checklist rows 7 (Validation report errors fixed)*
**Action:** In the unit's Milestone Timeline, add this dated step: mothballed, March 2023. Put the link in the entry's source.
- milestone `mothballed`: March 2023 (https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx)
- confidence: medium (independent: False)
- notes: The EIA-860M table for March 2023 is the first one that lists generator 3 as (SB) Standby/Backup. The table before it (including february_generator2023) lists it as operating. EIA reports status after the fact, so the real step may be a little earlier. The date is in https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx.

### G100000402556 / Beluga power station / 5
*change to an existing unit; checklist rows 7 (Validation report errors fixed)*
**Action:** In the unit's Milestone Timeline, add this dated step: mothballed, March 2023. Put the link in the entry's source.
- milestone `mothballed`: March 2023 (https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx)
- confidence: medium (independent: False)
- notes: The EIA-860M table for March 2023 is the first one that lists generator 5 as (SB) Standby/Backup. The table before it (including february_generator2023) lists it as operating. EIA reports status after the fact, so the real step may be a little earlier. The date is in https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx.

### G100000402557 / Beluga power station / BCC8_6
*change to an existing unit; checklist rows 7 (Validation report errors fixed)*
**Action:** In the unit's Milestone Timeline, add this dated step: mothballed, July 2022. Put the link in the entry's source.
- milestone `mothballed`: July 2022 (https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx)
- confidence: medium (independent: False)
- notes: The EIA-860M table for July 2022 is the first one that lists generator 6 as (OS) Out of service and not expected to return to service in the next calendar year. The table before it (including june_generator2022) lists it as operating. EIA reports status after the fact, so the real step may be a little earlier. The date is in https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx.

### G100000402558 / Beluga power station / BCC8_7
*change to an existing unit; checklist rows 7 (Validation report errors fixed)*
**Action:** In the unit's Milestone Timeline, add this dated step: mothballed, March 2023. Put the link in the entry's source.
- milestone `mothballed`: March 2023 (https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx)
- confidence: medium (independent: False)
- notes: The EIA-860M table for March 2023 is the first one that lists generator 7 as (SB) Standby/Backup. The table before it (including february_generator2023) lists it as operating. EIA reports status after the fact, so the real step may be a little earlier. The date is in https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx.

### G100000402416 / George M Sullivan Generation Plant 2 / GT8
*change to an existing unit; checklist rows 7 (Validation report errors fixed)*
**Action:** In the unit's Milestone Timeline, add this dated step: mothballed, July 2022. Put the link in the entry's source.
- milestone `mothballed`: July 2022 (https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx; https://www.eia.gov/electricity/data/eia860m/archive/xls/june_generator2022.xlsx)
- confidence: high (independent: False)
- notes: The July 2022 EIA monthly table first lists GT8 as standby. The June 2022 table lists it as operating. The date is in https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx. The date is in https://www.eia.gov/electricity/data/eia860m/archive/xls/june_generator2022.xlsx.

### G100001054301 / Hank Nikkels  power plant 1 / 1
*change to an existing unit; checklist rows 7 (Validation report errors fixed)*
**Action:** Set Plant name to Hank Nikkels power plant 1, with one space between Nikkels and power. It now has two spaces, which the web form reports as a validation error. A name has no Data Source box, so there is no link to add.
- `Plant name`: `Hank Nikkels  power plant 1` -> `Hank Nikkels power plant 1`
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: This fixes the validation report item on the plant name.

Name:
- GEM's name has two spaces between Nikkels and power. The web form reports 'Project name should not contain double spaces'.
- The federal monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 75, names the plant Hank Nikkels Plant 1.

## Checklist group 2. Blanks and unknowns

Empty or unknown cells that the research filled, and the ones it could not.

### G100001103185 / Bernice Lake power station / 2
*change to an existing unit*
**Action:** Leave Fuel of unit 2 (G100001103185) as fossil gas: natural gas. It is still correct. Add the 2 links below to the Fuel Data Source box. Keep the links already there.
- `Fuel`: `fossil gas: natural gas` -> `fossil gas: natural gas`
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026 gives energy source NG for this unit. The air permit Table 1 on page 2 lists fuel as natural gas. This matches GEM.

### G100001103185 / Bernice Lake power station / 2
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled), 42 (Exact location for approximate operating units (optional))*
**Action:** Set Latitude of all 3 units of Bernice Lake power station to 60.69350, Longitude to -151.38740 and Location accuracy to exact. They now say 60.6935, -151.3874 and exact, about 0 m away. Add the 2 links below to the Location Data Source box on each unit. Keep the links already there. Also set City to Nikiski, Local area (taluk, county) to Kenai Peninsula.
- `Latitude`: `60.6935` -> `60.69350`
- `Longitude`: `-151.3874` -> `-151.38740`
- `Location accuracy`: `exact` -> `exact`
- `City`: `` -> `Nikiski`
- `Local area (taluk, county)`: `` -> `Kenai Peninsula`
- location now: 60.6935, -151.3874 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=60.69350,-151.38740&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=60.69350,-151.38740)
- location proposed: 60.69350, -151.38740 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=60.69350,-151.38740&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=60.69350,-151.38740)
- moved: 0 m
- method: taken from a dataset point
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=60.69350,-151.38740 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026 places the plant in Kenai Peninsula county at 60.6935, -151.3874. The Alaska air permit statement of basis says the source has operated at its current location since 1963. The nearest place in Google Maps and the geocoder is Nikiski, about 5 km to the east, so that is the nearest city. Pin: https://www.google.com/maps/search/?api=1&query=60.6935,-151.3874 EIA-860M October 2026, sheet Operating, column County, reads 'Kenai Peninsula' for plant 6292. The word borough is the Alaska term for a county. This unit is still operating as of the October 2026 EIA table. No retirement notice, mothballing or owner change was found in the sources searched.

### G100001103186 / Bernice Lake power station / 3
*change to an existing unit*
**Action:** Leave Fuel of unit 3 (G100001103186) as fossil gas: natural gas. It is still correct. Add the 2 links below to the Fuel Data Source box. Keep the links already there.
- `Fuel`: `fossil gas: natural gas` -> `fossil gas: natural gas`
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026 gives energy source NG for this unit. The air permit Table 1 on page 2 lists fuel as natural gas. This matches GEM.

### G100001103187 / Bernice Lake power station / 4
*change to an existing unit*
**Action:** Leave Fuel of unit 4 (G100001103187) as fossil gas: natural gas. It is still correct. Add the 2 links below to the Fuel Data Source box. Keep the links already there.
- `Fuel`: `fossil gas: natural gas` -> `fossil gas: natural gas`
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026 gives energy source NG for this unit. The air permit Table 1 on page 2 lists fuel as natural gas. This matches GEM.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit*
**Action:** Leave Capacity (MW) of unit 1 (G100000414275) as 171.0. It is still correct. Add the 2 links below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `171.0` -> `171.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Capacity Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033108/Kv51k68he9nJjlqwP7kAfA2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M lists ten engines at 17.1 MW each, which is 171 MW. The air permit statement of basis at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033108/Kv51k68he9nJjlqwP7kAfA2, page 1, says 'The Eklutna Generation Station (EGS) is a 171-megawatt electric power plant'.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit*
**Action:** Leave Number Of Engines of unit 1 (G100000414275) as 10. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Number Of Engines`: `10` -> `10`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026 lists ten generators, EGS01 to EGS10, for plant 58989.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit*
**Action:** Leave Capacity Per Engine of unit 1 (G100000414275) as 17.1. It is still correct. Add the 2 links below to the Capacity Data Source box. Keep the links already there.
- `Capacity Per Engine`: `17.1` -> `17.1`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Capacity Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033107/ITaKPu7Hs9nASy5jhbsxjQ2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M lists 17.1 MW nameplate for each engine. The air operating permit at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033107/ITaKPu7Hs9nASy5jhbsxjQ2, Table 1, lists 'Wärtsilä 18V50DF 17.1 MW'.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit; checklist rows 17 (Unknown technology rechecked)*
**Action:** Leave Turbine/Engine Technology of unit 1 (G100000414275) as internal combustion. It is still correct. Add the 2 links below to the Turbine/Engine Technology Data Source box. Keep the links already there.
- `Turbine/Engine Technology`: `internal combustion` -> `internal combustion`
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033107/ITaKPu7Hs9nASy5jhbsxjQ2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M lists Natural Gas Internal Combustion Engine, prime mover IC.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit*
**Action:** Leave Fuel of unit 1 (G100000414275) as fossil gas: natural gas, fossil liquids: fuel oil. It is still correct. Add the 2 links below to the Fuel Data Source box. Keep the links already there.
- `Fuel`: `fossil gas: natural gas, fossil liquids: fuel oil` -> `fossil gas: natural gas, fossil liquids: fuel oil`
  - Fuel Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033108/Kv51k68he9nJjlqwP7kAfA2 (ok=True, contains_value=True)
  - Fuel Data Source: https://alaskapublic.org/news/economy/energy/2026-07-07/matanuska-electric-raises-electric-bills-as-natural-gas-costs-climb (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The statement of basis at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033108/Kv51k68he9nJjlqwP7kAfA2 says the generator engines are dual fuel and 'use a small amount of diesel when operating on gas'. The Alaska Public Media article says the plant 'is equipped to use both natural gas and oil'. This matches GEM.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched)*
**Action:** Set Operator(s) of unit 1 (G100000414275) to Matanuska Electric Association Inc. The box is empty now. Add the link below to the Operators Data Source box. Keep the links already there.
- `Operator(s)`: `` -> `Matanuska Electric Association Inc`
  - Operators Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033108/Kv51k68he9nJjlqwP7kAfA2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The same sentence says the plant is operated by the cooperative. The name matches the entity GEM already holds as owner, so no new entity is needed.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled), 42 (Exact location for approximate operating units (optional))*
**Action:** Set Latitude of unit 1 (G100000414275) to 61.45778, Longitude to -149.35139 and Location accuracy to exact. They now say 61.4577780, -149.3513890 and exact, about 0 m away. Add the 2 links below to the Location Data Source box. Keep the links already there. Also set City to Anchorage.
- `Latitude`: `61.4577780` -> `61.45778`
- `Longitude`: `-149.3513890` -> `-149.35139`
- `Location accuracy`: `exact` -> `exact`
- `City`: `` -> `Anchorage`
- location now: 61.4577780, -149.3513890 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=61.45778,-149.35139&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=61.45778,-149.35139)
- location proposed: 61.45778, -149.35139 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=61.45778,-149.35139&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=61.45778,-149.35139)
- moved: 0 m
- method: taken from a dataset point
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=61.45778,-149.35139 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026 lists the county as Anchorage, and the permit's agency office line reads Anchorage. The plant is in the Municipality of Anchorage near Eagle River. A reviewer may prefer Eagle River or Chugiak. Pin: https://www.google.com/maps/search/?api=1&query=61.45778,-149.35139 The unit is operating. The October 2026 EIA table and a July 2026 news article agree. No retirement or ownership change was found.

### G100001054301 / Hank Nikkels  power plant 1 / 1
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled), 42 (Exact location for approximate operating units (optional))*
**Action:** Set Latitude of unit 1 (G100001054301) to 61.22210, Longitude to -149.86610 and Location accuracy to exact. They now say 61.2221000, -149.8661000 and exact, about 0 m away. Add the 2 links below to the Location Data Source box. Keep the links already there. Also set City to Anchorage.
- `Latitude`: `61.2221000` -> `61.22210`
- `Longitude`: `-149.8661000` -> `-149.86610`
- `Location accuracy`: `exact` -> `exact`
- `City`: `` -> `Anchorage`
- location now: 61.2221000, -149.8661000 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=61.22210,-149.86610&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=61.22210,-149.86610)
- location proposed: 61.22210, -149.86610 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=61.22210,-149.86610&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=61.22210,-149.86610)
- moved: 0 m
- method: taken from a dataset point
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=61.22210,-149.86610 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: City: - Open the EIA table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 75. The County column reads Anchorage and the point is 61.2221, -149.8661, inside the Municipality of Anchorage. Chugach Electric is based in Anchorage. - No document gave a street address, so Major area stays blank. I left the coordinates alone because GEM marks them exact. The unit is still operating in the October 2026 EIA table, with no planned retirement. A web search found no retirement or owner news. EIA also lists unit 4 at 27.0 MW as out of service and not expected to return, and a 2 MW black start engine. Neither is in GEM and both are under the size threshold.

### G100001054301 / Hank Nikkels  power plant 1 / 1
*question about existing data*
- about: Capacity (MW)
- question: Should unit 3R stay at 48.9 MW when the air permit says 30 MW?
- finding: The EIA table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx gives 48.9 MW nameplate for plant 75 generator 3R. The DEC Title V permit at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17171205/Fi5ck4fkwkPhcsIxLrYmcQ2 lists emission unit 3A, a GE LM2500+, at 30 MW.
- recommendation: Leave 48.9 MW as is, since GEM records the EIA nameplate. If the unit is wanted under 50 MW anyway, no change is needed.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17171205/Fi5ck4fkwkPhcsIxLrYmcQ2 (ok=None, contains_value=None)
- notes: The permit figure is a rating in the permit table. EIA gives the generator nameplate.

### STAK Energy Campus
*question about existing data; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
- about: Capacity (MW)
- question: Should STAK Energy Campus keep 3,000 MW and a 2030 start when a state notice says about 1 GW by late 2028?
- finding: The developer's state land notice says the gas plant will provide approximately 1 GW and begin operating by late 2028. The developer's impact analysis and the state's lease decision of November 10, 2026 say 1 to 3 GW, and STAK's press release of November 5, 2026 targets first power in 2030.
- recommendation: Keep Warda Ajaz's 3,000 MW, the top of the stated range, and her 2030 start year, which is the developer's newest date. Add the lease decision as a capacity source.
  - links: https://aws.state.ak.us/OnlinePublicNotices/Notices/Attachment.aspx?id=162595 (ok=None, contains_value=None)
  - links: https://aws.state.ak.us/OnlinePublicNotices/Notices/Attachment.aspx?id=161961 (ok=None, contains_value=None)
  - links: https://aws.state.ak.us/OnlinePublicNotices/Notices/Attachment.aspx?id=165095 (ok=True, contains_value=True)
  - links: https://www.prnewswire.com/news-releases/stak-energy-signs-long-term-agreement-to-bring-north-slope-natural-gas-to-market-302930119.html (ok=None, contains_value=None)
- notes: Warda Ajaz set 3,000 MW and a 2030 start year on December 7, 2026. These are the documents that bear on them.

Capacity:
- The land notice, attachment 162595 at https://aws.state.ak.us/OnlinePublicNotices/Notices/Attachment.aspx?id=162595, section 3 project description, says an on-site natural gas generation system 'will provide approximately 1 GW of power'.
- The cumulative impact analysis of April 2026 at https://aws.state.ak.us/OnlinePublicNotices/Notices/Attachment.aspx?id=161961, executive summary and section 3, says approximately 1 to 3 GW, with frame turbines of 250 to 600 MW or aeroderivative turbines of 50 to 150 MW still under study.
- The Department of Natural Resources final finding and decision for lease ADL 422741, signed November 10, 2026, attachment 1 at https://aws.state.ak.us/OnlinePublicNotices/Notices/Attachment.aspx?id=165095, page 20, says the pad will host a gas power system 'designed to produce 1-3 gigawatts', and the lease allows up to three gigawatts. The notice of the decision is at https://aws.state.ak.us/OnlinePublicNotices/Notices/View.aspx?id=225835.
- GEM records the high end of a range, so 3,000 MW stands.

Start year:
- The land notice says initial operations by late 2028.
- The lease decision gives a build-out of about six years after permits and no start year.
- The STAK press release of November 5, 2026 at https://www.prnewswire.com/news-releases/stak-energy-signs-long-term-agreement-to-bring-north-slope-natural-gas-to-market-302930119.html says 'The campus is targeting first power in 2030'. It is the newest company statement, so 2030 stands.

Backup engines:
- The impact analysis, paragraph that starts 'Standby Generation', says standby diesel generators will provide emergency and transitional power. No document gives their number or size.
- As of December 9, 2026 the state air permit list holds no application for STAK. When one is filed, count the standby engines and add them if the fleet reaches 50 MW.

## Checklist group 3. Status and timeline

Status changes, start and retirement years, planned retirements, Latest Activity.

### G100000402555 / Beluga power station / 3
*change to an existing unit*
**Action:** Add the entry below at the top of the Status Detail box of unit 3 (G100000402555), above the text already there. Keep the existing text below it, word for word. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

March 2023: The federal monthly generator table first lists this unit as standby, meaning available for service but not normally used. GEM records that as mothballed. The table does not give the day, so the month is that of the first table that shows the change.

https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx
- `Status Detail`: `(SB) Standby/Backup: available for service but not normally used, according to EIA April 2025 Report.` -> `March 2023: The federal monthly generator table first lists this unit as standby, meaning available for service but not normally used. GEM records that as mothballed. The table does not give the day, so the month is that of the first table that shows the change.

https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx

(SB) Standby/Backup: available for service but not normally used, according to EIA April 2025 Report.`
  - Status Detail: https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx (ok=True, contains_value=False)
- confidence: medium (independent: False)
- notes: This adds a dated step to the status history of Beluga unit 3. When the unit was mothballed: - Open https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx and go to the sheet Operating. Plant ID 96, Generator ID 3, column Status reads (SB) Standby/Backup in this file. - Open https://www.eia.gov/electricity/data/eia860m/archive/xls/february_generator2023.xlsx and the same row reads (OP) for operating. - So the step first appears in the March 2023 table. The exact date is not in any document I found, so the month is the month of the first table that shows it. Existing status: - The current status stays mothballed. No document shows the unit running again or retired. The October 2026 table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx still lists it as (SB) Standby/Backup. Why this is added: - The database's status history has a mothballed step with no date, and the web form reports it. This line gives that step a date. - The month is the first federal table that shows the change, so the real date may be a little earlier. - Warda Ajaz's line from December 7, 2026, which cites the April 2025 federal report, stays below the new line word for word. Her mothballed status is not changed. Unit 3 stays mothballed. The only change is a dated Status Detail line and its milestone from the federal table history.

### G100000402556 / Beluga power station / 5
*change to an existing unit*
**Action:** Add the entry below at the top of the Status Detail box of unit 5 (G100000402556), above the text already there. Keep the existing text below it, word for word. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

March 2023: The federal monthly generator table first lists this unit as standby, meaning available for service but not normally used. GEM records that as mothballed. The table does not give the day, so the month is that of the first table that shows the change.

https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx
- `Status Detail`: `(SB) Standby/Backup: available for service but not normally used, according to EIA April 2025 Report.` -> `March 2023: The federal monthly generator table first lists this unit as standby, meaning available for service but not normally used. GEM records that as mothballed. The table does not give the day, so the month is that of the first table that shows the change.

https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx

(SB) Standby/Backup: available for service but not normally used, according to EIA April 2025 Report.`
  - Status Detail: https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx (ok=True, contains_value=False)
- confidence: medium (independent: False)
- notes: This adds a dated step to the status history of Beluga unit 5. When the unit was mothballed: - Open https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx and go to the sheet Operating. Plant ID 96, Generator ID 5, column Status reads (SB) Standby/Backup in this file. - Open https://www.eia.gov/electricity/data/eia860m/archive/xls/february_generator2023.xlsx and the same row reads (OP) for operating. - So the step first appears in the March 2023 table. The exact date is not in any document I found, so the month is the month of the first table that shows it. Existing status: - The current status stays mothballed. No document shows the unit running again or retired. The October 2026 table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx still lists it as (SB) Standby/Backup. Why this is added: - The database's status history has a mothballed step with no date, and the web form reports it. This line gives that step a date. - The month is the first federal table that shows the change, so the real date may be a little earlier. - Warda Ajaz's line from December 7, 2026, which cites the April 2025 federal report, stays below the new line word for word. Her mothballed status is not changed. Unit 5 stays mothballed. The only change is a dated Status Detail line and its milestone from the federal table history.

### G100000402557 / Beluga power station / BCC8_6
*change to an existing unit*
**Action:** Add the entry below at the top of the Status Detail box of unit BCC8_6 (G100000402557), above the text already there. Keep the existing text below it, word for word. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

July 2022: The federal monthly generator table first lists this unit as out of service and not expected to return to service in the next calendar year. GEM records that as mothballed. The table does not give the day, so the month is that of the first table that shows the change.

https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx
- `Status Detail`: `(OS) Out of service and NOT expected to return to service in next calendar year, according to EIA  April 2025 Report.` -> `July 2022: The federal monthly generator table first lists this unit as out of service and not expected to return to service in the next calendar year. GEM records that as mothballed. The table does not give the day, so the month is that of the first table that shows the change.

https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx

(OS) Out of service and NOT expected to return to service in next calendar year, according to EIA  April 2025 Report.`
  - Status Detail: https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx (ok=True, contains_value=False)
- confidence: medium (independent: False)
- notes: This adds a dated step to the status history of Beluga unit BCC8_6. When the unit was mothballed: - Open https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx and go to the sheet Operating. Plant ID 96, Generator ID 6, column Status reads (OS) Out of service and not expected to return to service in the next calendar year in this file. - Open https://www.eia.gov/electricity/data/eia860m/archive/xls/june_generator2022.xlsx and the same row reads (OP) for operating. - So the step first appears in the July 2022 table. The exact date is not in any document I found, so the month is the month of the first table that shows it. Existing status: - The current status stays mothballed. No document shows the unit running again or retired. The October 2026 table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx still lists it as (OS) Out of service and not expected to return to service in the next calendar year. Why this is added: - The database's status history has a mothballed step with no date, and the web form reports it. This line gives that step a date. - The month is the first federal table that shows the change, so the real date may be a little earlier. - Warda Ajaz's line from December 7, 2026, which cites the April 2025 federal report, stays below the new line word for word. Her mothballed status is not changed. Unit BCC8_6 stays mothballed. The only change is a dated Status Detail line and its milestone from the federal table history.

### G100000402557 / Beluga power station / BCC8_6
*change to an existing unit*
**Action:** Leave Status of unit BCC8_6 (G100000402557) as mothballed. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `mothballed` -> `mothballed`
  - Status Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17241512/CL7ZK298De4Q1rJGeE3Sug2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: This re-verifies the mothballed status with a permit document. Status: - Open the Alaska Department of Environmental Conservation Final Statement of Basis for Title V permit AQ0106TVP05P at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17241512/CL7ZK298De4Q1rJGeE3Sug2. In the section on potential to emit, the paragraph that starts 'For the diesel-fired engines' says 'EU IDs 6 and 7 have been mothballed and there are no plans to restart either unit in the short term'. - Emission units 6 and 7 are Beluga generators 6 and 7, which GEM lists as BCC8_6 and BCC8_7. - This agrees with GEM's current status, so no change is proposed.

### G100000402558 / Beluga power station / BCC8_7
*change to an existing unit*
**Action:** Add the entry below at the top of the Status Detail box of unit BCC8_7 (G100000402558), above the text already there. Keep the existing text below it, word for word. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

March 2023: The federal monthly generator table first lists this unit as standby, meaning available for service but not normally used. GEM records that as mothballed. The table does not give the day, so the month is that of the first table that shows the change.

https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx
- `Status Detail`: `(SB) Standby/Backup: available for service but not normally used, according to EIA April 2025 Report.` -> `March 2023: The federal monthly generator table first lists this unit as standby, meaning available for service but not normally used. GEM records that as mothballed. The table does not give the day, so the month is that of the first table that shows the change.

https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx

(SB) Standby/Backup: available for service but not normally used, according to EIA April 2025 Report.`
  - Status Detail: https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx (ok=True, contains_value=False)
- confidence: medium (independent: False)
- notes: This adds a dated step to the status history of Beluga unit BCC8_7. When the unit was mothballed: - Open https://www.eia.gov/electricity/data/eia860m/archive/xls/march_generator2023.xlsx and go to the sheet Operating. Plant ID 96, Generator ID 7, column Status reads (SB) Standby/Backup in this file. - Open https://www.eia.gov/electricity/data/eia860m/archive/xls/february_generator2023.xlsx and the same row reads (OP) for operating. - So the step first appears in the March 2023 table. The exact date is not in any document I found, so the month is the month of the first table that shows it. Existing status: - The current status stays mothballed. No document shows the unit running again or retired. The October 2026 table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx still lists it as (SB) Standby/Backup. Why this is added: - The database's status history has a mothballed step with no date, and the web form reports it. This line gives that step a date. - The month is the first federal table that shows the change, so the real date may be a little earlier. - Warda Ajaz's line from December 7, 2026, which cites the April 2025 federal report, stays below the new line word for word. Her mothballed status is not changed. Unit BCC8_7 stays mothballed. The only change is a dated Status Detail line and its milestone from the federal table history.

### G100000402558 / Beluga power station / BCC8_7
*change to an existing unit*
**Action:** Leave Status of unit BCC8_7 (G100000402558) as mothballed. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `mothballed` -> `mothballed`
  - Status Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17241512/CL7ZK298De4Q1rJGeE3Sug2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: This re-verifies the mothballed status with a permit document. Status: - Open the Alaska Department of Environmental Conservation Final Statement of Basis for Title V permit AQ0106TVP05P at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17241512/CL7ZK298De4Q1rJGeE3Sug2. In the section on potential to emit, the paragraph that starts 'For the diesel-fired engines' says 'EU IDs 6 and 7 have been mothballed and there are no plans to restart either unit in the short term'. - Emission units 6 and 7 are Beluga generators 6 and 7, which GEM lists as BCC8_6 and BCC8_7. - This agrees with GEM's current status, so no change is proposed.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit*
**Action:** Leave Start year of unit 1 (G100000414275) as 2015. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `2015` -> `2015`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M, rows: Plant 58989 Eklutna Generation Station, generators EGS01 to EGS10, status OP, nameplate 17.1 MW each, Natural Gas Internal Combustion Engine, operating year 2015. Operating months are February and April 2015 on the rows read. This matches GEM.

### G100000402416 / George M Sullivan Generation Plant 2 / GT8
*change to an existing unit*
**Action:** Add the entry below at the top of the Status Detail box of unit GT8 (G100000402416), above the text already there. Keep the existing text below it, word for word. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

July 2022: The federal monthly generator table first lists this unit as standby, meaning available for service but not normally used. The June 2022 table still lists it as operating. The table does not give the day.

https://www.eia.gov/electricity/data/eia860m/archive/xls/june_generator2022.xlsx
https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx
- `Status Detail`: `(SB) Standby/Backup: available for service but not normally used, according to EIA April 2025 Report.` -> `July 2022: The federal monthly generator table first lists this unit as standby, meaning available for service but not normally used. The June 2022 table still lists it as operating. The table does not give the day.

https://www.eia.gov/electricity/data/eia860m/archive/xls/june_generator2022.xlsx
https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx

(SB) Standby/Backup: available for service but not normally used, according to EIA April 2025 Report.`
  - Status Detail: https://www.eia.gov/electricity/data/eia860m/archive/xls/june_generator2022.xlsx (ok=True, contains_value=False)
  - Status Detail: https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx (ok=True, contains_value=False)
- confidence: high (independent: False)
- notes: Dating the mothballed step: - Open the EIA table for June 2022 at https://www.eia.gov/electricity/data/eia860m/archive/xls/june_generator2022.xlsx, sheet Operating, plant 6559, generator GT8. Status reads "(OP) Operating". - Open the table for July 2022 at https://www.eia.gov/electricity/data/eia860m/archive/xls/july_generator2022.xlsx, same sheet and row. Status reads "(SB) Standby/Backup: available for service but not normally used". The unit stays standby in every later table I opened, through October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. - So July 2022 is the earliest report of the standby step. The tables do not say the day the change was made. - The standby status is still current in the October 2026 table, so the unit is still mothballed. No second publisher reported a change, and none is needed because the status does not change. - Warda Ajaz's line from December 7, 2026, which cites the April 2025 federal report, stays below the new line word for word. Her mothballed status is not changed.

### G100001096424 / STAK Energy Campus / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Set Status Detail of unit 1 (G100001096424) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

November 2026: The Alaska Department of Natural Resources approved a 50-year state land lease for the STAK Energy Campus. STAK Energy and ExxonMobil Alaska Production signed a 15-year gas sale agreement on November 5, 2026. The project still needs a federal wetlands permit and a state air permit, and no air permit application was on the state's list on December 9, 2026.

https://alaskapublic.org/news/economy/energy/2026-11-11/alaska-approves-50-year-land-lease-for-large-natural-gas-powered-data-center-in-the-arctic
https://www.prnewswire.com/news-releases/stak-energy-signs-long-term-agreement-to-bring-north-slope-natural-gas-to-market-302930119.html
- `Status Detail`: `` -> `November 2026: The Alaska Department of Natural Resources approved a 50-year state land lease for the STAK Energy Campus. STAK Energy and ExxonMobil Alaska Production signed a 15-year gas sale agreement on November 5, 2026. The project still needs a federal wetlands permit and a state air permit, and no air permit application was on the state's list on December 9, 2026.

https://alaskapublic.org/news/economy/energy/2026-11-11/alaska-approves-50-year-land-lease-for-large-natural-gas-powered-data-center-in-the-arctic
https://www.prnewswire.com/news-releases/stak-energy-signs-long-term-agreement-to-bring-north-slope-natural-gas-to-market-302930119.html`
  - Status Detail: https://alaskapublic.org/news/economy/energy/2026-11-11/alaska-approves-50-year-land-lease-for-large-natural-gas-powered-data-center-in-the-arctic (ok=True, contains_value=True)
  - Status Detail: https://www.prnewswire.com/news-releases/stak-energy-signs-long-term-agreement-to-bring-north-slope-natural-gas-to-market-302930119.html (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: This adds the newest steps to the status log. What the sources say: - Open the Alaska Public Media article of November 11, 2026 at https://alaskapublic.org/news/economy/energy/2026-11-11/alaska-approves-50-year-land-lease-for-large-natural-gas-powered-data-center-in-the-arctic. It says the state approved the 50-year lease and that 'additional permits will be needed before construction takes place'. - Open the STAK press release at https://www.prnewswire.com/news-releases/stak-energy-signs-long-term-agreement-to-bring-north-slope-natural-gas-to-market-302930119.html. Its first sentence says the gas sale agreement was signed on November 5, 2026 and is for 15 years. - The state air permit list had no STAK application when it was read on December 9, 2026. - This line adds text only. Warda Ajaz's status and its dates stay as she set them on December 7, 2026.

### G100001096424 / STAK Energy Campus / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Capacity (MW) of unit 1 (G100001096424) as 3000.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `3000.0` -> `3000.0`
  - Capacity Data Source: https://www.prnewswire.com/news-releases/stak-energy-signs-long-term-agreement-to-bring-north-slope-natural-gas-to-market-302930119.html (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: This confirms the current value as the top of the stated range. Capacity: - Open https://aws.state.ak.us/OnlinePublicNotices/Notices/Attachment.aspx?id=161961. The executive summary says 'natural gas power generation equipment producing approximately 1-3 gigawatts'. The range is recorded at its high end. - The press release at https://www.prnewswire.com/news-releases/stak-energy-signs-long-term-agreement-to-bring-north-slope-natural-gas-to-market-302930119.html says the gas supply is 'enough natural gas to generate nearly 3 GW of power'.

### G100001096424 / STAK Energy Campus / 1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Owner(s) of unit 1 (G100001096424) as Stak Energy Corporation [100%]. It is still correct. Add the link below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Stak Energy Corporation [100%]` -> `Stak Energy Corporation [100%]`
  - Owners Data Source: https://www.prnewswire.com/news-releases/stak-energy-signs-long-term-agreement-to-bring-north-slope-natural-gas-to-market-302930119.html (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The press release at https://www.prnewswire.com/news-releases/stak-energy-signs-long-term-agreement-to-bring-north-slope-natural-gas-to-market-302930119.html is from STAK Energy Corporation, which signed the gas sale agreement and plans to build the campus. No partner or share is named. This confirms GEM's owner.

### G100000402555 / Beluga power station / 3
*question about existing data; checklist rows 50 (Other last-minute status changes checked)*
- about: Status
- question: Are Beluga units 3 and 5 still mothballed, when Chugach's December 2026 filing names only units 6 and 7 as preserved?
- finding: The air permit statement of basis says units 6 and 7 are mothballed, and a rating agency report filed by Chugach on December 3, 2026 names only Beluga units 6 and 7 as in preservation status. It gives 923.1 MW owned and 764.5 MW net of mothballed plant, about 158.6 MW mothballed, while GEM marks four units mothballed for 281 MW. The federal October 2026 table lists units 3, 5 and 7 as standby and unit 6 as out of service.
- recommendation: Keep Warda Ajaz's mothballed status on all four units for now. Change units 3 and 5 to operating only if a Chugach unit list or the next Beluga permit shows them in regular service.
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17241512/CL7ZK298De4Q1rJGeE3Sug2 (ok=None, contains_value=None)
  - links: https://rca.alaska.gov/RCAWeb/Dockets/DocketDetails.aspx?id=482ffdac-49e7-4ca3-ada8-70d5a1a65867 (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: The permit statement of basis is at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17241512/CL7ZK298De4Q1rJGeE3Sug2, in the section on potential to emit, the paragraph that starts 'For the diesel-fired engines': 'EU IDs 6 and 7 have been mothballed and there are no plans to restart either unit in the short term'. The rating agency report is an exhibit to the Highers testimony in commission docket U-26-031, filed December 3, 2026, on the page headed Operating Cost Flexibility. The docket page is https://rca.alaska.gov/RCAWeb/Dockets/DocketDetails.aspx?id=482ffdac-49e7-4ca3-ada8-70d5a1a65867. The filing itself sits behind a bot check, so only the docket page is linked; I read the copy the commission served. The federal October 2026 table is at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 96. Warda Ajaz set all four units to mothballed on December 7, 2026. No document read disagrees for units 6 and 7. The rating agency sentence is a summary, not a unit table, so it is a question and not a change.

## Checklist group 5. Turbine make and model

Equipment manufacturer and model, especially on units in development.

### G100001103185 / Bernice Lake power station / 2
*change to an existing unit*
**Action:** Set Equipment Manufacturer/Model of unit 2 (G100001103185) to GE Frame 5 Model M. The box is empty now. Add the link below to the Turbine/Engine Equipment Data Source box. Keep the links already there.
- `Equipment Manufacturer/Model`: `` -> `GE Frame 5 Model M`
  - Turbine/Engine Equipment Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the air operating permit at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2, page 2, Table 1, Emissions Unit Inventory. The row for Generating Unit No. 2 reads 'GE Frame 5 Turbine Model M', natural gas, 263.0 MMBtu/hr, installed 1971.

### G100001103186 / Bernice Lake power station / 3
*change to an existing unit*
**Action:** Set Equipment Manufacturer/Model of unit 3 (G100001103186) to GE Frame 5 Model PG3541. The box is empty now. Add the link below to the Turbine/Engine Equipment Data Source box. Keep the links already there.
- `Equipment Manufacturer/Model`: `` -> `GE Frame 5 Model PG3541`
  - Turbine/Engine Equipment Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the air operating permit at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2, page 2, Table 1, Emissions Unit Inventory. The row for Generating Unit No. 3 reads 'GE Frame 5 Turbine Model PG3541', natural gas, 324.5 MMBtu/hr, installed 1978.

### G100001103187 / Bernice Lake power station / 4
*change to an existing unit*
**Action:** Set Equipment Manufacturer/Model of unit 4 (G100001103187) to GE Frame 5 Model PG3541. The box is empty now. Add the link below to the Turbine/Engine Equipment Data Source box. Keep the links already there.
- `Equipment Manufacturer/Model`: `` -> `GE Frame 5 Model PG3541`
  - Turbine/Engine Equipment Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the air operating permit at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2, page 2, Table 1, Emissions Unit Inventory. The row for Generating Unit No. 4 reads 'GE Frame 5 Turbine Model PG3541', natural gas, 324.5 MMBtu/hr, installed 1981.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit*
**Action:** Set Equipment Manufacturer/Model of unit 1 (G100000414275) to Wärtsilä 18V50DF. The box is empty now. Add the link below to the Turbine/Engine Equipment Data Source box. Keep the links already there.
- `Equipment Manufacturer/Model`: `` -> `Wärtsilä 18V50DF`
  - Turbine/Engine Equipment Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033107/ITaKPu7Hs9nASy5jhbsxjQ2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the air operating permit at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033107/ITaKPu7Hs9nASy5jhbsxjQ2, Table 1, Emissions Unit Inventory. Each generator engine row reads 'Generator Engine Wärtsilä 18V50DF 17.1 MW March 2012'.

### G100000402415 / George M Sullivan Generation Plant 2 / 7
*change to an existing unit*
**Action:** Set Equipment Manufacturer/Model of unit 7 (G100000402415) to General Electric Frame 7 PG7981. The box is empty now. Add the link below to the Turbine/Engine Equipment Data Source box. Keep the links already there.
- `Equipment Manufacturer/Model`: `` -> `General Electric Frame 7 PG7981`
  - Turbine/Engine Equipment Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17223675/rYjH6TLvO5mQZZNsRYMb7A2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the Title V air permit AQ0203TVP05P at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17223675/rYjH6TLvO5mQZZNsRYMb7A2 and find the emission unit table. Emission unit 2 reads "General Electric Frame 7 PG7981 Natural Gas 1,093 MMBtu/hr 1979". The 1979 year matches the EIA start year for unit 7, so I read it as this unit.

### G100000402130 / George M Sullivan Generation Plant 2 / CC2
*change to an existing unit*
**Action:** Set Equipment Manufacturer/Model of unit CC2 (G100000402130) to General Electric LM6000 PF. The box is empty now. Add the link below to the Turbine/Engine Equipment Data Source box. Keep the links already there.
- `Equipment Manufacturer/Model`: `` -> `General Electric LM6000 PF`
  - Turbine/Engine Equipment Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17223675/rYjH6TLvO5mQZZNsRYMb7A2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the Title V air permit at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17223675/rYjH6TLvO5mQZZNsRYMb7A2 and find the emission unit table. Emission units 6 and 7 each read "General Electric LM6000 PF Natural Gas 430 MMBtu/hr 2017". They match the 2017 start of CC2.

### G100001054301 / Hank Nikkels  power plant 1 / 1
*change to an existing unit*
**Action:** Set Equipment Manufacturer/Model of unit 1 (G100001054301) to GE LM2500+. The box is empty now. Add the link below to the Turbine/Engine Equipment Data Source box. Keep the links already there.
- `Equipment Manufacturer/Model`: `` -> `GE LM2500+`
  - Turbine/Engine Equipment Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17171205/Fi5ck4fkwkPhcsIxLrYmcQ2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the Title V air permit AQ0202TVP05P at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17171205/Fi5ck4fkwkPhcsIxLrYmcQ2 and find the emission unit table. The row for 3A reads "GE LM2500+ Natural Gas 30 MW 2007".

### G100000401988 / Nikiski cogenerationeration power station / CC1
*change to an existing unit*
**Action:** Set Equipment Manufacturer/Model of unit CC1 (G100000401988) to GE Frame 6B MS6001B. The box is empty now. Add the link below to the Turbine/Engine Equipment Data Source box. Keep the links already there.
- `Equipment Manufacturer/Model`: `` -> `GE Frame 6B MS6001B`
  - Turbine/Engine Equipment Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17026532/snn8XcMcLFzSDRUGXzHPng2 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Open the Title V air permit AQ1190TVP03P at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17026532/snn8XcMcLFzSDRUGXzHPng2 and find the emission unit table. Emission unit 1 reads "GE Frame 6B MS60001B 437.1 MMBtu/hr Natural Gas 2001". The permit gives 2001 while GEM and EIA give 2013 for the combined cycle start, so the turbine may be older equipment moved in.

## Checklist group 6. Owners and entities

Owner, operator and parent changes, and new owners or operators to create.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100000414275) as operating. It is still correct. Add the 2 links below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://alaskapublic.org/news/economy/energy/2026-07-07/matanuska-electric-raises-electric-bills-as-natural-gas-costs-climb (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026, sheet Operating, rows: Plant 58989 Eklutna Generation Station, generators EGS01 to EGS10, status OP, nameplate 17.1 MW each, Natural Gas Internal Combustion Engine, operating year 2015. No planned retirement is filled in. A July 2026 Alaska Public Media article at https://alaskapublic.org/news/economy/energy/2026-07-07/matanuska-electric-raises-electric-bills-as-natural-gas-costs-climb describes the dual-fuel plant as running and being considered for more oil-fired power. No retirement, mothballing or owner change was found. The unit is operating. The October 2026 EIA table and a July 2026 news article agree. No retirement or ownership change was found.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Owner(s) of unit 1 (G100000414275) as Matanuska Electric Association Inc [100%]. It is still correct. Add the link below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Matanuska Electric Association Inc [100%]` -> `Matanuska Electric Association Inc [100%]`
  - Owners Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033108/Kv51k68he9nJjlqwP7kAfA2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The statement of basis at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033108/Kv51k68he9nJjlqwP7kAfA2, page 1, says 'The EGS is owned and operated by the Permittee, Matanuska Electric Association, Inc.' This matches GEM.

### G100000414091 / North Pole power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100000414091) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, header row 3. Plant 6285, generator 1, status OP, nameplate 60.5 MW, operating year 1976, fuel DFO. - The planned retirement year and month columns are blank, and the unit is not on the Retired sheet. So the unit is still operating and no retirement is announced there. - Not found: a mothballing, retirement or owner change in any other document. Still operating in the October 2026 EIA table. No retirement or mothballing found. The air permit renewal AQ0110TVP05A has been under review since October 2024 and does not change the status. The statewide search opened every Regulatory Commission of Alaska docket since 2024 that touches generation, plans or gas supply. The only Golden Valley docket, U-24-021, is a service area change and names no new generator. The possible second LM6000 turbine at the North Pole Expansion plant is on the watch list, because the board has not approved a purchase.

### G100000414090 / North Pole power station / 2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 2 (G100000414090) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, header row 3. Plant 6285, generator 2, status OP, nameplate 60.5 MW, operating year 1977, fuel DFO. - The planned retirement year and month columns are blank, and the unit is not on the Retired sheet. So the unit is still operating and no retirement is announced there. - Not found: a mothballing, retirement or owner change in any other document. Still operating in the October 2026 EIA table. No retirement or mothballing found. The air permit renewal AQ0110TVP05A has been under review since October 2024 and does not change the status. The statewide search opened every Regulatory Commission of Alaska docket since 2024 that touches generation, plans or gas supply. The only Golden Valley docket, U-24-021, is a service area change and names no new generator. The possible second LM6000 turbine at the North Pole Expansion plant is on the watch list, because the board has not approved a purchase.

### G100000414089 / North Pole power station / CST1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CST1 (G100000414089) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, header row 3. Plant 6285, generators GT3 and STG1 (unit code CST1), status OP, nameplate 47.0 MW and 13.0 MW, operating year 2007, fuel WO. - The planned retirement year and month columns are blank, and the unit is not on the Retired sheet. So the unit is still operating and no retirement is announced there. - Not found: a mothballing, retirement or owner change in any other document. Still operating in the October 2026 EIA table. No retirement or mothballing found. The air permit renewal AQ0110TVP05A has been under review since October 2024 and does not change the status. The statewide search opened every Regulatory Commission of Alaska docket since 2024 that touches generation, plans or gas supply. The only Golden Valley docket, U-24-021, is a service area change and names no new generator. The possible second LM6000 turbine at the North Pole Expansion plant is on the watch list, because the board has not approved a purchase.

### G100000402990 / Soldotna power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100000402990) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, header row 3. Plant 57206, generator 1, status OP, nameplate 50.0 MW, operating month April, operating year 2014, fuel NG, prime mover GT. - The planned retirement year and month columns are blank, and the unit is not on the Retired sheet. So the unit is still operating and no retirement is announced there. - Not found: a mothballing, retirement or owner change in any other document. Still operating in the October 2026 EIA table with no planned retirement. The air permit renewal is under way. The statewide search opened every Regulatory Commission of Alaska docket since 2024 that touches generation, plans or gas supply, and none names a Homer Electric unit at Soldotna. The federal table lists a 50 MW gas turbine, Soldotna unit 2, on its Canceled or Postponed sheet. It was already on that sheet in December 2016, at https://www.eia.gov/electricity/data/eia860m/archive/xls/december_generator2016.xlsx, plant 57206, generator 2. It was cancelled before 2020, so GEM does not track it.

### G100000402040 / Southcentral power project / CC10
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC10 (G100000402040) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, header row 3. Plant 57036, generators 1 to 4 (unit code CC10), status OP, nameplate 48.8, 48.8, 48.8 and 57.5 MW, which total 203.9 MW, operating year 2013, fuel NG. - The planned retirement year and month columns are blank, and the unit is not on the Retired sheet. So the unit is still operating and no retirement is announced there. - Not found: a mothballing, retirement or owner change in any other document. Still operating in the October 2026 EIA table, with no planned retirement. The owner question and the missing air permit are raised as questions.

### G100000402040 / Southcentral power project / CC10
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit CC10 (G100000402040) to Chugach Electric Association Inc [100%]. It now says Chugach Electric Association Inc [70%]; Anchorage Municipal Light and Power Inc [30%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Chugach Electric Association Inc [70%]; Anchorage Municipal Light and Power Inc [30%]` -> `Chugach Electric Association Inc [100%]`
  - Owners Data Source: https://www.adn.com/business-economy/energy/2026/12/03/chugach-electric-inks-deal-with-hilcorp-to-extend-gas-supply-providing-temporary-relief-to-regions-crisis/ (ok=True, contains_value=True)
  - Owners Data Source: https://www.akbizmag.com/industry/energy/chugach-electric-completes-acquisition-of-mlp/ (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: This moves the 30 percent share that Anchorage Municipal Light and Power held to Chugach. Owner: - Open the Anchorage Daily News story of December 4, 2026 at https://www.adn.com/business-economy/energy/2026/12/03/chugach-electric-inks-deal-with-hilcorp-to-extend-gas-supply-providing-temporary-relief-to-regions-crisis/. The caption under the lead photo reads 'The natural gas-fired power plant Southcentral Power Project, owned by Chugach Electric'. It names no other owner. - Open the Alaska Business story at https://www.akbizmag.com/industry/energy/chugach-electric-completes-acquisition-of-mlp/. Its headline reads 'Chugach Electric Completes Acquisition of ML&P'. The sale closed on October 30, 2020, and Municipal Light and Power no longer exists as a utility. - The federal 2024 annual generator survey, owner schedule, still lists Anchorage Municipal Light and Power at 30 percent for plant 57036. That entry looks carried over from before the sale, so the change also has a question card. - The database already holds Chugach Electric Association Inc, so no new owner is needed.

### Bernice Lake power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Alaska Electric & Energy Cooperative (operator); lookup: Local lookup found nothing; not staged, raised as a question.

### G100001103185 / Bernice Lake power station / 2
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Owner(s)
- question: Should Bernice Lake name Alaska Electric and Energy Cooperative, which holds Homer Electric's generating plants?
- finding: The air permit statement of basis says the plant is owned and operated by Alaska Electric and Energy Cooperative, and the federal table names Homer Electric. A 2016 Peninsula Clarion story says the cooperative legally owns Homer Electric's generation and has Homer Electric as its sole member, so Homer Electric still owns the plant through it.
- recommendation: Leave the owner as Homer Electric Association Inc at 100 percent, as Warda Ajaz has it. Ask the entity team to add Alaska Electric and Energy Cooperative as a Homer Electric subsidiary if GEM wants the direct owner named.
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224675/WNTYgNFRh4QJhXtzd_4ZmA2 (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
  - links: https://www.peninsulaclarion.com/2016/10/30/hea-subsidiary-to-also-have-deregulation-election/ (ok=None, contains_value=None)
- notes: Open the statement of basis at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224675/WNTYgNFRh4QJhXtzd_4ZmA2, page 1, the paragraph that starts 'The stationary source, Bernice Lake Combustion Turbine (BCT) Plant, is owned and operated by'. The permit history on page 4 says an administrative amendment on January 25, 2012 changed the permittee 'from Chugach Electric Association to Alaska Electric & Energy Cooperative'. The EIA table is at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. I could not find a document that says how the cooperative relates to Homer Electric. The entity lookup found no local match for the cooperative name. The Peninsula Clarion story of October 30, 2016 is at https://www.peninsulaclarion.com/2016/10/30/hea-subsidiary-to-also-have-deregulation-election/. It says 'The subsidiary legally owns HEA's generation and transmission infrastructure and operates as a separate cooperative with HEA as its sole member.' HEA is Homer Electric Association. No document says Homer Electric gave up the plant, so no owner change is proposed. The Nikiski plant has the same question.

### G100000414275 / Eklutna Generation Station / 1
*question about existing data; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Status
- question: Does the Eklutna plant have a changed unit count in the pending air permit?
- finding: Three air permit applications are in progress at the Alaska environmental agency, filed in July and August 2026. The harvested index does not say they add engines.
- recommendation: Leave the unit as is and recheck the final permit when it issues.
- notes: The index of permits harvested for this plant lists the applications for a Title V renewal (received July 30, 2026), a minor permit and a modification. The drafting status is dated November 18, 2026. No document I opened states a new unit.

### G100000401988 / Nikiski cogenerationeration power station / CC1
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Owner(s)
- question: Should the Nikiski plant name Alaska Electric and Energy Cooperative, which holds Homer Electric's generating plants?
- finding: The air permit names Alaska Electric and Energy Cooperative as permit holder, and the federal table names Homer Electric. A 2016 Peninsula Clarion story says the cooperative legally owns Homer Electric's generation and transmission and has Homer Electric as its sole member.
- recommendation: Leave the owner as Homer Electric Association Inc at 100 percent. Ask the entity team to add Alaska Electric and Energy Cooperative as a Homer Electric subsidiary if GEM wants the direct owner named.
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17026532/snn8XcMcLFzSDRUGXzHPng2 (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
  - links: https://www.peninsulaclarion.com/2016/10/30/hea-subsidiary-to-also-have-deregulation-election/ (ok=None, contains_value=None)
- notes: The Title V permit AQ1190TVP03P is at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17026532/snn8XcMcLFzSDRUGXzHPng2, cover page. The federal table is at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, plant 55966. The Peninsula Clarion story of October 30, 2016 is at https://www.peninsulaclarion.com/2016/10/30/hea-subsidiary-to-also-have-deregulation-election/. It says 'The subsidiary legally owns HEA's generation and transmission infrastructure and operates as a separate cooperative with HEA as its sole member.' HEA is Homer Electric Association. The entity system has no entry for Alaska Electric and Energy Cooperative. Bernice Lake has the same question.

### STAK Energy Campus
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Stak Energy Corporation (owner); lookup: Already in GEM as the owner of this plant; no new entity needed.

### G100000402040 / Southcentral power project / CC10
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Owner(s)
- question: Is Chugach now the sole owner of the Southcentral Power Project?
- finding: A December 2026 Anchorage Daily News story calls the plant owned by Chugach Electric, and Chugach bought Anchorage Municipal Light and Power in October 2020. The federal 2024 owner schedule still lists Municipal Light and Power at 30 percent.
- recommendation: Accept the change to Chugach Electric Association Inc at 100 percent. Reject it only if a Chugach financial report shows the 30 percent share went elsewhere.
  - links: https://www.adn.com/business-economy/energy/2026/12/03/chugach-electric-inks-deal-with-hilcorp-to-extend-gas-supply-providing-temporary-relief-to-regions-crisis/ (ok=None, contains_value=None)
  - links: https://www.akbizmag.com/industry/energy/chugach-electric-completes-acquisition-of-mlp/ (ok=None, contains_value=None)
  - links: https://adn.com/alaska-news/article/southcentral-power-project-under-utility-control/2013/02/08 (ok=None, contains_value=None)
- notes: The Anchorage Daily News story is at https://www.adn.com/business-economy/energy/2026/12/03/chugach-electric-inks-deal-with-hilcorp-to-extend-gas-supply-providing-temporary-relief-to-regions-crisis/, photo caption. The Alaska Business story on the closing is at https://www.akbizmag.com/industry/energy/chugach-electric-completes-acquisition-of-mlp/. The federal owner schedule is in the 2024 annual survey at https://www.eia.gov/electricity/data/eia860/, sheet Ownership, plant 57036, generators 1 to 4, which list Chugach at 70 percent and Municipal Light and Power at 30 percent. Chugach stopped filing annual reports with the Securities and Exchange Commission in February 2021, so its last report there, for the third quarter of 2020, still describes the shared plant. A 2013 Anchorage Daily News story gives the original 70 and 30 percent split: https://adn.com/alaska-news/article/southcentral-power-project-under-utility-control/2013/02/08.

## Checklist group 7. IDs, IRPs and data centers

United States only: EIA and other IDs, utility resource plans, data center power (gas or diesel, routine or backup; a backup engine fleet counts and is added at the summed nameplate threshold).

### G100001103185 / Bernice Lake power station / 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 2 (G100001103185) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224675/WNTYgNFRh4QJhXtzd_4ZmA2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Alaska air permit statement of basis at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224675/WNTYgNFRh4QJhXtzd_4ZmA2, in the section on the stationary source (page 1), says 'The stationary source is a power generation plant with three natural gas-fired turbines.' The only backup equipment named is three diesel black start engines, which are separate emissions units 4 to 6. So these turbines are not a backup fleet and GEM's 'no' stands.

### G100001103186 / Bernice Lake power station / 3
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 3 (G100001103186) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224675/WNTYgNFRh4QJhXtzd_4ZmA2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Alaska air permit statement of basis at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224675/WNTYgNFRh4QJhXtzd_4ZmA2, in the section on the stationary source (page 1), says 'The stationary source is a power generation plant with three natural gas-fired turbines.' The only backup equipment named is three diesel black start engines, which are separate emissions units 4 to 6. So these turbines are not a backup fleet and GEM's 'no' stands.

### G100001103187 / Bernice Lake power station / 4
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 4 (G100001103187) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224675/WNTYgNFRh4QJhXtzd_4ZmA2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Alaska air permit statement of basis at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224675/WNTYgNFRh4QJhXtzd_4ZmA2, in the section on the stationary source (page 1), says 'The stationary source is a power generation plant with three natural gas-fired turbines.' The only backup equipment named is three diesel black start engines, which are separate emissions units 4 to 6. So these turbines are not a backup fleet and GEM's 'no' stands.

### G100000414275 / Eklutna Generation Station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100000414275) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033108/Kv51k68he9nJjlqwP7kAfA2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The statement of basis at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17033108/Kv51k68he9nJjlqwP7kAfA2, page 1, says the plant provides electricity to homes and businesses from Eagle River to the South Denali Princess Lodge. It is the cooperative's main power plant, not a backup fleet. The two diesel units named in the permit are separate black start generators.

### G100000402415 / George M Sullivan Generation Plant 2 / 7
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 7 (G100000402415) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the EIA monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, and find Plant 6559, generator 7, status OP, nameplate 102.6 MW, operating year 1979. The Sector column reads "Electric Utility" and the unit serves the grid, not a data center or a single site. - No document states Backup Power in words. The value no fits what the table shows, so this is a medium finding. The EIA table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx lists unit 7 as operating at 102.6 MW with no planned retirement. A web search found no news of a retirement, mothballing or owner change in 2026. GEM shows 103.0 MW, which is the same figure rounded.

### G100000402130 / George M Sullivan Generation Plant 2 / CC2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC2 (G100000402130) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the EIA monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, and find Plant 6559, generators 9, 10 and 11 (unit code CC2), status OP. The Sector column reads "Electric Utility" and the unit serves the grid, not a data center or a single site. - No document states Backup Power in words. The value no fits what the table shows, so this is a medium finding. The EIA table for October 2026 lists generators 9, 10 and 11 as operating, 60.4 plus 30.9 plus 60.4 MW, which is 151.7 MW. GEM shows 152.0 MW. No retirement or owner change was found.

### G100000402416 / George M Sullivan Generation Plant 2 / GT8
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit GT8 (G100000402416) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the EIA monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, and find Plant 6559, generator GT8, status SB, nameplate 92.6 MW, operating year 1984. The Sector column reads "Electric Utility" and the unit serves the grid, not a data center or a single site. - No document states Backup Power in words. The value no fits what the table shows, so this is a medium finding. - GT8 is listed as standby, which means available to the grid but not normally run. That is a grid reserve role, not backup for a customer site, so the value stays no. GT8 is still standby in the October 2026 EIA table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx at 92.6 MW, with no planned retirement. GEM shows 93.0 MW, the same figure rounded. No news of return to service or retirement was found.

### G100001054301 / Hank Nikkels  power plant 1 / 1
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** Set Start year of unit 1 (G100001054301) to 2007. It now says 1962. Add the 2 links below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `1962` -> `2007`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Start Year Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17171206/8hQCxmvBJ8x1PBzxDDv2Bg2 (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Start year: - Open the EIA table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 75, generator 3R. Operating Year reads 2007 and Operating Month reads 8. Status is OP and nameplate is 48.9 MW. - Open the DEC statement of basis at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17171206/8hQCxmvBJ8x1PBzxDDv2Bg2. The text says the owner "started up EU ID 3A in 2007". Emission unit 3A is the replacement turbine for old unit 3. - GEM shows 1962. The 1962 date belongs to old units 1 and 2, which EIA lists as retired in December 2016. Old unit 3 ran from 1968 to August 2004. So 2007 is right for this unit. This is an edit to the existing value. The unit is still operating in the October 2026 EIA table, with no planned retirement. A web search found no retirement or owner news. EIA also lists unit 4 at 27.0 MW as out of service and not expected to return, and a 2 MW black start engine. Neither is in GEM and both are under the size threshold.

### G100001054301 / Hank Nikkels  power plant 1 / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100001054301) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the EIA monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, and find Plant 75, generator 3R, status OP, nameplate 48.9 MW, operating year 2007. The Sector column reads "Electric Utility" and the unit serves the grid, not a data center or a single site. - No document states Backup Power in words. The value no fits what the table shows, so this is a medium finding.

### G100000401988 / Nikiski cogenerationeration power station / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000401988) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the EIA monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, and find Plant 55966, generators GT1 and ST1 (unit code CC1), status OP, 40.8 plus 40.0 MW. The Sector column reads "Electric Utility" and the unit serves the grid, not a data center or a single site. - No document states Backup Power in words. The value no fits what the table shows, so this is a medium finding. The EIA table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx lists GT1 and ST1 as operating at 80.8 MW in total, GEM shows 81.0 MW. The captive LNG sheet matches were not used. The sheet's Kenai LNG and Alaska LNG entries describe the terminals' own turbines, a separate proposed power system at Alaska LNG of 124 MW, and not this Homer Electric grid plant, so captive fields stay blank. The proposed Alaska LNG generators are a separate plant for the scope-wide captive review.

### G100000414091 / North Pole power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100000414091) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16884804/3jefVndYZPRhWWjCsqeqtA2 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the Golden Valley air operating permit AQ0110TVP04 at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16884804/3jefVndYZPRhWWjCsqeqtA2. The equipment list shows GT#1 (fuel oil, 1976), GT#2 (fuel oil, 1977) and the LM6000 turbines as the plant's generating units. - Section 22.2 says 'EU ID 1 is a limited use peaking unit, turbine generator'. A peaking unit serves the utility grid at high demand, so it is not a backup power unit in the data center sense. - No document says the units are backup power for a single site. So the value stays no. The evidence is indirect, so confidence is medium.

### G100000414090 / North Pole power station / 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 2 (G100000414090) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16884804/3jefVndYZPRhWWjCsqeqtA2 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the Golden Valley air operating permit AQ0110TVP04 at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16884804/3jefVndYZPRhWWjCsqeqtA2. The equipment list shows GT#1 (fuel oil, 1976), GT#2 (fuel oil, 1977) and the LM6000 turbines as the plant's generating units. - Section 22.2 says 'EU ID 1 is a limited use peaking unit, turbine generator'. A peaking unit serves the utility grid at high demand, so it is not a backup power unit in the data center sense. - No document says the units are backup power for a single site. So the value stays no. The evidence is indirect, so confidence is medium.

### G100000414089 / North Pole power station / CST1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CST1 (G100000414089) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16884804/3jefVndYZPRhWWjCsqeqtA2 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the Golden Valley air operating permit AQ0110TVP04 at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16884804/3jefVndYZPRhWWjCsqeqtA2. The equipment list shows GT#1 (fuel oil, 1976), GT#2 (fuel oil, 1977) and the LM6000 turbines as the plant's generating units. - Section 22.2 says 'EU ID 1 is a limited use peaking unit, turbine generator'. A peaking unit serves the utility grid at high demand, so it is not a backup power unit in the data center sense. - No document says the units are backup power for a single site. So the value stays no. The evidence is indirect, so confidence is medium.

### G100001096424 / STAK Energy Campus / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100001096424) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://aws.state.ak.us/OnlinePublicNotices/Notices/Attachment.aspx?id=161961 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: This gives a source for the Backup Power value that is already in GEM. Backup Power: - Open the cumulative impact analysis that STAK Energy filed with the Alaska Department of Natural Resources in April 2026 at https://aws.state.ak.us/OnlinePublicNotices/Notices/Attachment.aspx?id=161961. The section on the generation system says the gas turbines run 'in continuous baseload service', so they supply routine power. - The paragraph that starts 'Standby Generation' says 'Standby diesel generators will provide emergency and transitional power'. Those diesel engines are separate units that are not yet in GEM and have no size in any document. - So the gas unit is not backup power. The value stays no. The data center plant is still pre-construction with 2030 as the target. A state land lease was approved in November 2026. No air permit application exists yet in the state's permit list.

### G100000402990 / Soldotna power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100000402990) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17019118/hE1CEahtlwGgF0mkoSF2bA2 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the Alaska Electric and Energy Cooperative air operating permit AQ1189TVP02 at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17019118/hE1CEahtlwGgF0mkoSF2bA2. The equipment table lists the Combustion Turbine at 49 MW (401.4 MMBtu/hr) as the plant's generating unit. - The same table marks only a small Kohler 14 horsepower propane generator as 'Standby'. The turbine itself is not described as standby or backup. - No document calls the turbine backup power for a single site. So the value stays no. The evidence is indirect, so confidence is medium. Other notes: - The permit expired on 2026-11-05 and a renewal application AQ1189TVP03A was received on 2026-04-24. It is being drafted. The plant is still operating. - The permit lists 49 MW and EIA lists 50.0 MW nameplate. GEM keeps 50.0 MW.

### G100000402040 / Southcentral power project / CC10
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC10 (G100000402040) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.powermag.com/southcentral-power-project-anchorage-alaska/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - Open the Power magazine profile at https://www.powermag.com/southcentral-power-project-anchorage-alaska/. It says the plant is a combined cycle plant tied to the Chugach dispatch center through SCADA with full automatic generation control, which is grid generation. - The profile does not say anything about backup or standby use. So the value stays no. The evidence is indirect, so confidence is medium.

## Checklist group 8. New to the tracker

New plants and units ready to add, candidates to watch, and the possible-updates rows.

### G100001103185 / Bernice Lake power station / 2
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 43 (Ownership changes for operating units reviewed (optional)), 44 (LNG terminals with captive plants checked (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 2 (G100001103185) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx), sheet Operating, row: Plant 6292 Bernice Lake, generator 2, status OP, nameplate 20.7 MW, technology Natural Gas Fired Combustion Turbine, energy source NG, operating year 1971. No planned retirement month or year is filled in. No retirement, mothballing or owner change was found. This unit is still operating as of the October 2026 EIA table. No retirement notice, mothballing or owner change was found in the sources searched.

### G100001103185 / Bernice Lake power station / 2
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 44 (LNG terminals with captive plants checked (optional))*
**Action:** Leave Capacity (MW) of unit 2 (G100001103185) as 20.7. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `20.7` -> `20.7`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026, sheet Operating, row: Plant 6292 Bernice Lake, generator 2, status OP, nameplate 20.7 MW, technology Natural Gas Fired Combustion Turbine, energy source NG, operating year 1971. This matches the value GEM already shows.

### G100001103185 / Bernice Lake power station / 2
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 44 (LNG terminals with captive plants checked (optional))*
**Action:** Leave Start year of unit 2 (G100001103185) as 1971. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `1971` -> `1971`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026, sheet Operating, row: Plant 6292 Bernice Lake, generator 2, status OP, nameplate 20.7 MW, technology Natural Gas Fired Combustion Turbine, energy source NG, operating year 1971. Operating month is November. This matches GEM.

### G100001103185 / Bernice Lake power station / 2
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 17 (Unknown technology rechecked), 44 (LNG terminals with captive plants checked (optional))*
**Action:** Leave Turbine/Engine Technology of unit 2 (G100001103185) as gas turbine. It is still correct. Add the 2 links below to the Turbine/Engine Technology Data Source box. Keep the links already there.
- `Turbine/Engine Technology`: `gas turbine` -> `gas turbine`
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026 lists the unit as a Natural Gas Fired Combustion Turbine with prime mover GT. The Alaska air operating permit AQ0086TVP05 at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 also lists it as a turbine, on page 2 in Table 1, Emissions Unit Inventory.

### G100001103186 / Bernice Lake power station / 3
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 43 (Ownership changes for operating units reviewed (optional)), 44 (LNG terminals with captive plants checked (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 3 (G100001103186) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx), sheet Operating, row: Plant 6292 Bernice Lake, generator 3, status OP, nameplate 28.8 MW, technology Natural Gas Fired Combustion Turbine, energy source NG, operating year 1978. No planned retirement month or year is filled in. No retirement, mothballing or owner change was found. This unit is still operating as of the October 2026 EIA table. No retirement notice, mothballing or owner change was found in the sources searched.

### G100001103186 / Bernice Lake power station / 3
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 44 (LNG terminals with captive plants checked (optional))*
**Action:** Leave Capacity (MW) of unit 3 (G100001103186) as 28.8. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `28.8` -> `28.8`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026, sheet Operating, row: Plant 6292 Bernice Lake, generator 3, status OP, nameplate 28.8 MW, technology Natural Gas Fired Combustion Turbine, energy source NG, operating year 1978. This matches the value GEM already shows.

### G100001103186 / Bernice Lake power station / 3
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 44 (LNG terminals with captive plants checked (optional))*
**Action:** Leave Start year of unit 3 (G100001103186) as 1978. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `1978` -> `1978`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026, sheet Operating, row: Plant 6292 Bernice Lake, generator 3, status OP, nameplate 28.8 MW, technology Natural Gas Fired Combustion Turbine, energy source NG, operating year 1978. Operating month is December. This matches GEM.

### G100001103186 / Bernice Lake power station / 3
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 17 (Unknown technology rechecked), 44 (LNG terminals with captive plants checked (optional))*
**Action:** Leave Turbine/Engine Technology of unit 3 (G100001103186) as gas turbine. It is still correct. Add the 2 links below to the Turbine/Engine Technology Data Source box. Keep the links already there.
- `Turbine/Engine Technology`: `gas turbine` -> `gas turbine`
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026 lists the unit as a Natural Gas Fired Combustion Turbine with prime mover GT. The Alaska air operating permit AQ0086TVP05 at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 also lists it as a turbine, on page 2 in Table 1, Emissions Unit Inventory.

### G100001103187 / Bernice Lake power station / 4
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 43 (Ownership changes for operating units reviewed (optional)), 44 (LNG terminals with captive plants checked (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 4 (G100001103187) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx), sheet Operating, row: Plant 6292 Bernice Lake, generator 4, status OP, nameplate 27.2 MW, technology Natural Gas Fired Combustion Turbine, energy source NG, operating year 1981. No planned retirement month or year is filled in. No retirement, mothballing or owner change was found. This unit is still operating as of the October 2026 EIA table. No retirement notice, mothballing or owner change was found in the sources searched.

### G100001103187 / Bernice Lake power station / 4
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 44 (LNG terminals with captive plants checked (optional))*
**Action:** Leave Capacity (MW) of unit 4 (G100001103187) as 27.2. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `27.2` -> `27.2`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026, sheet Operating, row: Plant 6292 Bernice Lake, generator 4, status OP, nameplate 27.2 MW, technology Natural Gas Fired Combustion Turbine, energy source NG, operating year 1981. This matches the value GEM already shows.

### G100001103187 / Bernice Lake power station / 4
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 44 (LNG terminals with captive plants checked (optional))*
**Action:** Leave Start year of unit 4 (G100001103187) as 1981. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `1981` -> `1981`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026, sheet Operating, row: Plant 6292 Bernice Lake, generator 4, status OP, nameplate 27.2 MW, technology Natural Gas Fired Combustion Turbine, energy source NG, operating year 1981. Operating month is not recorded here. This matches GEM.

### G100001103187 / Bernice Lake power station / 4
*change to an existing unit; checklist rows 6 (Captive LNG sheet checked), 17 (Unknown technology rechecked), 44 (LNG terminals with captive plants checked (optional))*
**Action:** Leave Turbine/Engine Technology of unit 4 (G100001103187) as gas turbine. It is still correct. Add the 2 links below to the Turbine/Engine Technology Data Source box. Keep the links already there.
- `Turbine/Engine Technology`: `gas turbine` -> `gas turbine`
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: EIA-860M October 2026 lists the unit as a Natural Gas Fired Combustion Turbine with prime mover GT. The Alaska air operating permit AQ0086TVP05 at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 also lists it as a turbine, on page 2 in Table 1, Emissions Unit Inventory.

### Alaska LNG Gas Treatment Plant power station
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the Alaska LNG Gas Treatment Plant power station with the six unit rows below.
- `State/Province`: `` -> `Alaska`
- `Local area (taluk, county)`: `` -> `North Slope`
- `City`: `` -> `Prudhoe Bay`
- `Other Name(s)`: `` -> `Alaska LNG GTP; 8 Star Alaska Gas Treatment Plant`
- `Latitude`: `` -> `70.3199`
- `Longitude`: `` -> `-148.5573`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `8 Star Alaska LLC [100%]`
- unit GT1 `Fuel`: `fossil gas: natural gas`
- unit GT1 `Status`: `pre-construction`
- unit GT1 `Turbine/Engine Technology`: `gas turbine`
- unit GT1 `Capacity (MW)`: `40.0`
- unit GT1 `Captive industry use`: `power`
- unit GT1 `Captive industry type`: `LNG production / liquefaction`
- unit GT1 `Captive non-industry use`: `none`
- unit GT1 milestone `pre-construction`: February 2025 (https://dec.alaska.gov/air/air-permit/8-star-alaska-gtp-permit-extension)
- unit GT2 `Fuel`: `fossil gas: natural gas`
- unit GT2 `Status`: `pre-construction`
- unit GT2 `Turbine/Engine Technology`: `gas turbine`
- unit GT2 `Capacity (MW)`: `40.0`
- unit GT2 `Captive industry use`: `power`
- unit GT2 `Captive industry type`: `LNG production / liquefaction`
- unit GT2 `Captive non-industry use`: `none`
- unit GT2 milestone `pre-construction`: February 2025 (https://dec.alaska.gov/air/air-permit/8-star-alaska-gtp-permit-extension)
- unit GT3 `Fuel`: `fossil gas: natural gas`
- unit GT3 `Status`: `pre-construction`
- unit GT3 `Turbine/Engine Technology`: `gas turbine`
- unit GT3 `Capacity (MW)`: `40.0`
- unit GT3 `Captive industry use`: `power`
- unit GT3 `Captive industry type`: `LNG production / liquefaction`
- unit GT3 `Captive non-industry use`: `none`
- unit GT3 milestone `pre-construction`: February 2025 (https://dec.alaska.gov/air/air-permit/8-star-alaska-gtp-permit-extension)
- unit GT4 `Fuel`: `fossil gas: natural gas`
- unit GT4 `Status`: `pre-construction`
- unit GT4 `Turbine/Engine Technology`: `gas turbine`
- unit GT4 `Capacity (MW)`: `40.0`
- unit GT4 `Captive industry use`: `power`
- unit GT4 `Captive industry type`: `LNG production / liquefaction`
- unit GT4 `Captive non-industry use`: `none`
- unit GT4 milestone `pre-construction`: February 2025 (https://dec.alaska.gov/air/air-permit/8-star-alaska-gtp-permit-extension)
- unit GT5 `Fuel`: `fossil gas: natural gas`
- unit GT5 `Status`: `pre-construction`
- unit GT5 `Turbine/Engine Technology`: `gas turbine`
- unit GT5 `Capacity (MW)`: `40.0`
- unit GT5 `Captive industry use`: `power`
- unit GT5 `Captive industry type`: `LNG production / liquefaction`
- unit GT5 `Captive non-industry use`: `none`
- unit GT5 milestone `pre-construction`: February 2025 (https://dec.alaska.gov/air/air-permit/8-star-alaska-gtp-permit-extension)
- unit GT6 `Fuel`: `fossil gas: natural gas`
- unit GT6 `Status`: `pre-construction`
- unit GT6 `Turbine/Engine Technology`: `gas turbine`
- unit GT6 `Capacity (MW)`: `40.0`
- unit GT6 `Captive industry use`: `power`
- unit GT6 `Captive industry type`: `LNG production / liquefaction`
- unit GT6 `Captive non-industry use`: `none`
- unit GT6 milestone `pre-construction`: February 2025 (https://dec.alaska.gov/air/air-permit/8-star-alaska-gtp-permit-extension)
- location now: none in GEM
- location proposed: 70.3199, -148.5573 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=70.31990,-148.55730&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=70.31990,-148.55730)
  - Location Data Source: https://www.google.com/maps?q=70.3199,-148.5573 (ok=True, contains_value=True)
  - Owners Data Source: https://dec.alaska.gov/air/air-permit/8-star-alaska-gtp-permit-extension (ok=True, contains_value=True)
  - links: https://dec.alaska.gov/air/air-permit/8-star-alaska-gtp-permit-extension (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: The Alaska LNG gas treatment plant at Prudhoe Bay is a proposed plant with its own power turbines. The February 10, 2025 application for construction permit AQ1524CPT02 lists six combustion turbine generators of 40,000 kW each, emission units 25 to 30, which is 240 MW. The 2020 permit AQ1524CPT01 authorized six simple cycle gas fired turbines for power. The state's page says construction never began under the 2020 permit, and the new application was in public notice from September 30, 2026. Compressor turbines at 42,000 kW and 26,000 kW are mechanical drives and are left out. The permit holder is 8 Star Alaska LLC, which the state's page names, and the application was signed in the name of the Alaska Gasline Development Corporation. The entity system holds Glenfarne Alaska LNG but not 8 Star Alaska LLC, so the owner is typed as the permit page names it. Only the six combustion turbine generators, emission units 25 to 30, are counted. The application's emission unit table is at https://dec.alaska.gov/media/b04bjm2o/aq1524cpt02-application-gpt-construction-cover-letter-application-aq1524cpt02-form.pdf.

### Alaska LNG Liquefaction Plant power station
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the Alaska LNG Liquefaction Plant power station with one combined cycle unit and leave capacity blank.
- `State/Province`: `` -> `Alaska`
- `Local area (taluk, county)`: `` -> `Kenai Peninsula`
- `City`: `` -> `Nikiski`
- `Other Name(s)`: `` -> `Alaska LNG Liquefaction Plant; 8 Star Alaska Liquefaction Plant`
- `Latitude`: `` -> `60.6655`
- `Longitude`: `` -> `-151.3593`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `8 Star Alaska LLC [100%]`
- unit CC1 `Fuel`: `fossil gas: natural gas`
- unit CC1 `Status`: `pre-construction`
- unit CC1 `Turbine/Engine Technology`: `combined cycle`
- unit CC1 `Captive industry use`: `power`
- unit CC1 `Captive industry type`: `LNG production / liquefaction`
- unit CC1 `Captive non-industry use`: `none`
- unit CC1 milestone `pre-construction`: July 2022 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17061869/3PsvAqHH29O7BmqLLzNd2Q2)
- location now: none in GEM
- location proposed: 60.6655, -151.3593 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=60.66550,-151.35930&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=60.66550,-151.35930)
  - Location Data Source: https://www.google.com/maps?q=60.6655,-151.3593 (ok=True, contains_value=True)
  - Owners Data Source: https://dec.alaska.gov/air/air-permit/8-star-alaska-gtp-permit-extension (ok=True, contains_value=True)
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17061869/3PsvAqHH29O7BmqLLzNd2Q2 (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: The Alaska LNG liquefaction plant at Nikiski has a state air construction permit AQ1539CPT01, effective July 7, 2022, with two extensions and a revision. Table 1 lists four combined cycle power generation combustion turbines, emission units 7 to 10, on fuel gas. Neither the permit nor its technical report gives their electric rating, only 384 million British thermal units of heat input each. The same plant's gas treatment turbines are rated 40,000 kW at a similar heat input, so the four turbines are probably near 160 MW, but that is an estimate and is not entered. The capacity cell is left blank. Six compressor turbines at 1,113 million British thermal units per hour are mechanical drives and are left out. The permit has not been used for construction. The owner is the permit holder 8 Star Alaska LLC. The four power turbines are listed as combined cycle units, and GEM records a combined cycle block as one unit, so they are entered as one unit, CC1. The six compressor turbines in Table 1, emission units 1 to 6, are named 'Simple Cycle Treated Gas Compressor Turbine' and drive the liquefaction trains, so they are left out. The permit text is at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17061869/3PsvAqHH29O7BmqLLzNd2Q2, Table 1 on page 5.

### Donlin Gold power plant
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the Donlin Gold power plant with the unit row below.
- `State/Province`: `` -> `Alaska`
- `Local area (taluk, county)`: `` -> `Bethel`
- `City`: `` -> `Crooked Creek`
- `Other Name(s)`: `` -> `Donlin Gold Project power plant`
- `Latitude`: `` -> `62.02`
- `Longitude`: `` -> `-158.19997`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `Donlin Gold [100%]`
- unit 1 `Fuel`: `fossil gas: natural gas, fossil liquids: diesel`
- unit 1 `Status`: `pre-construction`
- unit 1 `Turbine/Engine Technology`: `ICCC`
- unit 1 `Capacity (MW)`: `220.0`
- unit 1 `Captive industry use`: `power`
- unit 1 `Captive industry type`: `other metals & mining`
- unit 1 `Captive non-industry use`: `none`
- unit 1 milestone `pre-construction`: July 2023 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17102492/EtLj1c6BZ7L2X-jc0LBvkQ2)
- location now: none in GEM
- location proposed: 62.02, -158.19997 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=62.02000,-158.19997&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=62.02000,-158.19997)
  - Location Data Source: https://www.google.com/maps?q=62.02,-158.19997 (ok=True, contains_value=True)
  - Owners Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17102492/EtLj1c6BZ7L2X-jc0LBvkQ2 (ok=True, contains_value=True)
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17102494/ZZVLDsbWbqYTmS2ziiJwCg2 (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: The Donlin gold mine in southwest Alaska has its own power plant in its state air construction permit AQ0934CPT02, effective July 1, 2023. The technical report says the plant is 12 Wartsila dual fuel engines at 17 MW each and a 15 MW steam turbine, 220 MW gross, burning natural gas with ultra low sulfur diesel as backup. In January 2026 Glenfarne and Donlin Gold signed a non binding letter of intent for gas supply and a power plant, and the federal permitting dashboard lists a 227 MW gas fired plant. The mine decision is expected in 2027. The mine is not built. The plant is captive to the mine. The owner is Donlin Gold, the permittee, which is an existing entity.

### Lemon Creek power station
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the Lemon Creek power station with the 11 unit rows below. The owner is the operating utility named in the permit.
- `State/Province`: `` -> `Alaska`
- `Local area (taluk, county)`: `` -> `Juneau`
- `City`: `` -> `Juneau`
- `Other Name(s)`: `` -> `Lemon Creek Standby Generation Station`
- `Latitude`: `` -> `58.35361`
- `Longitude`: `` -> `-134.49556`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `Alaska Electric Light & Power [100%]`
- unit 1 `Fuel`: `fossil liquids: diesel`
- unit 1 `Status`: `operating`
- unit 1 `Turbine/Engine Technology`: `internal combustion`
- unit 1 `Capacity (MW)`: `2.6`
- unit 1 `Start year`: `1969`
- unit 1 milestone `operating`: 1969 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- unit 2 `Fuel`: `fossil liquids: diesel`
- unit 2 `Status`: `operating`
- unit 2 `Turbine/Engine Technology`: `internal combustion`
- unit 2 `Capacity (MW)`: `2.6`
- unit 2 `Start year`: `1969`
- unit 2 milestone `operating`: 1969 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- unit 3 `Fuel`: `fossil liquids: diesel`
- unit 3 `Status`: `operating`
- unit 3 `Turbine/Engine Technology`: `internal combustion`
- unit 3 `Capacity (MW)`: `2.6`
- unit 3 `Start year`: `1974`
- unit 3 milestone `operating`: 1974 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- unit 5 `Fuel`: `fossil liquids: diesel`
- unit 5 `Status`: `operating`
- unit 5 `Turbine/Engine Technology`: `gas turbine`
- unit 5 `Capacity (MW)`: `17.9`
- unit 5 `Start year`: `1981`
- unit 5 milestone `operating`: 1981 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- unit 6 `Fuel`: `fossil liquids: diesel`
- unit 6 `Status`: `operating`
- unit 6 `Turbine/Engine Technology`: `gas turbine`
- unit 6 `Capacity (MW)`: `17.9`
- unit 6 `Start year`: `1981`
- unit 6 milestone `operating`: 1981 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- unit 7 `Fuel`: `fossil liquids: diesel`
- unit 7 `Status`: `operating`
- unit 7 `Turbine/Engine Technology`: `internal combustion`
- unit 7 `Capacity (MW)`: `2.6`
- unit 7 `Start year`: `1983`
- unit 7 milestone `operating`: 1983 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- unit 8 `Fuel`: `fossil liquids: diesel`
- unit 8 `Status`: `operating`
- unit 8 `Turbine/Engine Technology`: `internal combustion`
- unit 8 `Capacity (MW)`: `2.6`
- unit 8 `Start year`: `1985`
- unit 8 milestone `operating`: 1985 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- unit 9 `Fuel`: `fossil liquids: diesel`
- unit 9 `Status`: `operating`
- unit 9 `Turbine/Engine Technology`: `internal combustion`
- unit 9 `Capacity (MW)`: `2.6`
- unit 9 `Start year`: `1985`
- unit 9 milestone `operating`: 1985 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- unit 10 `Fuel`: `fossil liquids: diesel`
- unit 10 `Status`: `operating`
- unit 10 `Turbine/Engine Technology`: `internal combustion`
- unit 10 `Capacity (MW)`: `2.6`
- unit 10 `Start year`: `1984`
- unit 10 milestone `operating`: 1984 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- unit 11 `Fuel`: `fossil liquids: diesel`
- unit 11 `Status`: `operating`
- unit 11 `Turbine/Engine Technology`: `internal combustion`
- unit 11 `Capacity (MW)`: `2.6`
- unit 11 `Start year`: `1984`
- unit 11 milestone `operating`: 1984 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- unit 12 `Fuel`: `fossil liquids: diesel`
- unit 12 `Status`: `operating`
- unit 12 `Turbine/Engine Technology`: `internal combustion`
- unit 12 `Capacity (MW)`: `2.6`
- unit 12 `Start year`: `1984`
- unit 12 milestone `operating`: 1984 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2)
- location now: none in GEM
- location proposed: 58.35361, -134.49556 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=58.35361,-134.49556&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=58.35361,-134.49556)
  - Location Data Source: https://www.google.com/maps?q=58.35361,-134.49556 (ok=True, contains_value=True)
  - Owners Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2 (ok=True, contains_value=True)
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17218613/nO0vrh8RCnpqyiPYXpg4Qw2 (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: Alaska Electric Light and Power runs three standby plants in Juneau. Lemon Creek is the only one that reaches 50 MW. The state air operating permit AQ0209TVP06, effective November 13, 2025, lists in its section 2 table two gas turbines on diesel at 17,900 kW each, which are emission units 5 and 6, and nine diesel generators at 2,600 kW each, units 1, 2, 3 and 7 to 12. That sums to 59.2 MW. The federal generator list of October 2026, plant 64, Operating sheet, shows 11 units that add up to 61.7 MW, with units 5 and 6 at 18.6 MW. Both are above the threshold, so the station is added. The permit unit ratings are used for each unit. The federal list gives 1980 and 1983 as the start years of units 5 and 6 where the permit says 1981 for both. The owner is typed as a new entity, Alaska Electric Light & Power, as the permit names it. The entity team may want to link it to its parent Avista, which the entity system already holds.

### Prudhoe Bay Central Power Station
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the Prudhoe Bay Central Power Station with the seven unit rows below.
- `State/Province`: `` -> `Alaska`
- `Local area (taluk, county)`: `` -> `North Slope`
- `City`: `` -> `Prudhoe Bay`
- `Other Name(s)`: `` -> `PBU Central Power Station; BPXA Central Power Station`
- `Latitude`: `` -> `70.27611`
- `Longitude`: `` -> `-148.66194`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `Hilcorp Alaska [100%]`
- unit 1 `Fuel`: `fossil gas: natural gas`
- unit 1 `Status`: `operating`
- unit 1 `Turbine/Engine Technology`: `gas turbine`
- unit 1 `Capacity (MW)`: `18.5`
- unit 1 `Start year`: `1980`
- unit 1 `Captive industry use`: `power`
- unit 1 `Captive industry type`: `oil & refining`
- unit 1 `Captive non-industry use`: `none`
- unit 1 milestone `operating`: February 1980 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16751927/WTOVkMrgOY9JiMtCTfn5Lg2)
- unit 2 `Fuel`: `fossil gas: natural gas`
- unit 2 `Status`: `operating`
- unit 2 `Turbine/Engine Technology`: `gas turbine`
- unit 2 `Capacity (MW)`: `18.5`
- unit 2 `Start year`: `1980`
- unit 2 `Captive industry use`: `power`
- unit 2 `Captive industry type`: `oil & refining`
- unit 2 `Captive non-industry use`: `none`
- unit 2 milestone `operating`: February 1980 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16751927/WTOVkMrgOY9JiMtCTfn5Lg2)
- unit 3 `Fuel`: `fossil gas: natural gas`
- unit 3 `Status`: `operating`
- unit 3 `Turbine/Engine Technology`: `gas turbine`
- unit 3 `Capacity (MW)`: `25.0`
- unit 3 `Start year`: `1976`
- unit 3 `Captive industry use`: `power`
- unit 3 `Captive industry type`: `oil & refining`
- unit 3 `Captive non-industry use`: `none`
- unit 3 milestone `operating`: August 1976 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16751927/WTOVkMrgOY9JiMtCTfn5Lg2)
- unit 4 `Fuel`: `fossil gas: natural gas`
- unit 4 `Status`: `operating`
- unit 4 `Turbine/Engine Technology`: `gas turbine`
- unit 4 `Capacity (MW)`: `25.0`
- unit 4 `Start year`: `1976`
- unit 4 `Captive industry use`: `power`
- unit 4 `Captive industry type`: `oil & refining`
- unit 4 `Captive non-industry use`: `none`
- unit 4 milestone `operating`: August 1976 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16751927/WTOVkMrgOY9JiMtCTfn5Lg2)
- unit 5 `Fuel`: `fossil gas: natural gas`
- unit 5 `Status`: `operating`
- unit 5 `Turbine/Engine Technology`: `gas turbine`
- unit 5 `Capacity (MW)`: `25.0`
- unit 5 `Start year`: `1977`
- unit 5 `Captive industry use`: `power`
- unit 5 `Captive industry type`: `oil & refining`
- unit 5 `Captive non-industry use`: `none`
- unit 5 milestone `operating`: April 1977 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16751927/WTOVkMrgOY9JiMtCTfn5Lg2)
- unit 6 `Fuel`: `fossil gas: natural gas`
- unit 6 `Status`: `operating`
- unit 6 `Turbine/Engine Technology`: `gas turbine`
- unit 6 `Capacity (MW)`: `25.0`
- unit 6 `Start year`: `1977`
- unit 6 `Captive industry use`: `power`
- unit 6 `Captive industry type`: `oil & refining`
- unit 6 `Captive non-industry use`: `none`
- unit 6 milestone `operating`: April 1977 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16751927/WTOVkMrgOY9JiMtCTfn5Lg2)
- unit 7 `Fuel`: `fossil gas: natural gas`
- unit 7 `Status`: `operating`
- unit 7 `Turbine/Engine Technology`: `gas turbine`
- unit 7 `Capacity (MW)`: `25.0`
- unit 7 `Start year`: `1977`
- unit 7 `Captive industry use`: `power`
- unit 7 `Captive industry type`: `oil & refining`
- unit 7 `Captive non-industry use`: `none`
- unit 7 milestone `operating`: 1977 (https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16751927/WTOVkMrgOY9JiMtCTfn5Lg2)
- location now: none in GEM
- location proposed: 70.27611, -148.66194 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=70.27611,-148.66194&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=70.27611,-148.66194)
  - Location Data Source: https://www.google.com/maps?q=70.27611,-148.66194 (ok=True, contains_value=True)
  - Owners Data Source: https://www.bp.com/en_us/united-states/home/news/press-releases/bp-completes-sale-of-upstream-alaska-business.html (ok=True, contains_value=True)
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/16751927/WTOVkMrgOY9JiMtCTfn5Lg2 (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: The Central Power Station at Prudhoe Bay is the field's own electric plant. State air operating permit AQ0186TVP03, Table A, Group I, lists seven gas turbines. Units 1 and 2 are General Electric MS 5001R sets at 18.5 MW each. Units 3 to 7 are General Electric MS 5001P sets at 25 MW each. That sums to 162 MW of electric capacity. The permit was issued to BP Exploration Alaska. A BP press release of July 1, 2020 says Hilcorp took over the Prudhoe Bay field, and the state's list of permit applications in progress shows a Title V renewal application AQ0186TVP04A in Hilcorp Alaska's name for the same source, so the owner is Hilcorp Alaska. The renewal is waiting on response to comments. The plant is captive to the oil field. The federal generator list does not carry it. Fuel is natural gas as the permit gives heat input on gas only. The permit table gives heat input on gas only and names no liquid fuel for these turbines.

### Willow Central Facility power station
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the Willow Central Facility power station with the four unit rows below.
- `State/Province`: `` -> `Alaska`
- `Local area (taluk, county)`: `` -> `North Slope`
- `City`: `` -> `Nuiqsut`
- `Other Name(s)`: `` -> `ConocoPhillips Willow Central Facility; Willow CPF`
- `Latitude`: `` -> `70.12702`
- `Longitude`: `` -> `-152.04073`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `ConocoPhillips [100%]`
- unit GT1 `Fuel`: `fossil gas: natural gas`
- unit GT1 `Status`: `construction`
- unit GT1 `Turbine/Engine Technology`: `gas turbine`
- unit GT1 `Capacity (MW)`: `15.7`
- unit GT1 `Captive industry use`: `power`
- unit GT1 `Captive industry type`: `oil & refining`
- unit GT1 `Captive non-industry use`: `none`
- unit GT1 milestone `construction`: December 2023 (https://static.conocophillips.com/files/resources/25copa131_willow_fs_update.pdf)
- unit GT2 `Fuel`: `fossil gas: natural gas`
- unit GT2 `Status`: `construction`
- unit GT2 `Turbine/Engine Technology`: `gas turbine`
- unit GT2 `Capacity (MW)`: `15.7`
- unit GT2 `Captive industry use`: `power`
- unit GT2 `Captive industry type`: `oil & refining`
- unit GT2 `Captive non-industry use`: `none`
- unit GT2 milestone `construction`: December 2023 (https://static.conocophillips.com/files/resources/25copa131_willow_fs_update.pdf)
- unit GT3 `Fuel`: `fossil gas: natural gas`
- unit GT3 `Status`: `construction`
- unit GT3 `Turbine/Engine Technology`: `gas turbine`
- unit GT3 `Capacity (MW)`: `15.7`
- unit GT3 `Captive industry use`: `power`
- unit GT3 `Captive industry type`: `oil & refining`
- unit GT3 `Captive non-industry use`: `none`
- unit GT3 milestone `construction`: December 2023 (https://static.conocophillips.com/files/resources/25copa131_willow_fs_update.pdf)
- unit GT4 `Fuel`: `fossil gas: natural gas`
- unit GT4 `Status`: `construction`
- unit GT4 `Turbine/Engine Technology`: `gas turbine`
- unit GT4 `Capacity (MW)`: `15.7`
- unit GT4 `Captive industry use`: `power`
- unit GT4 `Captive industry type`: `oil & refining`
- unit GT4 `Captive non-industry use`: `none`
- unit GT4 milestone `construction`: December 2023 (https://static.conocophillips.com/files/resources/25copa131_willow_fs_update.pdf)
- location now: none in GEM
- location proposed: 70.12702, -152.04073 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=70.12702,-152.04073&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=70.12702,-152.04073)
  - Location Data Source: https://www.google.com/maps?q=70.12702,-152.04073 (ok=True, contains_value=True)
  - Owners Data Source: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17258261/iBbPtS3D3S0xdNaP_ZKCvg2 (ok=True, contains_value=True)
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17258261/iBbPtS3D3S0xdNaP_ZKCvg2 (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: The Willow oil project on the North Slope is under construction. The state minor permit AQ1859MSS01 Revision 1, final December 9, 2026, Table 1, lists four Solar Titan 130 power generator turbines, emission units 003 to 006, each rated 15.7 MWe on fuel gas. That is 62.8 MW. Two more Titan 130 turbines, units 001 and 002, are gas compressor drives at 22,518 brake horsepower and are left out. The permit also lists temporary liquid fuel generation of 13,104 brake horsepower in total, which is not counted. A ConocoPhillips Willow fact sheet says the final investment decision and the first major construction season began in December 2023 and gives first oil as early 2029. The turbine installation dates are listed as to be determined. A separate permit for the Willow Operations Center lists one 15.78 MWe turbine, two 2,250 kWe backup generators and temporary generators of 13,500 kWe, about 34 MW at most, which is below the threshold. The owner is ConocoPhillips, the permittee, and the entity system holds it as ConocoPhillips.

### G100001103185 / Bernice Lake power station / 2
*question about existing data*
- about: scope
- question: Should the Kenai LNG sheet's Frame 5 turbines be linked to the Bernice Lake units?
- finding: The captive LNG sheet says historic Frame 5 turbines at Kenai LNG are mechanical drive and mothballed, and the plant is excluded. The Bernice Lake units are GE Frame 5 generators on the grid, 1.6 km away.
- recommendation: Leave the captive fields blank. The sheet cites only GEM pages, so no usable source ties Bernice Lake to the LNG terminal.
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2 (ok=None, contains_value=None)
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224675/WNTYgNFRh4QJhXtzd_4ZmA2 (ok=None, contains_value=None)
- notes: The Bernice Lake permit at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17224678/bYUI-z0GdEqlqHzABP3euw2, page 2, Table 1, lists the three turbines as 'Generating Unit No. 2', 'No. 3' and 'No. 4', and the statement of basis calls the site a power generation plant with Electric Services classification 4911. Nothing there mentions LNG.

### Clear Space Force Station AI data center
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: The Air Force and Space Force asked for proposals in April 2026 for artificial intelligence data centers at Eielson, Elmendorf-Richardson and Clear Space Force Station, with the proposer supplying its
- check again by: 2027-01
  - links: https://www.denaliborough.org/vertical/sites/%7B63112C6F-13FC-4147-831D-8F3F0E33EC53%7D/uploads/August_12._2026_Assembly_Meeting_Minutes.pdf (ok=True, contains_value=True)
- notes: The Air Force and Space Force asked for proposals in April 2026 for artificial intelligence data centers at Eielson, Elmendorf-Richardson and Clear Space Force Station, with the proposer supplying its own power. The Denali Borough minutes of May 13, June 10 and August 12, 2026 say proposals were due May 29, then June 29, and that an award was expected in July. No winner, developer, generator type or megawatt figure is named in these minutes, in the Fairbanks North Star Borough economic development commission notes of April 28, 2026, or in the state air permit notices read by this task. So there is no gas or oil generating unit to add yet. Check again in January 2027 for an award, then search the state air permit list for the developer. The main agent holds the Department of Environmental Conservation permit search for Clear, Eielson and Joint Base Elmendorf-Richardson.

### Nanushuk Processing Facility power station
*watch item, new to the tracker; checklist rows 51 (Newly announced projects checked)*
- what to watch: The Pikka oil field's Nanushuk Processing Facility on the North Slope has its own power turbines.
- check again by: 2027-06
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17083829/5kYGvt4L9oZAjHFGeyGYGg2 (ok=True, contains_value=True)
  - links: https://www.ogj.com/exploration-development/news/55378414/santos-produces-first-oil-at-pikka-on-alaskas-north-slope (ok=True, contains_value=True)
- notes: The Pikka oil field's Nanushuk Processing Facility on the North Slope has its own power turbines. The state minor permit AQ1683MSS01, effective January 24, 2023, at https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17083829/5kYGvt4L9oZAjHFGeyGYGg2, lists in Table 1 three Solar Titan 130 generator turbines on fuel gas at 159.2 million British thermal units per hour each. It gives no electric rating. The Willow permit rates the same turbine model at 15.7 MW, which would make about 47 MW for three, below the 50 MW threshold. That is an estimate and is not entered. Pikka reached first oil in May 2026, per an Oil and Gas Journal story at https://www.ogj.com/exploration-development/news/55378414/santos-produces-first-oil-at-pikka-on-alaskas-north-slope. Santos said in 2023 that one set of turbines will power all facilities and drill rigs, with no figure. Recheck in June 2027 for a permit revision or a Santos statement of the power plant megawatts. If it reaches 50 MW, add it as an operating plant with three units. Local records: the North Slope Borough agendas and minutes were opened and name no generator size. Its meeting packets are not posted online, and no city covers the site.

### North Pole power station
*watch item, new to the tracker; checklist rows 51 (Newly announced projects checked)*
- what to watch: Golden Valley's board voted 4 to 3 on August 25, 2026 to move ahead on a possible purchase of a used 60 megawatt LM6000 turbine for about 80 million dollars.
- check again by: 2027-03
  - links: https://fm.kuac.org/2026-08-27/gvea-board-oks-continued-study-on-80-million-generator-purchase (ok=True, contains_value=True)
  - links: https://www.dermotcole.com/reportingfromalaska/2026/9/8/gvea-pegs-new-turbine-at-80-million-but-analyst-says-full-cost-more-likley-150-million-to-300-million (ok=True, contains_value=True)
  - links: https://www.alaskasnewssource.com/2026/04/07/fairbanks-utility-plans-system-upgrade-its-capacity-limits-are-tested/ (ok=True, contains_value=True)
- notes: Golden Valley's board voted 4 to 3 on August 25, 2026 to move ahead on a possible purchase of a used 60 megawatt LM6000 turbine for about 80 million dollars. KUAC says it would sit next to the older LM6000 at the North Pole Expansion plant and burn naphtha. Golden Valley says no purchase was requested and any contract would return to the board. Two used units are being inspected. The board has not approved a purchase, no air permit application was found in the permit harvest, and the Railbelt plan may study it. Fuel is naphtha, a liquid petroleum fuel, so its fuel would be fossil liquids if it is ever added. Recheck in March 2027 for a purchase vote, a Department of Environmental Conservation application or a Regulatory Commission filing. The statewide search also opened every Regulatory Commission of Alaska docket since 2024 that touches generation. The only Golden Valley docket, U-24-021, is a service area change. No air permit application names a new turbine at North Pole. Golden Valley files no resource plan, so this is a board study and not a plan resource. Local records opened: the Fairbanks North Star Borough and City of North Pole agendas and minutes for 2026, which name no turbine purchase.

## Checklist group Other

### G100000401988 / Nikiski cogenerationeration power station / CC1
*change to an existing unit*
**Action:** Set Plant name of unit CC1 (G100000401988) to Nikiski cogeneration power station. It now says Nikiski cogenerationeration power station. The link below is the evidence for the name. A name has no Data Source box, so there is no link to add.
- `Plant name`: `Nikiski cogenerationeration power station` -> `Nikiski cogeneration power station`
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Name fix: - GEM's plant name reads 'Nikiski cogenerationeration power station', with the word cogeneration typed twice over. Change it to 'Nikiski cogeneration power station'. - The federal table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 55966, names the plant Nikiski Combined Cycle in Nikiski.

### Nikiski cogeneration power station
*question about existing data*
- about: other
- question: Does the Homer Electric Nikiski Repower Project change the Nikiski plant's turbine unit in the database?
- finding: Homer News reported on October 30, 2025 that Homer Electric's board approved the Nikiski Repower Project to replace a large frame combustion turbine with a more efficient unit in summer 2028. The federal October 2026 table gives a planned repower of unit GT1 in August 2028. No megawatt figure for the new turbine was found.
- recommendation: Leave unit CC1 unchanged for now and add a note to the plant's Notes box about the planned 2028 replacement. Recheck when a Department of Environmental Conservation construction application or a Regulatory Commission filing gives the new turbine's size.
  - links: https://www.homernews.com/2025/10/30/homer-electric-association-talks-strategy-energy-diversification/ (ok=True, contains_value=True)
  - links: https://adn.com/business-economy/energy/2024/08/18/homer-electric-deal-sets-stage-for-a-dramatic-jump-in-solar-power-production-in-alaska (ok=True, contains_value=True)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: The Anchorage Daily News story of August 18, 2024 says the same project could run as early as late 2027 and says only that a gas generation unit would be replaced, without naming the plant. The Homer News story names the Nikiski Repower Project. The plan brief mentions a Bernice Lake replacement turbine, and no document read ties the replacement to Bernice Lake. Warda Ajaz did not edit Nikiski in December 2026, so no baseline value is in conflict. The federal table is at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 55966, generator GT1, columns Planned Repower Month 8 and Year 2028. The Bernice Lake plant file asked whether the replacement turbine belongs there. Homer News ties it to Nikiski, so that question is closed.

### Southcentral power project
*question about existing data*
- about: other
- question: Should the Southcentral Power Project record cite the International Station state air operating permit AQ0164TVP04 as its permit?
- finding: The state's permit list has no source named Southcentral Power Project. The statement of basis for the International Station Power Plant permit AQ0164TVP04, issued January 27, 2022 to Chugach Electric, says the station includes the Southcentral Power Project. Table A lists three GE LM6000PF-25 turbines installed in 2013 with duct burners.
- recommendation: Add the International Station permit and its statement of basis to the Southcentral Power Project data sources and note that the plant's permit is filed under International Station. A renewal application AQ0164TVP05A, received July 27, 2026, is being drafted.
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17031464/AyLDEq0WuugJG6KFTAMGeg2 (ok=True, contains_value=True)
  - links: https://dec.alaska.gov/Applications/Air/airtoolsweb/Home/ViewAttachment/17031463/0SRj0yUO-dfm3jhWdjbTNg2 (ok=True, contains_value=True)
- notes: The statement of basis opens its description of the source with the sentence that the International Station Power Plant includes the Southcentral Power Project. The permit sits at 5601 Electron Drive. The older International Station units 1 to 3, GE Frame 5 turbines and a Westinghouse turbine started 1965 to 1969, are shown retired in the federal generator list of October 2026 in 2015, 2020 and 2023 at 16.3, 15 and 15 MW. Together they are 46.3 MW, which is below the threshold, so no separate International Station plant is added. The plant file's own search of the permit list by name found nothing, which this answers: the plant's units are filed under International Station.

## Checklist group 9. Close-out

Not record-level: the sheet and doc updates, research status, and the two database checks. These boxes are ticked by hand after the edits are applied: validation_report.py --closeout must print CLOSE-OUT CLEAN (row 54) and no_tracker.py lists the units with no tracker (row 56).
