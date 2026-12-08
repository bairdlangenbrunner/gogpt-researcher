# Links already in the database: Arizona

Read 2026-12-01. 128 unit rows, 85 distinct web addresses in the Data Source boxes (hydrogen boxes skipped).

- Live: 81
- Gone from the old address: 3
  - With a saved copy that shows the value: 2
  - Without one: 1 (1 of the gone addresses have no saved copy at all)
- Refuse robots or need a sign-in, so not judged: 0
- Could not tell (server errors and similar, try again later): 1

## Gone links by site

| Site | Addresses | Gone | With a saved copy that shows the value |
|---|---|---|---|
| www.aps.com | 4 | 1 | 1 |
| www.maricopa.gov | 2 | 1 | 0 |
| www.tep.com | 2 | 1 | 1 |

## Saved copies that show the value (3 unit boxes)

These are ready to stage. Run again without --dry-run, after the assembler, to stage them.

- Sundance power station, unit CT11-12, Fuel Data Source: https://www.aps.com/en/About/Construction-and-Power-Line-Siting/Reliability-upgrades/Sundance-Project  
  saved copy: https://web.archive.org/web/20251011132752/https://www.aps.com/en/About/Construction-and-Power-Line-Siting/Reliability-upgrades/Sundance-Project
- Sundance power station, unit CT11-12, Start Year Data Source: https://www.aps.com/en/About/Construction-and-Power-Line-Siting/Reliability-upgrades/Sundance-Project  
  saved copy: https://web.archive.org/web/20251011132752/https://www.aps.com/en/About/Construction-and-Power-Line-Siting/Reliability-upgrades/Sundance-Project
- H. Wilson Sundt Generating Station, unit Unit 4, timepoint 2, Start Year Data Source: https://www.tep.com/news/tep-to-end-use-of-coal-switch-primarily-to-natural-gas-at-tucson-power-plant/  
  saved copy: https://web.archive.org/web/20241107133459/https://www.tep.com/news/tep-to-end-use-of-coal-switch-primarily-to-natural-gas-at-tucson-power-plant/

## Gone links the sweep must replace (6 unit boxes)

Each of these needs a new source for the same value. The old link stays in the box.

- Sundance power station, unit CT11-12, Capacity Data Source (Capacity (MW): 99.2): https://www.aps.com/en/About/Construction-and-Power-Line-Siting/Reliability-upgrades/Sundance-Project  
  missing expected content: ['99.2']
- Sundance power station, unit CT11-12, Status Data Source (Status: pre-construction): https://www.aps.com/en/About/Construction-and-Power-Line-Siting/Reliability-upgrades/Sundance-Project  
  missing expected content: ['pre-construction']
- Sundance power station, unit CT11-12, Turbine/Engine Technology Data Source (Turbine/Engine Technology: gas turbine): https://www.aps.com/en/About/Construction-and-Power-Line-Siting/Reliability-upgrades/Sundance-Project  
  missing expected content: ['gas turbine']
- Red Hawk power station, unit GT, Status Data Source (Status: construction): https://www.maricopa.gov/DocumentCenter/View/106221/F000040-APS-Redhawk-Generating-Facility-Mod-App-PDF  
  no saved copy
- Red Hawk power station, unit GT, Turbine/Engine Equipment Data Source (Equipment Manufacturer/Model: GE Vernova: LM6000PC): https://www.maricopa.gov/DocumentCenter/View/106221/F000040-APS-Redhawk-Generating-Facility-Mod-App-PDF  
  no saved copy
- H. Wilson Sundt Generating Station, unit Unit 4, timepoint 2, Status Data Source (Status: operating): https://www.tep.com/news/tep-to-end-use-of-coal-switch-primarily-to-natural-gas-at-tucson-power-plant/  
  missing expected content: ['operating']

## Not judged

- unclear: https://www.sierraclub.org/press-releases/2025/11/advocates-pleased-deadly-springerville-plant-will-stop-burning-coal-raise  
  HTTP 302
