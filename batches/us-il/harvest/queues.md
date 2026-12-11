# Illinois interconnection queues, gas and oil (2026-12-10)

A queue entry is a lead, not proof that a plant exists or will be built. The queue file or page below is the citation.

## Sources

- MISO generator interconnection queue (includes ERAS rows): open JSON https://www.misoenergy.org/api/giqueue/getprojects, plain GET; 4124 projects, 441 in Illinois, 92 state-hidden leads of the state's own owners, 0 ERAS rows, 75 state-hidden entries of owners shared with other states not kept, 68 entries with neither state nor owner shown (https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/)
- PJM serial queue (A01 through AJ1): open XML https://www.pjm.com/pjmfiles/media/planning/queues-data/PlanningQueues.xml, plain GET; 67 Illinois gas, oil or thermal-unknown entries (https://www.pjm.com/planning/service-requests/serial-service-request-status)
- PJM cycle queue (Transition Cycle 1 and 2, Cycle 1): open XML posted to https://www.pjm.com/m/ProjectTransition/GenerateXMLTransitionProjectsAll with an empty grid filter; 11 Illinois gas, oil or thermal-unknown entries (https://www.pjm.com/planning/m/cycle-service-request-status)

## Completeness

- MISO generator interconnection queue (includes ERAS rows): 4124 rows read, 533 for the state, 3 gas or oil, 53 fuel not shown
- PJM serial queue (A01 through AJ1): 9263 rows read, 706 for the state, 67 gas or oil, 0 fuel not shown
- PJM cycle queue (Transition Cycle 1 and 2, Cycle 1): 1792 rows read, 239 for the state, 11 gas or oil, 0 fuel not shown

Requests to answer in coverage.json under `queues`: 54.

- MISO J4415
- MISO J4443
- MISO J4282
- MISO J4283
- MISO J4402
- MISO J4419
- MISO J4344
- MISO J4412
- MISO J4498
- MISO J4438
- MISO J4401
- MISO J4465
- MISO J4429
- MISO J4504
- MISO J4439
- MISO J4518
- MISO J955
- MISO J734
- MISO J1839
- MISO J4262
- MISO J4301
- MISO J4267
- MISO J4334
- MISO J4363
- MISO J4329
- MISO J4336
- MISO S1143
- MISO J2656
- MISO S1168
- MISO R5101
- MISO S1040
- MISO S1041
- MISO R1025
- MISO S1149
- MISO S1150
- MISO J4238
- MISO J4254
- MISO S1167
- MISO J4247
- MISO J4232
- MISO J4257
- MISO J4343
- MISO J4321
- MISO J4260
- MISO S1057
- MISO J4510
- MISO R1055
- MISO J2656
- MISO S1052
- PJM AD2-194
- PJM C01-1569
- PJM C01-1570
- PJM C01-1571
- PJM C01-2036

## Matched to GEM plants

### Aligned Elk Grove Village Data Center power station (L100001089100), Elk Grove Village,  County

No queue entry matched.

### Aligned Northlake Data Center power station (L100001089297), Northlake, Cook County

- PJM U1-054; Natural Gas; 27 MW; Cook County; In Service; queued 2008-03-26; in service 2013-01-25; point of interconnection: Calumet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-129; Natural Gas; 27 MW; Cook County; Withdrawn; queued 2014-10-31; in service 2018-06-01; point of interconnection: Northbrook-Skokie; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-067; Natural Gas; 1092 MW; Cook County; Withdrawn; queued 2016-09-21; in service 2021-12-01; point of interconnection: Davis Creek-Burnham; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AG1-507; Natural Gas; 296 MW; Cook County; Withdrawn; queued 2020-09-30; in service 2024-06-01; point of interconnection: Calumet 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Aurora power station (L100000401731), Aurora, Dupage County

No queue entry matched.

### Broadwing Energy Center (L100000407695), Decatur,  County

No queue entry matched.

### CPV Three Rivers energy center (L100000407358), Morris, Grundy County

- PJM Y2-113; Natural Gas; 12.6 MW; Grundy County; In Service; queued 2012-11-02; in service 2014-03-14; point of interconnection: Morris 138kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Y3-088; Natural Gas; 20 MW; Grundy County; In Service; queued 2013-04-26; in service 2017-05-23; point of interconnection: Kendall I; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Y3-089; Natural Gas; 20 MW; Grundy County; In Service; queued 2013-04-26; in service 2017-05-23; point of interconnection: Kendall II; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Y3-090; Natural Gas; 20 MW; Grundy County; In Service; queued 2013-04-26; in service 2017-05-23; point of interconnection: Kendall III; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Y3-091; Natural Gas; 20 MW; Grundy County; In Service; queued 2013-04-26; in service 2017-05-23; point of interconnection: Kendall IV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-040; Natural Gas; 20 MW; Grundy County; In Service; queued 2014-08-27; in service 2016-01-28; point of interconnection: Morris; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-048; Natural Gas; 780 MW; Grundy County; Withdrawn; queued 2014-08-29; in service 2018-12-01; point of interconnection: Kendall; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA2-035; Natural Gas; 1019.3 MW; Grundy County; Withdrawn; queued 2014-12-30; in service 2019-06-30; point of interconnection: Collins; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB1-122; Natural Gas; 1150 MW; Grundy County; In Service; queued 2015-10-30; in service 2023-06-16; point of interconnection: Kendall-Tazewell & Dresden-Mole Creek; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-153; Natural Gas; 1250 MW; Grundy County; Withdrawn; queued 2016-10-31; in service 2021-06-01; point of interconnection: Kendall-Tazewell-Dresden-Mole Creek; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD1-039; Natural Gas; 93 MW; Grundy County; In Service; queued 2017-07-29; in service 2023-06-16; point of interconnection: Kendall-Tazewell & Dresden-Mole Creek; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-222; Natural Gas; 1270 MW; Grundy County; Withdrawn; queued 2018-09-28; in service 2022-06-01; point of interconnection: Dresden Tazewell Mole Creek; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Calumet Energy Team power station (L100000401565), Chicago, Cook County

