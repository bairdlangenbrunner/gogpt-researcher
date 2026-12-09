# Evidence — gogpt batch 20261209_1626_ET (us-de, update)

Each section below is one group of the GOGPT QC/Country checklist. The records in it are the evidence for ticking that group's boxes; the row numbers are the checklist tab's own.

## Utility resource plans (checklist row 37)

The US IRPs tab has no row for this state, so no plan was read. The IRP box stays as it is on every unit.


Records from a plan:
- G100000402676 / Warren F Sam Beasley generation station / 2: change to an existing unit

## Checklist group 1. Validation report

Edits and questions that fix an error from the GEM validation report.

### G100000402546 / Edge Moor Power Plant / 3
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 25 (Location data for every entry), 42 (Exact location for approximate operating units (optional))*
**Action:** Leave the point of all 3 units of Edge Moor Power Plant as it is. Add the 2 links below to the Location Data Source box on each unit. Keep the links already there.
- `Latitude`: `39.7386110` -> `39.7386110`
- `Longitude`: `-75.5041670` -> `-75.5041670`
- `Location accuracy`: `exact` -> `exact`
- location now: 39.7386110, -75.5041670 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=39.73861,-75.50417&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=39.73861,-75.50417)
- location proposed: 39.7386110, -75.5041670 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=39.73861,-75.50417&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=39.73861,-75.50417)
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=False)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=39.73861,-75.50417 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Location: The EIA monthly generator file for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant 593 Edge Moor, gives latitude 39.73886 and longitude -75.50384 for generators 3, 4 and 5. That is about 40 meters from GEM's point of 39.73861, -75.50417, so GEM's point and its exact accuracy are kept as they are. The Calpine Title V renewal application of May 2023 gives the street address as 200 Hay Road, Wilmington, but no coordinates. A geocode of that address lands about 700 meters northwest, near the Hay Road plant, so the address was not used for the point. The EIA file and a map pin at GEM's point are the sources for the Location box.

### G100000409570 / Delaware City Plant power station / G3
*question about existing data; checklist rows 7 (Validation report errors fixed)*
- about: validation
- question: When did the refinery's 75 MW G3 unit go to standby, so that the mothballed step can be dated in Status Detail?
- finding: Every EIA monthly generator file from December 2020 to October 2026 lists G3 at plant 52193 as standby, available but not normally used, and none gives the month it began. The state's 2020 proposed Title V permit for the refinery, page 413, still says the refinery runs four boilers and their turbine generators as baseload units. No document found dates the change.
- recommendation: Keep G3 at mothballed and leave Status Detail unchanged. Add the dated step only when the refinery or the state names the month G3 went to standby.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/archive/xls/december_generator2020.xlsx (ok=None, contains_value=None)
  - links: https://documents.dnrec.delaware.gov/Admin/Documents/dnrec-hearings/2020-P-A-0017/DCRC-Proposed-Permit-Renewal.pdf (ok=True, contains_value=True)
