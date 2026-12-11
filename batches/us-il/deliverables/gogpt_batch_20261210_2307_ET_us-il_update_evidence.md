# Evidence — gogpt batch 20261210_2307_ET (us-il, update)

Each section below is one group of the GOGPT QC/Country checklist. The records in it are the evidence for ticking that group's boxes; the row numbers are the checklist tab's own.

## Utility resource plans (checklist row 37)

The US IRPs tab has no row for this state, so no plan was read. The IRP box stays as it is on every unit.


Records from a plan:
- Elgin energy center: question about existing data
- Rocky Road power station: question about existing data
- Venice power station: question about existing data
- Goose Creek energy center: question about existing data
- Illinois Municipal Electric Agency member peaking units: question about existing data

## Checklist group 1. Validation report

Edits and questions that fix an error from the GEM validation report.

### G100000409601 / Tate & Lyle Decatur cogeneration power station / GEN1
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 13 (Coal-to-gas conversions have gas fuel and technology)*
**Action:** Clear the Conversion/replacement box of unit GEN1 (G100000409601), which now says replacement but links to a unit that does not exist. Keep the press release in the Conversion/replacement Data Source box. If a coal unit for this mill is later added to the coal tracker, set the box back to replacement and link it.
- `Conversion/replacement?`: `replacement` -> ``
  - Conversion/replacement Data Source: https://www.tateandlyle.com/news/tate-lyle-delivers-its-commitment-eliminate-use-coal-all-its-operations (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The database's validation report of November 7, 2026 says the replacement link of unit GEN1 points at a unit that does not exist. I searched the full export, which includes coal and bioenergy units, for a Tate and Lyle or Decatur corn mill coal unit and found none. The Archer Daniels Midland coal units in Decatur belong to a different plant. A Tate and Lyle press release from November 2021 says the coal systems at Decatur were replaced with gas combined heat and power, but GEM never tracked those coal boilers, so there is no unit to link. Clearing the box removes the broken link; the release stays as the record of the change.

### G100001100702 / Aurora power station / --
*question about existing data; checklist rows 7 (Validation report errors fixed), 51 (Newly announced projects checked), 56 ("No tracker found" units reviewed)*
- about: existence
- question: Should the unit with the placeholder name at Aurora power station be deleted?
- finding: The validation report lists four problems on this unit: fuel, capacity and status history are blank, and the name is two dashes. The unit also appears on the list of units with no tracker. The ten real Aurora units are all present.
- recommendation: Delete the placeholder unit in the web form, since the ten real Aurora units are all present.
- notes: The database's validation report lists four problems on this unit: fuel, capacity and the status history are required but blank, and the name is "--". It also shows up on the list of units with no tracker, because it has no fuel. The ten real Aurora units are all present. This looks like an empty unit added by mistake. Nothing to research: this is a fix by hand.

### G100000410074 / Broadwing Energy Center / 1
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Which date should the pre-construction step of Broadwing Energy Center unit 1 carry?
- finding: A Broadwing Energy press release from October 2023 says formal agreements were signed to build the Decatur plant. The exact day did not match on the page, and the date of the air permit application was not found.
- recommendation: Date the pre-construction step October 2023, when Broadwing Energy announced signed agreements to build the plant.
  - links: https://decarbonfuse.com/posts/warwick-carbon-solutions-announces-construction-of-first-of-its-kind-lower-emission-power-facility-in-decatur (ok=True, contains_value=True)
  - links: https://wsgr.com/en/insights/firm-advises-warwick-carbon-solutions-on-its-first-of-its-kind-industrial-decarbonization-project.html (ok=True, contains_value=True)
- notes: The database's validation report says the pre-construction step has no date. A Broadwing Energy press release from October 2023 says formal agreements were signed to build the Decatur plant. A law firm announcement says those agreements covered real estate, interconnection and regulatory work. The month is firm. The exact day did not match on the page. The date the Illinois Environmental Protection Agency received the air permit application was not found. The February 2022 interconnection request in the old notes has no source, and no grid queue entry was found. An April 2021 trade story on an earlier, smaller design only announced intent, so it is not used.

### G100000402197 / Grand Tower energy center / CC01
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Should the undated mothballed step of Grand Tower energy center unit CC01 be dated January 2021?
- finding: A SIL News story from January 5, 2021 says operations at the gas plant had ceased for an extended outage. A Daily Egyptian article from February 2026 says the plant ceased operations in February 2021. The year is firm, but the month is not.
- recommendation: Date the mothballed step January 2021 in the status history of units CC01 and CC02, the earliest month a document supports.
  - links: https://silnews.com/stories/569938995-grand-tower-energy-center-shuts-down-operations (ok=True, contains_value=True)
  - links: https://dailyegyptian.com/123274/uncategorized/grand-tower-power-plant-under-redevelopment-many-expect-it-to-become-a-data-center/ (ok=True, contains_value=True)
- notes: The database's validation report says the mothballed step has no date. A SIL News story from January 5, 2021 says operations at the gas plant had ceased for an extended outage. A Daily Egyptian article from February 2026 says the plant ceased operations in February 2021. The two sources differ by a month, so the year is firm and the month is not. This is a date for the status history in the web form, not a cell in the export.

### G100001017993 / Joliet 29 Generating Station / Unit 7, timepoint 2
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: CCS attachment?
- question: Should carbon capture stay no for Joliet 29 Generating Station unit 7 when no document states it?
- finding: The validation report says carbon capture has no data source. No document states that these units lack carbon capture. The EIA annual files leave the carbon capture cell blank, which is not a statement either way.
- recommendation: Leave the value as no, and cite the EIA-860M file that the unit's other fields already use.
- notes: The database's validation report says the carbon capture value has no data source. No document states that these units have no carbon capture. The EIA-860 annual generator files for 2021 to 2024 have a carbon capture column, but the cell is blank for these generators, not N, so it is not a statement either way. The value no is believable because the units were coal boilers converted to gas and are now retired.

### G100001017847 / Joliet 9 Generating Station / Unit 6, timepoint 2
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: CCS attachment?
- question: Should carbon capture stay no for Joliet 9 Generating Station unit 6 when no document states it?
- finding: The validation report says carbon capture has no data source. No document states that these units lack carbon capture. The EIA annual files leave the carbon capture cell blank, which is not a statement either way.
- recommendation: Leave the value as no, and cite the EIA-860M file that the unit's other fields already use.
- notes: The database's validation report says the carbon capture value has no data source. No document states that these units have no carbon capture. The EIA-860 annual generator files for 2021 to 2024 have a carbon capture column, but the cell is blank for these generators, not N, so it is not a statement either way. The value no is believable because the units were coal boilers converted to gas and are now retired.

### G100000403820 / Lincoln Land energy center / GEN1
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Which date should the pre-construction step of Lincoln Land energy center units GEN1 and GEN2 carry?
- finding: An Illinois Environmental Protection Agency draft construction permit from October 2021 says the application was received on April 6, 2018. A POWER magazine article says the permit was issued on July 29, 2022. No earlier interconnection or zoning filing was found.
- recommendation: Date the pre-construction step April 2018, when the air permit application was received.
  - links: https://s3.documentcloud.org/documents/21169241/2021-10-1-draft-air-permit-for-lincoln-land-gas-plant.pdf (ok=True, contains_value=True)
  - links: https://www.powermag.com/illinois-epa-issues-permit-for-new-1-1-gw-gas-fired-facility/ (ok=True, contains_value=True)
- notes: The database's validation report says the pre-construction step has no date. The Illinois Environmental Protection Agency draft construction permit from October 2021 says the application was received on April 6, 2018. Seeking a permit is what pre-construction means, so the project was at that step by April 2018. A POWER magazine article says the permit was issued on July 29, 2022. No earlier interconnection or zoning filing was found.

### G100000403513 / Marion Plant / 5
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: Should the undated mothballed step on Marion Plant units 5 and 6 be removed?
- finding: No document says units 5 or 6 were idled. EIA-923 files show the gas turbines produced power every year from 2020 to 2025. The Southern Illinois Power Cooperative website still lists two 70 megawatt combustion turbines at Marion.
- recommendation: Remove the undated mothballed step from the status history of units 5 and 6, since the gas turbines generated power every year from 2020 to 2025.
  - links: https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2025.zip (ok=True, contains_value=True)
  - links: https://sipower.org/power-supply/ (ok=True, contains_value=False)
  - links: https://siec.org/power-supplier (ok=True, contains_value=False)
- notes: The database's validation report says the mothballed step has no date. No document says units 5 or 6 were idled or mothballed. The EIA-923 annual generation files for plant 976 show the gas turbines produced power every year: about 4,300 MWh in 2020, 43,700 in 2021, 103,400 in 2022, 71,900 in 2023, 113,600 in 2024 and 93,100 in 2025. Those files report both turbines together, so they cannot show each unit on its own. The Southern Illinois Power Cooperative website and a member cooperative's website still list two 70 megawatt combustion turbines at Marion as part of the supply. A unit that ran every year was never inactive for a full year, so the step looks like a mistake.

### G100000403514 / Marion Plant / 6
*question about existing data; checklist rows 7 (Validation report errors fixed), 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 50 (Other last-minute status changes checked)*
- about: Status
- question: Should Marion Plant unit 6 stay at operating, given that no dated source for a mothballed status was found?
- finding: No dated source was found for units 5 and 6 being mothballed. The 2020 retirement of coal unit 4 is documented, but it is a different unit. No 2021 or later article on mothballing the gas units was found.
- recommendation: Keep unit 6 as operating, and ask the owner or find a second public source before changing it.
- notes: A mothballed status needs a dated source. None was found for units 5 and 6. The 2020 retirement of coal unit 4 is documented, but that is a different unit. A search found no 2021 or later article on mothballing the gas units.

### G100000409601 / Tate & Lyle Decatur cogeneration power station / GEN1
*question about existing data; checklist rows 7 (Validation report errors fixed), 13 (Coal-to-gas conversions have gas fuel and technology)*
- about: Conversion/replacement?
- question: Should the replacement link on Tate & Lyle Decatur cogeneration power station unit GEN1 be cleared?
- finding: A Tate and Lyle press release from November 2021 says the last coal system at the Decatur plant was decommissioned in October 2021. The validation report says the link points at a unit that does not exist. The only generator at this plant is the 1989 steam turbine.
- recommendation: Clear the link to the missing unit, since GEM has no coal unit at this plant to point to.
  - links: https://www.tateandlyle.com/news/tate-lyle-delivers-its-commitment-eliminate-use-coal-all-its-operations (ok=True, contains_value=True)
- notes: A Tate and Lyle press release from November 2021 says the final coal system at the Decatur plant was decommissioned in October 2021 and that coal systems were replaced with natural gas combined heat and power. The only generator at this EIA plant is the 1989 steam turbine, so the coal boilers may have been replaced while the turbine stayed.

## Checklist group 2. Blanks and unknowns

Empty or unknown cells that the research filled, and the ones it could not.

### G100000402256 / Elwood Energy power station / GT1
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 25 (Location data for every entry)*
**Action:** Change Owner(s) of unit GT1 (G100000402256) from J-POWER USA Development Co Ltd [100%] to MPH Elwood [100%]. MPH Elwood is a new entity; create it with Hull Street Energy (entity 100000001233) as its parent, so the Parent(s) column, which the database fills from the entity record, changes from Electric Power Development Co Ltd to Hull Street Energy. Add the 2 links below to the Owners Data Source box. Keep the 2018 EIA link already there.
- `Owner(s)`: `J-POWER USA Development Co Ltd [100%]` -> `MPH Elwood [100%]`
  - Owners Data Source: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071 (ok=True, contains_value=True)
  - Owners Data Source: https://www.utilitydive.com/news/pjm-market-monitor-hull-street-rockland-data-centers/818520/ (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: A letter of June 15, 2026 from MPH Elwood LLC to the Illinois EPA, kept in the agency's document library, says MPH Elwood bought four of the nine Elwood turbines, units 1 to 4 at 21100 Noel Road, from Elwood Energy LLC on June 1, 2025, and that the Illinois EPA gave the company its own operating permit, number 25070017, on December 15, 2025. The letter is signed by a Hull Street Energy officer, and a Utility Dive article from April 2026 says Hull Street Energy owns the Elwood plant. GEM already lists Hull Street Energy as an entity, and its other project companies appear under names such as MPH Bastrop Peakers, so the owner is entered as MPH Elwood, a new entity whose parent is Hull Street Energy. The Parent(s) column is filled by the database from the entity record and is not edited here. The EIA-860M table for August 2026 also lists plant 69979 as MPH Elwood, LLC with these four units, but the spreadsheet cannot be read by the link checker, so it is not added as a source here. Units 5 to 9 stayed with Elwood Energy LLC and are not changed by this record. The same letter says the four units permanently ceased operation on June 1, 2026, which matches the retired status already in the database.

