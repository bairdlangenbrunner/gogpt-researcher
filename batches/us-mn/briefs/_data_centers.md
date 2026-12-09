# Data center sites

From the permit harvest for Minnesota dated 2026-12-09. The convention (September 2026 manual, Baird 2026-10-27): a data center backup engine fleet is a plant when the summed electrical nameplate of its generators reaches the threshold (50.0 MW). A routine-power gas or diesel plant at a data center is an add too. Capacity unknown means add with the capacity cell blank. Never a watch item for being backup. Name it "<Operator> <Place> Data Center power station", name the data center in Project Links, one unit row per permit phase or building group, fuel diesel or gas as the permit says, technology internal combustion with Number Of Engines and Capacity Per Engine from the permit, Captive industry use power, Captive industry type data center, Backup Power yes at unit level on backup units only, Captive Data Source the permit.

Answer every site below that has a task by writing batches/<tag>/coverage.json under `data_centers`, keyed by the site id: `decision` is add (with the `record_id` of the newplants record), already_in_gem (with `plant_id`), update (with the `record_id` of the updates record, when the permit disagrees with GEM), below_threshold (with `summed_nameplate_mw`, the number you added up), no_generators, not_data_center or nothing_found, plus a plain `note` saying what was read or searched. A site the harvester summed at the threshold is an add unless the note names the GEM plant that already holds the fleet. A site with no usable sum, or no document on record, is an add once you find generators; close it another way only with the number or the search you did.

## Add tasks

No site needs an add.


## Search tasks for sites with no document on record

None.


## Check tasks for sites GEM already has

- Site amazon-amazon-data-center-power-station: Amazon Data Center power station is GEM plant Amazon Data Center power station (L100001047926). Compare the fleet size, the phases, the Backup Power box and the engine counts with the newest permit. If they agree, answer already_in_gem. If not, write an updates record and answer update. Coverage answer: `data_centers.amazon-amazon-data-center-power-station`. Facts: 250 engines; 650.0 MW summed; fuel diesel. This is a GEM data center plant in the scope (1 unit rows, 650.0 MW in GEM). No permit in the harvest matched it, so the check against the newest permit is still to do. Backup Power in GEM: no.

## Sites that need no record

- optum-c-o-united-health-chaska: Optum c/o United Health Group, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
- eagan-5-mw-data-center-eagan: Eagan 5 MW Data Center, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
- iron-gate-data-centers-e-eagan: Iron Gate Data Centers - Eagan, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
- united-health-group-next-elk-river: United Health Group Next Technology Center, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
- healthpartners-data-cent-mendota-heights: HealthPartners Data Center, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
- fairview-data-center-minneapolis: Fairview Data Center, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
- optum-technology-plymouth: Optum Technology, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
- jimnist-llc-rosemount: Jimnist LLC, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
- msp-4-shakopee: MSP 4, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
- msp-5-shakopee: MSP 5, the permit covers no generators. Answer below_threshold or no_generators in coverage.json if you cite it.