- notes: Where I looked: the EIA monthly generator files for October 2026 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx) and December 2020 (https://www.eia.gov/electricity/data/eia860m/archive/xls/december_generator2020.xlsx), Operating sheet, plant 52193, generator G3, and the files between them; each reads standby. The files before July 2020 use another layout and G3 was not found in them. The state environmental agency's proposed Title V permit renewal for Delaware City Refining Company, from the 2020 hearing (https://documents.dnrec.delaware.gov/Admin/Documents/dnrec-hearings/2020-P-A-0017/DCRC-Proposed-Permit-Renewal.pdf), page 413, Attachment H, says the refinery operates four boilers and their associated turbine generators as baseload generators. It gives no standby date for any turbine. The state's facility permit system, Environmental Navigator, did not answer on three tries and its Wayback copy is a 404, so later permit actions were not read. A status change with no dated document stays a question.

## Checklist group 2. Blanks and unknowns

Empty or unknown cells that the research filled, and the ones it could not.

### G100000402140 / Hay Road power station / CC1
*change to an existing unit*
**Action:** Set Capacity (MW) of unit CC1 (G100000402140) to 536.0. It now says 566.0. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `566.0` -> `536.0`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Capacity: Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet, plant 7153 Hay Road. Generators HR1 and HR2 are each 103.5 MW, HR3 is 122.0 MW and HR4 is 207.0 MW. They are all operating and sum to 536.0 MW of nameplate capacity. GEM shows 566.0 MW. No permit or company document giving a different nameplate for this block was found, so 536.0 MW is proposed, the same way as for CC2.

### Indian River power station
*question about existing data; checklist rows 8 (No blanks for fuel, status, technology, country, coordinates, accuracy, owner)*
- about: Status
- question: Should NRG's withdrawn 1,496 MW gas request at Indian River be kept as a cancelled unit?
- finding: PJM request C01-1130 for 1,496.3 MW of gas at Indian River was filed February 23, 2026 and withdrawn September 24, 2026. It was reported in the news, but NRG never announced a plant and called its plans undetermined.
- recommendation: Keep unit 5 at cancelled with cancellation year 2026, since the request was public and has ended. Remove it only if GEM does not record withdrawn queue requests that the owner never announced.
  - links: https://www.interconnection.fyi/project/pjm-c01-1130 (ok=True, contains_value=True)
  - links: https://www.delawarebusinessnow.com/news/green_biz/indian-river-gas-fired-site-makes-list-of-proposed-power-plants/article_a35727ab-62d1-4a53-8434-7cbccb298688.html (ok=True, contains_value=True)
  - links: https://spotlightdelaware.org/2026/04/03/could-the-indian-river-power-plant-be-restarted/ (ok=True, contains_value=True)
- notes: Sources are the interconnection.fyi page for C01-1130, the Delaware Business Now article of August 5, 2026 and the Spotlight Delaware article of April 3, 2026, which quotes NRG's spokesperson. Earlier state batches answered most withdrawn requests in the coverage list without a unit. This one was added because the press covered it as an Indian River gas restart.

### Starwood Delaware City Data Center power station
*question about existing data; checklist rows 8 (No blanks for fuel, status, technology, country, coordinates, accuracy, owner)*
- about: Status
- question: Should Starwood's Project Washington generator fleet be added as cancelled rather than shelved?
- finding: The state denied the project on February 3, 2026, the Coastal Zone Industrial Control Board affirmed on April 17, 2026, and Starwood withdrew its Superior Court appeal in early July 2026. Starwood says it is still looking for a path forward but has filed nothing new.
- recommendation: Keep the four units at cancelled with cancellation year 2026. Change them to shelved only if Starwood files a new plan for this same fleet.
  - links: https://documents.dnrec.delaware.gov/Admin/Public-Notices/CCE20260043/Status-Decision.pdf (ok=True, contains_value=True)
  - links: https://documents.dnrec.delaware.gov/Admin/CZICB/Decisions/CZ-2026-01-Starwood-Digital-Ventures.pdf (ok=True, contains_value=True)
  - links: https://www.newsfromthestates.com/article/project-washington-pulls-appeal-data-center-wont-proceed-under-current-plan (ok=True, contains_value=True)
- notes: The state's decision letter is at https://documents.dnrec.delaware.gov/Admin/Public-Notices/CCE20260043/Status-Decision.pdf. The board's final order is at https://documents.dnrec.delaware.gov/Admin/CZICB/Decisions/CZ-2026-01-Starwood-Digital-Ventures.pdf, last page, 'The Secretary's Status Decision is AFFIRMED.' The withdrawn appeal is in the article at https://www.newsfromthestates.com/article/project-washington-pulls-appeal-data-center-wont-proceed-under-current-plan, which says 'in early July, the company voluntarily withdrew the appeal'.

## Checklist group 3. Status and timeline

Status changes, start and retirement years, planned retirements, Latest Activity.

### G100000409570 / Delaware City Plant power station / G3
*change to an existing unit*
**Action:** Leave Status of unit G3 (G100000409570) as mothballed. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `mothballed` -> `mothballed`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. On the Operating sheet, plant 52193 (Delaware City Plant), generator G3, nameplate 75.0 MW, status (SB) Standby/Backup, operating year 1961. I read this row from the downloaded file. EIA calls this standby, available for service but not normally used. That matches mothballed. The unit is unchanged in the October 2026 EIA table. EIA's Sector column reads Industrial CHP for the whole plant. No document was found that states a Backup Power value, so the current value of no is left alone. The EIA monthly tables for December 2020, January 2021, July 2021, December 2021 through December 2024, January to March 2025 and October 2026 all show G3 as standby. The earliest table I could read that lists it is December 2020, so the step began in or before December 2020. No document giving the date it began was found,.

## Checklist group 6. Owners and entities

Owner, operator and parent changes, and new owners or operators to create.

### G100000403881 / Delaware City Plant power station / CT1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CT1 (G100000403881) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. On the Operating sheet, plant 52193 (Delaware City Plant), generator CT1, nameplate 92.0 MW, status (OP) Operating, operating year 2000. I read this row from the downloaded file. No retirement, planned retirement or change of owner is listed. The unit is unchanged in the October 2026 EIA table. EIA's Sector column reads Industrial CHP for the whole plant. No document was found that states a Backup Power value, so the current value of no is left alone.

### G100000403882 / Delaware City Plant power station / CT2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CT2 (G100000403882) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. On the Operating sheet, plant 52193 (Delaware City Plant), generator CT2, nameplate 92.0 MW, status (OP) Operating, operating year 2000. I read this row from the downloaded file. No retirement, planned retirement or change of owner is listed. The unit is unchanged in the October 2026 EIA table. EIA's Sector column reads Industrial CHP for the whole plant. No document was found that states a Backup Power value, so the current value of no is left alone.

### G100000402546 / Edge Moor Power Plant / 3
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 3 (G100000402546) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=False)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant 593 Edge Moor, generator 3, nameplate 75.0 MW, operating year 1954. It is not on the Retired or Planned sheets. No retirement, mothball or sale notice was found. This re-checks the current status and does not change it.

### G100000402546 / Edge Moor Power Plant / 3
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Owner(s) of all 3 units of Edge Moor Power Plant as Calpine Mid-Atlantic Generation LLC [100%]. It is still correct. Add the 2 links below to the Owners Data Source box on each unit. Keep the links already there.
- `Owner(s)`: `Calpine Mid-Atlantic Generation LLC [100%]` -> `Calpine Mid-Atlantic Generation LLC [100%]`
  - Owners Data Source: https://docs.dnrec.delaware.gov/2689258/4f748acf45ca65e32814a9908d17c87f131a963367424990bf62e956b2605db9639c60405cf84276485781d6b3cbedc3/ (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=False)