### G100000402257 / Elwood Energy power station / GT2
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 25 (Location data for every entry)*
**Action:** Change Owner(s) of unit GT2 (G100000402257) from J-POWER USA Development Co Ltd [100%] to MPH Elwood [100%]. MPH Elwood is a new entity; create it with Hull Street Energy (entity 100000001233) as its parent, so the Parent(s) column, which the database fills from the entity record, changes from Electric Power Development Co Ltd to Hull Street Energy. Add the 2 links below to the Owners Data Source box. Keep the 2018 EIA link already there.
- `Owner(s)`: `J-POWER USA Development Co Ltd [100%]` -> `MPH Elwood [100%]`
  - Owners Data Source: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071 (ok=True, contains_value=True)
  - Owners Data Source: https://www.utilitydive.com/news/pjm-market-monitor-hull-street-rockland-data-centers/818520/ (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: A letter of June 15, 2026 from MPH Elwood LLC to the Illinois EPA, kept in the agency's document library, says MPH Elwood bought four of the nine Elwood turbines, units 1 to 4 at 21100 Noel Road, from Elwood Energy LLC on June 1, 2025, and that the Illinois EPA gave the company its own operating permit, number 25070017, on December 15, 2025. The letter is signed by a Hull Street Energy officer, and a Utility Dive article from April 2026 says Hull Street Energy owns the Elwood plant. GEM already lists Hull Street Energy as an entity, and its other project companies appear under names such as MPH Bastrop Peakers, so the owner is entered as MPH Elwood, a new entity whose parent is Hull Street Energy. The Parent(s) column is filled by the database from the entity record and is not edited here. The EIA-860M table for August 2026 also lists plant 69979 as MPH Elwood, LLC with these four units, but the spreadsheet cannot be read by the link checker, so it is not added as a source here. Units 5 to 9 stayed with Elwood Energy LLC and are not changed by this record. The same letter says the four units permanently ceased operation on June 1, 2026, which matches the retired status already in the database.

### G100000402258 / Elwood Energy power station / GT3
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 25 (Location data for every entry)*
**Action:** Change Owner(s) of unit GT3 (G100000402258) from J-POWER USA Development Co Ltd [100%] to MPH Elwood [100%]. MPH Elwood is a new entity; create it with Hull Street Energy (entity 100000001233) as its parent, so the Parent(s) column, which the database fills from the entity record, changes from Electric Power Development Co Ltd to Hull Street Energy. Add the 2 links below to the Owners Data Source box. Keep the 2018 EIA link already there.
- `Owner(s)`: `J-POWER USA Development Co Ltd [100%]` -> `MPH Elwood [100%]`
  - Owners Data Source: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071 (ok=True, contains_value=True)
  - Owners Data Source: https://www.utilitydive.com/news/pjm-market-monitor-hull-street-rockland-data-centers/818520/ (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: A letter of June 15, 2026 from MPH Elwood LLC to the Illinois EPA, kept in the agency's document library, says MPH Elwood bought four of the nine Elwood turbines, units 1 to 4 at 21100 Noel Road, from Elwood Energy LLC on June 1, 2025, and that the Illinois EPA gave the company its own operating permit, number 25070017, on December 15, 2025. The letter is signed by a Hull Street Energy officer, and a Utility Dive article from April 2026 says Hull Street Energy owns the Elwood plant. GEM already lists Hull Street Energy as an entity, and its other project companies appear under names such as MPH Bastrop Peakers, so the owner is entered as MPH Elwood, a new entity whose parent is Hull Street Energy. The Parent(s) column is filled by the database from the entity record and is not edited here. The EIA-860M table for August 2026 also lists plant 69979 as MPH Elwood, LLC with these four units, but the spreadsheet cannot be read by the link checker, so it is not added as a source here. Units 5 to 9 stayed with Elwood Energy LLC and are not changed by this record. The same letter says the four units permanently ceased operation on June 1, 2026, which matches the retired status already in the database.

### G100000402259 / Elwood Energy power station / GT4
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 25 (Location data for every entry)*
**Action:** Change Owner(s) of unit GT4 (G100000402259) from J-POWER USA Development Co Ltd [100%] to MPH Elwood [100%]. MPH Elwood is a new entity; create it with Hull Street Energy (entity 100000001233) as its parent, so the Parent(s) column, which the database fills from the entity record, changes from Electric Power Development Co Ltd to Hull Street Energy. Add the 2 links below to the Owners Data Source box. Keep the 2018 EIA link already there.
- `Owner(s)`: `J-POWER USA Development Co Ltd [100%]` -> `MPH Elwood [100%]`
  - Owners Data Source: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071 (ok=True, contains_value=True)
  - Owners Data Source: https://www.utilitydive.com/news/pjm-market-monitor-hull-street-rockland-data-centers/818520/ (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: A letter of June 15, 2026 from MPH Elwood LLC to the Illinois EPA, kept in the agency's document library, says MPH Elwood bought four of the nine Elwood turbines, units 1 to 4 at 21100 Noel Road, from Elwood Energy LLC on June 1, 2025, and that the Illinois EPA gave the company its own operating permit, number 25070017, on December 15, 2025. The letter is signed by a Hull Street Energy officer, and a Utility Dive article from April 2026 says Hull Street Energy owns the Elwood plant. GEM already lists Hull Street Energy as an entity, and its other project companies appear under names such as MPH Bastrop Peakers, so the owner is entered as MPH Elwood, a new entity whose parent is Hull Street Energy. The Parent(s) column is filled by the database from the entity record and is not edited here. The EIA-860M table for August 2026 also lists plant 69979 as MPH Elwood, LLC with these four units, but the spreadsheet cannot be read by the link checker, so it is not added as a source here. Units 5 to 9 stayed with Elwood Energy LLC and are not changed by this record. The same letter says the four units permanently ceased operation on June 1, 2026, which matches the retired status already in the database.

### G100000403513 / Marion Plant / 5
*change to an existing unit*
**Action:** Leave Capacity (MW) of unit 5 (G100000403513) as 75.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `75.0` -> `75.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for August 2026 lists generator 5 at 75.0 MW nameplate.

### G100000403514 / Marion Plant / 6
*change to an existing unit*
**Action:** Leave Capacity (MW) of unit 6 (G100000403514) as 75.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `75.0` -> `75.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for August 2026 lists generator 6 at 75.0 MW nameplate.

### G100000402256 / Elwood Energy power station / GT1
*question about existing data; checklist rows 11 (Every unit has a unit name)*
- about: identity
- question: Should the notes say which EIA plant code covers each Elwood Energy power station unit?
- finding: EIA plant code 69979, MPH Elwood, carries GT1 to GT4 on the retired sheet and GT8 and GT9 on the operating sheet. Plant code 55199 stays with GT5 to GT7.
- recommendation: Add a note that lists which units carry plant code 69979 and which carry 55199. Leave the ID columns as they are.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: EIA plant code 69979, MPH Elwood, carries GT1 to GT4 on the retired sheet and GT8 and GT9 on the operating sheet. Plant code 55199 stays with GT5 to GT7. The ID columns were left alone.

### G100000402197 / Grand Tower energy center / CC01
*question about existing data*
- about: Capacity (MW)
- question: Does GEM's capacity of 304 and 337 MW for Grand Tower energy center unit CC01 match the EIA table?
- finding: EIA lists a 223.2 MW gas turbine and an 80.9 MW steam unit for generator sets 1 and 3, and 223.2 plus 113.6 MW for sets 2 and 4. The GEM figures match these within rounding.
- recommendation: Leave the capacity as it is.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: No change needed.

### G100001017993 / Joliet 29 Generating Station / Unit 7, timepoint 2
*question about existing data; checklist rows 25 (Location data for every entry)*
- about: location
- question: Should Joliet 29 Generating Station keep GEM's coordinates instead of the EIA point?
- finding: The EIA table for August 2026 gives a point about 30 meters from GEM's. No document found states GEM's exact numbers, so the location source stays empty.
- recommendation: Leave the coordinates as they are.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: The EIA table for August 2026 gives 41.494636 and -88.12383 for Joliet 29. GEM shows 41.494919 and -88.124342. The two points are very close, but no document I found states GEM's exact numbers, so the location source stays empty. A researcher may choose to cite the EIA table for the location.

### G100001017993 / Joliet 29 Generating Station / Unit 7, timepoint 2
*question about existing data; checklist rows 11 (Every unit has a unit name)*
- about: identity
- question: Should GEM Unit 7 at Joliet 29 Generating Station be matched to EIA generator 7 at plant 384?
- finding: The EIA table for August 2026 lists generators 7 and 8 at plant 384. Each is a 660 MW natural gas steam turbine retired in September 2023. Names and capacities line up one to one, and GEM's 2018 start year reflects the restart on gas.
- recommendation: Match GEM Unit 7 to EIA generator 7, and GEM Unit 8 to EIA generator 8, at plant 384.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: The EIA table for August 2026 lists generator 7 (660 MW, natural gas steam turbine, operating April 1965, retired September 2023) and generator 8 (660 MW, same type, operating March 1966, retired September 2023). The names and capacities line up one to one. GEM shows start year 2018 for both because they restarted on gas then. Generator 8 is the match for Unit 8 and not another candidate for Unit 7.

### G100001017847 / Joliet 9 Generating Station / Unit 6, timepoint 2
*question about existing data; checklist rows 25 (Location data for every entry)*
- about: location
- question: Should Joliet 9 Generating Station keep GEM's coordinates instead of the EIA point?
- finding: The EIA-860M table for August 2026 puts the plant about 0.8 km from GEM's point. No document found states GEM's exact point, so the location source stays empty.
- recommendation: Keep GEM's coordinates.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: The EIA-860M table for August 2026 puts the plant at 41.4931, -88.1153. GEM has 41.4949190, -88.1243420, about 0.8 km away. I did not find a document that states GEM's exact point, so Location Data Source stays empty.

### G100000403513 / Marion Plant / 5
*question about existing data; checklist rows 25 (Location data for every entry)*
- about: location
- question: Should Marion Plant unit 5 keep GEM's coordinates instead of the EIA point?
- finding: The August 2026 EIA-860M table places plant 976 about 15 meters from GEM's point. The two locations are effectively the same.
- recommendation: Keep GEM's coordinates.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: The August 2026 EIA-860M table places plant 976 at 37.619747, -88.95311. GEM has 37.6196810, -88.9529190. The two are about 15 meters apart, so the location is the same.

## Checklist group 3. Status and timeline

Status changes, start and retirement years, planned retirements, Latest Activity.

### G100000403820 / Lincoln Land energy center / GEN1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Capacity (MW) of unit GEN1 (G100000403820) as 638.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `638.0` -> `638.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for August 2026 lists plant 62022, generator GEN1, planned, natural gas fired combined cycle, nameplate 638.4 MW, planned operation June 2030. Status stays pre-construction. No construction start, financing close or cancellation was found. The turbine maker and model are still not found. Latest Activity is left alone because the newest report is from summer 2026.

### G100000403820 / Lincoln Land energy center / GEN1
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Start year of unit GEN1 (G100000403820) as 2030. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `2030` -> `2030`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for August 2026 gives planned operation in June 2030 for generator GEN1.

### G100000403821 / Lincoln Land energy center / GEN2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Capacity (MW) of unit GEN2 (G100000403821) as 638.0. It is still correct. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `638.0` -> `638.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for August 2026 lists plant 62022, generator GEN2, planned, natural gas fired combined cycle, nameplate 638.4 MW, planned operation June 2030. Status stays pre-construction. No construction start, financing close or cancellation was found. The turbine maker and model are still not found. Latest Activity is left alone because the newest report is from summer 2026.

### G100000403821 / Lincoln Land energy center / GEN2
*change to an existing unit; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
**Action:** Leave Start year of unit GEN2 (G100000403821) as 2030. It is still correct. Add the link below to the Start Year Data Source box. Keep the links already there.
- `Start year`: `2030` -> `2030`
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for August 2026 gives planned operation in June 2030 for generator GEN2.

### G100000402476 / Aurora power station / CTG1
*watch item at an existing plant*
- what to watch: The retirement notice was withdrawn, but the units may still close by May 31, 2031 or after the state resource plan in 2028.
- check again by: 2027-06
  - links: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/il-assets-withdrawal-letters.pdf (ok=None, contains_value=None)
- notes: Watch PJM's deactivation page for a new notice from Aurora Generation.

### G100000410074 / Broadwing Energy Center / 1
*question about existing data; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
- about: Start year
- question: Should the start year of Broadwing Energy Center unit 1 move from 2029 to 2030?
- finding: A Power magazine article from October 23, 2025 says commercial operation is targeted for 2030. Earlier company statements pointed to 2029 for steam and power. GEM shows 2029.
- recommendation: Change the start year to 2030, since the newest source gives that target.
  - links: https://www.powermag.com/google-backs-first-u-s-gas-fired-power-plant-with-integrated-ccs-for-data-centers/ (ok=None, contains_value=None)
- notes: The Power magazine article from October 23, 2025 says commercial operation is targeted for 2030. Earlier company statements said steam and power by the end of 2029 and carbon capture by early 2030. GEM shows 2029.

### G100000402260 / Elwood Energy power station / GT5
*question about existing data; checklist rows 21 (Planned retirements searched), 23 (Planned retirement year not in the past)*
- about: Planned retire
- question: Should the 2025 planned retirement year for Elwood Energy power station units GT5, GT6 and GT7 be cleared?
- finding: Dairyland withdrew the retirement notice on May 6, 2026. The EIA-860M table for August 2026 still lists these units as operating.
- recommendation: Clear the planned retirement year of 2025 for units 5, 6 and 7.
  - links: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-withdraw-letter.pdf (ok=None, contains_value=None)
- notes: Dairyland withdrew the retirement notice on May 6, 2026, and the EIA-860M table for August 2026 still lists these units as operating.

