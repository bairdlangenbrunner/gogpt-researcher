## Captive power at LNG terminals in Ohio (checklist rows 6 and 44)

The LNG team keeps a sheet of LNG terminals whose on-site gas-fired generation reaches the GOGPT threshold (50 MW here). Read on 2026-12-08: https://docs.google.com/spreadsheets/d/19YvVT918PYHq_DkdvKWtoXYJ2Xl7l7R3. The rows below are the ones in Ohio, joined to the LNG tracker by Terminal ID. The sheet is a lead list, not the whole answer. Check its Qualifying rows first, but any captive LNG plant you verify at the threshold is an add, whether or not the sheet lists it (Baird, October 2026).

Rules:

1. Capacity is generating capacity only. Gas turbines that drive the refrigerant compressors (mechanical drive, shaft MW) are not power plant capacity. A row the sheet qualifies on mechanical drive alone needs its own generator sets found before anything is added; if there are none at the threshold, write a watch item saying so (drive_or_storage).
2. Captive fields: captive industry use power (or both when heat is also supplied), captive industry type LNG liquefaction. Unit naming follows GEM's existing LNG plants ("<Terminal name> power station"), one unit per generator set or per combined-cycle block.
3. Never cite gem.wiki; the sheet's own gem.wiki references are listed as not citable. Every other link must pass the verifier and state the value.
4. Terminals under "GEM lacks" are new plant candidates: research them and write a full new-plant record (shards/_state.json, newplants) with "captive_lng": true and "checks": [6, 44] as soon as one verified source names generator sets at the threshold at the terminal (the manual's ladder sets the status; a missing start year or turbine model never holds the add back). A watch item (monitor) with the same two keys, new to the tracker, with the reason, a recheck date and a watch_case, only when the generation is unnamed, under the threshold, or mechanical drive is unresolved.
5. Terminals under "Excluded" stay out unless you verify generator sets at the threshold; then it is an add like any other.
6. Captive fields are filled for every captive plant, including one that also sends power or heat out. Captive non-industry use records what is exported: power, heat, both or none.

The sheet has no row for Ohio. Nothing to add from it; if an LNG terminal in Ohio has on-site generation at the threshold, add it; a lead without a verified source is a watch item.

## Data center power, gas or diesel, routine or backup, in Ohio (checklist row 39)

Search for generation built or planned to serve data centers: backup engine fleets (diesel or gas engines listed in an air permit), on-site turbines or engines that supply routine power, and utility plants announced for a campus. Look in the air permit register and the sources in the state note, EIA-860M planned generators whose owner is a data center developer, the grid operator queue, utility filings and press. When a data center permit harvest file exists, briefs/_data_centers.md lists its sites by name; those are tasks too.

Rules (Baird 2026-10-27, from the September 2026 manual):

1. A backup engine fleet is a plant. Add it when the summed electrical nameplate of its generators reaches 50 MW, with one verified source such as the air permit. A routine-power gas or diesel plant at a data center is an add under the same rule. Capacity unknown means add with the capacity cell blank and say so in the notes. Never write a watch item because a fleet is backup power.
2. Name the plant "<Operator> <Place> Data Center power station" and name the data center in Project Links. Use one unit row per permit phase or building group, or one unit when the permit does not split the fleet.
3. Captive fields at unit level: Captive industry use power, Captive industry type data center, Captive non-industry use none (or what is exported). Backup Power is yes only for a unit that is a backup engine set; a unit that supplies routine power does not get it. Internal combustion sets carry Number Of Engines and Capacity Per Engine from the permit.
4. Capacity is generator electrical MW added up across the fleet, never engine horsepower or mechanical kilowatts. Status comes from the manual's ladder: operating when the buildings run, construction when the site is being built, pre-construction on an issued permit alone, announced on an application or notice.
5. Each new plant or unit goes in shards/_state.json under newplants or newunits with "checks": [39]. A watch item is only for the named watch cases, such as no generation named yet.

GEM plants in Ohio already marked as data-center captive. Check each one's fleet size, phases, Backup Power box and engine counts against the newest permit:

- Amazon Hilliard Data Center power station (L100001083797): pre-construction, 406.0 MW, owners Amazon Web Services Inc [100%].
- Apollo Power Generation Facility (L100001080987): construction, 499.0 MW, owners Will-Power, OH LLC [100%].
- Bluegrass power station (L100001046658): pre-construction, 968.8 MW, owners Bluegrass Power Generation LLC [100%].
- EdgeConneX New Albany North power station (L100001083751): pre-construction, 577.8 MW, owners EdgeConneX Inc [100%].
- Fairfield Energy Center (L100001083782): pre-construction, 942.0 MW, owners Fairfield Energy Center LLC [100%].
- Middletown energy center (L100000402151): operating, 544.0 MW, owners ArcLight Capital Partners LLC [100%].
- Millersport Energy Center (L100001048117): shelved, 480.0 MW, owners Vantage Data Centers LLC [100%].
- Neo Power Generation Facility (L100001083753): pre-construction, 682.0 MW, owners Will-Power, OH LLC [100%].
- Oregon Energy Park power station (L100001083723): announced, 828.0 MW, owners Capacity Infrastructure LLC [100%].
- Portsmouth Powered Land Project (L100001083783): announced, 9200.0 MW, owners SoftBank Group Corp [50%]; SB Energy Corp [50%].
- PowerConneX Ashville Energy Center (L100001080986): pre-construction, 953.8 MW, owners PowerConneX Inc [100%].
- PowerConneX I and II New Albany Energy Center (L100001046579): construction, 420.2 MW, owners PowerConneX Inc [100%].
- PowerConneX New Albany 3 Energy Center (L100001083725): pre-construction, 430.0 MW, owners PowerConneX Inc [100%].
- Socrates North Power Generation Project (L100001046650): construction, 307.5 MW, owners Will-Power, OH LLC [100%].
- Socrates South Power Generation Project (L100001046651): construction, 284.5 MW, owners Will-Power, OH LLC [100%].

Output: findings on tracked plants go in that plant's shard as usual. New plants and watch items from this block go in shards/_state.json under newplants and monitor, each with "captive_lng": true and "checks": [6, 44].