- confidence: high (independent: True)
- notes: Owner: - Open the Calpine Edge Moor Energy Center Title V air permit renewal application of May 2023 at https://docs.dnrec.delaware.gov/2689258/4f748acf45ca65e32814a9908d17c87f131a963367424990bf62e956b2605db9639c60405cf84276485781d6b3cbedc3/ and go to Section 1, Introduction. The text says 'Calpine Corporation owns the Edge Moor Energy Center' and that Calpine Mid-Atlantic Generation, L.L.C. operates it. - The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, lists plant 593 Edge Moor with entity Calpine Mid-Atlantic Generation LLC. - A permit transfer agreement dated September 5, 2025 at https://docs.dnrec.delaware.gov/3004403/5f7dcdd29655a846efeb7b5fcd86de078fa0430fa05afc1cdbfce514f738883d541b89ba9f5675985dbeb089ecd14676/ moves the permits and assets to First State Generation, LLC, which it calls a direct wholly owned subsidiary of Calpine Mid-Atlantic Generation. This is an internal transfer pending approval under section 203 of the Federal Power Act, so it is not a sale. The owner stays as is. This is background for the possible-updates sheet.

### G100000402547 / Edge Moor Power Plant / 4
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 4 (G100000402547) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=False)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant 593 Edge Moor, generator 4, nameplate 176.8 MW, operating year 1966. It is not on the Retired or Planned sheets. No retirement, mothball or sale notice was found. This re-checks the current status and does not change it.

### G100000402548 / Edge Moor Power Plant / 5
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 5 (G100000402548) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=False)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant 593 Edge Moor, generator 5, nameplate 446.0 MW, operating year 1973. It is not on the Retired or Planned sheets. No retirement, mothball or sale notice was found. This re-checks the current status and does not change it.

### G100000401580 / Energy Center Dover power plant / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000401580) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=False)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant 10030 Energy Center Dover, generator KD-1 (CC1), nameplate 50.0 MW, operating year 2001. It is not on the Retired or Planned sheets. The Title V renewal draft at https://docs.dnrec.delaware.gov/2975731/b498bdb8e27f391cb0d0aef478f5e6ccbf8e00eac9368e60220d4fa7a204751dd29b29b93cd869599ffaf4ead744c1df/ still lists the turbines as in use. This re-checks the status and does not change it. Still operating. No retirement, mothball or sale found. Backup power source reported.

### G100000403858 / Energy Center Dover power plant / KD-2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit KD-2 (G100000403858) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=False)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant 10030 Energy Center Dover, generator KD-2, nameplate 50.0 MW, operating year 2001. It is not on the Retired or Planned sheets. The Title V renewal draft at https://docs.dnrec.delaware.gov/2975731/b498bdb8e27f391cb0d0aef478f5e6ccbf8e00eac9368e60220d4fa7a204751dd29b29b93cd869599ffaf4ead744c1df/ still lists the turbines as in use. This re-checks the status and does not change it. Still operating. No retirement, mothball or sale found. Backup power source reported.

### Edge Moor Power Plant
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Calpine Mid-Atlantic Generation LLC (owner); lookup: Name already in the export as owner; not a new entity. Lookup not rerun.

### G100000402546 / Edge Moor Power Plant / 3
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Owner(s)
- question: Should Edge Moor's owner change when its permits move to First State Generation?
- finding: A permit transfer agreement dated September 5, 2025 moves the Edge Moor and Hay Road permits and assets from Calpine Mid-Atlantic Generation to First State Generation, LLC. The agreement calls the buyer a direct wholly owned subsidiary of the seller.
- recommendation: Leave the owner as Calpine Mid-Atlantic Generation LLC for now. Add the pending transfer to Notes and the possible-updates sheet, and check for approval under section 203 of the Federal Power Act.
  - links: https://docs.dnrec.delaware.gov/3004403/5f7dcdd29655a846efeb7b5fcd86de078fa0430fa05afc1cdbfce514f738883d541b89ba9f5675985dbeb089ecd14676/ (ok=None, contains_value=None)
- notes: Open the agreement at https://docs.dnrec.delaware.gov/3004403/5f7dcdd29655a846efeb7b5fcd86de078fa0430fa05afc1cdbfce514f738883d541b89ba9f5675985dbeb089ecd14676/, first page, recitals. It says the transfer waits for approval under section 203 of the Federal Power Act. I did not find a closed transaction from two publishers.

### G100000401580 / Energy Center Dover power plant / CC1
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Owner(s)
- question: Is Cartier Energy, LLC the owner of Energy Center Dover instead of Energy Center Dover LLC?
- finding: The EIA-860M table for October 2026 lists the entity for plant 10030 as Cartier Energy, LLC. GEM shows Energy Center Dover LLC at 100 percent.
- recommendation: Ask the project manager whether Cartier Energy owns the operating company. Leave the owner as is until a closed sale is documented.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
  - links: https://docs.dnrec.delaware.gov/2975731/b498bdb8e27f391cb0d0aef478f5e6ccbf8e00eac9368e60220d4fa7a204751dd29b29b93cd869599ffaf4ead744c1df/ (ok=None, contains_value=None)