- PJM U1-054; Natural Gas; 27 MW; Cook County; In Service; queued 2008-03-26; in service 2013-01-25; point of interconnection: Calumet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-129; Natural Gas; 27 MW; Cook County; Withdrawn; queued 2014-10-31; in service 2018-06-01; point of interconnection: Northbrook-Skokie; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-067; Natural Gas; 1092 MW; Cook County; Withdrawn; queued 2016-09-21; in service 2021-12-01; point of interconnection: Davis Creek-Burnham; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AG1-507; Natural Gas; 296 MW; Cook County; Withdrawn; queued 2020-09-30; in service 2024-06-01; point of interconnection: Calumet 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Compass Hoffman Estates Data Center power station (L100001089104), Hoffman Estates,  County

No queue entry matched.

### Cordova Energy power station (L100000401836), Cordova, Rock Island County

No queue entry matched.

### Crete Energy Venture power station (L100000401840), Crete, Will County

- PJM O43; Natural Gas; 54 MW; Will County; In Service; queued 2005-07-07; in service 2011-12-19; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U3-031; Natural Gas; 40 MW; Will County; In Service; queued 2008-10-31; in service 2013-01-24; point of interconnection: Lincoln Generating Facility; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U4-033; Natural Gas; 36 MW; Will County; In Service; queued 2008-12-31; in service 2014-01-21; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Z1-127; Natural Gas; 20 MW; Will County; In Service; queued 2013-10-31; in service 2014-02-10; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-078; Natural Gas; 20 MW; Will County; In Service; queued 2014-10-23; in service 2016-06-01; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-142A; Natural Gas; 64 MW; Will County; Deactivated; queued 2016-10-28; in service 2020-12-08; point of interconnection: Joliet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-204; Natural Gas; 1115.9 MW; Will County; In Service; queued 2016-10-31; in service 2022-05-03; point of interconnection: Elwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-117; Natural Gas; 46 MW; Will County; In Service; queued 2017-03-21; in service 2023-11-06; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-194; Natural Gas; 120 MW; Will County; Partially in Service - Under Construction; queued 2018-03-31; in service 2027-01-01; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-198; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-03-30; in service 2020-03-01; point of interconnection: Ellwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070 - moved to TC1; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-567 - moved to TC2; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-567; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1569; Natural Gas; 346 MW; Will County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: Braidwood 345 kV Switchyard 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### CyrusOne Aurora Bilter Road Data Center power station (L100001089115), Aurora, Dupage County

No queue entry matched.

### CyrusOne Aurora Diehl Road Data Center power station (L100001089298), Aurora, Dupage County

No queue entry matched.

### CyrusOne Wood Dale Data Center power station (L100001089229), Wood Dale,  County

No queue entry matched.

### Digital Northlake Data Center power station (L100001089249), Northlake,  County

No queue entry matched.

### Digital Realty Franklin Park Data Center power station (L100001089300), Franklin Park, Cook County

- PJM U1-054; Natural Gas; 27 MW; Cook County; In Service; queued 2008-03-26; in service 2013-01-25; point of interconnection: Calumet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-129; Natural Gas; 27 MW; Cook County; Withdrawn; queued 2014-10-31; in service 2018-06-01; point of interconnection: Northbrook-Skokie; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-067; Natural Gas; 1092 MW; Cook County; Withdrawn; queued 2016-09-21; in service 2021-12-01; point of interconnection: Davis Creek-Burnham; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AG1-507; Natural Gas; 296 MW; Cook County; Withdrawn; queued 2020-09-30; in service 2024-06-01; point of interconnection: Calumet 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Edged Aurora Bilter Road Data Center power station (L100001089254), Aurora,  County

No queue entry matched.

### Edged DeKalb Project Vector Data Center power station (L100001089110), DeKalb,  County

No queue entry matched.

### Elgin energy center (L100000401904), Elgin, Cook County

- PJM U1-054; Natural Gas; 27 MW; Cook County; In Service; queued 2008-03-26; in service 2013-01-25; point of interconnection: Calumet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-129; Natural Gas; 27 MW; Cook County; Withdrawn; queued 2014-10-31; in service 2018-06-01; point of interconnection: Northbrook-Skokie; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-067; Natural Gas; 1092 MW; Cook County; Withdrawn; queued 2016-09-21; in service 2021-12-01; point of interconnection: Davis Creek-Burnham; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AG1-507; Natural Gas; 296 MW; Cook County; Withdrawn; queued 2020-09-30; in service 2024-06-01; point of interconnection: Calumet 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Elwood Energy power station (L100000401554), Elwood, Will County

- PJM O43; Natural Gas; 54 MW; Will County; In Service; queued 2005-07-07; in service 2011-12-19; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U3-031; Natural Gas; 40 MW; Will County; In Service; queued 2008-10-31; in service 2013-01-24; point of interconnection: Lincoln Generating Facility; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U4-033; Natural Gas; 36 MW; Will County; In Service; queued 2008-12-31; in service 2014-01-21; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Z1-127; Natural Gas; 20 MW; Will County; In Service; queued 2013-10-31; in service 2014-02-10; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-078; Natural Gas; 20 MW; Will County; In Service; queued 2014-10-23; in service 2016-06-01; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-142A; Natural Gas; 64 MW; Will County; Deactivated; queued 2016-10-28; in service 2020-12-08; point of interconnection: Joliet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-204; Natural Gas; 1115.9 MW; Will County; In Service; queued 2016-10-31; in service 2022-05-03; point of interconnection: Elwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-117; Natural Gas; 46 MW; Will County; In Service; queued 2017-03-21; in service 2023-11-06; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-194; Natural Gas; 120 MW; Will County; Partially in Service - Under Construction; queued 2018-03-31; in service 2027-01-01; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-198; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-03-30; in service 2020-03-01; point of interconnection: Ellwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070 - moved to TC1; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-567 - moved to TC2; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-567; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1569; Natural Gas; 346 MW; Will County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: Braidwood 345 kV Switchyard 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Energy Shelby County power station (L100000402273), Neoga, Shelby County

No queue entry matched.

### Equinix Elk Grove Village Data Center power station (L100001089337), Elk Grove Village, Cook County

