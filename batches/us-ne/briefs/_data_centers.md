# Data center sites

From the permit harvest for Nebraska dated 2026-12-10. The convention (September 2026 manual, Baird 2026-10-27): a data center backup engine fleet is a plant when the summed electrical nameplate of its generators reaches the threshold (50.0 MW). A routine-power gas or diesel plant at a data center is an add too. Capacity unknown means add with the capacity cell blank. Never a watch item for being backup. Name it "<Operator> <Place> Data Center power station", name the data center in Project Links, one unit row per permit phase or building group, fuel diesel or gas as the permit says, technology internal combustion with Number Of Engines and Capacity Per Engine from the permit, Captive industry use power, Captive industry type data center, Backup Power yes at unit level on backup units only, Captive Data Source the permit.

Answer every site below that has a task by writing batches/<tag>/coverage.json under `data_centers`, keyed by the site id: `decision` is add (with the `record_id` of the newplants record), already_in_gem (with `plant_id`), update (with the `record_id` of the updates record, when the permit disagrees with GEM), below_threshold (with `summed_nameplate_mw`, the number you added up), no_generators, not_data_center or nothing_found, plus a plain `note` saying what was read or searched. A site the harvester summed at the threshold is an add unless the note names the GEM plant that already holds the fleet. A site with no usable sum, or no document on record, is an add once you find generators; close it another way only with the number or the search you did.

## Add tasks

- Site compute-north-ne05-llc-kearney: COMPUTE NORTH NE05 LLC (operator COMPUTE NORTH NE05 LLC). The permit lists generators but no usable nameplate. Add it as a new plant with the capacity cell blank, and say in the notes what was not found. Verify the permit with the verifier, sum the generator electrical MW yourself, and write a newplants record. Coverage answer: `data_centers.compute-north-ne05-llc-kearney`. Facts: at 3215 GLOBAL DRIVE PL, Kearney; permit 114235; issued 2026-11-02; 3 engines; 3.0 MW per engine; 6.0 MW summed; fuel diesel. Permit links: https://ecmp.nebraska.gov/PublicAccess/api/Document/AZH%C3%893%C3%81w%C3%815x5xqhaihPaw5E8U2FWipExI9oI9t1fbPynMjH10ztPCiwXEfMy6LME9BqDcuFQ8YvXSrlqI0CpfH1g%3D/?ViewerMode=PDF, https://ecmp.nebraska.gov/PublicAccess/api/Document/AUwT%C3%81hhIlcOmY7AixFPXlLlPHtP50QwXjytongTVGwmcYbU7X%C3%89XJJXjI0BnVxJZAzIobmqzAsKW0X4qm6tOg42g%3D/?ViewerMode=PDF. The sum comes from DEQ Application GENERAL EMERGENCY ENGINE CONSTRUCTION (2026-11-02), DWEE record 114235. Read DEQ Issued Permit GENERAL EMERGENCY ENGINE CONSTRUCTION (2026-11-02), DWEE record 114235. It names no generator or engine. Read DEQ Application GENERAL EMERGENCY ENGINE CONSTRUCTION (2026-11-02), DWEE record 114235 (route: plain curl). From the text it lists 3 generators adding up to 6.0 MW electrical. Some generators give only horsepower, mechanical kilowatts or heat input, which is not the electrical rating.

## Search tasks for sites with no document on record

- Site fullerton-powerhouse-par-fullerton: FULLERTON POWERHOUSE PARK (operator FULLERTON POWERHOUSE PARK). No permit or filing is on record. Search the state air permit portal, the county, the utility's filings and the operator's own announcements for the generator fleet or a routine-power plant. Generators found at the threshold, or found with no usable rating, mean a newplants record and the answer add. Otherwise answer below_threshold with the sum, no_generators, not_data_center or nothing_found, and say in the note what you searched. Coverage answer: `data_centers.fullerton-powerhouse-par-fullerton`. Facts: at N 535TH ST, Fullerton; permit 71067; no usable nameplate sum; fuel unknown. No permit document is on record for this site yet. Search the state's permit portal, the county and the operator's filings for one before deciding.

## Check tasks for sites GEM already has

None.


## Sites that need no record

- fireball-group-llc-data-papillion: FIREBALL GROUP LLC DATA CENTER, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
- papillion-5-mw-data-cent-papillion: PAPILLION 5 MW DATA CENTER, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