### G100000402263 / Elwood Energy power station / GT8
*question about existing data; checklist rows 50 (Other last-minute status changes checked)*
- about: Status
- question: Are units GT8 and GT9 really retired, and who owns them now?
- finding: A June 2026 letter from MPH Elwood LLC to the Illinois EPA says the company bought units 1 to 4 only, on June 1, 2025, and that units 5 to 9 at 24391 South Patterson Road stayed with Elwood Energy LLC. PJM's May 2025 letter said units 8 and 9 would retire on June 1, 2025 if the Hull Street sale closed, but the sale that closed did not include them. The EIA-860M table for August 2026 still lists both as operating, 192 MW each.
- recommendation: Check units 8 and 9 against the next EIA-860M table and PJM's deactivation list, and set them back to operating if they are still running. Do not give them the MPH Elwood owner; they stayed with Elwood Energy LLC, whose units 5 to 7 GEM lists under Dairyland Power Cooperative, so confirm and apply that owner instead.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
  - links: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-revision-8-9.pdf (ok=None, contains_value=None)
  - links: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071 (ok=True, contains_value=True)
- notes: GEM shows GT8 and GT9 as retired with J-POWER USA Development Co Ltd as owner. PJM's May 2025 letter said they would retire on June 1, 2025 if the Hull Street sale closed. The June 2026 letter from MPH Elwood LLC to the Illinois EPA, found in the agency's document library on October 30, 2026, says the sale covered units 1 to 4 only and that units 5 to 9 remained with Elwood Energy LLC. The EIA-860M table for August 2026 lists GT8 and GT9 under plant 69979 as operating, 192 MW each. Dairyland Power Cooperative withdrew the retirement notice for units 5 to 7 on May 6, 2026. No source read for this batch says whether units 8 and 9 were shut down or kept running after June 2025, so both the status and the owner of these two units stay open questions.

### G100001017847 / Joliet 9 Generating Station / Unit 6, timepoint 2
*question about existing data*
- about: Start year
- question: Should the start year of Joliet 9 Generating Station unit 6 stay at 2018?
- finding: The EIA-860M table gives an operating year of 1959 for this generator. GEM's 2018 is the year of the gas conversion.
- recommendation: Leave the start year at 2018.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: The EIA-860M table gives an operating year of 1959 for this generator. GEM's 2018 is the year of the gas conversion, which fits the conversion naming. No change proposed.

### G100000403820 / Lincoln Land energy center / GEN1
*question about existing data; checklist rows 10 (Every unit in development updated, with a Last Updated entry), 50 (Other last-minute status changes checked)*
- about: Status
- question: Should Lincoln Land energy center unit GEN1 stay at pre-construction rather than move to planned?
- finding: The state permit is from July 2022 and was extended twice, according to the existing text. EIA lists both generators as planned, with regulatory approvals not initiated.
- recommendation: Keep the status at pre-construction, since the state permit exists.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: The state permit is from July 2022 per the existing text and was extended twice.

### G100000403820 / Lincoln Land energy center / GEN1
*question about existing data; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
- about: Capacity (MW)
- question: Should the two 638 MW units at Lincoln Land energy center be changed to match the 1,100 MW nominal rating?
- finding: The 2021 project summary from the Illinois Environmental Protection Agency describes a nominal 1,100 MW combined cycle plant. GEM carries two 638 MW units from EIA-860M, which total 1,276 MW. The difference could be gross against net, or duct firing, and no newer document settles it.
- recommendation: Leave the capacity unchanged at 1,276 MW for the two units.
  - links: https://webapps.illinois.gov/EPA/WebSiteApi/api/PublicNotices/GetAirPermitDocument/7738 (ok=True, contains_value=True)
- notes: The 2021 project summary on the Illinois Environmental Protection Agency public notice site describes a nominal 1,100 MW combined cycle plant. GEM carries two units of 638 MW each from the EIA-860M table, which is 1,276 MW. The difference could be gross against net, or duct firing, and no newer document settles it. Capacity is left unchanged.

### G100000403820 / Lincoln Land energy center / GEN1
*watch item at an existing plant; checklist rows 10 (Every unit in development updated, with a Last Updated entry)*
- what to watch: The construction permit expires on January 1, 2027 and the developer has changed, so a cancellation or a new extension is possible.
- check again by: 2027-01
  - links: https://www.springfieldbusinessjournal.com/news/data-center-development-linked-to-power-plant-construction/ (ok=None, contains_value=None)
- notes: Check the Illinois Environmental Protection Agency permit record after January 2027.

### G100000403513 / Marion Plant / 5
*question about existing data; checklist rows 21 (Planned retirements searched)*
- about: Planned retire
- question: Should Marion Plant unit 5 get a planned retirement year?
- finding: No PJM deactivation notice was found, and Marion is in the grid operator MISO, not PJM. The 2021 Illinois law deadline is not a retirement date.
- recommendation: Leave the planned retirement blank, since no deactivation notice was found.
- notes: I did not find a PJM deactivation notice, and Marion is in the grid operator MISO, not PJM. No planned retirement is proposed. The 2021 Illinois law deadline is not a retirement date.

### G100000403457 / NRG Rockford I power station / 1
*watch item at an existing plant*
- what to watch: The state law deadline of December 31, 2029 is paused by the reliability agreement through May 31, 2031, so the planned retirement may return.
- check again by: 2027-06
  - links: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/rockford-withdrawal.pdf (ok=None, contains_value=None)
- notes: Check the PJM deactivation page for a new notice before the 2030 to 2031 capacity auction.

### G100000403459 / NRG Rockford II energy center / GT3
*watch item at an existing plant*
- what to watch: The state law deadline of December 31, 2029 is paused by the reliability agreement through May 31, 2031, so the planned retirement may return.
- check again by: 2027-06
  - links: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/rockford-withdrawal.pdf (ok=None, contains_value=None)
- notes: Check the PJM deactivation page for a new notice before the 2030 to 2031 capacity auction.

### G100000403701 / University Park South power station / UPG1
*watch item at an existing plant*
- what to watch: The owner agreed to run the plant to May 31, 2031 but may file a new retirement notice later.
- check again by: 2027-06
  - links: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/il-assets-withdrawal-letters.pdf (ok=None, contains_value=None)
- notes: Watch PJM's deactivation notices page for a new letter for University Park South.

### G100000403786 / Zion energy center / CTG1
*question about existing data; checklist rows 21 (Planned retirements searched)*
- about: Planned retire
- question: Should Zion energy center units 1, 2 and 3 keep a planned retirement year of 2029?
- finding: Constellation sent PJM a deactivation notice on June 22, 2026, effective December 31, 2029. PJM replied that the plant is needed and asked for operation through May 2031. On July 2, 2026, Constellation said it intends to withdraw the notice, and no formal withdrawal was found.
- recommendation: Do not enter a planned retirement year for units 1, 2 and 3 for now. Recheck the PJM page for the formal withdrawal.
  - links: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/zion-ct1-ct2-ct3-deactivation-notice.pdf (ok=None, contains_value=None)
  - links: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/zion-ct1-ct2-ct3-withdrawal.pdf (ok=None, contains_value=None)
- notes: Constellation sent PJM a deactivation notice on June 22, 2026 for Zion units 1, 2 and 3, effective December 31, 2029, to meet the Illinois Climate and Equitable Jobs Act. PJM replied that the plant is needed and asked for operation through May 2031. On July 2, 2026 Constellation wrote that it intends to withdraw the notice and take part in the capacity auctions for those years. The letter says a formal withdrawal will follow, and I did not find it. So the 2029 date is no longer the owner's plan. Please recheck the PJM page for the formal withdrawal.

### G100000403786 / Zion energy center / CTG1
*watch item at an existing plant*
- what to watch: The owner said it intends to withdraw its 2029 retirement notice but the formal withdrawal is not yet seen.
- check again by: 2026-12
  - links: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/zion-ct1-ct2-ct3-withdrawal.pdf (ok=None, contains_value=None)
- notes: Check the PJM deactivation notices page for a formal withdrawal letter for Zion units 1 to 3.

## Checklist group 4. Conversions

Coal-to-gas and other conversions: unit naming, fuel and technology, replacement links.

### G100001017993 / Joliet 29 Generating Station / Unit 7, timepoint 2
*change to an existing unit; checklist rows 13 (Coal-to-gas conversions have gas fuel and technology)*
**Action:** Leave Conversion/replacement? of unit Unit 7, timepoint 2 (G100001017993) as conversion. It is still correct. Add the link below to the Conversion/replacement Data Source box. Keep the links already there.
- `Conversion/replacement?`: `conversion` -> `conversion`
  - Conversion/replacement Data Source: https://www.power-eng.com/coal/illinois-epa-oks-air-permit-for-joliet-coal-to-gas-conversion/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: A Power Engineering article from October 2015 says the Illinois EPA issued a permit for NRG to convert Units 6 to 8 at the Joliet plant from coal to natural gas, and that Units 7 and 8 are part of Joliet 29. It describes the plan, not the finished conversion. The EIA table for August 2026 shows both units burning natural gas.

### G100001017949 / Joliet 29 Generating Station / Unit 8, timepoint 2
*change to an existing unit; checklist rows 13 (Coal-to-gas conversions have gas fuel and technology)*
**Action:** Leave Conversion/replacement? of unit Unit 8, timepoint 2 (G100001017949) as conversion. It is still correct. Add the link below to the Conversion/replacement Data Source box. Keep the links already there.
- `Conversion/replacement?`: `conversion` -> `conversion`
  - Conversion/replacement Data Source: https://www.power-eng.com/coal/illinois-epa-oks-air-permit-for-joliet-coal-to-gas-conversion/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: A Power Engineering article from October 2015 says the Illinois EPA issued a permit for NRG to convert Units 6 to 8 at the Joliet plant from coal to natural gas, and that Units 7 and 8 are part of Joliet 29. It describes the plan, not the finished conversion. The EIA table for August 2026 shows both units burning natural gas.

### G100001017847 / Joliet 9 Generating Station / Unit 6, timepoint 2
*change to an existing unit; checklist rows 13 (Coal-to-gas conversions have gas fuel and technology)*
**Action:** Leave Conversion/replacement? of unit Unit 6, timepoint 2 (G100001017847) as conversion. It is still correct. Add the link below to the Conversion/replacement Data Source box. Keep the links already there.
- `Conversion/replacement?`: `conversion` -> `conversion`
  - Conversion/replacement Data Source: https://www.power-eng.com/coal/illinois-epa-oks-air-permit-for-joliet-coal-to-gas-conversion/ (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: A Power Engineering article from October 2015 says the Illinois EPA issued a final air construction permit for NRG Energy to convert the three coal-fired units 6 to 8 at the Joliet plant to burn natural gas. So unit 6 is a conversion.

### G100000409601 / Tate & Lyle Decatur cogeneration power station / GEN1
*question about existing data; checklist rows 13 (Coal-to-gas conversions have gas fuel and technology)*
- about: Fuel
- question: Should coal be removed from the fuel list of Tate & Lyle Decatur cogeneration power station unit GEN1?
- finding: The EIA table lists only natural gas for this generator. A 2021 press release says the last coal system at Decatur was decommissioned.
- recommendation: Remove coal from the fuel list and keep natural gas.
  - links: https://www.tateandlyle.com/news/tate-lyle-delivers-its-commitment-eliminate-use-coal-all-its-operations (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: The EIA table lists only natural gas for this generator, and the 2021 press release says the last coal system at Decatur was decommissioned. The EIA table is the source here, so I left Fuel unchanged.

## Checklist group 6. Owners and entities

Owner, operator and parent changes, and new owners or operators to create.

### G100001017993 / Joliet 29 Generating Station / Unit 7, timepoint 2
*change to an existing unit*
**Action:** Leave Owner(s) of unit Unit 7, timepoint 2 (G100001017993) as Midwest Generation EME LLC [100%]. It is still correct. Add the link below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Midwest Generation EME LLC [100%]` -> `Midwest Generation EME LLC [100%]`
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=False)
- confidence: medium (independent: False)
- notes: The EIA table for August 2026 lists plant 384, Joliet 29, generator 7, under the owner name Midwest Generations EME LLC. That is a spelling variant of GEM's owner name. The table does not give a share. I could not find a document that states the coordinates or says whether carbon capture is attached. See the questions for details.

### G100001017949 / Joliet 29 Generating Station / Unit 8, timepoint 2
*change to an existing unit*
**Action:** Leave Owner(s) of unit Unit 8, timepoint 2 (G100001017949) as Midwest Generation EME LLC [100%]. It is still correct. Add the link below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Midwest Generation EME LLC [100%]` -> `Midwest Generation EME LLC [100%]`
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=False)
- confidence: medium (independent: False)
- notes: The EIA table for August 2026 lists plant 384, Joliet 29, generator 8, under the owner name Midwest Generations EME LLC. That is a spelling variant of GEM's owner name. The table does not give a share. I could not find a document that states the coordinates or says whether carbon capture is attached. See the questions for details.

