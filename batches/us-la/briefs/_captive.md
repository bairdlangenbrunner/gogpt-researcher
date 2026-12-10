## Captive power at LNG terminals in Louisiana (checklist rows 6 and 44)

The LNG team keeps a sheet of LNG terminals whose on-site gas-fired generation reaches the GOGPT threshold (50 MW here). Read on 2026-12-08: https://docs.google.com/spreadsheets/d/19YvVT918PYHq_DkdvKWtoXYJ2Xl7l7R3. The rows below are the ones in Louisiana, joined to the LNG tracker by Terminal ID. The sheet is a lead list, not the whole answer. Check its Qualifying rows first, but any captive LNG plant you verify at the threshold is an add, whether or not the sheet lists it (Baird, October 2026).

Rules:

1. Capacity is generating capacity only. Gas turbines that drive the refrigerant compressors (mechanical drive, shaft MW) are not power plant capacity. A row the sheet qualifies on mechanical drive alone needs its own generator sets found before anything is added; if there are none at the threshold, write a watch item saying so (drive_or_storage).
2. Captive fields: captive industry use power (or both when heat is also supplied), captive industry type LNG liquefaction. Unit naming follows GEM's existing LNG plants ("<Terminal name> power station"), one unit per generator set or per combined-cycle block.
3. Never cite gem.wiki; the sheet's own gem.wiki references are listed as not citable. Every other link must pass the verifier and state the value.
4. Terminals under "GEM lacks" are new plant candidates: research them and write a full new-plant record (shards/_state.json, newplants) with "captive_lng": true and "checks": [6, 44] as soon as one verified source names generator sets at the threshold at the terminal (the manual's ladder sets the status; a missing start year or turbine model never holds the add back). A watch item (monitor) with the same two keys, new to the tracker, with the reason, a recheck date and a watch_case, only when the generation is unnamed, under the threshold, or mechanical drive is unresolved.
5. Terminals under "Excluded" stay out unless you verify generator sets at the threshold; then it is an add like any other.
6. Captive fields are filled for every captive plant, including one that also sends power or heat out. Captive non-industry use records what is exported: power, heat, both or none.

### Terminals whose plant GEM already has (the plant's own brief carries the task)

- Argent LNG Terminal (T100000131163, proposed) = GEM Argent LNG Terminal power station (L100001063931), matched by the LNG tracker's captive plant ID column; qualifying.
- Calcasieu Pass LNG Terminal (T100000130212, operating) = GEM Calcasieu Pass LNG Terminal power station (L100001063643), matched by the LNG tracker's captive plant ID column; qualifying.
- Commonwealth LNG Terminal (T100000130215, proposed) = GEM Commonwealth LNG Terminal power station (L100001063923), matched by the LNG tracker's captive plant ID column; qualifying.
- CP2 LNG Terminal (T100000130973, construction; proposed) = GEM CP2 LNG Terminal power station (L100001048547), matched by the LNG tracker's captive plant ID column; qualifying.
- Gulfstream LNG Terminal (T100000131128, proposed) = GEM Gulfstream LNG power station (L100001063919), matched by the LNG tracker's captive plant ID column; qualifying.
- Plaquemines LNG Terminal (T100000130242, proposed; operating; construction) = GEM Plaquemines LNG Terminal power station (L100001063717), matched by the LNG tracker's captive plant ID column; qualifying.
- Sabine Pass LNG Terminal (T100000130240, operating; proposed) = GEM Sabine Pass LNG Terminal power station (L100001063737), matched by the LNG tracker's captive plant ID column; qualifying.
- Woodside Louisiana LNG Terminal (T100000130219, construction; proposed) = GEM Woodside Louisiana LNG Terminal power station (L100001064065), matched by the LNG tracker's captive plant ID column; qualifying.
- G2 LNG Terminal (T100000130226, cancelled) = GEM G2 LNG Terminal power station (L100000408059), matched by the plant name; excluded on the sheet.

### Qualifying terminals GEM lacks (new plant candidates)

### Cameron LNG Terminal (T100000130214)

LNG tracker: proposed; operating; cancelled; mothballed; owner Cameron LNG LLC [100%]; parent Cameron LNG LLC [100.0%]; operator Cameron LNG; at Hackberry (30.035379, -93.3383732).
Sheet: Frame 7-class gas turbines shaft-driving the propane and mixed-refrigerant compressors on Trains 1-3 (mechanical drive, no electricity generated). Proposed Train 4 switches to 3x electric E-Drive motors (up to 75 MW each), so T4 itself is not captive.. Per unit: ~85-90 MW shaft each (Frame 7 class; no site-specific figure published). Total: n/a (mechanical drive, not summed). Basis: Individual >=50 MW (mechanical drive).
The sheet's basis is mechanical drive only: find the generator sets before adding anything.
LNG tracker note: No on-site generation; connected to the grid with 1.5 MW of backup diesel generators.
Sources on the sheet: https://cameronlng.com/lng-facility/lng-and-liquefaction/, https://gascompressionmagazine.com/2022/03/21/cameron-lng-expansion-requests-train-4-enhancement/

### Magnolia LNG Terminal (T100000130234)

LNG tracker: proposed; owner Magnolia LNG LLC [100%]; parent Glenfarne Group LLC; operator LNG; at Lake Charles (30.105668, -93.300819).
Sheet: Two 33 MW gas turbines per liquefaction train directly driving the mixed-refrigerant compressors (OSMR; mechanical drive). On-site electricity generation explicitly ruled out in design; remaining 6.5 MW/train electrical load grid-fed via a new 230-kV Entergy line.. Per unit: 33 MW shaft each. Total: 66 MW shaft per train; 264 MW across 4 trains. Basis: Aggregate >=50 MW (mechanical drive).
The sheet's basis is mechanical drive only: find the generator sets before adding anything.
LNG tracker note: Permitted to receive gas through the existing Kinder Morgan Louisiana Pipeline; designed to include a Siemens SGT-750 (42.2 MW in mechanical drive) gas turbine to support the liquefaction and refrigeration processes https://gascompressionmagazine.com/2020/02/17/magnolia-lng-project-to-add-a-siemens-gas-turbine/
Sources on the sheet: https://www.energy.gov/sites/default/files/2015/11/f27/EIS-0498_Magnolia_LNG_FEIS_%28Nov_2015%29.pdf

### Excluded on the sheet (do not add without new evidence)

- Delfin FLNG Terminal (T100000130218): Four Siemens SGT-750 Gas Turbine (42.2 MW each in mechanical drive) Mechanical Drive Packages which will be used to drive the mixed-refrigerant compressors for Delfin’s LNG liquefaction system. These are not aeroderivative GTs.; MW figure: 168.8 MW.
- Delta LNG Terminal (T100000130985): Cancelled/withdrawn (June 2025, in favor of expanding adjacent Plaquemines LNG) - excluded per instruction. Published design named a dedicated on-site 'gas-powered power plant' as a distinct component, but no turbine model, unit count, or MW rating was found in any verifiable source.; MW figure: None disclosed.
- G2 LNG Terminal (T100000130226): Cancelled - excluded per instruction. Design integrated a NET Power Allam-Fetvedt gas-fired power island (300 MW per module, >1,000 MW across the full build) - would qualify on aggregate if the project were active.; MW figure: 300 MW per module (design; >1,000 MW full build).
- Grand Isle Deepwater Port Terminal (T100000131129): Cancelled - excluded per instruction. 2023 MARAD deepwater-port license application: no grid connection; simple-cycle gas turbine generators would supply all facility power. No MW rating disclosed.; MW figure: None disclosed.
- Lake Charles LNG Terminal (T100000130232): Shelved project - excluded per instruction. As-designed, the export trains use on-site gas turbines to mechanically drive the MR compressors (no on-site generation; facility load grid-fed via a new 230-kV Entergy line, diesel-only standby gensets). No turbine MW disclosed.; MW figure: None disclosed (mechanical drive).
- Main Pass Energy Hub FLNG Terminal (T100000130636): Cancelled - excluded per instruction. Baker Hughes LM9000 aeroderivative gas turbines selected (2018) for the 2x Liqui-Max FLNG vessels; unit count and electric rating for this project never published.; MW figure: LM9000 class ~65-73 MW each (class rating only).

## Data center power, gas or diesel, routine or backup, in Louisiana (checklist row 39)

Search for generation built or planned to serve data centers: backup engine fleets (diesel or gas engines listed in an air permit), on-site turbines or engines that supply routine power, and utility plants announced for a campus. Look in the air permit register and the sources in the state note, EIA-860M planned generators whose owner is a data center developer, the grid operator queue, utility filings and press. When a data center permit harvest file exists, briefs/_data_centers.md lists its sites by name; those are tasks too.

Rules (Baird 2026-10-27, from the September 2026 manual):

1. A backup engine fleet is a plant. Add it when the summed electrical nameplate of its generators reaches 50 MW, with one verified source such as the air permit. A routine-power gas or diesel plant at a data center is an add under the same rule. Capacity unknown means add with the capacity cell blank and say so in the notes. Never write a watch item because a fleet is backup power.
2. Name the plant "<Operator> <Place> Data Center power station" and name the data center in Project Links. Use one unit row per permit phase or building group, or one unit when the permit does not split the fleet.
3. Captive fields at unit level: Captive industry use power, Captive industry type data center, Captive non-industry use none (or what is exported). Backup Power is yes only for a unit that is a backup engine set; a unit that supplies routine power does not get it. Internal combustion sets carry Number Of Engines and Capacity Per Engine from the permit.
4. Capacity is generator electrical MW added up across the fleet, never engine horsepower or mechanical kilowatts. Status comes from the manual's ladder: operating when the buildings run, construction when the site is being built, pre-construction on an issued permit alone, announced on an application or notice.
5. Each new plant or unit goes in shards/_state.json under newplants or newunits with "checks": [39]. A watch item is only for the named watch cases, such as no generation named yet.

GEM plants in Louisiana already marked as data-center captive. Check each one's fleet size, phases, Backup Power box and engine counts against the newest permit:

- ExxonMobil-NextEra power station (L100001043010): pre-construction, 1200.0 MW, owners Exxon Mobil Corp [50%]; NextEra Energy Inc [50%].
- Franklin Farms power station (L100001042995): construction, 1560.0 MW, owners Entergy Louisiana LLC [100%].
- Pointe Coupee power station (L100001083552): pre-construction, 1841.4 MW, owners Entergy Louisiana LLC [100%].
- Richland Parish power station (L100001083551): pre-construction, 3121.2 MW, owners Entergy Louisiana LLC [100%].

Output: findings on tracked plants go in that plant's shard as usual. New plants and watch items from this block go in shards/_state.json under newplants and monitor, each with "captive_lng": true and "checks": [6, 44].