- PJM U1-054; Natural Gas; 27 MW; Cook County; In Service; queued 2008-03-26; in service 2013-01-25; point of interconnection: Calumet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-129; Natural Gas; 27 MW; Cook County; Withdrawn; queued 2014-10-31; in service 2018-06-01; point of interconnection: Northbrook-Skokie; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-067; Natural Gas; 1092 MW; Cook County; Withdrawn; queued 2016-09-21; in service 2021-12-01; point of interconnection: Davis Creek-Burnham; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AG1-507; Natural Gas; 296 MW; Cook County; Withdrawn; queued 2020-09-30; in service 2024-06-01; point of interconnection: Calumet 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Equinix Minooka Data Center power station (L100001089235), Minooka, Kendall County

- PJM V1-022; Natural Gas; 380 MW; Kendall County; Withdrawn; queued 2009-03-31; in service 2015-06-01; point of interconnection: Plano 345kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA2-136; Natural Gas; 10 MW; Kendall County; Withdrawn; queued 2015-04-30; in service 2016-05-01; point of interconnection: Kendall; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB2-154; Natural Gas; 65 MW; Kendall County; Withdrawn; queued 2016-04-29; in service 2017-05-01; point of interconnection: Kendall 345kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Freedom power project (L100000402290), St. Elmo, Fayette County

No queue entry matched.

### Gibson City energy center (L100000402074), Gibson City, Ford County