### G100001017847 / Joliet 9 Generating Station / Unit 6, timepoint 2
*change to an existing unit*
**Action:** Leave Owner(s) of unit Unit 6, timepoint 2 (G100001017847) as Midwest Generation EME LLC [100%]. It is still correct. Add the link below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Midwest Generation EME LLC [100%]` -> `Midwest Generation EME LLC [100%]`
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The EIA-860M table for August 2026 lists the owner of Joliet 9, generator 6, as Midwest Generations EME LLC. The spelling has an extra s, but it is clearly the same company. The table names one owner and gives no share, so the 100 percent is implied. I read the name in the downloaded file. The EIA-860M table for August 2026 lists generator 6 as retired in June 2023, 360.4 MW, natural gas steam turbine, operating since June 1959. That matches GEM's status, capacity and retired year. I found no document that states a carbon capture value for this unit.

### G100000403513 / Marion Plant / 5
*change to an existing unit*
**Action:** Leave Owner(s) of all 2 units of Marion Plant as Southern Illinois Power Cooperative Inc [100%]. It is still correct. Add the link below to the Owners Data Source box on each unit. Keep the links already there.
- `Owner(s)`: `Southern Illinois Power Cooperative Inc [100%]` -> `Southern Illinois Power Cooperative Inc [100%]`
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: The EIA-860M table for August 2026 names Southern Illinois Power Coop as the entity for plant 976. This matches GEM's owner. The table does not give a share, so the share is not independently shown.

### Elwood Energy power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Dairyland Power Cooperative (owner); lookup: Found. The name appears on 10 units in the United States. Reuse the existing entity.

### Elwood Energy power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Hull Street Energy (parent); lookup: Local lookup found nothing. entity_lookup --pg found Hull Street Energy, entity ID 100000001233, on 2026-10-30. Existing entity; use it as the parent of MPH Elwood.

### Elwood Energy power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: MPH Elwood (owner); lookup: Local lookup found nothing and entity_lookup --pg found no MPH Elwood on 2026-10-30. New entity, the buyer of Elwood units 1 to 4 named in its June 2026 letter to the Illinois EPA. The entity system holds Hull Street's other project companies under names such as MPH Bastrop Peakers and MPH Energy Rockaway Peaking Facilities, so the name follows that pattern. Parent: Hull Street Energy, entity 100000001233.

### G100000402197 / Grand Tower energy center / CC01
*question about existing data; checklist rows 19 (Missing or unknown owner searched)*
- about: attribution
- question: Should Mainline Generation LLC stay as the owner of Grand Tower energy center unit CC01?
- finding: EIA still lists Mainline Generation LLC as the owner. The Daily Egyptian reports that Perdomo Worldwide now owns the site, but no sale date or closing was found.
- recommendation: Keep Mainline Generation LLC as the owner, and find the sale record before changing it.
  - links: https://dailyegyptian.com/123274/uncategorized/grand-tower-power-plant-under-redevelopment-many-expect-it-to-become-a-data-center/ (ok=None, contains_value=None)
- notes: Mainline Generation LLC is still the owner in the EIA table.

### Joliet 29 Generating Station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Midwest Generation EME LLC (owner); lookup: Entity midwest generation eme llc appears on 18 units in the United States. Reuse the existing entity.

### Joliet 9 Generating Station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Midwest Generation EME LLC (owner); lookup: Not run. The owner is unchanged from GEM's current value.

### Lee energy facility
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Hull Street Energy (owner); lookup: Local lookup found nothing. The query against the entity system found that Hull Street Energy exists with 2 matches. Reuse the existing entity.

### G100000402277 / Lee energy facility / CT1
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional))*
- about: Owner(s)
- question: Should the owner of Lee energy facility unit CT1 change from Rockland Capital to Hull Street Energy?
- finding: POWER magazine and Energy Monitor both report that Hull Street Energy completed its purchase of the Lee County Generating Station from Rockland Capital on August 26, 2026. Both appear to rest on one Hull Street press release. Neither names the specific company that holds the plant.
- recommendation: Confirm the exact company that holds the plant, then change the owner from Rockland Capital to that company.
  - links: https://www.powermag.com/hull-street-acquires-two-pjm-based-power-stations-from-rockland-capital/ (ok=None, contains_value=None)
  - links: https://www.energymonitor.ai/news/hull-street-energy-acquires-plants-pjm/ (ok=None, contains_value=None)
- notes: A POWER magazine article says Hull Street Energy announced on August 26, 2026 that it had completed the purchase of the Lee County Generating Station from Rockland Capital. An Energy Monitor article from August 27, 2026 says the same. Both appear to rest on one Hull Street press release, so I count them as one source. Neither names the specific company that holds the plant, only Hull Street Energy and its managed funds. The PJM deactivation notices page was checked and has no notice for this plant. The one Lee entry there is Lee DeKalb, a different plant.

### G100000403820 / Lincoln Land energy center / GEN1
*question about existing data; checklist rows 19 (Missing or unknown owner searched)*
- about: attribution
- question: Should Lincoln Land Energy Center LLC stay as the owner of Lincoln Land energy center unit GEN1?
- finding: GEM shows Lincoln Land Energy Center LLC as the owner. No closed sale document was found. An article says Kindle Energy is the owner and developer, but development control has moved back to EmberClear.
- recommendation: Keep Lincoln Land Energy Center LLC as the owner until a closed sale document is found.
  - links: https://www.springfieldbusinessjournal.com/news/data-center-development-linked-to-power-plant-construction/ (ok=None, contains_value=None)
- notes: GEM shows Lincoln Land Energy Center LLC as the owner. I did not find a closed sale document. The owner does not change.

### Marion Plant
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Southern Illinois Power Cooperative (owner); lookup: Existing owner already in GEM; no new entity needed.

### Marquis Solar power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Marquis Solar LLC (owner); lookup: entity_lookup --pg found no match on 2026-10-30. New entity. No parent named.

### Ogle County Hub power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Ogle County Hub LLC (owner); lookup: entity_lookup --pg found no match on 2026-10-30. New entity. Parent is Constellation Energy, entity 100001000208, which already exists. Two Federal Energy Regulatory Commission reports by Constellation Energy Corporation (April 15 and July 20, 2026) list this company as one it controls.
  - Owners Data Source: https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20260721-5282 (ok=None, contains_value=None)
  - Owners Data Source: https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20260416-5230 (ok=None, contains_value=None)

### Prairie Pulse power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Prairie Pulse Project LLC (owner); lookup: entity_lookup --pg found no match on 2026-10-30. New entity. Parent is Constellation Energy, entity 100001000208, which already exists. Two Federal Energy Regulatory Commission reports by Constellation Energy Corporation (April 15 and July 20, 2026) list this company as one it controls.
  - Owners Data Source: https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20260721-5282 (ok=None, contains_value=None)
  - Owners Data Source: https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20260416-5230 (ok=None, contains_value=None)

### Tilton Energy Center
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Tilton Energy LLC (owner); lookup: Local lookup found nothing and entity_lookup --pg found no Tilton Energy on 2026-10-30. New entity, the project company named as the source in the Illinois EPA permit 00050017 and as the owner in the EIA-860M table for September 2026. Parent: Earthrise Energy, entity 100000002885.

### Tilton Energy Center
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Earthrise Energy (parent); lookup: Found in the GEM entity system as entity 100000002885 on 2026-10-30. POWER Magazine's September 8, 2022 article says Earthrise Energy bought the Tilton plant from Rockland Capital in February 2022.

### Will County Facility power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Will County Facility LLC (owner); lookup: entity_lookup --pg found no match on 2026-10-30. New entity. Parent is Constellation Energy, entity 100001000208, which already exists. Two Federal Energy Regulatory Commission reports by Constellation Energy Corporation (April 15 and July 20, 2026) list this company as one it controls.
  - Owners Data Source: https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20260721-5282 (ok=None, contains_value=None)
  - Owners Data Source: https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20260416-5230 (ok=None, contains_value=None)

### Zion energy center
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Zion Energy LLC (owner); lookup: Entity zion energy llc appears on 3 units in the United States. Reuse the existing entity.

### Zion energy center
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Constellation Energy Generation LLC (parent); lookup: Local lookup found nothing for Constellation Energy or Constellation Energy Generation. Not checked against the entity system with the database option.

### G100000403786 / Zion energy center / CTG1
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional))*
- about: Owner(s)
- question: Should Constellation Energy Generation LLC be added as the parent of Zion Energy LLC?
- finding: Constellation's June 2026 letter to PJM says Constellation Energy Generation, LLC is the upstream owner of Zion Energy LLC. EIA still lists Zion Energy LLC as the owner, so the owning entity did not change. No entity named Constellation Energy or Constellation Energy Generation was found in the local export.
- recommendation: Keep Zion Energy LLC as owner at 100 percent, and look up Constellation Energy Generation LLC in the entity system as the parent.
  - links: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/zion-ct1-ct2-ct3-deactivation-notice.pdf (ok=None, contains_value=None)
- notes: Constellation's June 2026 letter to PJM says Constellation Energy Generation, LLC is the upstream owner of Zion Energy LLC, which owns and operates the plant. The EIA table for August 2026 still lists Zion Energy LLC as the owner. So the owning entity did not change. Only the parent changed after the Calpine purchase closed on January 7, 2026. The parent is a computed field, so I did not report it as a value. The entity lookup found no entity named Constellation Energy or Constellation Energy Generation in the local export, so the parent entity may need to be checked in the entity system.

## Checklist group 7. IDs, IRPs and data centers

United States only: EIA and other IDs, utility resource plans, data center power (gas or diesel, routine or backup; a backup engine fleet counts and is added at the summed nameplate threshold).

### G100000402256 / Elwood Energy power station / GT1
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** Set Status Detail of unit GT1 (G100000402256) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

Elwood Energy told PJM in May 2024 that it would retire all nine units by June 1, 2025, and in March 2025 asked to extend that to June 1, 2026. PJM letters in 2025 said Hull Street Energy would buy units 1 to 4, 8 and 9. The sale that closed on June 1, 2025 covered units 1 to 4 only, to MPH Elwood LLC, a Hull Street Energy company, which told the Illinois EPA in June 2026 that the four units permanently ceased operation on June 1, 2026. The EIA-860M table for August 2026 lists this unit as retired in June 2026.

https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf
https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071
- `Status Detail`: `` -> `Elwood Energy told PJM in May 2024 that it would retire all nine units by June 1, 2025, and in March 2025 asked to extend that to June 1, 2026. PJM letters in 2025 said Hull Street Energy would buy units 1 to 4, 8 and 9. The sale that closed on June 1, 2025 covered units 1 to 4 only, to MPH Elwood LLC, a Hull Street Energy company, which told the Illinois EPA in June 2026 that the four units permanently ceased operation on June 1, 2026. The EIA-860M table for August 2026 lists this unit as retired in June 2026.

https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf
https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071`
  - Status Detail: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf (ok=True, contains_value=True)
  - Status Detail: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071 (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: The PJM extension letter from March 2025 asks for a new deactivation date of June 1, 2026 for all nine units. The retirement month comes from the EIA table, which is cited under the status. The June 2026 letter from MPH Elwood LLC to the Illinois EPA gives the purchase date, June 1, 2025, and the date the four units permanently ceased operation, June 1, 2026.

### G100000402257 / Elwood Energy power station / GT2
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** Set Status Detail of unit GT2 (G100000402257) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

Elwood Energy told PJM in May 2024 that it would retire all nine units by June 1, 2025, and in March 2025 asked to extend that to June 1, 2026. PJM letters in 2025 said Hull Street Energy would buy units 1 to 4, 8 and 9. The sale that closed on June 1, 2025 covered units 1 to 4 only, to MPH Elwood LLC, a Hull Street Energy company, which told the Illinois EPA in June 2026 that the four units permanently ceased operation on June 1, 2026. The EIA-860M table for August 2026 lists this unit as retired in June 2026.

https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf
https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071
- `Status Detail`: `` -> `Elwood Energy told PJM in May 2024 that it would retire all nine units by June 1, 2025, and in March 2025 asked to extend that to June 1, 2026. PJM letters in 2025 said Hull Street Energy would buy units 1 to 4, 8 and 9. The sale that closed on June 1, 2025 covered units 1 to 4 only, to MPH Elwood LLC, a Hull Street Energy company, which told the Illinois EPA in June 2026 that the four units permanently ceased operation on June 1, 2026. The EIA-860M table for August 2026 lists this unit as retired in June 2026.

https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf
https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071`
  - Status Detail: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf (ok=True, contains_value=True)
  - Status Detail: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071 (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: The PJM extension letter from March 2025 asks for a new deactivation date of June 1, 2026 for all nine units. The retirement month comes from the EIA table, which is cited under the status. The June 2026 letter from MPH Elwood LLC to the Illinois EPA gives the purchase date, June 1, 2025, and the date the four units permanently ceased operation, June 1, 2026.

### G100000402258 / Elwood Energy power station / GT3
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** Set Status Detail of unit GT3 (G100000402258) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

Elwood Energy told PJM in May 2024 that it would retire all nine units by June 1, 2025, and in March 2025 asked to extend that to June 1, 2026. PJM letters in 2025 said Hull Street Energy would buy units 1 to 4, 8 and 9. The sale that closed on June 1, 2025 covered units 1 to 4 only, to MPH Elwood LLC, a Hull Street Energy company, which told the Illinois EPA in June 2026 that the four units permanently ceased operation on June 1, 2026. The EIA-860M table for August 2026 lists this unit as retired in May 2026.

https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf
https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071
- `Status Detail`: `` -> `Elwood Energy told PJM in May 2024 that it would retire all nine units by June 1, 2025, and in March 2025 asked to extend that to June 1, 2026. PJM letters in 2025 said Hull Street Energy would buy units 1 to 4, 8 and 9. The sale that closed on June 1, 2025 covered units 1 to 4 only, to MPH Elwood LLC, a Hull Street Energy company, which told the Illinois EPA in June 2026 that the four units permanently ceased operation on June 1, 2026. The EIA-860M table for August 2026 lists this unit as retired in May 2026.

