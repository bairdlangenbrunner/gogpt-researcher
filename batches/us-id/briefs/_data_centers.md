# Data center sites

From the permit harvest for Idaho dated 2026-12-09. The convention (September 2026 manual, Baird 2026-10-27): a data center backup engine fleet is a plant when the summed electrical nameplate of its generators reaches the threshold (50.0 MW). A routine-power gas or diesel plant at a data center is an add too. Capacity unknown means add with the capacity cell blank. Never a watch item for being backup. Name it "<Operator> <Place> Data Center power station", name the data center in Project Links, one unit row per permit phase or building group, fuel diesel or gas as the permit says, technology internal combustion with Number Of Engines and Capacity Per Engine from the permit, Captive industry use power, Captive industry type data center, Backup Power yes at unit level on backup units only, Captive Data Source the permit.

Answer every site below that has a task by writing batches/<tag>/coverage.json under `data_centers`, keyed by the site id: `decision` is add (with the `record_id` of the newplants record), already_in_gem (with `plant_id`), update (with the `record_id` of the updates record, when the permit disagrees with GEM), below_threshold (with `summed_nameplate_mw`, the number you added up), no_generators, not_data_center or nothing_found, plus a plain `note` saying what was read or searched. A site the harvester summed at the threshold is an add unless the note names the GEM plant that already holds the fleet. A site with no usable sum, or no document on record, is an add once you find generators; close it another way only with the number or the search you did.

## Add tasks

- Site qlevr-data-centers-boise-boise: QLEVR Data Centers – Boise (operator QLEVR Data Centers – Boise). The permit lists generators but no usable nameplate. Add it as a new plant with the capacity cell blank, and say in the notes what was not found. Verify the permit with the verifier, sum the generator electrical MW yourself, and write a newplants record. Coverage answer: `data_centers.qlevr-data-centers-boise-boise`. Facts: at Boise; permit P-2026.0025; issued 2026-11-12; 6 engines; 2.0 MW per engine; 12.0 MW summed; fuel diesel. Permit links: https://www2.deq.idaho.gov/admin/LEIA/api/document/download/25563, https://www2.deq.idaho.gov/admin/LEIA/api/document/download/25565. The sum comes from P-2026.0025 QLEVR Data Centers - Statement of Basis (dated 2026-11-12). Read P-2026.0025 QLEVR Data Centers - Permit (route: plain curl). From the equipment list table (ekW ratings, bhp ignored) it lists 2 generators adding up to 4.0 MW electrical. Read P-2026.0025 QLEVR Data Centers - Statement of Basis (route: plain curl). From the equipment list table (ekW ratings, bhp ignored) it lists 6 generators adding up to 12.0 MW electrical. The equipment table adds up to less than the threshold, but a permit's table can list only the engines that permit changed, so the site stays unknown until the full fleet is checked.

## Search tasks for sites with no document on record

None.


## Check tasks for sites GEM already has

None.


## Sites that need no record

None.