- MISO J734; Gas; 57.1 MW; Ford County; Done; queued 2016-11-10; in service 2017-06-01; point of interconnection: Gibson City South Substation; AMEREN ILLINOIS (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

### Goose Creek energy center (L100000402336), Monticello, Piatt County

No queue entry matched.

### Grand Tower energy center (L100000402075), Grand Tower, Jackson County

No queue entry matched.

### Holland energy facility (L100000401561), Beecher City, Shelby County

No queue entry matched.

### Interstate power station (L100000401810), Springfield, Sangamon County

- MISO J955; Gas; 1040 MW; Sangamon County; Done; queued 2018-03-08; in service 2021-11-01; point of interconnection: Austin Substation 345kV Bus; AMEREN TRANSMISSION COMPANY OF ILLINOIS (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

### Jackson Generation power station (L100000402412), Elwood, Will County

- PJM O43; Natural Gas; 54 MW; Will County; In Service; queued 2005-07-07; in service 2011-12-19; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U3-031; Natural Gas; 40 MW; Will County; In Service; queued 2008-10-31; in service 2013-01-24; point of interconnection: Lincoln Generating Facility; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U4-033; Natural Gas; 36 MW; Will County; In Service; queued 2008-12-31; in service 2014-01-21; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Z1-127; Natural Gas; 20 MW; Will County; In Service; queued 2013-10-31; in service 2014-02-10; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-078; Natural Gas; 20 MW; Will County; In Service; queued 2014-10-23; in service 2016-06-01; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-142A; Natural Gas; 64 MW; Will County; Deactivated; queued 2016-10-28; in service 2020-12-08; point of interconnection: Joliet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-204; Natural Gas; 1115.9 MW; Will County; In Service; queued 2016-10-31; in service 2022-05-03; point of interconnection: Elwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-117; Natural Gas; 46 MW; Will County; In Service; queued 2017-03-21; in service 2023-11-06; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-194; Natural Gas; 120 MW; Will County; Partially in Service - Under Construction; queued 2018-03-31; in service 2027-01-01; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-198; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-03-30; in service 2020-03-01; point of interconnection: Ellwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070 - moved to TC1; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-567 - moved to TC2; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-567; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1569; Natural Gas; 346 MW; Will County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: Braidwood 345 kV Switchyard 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Joliet 29 Generating Station (L100000103864), Joliet, Will County

- PJM O43; Natural Gas; 54 MW; Will County; In Service; queued 2005-07-07; in service 2011-12-19; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U3-031; Natural Gas; 40 MW; Will County; In Service; queued 2008-10-31; in service 2013-01-24; point of interconnection: Lincoln Generating Facility; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U4-033; Natural Gas; 36 MW; Will County; In Service; queued 2008-12-31; in service 2014-01-21; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Z1-127; Natural Gas; 20 MW; Will County; In Service; queued 2013-10-31; in service 2014-02-10; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-078; Natural Gas; 20 MW; Will County; In Service; queued 2014-10-23; in service 2016-06-01; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-142A; Natural Gas; 64 MW; Will County; Deactivated; queued 2016-10-28; in service 2020-12-08; point of interconnection: Joliet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-204; Natural Gas; 1115.9 MW; Will County; In Service; queued 2016-10-31; in service 2022-05-03; point of interconnection: Elwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-117; Natural Gas; 46 MW; Will County; In Service; queued 2017-03-21; in service 2023-11-06; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-194; Natural Gas; 120 MW; Will County; Partially in Service - Under Construction; queued 2018-03-31; in service 2027-01-01; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-198; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-03-30; in service 2020-03-01; point of interconnection: Ellwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070 - moved to TC1; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-567 - moved to TC2; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-567; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1569; Natural Gas; 346 MW; Will County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: Braidwood 345 kV Switchyard 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Joliet 9 Generating Station (L100000103865), Joliet, Will County

- PJM O43; Natural Gas; 54 MW; Will County; In Service; queued 2005-07-07; in service 2011-12-19; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U3-031; Natural Gas; 40 MW; Will County; In Service; queued 2008-10-31; in service 2013-01-24; point of interconnection: Lincoln Generating Facility; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U4-033; Natural Gas; 36 MW; Will County; In Service; queued 2008-12-31; in service 2014-01-21; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Z1-127; Natural Gas; 20 MW; Will County; In Service; queued 2013-10-31; in service 2014-02-10; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-078; Natural Gas; 20 MW; Will County; In Service; queued 2014-10-23; in service 2016-06-01; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-142A; Natural Gas; 64 MW; Will County; Deactivated; queued 2016-10-28; in service 2020-12-08; point of interconnection: Joliet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-204; Natural Gas; 1115.9 MW; Will County; In Service; queued 2016-10-31; in service 2022-05-03; point of interconnection: Elwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-117; Natural Gas; 46 MW; Will County; In Service; queued 2017-03-21; in service 2023-11-06; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-194; Natural Gas; 120 MW; Will County; Partially in Service - Under Construction; queued 2018-03-31; in service 2027-01-01; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-198; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-03-30; in service 2020-03-01; point of interconnection: Ellwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070 - moved to TC1; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-567 - moved to TC2; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-567; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1569; Natural Gas; 346 MW; Will County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: Braidwood 345 kV Switchyard 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Kendall County generation facility (L100000401890), Minooka, Kendall County

- PJM V1-022; Natural Gas; 380 MW; Kendall County; Withdrawn; queued 2009-03-31; in service 2015-06-01; point of interconnection: Plano 345kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA2-136; Natural Gas; 10 MW; Kendall County; Withdrawn; queued 2015-04-30; in service 2016-05-01; point of interconnection: Kendall; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB2-154; Natural Gas; 65 MW; Kendall County; Withdrawn; queued 2016-04-29; in service 2017-05-01; point of interconnection: Kendall 345kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Kinmundy power station (L100000402337), Patoka, Marion County

No queue entry matched.

### Lee energy facility (L100000401569), Dixon, Lee County

- PJM R33; Natural Gas; 600 MW; Lee County; In Service; queued 2006-10-31; in service 2015-05-08; point of interconnection: Nelson 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U2-095; Natural Gas; 600 MW; Lee County; Withdrawn; queued 2008-07-31; in service 2011-06-01; point of interconnection: Nelson 345kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-146; Natural Gas; 157 MW; Lee County; In Service; queued 2014-11-01; in service 2023-05-20; point of interconnection: Nelson; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA2-030; Natural Gas; 157 MW; Lee County; In Service; queued 2014-12-24; in service 2023-05-20; point of interconnection: Nelson; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB1-089; Natural Gas; 550 MW; Lee County; Withdrawn; queued 2015-09-30; in service 2026-06-01; point of interconnection: Byron-Wayne 345kV #1; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB1-090; Natural Gas; 550 MW; Lee County; Withdrawn; queued 2015-09-30; in service 2019-06-01; point of interconnection: Byron-Wayne 345kV #2; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB2-173; Natural Gas; 28 MW; Lee County; Withdrawn; queued 2016-04-29; in service 2018-06-01; point of interconnection: Nelson 345kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-185; Natural Gas; 48 MW; Lee County; In Service; queued 2016-10-31; in service 2018-12-14; point of interconnection: Lee County; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-134; Natural Gas; 24.4 MW; Lee County; In Service; queued 2018-09-24; in service 2023-05-12; point of interconnection: Nelson 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-718 - moved to TC2; Natural Gas; 38 MW; Lee County; Active; queued 2025-04-07; in service 2028-05-29; point of interconnection: Nelson 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-718; Natural Gas; 38 MW; Lee County; Active; queued 2025-04-07; in service 2028-05-29; point of interconnection: Nelson 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-700; Natural Gas; 37 MW; Lee County; Withdrawn; in service 2028-05-29; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1171; Natural Gas; 6 MW; Lee County; Active; queued 2026-04-24; in service 2028-04-28; point of interconnection: Nelson 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Lincoln Generating Facility (L100000402049), Manhattan, Will County

- PJM O43; Natural Gas; 54 MW; Will County; In Service; queued 2005-07-07; in service 2011-12-19; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U3-031; Natural Gas; 40 MW; Will County; In Service; queued 2008-10-31; in service 2013-01-24; point of interconnection: Lincoln Generating Facility; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U4-033; Natural Gas; 36 MW; Will County; In Service; queued 2008-12-31; in service 2014-01-21; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Z1-127; Natural Gas; 20 MW; Will County; In Service; queued 2013-10-31; in service 2014-02-10; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-078; Natural Gas; 20 MW; Will County; In Service; queued 2014-10-23; in service 2016-06-01; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-142A; Natural Gas; 64 MW; Will County; Deactivated; queued 2016-10-28; in service 2020-12-08; point of interconnection: Joliet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-204; Natural Gas; 1115.9 MW; Will County; In Service; queued 2016-10-31; in service 2022-05-03; point of interconnection: Elwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-117; Natural Gas; 46 MW; Will County; In Service; queued 2017-03-21; in service 2023-11-06; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-194; Natural Gas; 120 MW; Will County; Partially in Service - Under Construction; queued 2018-03-31; in service 2027-01-01; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-198; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-03-30; in service 2020-03-01; point of interconnection: Ellwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070 - moved to TC1; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-567 - moved to TC2; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-567; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1569; Natural Gas; 346 MW; Will County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: Braidwood 345 kV Switchyard 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Lincoln Land energy center (L100000402416), Pawnee, Sangamon County

- MISO J955; Gas; 1040 MW; Sangamon County; Done; queued 2018-03-08; in service 2021-11-01; point of interconnection: Austin Substation 345kV Bus; AMEREN TRANSMISSION COMPANY OF ILLINOIS (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

### MEPI GT Facility (L100000401578), Joppa, Massac County

No queue entry matched.

### Marion Plant (L100000103868), Marion, Williamson County

No queue entry matched.

### Marquis Solar Putnam County gas power station (L100001089146), , Putnam County

- PJM C01-2036; Natural Gas; 1150 MW; Putnam County; Active; queued 2026-04-27; in service 2031-06-30; point of interconnection: Crescent Ridge - Corbin 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Microsoft Franklin Park Data Center power station (L100001089237), Franklin Park,  County

No queue entry matched.

### Microsoft Hoffman Estates Data Center power station (L100001089238), Hoffman Estates,  County

No queue entry matched.

### Milkweed Energy Center power station (L100001089248), Winnebago,  County

No queue entry matched.

### Morris cogeneration power station (L100000402519), Morris, Grundy County

- PJM Y2-113; Natural Gas; 12.6 MW; Grundy County; In Service; queued 2012-11-02; in service 2014-03-14; point of interconnection: Morris 138kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Y3-088; Natural Gas; 20 MW; Grundy County; In Service; queued 2013-04-26; in service 2017-05-23; point of interconnection: Kendall I; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Y3-089; Natural Gas; 20 MW; Grundy County; In Service; queued 2013-04-26; in service 2017-05-23; point of interconnection: Kendall II; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Y3-090; Natural Gas; 20 MW; Grundy County; In Service; queued 2013-04-26; in service 2017-05-23; point of interconnection: Kendall III; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Y3-091; Natural Gas; 20 MW; Grundy County; In Service; queued 2013-04-26; in service 2017-05-23; point of interconnection: Kendall IV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-040; Natural Gas; 20 MW; Grundy County; In Service; queued 2014-08-27; in service 2016-01-28; point of interconnection: Morris; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-048; Natural Gas; 780 MW; Grundy County; Withdrawn; queued 2014-08-29; in service 2018-12-01; point of interconnection: Kendall; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA2-035; Natural Gas; 1019.3 MW; Grundy County; Withdrawn; queued 2014-12-30; in service 2019-06-30; point of interconnection: Collins; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB1-122; Natural Gas; 1150 MW; Grundy County; In Service; queued 2015-10-30; in service 2023-06-16; point of interconnection: Kendall-Tazewell & Dresden-Mole Creek; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-153; Natural Gas; 1250 MW; Grundy County; Withdrawn; queued 2016-10-31; in service 2021-06-01; point of interconnection: Kendall-Tazewell-Dresden-Mole Creek; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD1-039; Natural Gas; 93 MW; Grundy County; In Service; queued 2017-07-29; in service 2023-06-16; point of interconnection: Kendall-Tazewell & Dresden-Mole Creek; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-222; Natural Gas; 1270 MW; Grundy County; Withdrawn; queued 2018-09-28; in service 2022-06-01; point of interconnection: Dresden Tazewell Mole Creek; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### NRG Rockford I power station (L100000402251), Rockford, Winnebago County

- PJM U4-030; Natural Gas; 6 MW; Winnebago County; In Service; queued 2008-12-26; in service 2010-06-23; point of interconnection: Sabrooke 138kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-113; Natural Gas; 20 MW; Winnebago County; In Service; queued 2016-10-27; in service 2021-06-05; point of interconnection: Rockford; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-114; Natural Gas; 20 MW; Winnebago County; In Service; queued 2016-10-27; in service 2021-08-25; point of interconnection: Rockford II; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-115; Natural Gas; 40 MW; Winnebago County; In Service; queued 2017-03-21; in service 2021-08-27; point of interconnection: Rockford; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-116; Natural Gas; 7 MW; Winnebago County; In Service; queued 2017-03-21; in service 2021-08-25; point of interconnection: Rockford II; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-564; Natural Gas,Storage,Hybrid; 150 MW; Winnebago County; Withdrawn; queued 2021-09-10; in service 2029-06-01; point of interconnection: Rockford II 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### NRG Rockford II energy center (L100000402252), Rockford, Winnebago County

- PJM U4-030; Natural Gas; 6 MW; Winnebago County; In Service; queued 2008-12-26; in service 2010-06-23; point of interconnection: Sabrooke 138kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-113; Natural Gas; 20 MW; Winnebago County; In Service; queued 2016-10-27; in service 2021-06-05; point of interconnection: Rockford; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-114; Natural Gas; 20 MW; Winnebago County; In Service; queued 2016-10-27; in service 2021-08-25; point of interconnection: Rockford II; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-115; Natural Gas; 40 MW; Winnebago County; In Service; queued 2017-03-21; in service 2021-08-27; point of interconnection: Rockford; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-116; Natural Gas; 7 MW; Winnebago County; In Service; queued 2017-03-21; in service 2021-08-25; point of interconnection: Rockford II; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-564; Natural Gas,Storage,Hybrid; 150 MW; Winnebago County; Withdrawn; queued 2021-09-10; in service 2029-06-01; point of interconnection: Rockford II 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Nelson energy center (L100000402024), Rock Falls, Lee County

- PJM R33; Natural Gas; 600 MW; Lee County; In Service; queued 2006-10-31; in service 2015-05-08; point of interconnection: Nelson 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U2-095; Natural Gas; 600 MW; Lee County; Withdrawn; queued 2008-07-31; in service 2011-06-01; point of interconnection: Nelson 345kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-146; Natural Gas; 157 MW; Lee County; In Service; queued 2014-11-01; in service 2023-05-20; point of interconnection: Nelson; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA2-030; Natural Gas; 157 MW; Lee County; In Service; queued 2014-12-24; in service 2023-05-20; point of interconnection: Nelson; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB1-089; Natural Gas; 550 MW; Lee County; Withdrawn; queued 2015-09-30; in service 2026-06-01; point of interconnection: Byron-Wayne 345kV #1; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB1-090; Natural Gas; 550 MW; Lee County; Withdrawn; queued 2015-09-30; in service 2019-06-01; point of interconnection: Byron-Wayne 345kV #2; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB2-173; Natural Gas; 28 MW; Lee County; Withdrawn; queued 2016-04-29; in service 2018-06-01; point of interconnection: Nelson 345kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-185; Natural Gas; 48 MW; Lee County; In Service; queued 2016-10-31; in service 2018-12-14; point of interconnection: Lee County; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-134; Natural Gas; 24.4 MW; Lee County; In Service; queued 2018-09-24; in service 2023-05-12; point of interconnection: Nelson 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-718 - moved to TC2; Natural Gas; 38 MW; Lee County; Active; queued 2025-04-07; in service 2028-05-29; point of interconnection: Nelson 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-718; Natural Gas; 38 MW; Lee County; Active; queued 2025-04-07; in service 2028-05-29; point of interconnection: Nelson 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-700; Natural Gas; 37 MW; Lee County; Withdrawn; in service 2028-05-29; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1171; Natural Gas; 6 MW; Lee County; Active; queued 2026-04-24; in service 2028-04-28; point of interconnection: Nelson 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Pinckneyville power station (L100000402340), Pinckneyville, Perry County

No queue entry matched.

### Prairie Pulse power station (L100001089148), , Lasalle County

- PJM C01-1571; Natural Gas; 346 MW; Lasalle County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: LaSalle 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Raccoon Creek energy center (L100000402341), Flora, Clay County

No queue entry matched.

### Rocky Road power station (L100000402254), East Dundee, Kane County

- PJM L13_CE25; Natural Gas; 29 MW; Kane County; In Service; queued 2003-12-26; in service 2005-06-01; point of interconnection: Geneva; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM T74; Natural Gas; 16 MW; Kane County; In Service; queued 2007-09-26; in service 2013-01-08; point of interconnection: Elgin; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE2-312; Natural Gas; 7 MW; Kane County; Withdrawn; queued 2019-03-29; in service 2019-06-01; point of interconnection: Rocky Road; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AF1-072; Natural Gas; 17.2 MW; Kane County; Withdrawn; queued 2019-08-14; in service 2019-08-01; point of interconnection: Rocky Road; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Southeast Chicago Energy Project (L100000401941), Chicago, Cook County

- PJM U1-054; Natural Gas; 27 MW; Cook County; In Service; queued 2008-03-26; in service 2013-01-25; point of interconnection: Calumet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-129; Natural Gas; 27 MW; Cook County; Withdrawn; queued 2014-10-31; in service 2018-06-01; point of interconnection: Northbrook-Skokie; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-067; Natural Gas; 1092 MW; Cook County; Withdrawn; queued 2016-09-21; in service 2021-12-01; point of interconnection: Davis Creek-Burnham; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AG1-507; Natural Gas; 296 MW; Cook County; Withdrawn; queued 2020-09-30; in service 2024-06-01; point of interconnection: Calumet 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Stream Data Centers Elk Grove Village Data Center power station (L100001089338), Elk Grove Village, Cook County

- PJM U1-054; Natural Gas; 27 MW; Cook County; In Service; queued 2008-03-26; in service 2013-01-25; point of interconnection: Calumet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-129; Natural Gas; 27 MW; Cook County; Withdrawn; queued 2014-10-31; in service 2018-06-01; point of interconnection: Northbrook-Skokie; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-067; Natural Gas; 1092 MW; Cook County; Withdrawn; queued 2016-09-21; in service 2021-12-01; point of interconnection: Davis Creek-Burnham; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AG1-507; Natural Gas; 296 MW; Cook County; Withdrawn; queued 2020-09-30; in service 2024-06-01; point of interconnection: Calumet 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

### Tate & Lyle Decatur cogeneration power station (L100000407386), Decatur, Macon County

- MISO J1839; Gas; 340.3 MW; Macon County; Done; queued 2020-06-25; in service 2027-01-01; point of interconnection: Decatur ADM North 138 kV; AMEREN ILLINOIS (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

### University Park North power station (L100000402061), University Park, Will County

- PJM O43; Natural Gas; 54 MW; Will County; In Service; queued 2005-07-07; in service 2011-12-19; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U3-031; Natural Gas; 40 MW; Will County; In Service; queued 2008-10-31; in service 2013-01-24; point of interconnection: Lincoln Generating Facility; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U4-033; Natural Gas; 36 MW; Will County; In Service; queued 2008-12-31; in service 2014-01-21; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Z1-127; Natural Gas; 20 MW; Will County; In Service; queued 2013-10-31; in service 2014-02-10; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-078; Natural Gas; 20 MW; Will County; In Service; queued 2014-10-23; in service 2016-06-01; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-142A; Natural Gas; 64 MW; Will County; Deactivated; queued 2016-10-28; in service 2020-12-08; point of interconnection: Joliet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-204; Natural Gas; 1115.9 MW; Will County; In Service; queued 2016-10-31; in service 2022-05-03; point of interconnection: Elwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-117; Natural Gas; 46 MW; Will County; In Service; queued 2017-03-21; in service 2023-11-06; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-194; Natural Gas; 120 MW; Will County; Partially in Service - Under Construction; queued 2018-03-31; in service 2027-01-01; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-198; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-03-30; in service 2020-03-01; point of interconnection: Ellwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070 - moved to TC1; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-567 - moved to TC2; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-567; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1569; Natural Gas; 346 MW; Will County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: Braidwood 345 kV Switchyard 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### University Park South power station (L100000402343), University Park, Will County

- PJM O43; Natural Gas; 54 MW; Will County; In Service; queued 2005-07-07; in service 2011-12-19; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U3-031; Natural Gas; 40 MW; Will County; In Service; queued 2008-10-31; in service 2013-01-24; point of interconnection: Lincoln Generating Facility; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U4-033; Natural Gas; 36 MW; Will County; In Service; queued 2008-12-31; in service 2014-01-21; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Z1-127; Natural Gas; 20 MW; Will County; In Service; queued 2013-10-31; in service 2014-02-10; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-078; Natural Gas; 20 MW; Will County; In Service; queued 2014-10-23; in service 2016-06-01; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-142A; Natural Gas; 64 MW; Will County; Deactivated; queued 2016-10-28; in service 2020-12-08; point of interconnection: Joliet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-204; Natural Gas; 1115.9 MW; Will County; In Service; queued 2016-10-31; in service 2022-05-03; point of interconnection: Elwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-117; Natural Gas; 46 MW; Will County; In Service; queued 2017-03-21; in service 2023-11-06; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-194; Natural Gas; 120 MW; Will County; Partially in Service - Under Construction; queued 2018-03-31; in service 2027-01-01; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-198; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-03-30; in service 2020-03-01; point of interconnection: Ellwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070 - moved to TC1; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-567 - moved to TC2; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-567; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1569; Natural Gas; 346 MW; Will County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: Braidwood 345 kV Switchyard 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Venice power station (L100000402342), Venice, Madison County

No queue entry matched.

### Will County Facility power station (L100001089151), , Will County

- PJM O43; Natural Gas; 54 MW; Will County; In Service; queued 2005-07-07; in service 2011-12-19; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U3-031; Natural Gas; 40 MW; Will County; In Service; queued 2008-10-31; in service 2013-01-24; point of interconnection: Lincoln Generating Facility; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U4-033; Natural Gas; 36 MW; Will County; In Service; queued 2008-12-31; in service 2014-01-21; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Z1-127; Natural Gas; 20 MW; Will County; In Service; queued 2013-10-31; in service 2014-02-10; point of interconnection: University Park; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AA1-078; Natural Gas; 20 MW; Will County; In Service; queued 2014-10-23; in service 2016-06-01; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-142A; Natural Gas; 64 MW; Will County; Deactivated; queued 2016-10-28; in service 2020-12-08; point of interconnection: Joliet; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-204; Natural Gas; 1115.9 MW; Will County; In Service; queued 2016-10-31; in service 2022-05-03; point of interconnection: Elwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC2-117; Natural Gas; 46 MW; Will County; In Service; queued 2017-03-21; in service 2023-11-06; point of interconnection: University Park North; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-194; Natural Gas; 120 MW; Will County; Partially in Service - Under Construction; queued 2018-03-31; in service 2027-01-01; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AD2-198; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-03-30; in service 2020-03-01; point of interconnection: Ellwood; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070 - moved to TC1; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-567 - moved to TC2; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AE1-070; Natural Gas; 135 MW; Will County; Withdrawn; queued 2018-07-31; in service 2020-12-31; point of interconnection: Elwood 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM AH1-567; Natural Gas; 5 MW; Will County; Withdrawn; queued 2021-09-10; in service 2025-11-27; point of interconnection: University Park 138 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1569; Natural Gas; 346 MW; Will County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: Braidwood 345 kV Switchyard 345 kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/m/cycle-service-request-status

### Zion energy center (L100000402389), Zion, Lake County

- PJM S55; Natural Gas; 495 MW; Lake County; In Service; queued 2007-06-06; in service 2011-12-19; point of interconnection: Zion 345kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM X2-019; Natural Gas; 180 MW; Lake County; Withdrawn; queued 2011-05-25; in service 2015-05-31; point of interconnection: Silver Lake 345kV; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Y2-103; Natural Gas; 360 MW; Lake County; Withdrawn; queued 2012-11-01; in service 2016-06-01; point of interconnection: Zion Energy Center; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Y3-013; Natural Gas; 90 MW; Lake County; In Service; queued 2012-12-27; in service 2021-01-12; point of interconnection: Zion Energy Center; ComEd (same county, gas or oil, check it is this plant). Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

## Gas and oil entries that match no GEM plant (possible new plants or uprates)

- PJM AA2-067; Natural Gas; 10 MW; Boone County; Withdrawn; queued 2015-02-27; in service 2017-06-01; point of interconnection: Belvidere; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB1-086; Natural Gas; 550 MW; Mclean County; Withdrawn; queued 2015-09-30; in service 2019-06-01; point of interconnection: Pontiac Midpoint 345kV; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB1-091; Natural Gas; 550 MW; Kankakee County; Withdrawn; queued 2015-09-30; in service 2019-06-01; point of interconnection: Davis Creek 345kV; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AB2-096; Natural Gas; 350 MW; Boone County; Withdrawn; queued 2016-04-27; in service 2024-04-30; point of interconnection: Silver Lake-Cherry Valley; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-109; Natural Gas; 30 MW; Du Page County; In Service; queued 2016-10-26; in service 2020-08-27; point of interconnection: Aurora 345kV; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-110; Natural Gas; 30 MW; Du Page County; In Service; queued 2016-10-26; in service 2023-04-30; point of interconnection: Aurora 138kV; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AC1-111; Natural Gas; 36 MW; Du Page County; In Service; queued 2016-10-26; in service 2020-08-27; point of interconnection: Aurora 138kV; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM AH1-563; Natural Gas,Storage,Hybrid; 150 MW; Not Specified County; Withdrawn; queued 2021-09-11; in service 2029-06-01; point of interconnection: Aurora E.C. 138kV; ComEd. Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM C01-1570; Natural Gas; 347 MW; Ogle County; Active; queued 2026-04-25; in service 2029-12-31; point of interconnection: Byron 345 kV Switchyard 345 kV; ComEd. Citation: https://www.pjm.com/planning/m/cycle-service-request-status
- PJM M21; Diesel; 20 MW; Ogle County; In Service; queued 2004-07-23; in service 2005-11-11; point of interconnection: Rochelle; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM O05; Diesel; 2 MW; Ogle County; In Service; queued 2005-02-22; in service 2005-06-30; point of interconnection: Rochelle; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM O27; Natural Gas; 60 MW; Livingston County; Withdrawn; queued 2005-05-13; in service 2015-05-31; point of interconnection: Powerton-Goodings Grove 345kV; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U3-021; Natural Gas; 100 MW; Boone County; Withdrawn; queued 2008-09-29; in service 2024-04-30; point of interconnection: Silver Lake-Cherry Valley; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM U4-027; Natural Gas; 100 MW; Henry County; Withdrawn; queued 2008-12-22; in service 2018-12-31; point of interconnection: Normandy-Kewanee 138kV; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status
- PJM Z2-041; Natural Gas; 435 MW; Mchenry County; Withdrawn; queued 2014-02-27; in service 2018-05-01; point of interconnection: Silver Lake; ComEd. Citation: https://www.pjm.com/planning/service-requests/serial-service-request-status

## Entries with fuel not shown (state's own transmission owner with the state blanked, a PJM entry with no fuel, or an SPP thermal entry with no fuel)

MISO blanks state, fuel, county and point of interconnection on its newest entries. Sizes of 100 MW or more are worth a look when the sweep reaches the plant's utility.

- MISO J4518; (not shown); 774.9 MW; Active; queued 2026-09-11; in service 2030-06-01; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO J4343; (not shown); 500 MW; Redwood County; Active; queued 2026-09-09; in service 2031-09-30; point of interconnection: Cedar Mountain - Lyon County 345.0kV; AMEREN ILLINOIS
- MISO R1055; (not shown); 322 MW; Peoria County; Done; queued 2024-07-12; in service 2025-09-30; point of interconnection: E.D. Edwards 138kV; AMEREN ILLINOIS
- MISO J4443; (not shown); 300 MW; Active; queued 2026-09-07; in service 2031-09-30; AMEREN ILLINOIS
- MISO J4344; (not shown); 300 MW; Macon County; Active; queued 2026-09-09; in service 2028-09-06; point of interconnection: Oreana; AMEREN ILLINOIS
- MISO J4498; (not shown); 300 MW; Active; queued 2026-09-09; in service 2031-09-01; AMEREN ILLINOIS
- MISO J4260; (not shown); 300 MW; Wayne County; Active; queued 2026-08-25; in service 2031-06-01; point of interconnection: Kays - Reifen 138kV; AMEREN ILLINOIS
- MISO J4334; (not shown); 294 MW; Active; queued 2026-09-03; in service 2031-11-30; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO R1054; (not shown); 261 MW; Tazewell County; Withdrawn; queued 2024-07-12; in service 2025-09-30; point of interconnection: E.D. Edwards 69kV; AMEREN ILLINOIS
- MISO J4504; (not shown); 260 MW; Active; queued 2026-09-11; in service 2031-06-30; AMEREN ILLINOIS
- MISO J4412; (not shown); 250 MW; Active; queued 2026-09-22; in service 2029-03-16; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO J4262; (not shown); 250 MW; Tazewell County; Active; queued 2026-08-20; in service 2030-12-01; point of interconnection: Tazewell; AMEREN ILLINOIS
- MISO J4329; (not shown); 250 MW; Active; queued 2026-09-01; in service 2030-04-15; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO J4336; (not shown); 250 MW; Active; queued 2026-09-04; in service 2030-04-15; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO J4254; (not shown); 250 MW; Active; queued 2026-08-08; in service 2031-04-01; AMEREN ILLINOIS
- MISO J4321; (not shown); 250 MW; Redwood County; Active; queued 2026-09-09; in service 2031-09-30; point of interconnection: Cedar Mountain - Lyon County 345.0kV; AMEREN ILLINOIS
- MISO J4283; (not shown); 243.4 MW; Active; queued 2026-09-01; in service 2030-04-15; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO J4282; (not shown); 242.8 MW; Active; queued 2026-09-01; in service 2030-04-15; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO J4301; (not shown); 240 MW; Peoria County; Active; queued 2026-09-08; in service 2031-11-01; point of interconnection: 7FARGO - 7SANDBURG 345.0kV; AMEREN ILLINOIS
- MISO S1057; (not shown); 210 MW; Cumberland And Coles County; Active; queued 2024-07-15; in service 2027-07-11; point of interconnection: Neoga South; AMEREN ILLINOIS
- MISO J4402; (not shown); 200 MW; Vermilion County; Active; queued 2026-09-11; in service 2030-07-01; point of interconnection: J2192 POI; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO J4438; (not shown); 200 MW; Active; queued 2026-09-11; in service 2031-05-15; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO J4267; (not shown); 200 MW; Tazewell County; Active; queued 2026-08-20; in service 2030-12-01; point of interconnection: Tazewell; AMEREN ILLINOIS
- MISO J4363; (not shown); 200 MW; Active; queued 2026-09-10; in service 2029-09-01; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO J4232; (not shown); 200 MW; Active; queued 2026-03-20; in service 2031-06-30; AMEREN ILLINOIS
- MISO R1056; (not shown); 184.71 MW; Tazewell County; Withdrawn; queued 2024-07-12; in service 2025-09-30; point of interconnection: E.D. Edwards 138kV; AMEREN ILLINOIS
- MISO J2656; (not shown); 180 MW; Macon County; Active; queued 2022-09-15; in service 2026-05-01; point of interconnection: 4LATHAM-4N DEC E 138 kV
- MISO J2656; (not shown); 180 MW; Macon County; Active; queued 2022-09-15; in service 2026-05-01; point of interconnection: 4LATHAM-4N DEC E 138 kV; AMEREN ILLINOIS
- MISO J4415; (not shown); 150 MW; Active; queued 2026-09-11; in service 2030-04-30; AMEREN TRANSMISSION COMPANY OF ILLINOIS
- MISO J4419; (not shown); 150 MW; Active; queued 2026-09-12; in service 2031-06-30; AMEREN ILLINOIS
- MISO J4465; (not shown); 150 MW; Active; queued 2026-09-14; in service 2031-08-31; AMEREN ILLINOIS
- MISO J4429; (not shown); 150 MW; Active; queued 2026-09-10; in service 2031-01-01; AMEREN ILLINOIS
- MISO S1052; (not shown); 150 MW; Cumberland County; Active; queued 2024-06-14; in service 2026-09-22; point of interconnection: Neoga South 138kV; AMEREN ILLINOIS
- MISO J4439; (not shown); 140 MW; Active; queued 2026-09-11; in service 2028-11-01; AMEREN ILLINOIS
- MISO S1143; (not shown); 135 MW; Active; queued 2026-01-20; in service 2027-12-31; AMEREN ILLINOIS
- MISO S1040; (not shown); 135 MW; Mclean County; Done; queued 2022-12-16; in service 2026-04-23; point of interconnection: Gibson City South (347114); AMEREN ILLINOIS
- MISO S1041; (not shown); 135 MW; Ford County; Done; queued 2023-05-19; in service 2026-04-23; point of interconnection: Gibson City South (347114); AMEREN ILLINOIS
- MISO J4238; (not shown); 125 MW; Active; queued 2026-04-10; in service 2029-12-30; AMEREN ILLINOIS
- MISO J4401; (not shown); 123 MW; Active; queued 2026-09-08; in service 2005-10-01; AMEREN ILLINOIS
- MISO J4247; (not shown); 120 MW; Active; queued 2026-06-24; in service 2031-10-01; AMEREN ILLINOIS
- MISO S1168; (not shown); 99 MW; Marion County; Active; queued 2026-07-02; in service 2028-12-01; point of interconnection: Finks 138 kV; AMEREN ILLINOIS
- MISO S1030; (not shown); 99 MW; Fayette County; Withdrawn; queued 2022-06-13; in service 2024-02-01
- MISO S1029; (not shown); 99 MW; Mclean County; Withdrawn; queued 2022-06-03; in service 2024-02-01; point of interconnection: Aster Substation
- MISO S1167; (not shown); 99 MW; Coles County; Active; queued 2026-07-02; in service 2028-12-01; point of interconnection: Greenway 138 kV; AMEREN ILLINOIS
- MISO S1149; (not shown); 80 MW; Active; queued 2026-02-09; in service 2028-08-01; AMEREN ILLINOIS
- MISO S1150; (not shown); 80 MW; Active; queued 2026-03-24; in service 2028-08-01; AMEREN ILLINOIS
- MISO J4257; (not shown); 80 MW; Active; queued 2026-08-17; in service 2031-10-01; AMEREN ILLINOIS
