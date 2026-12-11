# Links already in the database: Missouri

Read 2026-12-10. 95 unit rows, 88 distinct web addresses in the Data Source boxes (hydrogen boxes skipped).

- Live: 85
- Gone from the old address: 3
  - With a saved copy that shows the value: 1
  - Without one: 2 (1 of the gone addresses have no saved copy at all)
- Refuse robots or need a sign-in, so not judged: 0
- Could not tell (server errors and similar, try again later): 0

## Gone links by site

| Site | Addresses | Gone | With a saved copy that shows the value |
|---|---|---|---|
| psc.mo.gov | 1 | 1 | 0 |
| www.aeci.org | 2 | 1 | 1 |
| www.ameren.com | 3 | 1 | 0 |

## Saved copies that show the value (3 unit boxes)

These were added to the staging file.

- Turney Energy Center power station, unit 1, Status Data Source: https://www.aeci.org/resources/natural-gas/turney/  
  saved copy: https://web.archive.org/web/20250125093335/https://www.aeci.org/resources/natural-gas/turney/
- Turney Energy Center power station, unit 1, Start Year Data Source: https://www.aeci.org/resources/natural-gas/turney/  
  saved copy: https://web.archive.org/web/20250125093335/https://www.aeci.org/resources/natural-gas/turney/
- Turney Energy Center power station, unit 1, Owners Data Source: https://www.aeci.org/resources/natural-gas/turney/  
  saved copy: https://web.archive.org/web/20250125093335/https://www.aeci.org/resources/natural-gas/turney/

## Gone links the sweep must replace (6 unit boxes)

Each of these needs a new source for the same value. The old link stays in the box.

- Mullin Creek Generating Station, unit MC1, Status Data Source (Status: pre-construction): https://psc.mo.gov/Electric/PSC_Grants_CCNs_to_Evergy_for_Construction_Operation_of_Natural_Gas_and_Solar_Electric_Generation_Facilities--pr-26-09  
  no saved copy
- Mullin Creek Generating Station, unit MC2, Status Data Source (Status: pre-construction): https://psc.mo.gov/Electric/PSC_Grants_CCNs_to_Evergy_for_Construction_Operation_of_Natural_Gas_and_Solar_Electric_Generation_Facilities--pr-26-09  
  no saved copy
- Turney Energy Center power station, unit 1, Fuel Data Source (Fuel: fossil gas: natural gas, fossil liquids: fuel oil, other: hydrogen (unknown) [30%]): https://www.aeci.org/resources/natural-gas/turney/  
  missing expected content: ['hydrogen (unknown) [30%]']
- Turney Energy Center power station, unit 1, Capacity Data Source (Capacity (MW): 419.0): https://www.aeci.org/resources/natural-gas/turney/  
  missing expected content: ['419']
- Meramec Power Plant, unit GT1, Owners Data Source (Owner(s): Union Electric Co [100%]): https://www.ameren.com/missouri/company/about-ameren/energy-centers  
  missing expected content: ['Union Electric Co']
- Meramec Power Plant, unit GT2, Owners Data Source (Owner(s): Union Electric Co [100%]): https://www.ameren.com/missouri/company/about-ameren/energy-centers  
  missing expected content: ['Union Electric Co']
