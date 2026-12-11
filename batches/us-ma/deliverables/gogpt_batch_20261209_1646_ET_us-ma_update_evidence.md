# Evidence — gogpt batch 20261209_1646_ET (us-ma, update)

Each section below is one group of the GOGPT QC/Country checklist. The records in it are the evidence for ticking that group's boxes; the row numbers are the checklist tab's own.

## Utility resource plans (checklist row 37)

The US IRPs tab has no row for this state, so no plan was read. The IRP box stays as it is on every unit.


## Checklist group 1. Validation report

Edits and questions that fix an error from the GEM validation report.

### G100001053970 / Exelon Medway LLC  power  station / GT 1
*change to an existing unit; checklist rows 7 (Validation report errors fixed)*
**Action:** Change Plant name of all 3 units from 'Exelon Medway LLC  power  station' (two double spaces) to 'Exelon Medway LLC power station', with one space between each word. This clears the validation report item that the project name should not contain double spaces. A name has no Data Source box, so there is no link to add.
- `Plant name`: `Exelon Medway LLC  power  station` -> `Exelon Medway LLC power station`
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The validation report flags two double spaces in the plant name. The federal monthly generator file for October 2026, sheet Operating, plant 1592, gives the plant name as Exelon Medway LLC (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx). Only the spacing changes; the wording stays as GEM has it.

### G100000402102 / Salem Harbor Station / 1
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 25 (Location data for every entry), 42 (Exact location for approximate operating units (optional))*
**Action:** Leave the point of all 2 units of Salem Harbor Station as it is. Add the link below to the Location Data Source box on each unit. Keep the links already there.
- `Latitude`: `42.5262640` -> `42.5262640`
- `Longitude`: `-70.8765890` -> `-70.8765890`
- `Location accuracy`: `exact` -> `exact`
- location now: 42.5262640, -70.8765890 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=42.52626,-70.87659&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=42.52626,-70.87659)
- location proposed: 42.5262640, -70.8765890 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=42.52626,-70.87659&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=42.52626,-70.87659)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=42.52626,-70.87659 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: No document states GEM's point, so the source is a Google Maps pin for 42.52626, -70.87659. A satellite picture of this point (Esri World Imagery, about 680 meters across) shows it on the plant's own switchyard, about 100 meters northeast of the turbine hall and the air cooled condenser of the new gas plant at 24 Fort Avenue, inside the station fence. The federal monthly generator file for October 2026 gives 42.525486, -70.87824 for plant 60903, about 150 meters southwest, on the turbine hall. Both points are on the station site, so the point stays as it is.

## Checklist group 2. Blanks and unknowns

Empty or unknown cells that the research filled, and the ones it could not.

### G100000410147 / Canal power station / 1
*change to an existing unit*
**Action:** Set Capacity (MW) of unit 1 (G100000410147) to 585.0. It now says 532.0. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `532.0` -> `585.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The federal monthly generator file for October 2026, sheet Operating, plant 1599 Canal, generator 1, gives a nameplate of 585.0 MW for the 1968 steam unit. GEM has 532.0 MW, sourced to a mining news page about a sale. The Canal air permit at https://www.mass.gov/doc/sandwich-nrg-canal-llc-canal-station/download says about 560 MW, a net rating rather than nameplate. Nameplate is the tracker's measure, so the capacity becomes 585 MW.

### G100001053970 / Exelon Medway LLC  power  station / GT 1
*change to an existing unit; checklist rows 8 (No blanks for fuel, status, technology, country, coordinates, accuracy, owner), 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of all 3 units of Exelon Medway LLC  power  station to Constellation West Medway, LLC [100%]. The box is empty now. Add the link below to the Owners Data Source box on each unit. Keep the links already there.
- `Owner(s)`: `` -> `Constellation West Medway, LLC [100%]`
  - Owners Data Source: https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Owner. - The Massachusetts Department of Environmental Protection operating permit (https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download), first page, is issued to 'Constellation West Medway, LLC and West Medway II, LLC'. Section A says the permittee was 'formerly known as Exelon West Medway LLC' and that the six original turbines, EUs 1 through 6, have operated since 1970. - The EIA-860M October 2026 table (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx), plant 1592, names the entity 'Constellation Power, Inc'. That is a different company name from the permittee. - No sale transaction was found. The permit names the company that holds and runs the plant, so I record it as the owner. The 2024 federal owner schedule has no row for plant 1592, which means the operating utility reports no other owner; the permit holder is the project company, the same pattern GEM uses for West Medway II LLC next door.

### G100001053970 / Exelon Medway LLC  power  station / GT 1
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched)*
**Action:** Set Operator(s) of all 3 units of Exelon Medway LLC  power  station to Constellation Power Inc. The box is empty now. Add the 2 links below to the Operators Data Source box on each unit. Keep the links already there.
- `Operator(s)`: `` -> `Constellation Power Inc`
  - Operators Data Source: https://www.eia.gov/electricity/data/eia860/xls/eia8602024.zip (ok=True, contains_value=True)
  - Operators Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The federal EIA-860 plant file for 2024 (https://www.eia.gov/electricity/data/eia860/xls/eia8602024.zip, plant schedule (file 2, Plant, 2024), plant code 1592) names the operating utility as Constellation Power, Inc. The October 2026 monthly file gives the same entity name for generators GT1, GT2 and GT3. Constellation Power is an existing entity in the GEM entity system.

### G100000409488 / MMWEC Simple Cycle Gas Turbine power station / GT1
*change to an existing unit*
**Action:** Leave Capacity (MW) of unit GT1 (G100000409488) as 65.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `65.0` -> `65.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Capacity: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet. The rows read: Plant 63559 MMWEC Simple Cycle Gas Turbine, generator GT1, status OP, nameplate 65.0 MW, Natural Gas Fired Combustion Turbine, operating July 2024, Electric Utility, owner entity Massachusetts Mun Wholes Electric Co, no planned retirement. The summed nameplate rounds to 65.0 MW, the value GEM already holds.

### G100000401606 / Masspower power station / G321
*change to an existing unit*
**Action:** Leave Capacity (MW) of unit G321 (G100000401606) as 261.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `261.0` -> `261.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Capacity: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet. The rows read: Plant 10726 Masspower, generators GEN1, GEN2 and GEN3, status OP, nameplate 90.0, 90.0 and 80.9 MW (total 260.9), combined cycle, operating July 1993, sector IPP Non-CHP, no planned retirement. The summed nameplate rounds to 261.0 MW, the value GEM already holds.

### G100000401769 / Milford power station / ST-1
*change to an existing unit*
**Action:** Leave Capacity (MW) of unit ST-1 (G100000401769) as 249.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `249.0` -> `249.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Capacity: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet. The rows read: Plant 54805 Milford Power LP, generator GT-1 128.9 MW and ST-1 120.4 MW (total 249.3), status OP, combined cycle, operating March 1993, sector IPP Non-CHP, no planned retirement. The summed nameplate rounds to 249.0 MW, the value GEM already holds.

### G100000401793 / Millennium power station / CC01
*change to an existing unit*
**Action:** Leave Capacity (MW) of unit CC01 (G100000401793) as 428.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `428.0` -> `428.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Capacity: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet. The rows read: Plant 55079 Millennium Power, generators CT01 295.2 MW and ST01 132.3 MW (total 427.5), status OP, combined cycle, operating April 2001, sector IPP Non-CHP, no planned retirement. The summed nameplate rounds to 428.0 MW, the value GEM already holds.

### G100000401697 / Pittsfield Generating power station / CC1
*change to an existing unit*
**Action:** Leave Capacity (MW) of unit CC1 (G100000401697) as 176.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `176.0` -> `176.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Capacity: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet. The rows read: Plant 50002 Pittsfield Generating LP, generators GEN1 to GEN3 at 40.7 MW and GEN4 at 53.4 MW (total 175.5), status OP, combined cycle, operating July 1990, sector IPP CHP, no planned retirement. The summed nameplate rounds to 176.0 MW, the value GEM already holds.