https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf
https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071`
  - Status Detail: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf (ok=True, contains_value=True)
  - Status Detail: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071 (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: The PJM extension letter from March 2025 asks for a new deactivation date of June 1, 2026 for all nine units. The retirement month comes from the EIA table, which is cited under the status. The June 2026 letter from MPH Elwood LLC to the Illinois EPA gives the purchase date, June 1, 2025, and the date the four units permanently ceased operation, June 1, 2026.

### G100000402259 / Elwood Energy power station / GT4
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** Set Status Detail of unit GT4 (G100000402259) to the entry below. The box is empty now. The source links are part of the entry, one per line. Do not add them to the Status Data Source box.

Elwood Energy told PJM in May 2024 that it would retire all nine units by June 1, 2025, and in March 2025 asked to extend that to June 1, 2026. PJM letters in 2025 said Hull Street Energy would buy units 1 to 4, 8 and 9. The sale that closed on June 1, 2025 covered units 1 to 4 only, to MPH Elwood LLC, a Hull Street Energy company, which told the Illinois EPA in June 2026 that the four units permanently ceased operation on June 1, 2026. The EIA-860M table for August 2026 lists this unit as retired in May 2026.

https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf
https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071
- `Status Detail`: `` -> `Elwood Energy told PJM in May 2024 that it would retire all nine units by June 1, 2025, and in March 2025 asked to extend that to June 1, 2026. PJM letters in 2025 said Hull Street Energy would buy units 1 to 4, 8 and 9. The sale that closed on June 1, 2025 covered units 1 to 4 only, to MPH Elwood LLC, a Hull Street Energy company, which told the Illinois EPA in June 2026 that the four units permanently ceased operation on June 1, 2026. The EIA-860M table for August 2026 lists this unit as retired in May 2026.

