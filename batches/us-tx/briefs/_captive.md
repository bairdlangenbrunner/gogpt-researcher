## Captive power at LNG terminals in Texas (checklist rows 6 and 44)

The LNG team keeps a sheet of LNG terminals whose on-site gas-fired generation reaches the GOGPT threshold (50 MW here). Read on 2026-12-08: https://docs.google.com/spreadsheets/d/19YvVT918PYHq_DkdvKWtoXYJ2Xl7l7R3. The rows below are the ones in Texas, joined to the LNG tracker by Terminal ID. The sheet is a lead list, not the whole answer. Check its Qualifying rows first, but any captive LNG plant you verify at the threshold is an add, whether or not the sheet lists it (Baird, October 2026).

Rules:

1. Capacity is generating capacity only. Gas turbines that drive the refrigerant compressors (mechanical drive, shaft MW) are not power plant capacity. A row the sheet qualifies on mechanical drive alone needs its own generator sets found before anything is added; if there are none at the threshold, write a watch item saying so (drive_or_storage).
2. Captive fields: captive industry use power (or both when heat is also supplied), captive industry type LNG liquefaction. Unit naming follows GEM's existing LNG plants ("<Terminal name> power station"), one unit per generator set or per combined-cycle block.
3. Never cite gem.wiki; the sheet's own gem.wiki references are listed as not citable. Every other link must pass the verifier and state the value.
4. Terminals under "GEM lacks" are new plant candidates: research them and write a full new-plant record (shards/_state.json, newplants) with "captive_lng": true and "checks": [6, 44] as soon as one verified source names generator sets at the threshold at the terminal (the manual's ladder sets the status; a missing start year or turbine model never holds the add back). A watch item (monitor) with the same two keys, new to the tracker, with the reason, a recheck date and a watch_case, only when the generation is unnamed, under the threshold, or mechanical drive is unresolved.
5. Terminals under "Excluded" stay out unless you verify generator sets at the threshold; then it is an add like any other.
6. Captive fields are filled for every captive plant, including one that also sends power or heat out. Captive non-industry use records what is exported: power, heat, both or none.

### Qualifying terminals GEM lacks (new plant candidates)

### Corpus Christi LNG Terminal (T100000130216)

LNG tracker: operating; construction; proposed; owner Corpus Christi Liquefaction LLC [100%]; parent Cheniere Energy Inc; operator Cheniere Energy; at Corpus Christi (27.9135423, -97.2865629).
Sheet: GE LM2500+G4 / Baker Hughes PGT25+G4 aeroderivative gas turbines mechanically driving the propane/ethylene/methane refrigerant compressors on Trains 1-3 (Optimized Cascade). Stage 3 reportedly shifts to motor-driven compressors.. Per unit: ~34 MW shaft each (LM2500+G4 class). Total: 18 drivers across T1-3 (~600 MW shaft class). Basis: Aggregate >=50 MW (aeroderivative rule; mechanical drive).
The sheet's basis is mechanical drive only: find the generator sets before adding anything.
Sources on the sheet: https://archive.epa.gov/region6/6pd/air/pd-r/ghg/web/pdf/corpuschristi-liq-turbine-simple-cycle060613.pdf, https://www.bakerhughes.com/company/news/bhge-wins-turbomachinery-contract-cheniere-energy-incs-lng-facility-corpus-christi

### Freeport LNG Terminal (T100000130224)

LNG tracker: operating; proposed; owner Freeport LNG Development LP [100%]; parent Freeport LNG Investments LLP [63.5%]; Chubu Electric Power Co Inc [12.8%]; Tokyo Electric Power Co [12.8%]; Osaka Gas Co Ltd [10.8%]; operator FLNG Liquefaction; at Freeport (28.932003, -95.317355).
Sheet: Dedicated gas-turbine generator at the on-site Pretreatment Facility (Quintana, TX), normally fueled by boil-off gas piped from the liquefaction plant, with waste-heat recovery to the three pretreatment trains. The main T1-T4 liquefaction trains are electric-motor-driven (3x 75 MW GE motors per train) and grid-fed via ERCOT - NOT captive.. Per unit: ~50 MW (nameplate not disclosed; the unit exported ~50 MW to ERCOT during the Jun-Oct 2022 outage while normally also carrying house load, so nameplate is at least ~50 MW). Total: ~50 MW (single unit). Basis: Individual ~>=50 MW (observed grid export; nameplate undisclosed - borderline, flagged for review).
Sources on the sheet: https://freeportlng.com/index.php?p=our-business/elng/, https://gasprocessingnews.com/news/2022/07/freeport-lng-plant-pulls-in-natgas-to-produce-power-for-texas/, https://www.epa.gov/sites/default/files/2018-03/documents/tx0134056_statement_of_basis.pdf

### Golden Pass LNG Terminal (T100000130227)

LNG tracker: mothballed; construction; owner Exxon Mobil Corp [30%]; QatarEnergy [70%]; parent QatarEnergy [70.0%]; Exxon Mobil Corp [30.0%]; operator Golden Pass LNG Terminal; at Sabine Pass (29.761394, -93.919418).
Sheet: Six GE/Baker Hughes MS7001EA (Frame 7EA) heavy-duty gas turbines shaft-driving 12 refrigerant compressors across 3 trains; BOG compression on separate ~6.8 MW electric motors.. Per unit: ~85-90 MW shaft each (Frame 7EA class). Total: n/a (mechanical drive, not summed). Basis: Individual >=50 MW (mechanical drive).
The sheet's basis is mechanical drive only: find the generator sets before adding anything.
Sources on the sheet: https://www.bakerhughes.com/company/news/baker-hughes-ge-company-supply-turbomachinery-equipment-golden-pass-lng-export, https://www.hydrocarbonengineering.com/tanks-terminals/11022019/bhge-to-supply-turbomachinery-equipment-for-golden-pass-lng-export-facility/

### Port Arthur LNG Terminal (T100000130237)

LNG tracker: construction; proposed; owner PALNG Common Facilities Company LLC; Port Arthur LNG LLC; parent KKR & Co. Inc; Sempra Energy; Sempra Infrastructure Partners LP; at Port Arthur (29.8116634, -93.9596288).
Sheet: FERC-certified on-site gas-turbine generator fleet (240 MW) PLUS four GE Frame 7 gas turbines mechanically driving the eight main refrigerant compressors (Phase 1).. Per unit: Generators not broken out; Frame 7 mechanical drives ~85 MW shaft class each. Total: 240 MW (FERC-certified generation). Basis: Qualifies both ways (aggregate generation AND individual mechanical drive).
Sources on the sheet: https://www.ferc.gov/sites/default/files/2020-04/C-3.pdf, https://www.lngindustry.com/liquefaction/28032023/baker-hughes-to-supply-liquefaction-trains-for-sempra-infrastructures-port-arthur-lng-phase-1-project/

### Rio Grande LNG Terminal (T100000130239)

LNG tracker: construction; cancelled; proposed; owner Rio Grande LNG LLC [100%]; parent small shareholder(s) [29.7%]; NextDecade Corp [20.8%]; TotalEnergies SE [16.7%]; GIC Pte Ltd [9.9%]; Mubadala Investment Co [6.5%]; The Vanguard Group Inc [3.0%]; Blackrock Advisors LLC [1.7%]; Abu Dhabi National Oil Co; at Brownsville (25.950835, -97.410844).
Sheet: Frame 7 heavy-duty gas turbines directly coupled to the main refrigerant compressors across Trains 1-5 (Optimized Cascade); no electric-drive/grid language in any source.. Per unit: ~85-90 MW shaft each (Frame 7 class; no project-specific figure published). Total: n/a (mechanical drive, not summed). Basis: Individual >=50 MW (mechanical drive).
The sheet's basis is mechanical drive only: find the generator sets before adding anything.
Sources on the sheet: https://www.globenewswire.com/news-release/2025/09/11/3148922/0/en/Baker-Hughes-Secures-Order-for-Rio-Grande-LNG-Expansion.html, https://www.lngindustry.com/liquefaction/15092025/baker-hughes-to-supply-main-liquefaction-equipment-for-rio-grande-lng-expansion/, https://www.worldoil.com/news/2025/11/6/baker-hughes-wins-order-for-nextdecade-s-rio-grande-lng-train-5-expansion/

### ST LNG FLNG Terminal (T100001061236)

LNG tracker: proposed; owner ST LNG LLC [100%]; parent Tak Investments Inc [100.0%] (28.4017159093804, -95.82841713).
Sheet: Off-grid by design (MARAD DWP application): 16x Baker Hughes NovaLT16 gas turbine generators project-wide (4/phase incl. one standby) plus 8x Siemens SGT-750 gas turbines as MR compressor mechanical drives.. Per unit: 16.9 MW each (NovaLT16). Total: 270.4 MW installed generation (~202.8 MW at normal N+1 load), plus 8x SGT-750 mechanical drive. Basis: Aggregate >=50 MW (genset-style generator fleet; also mechanical drive).
Sources on the sheet: https://downloads.regulations.gov/MARAD-2025-0096-0001/attachment_1.pdf, https://downloads.regulations.gov/MARAD-2025-0096-0028/attachment_1.pdf

### Excluded on the sheet (do not add without new evidence)

- Port Pelican LNG Terminal (T100000130647): Cancelled - excluded per instruction. Deepwater Port License Application specified three LM2000 gas-turbine generators (BOG-fueled, one as backup) as main power at 13.8 kV; diesel gensets emergency-only.; MW figure: ~18 MW class x3 (~54 MW aggregate, class rating - not project-stated).

## Data center power, gas or diesel, routine or backup, in Texas (checklist row 39)

Search for generation built or planned to serve data centers: backup engine fleets (diesel or gas engines listed in an air permit), on-site turbines or engines that supply routine power, and utility plants announced for a campus. Look in the air permit register and the sources in the state note, EIA-860M planned generators whose owner is a data center developer, the grid operator queue, utility filings and press. When a data center permit harvest file exists, briefs/_data_centers.md lists its sites by name; those are tasks too.

Rules (Baird 2026-10-27, from the September 2026 manual):

1. A backup engine fleet is a plant. Add it when the summed electrical nameplate of its generators reaches 50 MW, with one verified source such as the air permit. A routine-power gas or diesel plant at a data center is an add under the same rule. Capacity unknown means add with the capacity cell blank and say so in the notes. Never write a watch item because a fleet is backup power.
2. Name the plant "<Operator> <Place> Data Center power station" and name the data center in Project Links. Use one unit row per permit phase or building group, or one unit when the permit does not split the fleet.
3. Captive fields at unit level: Captive industry use power, Captive industry type data center, Captive non-industry use none (or what is exported). Backup Power is yes only for a unit that is a backup engine set; a unit that supplies routine power does not get it. Internal combustion sets carry Number Of Engines and Capacity Per Engine from the permit.
4. Capacity is generator electrical MW added up across the fleet, never engine horsepower or mechanical kilowatts. Status comes from the manual's ladder: operating when the buildings run, construction when the site is being built, pre-construction on an issued permit alone, announced on an application or notice.
5. Each new plant or unit goes in shards/_state.json under newplants or newunits with "checks": [39]. A watch item is only for the named watch cases, such as no generation named yet.

GEM plants in Texas already marked as data-center captive. Check each one's fleet size, phases, Backup Power box and engine counts against the newest permit:

- ABI-1 Electric Generating Unit power plant (L100001048429): pre-construction, 2582.0 MW, owners VoltaGrid LLC [100%].
- Alpha Digital Campus Power Plant (L100001084869): announced, pre-construction, 2000.0 MW, owners Liberty Power Innovations LLC [100%].
- Bulldog Power Plant (L100001045979): pre-construction, 622.0 MW, owners Bulldog Power LLC [100%].
- Burr Computer Environments Energy Center (L100001083713): pre-construction, 400.0 MW, owners Burr Computer Environments Properties LLC [100%].
- Circe Energy Data Centers E. Monahans Campus (L100001083414): pre-construction, 400.0 MW, owners Circe Energy LLC [100%].
- CloudBurst Data Center power plant (L100001047045): construction, 1200.0 MW, owners CloudBurst Data Centers Inc [100%].
- Crusoe-Blue Energy data center power station (L100001080966): pre-construction, 1100.0 MW, owners Blue Energy Ltd [100%].
- Data City Energy Center (L100001048059): announced, 300.0 MW, owners Energy Abundance Development Corp [100%].
- Dove Creek Technology Campus power station (L100001083722): pre-construction, 2400.0 MW, owners Westline TX Holding LLC [100%].
- ElectriGen Power Plant (L100001084861): announced, 1800.0 MW, owners ElectriGen [100%].
- Enchanted Rock El Paso Data Center power plant (L100001080805): pre-construction, 366.0 MW, owners Enchanted Rock LLC [100%].
- Featherwood Energies Pecos Plant (L100001080949): pre-construction, 930.0 MW, owners Featherwood Capital LLC [100%].
- Fermi America Project Matador power station (L100001048045): pre-construction, 10640.0 MW, owners Fermi America LLC [100%].
- FO Permian Partners data center power station (L100001080965): announced, 150.0 MW, owners FO Permian Partners LLC [100%].
- Galaxy Helios 1 power plant (L100001048155): pre-construction, 252.0 MW, owners Galaxy Helios I LLC [100%].
- Goodnight Data Center power station (L100001083409): pre-construction, 1473.0 MW, owners Crusoe Energy Systems LLC [100%].
- GW Ranch Energy Center (L100001080448): pre-construction, 7654.5 MW, owners Pacifico GW LLC [100%].
- Kilby power plant (L100001080704): announced, pre-construction, 5367.6 MW, owners Energy Forge One LLC [100%].
- Limitless Energy Hub Power Station (L100001084656): pre-construction, 2366.0 MW, owners Limitless Energy Hub LLC [100%].
- Lone Star Data Center Power Plant (L100001084864): pre-construction, 100.0 MW, owners Pace [100%].
- Longhorn Data Center power station (L100001047091): operating, pre-construction, 1949.4 MW, owners Abilene Data Center Campus Master Association [100%].
- Maypearl Generation Plant (L100001047870): pre-construction, 655.9 MW, owners Rpower LLC [100%].
- Meitner Energy Center (L100001083724): pre-construction, 327.6 MW, owners IP Meitner Gas LLC [100%].
- Misae Dunamis power station (L100001083708): pre-construction, 515.0 MW, owners Dunamis Energy Holdings LLC [100%].
- Misae Wilson Power Plant (L100001081821): pre-construction, 515.0 MW, owners Misae Gas Power LLC [100%].
- MMEX Pecos Power Plant (L100001047819): announced, 640.0 MW, owners MMEX Resources Corp [100%].
- Nextera-Comstock power station (L100001080951): announced, 5200.0 MW, owners NextEra Energy Inc [50%]; Comstock Resources Inc [50%].
- Nexus Hubbard power plant (L100001048014): cancelled, pre-construction, 7996.7 MW, owners Nexus Hubbard Power LLC [100%].
- NRG Tolar Power Center (L100001048065): pre-construction, 2014.0 MW, owners NRG Tolar Power LLC [100%].
- NRG Wolf Bone Energy Center (L100001080706): pre-construction, 1974.0 MW, owners NRG Wolf Bone Energy Center LLC [100%].
- ONE Nuclear power station 2 (L100001082618): announced, 1000.0 MW, owners One Nuclear Energy LLC [100%].
- Pacifico Spunky power station (L100001048197): pre-construction, 472.0 MW, owners Pacifico Spunky LLC [100%].
- Pampa Data Center power station (L100001048049): pre-construction, 400.0 MW, owners New APR Energy LLC [100%].
- Parker power plant (L100001048154): pre-construction, 75.0 MW, owners Fort Worth Power Core LLC [100%].
- Pecos power plant (L100001047756): pre-construction, 956.0 MW, owners Pecos Power Generation Company LLC [100%].
- Poolside Generating Station (L100001083413): pre-construction, 332.0 MW, owners Pecos Power Generation Company LLC [100%].
- Power Infrastructure Partners power station (L100001080968): announced, 200.0 MW, owners Power Infrastructure Partners LLC [100%].
- Project Horizon power station (L100001080969): announced, pre-construction, 2000.0 MW, owners CoreWeave Inc [100%].
- Rock House Draw Generating Station (L100001080787): pre-construction, 576.0 MW, owners Longfellow Power LLC [100%].
- Roman Energy Center (L100001084760): construction, 1664.0 MW, owners IP Roman III Gas LLC [100%].
- Schlachter Realty Data Center Power Station (L100001084759): pre-construction, 2673.0 MW, owners Schlachter Realty Ltd [100%].
- Texas Critical Data Center (L100001047866): pre-construction, 450.0 MW, owners Texas Critical Data Centers LLC [100%].
- Texas's Data Center power station (L100001047643): pre-construction, 135.0 MW, owners Frontier Carbon Solutions LLC [100%].
- Titus data center power park (L100001080967): pre-construction, 673.0 MW, owners Titus Low Carbon Ventures LLC [100%].
- Tract Austin Power Plant (L100001084848): announced, pre-construction, 1600.0 MW, owners Tract [100%].
- Verdant Power Plant (L100001048156): pre-construction, 600.0 MW, owners Verdant Industries LLC [100%].
- VoltaGrid power plant (L100001047862): pre-construction, 264.0 MW, owners VoltaGrid LLC [100%].
- VoltaGrid SAT-2 Power Plant (L100001080800): pre-construction, 149.2 MW, owners VoltaGrid LLC [100%].
- Woodrow Data Center power station (L100001083711): pre-construction, 369.4 MW, owners Nolan Ranch DC Owner LLC [100%].
- Xenergy Monahans 1 power station (L100001080950): pre-construction, 119.0 MW, owners Xenergy Plus Inc [100%].

Output: findings on tracked plants go in that plant's shard as usual. New plants and watch items from this block go in shards/_state.json under newplants and monitor, each with "captive_lng": true and "checks": [6, 44].