### G100000402102 / Salem Harbor Station / 1
*change to an existing unit*
**Action:** Leave Capacity (MW) of unit 1 (G100000402102) as 399.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `399.0` -> `399.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Same table. Generators 1 and 3 are one combined cycle block of one combustion turbine at 240.7 MW and one steam turbine at 158.4 MW, 399.1 MW together. GEM's 399 MW is right. The 633.9 MW in the brief does not match any sum I can build from the table rows.

### G100001053980 / Waters River power station / 1
*change to an existing unit; checklist rows 8 (No blanks for fuel, status, technology, country, coordinates, accuracy, owner), 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 1 (G100001053980) to City of Peabody [100%]. The box is empty now. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `` -> `City of Peabody [100%]`
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download (ok=True, contains_value=False)
- confidence: high (independent: False)
- notes: Owner: - EIA October 2026 table, Operating sheet, plant 1678, the entity name column reads 'City of Peabody - (MA)'. - The MassDEP operating permit at https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download is issued to 'Peabody Municipal Light Plant', for 'Waters River Station'. That is the city's own municipal light department. - Neither document says 'owner' in words, so I record the city. The entity City of Peabody already exists in the entity system.

### G100001053980 / Waters River power station / 1
*change to an existing unit; checklist rows 25 (Location data for every entry), 26 (City and state or province filled), 42 (Exact location for approximate operating units (optional))*
**Action:** Set Latitude of unit 1 (G100001053980) to 42.54295, Longitude to -70.92831 and Location accuracy to exact. They now say 42.5429500, -70.9283100 and exact, about 0 m away. Add the 2 links below to the Location Data Source box. Keep the links already there. Also set City to Peabody.
- `Latitude`: `42.5429500` -> `42.54295`
- `Longitude`: `-70.9283100` -> `-70.92831`
- `Location accuracy`: `exact` -> `exact`
- `City`: `` -> `Peabody`
- location now: 42.5429500, -70.9283100 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=42.54295,-70.92831&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=42.54295,-70.92831)
- location proposed: 42.54295, -70.92831 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=42.54295,-70.92831&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=42.54295,-70.92831)
- moved: 0 m
  - Location Data Source: https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=42.54295,-70.92831 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: City: - The permit at https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download gives the facility location on page 1 as 'Waters River Station, 58 Rear Pulaski Street, Peabody, MA 01960'. Operating per EIA October 2026. Capacity 43.6 MW and the 1990 start year match the table.

### G100000403260 / Canal power station / 3
*question about existing data*
- about: Capacity (MW)
- question: Is ISO New England request C2026-L-045 an uprate of Canal unit 3 from 330 MW to 350 MW?
- finding: The public interconnection queue file lists C2026-L-045 as a gas turbine in Barnstable County at the Eversource 345 kV Canal Substation, 350 MW summer and 370 MW winter, an increase of 17 MW with no change in capacity rights, in service October 1, 2028, in the customer engagement window since November 12, 2026. The federal monthly generator file also lists a cancelled or postponed 330 MW unit UN2R at Canal.
- recommendation: Do not add a unit and keep Canal 3 at 330 MW; add a Notes line on Canal 3 that queue request C2026-L-045 of November 2026 asks for 350 MW summer and 370 MW winter at the Canal Substation, in service October 2028.
  - links: https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx (ok=True, contains_value=True)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- notes: Queue file sheet Public Queue, row with queue position C2026-L-045, columns Generating Facility Type GT, Fuel Type NG, Requested Net Summer 350, Net Change Summer 17, In Service Date 2028-10-01. The federal file, sheet Canceled or Postponed, shows Canal generator UN2R, natural gas combustion turbine, 330 MW. Searched news and found no 2026 project at Canal beyond this entry. The request adds 17 MW of summer output with no change in capacity rights, which fits an uprate of the 2019 peaking turbine, Canal 3, rather than a new unit. No study, filing or press release gives the uprated nameplate, so the capacity is not changed. The federal file's cancelled or postponed unit UN2R is an older second peaker plan, not this request.

### G100000402677 / Dighton power plant / UNT1
*question about existing data*
- about: Capacity (MW)
- question: Keep 200 MW for Dighton, or use the permit's 180 MW?
- finding: The EIA-860M table lists nameplate 200.0 MW. The state air permit says the combustion turbine has a nominal capacity of 180 MW.
- recommendation: Leave the capacity at 200 MW, which is the nameplate figure the EIA table gives.
  - links: https://www.mass.gov/doc/dighton-dighton-power-llc/download (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: The EIA-860M table is at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 55026, generator UNT1, nameplate 200.0 MW. The permit is at https://www.mass.gov/doc/dighton-dighton-power-llc/download, section A, which says 'a nominal capacity of 180 MW'. The permit figure is the turbine rating, the EIA figure includes the steam part of the combined cycle.

### G100001053970 / Exelon Medway LLC  power  station / GT 1
*question about existing data; checklist rows 25 (Location data for every entry), 26 (City and state or province filled)*
- about: location
- question: Should the blank City box at Exelon Medway be filled with Medway?
- finding: The state operating permit for Exelon West Medway LLC gives the address as 9 Summer Street, West Medway, MA 02053, on page 1. West Medway is a village inside the town of Medway. The point GEM holds is the same as the one found, so only the City box is blank.
- recommendation: Fill City with Medway on all three units and leave the point and its accuracy as they are.
  - Location Data Source: https://www.mass.gov/doc/medway-exelon-west-medway-llc/download (ok=None, contains_value=None)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=42.14003,-71.44644 (ok=None, contains_value=None)
- notes: The research places the plant at 42.14003, -71.44644, about 0 m from GEM's point. City. - The older operating permit for Exelon West Medway LLC (https://www.mass.gov/doc/medway-exelon-west-medway-llc/download), page 1, gives the address as West Medway, MA 02053. Its text on equipment places Exelon West Medway, LLC at 9 Summer Street. - West Medway is a village inside the town of Medway, so the nearest city or town is Medway. Operating status re-checked. The state permit pairs its Rolls-Royce turbines in its equipment table, so no model is assigned to this single unit.

### G100001053970 / Exelon Medway LLC  power  station / GT 1
*question about existing data; checklist rows 11 (Every unit has a unit name)*
- about: identity
- question: Which EIA generator ids belong to GEM units GT 1, GT 2 and GT 3 at Medway?
- finding: The EIA-860M October 2026 table lists GT1 (1970), GT2 (1971) and GT3 (1970), all 45.0 MW, distillate fuel oil, at plant 1592. GEM has GT 1 (1970), GT 2 (1970) and GT 3 (1971) with EIA unit ids G1, G2 and G3.
- recommendation: Keep GT 1, GT 2 and GT 3 matched to federal generators GT1, GT2 and GT3, and swap the start years so GT 2 reads 1971 and GT 3 reads 1970.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Federal monthly generator file https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 1592: GT1 July 1970, GT2 March 1971, GT3 July 1970, all 45.0 MW, distillate fuel oil. GEM's Other IDs carry G1, G2 and G3, which the federal file no longer uses. The three units are the same size and fuel, so only the start years separate them.

### G100000402355 / Potter Station 2 power station / WAT1
*question about existing data; checklist rows 11 (Every unit has a unit name)*
- about: identity
- question: Is Sierra Club's Thomas A. Watson unit 3 a project GEM should hold?
- finding: The Sierra Club list has a terminated 64 MW unit 3 at Thomas A. Watson Generating Station. The EIA table for October 2026 lists only WAT1 and WAT2 at plant 1660, at 58.0 MW each, and the Braintree air permit describes two Watson turbines.
- recommendation: Leave GEM as is. Only add a cancelled unit if a document dated 2020 or later names a third Watson turbine.
- notes: I found no filing or news that names a third Watson unit. The Sierra Club list is a lead only and is not cited. Permit read: https://www.mass.gov/doc/braintree-braintree-electric-light-department/download, section describing Watson Station.

### G100001053980 / Waters River power station / 1
*question about existing data; checklist rows 11 (Every unit has a unit name)*
- about: identity
- question: Should the Waters River unit now named 1 be renamed 2 to match the federal generator number?
- finding: The federal file calls the 43.6 MW turbine generator 2 and the retired 21.3 MW turbine generator 1. GEM names the 43.6 MW unit 1 and carries EIA: 2 as its unit ID. The retired turbine is proposed as a new unit named EU1, the permit's label, so the two names do not clash.
- recommendation: Rename unit 1 to 2, then rename the new unit EU1 to 1, so both follow the federal generator numbers.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Federal file https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheets Operating and Retired, plant 1678. Permit https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download, equipment table, EU1 and EU2.

## Checklist group 3. Status and timeline

Status changes, start and retirement years, planned retirements, Latest Activity.

### G100000409488 / MMWEC Simple Cycle Gas Turbine power station / GT1
*change to an existing unit*
**Action:** Leave Start year of unit GT1 (G100000409488) as 2024. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `2024` -> `2024`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Start year: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, columns Operating Month and Operating Year. They read July 2024 for this plant, which matches GEM.

### G100000409488 / MMWEC Simple Cycle Gas Turbine power station / GT1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Start year of unit GT1 (G100000409488) as it is. Add the 1 link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `2024` -> `2024`
  - Start Year Data Source: https://web.archive.org/web/20240613204732/https://www.project2015a.org/updates/ (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The value is unchanged. The source box already holds a link to a page that is gone from its old address (https://www.project2015a.org/updates/). The Internet Archive kept a saved copy of that page, which was read and states the value. The saved copy is added to the box next to the old link.

### G100000409488 / MMWEC Simple Cycle Gas Turbine power station / GT1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Capacity (MW) of unit GT1 (G100000409488) as it is. Add the 1 link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `65.0` -> `65.0`
  - Capacity Data Source: https://web.archive.org/web/20240613200405/https://www.project2015a.org/what-is-project-2015a/ (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The value is unchanged. The source box already holds a link to a page that is gone from its old address (https://www.project2015a.org/what-is-project-2015a/). The Internet Archive kept a saved copy of that page, which was read and states the value. The saved copy is added to the box next to the old link.

### G100000409488 / MMWEC Simple Cycle Gas Turbine power station / GT1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Status of unit GT1 (G100000409488) as it is. Add the 1 link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://web.archive.org/web/20220119055944/https://www.project2015a.org/wp-content/uploads/2021/07/Project-2015A-FAQ-7-8-1.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The value is unchanged. The source box already holds a link to a page that is gone from its old address (https://www.project2015a.org/wp-content/uploads/2021/07/Project-2015A-FAQ-7-8-1.pdf). The Internet Archive kept a saved copy of that page, which was read and states the value. The saved copy is added to the box next to the old link.

### G100000401606 / Masspower power station / G321
*change to an existing unit*
**Action:** Leave Start year of unit G321 (G100000401606) as 1993. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `1993` -> `1993`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Start year: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, columns Operating Month and Operating Year. They read July 1993 for this plant, which matches GEM.

### G100000401769 / Milford power station / ST-1
*change to an existing unit*
**Action:** Leave Start year of unit ST-1 (G100000401769) as 1993. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `1993` -> `1993`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Start year: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, columns Operating Month and Operating Year. They read March 1993 for this plant, which matches GEM.

### G100000401793 / Millennium power station / CC01
*change to an existing unit*
**Action:** Leave Start year of unit CC01 (G100000401793) as 2001. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `2001` -> `2001`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Start year: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, columns Operating Month and Operating Year. They read April 2001 for this plant, which matches GEM.

### G100000401697 / Pittsfield Generating power station / CC1
*change to an existing unit*
**Action:** Leave Start year of unit CC1 (G100000401697) as 1990. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `1990` -> `1990`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Start year: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, columns Operating Month and Operating Year. They read July 1990 for this plant, which matches GEM.

### G100000401630 / Potter Station 2 power station / POT2
*change to an existing unit*
**Action:** Leave Status of unit POT2 (G100000401630) as retired. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `retired` -> `retired`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Retired. Plant 1660, generators CC2 (76.0 MW) and CC3 (25.0 MW), unit code POT2, retirement January 2024. The retired status is confirmed by the October 2026 EIA table. No document states a backup power value for this unit.

### G100000414187 / Stony Brook power station / 3A
*change to an existing unit; checklist rows 24 (Presumed cancelled or shelved units have a Latest Activity date and source)*
**Action:** Set Latest Activity of unit 3A (G100000414187) to Year: 2012, Month: 1. The box is empty now. Add the link below to the Latest Activity Data Source box. Keep the links already there.
- `Latest Activity`: `` -> `Year: 2012, Month: 1`
  - Latest Activity Data Source: https://archives.lib.state.ma.us/server/api/core/bitstreams/27f611d0-c2a0-4b7c-adf7-df9c103e1ac1/content (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The newest dated report on Stony Brook Unit 3 is MMWEC's own newsletter, Joint Action News for Winter 2012, page 2, Project Spotlight titled MMWEC working to preserve Stony Brook Unit 3 assets. It says construction of the 280 MW combined cycle unit was delayed and that MMWEC would only preserve its permits as an option. The issue reports events of January 2012, so the date is January 2012. Searched MMWEC's site, its newsletters of Summer 2025 and Winter 2026, the 2015 MMWEC history and news for Stony Brook Unit 3; none reports any later work. Not revived. The newest report is the Winter 2012 MMWEC newsletter, so the four year rule applies.

### G100000414187 / Stony Brook power station / 3A
*change to an existing unit; checklist rows 20 (No start year on cancelled or shelved projects), 24 (Presumed cancelled or shelved units have a Latest Activity date and source), 50 (Other last-minute status changes checked)*
**Action:** Set Status of unit 3A (G100000414187) to cancelled - inferred 4 y. It now says shelved. Add the 2 links below to the Status Data Source box. Keep the links already there.
- `Status`: `shelved` -> `cancelled - inferred 4 y`
- milestone `cancelled - inferred 4 y`: January 2016 (https://archives.lib.state.ma.us/server/api/core/bitstreams/27f611d0-c2a0-4b7c-adf7-df9c103e1ac1/content)
  - Status Data Source: https://archives.lib.state.ma.us/server/api/core/bitstreams/27f611d0-c2a0-4b7c-adf7-df9c103e1ac1/content (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: No activity has been reported on Stony Brook Unit 3 since the Winter 2012 MMWEC newsletter, more than four years ago, so the status becomes cancelled - inferred 4 y with the year 2016, the Latest Activity date plus four years. The federal monthly generator file for October 2026 lists generator 3A, 302.0 MW, on its Canceled or Postponed sheet, which agrees.

### G100000401731 / Dartmouth Power Associates power station / CC1
*watch item at an existing plant*
- what to watch: A third generator of 23.3 MW is at this plant in the EIA table but is under the 50 MW threshold.
- check again by: 2027-06
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 52026, generator GEN3, status OP, 23.3 MW, gas turbine, operating September 2009. It is a stand-alone simple cycle turbine, not part of the combined cycle block. The MassDEP permit at https://www.mass.gov/doc/dartmouth-dartmouth-power-associates-lp/download lists the combined cycle turbine and an emergency engine, and I did not find GEN3 there.

### G100000414186 / Stony Brook power station / CC_set
*question about existing data; checklist rows 24 (Presumed cancelled or shelved units have a Latest Activity date and source), 50 (Other last-minute status changes checked)*
- about: Status
- question: Should the shelved 120 MW unit CC_set at Stony Brook become cancelled?
- finding: The federal monthly generator file for October 2026 lists generator CT4, 120.0 MW, petroleum, on its Canceled or Postponed sheet. No MMWEC document found names this unit or gives a date of last activity, so the four year rule cannot be applied.
- recommendation: Keep the status shelved and add a Notes line that the federal file lists CT4 as canceled or postponed; set cancelled - inferred 4 y when a dated MMWEC report on the unit is found.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Federal file https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Canceled or Postponed, plant 6081, generator CT4. Searched the MMWEC 2015 history at https://www.mmwec.org/wp-content/uploads/mmwec-5-2015-FINAL.pdf, the Winter 2012 newsletter at https://archives.lib.state.ma.us/server/api/core/bitstreams/27f611d0-c2a0-4b7c-adf7-df9c103e1ac1/content (it covers Unit 3 only), MMWEC's 2025 and 2026 newsletters and news; none names CT4. The Pittsfield agenda lead of December 8, 2026 does not mention Stony Brook, Ludlow or MMWEC. The ISO New England public queue file of December 9, 2026 was read in full by the statewide search. Its only Massachusetts gas or oil request is C2026-L-045, a gas turbine at the Canal Substation, so no request touches this plant.

## Checklist group 4. Conversions

Coal-to-gas and other conversions: unit naming, fuel and technology, replacement links.

### G100000402102 / Salem Harbor Station / 1
*question about existing data; checklist rows 12 (Conversions carry "timepoint" in the unit name), 13 (Coal-to-gas conversions have gas fuel and technology)*
- about: conversion-link
- question: Which old Salem Harbor unit should combined cycle block 1 point to as the unit it replaced?
- finding: The Salem Harbor air permit says coal boiler units 1 and 2 were taken out of service by 2011 and that coal unit 3 and oil unit 4 were to stop when the new gas plant started. The new plant replaced the old station as a whole, and no document ties one new block to one old unit. GEM holds coal units 1, 2 and 3 but no record for oil unit 4.
- recommendation: Set the replacement link on this block to coal Unit 3, GEM unit G100000108744, the last coal unit to run before the new plant opened. Do not leave the link pointing at unit ID 0.
  - links: https://www.mass.gov/doc/salem-footprint-power-salem-harbor-development-lp/download (ok=None, contains_value=None)
- notes: Searched the air permit at https://www.mass.gov/doc/salem-footprint-power-salem-harbor-development-lp/download, project background section, and the federal monthly generator file for October 2026, plant 1626 retired rows and plant 60903. No document found names which old unit each new block replaced. The three GEM coal records are G100000108742 (Unit 1), G100000108743 (Unit 2) and G100000108744 (Unit 3).

### G100000402103 / Salem Harbor Station / 2
*question about existing data; checklist rows 12 (Conversions carry "timepoint" in the unit name), 13 (Coal-to-gas conversions have gas fuel and technology)*
- about: conversion-link
- question: Which old Salem Harbor unit should combined cycle block 2 point to as the unit it replaced?
- finding: The Salem Harbor air permit says coal boiler units 1 and 2 were taken out of service by 2011 and that coal unit 3 and oil unit 4 were to stop when the new gas plant started. The new plant replaced the old station as a whole, and no document ties one new block to one old unit. GEM holds coal units 1, 2 and 3 but no record for oil unit 4.
- recommendation: Set the replacement link on this block to coal Unit 3, GEM unit G100000108744, the last coal unit to run before the new plant opened. Do not leave the link pointing at unit ID 0.
  - links: https://www.mass.gov/doc/salem-footprint-power-salem-harbor-development-lp/download (ok=None, contains_value=None)
- notes: Searched the air permit at https://www.mass.gov/doc/salem-footprint-power-salem-harbor-development-lp/download, project background section, and the federal monthly generator file for October 2026, plant 1626 retired rows and plant 60903. No document found names which old unit each new block replaced. The three GEM coal records are G100000108742 (Unit 1), G100000108743 (Unit 2) and G100000108744 (Unit 3).

## Checklist group 6. Owners and entities

Owner, operator and parent changes, and new owners or operators to create.

### G100000402417 / ANP Bellingham Energy Project / U1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit U1 (G100000402417) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx) is the Operating sheet. Plant 55211, generator U1, status OP Operating, nameplate 289.0 MW, operating year 2002. The same plant code has no row on the Planned, Retired or Canceled or Postponed sheets and no planned retirement year, so the unit is still operating and no retirement is announced. The EIA table for October 2026 shows the unit operating with no planned retirement. I found no retirement, mothballing or owner change. Backup Power is confirmed as no only by implication from the permit.

### G100000402418 / ANP Bellingham Energy Project / U2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit U2 (G100000402418) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx) is the Operating sheet. Plant 55211, generator U2, status OP Operating, nameplate 289.0 MW, operating year 2002. The same plant code has no row on the Planned, Retired or Canceled or Postponed sheets and no planned retirement year, so the unit is still operating and no retirement is announced. The EIA table for October 2026 shows the unit operating with no planned retirement. I found no retirement, mothballing or owner change. Backup Power is confirmed as no only by implication from the permit.

### G100000402419 / ANP Blackstone Energy Project / U1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit U1 (G100000402419) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx) is the Operating sheet. Plant 55212, generator U1, status OP Operating, nameplate 289.0 MW, operating year 2001. The same plant code has no row on the Planned, Retired or Canceled or Postponed sheets and no planned retirement year, so the unit is still operating and no retirement is announced. The EIA table for October 2026 shows the unit operating with no planned retirement. I found no retirement, mothballing or owner change. Backup Power is confirmed as no only by implication from the permit.

### G100000402420 / ANP Blackstone Energy Project / U2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit U2 (G100000402420) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx) is the Operating sheet. Plant 55212, generator U2, status OP Operating, nameplate 289.0 MW, operating year 2001. The same plant code has no row on the Planned, Retired or Canceled or Postponed sheets and no planned retirement year, so the unit is still operating and no retirement is announced. The EIA table for October 2026 shows the unit operating with no planned retirement. I found no retirement, mothballing or owner change. Backup Power is confirmed as no only by implication from the permit.

### G100000402211 / Berkshire power station / GEN2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit GEN2 (G100000402211) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx) is the Operating sheet. Plant 55041, generator GEN2, status OP Operating, nameplate 289.0 MW, operating year 1999. The same plant code has no row on the Planned, Retired or Canceled or Postponed sheets and no planned retirement year, so the unit is still operating and no retirement is announced. The EIA table for October 2026 shows the unit operating with no planned retirement. I found no retirement, mothballing or owner change. Backup Power is confirmed as no only by implication from the permit.

### G100000410147 / Canal power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100000410147) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M file for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 1599 Canal, generator 1, status OP, nameplate 585.0 MW, steam turbine, operating June 1968. The unit is still operating and no retirement, mothballing or planned retirement date is listed. The status is unchanged. Still operating in the October 2026 federal file. No owner change, retirement or mothballing found.

### G100000409593 / Canal power station / 2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 2 (G100000409593) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M file for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 1599 Canal, generator 2, status OP, nameplate 580.0 MW, steam turbine, operating January 1976. The unit is still operating and no retirement, mothballing or planned retirement date is listed. The status is unchanged. Still operating in the October 2026 EIA table. No owner change, retirement or mothballing found in the files read.

### G100000403260 / Canal power station / 3
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 3 (G100000403260) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M file for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 1599 Canal, generator 3, status OP, nameplate 330.0 MW, gas turbine, operating June 2019. The unit is still operating and no retirement, mothballing or planned retirement date is listed. The status is unchanged. Still operating in the October 2026 federal file. No owner change, retirement or mothballing found. The ISO New England queue holds request C2026-L-045, a 350 MW gas turbine at the Canal Substation; a separate question covers it.

### G100000401631 / Cleary Flood power station / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000401631) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M file for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 1682 Cleary Flood Hybrid, generators 9A (23.0 MW, combustion turbine, 1976) and CA9 (95.0 MW, steam, 1975), both status OP, unit code CC1; together 118 MW. The unit is still operating and no retirement, mothballing or planned retirement date is listed. The status is unchanged. Still operating in the October 2026 EIA table. No owner change, retirement or mothballing found in the files read. I did the tasks in the brief. The Waters River duplicate comment, the Exelon Medway validation item and the Known leads for Mystic, battery dockets, data center dockets and the ISO New England queue do not touch this plant. The ISO New England queue was read by hand on 2026-12-09 for the state and showed only batteries, so there is no gas project at this plant's substation.

### G100000401731 / Dartmouth Power Associates power station / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000401731) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M file for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 52026, generators GEN1 (41.9 MW) and GEN2 (32.2 MW), both status OP, combined cycle, operating March 1992; together 74.1 MW. The unit is still operating and no retirement, mothballing or planned retirement date is listed. The status is unchanged. Still operating in the October 2026 EIA table. No owner change, retirement or mothballing found in the files read. I did the tasks in the brief. The Waters River duplicate comment, the Exelon Medway validation item and the Known leads for Mystic, battery dockets, data center dockets and the ISO New England queue do not touch this plant. The ISO New England queue was read by hand on 2026-12-09 for the state and showed only batteries, so there is no gas project at this plant's substation.

### G100000402677 / Dighton power plant / UNT1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit UNT1 (G100000402677) as operating. It is still correct. Add the 2 links below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.mass.gov/doc/dighton-dighton-power-llc/download (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Status and recent operation. - The EIA-860M table for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx), sheet Operating, plant 55026, generator UNT1, reads status (OP) Operating, nameplate 200.0 MW, operating year 1999. - The Massachusetts Department of Environmental Protection operating permit for Dighton Power, LLC (https://www.mass.gov/doc/dighton-dighton-power-llc/download), section A, Description of Facility and Operations, says the facility began operations in 1999 and runs an Alstom Power Model 11N2 combined-cycle combustion turbine fired on natural gas. - No retirement, planned retirement, mothballing or owner change was found in either document. The status is unchanged. Operating status re-checked. Nothing was found that suggests a change of owner or a retirement.

### G100001053970 / Exelon Medway LLC  power  station / GT 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit GT 1 (G100001053970) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status. - The current operating permit (https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download), section A, describes the plant as a 335 megawatt electric generating combustion turbine peaking plant whose original six turbines have been in operation since 1970. The permit is a 2026 amended version. - The EIA-860M October 2026 table (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx), plant 1592, lists generators GT1, GT2 and GT3 as (OP) Operating, 45.0 MW each, with no planned retirement. - No retirement, mothballing or sale was found. Operating status re-checked. The state permit pairs its Rolls-Royce turbines in its equipment table, so no model is assigned to this single unit.

### G100001053973 / Exelon Medway LLC  power  station / GT 2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit GT 2 (G100001053973) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status. - The current operating permit (https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download), section A, describes the plant as a 335 megawatt electric generating combustion turbine peaking plant whose original six turbines have been in operation since 1970. The permit is a 2026 amended version. - The EIA-860M October 2026 table (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx), plant 1592, lists generators GT1, GT2 and GT3 as (OP) Operating, 45.0 MW each, with no planned retirement. - No retirement, mothballing or sale was found. Operating status re-checked. The state permit pairs its Rolls-Royce turbines in its equipment table, so no model is assigned to this single unit.

### G100001053974 / Exelon Medway LLC  power  station / GT 3
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit GT 3 (G100001053974) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status. - The current operating permit (https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download), section A, describes the plant as a 335 megawatt electric generating combustion turbine peaking plant whose original six turbines have been in operation since 1970. The permit is a 2026 amended version. - The EIA-860M October 2026 table (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx), plant 1592, lists generators GT1, GT2 and GT3 as (OP) Operating, 45.0 MW each, with no planned retirement. - No retirement, mothballing or sale was found. Operating status re-checked. The state permit pairs its Rolls-Royce turbines in its equipment table, so no model is assigned to this single unit.

### G100000402889 / Exelon West Medway II power station / 4
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 4 (G100000402889) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (released November 24, 2026) at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, lists this unit as operating. Row: Plant 59882, generator 4, status OP, nameplate 131.8 MW, operating 3/2019, Entity Constellation Power, Inc. No planned retirement year is shown for it. Still operating in the October 2026 EIA table. No retirement, mothballing or owner change found. The plant-wide tasks about Waters River power station, MMWEC Simple Cycle Gas Turbine power station and Exelon Medway LLC power station (the validation item) concern other plants and are handled with those plants. ISO New England queue: the brief says it shows only batteries for Massachusetts, which are not tracked, so nothing was added for this plant.

### G100000402890 / Exelon West Medway II power station / 5
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 5 (G100000402890) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (released November 24, 2026) at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, lists this unit as operating. Row: Plant 59882, generator 5, status OP, nameplate 131.8 MW, operating 5/2019, Entity Constellation Power, Inc. No planned retirement year is shown for it. Still operating in the October 2026 EIA table. No retirement, mothballing or owner change found. The plant-wide tasks about Waters River power station, MMWEC Simple Cycle Gas Turbine power station and Exelon Medway LLC power station (the validation item) concern other plants and are handled with those plants. ISO New England queue: the brief says it shows only batteries for Massachusetts, which are not tracked, so nothing was added for this plant.

### G100000401880 / Fore River generating station / G942
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit G942 (G100000401880) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (released November 24, 2026) at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, lists this unit as operating. Row: Plant 55317, generators GT11 (278.6 MW), GT12 (278.6 MW) and ST15 (315.0 MW), all status OP, operating 8/2003, Calpine Fore River Energy Center, LLC. No planned retirement year is shown for it. Still operating in the October 2026 EIA table. A January 2026 US Department of Energy emergency order also lists the plant, which shows it is in service. No retirement or owner change found. The three EIA rows sum to 872.2 MW, matching GEM. Backup Power: I searched the web for a document that states whether this unit is backup power and found none that does. The unit sells to the grid, so the value no is left as it stands. The plant-wide tasks about Waters River power station, MMWEC Simple Cycle Gas Turbine power station and Exelon Medway LLC power station (the validation item) concern other plants and are handled with those plants. ISO New England queue: the brief says it shows only batteries for Massachusetts, which are not tracked, so nothing was added for this plant.

### G100000401628 / Kendall Square power station / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000401628) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (released November 24, 2026) at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, lists this unit as operating. Row: Plant 1595, generators 3 (27.2 MW) and GEN4 (186.2 MW), status OP, Kendall Green Energy, LLC. No planned retirement year is shown. Still operating in the October 2026 EIA table. No retirement or owner change found. Web results mention a 42 MW electric boiler and heat pump plans, which do not retire this unit. Backup Power: I searched the web for a document that states whether this unit is backup power and found none that does, so the value no is left as it stands. The plant-wide tasks about Waters River, MMWEC Simple Cycle Gas Turbine and Exelon Medway LLC power stations concern other plants. The ISO New England queue shows only batteries, which are not tracked.

### G100000414069 / M Street Jet power station / NO.6
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit NO.6 (G100000414069) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (released November 24, 2026) at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, lists this unit as operating. Row: Plant 10176, generator NO.6, status OP, KER, nameplate 69.0 MW, operating 5/1979, Massachusetts Bay Trans Auth. No planned retirement year is shown. Still operating in the October 2026 EIA table. No retirement or owner change found. Web results describe it as an MBTA peaking and emergency traction power turbine, which is grid and transit use, not data center backup. Backup Power: I searched the web for a document that states whether this unit is backup power and found none that does, so the value no is left as it stands. The plant-wide tasks about Waters River, MMWEC Simple Cycle Gas Turbine and Exelon Medway LLC power stations concern other plants. The ISO New England queue shows only batteries, which are not tracked.

### G100000409488 / MMWEC Simple Cycle Gas Turbine power station / GT1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit GT1 (G100000409488) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. On the Operating sheet the row reads: Plant 63559 MMWEC Simple Cycle Gas Turbine, generator GT1, status OP, nameplate 65.0 MW, Natural Gas Fired Combustion Turbine, operating July 2024, Electric Utility, owner entity Massachusetts Mun Wholes Electric Co, no planned retirement. The plant is still listed as operating with no retirement planned. - The MassDEP operating permit for the Peabody Municipal Light Plant at https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download lists emission units EU1 and EU2, combustion turbines, at the Peabody site. - This October 2026 table is added to the Status Data Source box; the older Massachusetts guidance and Project 2015A links stay in the box. The unit is still listed as operating in the newest EIA table and no retirement, mothballing or sale was found.

### G100000401606 / Masspower power station / G321
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit G321 (G100000401606) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. On the Operating sheet the row reads: Plant 10726 Masspower, generators GEN1, GEN2 and GEN3, status OP, nameplate 90.0, 90.0 and 80.9 MW (total 260.9), combined cycle, operating July 1993, sector IPP Non-CHP, no planned retirement. The plant is still listed as operating with no retirement planned. - The MassDEP operating permit for Masspower LLC at https://www.mass.gov/doc/springfield-masspower-llc/download describes the plant as 'a nominal 264 megawatts ('MW') combined cycle' facility with two gas turbines, Gas Turbine 1A and 1B, burning natural gas or distillate fuel oil. A draft renewal of this air permit was put out for comment in January 2026, which shows the plant is still in business. The unit is still listed as operating in the newest EIA table and no retirement, mothballing or sale was found.

### G100000401769 / Milford power station / ST-1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit ST-1 (G100000401769) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. On the Operating sheet the row reads: Plant 54805 Milford Power LP, generator GT-1 128.9 MW and ST-1 120.4 MW (total 249.3), status OP, combined cycle, operating March 1993, sector IPP Non-CHP, no planned retirement. The plant is still listed as operating with no retirement planned. - The MassDEP operating permit for Milford Power LLC at https://www.mass.gov/doc/milford-milford-power-llc/download says the facility is a natural gas fired combined cycle plant with a Siemens 501D-5 combustion turbine generator, which matches a combined cycle block. The unit is still listed as operating in the newest EIA table and no retirement, mothballing or sale was found. Owner conflict is raised as a question.

### G100000401793 / Millennium power station / CC01
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC01 (G100000401793) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. On the Operating sheet the row reads: Plant 55079 Millennium Power, generators CT01 295.2 MW and ST01 132.3 MW (total 427.5), status OP, combined cycle, operating April 2001, sector IPP Non-CHP, no planned retirement. The plant is still listed as operating with no retirement planned. - The MassDEP operating permit for Millennium Power Company at https://www.mass.gov/doc/charlton-millennium-power-company-llc/download lists the Charlton facility as an air permit holder, which shows it is still in business. The unit is still listed as operating in the newest EIA table and no retirement, mothballing or sale was found. Owner conflict is raised as a question.

### G100000401697 / Pittsfield Generating power station / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000401697) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. On the Operating sheet the row reads: Plant 50002 Pittsfield Generating LP, generators GEN1 to GEN3 at 40.7 MW and GEN4 at 53.4 MW (total 175.5), status OP, combined cycle, operating July 1990, sector IPP CHP, no planned retirement. The plant is still listed as operating with no retirement planned. - The MassDEP operating permit for Pittsfield Generating Co. LP at https://www.mass.gov/doc/pittsfield-pittsfield-generating-co-lp/download describes combustion turbines EU1, EU2 and EU3 with steam injection and a heat input rating of 430.25 million British thermal units per hour. The unit is still listed as operating in the newest EIA table and no retirement, mothballing or sale was found. Owner conflict is raised as a question.

### G100000401697 / Pittsfield Generating power station / CC1
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit CC1 (G100000401697) to Hull Street Energy LLC [100%]. It now says Hull Street Energy LLC [75%]; Maxim Power (USA) Inc [25%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Hull Street Energy LLC [75%]; Maxim Power (USA) Inc [25%]` -> `Hull Street Energy LLC [100%]`
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860/xls/eia8602024.zip (ok=True, contains_value=True)
  - Owners Data Source: https://www.manatt.com/insights/news/2017/hull-street-energy-acquires-maxim-power-assets (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The federal EIA-860 file for 2024 (https://www.eia.gov/electricity/data/eia860/xls/eia8602024.zip), owner schedule (file 4, Owner, 2024), lists plant 50002 Pittsfield Generating LP, generators GEN1, GEN2, GEN3 and GEN4, each owned 100 percent by Hull Street Energy, LLC of Bethesda. GEM shows Hull Street Energy at 75 percent and Maxim Power (USA) at 25 percent. A 2017 Manatt law firm news item says Hull Street Energy bought Maxim Power's United States assets, which explains why the 25 percent share is gone. Hull Street Energy is an existing entity in the GEM entity system.

