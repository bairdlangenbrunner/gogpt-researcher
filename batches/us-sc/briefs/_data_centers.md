# Data center sites

From the permit harvest for South Carolina dated 2026-12-10. The convention (September 2026 manual, Baird 2026-10-27): a data center backup engine fleet is a plant when the summed electrical nameplate of its generators reaches the threshold (50.0 MW). A routine-power gas or diesel plant at a data center is an add too. Capacity unknown means add with the capacity cell blank. Never a watch item for being backup. Name it "<Operator> <Place> Data Center power station", name the data center in Project Links, one unit row per permit phase or building group, fuel diesel or gas as the permit says, technology internal combustion with Number Of Engines and Capacity Per Engine from the permit, Captive industry use power, Captive industry type data center, Backup Power yes at unit level on backup units only, Captive Data Source the permit.

Answer every site below that has a task by writing batches/<tag>/coverage.json under `data_centers`, keyed by the site id: `decision` is add (with the `record_id` of the newplants record), already_in_gem (with `plant_id`), update (with the `record_id` of the updates record, when the permit disagrees with GEM), below_threshold (with `summed_nameplate_mw`, the number you added up), no_generators, not_data_center or nothing_found, plus a plain `note` saying what was read or searched. A site the harvester summed at the threshold is an add unless the note names the GEM plant that already holds the fleet. A site with no usable sum, or no document on record, is an add once you find generators; close it another way only with the number or the search you did.

## Add tasks

- Site valara-valara: Valara (operator Valara). The permit lists generators but no usable nameplate. Add it as a new plant with the capacity cell blank, and say in the notes what was not found. Verify the permit with the verifier, sum the generator electrical MW yourself, and write a newplants record. Coverage answer: `data_centers.valara-valara`. Facts: 1 engines; no usable nameplate sum; fuel diesel. Permit links: https://des.sc.gov/sites/des/files/Documents/BAQ/Valara/DepartmentDecision.pdf, https://des.sc.gov/sites/des/files/Documents/BAQ/Valara/ResponsetoComments.pdf, https://des.sc.gov/sites/des/files/Documents/BAQ/Valara/ModelingSummary.pdf, https://des.sc.gov/sites/des/files/Documents/BAQ/Valara/ConstructionPermit.pdf, https://des.sc.gov/sites/des/files/Documents/BAQ/Valara/StatementofBasis.pdf, https://des.sc.gov/sites/des/files/Documents/BAQ/Valara/LettertoCommenters.pdf. The sum comes from Modeling Summary. Read Department Decision. It names no generator or engine. Read Response to Comments. It names no generator or engine. Read Modeling Summary. It lists 1 generator or engine units (from the text) but gives horsepower, mechanical kilowatts or heat input, not an electrical rating, so no sum is possible. Some generators give only horsepower, mechanical kilowatts or heat input, which is not the electrical rating. Read Permit. It names no generator or engine. Read Statement of Basis. It lists 1 generator or engine units (from the text) but gives horsepower, mechanical kilowatts or heat input, not an electrical rating, so no sum is possible. Some generators give only horsepower, mechanical kilowatts or heat input, which is not the electrical rating. Read Letter to Citizens. It names no generator or engine.

## Search tasks for sites with no document on record

None.


## Check tasks for sites GEM already has

- Site valara-holdings-llc-100-spartanburg: Valara Holdings High Performance Compute Center power station is GEM plant Valara Holdings High Performance Compute Center power station (L100001084659). Compare the fleet size, the phases, the Backup Power box and the engine counts with the newest permit. If they agree, answer already_in_gem. If not, write an updates record and answer update. Coverage answer: `data_centers.valara-holdings-llc-100-spartanburg`. Facts: at Spartanburg; 35 engines; 459.4 MW summed; fuel natural gas. This is a GEM data center plant in the scope (3 unit rows, 459.4 MW in GEM). No permit in the harvest matched it, so the check against the newest permit is still to do. Backup Power in GEM: no.

## Sites that need no record

None.