- notes: Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, Operating sheet, plant ID 10030, Entity Name column. The permit documents at https://docs.dnrec.delaware.gov/2975731/b498bdb8e27f391cb0d0aef478f5e6ccbf8e00eac9368e60220d4fa7a204751dd29b29b93cd869599ffaf4ead744c1df/ name Energy Center Dover, LLC as the permit holder. I did not search for a transaction.

## Checklist group 7. IDs, IRPs and data centers

United States only: EIA and other IDs, utility resource plans, data center power (gas or diesel, routine or backup; a backup engine fleet counts and is added at the summed nameplate threshold).

### G100000402546 / Edge Moor Power Plant / 3
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 3 (G100000402546) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://docs.dnrec.delaware.gov/2689258/4f748acf45ca65e32814a9908d17c87f131a963367424990bf62e956b2605db9639c60405cf84276485781d6b3cbedc3/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The application at https://docs.dnrec.delaware.gov/2689258/4f748acf45ca65e32814a9908d17c87f131a963367424990bf62e956b2605db9639c60405cf84276485781d6b3cbedc3/, Section 2, Facility Description, lists boilers EM3, EM4 and EM5 as the 'electricity-generating boiler units' that burn natural gas. The black start emergency generator is separate equipment, not a unit here. - No document calls this unit backup power, so the value stays no. Still operating per EIA October 2026. No retirement, mothball or sale found. Owner, location and backup power sources are reported.

### G100000402547 / Edge Moor Power Plant / 4
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 4 (G100000402547) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://docs.dnrec.delaware.gov/2689258/4f748acf45ca65e32814a9908d17c87f131a963367424990bf62e956b2605db9639c60405cf84276485781d6b3cbedc3/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The application at https://docs.dnrec.delaware.gov/2689258/4f748acf45ca65e32814a9908d17c87f131a963367424990bf62e956b2605db9639c60405cf84276485781d6b3cbedc3/, Section 2, Facility Description, lists boilers EM3, EM4 and EM5 as the 'electricity-generating boiler units' that burn natural gas. The black start emergency generator is separate equipment, not a unit here. - No document calls this unit backup power, so the value stays no. Still operating per EIA October 2026. No retirement, mothball or sale found. Owner, location and backup power sources are reported.

### G100000402548 / Edge Moor Power Plant / 5
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 5 (G100000402548) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://docs.dnrec.delaware.gov/2689258/4f748acf45ca65e32814a9908d17c87f131a963367424990bf62e956b2605db9639c60405cf84276485781d6b3cbedc3/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The application at https://docs.dnrec.delaware.gov/2689258/4f748acf45ca65e32814a9908d17c87f131a963367424990bf62e956b2605db9639c60405cf84276485781d6b3cbedc3/, Section 2, Facility Description, lists boilers EM3, EM4 and EM5 as the 'electricity-generating boiler units' that burn natural gas. The black start emergency generator is separate equipment, not a unit here. - No document calls this unit backup power, so the value stays no. Still operating per EIA October 2026. No retirement, mothball or sale found. Owner, location and backup power sources are reported.

### G100000401580 / Energy Center Dover power plant / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000401580) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://docs.dnrec.delaware.gov/2975731/b498bdb8e27f391cb0d0aef478f5e6ccbf8e00eac9368e60220d4fa7a204751dd29b29b93cd869599ffaf4ead744c1df/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open the DNREC draft Title V permit at https://docs.dnrec.delaware.gov/2975731/b498bdb8e27f391cb0d0aef478f5e6ccbf8e00eac9368e60220d4fa7a204751dd29b29b93cd869599ffaf4ead744c1df/. It lists the 'Combined Cycle Combustion Turbine' with a duct burner and the 'Simple Cycle 50 MWe Stationary Combustion Gas Turbine' as the plant's main generating equipment, with no mention of backup or emergency service. - EIA lists the plant as an independent power producer with combined heat and power, selling power. So the value stays no. The document implies this and does not use the words backup power. - The permit only implies the value. It never says the turbines are not backup units, so the confidence stays medium.

### G100000403858 / Energy Center Dover power plant / KD-2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit KD-2 (G100000403858) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://docs.dnrec.delaware.gov/2975731/b498bdb8e27f391cb0d0aef478f5e6ccbf8e00eac9368e60220d4fa7a204751dd29b29b93cd869599ffaf4ead744c1df/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - Open the DNREC draft Title V permit at https://docs.dnrec.delaware.gov/2975731/b498bdb8e27f391cb0d0aef478f5e6ccbf8e00eac9368e60220d4fa7a204751dd29b29b93cd869599ffaf4ead744c1df/. It lists the 'Combined Cycle Combustion Turbine' with a duct burner and the 'Simple Cycle 50 MWe Stationary Combustion Gas Turbine' as the plant's main generating equipment, with no mention of backup or emergency service. - EIA lists the plant as an independent power producer with combined heat and power, selling power. So the value stays no. The document implies this and does not use the words backup power. - The permit only implies the value. It never says the turbines are not backup units, so the confidence stays medium.