### G100000402355 / Potter Station 2 power station / WAT1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit WAT1 (G100000402355) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 1660, generator WAT1, status '(OP) Operating', nameplate 58.0 MW, operating year 2009. No planned retirement year is listed. I found no news of a retirement, mothballing or owner change. Still operating in the October 2026 EIA table. No document I found says whether this unit is a backup unit. The Braintree air permit describes Watson Station as two quick-start simple-cycle turbines of 116 MW total, which does not say backup either.

### G100000402356 / Potter Station 2 power station / WAT2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit WAT2 (G100000402356) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 1660, generator WAT2, status '(OP) Operating', nameplate 58.0 MW, operating year 2009. No planned retirement year is listed. I found no news of a retirement, mothballing or owner change. Still operating in the October 2026 EIA table. No document I found says whether this unit is a backup unit. The Braintree air permit describes Watson Station as two quick-start simple-cycle turbines of 116 MW total, which does not say backup either.

### G100000402102 / Salem Harbor Station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100000402102) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 60903, generators 1 and 3, status '(OP) Operating', operating May 2018. No planned retirement is listed. I found no news of a retirement or sale. Operating and 399 MW per block are confirmed by the October 2026 federal monthly generator file. The replacement link is answered in a question.

### G100000402103 / Salem Harbor Station / 2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 2 (G100000402103) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating. Plant 60903, generators 2 and 4, status '(OP) Operating', operating May 2018. No planned retirement is listed. I found no news of a retirement or sale. Operating and 399 MW per block are confirmed by the October 2026 federal monthly generator file. The replacement link is answered in a question.