https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf
https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071`
  - Status Detail: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/elwood-deactivation-extension.pdf (ok=True, contains_value=True)
  - Status Detail: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002721348?dwdocid=1518071 (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: The PJM extension letter from March 2025 asks for a new deactivation date of June 1, 2026 for all nine units. The retirement month comes from the EIA table, which is cited under the status. The June 2026 letter from MPH Elwood LLC to the Illinois EPA gives the purchase date, June 1, 2025, and the date the four units permanently ceased operation, June 1, 2026.

### G100001101466 / Marquis Solar Putnam County gas power station / 1
*change to an existing unit; checklist rows 8 (No blanks for fuel, status, technology, country, coordinates, accuracy, owner), 10 (Every unit in development updated, with a Last Updated entry), 17 (Unknown technology rechecked), 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Set Technology of unit 1 (G100001101466) to unknown. It now says gas turbine. Add the link below to the Technology Data Source box; it shows the request lists gas with no turbine type.
- `Turbine/Engine Technology`: `unknown` -> `unknown`
  - Turbine/Engine Technology Data Source: https://www.interconnection.fyi/project/pjm-c01-2036 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: PJM's full queue file, downloaded October 21, 2026, lists request C01-2036 with fuel Natural Gas and no turbine type, and the interconnection.fyi page at https://www.interconnection.fyi/project/pjm-c01-2036 gives only Gas. I searched for the turbine or engine design on November 7, 2026, and found none. Places searched: PJM's full queue file for request C01-2036, which gives only Natural Gas; PJM's own page for the request; the interconnection.fyi page for C01-2036, which gives only Gas; the Illinois EPA air permit records, which hold no permit or application for this project; and web and news searches for Marquis Solar, for Marquis Solar LLC and for gas plant proposals in Putnam County, which found nothing about this project. The county board records were not opened for this check. The Illinois EPA records do hold a 2021 permit for Marquis Power LLC at the same Hennepin site, but it covers a small combined heat and power plant with two gas boilers and a steam turbine for the ethanol complex, not this 1,150 megawatt project. The database has gas turbine, and its Technology Data Source is PJM's page for the request at https://www.pjm.com/m/ProjectTransition/SISReportDetails?queueNumber=C01-2036, which gives no turbine type, so nothing supports gas turbine. Unknown is the honest value until a filing names the turbines.

### G100001101467 / Prairie Pulse power station / 1
*change to an existing unit; checklist rows 8 (No blanks for fuel, status, technology, country, coordinates, accuracy, owner), 10 (Every unit in development updated, with a Last Updated entry), 17 (Unknown technology rechecked), 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Set Technology of unit 1 (G100001101467) to unknown. It is now blank. Add the link below to the Technology Data Source box; it shows the request lists gas with no turbine type.
- `Turbine/Engine Technology`: `unknown` -> `unknown`
  - Turbine/Engine Technology Data Source: https://www.interconnection.fyi/project/pjm-c01-1571 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: PJM's full queue file, downloaded October 21, 2026, lists request C01-1571 with fuel Natural Gas and no turbine type, and the interconnection.fyi page at https://www.interconnection.fyi/project/pjm-c01-1571 gives only Gas. I searched for the turbine or engine design on November 7, 2026, and found none. Places searched: PJM's full queue file for request C01-1571, which gives only Natural Gas; PJM's own page for the request; the interconnection.fyi page for C01-1571, which gives only Gas; the Illinois EPA air permit records, which hold no permit or application for this project; and web and news searches for Prairie Pulse, for Prairie Pulse Project LLC and for gas plant proposals in LaSalle County, which found nothing about this project. The county board records were not opened for this check. The Technology box is blank, and the web form reports a blank Technology as required for a gas unit. Unknown is the honest value until a filing names the turbines.

### G100001101587 / Will County Facility power station / 1
*change to an existing unit; checklist rows 8 (No blanks for fuel, status, technology, country, coordinates, accuracy, owner), 10 (Every unit in development updated, with a Last Updated entry), 17 (Unknown technology rechecked), 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Set Technology of unit 1 (G100001101587) to unknown. It now says gas turbine. Add the link below to the Technology Data Source box; it shows the request lists gas with no turbine type.
- `Turbine/Engine Technology`: `unknown` -> `unknown`
  - Turbine/Engine Technology Data Source: https://www.interconnection.fyi/project/pjm-c01-1569 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: PJM's full queue file, downloaded October 21, 2026, lists request C01-1569 with fuel Natural Gas and no turbine type, and the interconnection.fyi page at https://www.interconnection.fyi/project/pjm-c01-1569 gives only Gas. I searched for the turbine or engine design on November 7, 2026, and found none. Places searched: PJM's full queue file for request C01-1569, which gives only Natural Gas; PJM's own page for the request; the interconnection.fyi page for C01-1569, which gives only Gas; the Illinois EPA air permit records, which hold no permit or application for this project; and web and news searches for Will County Facility, for Will County Facility LLC and for gas plant proposals in Will County, which found nothing about this project. The county board records were not opened for this check. The database has gas turbine with no Technology Data Source, so the web form flags it. Unknown is the honest value until a filing names the turbines.

### G100001101587 / Will County Facility power station / 1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Keep the fuel as it is. Add the 2 links below to the Fuel Data Source box of unit 1 (G100001101587). The box now holds PJM's page for request C01-2036, which is the Marquis Solar plant in Putnam County, not this one.
- `Fuel`: `fossil gas: natural gas` -> `fossil gas: natural gas`
  - Fuel Data Source: https://www.pjm.com/m/ProjectTransition/SISReportDetails?queueNumber=C01-1569 (ok=True, contains_value=False)
  - Fuel Data Source: https://www.interconnection.fyi/project/pjm-c01-1569 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Fuel Data Source box of Will County cites PJM's page for request C01-2036. That request is Marquis Solar LLC in Putnam County. Will County's own request is C01-1569 at the Braidwood 345 kV switchyard, which PJM's full queue file, downloaded October 21, 2026, lists as 346 MW of Natural Gas from Will County Facility LLC. The interconnection.fyi page for C01-1569 gives the same. Links are never removed by the researcher, so the wrong link stays until a person takes it out; a question asks for that.

### G100001101587 / Will County Facility power station / 1
*change to an existing unit; checklist rows 25 (Location data for every entry), 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Keep the location as it is. Add the 2 links below to the Location Data Source box of unit 1 (G100001101587). The box now holds PJM's page for request C01-2036, which is the Marquis Solar plant in Putnam County, not this one.
- `Latitude`: `41.2477000` -> `41.24770`
- `Longitude`: `-88.2280000` -> `-88.22800`
- `Location accuracy`: `approximate` -> `approximate`
- location now: 41.2477000, -88.2280000 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=41.24770,-88.22800&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=41.24770,-88.22800)
- location proposed: 41.24770, -88.22800 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=41.24770,-88.22800&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=41.24770,-88.22800)
- method: taken from a dataset point
  - Location Data Source: https://www.pjm.com/m/ProjectTransition/SISReportDetails?queueNumber=C01-1569 (ok=True, contains_value=True)
  - Location Data Source: https://www.interconnection.fyi/project/pjm-c01-1569 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Location Data Source box of Will County cites PJM's page for request C01-2036. That request is Marquis Solar LLC in Putnam County. Will County's own request is C01-1569 at the Braidwood 345 kV switchyard, which PJM's full queue file, downloaded October 21, 2026, lists as 346 MW of Natural Gas from Will County Facility LLC. The interconnection.fyi page for C01-1569 gives the same. Links are never removed by the researcher, so the wrong link stays until a person takes it out; a question asks for that.

### Tilton Energy Center
*new plant; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
**Action:** Create the Tilton Energy Center in Vermilion County, Illinois, city Tilton, then add the unit below. Set the owner to Tilton Energy LLC at 100 percent as a new company, with Earthrise Energy (entity 100000002885) as its parent. Enter latitude 40.1061 and longitude -87.6538 with location accuracy exact, and put the Illinois EPA permit, the EIA-860M table and the Google Maps link in the Location Data Source box. Type EIA: 7760 into the Other IDs (location) box. Leave the operator blank.
- `State/Province`: `` -> `Illinois`
- `Local area (taluk, county)`: `` -> `Vermilion`
- `City`: `` -> `Tilton`
- `Owner(s)`: `` -> `Tilton Energy LLC [100%]`
- `Latitude`: `` -> `40.1061`
- `Longitude`: `` -> `-87.6538`
- `Location accuracy`: `` -> `exact`
- unit GT1-GT4 `Capacity (MW)`: `188`
- unit GT1-GT4 `Number Of Engines`: `4`
- unit GT1-GT4 `Capacity Per Engine`: `47`
- unit GT1-GT4 `Fuel`: `fossil gas: natural gas`
- unit GT1-GT4 `Status`: `operating`
- unit GT1-GT4 `Start year`: `1999`
- unit GT1-GT4 `Turbine/Engine Technology`: `gas turbine`
- unit GT1-GT4 `Equipment Manufacturer/Model`: `GE LM6000`
- unit GT1-GT4 milestone `operating`: June 1999 (https://www.eia.gov/electricity/data/eia860m/xls/september_generator2026.xlsx)
- location now: none in GEM
- location proposed: 40.1061, -87.6538 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=40.10610,-87.65380&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=40.10610,-87.65380)
- method: satellite
  - Location Data Source: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170000153526?dwdocid=1353998 (ok=True, contains_value=True)
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/september_generator2026.xlsx (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=40.10612,-87.65382 (ok=True, contains_value=True)
  - Owners Data Source: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170000153526?dwdocid=1353998 (ok=True, contains_value=True)
  - Owners Data Source: https://www.powermag.com/two-illinois-gas-power-plants-acquired-by-public-benefit-corporation-earthrise-energy (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/september_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: The Tilton Energy Center is an operating 188 MW gas peaking plant at 80 West First Street in Tilton, Vermilion County, Illinois, that is missing from GEM. The EIA-860M table for September 2026 lists it as plant 7760, Tilton Energy LLC, with four 47 MW natural gas turbines in service since June 1999. The Illinois EPA Clean Air Act permit 00050017, issued April 30, 2019 and revised February 15, 2022, names Tilton Energy, LLC as the source and lists four 47 MW natural gas combustion turbines built in May and June 1999 with water injection. An October 2011 stack test report filed with the Illinois EPA says the four turbines are identical General Electric LM-6000 simple cycle machines. Aeroderivative turbines installed together are one GEM unit, so the four turbines are entered as one unit with four engines of 47 MW each, 188 MW in total. Published totals vary: Dynegy's 2000 filing with the Securities and Exchange Commission says 176 MW, Rockland Capital's July 2017 sale release says 180 MW, and POWER Magazine's September 2022 article says 184 MW. The nameplate figure of 47 MW per turbine from the permit and the EIA table is used. History: Illinois Power leased the turbines in 1999 and subleased them to Dynegy Midwest Generation, Dynegy bought them in 2004, Rockland Capital acquired the plant in 2014 or 2015 and sold it in July 2017 to a Carlyle Group fund, and Earthrise Energy bought it from Rockland Capital in February 2022, according to POWER Magazine. The owner is Tilton Energy LLC at 100 percent. It is not in GEM's company list, so it is a new company record. Earthrise Energy is already in GEM's company list as entity 100000002885 and is the parent. The operator is not filled in. The only page naming an operator is the company's own website, which is a lead and not a citation. The location is exact. The EIA-860M point, 40.10612, -87.65382, lands on the four turbine packages beside the switchyard in satellite imagery: https://www.google.com/maps/search/?api=1&query=40.10612,-87.65382. Checked for duplicates on October 30, 2026 against the full GEM export by name, by county and by distance. No GEM plant matches. Not found: a published retirement plan, a current capacity market or interconnection filing, and a document naming the operator.

### Alsey Generating Station
*watch item, new to the tracker; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: Prairie Power's Alsey plant in Scott County has six gas turbines that total 169 MW, but no single unit reaches 50 MW. The largest, a GE LM6000 PC Sprint added in 2016, is 48 MW in the EIA-860M table and 45 MW on the owner's own page, though the state air permit calls it nominal 50 MW.
- check again by: 2027-10
- notes: The EIA-860M table for September 2026 lists plant 7818, Prairie Power Inc, at 331 Campbell Road, Alsey, Scott County, with six operating natural gas turbines of 30, 30, 20, 20, 25 and 48 MW. Five date from 1999 and the sixth from December 2016. Prairie Power's own portfolio page at https://www.ppi.coop/about/assets/ says the plant has six units, five in service since June 1999 and a sixth added in 2017, a simple cycle 45 MW GE LM6000 PC Sprint, for 169 MW in all. Prairie Power's February 15, 2016 release at https://www.ppi.coop/prairie-power-inc-awards-proenergy-services-llc-electric-generation-epc-project/ describes the addition as a 42 MW GE LM6000 PC Sprint and names the older machines as three Westinghouse W251 turbines and two GE LM2500 turbines. The Illinois EPA Clean Air Act permit 01050083 at https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170000148169?dwdocid=1352176 names the plant and Prairie Power and, in section 4.2, calls the sixth turbine ACT 6, nominal 50 MW at 467 million Btu per hour. How the threshold applies: the three Westinghouse W251 machines are frame turbines and count one per unit, each under 50 MW. The two LM2500 turbines are aeroderivative machines installed together in 1999 and would be one unit of 40 MW. The LM6000 was installed on its own in 2016 and is one unit of 48 MW by the EIA nameplate. So no unit reaches 50 MW and the plant is not added. The LM6000 is a close call. The permit's nominal 50 MW rating would put it at the threshold, while the EIA nameplate of 48 MW, the owner's 45 MW figure and the 42 MW figure in the award release all fall short. The EIA nameplate is used. Check again in a year for any uprate or added unit. The owner, Prairie Power Inc, is already in GEM's company list as entity 100001001384. On December 10, 2026 I tried the Scott County board and zoning records and the Village of Alsey records. None of the county or village sites answered, and searches found no Scott County, Illinois planning or zoning record of an added unit, an uprate or a rezoning at the plant. A person should ask the Scott County clerk for board minutes since 2016.

### Elgin energy center
*question about existing data; checklist rows 8 (No blanks for fuel, status, technology, country, coordinates, accuracy, owner), 19 (Missing or unknown owner searched), 34 (US IRPs tab updated for the state (US only)), 37 (IRP box ticked on every IRP project (US only))*
- about: Owner(s)
- question: Should the owner of Elgin energy center change from Middle River Power LLC to Dairyland Power Cooperative?
- finding: A Dairyland press release of November 3, 2025 says Dairyland bought the Elgin Energy Center and the Rocky Road facility from Avenue Capital Group, and that Middle River Power operated them for Avenue. Dairyland's 2025 annual report lists both as gas plants it owns (Elgin 483 MW, Rocky Road 334 MW). GEM still names Middle River Power LLC as owner.
- recommendation: Set the Owner(s) of Elgin energy center to Dairyland Power Cooperative at 100 percent, using the entity that already exists for Elwood, and cite the November 3, 2025 release and the 2025 annual report. Keep Middle River Power LLC as the operator only if a source still shows it operating the plant.
  - links: https://www.wisbusiness.com/wp-content/uploads/2025/11/Dairyland-Power-Plant-Acquisition-Announcement.pdf (ok=True, contains_value=True)
  - links: https://dairylandpower.com/dairyland-announces-acquisition-natural-gas-assets-illinois (ok=True, contains_value=True)
  - links: https://dairylandpower.com/sites/default/files/PDFs/Annual%20Reports/DPC_AnnualReport2025-WEB.pdf (ok=True, contains_value=True)
- notes: The release (a Dairyland and Avenue Capital press release dated November 3, 2025, second paragraph) reads that Dairyland purchased Elgin Energy Center in Elgin and the Rocky Road facility in East Dundee from Avenue Capital Group. The annual report (PDF page 29, note on energy contracts) says Elgin is a 483 MW natural gas fired station in Elgin, Illinois and Rocky Road is a 334 MW natural gas fired station. Units in GEM are CT01 to CT04 (135 MW each). The sale closed in 2025 per the annual report. Capacity in GEM was not changed by this question.

### Goose Creek energy center
*question about existing data; checklist rows 21 (Planned retirements searched), 34 (US IRPs tab updated for the state (US only)), 37 (IRP box ticked on every IRP project (US only))*
- about: Planned retire
- question: Should Goose Creek, Kinmundy, Pinckneyville and Raccoon Creek get a planned retirement year of 2039?
- finding: Ameren Missouri's 2026 plan assumes all its Illinois combustion turbines other than Venice retire by the end of 2039 because of the Illinois climate law. GEM shows these four plants as operating with no planned retirement year.
- recommendation: Add a planned retirement year of 2039 to the units at Goose Creek (L100000402336), Kinmundy (L100000402337), Pinckneyville (L100000402340) and Raccoon Creek (L100000402341), citing chapter 4 page 1 of the plan, and say in the note that it is the owner's modeling assumption subject to unit by unit review.
  - links: https://www.ameren.com/-/media/files/our-company/irp/2026/ch4.ashx (ok=True, contains_value=True)
  - links: https://www.ameren.com/-/media/files/our-company/irp/2026/ch5.ashx (ok=True, contains_value=True)
- notes: Chapter 4 page 1 says the baseline includes retiring 'all its CTGs in Illinois by the end of 2039', and chapter 5 page 10 repeats it for 'all other Ameren Missouri CTGs in Illinois'. The plan calls it an assumption, so the Notes line should say that. The statute gives each unit its own deadline, so check the Illinois EPA unit list before the review page is published.

### G100000402197 / Grand Tower energy center / CC01
*question about existing data; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 50 (Other last-minute status changes checked)*
- about: Status
- question: Should Grand Tower energy center unit CC01 move from mothballed to retired?
- finding: The Daily Egyptian reports that the owner changed to Perdomo Worldwide, but no sale date or closing was found. EIA gives an April 2024 retirement. A second article shows demolition but gives no retirement year.
- recommendation: Change the status from mothballed to retired, using the April 2024 retirement date from EIA.
  - links: https://dailyegyptian.com/123274/uncategorized/grand-tower-power-plant-under-redevelopment-many-expect-it-to-become-a-data-center/ (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: Owner changed to Perdomo Worldwide per the Daily Egyptian. The sale date and closing were not found, so the owner is not changed.

### Hut 8 Illinois Project 4 data center
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: The source gives a data center size of 50 MW and names no gas generation.
- check again by: 2027-03
  - links: https://www.datacenterdynamics.com/en/news/hut-8-announces-four-data-center-projects-totaling-15gw-across-us/ (ok=True, contains_value=True)
- notes: Update of October 30, 2026: the Illinois EPA air permit index, every final permit, application, correspondence and file entry filed since January 1, 2021, read in full for this batch on October 30, 2026, has no entry under Hut 8. A gas plant would need a construction permit before it is built, so none is on file. Earlier notes: Hut 8 announced four data center sites in Louisiana, Texas and Illinois. A Data Center Dynamics article says the Illinois site, called Project 4, totals 50 MW. The source does not say where in Illinois, and does not say the site will make its own power from gas. The possible-updates sheet row mentions 1.5 GW across Texas and Illinois, but the Illinois share is only 50 MW. Still unknown: town, power source, any gas turbines or engines and their capacity. It stays on the list only to see whether on-site gas is announced. If added later, the captive fields are captive industry use power and captive industry type data center. On December 10, 2026 I found the site: a 50 MW project at 1780 Hubbard Avenue in Batavia, Kane County, owned by Batavia DC Corp., a Hut 8 company. The match rests on the size, the state and the PJM grid, because no page says Project 4 and Batavia together. I opened the Batavia city council records of July 21 and September 2, 2025 and the city project page updated October 8, 2026 (https://www.bataviail.gov/page/batavia-data-center-project-hut-8/). They show a 50 MW grid electric limit and a master services agreement for grid power, and they mention backup generators only in the noise rules, with no number, size or fuel. The Plan Commission design review packets and Kane County records were not opened.

### Illinois Municipal Electric Agency member peaking units
*question about existing data; checklist rows 34 (US IRPs tab updated for the state (US only)), 37 (IRP box ticked on every IRP project (US only)), 51 (Newly announced projects checked)*
- about: existence
- question: Which member-owned peaking plants of the Illinois Municipal Electric Agency are missing from GEM?
- finding: The agency's July 1, 2026 request for a resource plan says its participating members have about 295 MW of fossil peaking and reserve units behind the wholesale meter. It names none of them, and GEM has no plant for the municipal members it lists such as Naperville, St. Charles, Highland or Flora.
- recommendation: Open the EIA-860 plant table for the municipal members named in the request and list every gas or oil unit there; add any plant at or above the threshold. The five mobile 1.8 MW engine sets at Flora total about 9 MW and stay out.
  - links: https://www.imea.org/documents/Illinois_Municipal_Electric_Agency-Request_For_Proposal-Integrated_Resource_Plan-7_1_26.pdf (ok=True, contains_value=True)
- notes: The sentence is on PDF page 4 of the request for proposals: 'IMEA's Participating Members have dedicated approximately 295 MW of behind the wholesale meter fossil fuel-fired generating units for use as peaking and reserve capacity'. The member list is on PDF page 3. The plan itself is not published yet, so the units may appear in it later. No unit was matched by the agency's own page.

### Joliet Technology Center data center campus
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: The campus is approved at 1.8 GW of data center capacity, but no gas power plant is named.
- check again by: 2027-03
  - links: https://www.datacenterdynamics.com/en/news/approval-given-to-20bn-data-center-near-chicago-illinois/ (ok=True, contains_value=True)
- notes: Update of October 30, 2026: the Illinois EPA air permit index, every final permit, application, correspondence and file entry filed since January 1, 2021, read in full for this batch on October 30, 2026, has no entry under PowerHouse, Hillwood or Joliet Technology Center. A gas plant would need a construction permit before it is built, so none is on file. Earlier notes: The Joliet city council approved the PowerHouse Data Centers and Hillwood campus in March 2026. A Data Center Dynamics article says it will offer up to 1.8 GW at full buildout, built in four phases, each with its own six-acre substation. The article describes grid substations and names no on-site gas turbines or engines. Still unknown: whether any on-site gas generation will be built, and its capacity. Only a gas plant tied to this campus would be added. If added later, the captive fields are captive industry use power and captive industry type data center.

### MicroLink CHI1 data center (Stickney)
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: A data center listing describes a gas bridge for this site, but no source that passes the link checker names a generator, a fuel system or a size.
- check again by: 2027-04
- notes: The news search of October 21, 2026 found a Baxtel listing snippet for a MicroLink data center called CHI1 at the Stickney water reclamation plant in Cook County, described as grid power with a behind-the-meter gas bridge and a 2028 target. The listing page returned a 404 error and the Baxtel news page did not mention it, so no source could be verified. On October 30, 2026 the Illinois EPA air permit index, every final permit, application, correspondence and file entry filed since January 1, 2021, read in full for this batch on October 30, 2026, had no entry under MicroLink; its Stickney entries belong to the Metropolitan Water Reclamation District's own plant and a biosolids facility. Nothing read names a generator size or fuel. Check again for an air permit application under MicroLink or the site address. On December 10, 2026 I opened the Metropolitan Water Reclamation District board of commissioners resolution 26-0562 of August 13, 2026, which says the district has no existing or planned agreements for data center development on its property (https://webapi.legistar.com/v1/mwrd/matters/29678), and the Village of Stickney board agenda of August 4, 2026 (https://www.villageofstickney.com/media/0bbhqrbb/260804a.pdf), which lists a moratorium on zoning relief and permits for data centers aimed at the Hawthorne race track site. Neither names MicroLink, a generator or a fuel. News reports say talks ended after the listing appeared, so the project may not be real. The Cicero board resolutions and Cook County zoning board records were not opened.

### Monarch Rock Air data center campus (Rockford)
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: Closed on October 30, 2026: the air permit names twenty gas engines of 12.37 MW each, and the plant is added in the companion data center batch as the Milkweed Energy Center. Earlier reason: A gas generation plan for this data center is not confirmed by any source I could read, and no capacity, equipment or permit is public.
- check again by: 2027-03
  - links: https://www.rockrivercurrent.com/2026/06/monarch-has-entered-tax-incentive-deal-with-state-for-rockford-data-center-records-request-shows/ (ok=True, contains_value=True)
  - links: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170002756097?dwdocid=1513807 (ok=True, contains_value=True)
- notes: Update of October 30, 2026: the Illinois EPA document library, read in full, holds a construction permit issued May 13, 2026 to Monarch Rock Air Gen LLC for the Milkweed Energy Center, twenty Wartsila natural gas engine generator sets of 12.37 MW each, 247.4 MW, at the coordinates 42.1526, -89.1186 in Rockford. The plant is added in the companion data center batch (record us-il:new:milkweed-energy-center), so this watch item is closed. The earlier search had read only the public notice feed, which does not list this permit. Earlier notes: Monarch Rock Air, a company tied to Monarch Energy, plans a data center campus on Friday Road in Rockford, Illinois. A Rock River Current article from June 2026, based on state incentive records, says the campus has associated power generation and is a 1,400 megawatt phased data center. That is the size of the data center, not of any power plant. The task list mentions 250 MW of gas engines planned for 2027 from Monarch's own website. I could not confirm that: the Monarch page is built with scripts and showed no text about Illinois or engines, and other articles describe ComEd grid supply. Still unknown: fuel, number of engines, generating capacity and air permit. Check for an Illinois air permit application. If added later, the captive fields are captive industry use power and captive industry type data center. On December 10, 2026 I opened the City of Rockford data center page, the 2008 preannexation agreement and 2011 amended annexation agreement for the Friday Road land, and the draft data center zoning rules of November 20, 2026 (https://www.rockfordil.gov/795/Data-Centers). The land is zoned general industrial, and none of these records names a generator, a fuel or a size. I did not open the Rockford city council or Winnebago County board packets, so a person should search them for Monarch, Friday Road and Milkweed.

### Nelson energy center
*watch item at an existing plant; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
- what to watch: PJM queue request AH1-718, with a 391 MW facility output, is the uprate of the existing Nelson plant described in the other Nelson watch item, not a new site.
- check again by: 2028-06
  - links: https://www.infrasure.ai/project/pjm-ah1-718-moved-to-tc2-nelson-345-kv (ok=True, contains_value=True)
  - links: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170000109530?dwdocid=1523224 (ok=True, contains_value=True)
- notes: Update of October 30, 2026: the Illinois EPA document library was read in full for the Nelson site. Permit 15060042 for the two simple cycle peaking turbines was reissued as a revised construction permit on August 17, 2026 to Invenergy Nelson Expansion LLC, the company behind PJM request AH1-718. The 2025 construction permit 25030007 is a turbine blade and compressor uprate of the two combined cycle turbines and gives no capacity figure. No permit for a new combined cycle unit exists, so PJM request AB1-089 has no permit record and nothing is added. Earlier notes: The PJM cycle queue export of October 21, 2026 confirms the Infrasure listing: AH1-718 is Invenergy Nelson Expansion LLC, 391 MW facility output, an 11 MW energy and 38 MW capacity uprate, filed April 7, 2025, Active in Phase 3, in-service May 29, 2028. The 391 MW is the facility output after the uprate, not an addition. No air permit for an expansion appears on the Illinois Environmental Protection Agency notice site. This is not a data center item. The PJM Cycle Service Request Status page (https://www.pjm.com/planning/m/cycle-service-request-status) is a script-driven grid, so its spreadsheet export of October 21, 2026 is kept in the repository's work folder under pjm and is not cited as a link.

### Rocky Road power station
*question about existing data; checklist rows 8 (No blanks for fuel, status, technology, country, coordinates, accuracy, owner), 19 (Missing or unknown owner searched), 34 (US IRPs tab updated for the state (US only)), 37 (IRP box ticked on every IRP project (US only))*
- about: Owner(s)
- question: Should the owner of Rocky Road power station change from Lincoln Power LLC to Dairyland Power Cooperative?
- finding: A Dairyland press release of November 3, 2025 says Dairyland bought the Elgin Energy Center and the Rocky Road facility from Avenue Capital Group, and that Middle River Power operated them for Avenue. Dairyland's 2025 annual report lists both as gas plants it owns (Elgin 483 MW, Rocky Road 334 MW). GEM still names Lincoln Power LLC as owner.
- recommendation: Set the Owner(s) of Rocky Road power station to Dairyland Power Cooperative at 100 percent, using the entity that already exists for Elwood, and cite the November 3, 2025 release and the 2025 annual report. Keep Lincoln Power LLC as the operator only if a source still shows it operating the plant.
  - links: https://www.wisbusiness.com/wp-content/uploads/2025/11/Dairyland-Power-Plant-Acquisition-Announcement.pdf (ok=True, contains_value=True)
  - links: https://dairylandpower.com/dairyland-announces-acquisition-natural-gas-assets-illinois (ok=True, contains_value=True)
  - links: https://dairylandpower.com/sites/default/files/PDFs/Annual%20Reports/DPC_AnnualReport2025-WEB.pdf (ok=True, contains_value=True)
- notes: The release (a Dairyland and Avenue Capital press release dated November 3, 2025, second paragraph) reads that Dairyland purchased Elgin Energy Center in Elgin and the Rocky Road facility in East Dundee from Avenue Capital Group. The annual report (PDF page 29, note on energy contracts) says Elgin is a 483 MW natural gas fired station in Elgin, Illinois and Rocky Road is a 334 MW natural gas fired station. Units in GEM are T4, TG1 and TG2. The sale closed in 2025 per the annual report. Capacity in GEM was not changed by this question.

### G100000409601 / Tate & Lyle Decatur cogeneration power station / GEN1
*question about existing data; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
- about: Start year
- question: Should the start year of Tate & Lyle Decatur cogeneration power station unit GEN1 stay at 2021?
- finding: The August 2026 EIA-860M table gives operating year 1989 for generator GEN1. A Tate and Lyle press release from November 2021 gives October 2021 as the end of coal at the plant.
- recommendation: Keep 2021, the year of the fuel change.
  - links: https://www.tateandlyle.com/news/tate-lyle-delivers-its-commitment-eliminate-use-coal-all-its-operations (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: The August 2026 EIA-860M table gives operating year 1989 for generator GEN1. The Tate and Lyle press release from November 2021 gives October 2021 as the end of coal at the plant. GEM's 2021 matches the fuel change, not the turbine's first operation.

### Venice power station
*question about existing data; checklist rows 21 (Planned retirements searched), 34 (US IRPs tab updated for the state (US only)), 37 (IRP box ticked on every IRP project (US only))*
- about: Planned retire
- question: Should Venice power station units GT2 to GT5 get a planned retirement year of 2029?
- finding: Ameren Missouri's 2026 resource plan, filed September 28, 2026, says the company expects to retire Venice by the end of 2029 under the Illinois climate law and builds its preferred plan on that date. GEM shows the four units as operating with no planned retirement year.
- recommendation: Add a planned retirement year of 2029 to Venice units GT2 to GT5 and cite chapter 4 page 1 and chapter 5 page 10 of the 2026 plan. Put the quoted sentence and a note that the statute alone sets no date in the Status Detail text.
  - links: https://www.ameren.com/-/media/files/our-company/irp/2026/ch4.ashx (ok=True, contains_value=True)
  - links: https://www.ameren.com/-/media/files/our-company/irp/2026/ch5.ashx (ok=True, contains_value=True)
- notes: Chapter 4 (Existing Supply-side Resources), page 1, highlights: 'including retirement of the Venice Energy Center by the end of 2029'. Chapter 5 page 10: the preferred resource plans since the 2022 notice of change 'reflect retirement of Venice by the end of 2029'. The date is the owner's plan, not only the statute, so it passes the rule against staging a statutory date alone. PJM's and the Illinois agencies' draft mitigation plan of November 16, 2026 proposes delaying the Venice deadline to 2033; that is a proposal open for comment, so check it before the page is published.

### G100001101587 / Will County Facility power station / 1
*question about existing data; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
- about: source
- question: Should the link to PJM request C01-2036 come out of the Fuel and Location Data Source boxes of Will County Facility?
- finding: Both boxes cite PJM's page for request C01-2036, which is the Marquis Solar plant in Putnam County. Will County's own request is C01-1569 at the Braidwood 345 kV switchyard, and links to that request are proposed as additions.
- recommendation: Remove the C01-2036 link from the Fuel Data Source and Location Data Source boxes of unit 1 once the C01-1569 links are in.
  - links: https://www.pjm.com/m/ProjectTransition/SISReportDetails?queueNumber=C01-2036 (ok=None, contains_value=None)
  - links: https://www.pjm.com/m/ProjectTransition/SISReportDetails?queueNumber=C01-1569 (ok=None, contains_value=None)
- notes: PJM's full queue file, downloaded October 21, 2026, lists C01-2036 as 1150 MW of Natural Gas from Marquis Solar LLC in Putnam County, and C01-1569 as 346 MW of Natural Gas from Will County Facility LLC in Will County. The researcher never removes a link, so a person has to take this one out.

## Checklist group 8. New to the tracker

New plants and units ready to add, candidates to watch, and the possible-updates rows.

### Ogle County Hub power station
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the plant in Ogle County, Illinois, at 42.0742, -89.2819 with location accuracy approximate, then add the unit below. Set the owner to Ogle County Hub LLC at 100 percent as a new company, with Constellation Energy (entity 100001000208) as its parent. Set Technology to unknown; no document names the turbine type yet.
- `State/Province`: `` -> `Illinois`
- `Local area (taluk, county)`: `` -> `Ogle`
- `Owner(s)`: `` -> `Ogle County Hub LLC [100%]`
- `Latitude`: `` -> `42.0742`
- `Longitude`: `` -> `-89.2819`
- `Location accuracy`: `` -> `approximate`
- unit 1 `Capacity (MW)`: `347`
- unit 1 `Fuel`: `fossil gas: natural gas`
- unit 1 `Status`: `announced`
- unit 1 `Start year`: `2029`
- unit 1 `Turbine/Engine Technology`: `unknown`
- unit 1 milestone `announced`: April 2026 (https://www.pjm.com/m/ProjectTransition/SISReportDetails?queueNumber=C01-1570)
- location now: none in GEM
- location proposed: 42.0742, -89.2819 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=42.07420,-89.28190&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=42.07420,-89.28190)
  - Location Data Source: https://www.pjm.com/m/ProjectTransition/SISReportDetails?queueNumber=C01-1570 (ok=True, contains_value=False)
  - Location Data Source: https://www.interconnection.fyi/project/pjm-c01-1570 (ok=True, contains_value=True)
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/september_generator2026.xlsx (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=42.0742,-89.2819 (ok=True, contains_value=True)
  - Owners Data Source: https://www.pjm.com/m/ProjectTransition/SISReportDetails?queueNumber=C01-1570 (ok=True, contains_value=False)
  - Owners Data Source: https://www.interconnection.fyi/project/pjm-c01-1570 (ok=True, contains_value=True)
  - Owners Data Source: https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20260721-5282 (ok=True, contains_value=True)
  - Owners Data Source: https://elibrary.ferc.gov/eLibrary/filelist?accession_number=20260416-5230 (ok=True, contains_value=True)
- confidence: medium (independent: )
- notes: PJM's first-cycle queue lists request C01-1570: 347 MW of natural gas generation in Ogle County, Illinois, from Ogle County Hub LLC. It was filed on April 25, 2026, connects at the Byron 345 kV switchyard, and asks to be in service by December 31, 2029. I read these values from PJM's own full queue export, downloaded on October 29, 2026. The interconnection.fyi page for the request at https://www.interconnection.fyi/project/pjm-c01-1570 shows the same size, fuel, county, developer and completion date. PJM's page for the request at https://www.pjm.com/m/ProjectTransition/SISReportDetails?queueNumber=C01-1570 confirms the queue number, the developer and the filing date. A grid queue entry makes the status announced. The plant is named after the developer's company name, since no other name is published. The owner is Ogle County Hub LLC at 100 percent. PJM's page for the request names it as the company behind the request, and the interconnection.fyi page says the project is owned by it. Both pages were checked again on October 30, 2026. GEM accepts a project company as the owner. The parent company is Constellation Energy. Two reports Constellation Energy Corporation filed with the Federal Energy Regulatory Commission, on April 15 and July 20, 2026, list Ogle County Hub LLC among the companies where its officers hold posts, and the July report says Constellation Energy Corporation owns enough of each listed company to elect its directors. Both reports were checked on October 30, 2026. Constellation Energy is already in GEM's company list as entity 100001000208, so it is not a new company. Ogle County Hub LLC is not in GEM's company list, so it is a new company record. The size and fuel come from a queue tracker site, not PJM's own page, so they are less certain until PJM posts a study report. Not found: a news story, permit, site or turbine type. PJM's full queue file, downloaded October 21, 2026, gives only Natural Gas for request C01-1570, and the interconnection.fyi page gives only Gas, so Technology is unknown. The point is the Byron nuclear station, where the request connects at the Byron 345 kV switchyard, from the EIA monthly generator file for September 2026, plant 6023 on the Operating sheet. It is approximate, the same way Prairie Pulse is placed at the LaSalle station. Checked for duplicates on October 30, 2026. GEM has no plant of any fuel at the Byron nuclear station, where this request connects, and none within 20 kilometers. The watch item for the Byron to Wayne gas request in Lee County is a different request on a different line. No GEM wiki page names Ogle County Hub LLC. Three gas requests of about 346 MW each were filed on the same day at Constellation's Braidwood, Byron and LaSalle nuclear stations, and the same reports tie all three companies to Constellation. They are separate sites, so each is its own plant.

### Fisk Generating Station / CT31-1
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for July 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT31-1`
- `Capacity (MW)`: `` -> `32.5`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: July 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 311 at the Fisk Street plant (plant code 886) in Cook County, Illinois. It is a 32.5 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT31, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 49.1 MW for Fisk CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 65 MW.