### G100000402045 / Garrison energy center / GEC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit GEC1 (G100000402045) as no. It is still correct. Add the 2 links below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://docs.dnrec.delaware.gov/3022047/ebb3a179729ae6d01251cfc07d2799af0b4d53cfb288b320f7a723cac0c872dc4ddcc29c7014ff58477a27b7f3f3a8f7/ (ok=True, contains_value=True)
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup power: - The DNREC draft Title V permit renewal at https://docs.dnrec.delaware.gov/3022047/ebb3a179729ae6d01251cfc07d2799af0b4d53cfb288b320f7a723cac0c872dc4ddcc29c7014ff58477a27b7f3f3a8f7/ describes Garrison Energy Center as 'a recently constructed 309 MW electric power generating facility' with a natural gas combined cycle unit and ultra low sulfur diesel only as a backup fuel. It describes routine power generation, not a backup engine. - The October 2026 EIA-860M table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx lists generators CTG1 and STG2 at plant 57349 as operating, sector IPP Non-CHP, which fits a plant that sells power. - So the value 'no' stays. The unit is still operating. The EIA-860M table for October 2026 lists CTG1 at 235.0 MW and STG2 at 126.0 MW at plant 57349, both operating, which sum to 361 MW and match GEM. The PJM deactivation notices page showed no notice for this plant. No change of owner since the Vistra purchase already cited was found.

### G100000402140 / Hay Road power station / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000402140) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The October 2026 EIA-860M table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx lists generators HR1 to HR4 at plant 7153, operating, sector IPP Non-CHP, which is an independent power producer selling to the grid. - No document describes a backup role. This only implies the value, so the confidence is medium. Still operating. The EIA monthly file for October 2026 gives a nameplate sum of 536.0 MW for HR1 to HR4, so the capacity is changed from 566.0 MW.

### G100000402141 / Hay Road power station / CC2
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only))*
**Action:** Set Capacity (MW) of unit CC2 (G100000402141) to 562.2. It now says 627.0. Add the link below to the Capacity Data Source box. Keep the links already there.
- `Capacity (MW)`: `627.0` -> `562.2`
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Capacity: - Open https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet, plant 7153. - Generators HR5, HR6 and HR7 are each 122.4 MW and HR8 is 195.0 MW. They are all operating, and they sum to 562.2 MW. - GEM shows 627.0 MW. The sum of the nameplate figures is 562.2 MW, so I propose 562.2 MW. Still operating. The nameplate sum from EIA-860M is 562.2 MW, not 627 MW.

### G100000402141 / Hay Road power station / CC2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC2 (G100000402141) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The October 2026 EIA-860M table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx lists HR5 to HR8 at plant 7153 as operating, sector IPP Non-CHP. - No document describes a backup role. This only implies the value.

### G100000402230 / McKee Run power station / 3
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 3 (G100000402230) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The October 2026 EIA-860M table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx lists McKee Run unit 3 on the Retired sheet as a 113.6 MW natural gas steam turbine, in service May 1975, retired May 2021. - No document describes a backup role. This only implies the value. Retired status is confirmed by the EIA-860M Retired sheet: unit 3, retired May 2021, matching GEM's retired year 2021. Units 1 and 2 of 18.8 MW each retired in 2017 and are not in GEM.

### G100000402676 / Warren F Sam Beasley generation station / 2
*change to an existing unit; checklist rows 37 (IRP box ticked on every IRP project (US only)), 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 2 (G100000402676) as no. It is still correct. Add the 2 links below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://documents.dnrec.delaware.gov/energy/office/Grid-Analysis-Final-Report-20260730.pdf (ok=True, contains_value=True)
  - Backup Power Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup power: - The DNREC Grid Analysis Final Report at https://documents.dnrec.delaware.gov/energy/office/Grid-Analysis-Final-Report-20260730.pdf calls the plant 'DEMEC's Beasley Power Station, an approximately 100 MW natural gas-fired peaking power plant'. A peaking plant sells power to the grid. - The same paragraph says the Town of Smyrna can island itself from the grid using the plant as a microgrid, and has done so occasionally. That is an occasional use, not the plant's main role. - The October 2026 EIA-860M table at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx lists generator 002 at plant 7962 as operating, 51.0 MW, sector Electric Utility. - So the value 'no' stays. Still operating. EIA-860M for October 2026 lists generator 002 at 51.0 MW, operating since 2012, gas turbine. No retirement notice found.