### G100000414189 / Stony Brook power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100000414189) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - The EIA-860M table for October 2026 (released November 24, 2026), at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, lists plant 6081 generator 1, 85.0 MW, operating since November 1982 as status OP, operating. - No retirement, planned retirement or mothballing is shown. The Planned Retirement columns are empty. - The file is an Excel workbook, so the page checker only proved it loads. Still operating in the EIA table. Backup Power no is supported by the air permit.

### G100000414188 / Stony Brook power station / 2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 2 (G100000414188) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - The EIA-860M table for October 2026 (released November 24, 2026), at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, lists plant 6081 generator 2, 85.0 MW, operating since November 1982 as status OP, operating. - No retirement, planned retirement or mothballing is shown. The Planned Retirement columns are empty. - The file is an Excel workbook, so the page checker only proved it loads. Still operating in the EIA table. Backup Power no is supported by the air permit.

### G100000409494 / Stony Brook power station / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000409494) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - The EIA-860M table for October 2026 (released November 24, 2026), at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, lists plant 6081 generators CA1, CT1, CT2 and CT3, operating since November 1981 as status OP, operating. - No retirement, planned retirement or mothballing is shown. The Planned Retirement columns are empty. - The file is an Excel workbook, so the page checker only proved it loads. Still operating in the EIA table. Backup Power no is supported by the air permit.