### Fisk Generating Station / CT31-2
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for July 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT31-2`
- `Capacity (MW)`: `` -> `32.5`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: July 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 312 at the Fisk Street plant (plant code 886) in Cook County, Illinois. It is a 32.5 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT31, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 49.1 MW for Fisk CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 65 MW.

### Fisk Generating Station / CT32-1
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for July 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT32-1`
- `Capacity (MW)`: `` -> `32.5`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: July 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 321 at the Fisk Street plant (plant code 886) in Cook County, Illinois. It is a 32.5 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT32, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 49.1 MW for Fisk CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 65 MW.

### Fisk Generating Station / CT32-2
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for July 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT32-2`
- `Capacity (MW)`: `` -> `32.5`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: July 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 322 at the Fisk Street plant (plant code 886) in Cook County, Illinois. It is a 32.5 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT32, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 49.1 MW for Fisk CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 65 MW.

### Fisk Generating Station / CT33-1
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for July 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT33-1`
- `Capacity (MW)`: `` -> `32.5`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: July 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 331 at the Fisk Street plant (plant code 886) in Cook County, Illinois. It is a 32.5 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT33, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 49.1 MW for Fisk CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 65 MW.

### Fisk Generating Station / CT33-2
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for July 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT33-2`
- `Capacity (MW)`: `` -> `32.5`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: July 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 332 at the Fisk Street plant (plant code 886) in Cook County, Illinois. It is a 32.5 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT33, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 49.1 MW for Fisk CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 65 MW.

### Fisk Generating Station / CT34-1
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add a mothballed milestone for 2020, when EIA first listed this generator as out of service, with the EIA generator table as the source. No month is published.
- `Unit name`: `` -> `CT34-1`
- `Capacity (MW)`: `` -> `32.5`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `mothballed`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `mothballed`: 2020 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 341 at the Fisk Street plant (plant code 886) in Cook County, Illinois. It is a 32.5 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT34, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. EIA lists this generator as out of service and not expected to return next year, which is why the status is mothballed. PJM's capacity figure for CT34 is 22.9 MW, close to the other half only, so this half looks idle. A reviewer should confirm before setting mothballed. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 49.1 MW for Fisk CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 65 MW.

### Fisk Generating Station / CT34-2
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for July 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT34-2`
- `Capacity (MW)`: `` -> `32.5`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: July 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 342 at the Fisk Street plant (plant code 886) in Cook County, Illinois. It is a 32.5 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT34, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 49.1 MW for Fisk CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 65 MW.

