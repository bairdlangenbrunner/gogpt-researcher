# Data center sites

From the permit harvest for West Virginia dated 2026-12-09. The convention (September 2026 manual, Baird 2026-10-27): a data center backup engine fleet is a plant when the summed electrical nameplate of its generators reaches the threshold (50.0 MW). A routine-power gas or diesel plant at a data center is an add too. Capacity unknown means add with the capacity cell blank. Never a watch item for being backup. Name it "<Operator> <Place> Data Center power station", name the data center in Project Links, one unit row per permit phase or building group, fuel diesel or gas as the permit says, technology internal combustion with Number Of Engines and Capacity Per Engine from the permit, Captive industry use power, Captive industry type data center, Backup Power yes at unit level on backup units only, Captive Data Source the permit.

Answer every site below that has a task by writing batches/<tag>/coverage.json under `data_centers`, keyed by the site id: `decision` is add (with the `record_id` of the newplants record), already_in_gem (with `plant_id`), update (with the `record_id` of the updates record, when the permit disagrees with GEM), below_threshold (with `summed_nameplate_mw`, the number you added up), no_generators, not_data_center or nothing_found, plus a plain `note` saying what was read or searched. A site the harvester summed at the threshold is an add unless the note names the GEM plant that already holds the fleet. A site with no usable sum, or no document on record, is an add once you find generators; close it another way only with the number or the search you did.

## Add tasks

No site needs an add.


## Search tasks for sites with no document on record

None.


## Check tasks for sites GEM already has

- Site transgas-development-sys-adams-fork-harl: Adams Fork Harless Data Center Energy Campus is GEM plant Adams Fork Harless Data Center Energy Campus (L100001080765). Compare the fleet size, the phases, the Backup Power box and the engine counts with the newest permit. If they agree, answer already_in_gem. If not, write an updates record and answer update. Coverage answer: `data_centers.transgas-development-sys-adams-fork-harl`. Facts: 117 engines; 2457.0 MW summed; fuel dual. This is a GEM data center plant in the scope (1 unit rows, 2,457.0 MW in GEM). No permit in the harvest matched it, so the check against the newest permit is still to do. Backup Power in GEM: no.
- Site fundamental-data-ridgeline-facility-powe: Ridgeline Facility power station is GEM plant Ridgeline Facility power station (L100001046933). Compare the fleet size, the phases, the Backup Power box and the engine counts with the newest permit. If they agree, answer already_in_gem. If not, write an updates record and answer update. Coverage answer: `data_centers.fundamental-data-ridgeline-facility-powe`. Facts: 1656.0 MW summed; fuel dual. This is a GEM data center plant in the scope (1 unit rows, 1,656.0 MW in GEM). No permit in the harvest matched it, so the check against the newest permit is still to do. Backup Power in GEM: no.
- Site monarch-cloud-campus-llc-point-pleasant: Power Pleasant Campus power station is GEM plant Power Pleasant Campus power station (L100001080757). Compare the fleet size, the phases, the Backup Power box and the engine counts with the newest permit. If they agree, answer already_in_gem. If not, write an updates record and answer update. Coverage answer: `data_centers.monarch-cloud-campus-llc-point-pleasant`. Facts: at Point Pleasant; 912 engines; 8313.6 MW summed; fuel dual. This is a GEM data center plant in the scope (3 unit rows, 8,313.6 MW in GEM). No permit in the harvest matched it, so the check against the newest permit is still to do. Backup Power in GEM: no, yes.
- Site transgas-development-sys-wharnecliffe: Adams Fork Data Center Energy Campus is GEM plant Adams Fork Data Center Energy Campus (L100001080767). Compare the fleet size, the phases, the Backup Power box and the engine counts with the newest permit. If they agree, answer already_in_gem. If not, write an updates record and answer update. Coverage answer: `data_centers.transgas-development-sys-wharnecliffe`. Facts: at Wharnecliffe; 117 engines; 2457.0 MW summed; fuel dual. This is a GEM data center plant in the scope (1 unit rows, 2,457.0 MW in GEM). No permit in the harvest matched it, so the check against the newest permit is still to do. Backup Power in GEM: no.

## Sites that need no record

None.