### G100000401590 / Toronto Pearson Airport cogeneration complex / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000401590) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - EIA October 2026 table, Operating sheet, plant 10307, generators CT1, CT2 and ST1, status '(OP) Operating', operating year 1991. - A web search found no retirement notice or planned retirement for this plant. Federal emergency order exhibits from early 2026 still list it as running. The plant is still operating per the EIA October 2026 table. No retirement, mothballing or owner change was found.

### G100001053980 / Waters River power station / 1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 1 (G100001053980) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status: - EIA October 2026 table, Operating sheet, plant 1678, generator 2, 43.6 MW, status '(OP) Operating', operating year 1990. - No retirement notice was found for this generator. Operating per EIA October 2026. Capacity 43.6 MW and the 1990 start year match the table.

### Dighton power plant
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Dighton Power, LLC (owner); lookup: Bare entity_lookup.py --pg 'Dighton Power' says the entity already exists in the entity system with 1 match. Owner is unchanged, so nothing new is proposed.

### Exelon Medway LLC  power  station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Constellation West Medway, LLC (owner); lookup: Bare entity_lookup.py gave nothing locally, and the --pg lookup said not_found_in_local_data. Constellation Power does exist in the entity system with 2 matches. A new entity may be needed.

### G100001053970 / Exelon Medway LLC  power  station / GT 1
*question about existing data; checklist rows 19 (Missing or unknown owner searched)*
- about: attribution
- question: Is the owner of Exelon Medway the permit holder Constellation West Medway, LLC, with Constellation Power, Inc as operator?
- finding: The state air permit is issued to Constellation West Medway, LLC and West Medway II, LLC, formerly Exelon West Medway LLC. The federal plant file names Constellation Power, Inc as the operating utility, and the federal owner schedule has no separate owner row for this plant.
- recommendation: Accept Constellation West Medway, LLC [100%] as owner, created as a new entity with Constellation Power as its parent, and Constellation Power Inc as operator, as proposed.
  - links: https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Permit https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download, page 1 and section A. Federal plant file https://www.eia.gov/electricity/data/eia860/xls/eia8602024.zip, plant schedule (file 2, Plant, 2024), plant 1592, column Utility Name. The entity lookup found no record named Constellation West Medway; Constellation Power exists.

### G100000401769 / Milford power station / ST-1
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Owner(s)
- question: Who owns Milford Power today, Lotus alone or Lotus with JERA?
- finding: GEM shows Lotus Infrastructure Partners LP at 100 percent. The federal EIA-860 owner schedule for 2024 lists generator GT-1 as owned 100 percent by Jera Energy America, LLC and generator ST-1 as owned 100 percent by Starwood Energy Group Global. A federal greenhouse gas facility record seen in a web search lists JERA and Lotus at 50 percent each.
- recommendation: Keep Lotus Infrastructure Partners LP [100%] for now and add a Notes line that the 2024 federal owner schedule names JERA Energy America and Starwood Energy Group; change the owner only when a dated sale or joint venture announcement confirms the split.
  - links: https://www.eia.gov/electricity/data/eia860/xls/eia8602024.zip (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: EIA-860 2024 file https://www.eia.gov/electricity/data/eia860/xls/eia8602024.zip, owner schedule (file 4, Owner, 2024), plant 54805 Milford Power LP, rows GT-1 and ST-1, column Owner Name. The two rows name different owners for the two halves of one combined cycle block, which looks like a reporting error, so the shares cannot be set from it. Searched news for a Milford Power sale after 2020 and found no closing announcement.

### G100000401793 / Millennium power station / CC01
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Owner(s)
- question: Is Millennium Power Company LLC still the right owner, or is it Talen?
- finding: Wikipedia names Talen Energy as owner. The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant 55079, names Millennium Power Company, LLC as the entity, which matches GEM.
- recommendation: Leave the owner as it is. Wikipedia is only a lead, so change it only on a dated, closed sale from two publishers.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: I found no document dated after 2020 that shows a sale. The pre-sweep local agendas listed for this plant in the brief are Pittsfield City Council agendas that do not mention Millennium, so I did not use them.

### G100000401757 / Tanner Street Generation power station / CC1
*question about existing data; checklist rows 19 (Missing or unknown owner searched)*
- about: Owner(s)
- question: Should the owner of the retired Tanner Street Generation plant be changed to Tanner Street Investco, LLC?
- finding: A court complaint of April 2026 says a quit claim deed dated December 2, 2025 moved the parcel at 2 Tanner Street, Lowell to Tanner Street Investco, LLC, whose sole member is the chief executive of the Markley Group. The Lowell Planning Board minutes of April 6, 2026 record Tanner Street Investco asking to split the lot into two lots and a road, with no use named. The plant closed in 2024 and no document says it will run again.
- recommendation: Keep the owner and the retired status, and add a Notes line that the site was sold in December 2025 to Tanner Street Investco, LLC, a company of the Markley Group's chief executive.
  - links: https://www.clf.org/wp-content/uploads/2026/04/2026-04-26-HFL-Complaint_Stamped.pdf (ok=True, contains_value=True)
  - links: https://www.lowellma.gov/AgendaCenter/ViewFile/Minutes/_04062026-3865 (ok=True, contains_value=True)
- notes: The complaint is paragraph 30 of the court filing at the clf.org address, the sentence beginning On information and belief, in December 2025, Markley acquired. It calls the plant an 85 MW peaker run by a gas turbine with diesel as a second fuel. The Lowell Planning Board minutes are at https://www.lowellma.gov/AgendaCenter/ViewFile/Minutes/_04062026-3865, item Preliminary Subdivision, 2 Tanner Street; the applicant's engineer said he could not speak to the proposed use. GEM keeps the last owner of a retired plant, and the deed itself is known only from the complaint. The Markley data center fleet is proposed as its own new plant at 1 Markley Way, a separate parcel.

### Waters River power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: City of Peabody (owner); lookup: Bare lookup then --pg lookup: entity exists in the entity system. Peabody Municipal Light Plant was not found.

## Checklist group 7. IDs, IRPs and data centers

United States only: EIA and other IDs, utility resource plans, data center power (gas or diesel, routine or backup; a backup engine fleet counts and is added at the summed nameplate threshold).