### Waukegan Generating Station / CT31-1
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for June 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT31-1`
- `Capacity (MW)`: `` -> `28`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: June 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 311 at the Waukegan plant (plant code 883) in Lake County, Illinois. It is a 28 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT31, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. EIA lists the Waukegan units as standby, available for service but not normally used. They are kept as operating. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 52.5 MW for Waukegan CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 56 MW.

### Waukegan Generating Station / CT31-2
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for June 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT31-2`
- `Capacity (MW)`: `` -> `28`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: June 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 312 at the Waukegan plant (plant code 883) in Lake County, Illinois. It is a 28 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT31, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. EIA lists the Waukegan units as standby, available for service but not normally used. They are kept as operating. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 52.5 MW for Waukegan CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 56 MW.

### Waukegan Generating Station / CT32-1
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for June 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT32-1`
- `Capacity (MW)`: `` -> `28`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: June 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 321 at the Waukegan plant (plant code 883) in Lake County, Illinois. It is a 28 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT32, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. EIA lists the Waukegan units as standby, available for service but not normally used. They are kept as operating. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 52.5 MW for Waukegan CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 56 MW.

### Waukegan Generating Station / CT32-2
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Milestone timeline: add an operating milestone for June 1968, when the gas turbine entered service, with the EIA generator table as the source.
- `Unit name`: `` -> `CT32-2`
- `Capacity (MW)`: `` -> `28`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Start year`: `` -> `1968`
- `Owner(s)`: `` -> `Midwest Generation EME LLC [100%]`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- milestone `operating`: June 1968 (https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/-/media/DotCom/planning/gen-retire/deactivation-notices/mwg-withdrawal-letter.pdf (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=True, contains_value=True)
- notes: The EIA-860M table for August 2026, Operating sheet, lists generator 322 at the Waukegan plant (plant code 883) in Lake County, Illinois. It is a 28 MW nameplate gas turbine burning distillate fuel oil, in service since 1968, owned by Midwest Generation. PJM's letters call the unit it belongs to CT32, which is made of two generators. GEM has only the retired coal units at this site, so this oil peaker is missing. EIA lists the Waukegan units as standby, available for service but not normally used. They are kept as operating. Midwest Generation told PJM on February 3, 2025 that it withdrew its earlier retirement notice, and again on July 2, 2026 that it agreed to PJM's request to keep the units running until May 31, 2031. No planned retirement year is proposed, because that date is a reliability extension and not a retirement notice. The owner's figures to PJM, such as 52.5 MW for Waukegan CT31, cover both generators of the unit together and look like net capacity, so they are lower than the EIA nameplate total of 56 MW.

### G100000410074 / Broadwing Energy Center / 1
*question about existing data*
- about: duplicate
- question: Is MISO interconnection request J1839 at the Decatur ADM North substation the Broadwing Energy Center, or a separate plant?
- finding: J1839 is a 325 MW summer, 340 MW winter gas request at the ADM North 138 kV substation in Decatur, queued in June 2020. In August 2026 MISO moved its in-service date to December 2029, which matches Broadwing's target. Broadwing's net output of about 418 to 467 MW, less the power ADM takes on site, fits the 325 to 340 MW the request sends to the grid.
- recommendation: Treat J1839 as Broadwing's grid connection and do not add it as a new plant or unit.
  - links: https://www.misoenergy.org/api/giqueue/getprojects (ok=True, contains_value=True)
  - links: https://cdn.misoenergy.org/20260903%20CSPM%20Item%2004b%20Illinois779204.pdf (ok=True, contains_value=True)
  - links: https://webapps.illinois.gov/EPA/WebSiteApi/api/PublicNotices/GetAirPermitDocument/10283 (ok=True, contains_value=True)
- notes: MISO's live queue lists J1839 as a simple cycle combustion turbine, while Broadwing is one turbine with a heat recovery steam generator and a duct burner. The request dates from 2020, when the project at ADM was an earlier 280 MW design by 8 Rivers, so the technology label was probably never updated. No public document names the company behind J1839. I found no signed interconnection agreement for it on MISO's site or at the Federal Energy Regulatory Commission, and the Illinois air permit papers do not give a queue number. The match rests on the same substation, the same schedule and a fitting size. This also answers the older note that no grid queue entry was found for Broadwing.

### Byron to Wayne Thermal #1 Project, Lee County
*watch item, new to the tracker; checklist rows 51 (Newly announced projects checked)*
- what to watch: PJM request AB1-089, a 575 MW one-by-one combined cycle plant by Invenergy in Lee County, was withdrawn on 2025-06-09 after an interconnection agreement was posted. It may be the same project as the Nelson energy center expansion GEM already tracks.
- check again by: 2026-11
  - Status Data Source: https://www.pjm.com/pub/planning/downloads/xml/PlanningQueues.xml (ok=True, contains_value=True)
  - Status Data Source: https://www.pjm.com/pub/planning/project-queues/impact_studies/ab1089_imp.pdf (ok=True, contains_value=True)
- notes: PJM's queue file lists a 575 MW combined cycle plant called Byron to Wayne Thermal #1 Project in Lee County, from Invenergy Nelson LLC. It was filed in 2015 and withdrawn in June 2025. PJM's impact study confirms the 550 MW capacity and the combined cycle design. The site is near Nelson, where GEM already has a plant. Ask whether GEM has this as a separate cancelled unit before adding one. If not, add it as a cancelled unit with cancellation year 2025.

### Garden Prairie Energy Facility, Boone County
*watch item, new to the tracker; checklist rows 51 (Newly announced projects checked)*
- what to watch: PJM requests U3-021 and AB2-096 describe a 450 MW gas combustion turbine plant in Boone County, withdrawn in May 2022. It was never built. It would only be added as a cancelled project if it was public.
- check again by: 2026-11
- notes: PJM's impact study for request AB2-096 describes three 157.6 MW combustion turbines at a Garden Prairie substation in Boone County, a 450 MW plant. The request was withdrawn in May 2022. I found no news or permit page showing it was ever a public project. Add as cancelled only if a public source turns up.

### G100001017949 / Joliet 29 Generating Station / Unit 8, timepoint 2
*question about existing data*
- about: identity
- question: Should EIA generator IDs be added to Other IDs for Joliet 29 Generating Station unit 8?
- finding: The EIA table lists generators 7 and 8 at plant 384, with matching names and capacities. The two GEM units map to those generators one to one.
- recommendation: Add EIA generator ID 8 for Unit 8 and ID 7 for Unit 7 in Other IDs.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: See the question on Unit 7. The two units map to generators 7 and 8.

### G100001017847 / Joliet 9 Generating Station / Unit 6, timepoint 2
*question about existing data; checklist rows 51 (Newly announced projects checked)*
- about: existence
- question: Should the eight retired 18.4 MW gas turbines at Joliet 9 Generating Station be added to GEM?
- finding: EIA lists eight small gas combustion turbines of 18.4 MW each at this plant, generators 311 to 314 and 321 to 324. They were retired in December 2004, before the 2020 cutoff.
- recommendation: Leave them out, since they retired before the 2020 cutoff.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/august_generator2026.xlsx (ok=None, contains_value=None)
- notes: EIA also lists eight small gas combustion turbines of 18.4 MW each at this plant, generators 311 to 314 and 321 to 324, retired in December 2004. That is before the 2020 cutoff, so no new unit is proposed.

### MISO Ameren Illinois requests with fuel hidden
*watch item, new to the tracker; checklist rows 51 (Newly announced projects checked)*
- what to watch: About 30 recent active MISO requests in Ameren's area hide state, county and fuel. Most are probably solar or storage. Request J4264 (1,000 MW) and J4241 (2,220 MW) are the largest.
- check again by: 2027-01
- notes: MISO hides the state, county and fuel on its newest requests. About 30 Ameren requests of 80 MW or more are active and cannot be placed. Examples are J4241, J4264, J4343, J4260 and J4254. Check again when MISO fills in the fields. MISO hides the county on these requests, so no city or county planning or zoning record can be matched to them. On December 10, 2026 I opened the Macon County special use permit file for the Finley Creek Solar project as one Ameren area county record. It names solar only and no gas.

### MISO J2656, Latham 138 kV, Macon County
*watch item, new to the tracker; checklist rows 51 (Newly announced projects checked)*
- what to watch: MISO request J2656 is a 180 MW project in Macon County with the fuel left blank.
- check again by: 2026-12
- notes: MISO's queue lists J2656 at 180 MW in Macon County near Latham with no fuel named, queued in September 2022. It could be solar or storage. The Tate and Lyle plant in Decatur that GEM has is a different, smaller plant. On December 10, 2026 I searched the Macon County zoning board and county board notices and found no record of a 180 MW project near Latham. The one Macon County special use permit file I opened (Finley Creek Solar, posted July 16, 2026, https://maconcounty.illinois.gov/announcements/special-use-permit-application-for-finley-creek-solar-llc/) is a 200 MW solar farm and does not match. The interconnection.fyi page for J2656 lists the technology as solar. The Decatur city council, the Village of Latham and the Logan County zoning records were not opened, and Latham is in Logan County.

### G100000401832 / Nelson energy center / BLK1
*watch item at an existing plant; checklist rows 51 (Newly announced projects checked)*
- what to watch: PJM queue request AH1-718 from Invenergy Nelson Expansion LLC is an uprate of the existing plant, 11 MW of energy and 38 MW of capacity, with an in-service date of May 29, 2028. It is not a new unit, so it is not an edit until it is in service.
- check again by: 2028-06
  - links: https://webapps.illinois.gov/EPA/DocumentExplorer/Documents/Index/170000109530?dwdocid=1523224 (ok=True, contains_value=True)
- notes: Update of October 30, 2026: the Illinois EPA document library was read in full for the Nelson site. Permit 15060042 for the two simple cycle peaking turbines was reissued as a revised construction permit on August 17, 2026 to Invenergy Nelson Expansion LLC, the company behind PJM request AH1-718. The 2025 construction permit 25030007 is a turbine blade and compressor uprate of the two combined cycle turbines and gives no capacity figure. No permit for a new combined cycle unit exists, so PJM request AB1-089 has no permit record and nothing is added. Earlier notes: The PJM cycle queue export of October 21, 2026 lists request AH1-718, Invenergy Nelson Expansion LLC, filed April 7, 2025, facility output 391 MW, energy uprate 11 MW, capacity uprate 38 MW, Active in Phase 3, in-service May 29, 2028. A second request, C01-1171 from Invenergy Nelson LLC, filed April 24, 2026, asks for a 66 MW energy and 6 MW capacity uprate by April 28, 2028. An earlier 575 MW request, AB1-089, was withdrawn on June 9, 2025. Capacity stays 315 MW until an uprate is in service. The PJM Cycle Service Request Status page (https://www.pjm.com/planning/m/cycle-service-request-status) is a script-driven grid, so its spreadsheet export of October 21, 2026 is kept in the repository's work folder under pjm and is not cited as a link.

## Checklist group 9. Close-out

Not record-level: the sheet and doc updates, research status, and the two database checks. These boxes are ticked by hand after the edits are applied: validation_report.py --closeout must print CLOSE-OUT CLEAN (row 54) and no_tracker.py lists the units with no tracker (row 56).
