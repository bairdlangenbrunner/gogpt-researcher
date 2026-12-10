# South Dakota interconnection queues, gas and oil (2026-12-08)

A queue entry is a lead, not proof that a plant exists or will be built. The queue file or page below is the citation.

## Sources

- MISO generator interconnection queue (includes ERAS rows): open JSON https://www.misoenergy.org/api/giqueue/getprojects, plain GET; 4122 projects, 45 in South Dakota, 23 state-hidden leads of the state's own owners, 0 ERAS rows, 158 state-hidden entries of owners shared with other states not kept, 68 entries with neither state nor owner shown (https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/)
- SPP generator interconnection active queue (includes ERAS rows): open CSV https://opsportal.spp.org/Studies/GenerateActiveCSV, plain GET; last updated 2026-12-08; 1018 requests, 13 in South Dakota, 1 gas or oil, 0 thermal with no fuel shown (https://opsportal.spp.org/Studies/GIActive)
- WAPA UGP: NO READER: pull_queues.py cannot read the WAPA UGP queue yet; read it by hand and answer it in coverage.json under queues, key "market WAPA UGP" ()

## Completeness

- MISO generator interconnection queue (includes ERAS rows): 4122 rows read, 68 for the state, 3 gas or oil, 18 fuel not shown
- SPP generator interconnection active queue (includes ERAS rows): 1018 rows read, 13 for the state, 1 gas or oil, 0 fuel not shown
- WAPA UGP: NO READER: pull_queues.py cannot read the WAPA UGP queue yet; read it by hand and answer it in coverage.json under queues, key "market WAPA UGP"

Requests to answer in coverage.json under `queues`: 20.

- MISO J3400
- MISO J4479
- MISO J4492
- MISO J4375
- MISO J4453
- MISO J4374
- MISO J4422
- MISO J4240
- MISO J4311
- MISO J4335
- MISO J4366
- MISO S1160
- MISO R1000
- MISO J3941
- MISO J4297
- MISO J4280
- MISO J4300
- MISO S1047
- MISO S1046
- SPP ERAS-2025-035

## Matched to GEM plants

### Aberdeen power station (L100000402140), Aberdeen, Brown County

- SPP ERAS-2025-035; Combustion Turbine; 127.7 MW; nearest town or county: Aberdeen; IA FULLY EXECUTED/ON SCHEDULE; queued 2025-10-02; in service 2029-06-14; point of interconnection: Siebrecht 115 kV Substation; NWPS (point of interconnection or name matches the plant). Citation: https://opsportal.spp.org/Studies/GIActive

### Angus Anson power station (L100000402135), Sioux Falls, Minnehaha County

No queue entry matched.

### Astoria (Otter Tail) power station (L100000402392), Astoria, Deuel County