### G100000402417 / ANP Bellingham Energy Project / U1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit U1 (G100000402417) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/bellingham-anp-bellingham-energy-co-llc/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The Massachusetts Department of Environmental Protection operating permit at https://www.mass.gov/doc/bellingham-anp-bellingham-energy-co-llc/download describes the plant as a combined cycle power facility. The text reads 'ABB GT-24 gas turbine rated at approximately 180 megawatts'. A combined cycle plant that sells to the grid is not a backup fleet, so the value stays no. The permit does not use the words backup power. No document uses the words backup power, so the value no is implied from the plant's role.

### G100000402418 / ANP Bellingham Energy Project / U2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit U2 (G100000402418) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/bellingham-anp-bellingham-energy-co-llc/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The Massachusetts Department of Environmental Protection operating permit at https://www.mass.gov/doc/bellingham-anp-bellingham-energy-co-llc/download describes the plant as a combined cycle power facility. The text reads 'ABB GT-24 gas turbine rated at approximately 180 megawatts'. A combined cycle plant that sells to the grid is not a backup fleet, so the value stays no. The permit does not use the words backup power. No document uses the words backup power, so the value no is implied from the plant's role.

### G100000402419 / ANP Blackstone Energy Project / U1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit U1 (G100000402419) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/blackstone-blackstone-power-generating-llc/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The Massachusetts Department of Environmental Protection operating permit at https://www.mass.gov/doc/blackstone-blackstone-power-generating-llc/download describes the plant as a combined cycle power facility. The text reads 'two parallel power trains, each including an ABB GT-24 gas turbine rated at approximately 180 MW'. A combined cycle plant that sells to the grid is not a backup fleet, so the value stays no. The permit does not use the words backup power. No document uses the words backup power, so the value no is implied from the plant's role.

### G100000402420 / ANP Blackstone Energy Project / U2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit U2 (G100000402420) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/blackstone-blackstone-power-generating-llc/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The Massachusetts Department of Environmental Protection operating permit at https://www.mass.gov/doc/blackstone-blackstone-power-generating-llc/download describes the plant as a combined cycle power facility. The text reads 'two parallel power trains, each including an ABB GT-24 gas turbine rated at approximately 180 MW'. A combined cycle plant that sells to the grid is not a backup fleet, so the value stays no. The permit does not use the words backup power. No document uses the words backup power, so the value no is implied from the plant's role.

### G100000402211 / Berkshire power station / GEN2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit GEN2 (G100000402211) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/agawam-berkshire-power-co-llc/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The Massachusetts Department of Environmental Protection operating permit at https://www.mass.gov/doc/agawam-berkshire-power-co-llc/download describes the plant as a combined cycle power facility. The text reads 'combined-cycle independent electric power generating facility'. A combined cycle plant that sells to the grid is not a backup fleet, so the value stays no. The permit does not use the words backup power. No document uses the words backup power, so the value no is implied from the plant's role.

### G100000410147 / Canal power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100000410147) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Open the same EIA-860M file, sheet Operating. Plant 1599 Canal, generator 1, status OP, nameplate 585.0 MW, steam turbine, operating June 1968. The sector column reads as an independent or utility generator selling to the grid, not a backup unit at a customer site. The file does not state backup power in words, so this only implies the value.

### G100000409593 / Canal power station / 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 2 (G100000409593) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Open the same EIA-860M file, sheet Operating. Plant 1599 Canal, generator 2, status OP, nameplate 580.0 MW, steam turbine, operating January 1976. The sector column reads as an independent or utility generator selling to the grid, not a backup unit at a customer site. The file does not state backup power in words, so this only implies the value.

### G100000403260 / Canal power station / 3
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 3 (G100000403260) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Open the same EIA-860M file, sheet Operating. Plant 1599 Canal, generator 3, status OP, nameplate 330.0 MW, gas turbine, operating June 2019. The sector column reads as an independent or utility generator selling to the grid, not a backup unit at a customer site. The file does not state backup power in words, so this only implies the value.

### G100000401631 / Cleary Flood power station / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000401631) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Open the same EIA-860M file, sheet Operating. Plant 1682 Cleary Flood Hybrid, generators 9A (23.0 MW, combustion turbine, 1976) and CA9 (95.0 MW, steam, 1975), both status OP, unit code CC1; together 118 MW. The sector column reads as an independent or utility generator selling to the grid, not a backup unit at a customer site. The file does not state backup power in words, so this only implies the value.

### G100000401731 / Dartmouth Power Associates power station / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000401731) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Open the same EIA-860M file, sheet Operating. Plant 52026, generators GEN1 (41.9 MW) and GEN2 (32.2 MW), both status OP, combined cycle, operating March 1992; together 74.1 MW. The sector column reads as an independent or utility generator selling to the grid, not a backup unit at a customer site. The file does not state backup power in words, so this only implies the value.

### G100000402677 / Dighton power plant / UNT1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit UNT1 (G100000402677) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/dighton-dighton-power-llc/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power. - The same operating permit (https://www.mass.gov/doc/dighton-dighton-power-llc/download), section A, describes the unit as an electric power generation facility fired on natural gas, whose only other engine is a diesel fire pump, which drives a water pump and makes no electricity. It does not describe the unit as backup power. - The EIA-860M October 2026 table lists the sector as IPP Non-CHP, which means an independent power producer selling to the grid. - Neither document uses the words backup power, so this value is implied and not stated.

### G100000403200 / Essential Power Massachusetts station / 3
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 3 (G100000403200) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - EIA October 2026 table, Retired sheet, plant 1642, sector reads 'IPP Non-CHP', a grid-selling producer. No document calls the unit backup power, so the value no is implied. Retired July 2021 per EIA Retired sheet, plant 1642. Status and year already match the tracker.

### G100000403201 / Essential Power Massachusetts station / GT-1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit GT-1 (G100000403201) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - EIA October 2026 table, Retired sheet, plant 1642, sector reads 'IPP Non-CHP', a grid-selling producer. No document calls the unit backup power, so the value no is implied. Retired June 2022 per EIA Retired sheet, plant 1642. Status and year already match the tracker.

### G100000403202 / Essential Power Massachusetts station / GT-2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit GT-2 (G100000403202) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - EIA October 2026 table, Retired sheet, plant 1642, sector reads 'IPP Non-CHP', a grid-selling producer. No document calls the unit backup power, so the value no is implied. Retired June 2022 per EIA Retired sheet, plant 1642. Status and year already match the tracker.

### G100001053970 / Exelon Medway LLC  power  station / GT 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit GT 1 (G100001053970) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power. - The operating permit (https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download), section A, calls the plant a 'combustion turbine peaking plant' and says it helps the grid operator ISO-NE with transmission and generation outages. That is a grid peaking role. Its only backup items are an emergency generator and a fire pump engine, which are not part of these units. - The permit does not use the words backup power, so this value is implied.

### G100001053973 / Exelon Medway LLC  power  station / GT 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit GT 2 (G100001053973) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power. - The operating permit (https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download), section A, calls the plant a 'combustion turbine peaking plant' and says it helps the grid operator ISO-NE with transmission and generation outages. That is a grid peaking role. Its only backup items are an emergency generator and a fire pump engine, which are not part of these units. - The permit does not use the words backup power, so this value is implied.

