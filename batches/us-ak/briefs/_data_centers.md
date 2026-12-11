# Data center sites

From the permit harvest for Alaska dated 2026-12-09. The convention (September 2026 manual, Baird 2026-10-27): a data center backup engine fleet is a plant when the summed electrical nameplate of its generators reaches the threshold (50.0 MW). A routine-power gas or diesel plant at a data center is an add too. Capacity unknown means add with the capacity cell blank. Never a watch item for being backup. Name it "<Operator> <Place> Data Center power station", name the data center in Project Links, one unit row per permit phase or building group, fuel diesel or gas as the permit says, technology internal combustion with Number Of Engines and Capacity Per Engine from the permit, Captive industry use power, Captive industry type data center, Backup Power yes at unit level on backup units only, Captive Data Source the permit.

Answer every site below that has a task by writing batches/<tag>/coverage.json under `data_centers`, keyed by the site id: `decision` is add (with the `record_id` of the newplants record), already_in_gem (with `plant_id`), update (with the `record_id` of the updates record, when the permit disagrees with GEM), below_threshold (with `summed_nameplate_mw`, the number you added up), no_generators, not_data_center or nothing_found, plus a plain `note` saying what was read or searched. A site the harvester summed at the threshold is an add unless the note names the GEM plant that already holds the fleet. A site with no usable sum, or no document on record, is an add once you find generators; close it another way only with the number or the search you did.

## Add tasks

No site needs an add.


## Search tasks for sites with no document on record

- Site bailey-powerhouse-bailey-powerhouse: Bailey Powerhouse (operator Bailey Powerhouse). No permit or filing is on record. Search the state air permit portal, the county, the utility's filings and the operator's own announcements for the generator fleet or a routine-power plant. Generators found at the threshold, or found with no usable rating, mean a newplants record and the answer add. Otherwise answer below_threshold with the sum, no_generators, not_data_center or nothing_found, and say in the note what you searched. Coverage answer: `data_centers.bailey-powerhouse-bailey-powerhouse`. Facts: permit AQ0108TVP06P, AQ0108CPT01P (9713-AC017), AQ0108MSS03P; no usable nameplate sum; fuel unknown. No permit document is on record for this site yet. Search the state's permit portal, the county and the operator's filings for one before deciding.

## Check tasks for sites GEM already has

- Site stak-energy-corporation-deadhorse: STAK Energy Campus is GEM plant STAK Energy Campus (L100001084867). Compare the fleet size, the phases, the Backup Power box and the engine counts with the newest permit. If they agree, answer already_in_gem. If not, write an updates record and answer update. Coverage answer: `data_centers.stak-energy-corporation-deadhorse`. Facts: at Deadhorse; 3000.0 MW summed; fuel natural gas. This is a GEM data center plant in the scope (1 unit rows, 3,000.0 MW in GEM). No permit in the harvest matched it, so the check against the newest permit is still to do. Backup Power in GEM: no.

## Sites that need no record

None.