- MISO J3400; Hybrid; 142.2 MW; Deuel County; Active; queued 2024-03-20; in service 2028-04-19; point of interconnection: Astoria 345kV substation; OTTER TAIL POWER COMPANY OTP (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- MISO J3941; Gas; 1144 MW; Deuel County; Active; queued 2025-03-26; in service 2030-05-01; point of interconnection: Astoria 345kV substation; OTTER TAIL POWER COMPANY OTP (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- MISO J4032; Gas; 442 MW; Deuel County; Withdrawn; queued 2025-05-30; in service 2030-12-01; point of interconnection: Astoria - Brookings County 345.0kV; NORTHERN STATES POWER COMPANY (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

### Bob Glanzer Generating Station (L100000409280), , Beadle County

No queue entry matched.

### Deer Creek station (L100000401738), White, Brookings County

No queue entry matched.

### Groton generating station (L100000401739), Groton, Brown County

No queue entry matched.

### Lange Generating Station (L100001047892), , Pennington County

No queue entry matched.

### MRES Toronto Power Plant (L100001025778), Toronto, Deuel County

- MISO J3400; Hybrid; 142.2 MW; Deuel County; Active; queued 2024-03-20; in service 2028-04-19; point of interconnection: Astoria 345kV substation; OTTER TAIL POWER COMPANY OTP (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- MISO J3941; Gas; 1144 MW; Deuel County; Active; queued 2025-03-26; in service 2030-05-01; point of interconnection: Astoria 345kV substation; OTTER TAIL POWER COMPANY OTP (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- MISO J4032; Gas; 442 MW; Deuel County; Withdrawn; queued 2025-05-30; in service 2030-12-01; point of interconnection: Astoria - Brookings County 345.0kV; NORTHERN STATES POWER COMPANY (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

### Spirit Mound Station (L100000408874), Vermillion, Clay County

No queue entry matched.

### Watertown Power Plant (L100000409228), Watertown, Codington County

No queue entry matched.

## Gas and oil entries that match no GEM plant (possible new plants or uprates)


## Entries with fuel not shown (state's own transmission owner with the state blanked, a PJM entry with no fuel, or an SPP thermal entry with no fuel)

MISO blanks state, fuel, county and point of interconnection on its newest entries. Sizes of 100 MW or more are worth a look when the sweep reaches the plant's utility.

- MISO J4492; (not shown); 1200 MW; Active; queued 2026-09-11; in service 2030-07-01; point of interconnection: Coyote Switchyard - Center 345KV Switchyard 345.0kV; MONTANA-DAKOTA UTILITIES CO.MDU
- MISO J4422; (not shown); 350 MW; Clinton County; Active; queued 2026-09-12; in service 2031-05-30; point of interconnection: GREENWOOD - RAPSON 345.0kV; OTTER TAIL POWER COMPANY OTP
- MISO J4335; (not shown); 343 MW; Clay County; Active; queued 2026-09-03; in service 2031-11-30; point of interconnection: ALEXANDRIA - BISON 345.0kV; MISSOURI RIVER ENERGY SERVICES - TRANSMISSION
- MISO J4366; (not shown); 343 MW; Clay County; Active; queued 2026-09-12; in service 2031-11-30; point of interconnection: ALEXANDRIA - BISON 345.0kV; MISSOURI RIVER ENERGY SERVICES - TRANSMISSION
- MISO J4479; (not shown); 320 MW; Active; queued 2026-09-03; in service 2029-06-01; OTTER TAIL POWER COMPANY OTP
- MISO J4375; (not shown); 250 MW; Active; queued 2026-09-09; in service 2031-06-30; OTTER TAIL POWER COMPANY OTP
- MISO J4374; (not shown); 250 MW; Active; queued 2026-09-10; in service 2031-06-30; OTTER TAIL POWER COMPANY OTP
- MISO J4240; (not shown); 250 MW; Grant County; Active; queued 2026-05-13; in service 2031-06-28; point of interconnection: Big Stone South 345 kV substation; OTTER TAIL POWER COMPANY OTP
- MISO J4280; (not shown); 245.8 MW; Active; queued 2026-08-28; in service 2030-04-15; OTTER TAIL POWER COMPANY OTP
- MISO J4300; (not shown); 238.7 MW; Active; queued 2026-08-28; in service 2030-04-15; OTTER TAIL POWER COMPANY OTP
- MISO J4453; (not shown); 200 MW; Active; queued 2026-09-22; in service 2031-08-31; OTTER TAIL POWER COMPANY OTP
- MISO J4311; (not shown); 200 MW; Active; queued 2026-09-10; in service 2030-07-19; OTTER TAIL POWER COMPANY OTP
- MISO J4297; (not shown); 200 MW; Active; queued 2026-09-04; in service 2030-07-01; OTTER TAIL POWER COMPANY OTP
- MISO S1047; (not shown); 120 MW; Codington County; Active; queued 2023-10-13; in service 2026-11-01; point of interconnection: Big Stone South 230kV; OTTER TAIL POWER COMPANY OTP
- MISO S1046; (not shown); 120 MW; Codington County; Done; queued 2023-10-13; in service 2026-11-01; point of interconnection: Big Stone South 230kV; OTTER TAIL POWER COMPANY
- MISO R1000; (not shown); 103.1 MW; Morton County; Done; queued 2019-06-24; in service 2022-10-01; point of interconnection: R.M. Heskett Station; MONTANA-DAKOTA UTILITIES CO.