### Starwood Delaware City Data Center power station
*new plant; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
**Action:** Create the Starwood Delaware City Data Center power station with the four unit rows below, status cancelled with cancellation year 2026. Put the application, the denial, the board's order and the withdrawn appeal in the timeline and Status Detail. Name Project Washington in Project Links.
- `State/Province`: `` -> `Delaware`
- `Local area (taluk, county)`: `` -> `New Castle`
- `City`: `` -> `Delaware City`
- `Other Name(s)`: `` -> `Project Washington; Starwood Digital Ventures data center campus`
- `Latitude`: `` -> `39.598`
- `Longitude`: `` -> `-75.640`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `Starwood Digital Ventures [100%]`
- milestone `pre-construction`: October 2025 (https://documents.dnrec.delaware.gov/Admin/Public-Notices/CCE20250425/status-decision-application.pdf)
- milestone `cancelled`: July 2026 (https://www.newsfromthestates.com/article/project-washington-pulls-appeal-data-center-wont-proceed-under-current-plan)
- unit P1-EG `Fuel`: `fossil liquids: diesel`
- unit P1-EG `Status`: `cancelled`
- unit P1-EG `Turbine/Engine Technology`: `internal combustion`
- unit P1-EG `Number Of Engines`: `252`
- unit P1-EG `Capacity Per Engine`: `3.0`
- unit P1-EG `Capacity (MW)`: `756.0`
- unit P1-EG `Cancellation year`: `2026`
- unit P1-EG `Captive industry use`: `power`
- unit P1-EG `Captive industry type`: `data center`
- unit P1-EG `Captive non-industry use`: `none`
- unit P1-EG `Backup Power`: `yes`
- unit P1-EG milestone `pre-construction`: October 2025 (https://documents.dnrec.delaware.gov/Admin/Public-Notices/CCE20250425/status-decision-application.pdf)
- unit P1-EG milestone `cancelled`: July 2026 (https://www.newsfromthestates.com/article/project-washington-pulls-appeal-data-center-wont-proceed-under-current-plan)
- unit P1-HG `Fuel`: `fossil liquids: diesel`
- unit P1-HG `Status`: `cancelled`
- unit P1-HG `Turbine/Engine Technology`: `internal combustion`
- unit P1-HG `Number Of Engines`: `6`
- unit P1-HG `Capacity Per Engine`: `1.5`
- unit P1-HG `Capacity (MW)`: `9.0`
- unit P1-HG `Cancellation year`: `2026`
- unit P1-HG `Captive industry use`: `power`
- unit P1-HG `Captive industry type`: `data center`
- unit P1-HG `Captive non-industry use`: `none`
- unit P1-HG `Backup Power`: `yes`
- unit P1-HG milestone `pre-construction`: October 2025 (https://documents.dnrec.delaware.gov/Admin/Public-Notices/CCE20250425/status-decision-application.pdf)
- unit P1-HG milestone `cancelled`: July 2026 (https://www.newsfromthestates.com/article/project-washington-pulls-appeal-data-center-wont-proceed-under-current-plan)
- unit P2-EG `Fuel`: `fossil liquids: diesel`
- unit P2-EG `Status`: `cancelled`
- unit P2-EG `Turbine/Engine Technology`: `internal combustion`
- unit P2-EG `Number Of Engines`: `252`
- unit P2-EG `Capacity Per Engine`: `3.0`
- unit P2-EG `Capacity (MW)`: `756.0`
- unit P2-EG `Cancellation year`: `2026`
- unit P2-EG `Captive industry use`: `power`
- unit P2-EG `Captive industry type`: `data center`
- unit P2-EG `Captive non-industry use`: `none`
- unit P2-EG `Backup Power`: `yes`
- unit P2-EG milestone `pre-construction`: October 2025 (https://documents.dnrec.delaware.gov/Admin/Public-Notices/CCE20250425/status-decision-application.pdf)
- unit P2-EG milestone `cancelled`: July 2026 (https://www.newsfromthestates.com/article/project-washington-pulls-appeal-data-center-wont-proceed-under-current-plan)
- unit P2-HG `Fuel`: `fossil liquids: diesel`
- unit P2-HG `Status`: `cancelled`
- unit P2-HG `Turbine/Engine Technology`: `internal combustion`
- unit P2-HG `Number Of Engines`: `6`
- unit P2-HG `Capacity Per Engine`: `1.5`
- unit P2-HG `Capacity (MW)`: `9.0`
- unit P2-HG `Cancellation year`: `2026`
- unit P2-HG `Captive industry use`: `power`
- unit P2-HG `Captive industry type`: `data center`
- unit P2-HG `Captive non-industry use`: `none`
- unit P2-HG `Backup Power`: `yes`
- unit P2-HG milestone `pre-construction`: October 2025 (https://documents.dnrec.delaware.gov/Admin/Public-Notices/CCE20250425/status-decision-application.pdf)
- unit P2-HG milestone `cancelled`: July 2026 (https://www.newsfromthestates.com/article/project-washington-pulls-appeal-data-center-wont-proceed-under-current-plan)
- location now: none in GEM
- location proposed: 39.598, -75.640 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=39.59800,-75.64000&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=39.59800,-75.64000)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=39.598,-75.640 (ok=True, contains_value=False)
  - Owners Data Source: https://documents.dnrec.delaware.gov/Admin/Public-Notices/CCE20250425/status-decision-application.pdf (ok=True, contains_value=True)
  - Owners Data Source: https://documents.dnrec.delaware.gov/Admin/Public-Notices/CCE20260043/Status-Decision.pdf (ok=True, contains_value=True)
  - links: https://dnrec.delaware.gov/public-notices/cce20250425/ (ok=True, contains_value=True)
  - links: https://dnrec.delaware.gov/public-notices/cce20260043/ (ok=True, contains_value=True)
  - links: https://spotlightdelaware.org/2026/02/25/delaware-city-data-center-developer-appeals-its-coastal-zone-denial/ (ok=True, contains_value=True)
- confidence: medium (independent: )
- notes: This is the backup diesel generator fleet of Starwood Digital Ventures' Project Washington data center campus north of Delaware City, New Castle County. The developer filed an application for a Coastal Zone Act status decision with the state environmental agency on October 31, 2025. The application describes 11 data center buildings in two phases. The equipment table on PDF page 42 lists 252 data center generators and 6 house generators in each phase. I counted 504 generators of 3 MW and 12 of 1.5 MW, which is 516 generators and 1,530 MW. That matches the 516 diesel tanks on PDF page 13 and the 516 generators in the state's decision. The four unit rows are one per phase and generator size: P1-EG and P2-EG hold 252 generators of 3 MW each, and P1-HG and P2-HG hold 6 house generators of 1.5 MW each. The state decided on February 3, 2026 that the project is a heavy industry use the Coastal Zone Act prohibits, mainly because of this generator and tank fleet. The Coastal Zone Industrial Control Board affirmed that decision on April 17, 2026. Starwood appealed to the Superior Court and withdrew the appeal in early July 2026, according to a Spotlight Delaware article of August 28, 2026 republished by News From The States. The status is cancelled, not shelved. The state's denial is final and no appeal is pending, so this fleet cannot be built in this design. GEM's cancelled status covers a project stopped by a government, and here the state's decision stopped it. Starwood told the reporter it is looking for a path forward with state and local regulators. A new design would need a new application and would be a new entry. The cancellation year is 2026, the month the appeal ended. The timeline has the application in October 2025 as the pre-construction step. The campus would also draw up to 1.2 GW from Delmarva Power. That is a load, not a generator. The point is my estimate between the two parcels on Hamburg Road, River Road and Governor Lea Road, so it is approximate.

## Checklist group 8. New to the tracker

New plants and units ready to add, candidates to watch, and the possible-updates rows.

### Delaware City Plant power station / 4
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
- `Fuel`: `` -> `fossil gas: natural gas`
- `Status`: `` -> `announced`
- `Capacity (MW)`: `` -> `82.7`
- `Start year`: `` -> `2029`
- `Turbine/Engine Technology`: `` -> `unknown`
- `Owner(s)`: `` -> `Delaware City Refining Company LLC [100%]`
- milestone `announced`: April 2026 (https://www.interconnection.fyi/project/pjm-c01-1793)
  - Fuel Data Source: https://www.interconnection.fyi/project/pjm-c01-1793 (ok=True, contains_value=True)
  - Status Data Source: https://www.interconnection.fyi/project/pjm-c01-1793 (ok=True, contains_value=True)
  - Status Data Source: https://www.delawarebusinessnow.com/news/green_biz/indian-river-gas-fired-site-makes-list-of-proposed-power-plants/article_a35727ab-62d1-4a53-8434-7cbccb298688.html (ok=True, contains_value=True)
  - Capacity Data Source: https://www.interconnection.fyi/project/pjm-c01-1793 (ok=True, contains_value=True)
  - Start Year Data Source: https://www.interconnection.fyi/project/pjm-c01-1793 (ok=True, contains_value=True)
  - Owners Data Source: https://www.interconnection.fyi/project/pjm-c01-1793 (ok=True, contains_value=True)
  - Owners Data Source: https://www.delawarebusinessnow.com/news/green_biz/indian-river-gas-fired-site-makes-list-of-proposed-power-plants/article_a35727ab-62d1-4a53-8434-7cbccb298688.html (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.interconnection.fyi/project/pjm-c01-1793 (ok=True, contains_value=True)
- notes: PJM first-cycle request C01-1793 was filed April 24, 2026 by Delaware City Refining Company LLC, the refinery's owner. It is natural gas at the Reybold 138 kV point in New Castle County, with a requested in-service date of January 1, 2029. Reybold is the refinery's own connection point: PJM's older requests there are the refinery's units, such as X3-070, 'PBF Delaware City Refinery Units G3, G6 & G7'. So the request is placed at the Delaware City Plant power station and not at a new site. PJM's row gives three figures. The maximum facility output is 266.0 MW, which covers the whole connection with the existing units. The energy figure is 82.7 MW, the new output this request adds. The capacity figure is 65.7 MW, the part sold as capacity. I used 82.7 MW as the new unit's nameplate because it is the output the request adds. The 266.0 MW is about CT1 and CT2 at 92 MW each plus 82.7 MW, which fits a new unit of about 82.7 MW. Delaware Business Now wrote on August 5, 2026 that PJM's list included 'the Reybold gas-fired plant proposed by Delaware City Refining Co.' The unit name 4 follows CT1, CT2 and G3. The start year 2029 is the requested in-service date. The technology is unknown because no source names it. The status is announced, from a queue entry. See the question on this plant about whether it replaces G3. For the technology I searched the PJM row, the interconnection.fyi page, the Delaware Business Now article, the refinery's 2020 proposed Title V permit and news searches for a turbine or engine order by the refinery. None names a design, so the technology is unknown.

### Indian River power station / 5
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Add unit 5 to Indian River power station: natural gas, technology unknown, 1,496.3 MW, cancelled in 2026, with the timeline below.
- `Fuel`: `` -> `fossil gas: natural gas`
- `Status`: `` -> `cancelled`
- `Capacity (MW)`: `` -> `1496.3`
- `Cancellation year`: `` -> `2026`
- `Turbine/Engine Technology`: `` -> `unknown`
- `Owner(s)`: `` -> `NRG Indian River Energy Center LLC [100%]`
- milestone `announced`: February 2026 (https://www.interconnection.fyi/project/pjm-c01-1130)
- milestone `cancelled`: September 2026 (https://www.interconnection.fyi/project/pjm-c01-1130)
  - Fuel Data Source: https://www.interconnection.fyi/project/pjm-c01-1130 (ok=True, contains_value=True)
  - Status Data Source: https://www.interconnection.fyi/project/pjm-c01-1130 (ok=True, contains_value=True)
  - Status Data Source: https://www.delawarebusinessnow.com/news/green_biz/indian-river-gas-fired-site-makes-list-of-proposed-power-plants/article_a35727ab-62d1-4a53-8434-7cbccb298688.html (ok=True, contains_value=True)
  - Capacity Data Source: https://www.interconnection.fyi/project/pjm-c01-1130 (ok=True, contains_value=True)
  - Cancellation year Data Source: https://www.interconnection.fyi/project/pjm-c01-1130 (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.interconnection.fyi/project/pjm-c01-1130 (ok=True, contains_value=True)
  - Owners Data Source: https://www.interconnection.fyi/project/pjm-c01-1130 (ok=True, contains_value=True)
- notes: PJM first-cycle request C01-1130 was filed February 23, 2026 by NRG Indian River Energy Center LLC for natural gas at the Indian River 230 kV point in Sussex County, with a requested in-service date of December 15, 2031. Indian River is its own GEM plant, the retired coal station near Millsboro, so the request is a new unit at that plant and not at Delaware City. GEM holds coal units 1 to 4 there, so the new unit is named 5. PJM's row gives 1,496.3 MW as both the maximum facility output and the energy figure, and 1,450.2 MW as the capacity figure. I used 1,496.3 MW because it is the full output the request asks for. The project was public. Delaware Business Now reported on August 5, 2026 that an Indian River conversion to natural gas was on PJM's first-cycle list. Spotlight Delaware reported on April 3, 2026 that two state senators planned to meet NRG about a gas plant there, while NRG called its plans undetermined. PJM shows the request withdrawn on September 24, 2026. No newer request at Indian River is in PJM's list, and no NRG statement about a gas plant was found. The unit is added as cancelled with cancellation year 2026 because the only filing for it was withdrawn. See the question on this plant. The status, capacity and withdrawal rest on a site that copies PJM's list, so they need a second source to count as confirmed. For the technology I searched the PJM row, the interconnection.fyi page, the Delaware Business Now and Spotlight Delaware articles, NRG's comment letter of August 14, 2026 to the state, NRG's news releases and news searches for a turbine order at Indian River. None names a turbine, engines or a combined cycle, so the technology is unknown.

### G100000402045 / Garrison energy center / GEC1
*question about existing data; checklist rows 51 (Newly announced projects checked)*
- about: existence
- question: Is the 451 MW Garrison UNIT2 on the Sierra Club list a real unit?
- finding: PJM queue entry AA2-069 is a 451 MW natural gas request at the Cartanza 230 kV point, queued February 2015 and withdrawn. It matches the 451 MW figure. The permit documents for Garrison describe one 309 MW combined cycle unit, and the EIA-860M table for October 2026 shows only CTG1 and STG2.
- recommendation: Do not add a unit. The 451 MW row is a withdrawn grid request that was never built, so leave GEM's single unit GEC1 as it is.
- notes: PJM queue page: https://www.pjm.com/planning/service-requests/serial-service-request-status lists AA2-069 as withdrawn. The Sierra Club list is a reference only and is not cited. The EIA-860M file at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx holds plant 57349 with two generators only.

## Checklist group Other

### Delaware City Plant power station
*question about existing data*
- about: other
- question: Is PJM request C01-1793 a new gas unit at the Delaware City refinery power plant, or a restart or replacement of the mothballed G3?
- finding: PJM first-cycle request C01-1793 by Delaware City Refining Company LLC asks for 82.7 MW of new gas output at Reybold 138 kV, with total facility output of 266.0 MW, in service 2029. The total fits CT1 and CT2 plus about 82.7 MW. No document says whether this is a new unit or G3 brought back.
- recommendation: Add the new unit 4 at announced with 82.7 MW. If the refinery, the state or a later PJM study says it is G3 or a re-rating, move the capacity and status onto that unit and drop unit 4.
  - links: https://www.interconnection.fyi/project/pjm-c01-1793 (ok=True, contains_value=True)
  - links: https://www.delawarebusinessnow.com/news/green_biz/indian-river-gas-fired-site-makes-list-of-proposed-power-plants/article_a35727ab-62d1-4a53-8434-7cbccb298688.html (ok=True, contains_value=True)
- notes: Sources are the interconnection.fyi page for C01-1793 and the Delaware Business Now article of August 5, 2026. The PJM row was read from the cycle list file the harvest saved on October 21, 2026, columns MFO, MW Energy and MW Capacity. PJM's page is built by a script the checker cannot read.

## Checklist group 9. Close-out

Not record-level: the sheet and doc updates, research status, and the two database checks. These boxes are ticked by hand after the edits are applied: validation_report.py --closeout must print CLOSE-OUT CLEAN (row 54) and no_tracker.py lists the units with no tracker (row 56).