### G100001053974 / Exelon Medway LLC  power  station / GT 3
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit GT 3 (G100001053974) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power. - The operating permit (https://www.mass.gov/doc/medway-constellation-west-medway-llc-and-west-medway-ii-llc/download), section A, calls the plant a 'combustion turbine peaking plant' and says it helps the grid operator ISO-NE with transmission and generation outages. That is a grid peaking role. Its only backup items are an emergency generator and a fire pump engine, which are not part of these units. - The permit does not use the words backup power, so this value is implied.

### G100000402889 / Exelon West Medway II power station / 4
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 4 (G100000402889) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.constellationenergy.com/our-company/locations/location-sites/west-medway-generating-station-ii.html (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The Constellation page for West Medway Generating Station II at https://www.constellationenergy.com/our-company/locations/location-sites/west-medway-generating-station-ii.html describes a two-unit, 192-megawatt simple-cycle, dual-fuel electric generation facility in commercial operation since 2019. It does not use the words backup power, and it describes a plant that serves the grid. So the value no is kept, and the page only implies it.

### G100000402890 / Exelon West Medway II power station / 5
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 5 (G100000402890) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.constellationenergy.com/our-company/locations/location-sites/west-medway-generating-station-ii.html (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The Constellation page for West Medway Generating Station II at https://www.constellationenergy.com/our-company/locations/location-sites/west-medway-generating-station-ii.html describes a two-unit, 192-megawatt simple-cycle, dual-fuel electric generation facility in commercial operation since 2019. It does not use the words backup power, and it describes a plant that serves the grid. So the value no is kept, and the page only implies it.

### G100000409488 / MMWEC Simple Cycle Gas Turbine power station / GT1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit GT1 (G100000409488) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, column Sector for plant 63559. It reads a grid-selling sector, not a backup role. The table has no backup power column, so this only implies the value.

### G100000401606 / Masspower power station / G321
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit G321 (G100000401606) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, column Sector for plant 10726. It reads a grid-selling sector, not a backup role. The table has no backup power column, so this only implies the value.

### G100000401769 / Milford power station / ST-1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit ST-1 (G100000401769) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, column Sector for plant 54805. It reads a grid-selling sector, not a backup role. The table has no backup power column, so this only implies the value.

### G100000401793 / Millennium power station / CC01
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC01 (G100000401793) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, column Sector for plant 55079. It reads a grid-selling sector, not a backup role. The table has no backup power column, so this only implies the value.

### G100000409594 / Mystic generating station / 7
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 7 (G100000409594) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The federal monthly generator file for October 2026, sheet Retired, plant 1588 Mystic Generating Station, generator 7 (617 MW, retired June 2021), sector IPP Non-CHP. A merchant plant that sold to the grid is not a backup fleet, but the file has no backup column, so the value no is implied. Backup Power answered from the federal file.

### G100000401626 / Mystic generating station / G941
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit G941 (G100000401626) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The federal monthly generator file for October 2026, sheet Retired, plant 1588 Mystic Generating Station, generators GT81, GT82 and ST85 (retired June 2024), sector IPP Non-CHP. A merchant plant that sold to the grid is not a backup fleet, but the file has no backup column, so the value no is implied. Backup Power answered from the federal file.

### G100000401627 / Mystic generating station / G942
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit G942 (G100000401627) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The federal monthly generator file for October 2026, sheet Retired, plant 1588 Mystic Generating Station, generators GT93, GT94 and ST96 (retired June 2024), sector IPP Non-CHP. A merchant plant that sold to the grid is not a backup fleet, but the file has no backup column, so the value no is implied. Backup Power answered from the federal file.

### G100000401697 / Pittsfield Generating power station / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000401697) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, column Sector for plant 50002. It reads a grid-selling sector, not a backup role. The table has no backup power column, so this only implies the value.

### G100000402103 / Salem Harbor Station / 2
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** Leave Capacity (MW) of unit 2 (G100000402103) as 399.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `399.0` -> `399.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Same table. Generators 2 and 4 are one combined cycle block of one combustion turbine at 240.7 MW and one steam turbine at 158.4 MW, 399.1 MW together. GEM's 399 MW is right. The 633.9 MW in the brief does not match any sum I can build from the table rows.

### G100000414189 / Stony Brook power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100000414189) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/ludlow-stony-brook-energy-center-mmwec/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open the MassDEP operating permit for the Stony Brook Energy Center at https://www.mass.gov/doc/ludlow-stony-brook-energy-center-mmwec/download and read the facility description near the start of the permit. - It says 'MMWEC sells the electricity to twenty-five (25) Massachusetts municipal electric systems.' - It says emission units 1, 2 and 3 'operate in combined-cycle mode' and units 4 and 5 'operate in peaking mode'. These are grid supply units. The emergency engines are listed separately and are not GEM units. - So the value no is right for this unit. No document uses the words backup power, so the value no is implied from the plant's role.

### G100000414188 / Stony Brook power station / 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 2 (G100000414188) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/ludlow-stony-brook-energy-center-mmwec/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open the MassDEP operating permit for the Stony Brook Energy Center at https://www.mass.gov/doc/ludlow-stony-brook-energy-center-mmwec/download and read the facility description near the start of the permit. - It says 'MMWEC sells the electricity to twenty-five (25) Massachusetts municipal electric systems.' - It says emission units 1, 2 and 3 'operate in combined-cycle mode' and units 4 and 5 'operate in peaking mode'. These are grid supply units. The emergency engines are listed separately and are not GEM units. - So the value no is right for this unit. No document uses the words backup power, so the value no is implied from the plant's role.

### G100000409494 / Stony Brook power station / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000409494) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.mass.gov/doc/ludlow-stony-brook-energy-center-mmwec/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open the MassDEP operating permit for the Stony Brook Energy Center at https://www.mass.gov/doc/ludlow-stony-brook-energy-center-mmwec/download and read the facility description near the start of the permit. - It says 'MMWEC sells the electricity to twenty-five (25) Massachusetts municipal electric systems.' - It says emission units 1, 2 and 3 'operate in combined-cycle mode' and units 4 and 5 'operate in peaking mode'. These are grid supply units. The emergency engines are listed separately and are not GEM units. - So the value no is right for this combined cycle block. No document uses the words backup power, so the value no is implied from the plant's role.

### G100000401757 / Tanner Street Generation power station / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000401757) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The federal monthly generator file for October 2026, sheet Retired, plant 54586 Tanner Street Generation, generators TRENT (57.9 MW) and VAX (27.1 MW), sector IPP Non-CHP, retired October 2024. A merchant plant that sold to the grid is not a backup fleet, but the file has no backup column, so the value no is implied. Backup Power answered from the federal file. The Lowell Conservation Commission agenda of December 9, 2026 that the harvest matched is about Lowell Sewing, Inc at 35 Tanner Street, a different business, and says nothing about the plant. The Lowell Planning Board minutes of April 6, 2026 (https://www.lowellma.gov/AgendaCenter/ViewFile/Minutes/_04062026-3865) record Tanner Street Investco, LLC asking to split the 2 Tanner Street lot into two lots and a road, with no use named; a separate question covers the sale.

### G100000401590 / Toronto Pearson Airport cogeneration complex / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000401590) as no. It is still correct. Add the 2 links below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Backup Power Data Source: https://www.mass.gov/doc/bellingham-northeast-energy-associates-lp/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open the EIA monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 10307, generators CT1, CT2 and ST1, sector reads 'IPP Non-CHP', which is an independent power producer selling to the grid. - The MassDEP operating permit at https://www.mass.gov/doc/bellingham-northeast-energy-associates-lp/download describes two combustion turbines and one steam turbine making grid power. It names no backup role. - No document says 'backup' outright. So the value no is implied, not stated.

### G100001053980 / Waters River power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 1 (G100001053980) as no. It is still correct. Add the 2 links below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Backup Power Data Source: https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The permit at https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download says on page 3 that the plant operates two simple cycle turbines 'to generate electrical power during periods of peak demand'. That is peaking power for the grid, not backup for a site. - EIA lists the sector as Electric Utility. No document says 'backup' outright, so the value no is implied.

### Markley Group Lowell Data Center power station
*new plant; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
**Action:** Create the Markley Group Lowell Data Center power station with the four unit rows below. The capacity of unit 1 is blank because no source gives it.
- `State/Province`: `` -> `Massachusetts`
- `Local area (taluk, county)`: `` -> `Middlesex`
- `City`: `` -> `Lowell`
- `Other Name(s)`: `` -> `Markley Lowell data center`
- `Latitude`: `` -> `42.63069`
- `Longitude`: `` -> `-71.30652`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `Markley Group, LLC [100%]`
- milestone `operating`: 2016 (https://www.clf.org/wp-content/uploads/2026/04/2026-04-26-HFL-Complaint_Stamped.pdf)
- unit 1 `Fuel`: `fossil liquids: diesel`
- unit 1 `Turbine/Engine Technology`: `internal combustion`
- unit 1 `Captive industry use`: `power`
- unit 1 `Captive industry type`: `data center`
- unit 1 `Captive non-industry use`: `none`
- unit 1 `Backup Power`: `yes`
- unit 1 `Status`: `operating`
- unit 1 `Number Of Engines`: `7`
- unit 1 milestone `operating`: 2016 (https://www.clf.org/wp-content/uploads/2026/04/2026-04-26-HFL-Complaint_Stamped.pdf)
- unit 2 `Fuel`: `fossil liquids: diesel`
- unit 2 `Turbine/Engine Technology`: `internal combustion`
- unit 2 `Captive industry use`: `power`
- unit 2 `Captive industry type`: `data center`
- unit 2 `Captive non-industry use`: `none`
- unit 2 `Backup Power`: `yes`
- unit 2 `Status`: `construction`
- unit 2 `Number Of Engines`: `4`
- unit 2 `Capacity Per Engine`: `3.0`
- unit 2 `Capacity (MW)`: `12.0`
- unit 2 milestone `construction`: November 2023 (https://law.yale.edu/sites/default/files/documents/documents/pdf/Clinics/2025-07-24_filed_appeal_redacted.pdf)
- unit 3 `Fuel`: `fossil liquids: diesel`
- unit 3 `Turbine/Engine Technology`: `internal combustion`
- unit 3 `Captive industry use`: `power`
- unit 3 `Captive industry type`: `data center`
- unit 3 `Captive non-industry use`: `none`
- unit 3 `Backup Power`: `yes`
- unit 3 `Status`: `construction`
- unit 3 `Number Of Engines`: `8`
- unit 3 `Capacity Per Engine`: `3.0`
- unit 3 `Capacity (MW)`: `24.0`
- unit 3 milestone `construction`: March 2025 (https://law.yale.edu/sites/default/files/documents/documents/pdf/Clinics/2025-07-24_filed_appeal_redacted.pdf)
- unit 4 `Fuel`: `fossil liquids: diesel`
- unit 4 `Turbine/Engine Technology`: `internal combustion`
- unit 4 `Captive industry use`: `power`
- unit 4 `Captive industry type`: `data center`
- unit 4 `Captive non-industry use`: `none`
- unit 4 `Backup Power`: `yes`
- unit 4 `Status`: `construction`
- unit 4 `Number Of Engines`: `8`
- unit 4 `Capacity Per Engine`: `3.0`
- unit 4 `Capacity (MW)`: `24.0`
- unit 4 milestone `construction`: July 2025 (https://www.mass.gov/doc/markley-group-llc-recommended-final-decision-2025-022/download)
- location now: none in GEM
- location proposed: 42.63069, -71.30652 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=42.63069,-71.30652&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=42.63069,-71.30652)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=42.63069,-71.30652 (ok=True, contains_value=True)
  - Owners Data Source: https://www.mass.gov/doc/markley-group-llc-recommended-final-decision-2025-022/download (ok=True, contains_value=True)
  - links: https://www.mass.gov/doc/markley-group-llc-recommended-final-decision-2025-022/download (ok=True, contains_value=True)
  - links: https://law.yale.edu/sites/default/files/documents/documents/pdf/Clinics/2025-07-24_filed_appeal_redacted.pdf (ok=True, contains_value=True)
  - links: https://web.archive.org/web/20250228000740/https://www.mass.gov/doc/markley-fact-sheet-english/download (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: This is a data center backup fleet of 27 diesel generators at the Markley Group data center, 1 Markley Way, Lowell, the former Prince Pasta factory at 2 Prince Avenue. The state's recommended final decision of December 23, 2025 (page 1) says the July 3, 2025 approval brings the site to 27 generators. The Yale clinic's appeal of July 24, 2025 (page 9) and the court complaint of April 2026 (paragraphs 4, 34 and 35) say 20 of them are 3,000 kilowatt Caterpillar units: four from approval NE-22-016, eight from NE-24-014 and eight from NE-25-002. That is 60 MW for those 20, so the fleet is at least 60 MW, above the 50 MW threshold. The size of the first seven is not stated anywhere, so their unit has a blank capacity. The generators were counted from these sentences because no permit equipment table is online. The MassDEP fact sheet address https://www.mass.gov/doc/markley-fact-sheet-english-0/download answers 404 (page not found) when fetched on December 9, 2026, and the Wayback Machine has no copy of that exact address. The Wayback Machine does hold the February 2025 English fact sheet at its earlier address (https://web.archive.org/web/20250228000740/https://www.mass.gov/doc/markley-fact-sheet-english/download): it confirms seven installed generators, eleven approved under NE-22-016 and eight more proposed, but gives no kilowatt sizes. This is not the retired Tanner Street Generation plant (GEM L100000401745). That plant is at 2 Tanner Street, a separate parcel one third of a mile west of the data center (complaint, paragraph 30). A Markley-linked company bought the Tanner Street parcel in December 2025, and the Lowell Planning Board minutes of April 6, 2026 (https://www.lowellma.gov/AgendaCenter/ViewFile/Minutes/_04062026-3865) show it asking only to split the lot, with no use named. The Markley Group is not in the GEM entity database, so the owner is proposed as a new entity.

### Servistar Westfield Data Center power station
*new plant; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
**Action:** Create the Servistar Westfield Data Center power station as a cancelled plant with one unit and a blank capacity.
- `State/Province`: `` -> `Massachusetts`
- `Local area (taluk, county)`: `` -> `Hampden`
- `City`: `` -> `Westfield`
- `Other Name(s)`: `` -> `Westfield Data Center Campus`
- `Latitude`: `` -> `42.15823`
- `Longitude`: `` -> `-72.74103`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `Servistar Realties, LLC [100%]`
- milestone `announced`: August 2021 (https://thewestfieldnews.com/wp-content/uploads/2021/08/DHCD-121A-Application_AMENDED-20210804.pdf)
- milestone `cancelled`: October 2026 (https://www.cityofwestfield.org/AgendaCenter/ViewFile/Minutes/_10132026-8701; https://www.wgbh.org/news/local/2026-10-15/westfield-planning-board-denies-permit-extension-for-hyperscale-data-center-project)
- unit 1 `Fuel`: `fossil gas: natural gas`
- unit 1 `Turbine/Engine Technology`: `unknown`
- unit 1 `Captive industry use`: `power`
- unit 1 `Captive industry type`: `data center`
- unit 1 `Captive non-industry use`: `none`
- unit 1 `Backup Power`: `yes`
- unit 1 `Status`: `cancelled`
- unit 1 milestone `announced`: August 2021 (https://thewestfieldnews.com/wp-content/uploads/2021/08/DHCD-121A-Application_AMENDED-20210804.pdf)
- unit 1 milestone `cancelled`: October 2026 (https://www.cityofwestfield.org/AgendaCenter/ViewFile/Minutes/_10132026-8701; https://www.wgbh.org/news/local/2026-10-15/westfield-planning-board-denies-permit-extension-for-hyperscale-data-center-project)
- location now: none in GEM
- location proposed: 42.15823, -72.74103 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=42.15823,-72.74103&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=42.15823,-72.74103)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=42.15823,-72.74103 (ok=True, contains_value=True)
  - Location Data Source: https://thewestfieldnews.com/wp-content/uploads/2021/08/DHCD-121A-Application_AMENDED-20210804.pdf (ok=True, contains_value=True)
  - Owners Data Source: https://thewestfieldnews.com/wp-content/uploads/2021/08/DHCD-121A-Application_AMENDED-20210804.pdf (ok=True, contains_value=True)
  - links: https://thewestfieldnews.com/wp-content/uploads/2021/08/DHCD-121A-Application_AMENDED-20210804.pdf (ok=True, contains_value=True)
  - links: https://www.wgbh.org/news/local/2026-10-15/westfield-planning-board-denies-permit-extension-for-hyperscale-data-center-project (ok=True, contains_value=True)
  - links: https://theshoestring.org/2025/12/30/ai-hallucination-proposed-westfield-data-center-appears-abandoned-by-developers/ (ok=True, contains_value=True)
  - links: https://www.cityofwestfield.org/AgendaCenter/ViewFile/Minutes/_10132026-8701 (ok=True, contains_value=True)
- confidence: medium (independent: )
- notes: A proposed 10 building data center campus at 199 Servistar Industrial Way, Westfield, by Servistar Realties, LLC. Its application of August 4, 2021 to the state housing department (https://thewestfieldnews.com/wp-content/uploads/2021/08/DHCD-121A-Application_AMENDED-20210804.pdf, section 3, items xi and xiii) puts natural gas emergency generation in Accessory Building 1 and emergency generators across the site. The Shoestring of December 30, 2025 (https://theshoestring.org/2025/12/30/ai-hallucination-proposed-westfield-data-center-appears-abandoned-by-developers/) describes 2N redundant natural gas generators and backup diesel generators beside each building. No source gives a number of generators, a size or an engine or turbine type, so capacity is blank and the technology is unknown. A data center generator fleet with unknown capacity is added with a blank capacity under the repo's data center rule. The project is cancelled: GBH News of October 15, 2026 (https://www.wgbh.org/news/local/2026-10-15/westfield-planning-board-denies-permit-extension-for-hyperscale-data-center-project) reports the Westfield Planning Board voted unanimously on October 13, 2026 to deny extending the special permit, which ran out at the end of October, and The Shoestring reports the company was administratively dissolved at the end of 2024. City records: the Westfield Planning Board minutes of the special meeting of October 13, 2026 (https://www.cityofwestfield.org/AgendaCenter/ViewFile/Minutes/_10132026-8701) record the extension request for the data center off Ampad Road and Servistar Industrial Way, first granted October 19, 2021, and the motion to deny it. The minutes name Westfield Gas and Electric extending natural gas to the site but give no generator count or size. Servistar Realties is not in the GEM entity database, so the owner is proposed as a new entity.

## Checklist group 8. New to the tracker

New plants and units ready to add, candidates to watch, and the possible-updates rows.

### Waters River power station / EU1
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Add unit EU1 to Waters River power station as a retired 21.3 MW gas turbine, 1971 to 2026.
- `Fuel`: `` -> `fossil gas: natural gas`
- `Status`: `` -> `retired`
- `Capacity (MW)`: `` -> `21.3`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- `Start year`: `` -> `1971`
- `Retired year`: `` -> `2026`
- `Owner(s)`: `` -> `City of Peabody [100%]`
- milestone `operating`: December 1971 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
- milestone `retired`: June 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Capacity Data Source: https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Retired Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- notes: GEM holds only the 43.6 MW turbine at Waters River. The federal monthly generator file for October 2026, sheet Retired, plant 1678, generator 1, lists a 21.3 MW natural gas combustion turbine that ran from December 1971 to June 2026, owned by the City of Peabody. The MassDEP permit at https://www.mass.gov/doc/peabody-peabody-municipal-light-plant/download calls it EU1, a 21.25 MW Pratt and Whitney FT4 turbine, in its equipment table. It retired in 2026, inside the tracking window, so it is added as a retired unit named EU1.

### G100000401628 / Kendall Square power station / CC1
*question about existing data; checklist rows 51 (Newly announced projects checked)*
- about: existence
- question: Is the 21.3 MW jet turbine JET1 at Kendall Square a unit GEM should add?
- finding: The EIA table for October 2026, sheet Operating, plant 1595, generator JET1, lists a 21.3 MW operating petroleum liquids unit from September 1970. GEM has only CC1 at this plant.
- recommendation: Leave it out, because 21.3 MW is under the 50 MW threshold.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: EIA file: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx

### Medical Area Total Energy Plant
*watch item, new to the tracker; checklist rows 51 (Newly announced projects checked)*
- what to watch: A hospital district cogeneration plant at 474 Brookline Avenue, Boston, that GEM does not hold.
- check again by: 2027-06
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - links: https://www.mass.gov/doc/boston-medical-area-total-energy-plant-inc/download (ok=True, contains_value=True)
- notes: A hospital district cogeneration plant at 474 Brookline Avenue, Boston, that GEM does not hold. The federal monthly generator file for October 2026, sheet Operating, plant 10883, lists three gas turbines of 12.5, 12.5 and 13.8 MW (38.8 MW), two 11 MW steam turbines and five 6.8 MW standby diesel sets (34 MW), 94.8 MW in all. It is not a combined cycle block of 60.8 MW. The federal file gives the gas turbines the prime mover code GT, a simple combustion turbine, and the steam turbines the code ST, Natural Gas Steam Turbine, not the CT and CA codes it uses for combined cycle parts. The MassDEP operating permit at https://www.mass.gov/doc/boston-medical-area-total-energy-plant-inc/download shows why: the steam turbines run on a shared steam supply from three large boilers (PSG-1 at 205 and PSG-2 and PSG-3 at 244 million British thermal units an hour) and two Zurn boilers as well as the three heat recovery steam generators (75, 75 and 38.8). So under the rule that a combined cycle block is one unit, there is no block here. Every gas unit is under 50 MW, the gas turbines sum to 38.8 MW, and the diesel standby sets sum to 34 MW, so nothing reaches the threshold and it stays a watch item, not an add. Local records: the Boston plant sits in the Longwood Medical Area; the city's planning agency project list and Boston Zoning Board of Appeal agendas were not part of the harvest, and no city record of a new generator at 474 Brookline Avenue turned up in a news search. A Sierra Club list entry for a planned 55 MW combined cycle here was not cited and no document for it was found. Recheck the plant's next permit for a larger turbine.

### UGPG Sutton Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: A proposed data center campus on Lot 1 in Sutton, Worcester County.
- check again by: 2027-06
  - links: https://www.suttonma.org/AgendaCenter/ViewFile/Minutes/_11102026-489 (ok=True, contains_value=True)
- notes: A proposed data center campus on Lot 1 in Sutton, Worcester County. The Sutton Select Board minutes of November 10, 2026, item UGPG Proposed Lot 1 Development Opportunity, record the town manager's briefing: two 250,000 square foot buildings by the end of 2029 and eight more from 2030 to 2033. A data center is not an allowed use yet, so a bylaw needs a two thirds Town Meeting vote. A board member asks whether the power generators would be gas turbines, and residents say the campus would draw 900 MW, but no generator, fuel or size is named. Opened the town's Planning Board and Select Board agendas and minutes for 2025 and 2026 on the Sutton agenda center; the Planning Board minutes of September 14, 2026 discuss drafting data center bylaws and name no generator. No MassDEP permit application or MEPA filing for the site was found. Recheck after the Town Meeting vote on the bylaw.

## Checklist group Other

### G100000401631 / Cleary Flood power station / CC1
*question about existing data*
- about: other
- question: Should the four Taunton diesel engines be tracked?
- finding: A December 2021 MassDEP fact sheet at https://www.mass.gov/doc/taunton-taunton-municipal-light-plant-english-december-2021/download describes four diesel engine generators of 2.495 MW each, installed in 2016, at 500 West Water Street. That is about 10 MW in total.
- recommendation: Leave them out. The total is under the 50 MW threshold.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: I could not confirm they sit on the Cleary Flood site. The permit for the plant lists only boilers 8 and 9 and turbine 9A.

### G100000401606 / Masspower power station / G321
*question about existing data*
- about: CHP
- question: Should Masspower's CHP value stay yes when EIA calls it non-CHP?
- finding: GEM shows CHP yes for unit G321. The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant 10726, lists the sector as 'IPP Non-CHP'.
- recommendation: Keep CHP as yes and add a Notes line that the 2026 federal file lists the plant as a non cogeneration independent producer; change CHP to no only when a document says the plant no longer sells steam.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: I found no document that states steam sales either way. The EIA sector label is the only evidence for no, and 'no' needs a dataset that says so explicitly.

## Checklist group 9. Close-out

Not record-level: the sheet and doc updates, research status, and the two database checks. These boxes are ticked by hand after the edits are applied: validation_report.py --closeout must print CLOSE-OUT CLEAN (row 54) and no_tracker.py lists the units with no tracker (row 56).
