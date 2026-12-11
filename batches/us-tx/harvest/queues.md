# Texas interconnection queues, gas and oil (2026-12-10)

A queue entry is a lead, not proof that a plant exists or will be built. The queue file or page below is the citation.

## Sources

- MISO generator interconnection queue (includes ERAS rows): open JSON https://www.misoenergy.org/api/giqueue/getprojects, plain GET; 4124 projects, 88 in Texas, 17 state-hidden leads of the state's own owners, 0 ERAS rows, 3 state-hidden entries of owners shared with other states not kept, 68 entries with neither state nor owner shown (https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/)
- SPP generator interconnection active queue (includes ERAS rows): open CSV https://opsportal.spp.org/Studies/GenerateActiveCSV, plain GET; last updated 2026-12-09; 1018 requests, 106 in Texas, 21 gas or oil, 0 thermal with no fuel shown (https://opsportal.spp.org/Studies/GIActive)
- ERCOT Generator Interconnection Status (GIS) report: open workbook 20261201_GIS_Report_November2026.xlsx from the ERCOT report listing https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933, plain GET; 1747 large and 31 small generator requests, 169 inactive, 12 cancelled this month; 159 Texas gas, oil or fuel-not-shown requests; ERCOT lists a request only after it asks for a Full Interconnection Study, so a brand-new request can be missing (https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933)
- EPE queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 19 Texas requests in the EPE queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)

## Completeness

- MISO generator interconnection queue (includes ERAS rows): 4124 rows read, 105 for the state, 4 gas or oil, 16 fuel not shown
- SPP generator interconnection active queue (includes ERAS rows): 1018 rows read, 106 for the state, 21 gas or oil, 0 fuel not shown
- ERCOT Generator Interconnection Status (GIS) report: 1778 rows read, 1778 for the state, 159 gas or oil, 0 fuel not shown
- EPE queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 19 for the state, 4 gas or oil, 0 fuel not shown

Requests to answer in coverage.json under `queues`: 154.

- MISO S1156
- MISO S1157
- MISO J4258
- MISO J4386
- MISO J4387
- MISO J4390
- MISO J4441
- MISO J4474
- MISO J4385
- MISO J4246
- MISO J1834
- MISO R1003
- MISO J4239
- MISO J4410
- MISO R5099
- MISO J4426
- MISO J4411
- SPP GEN-2024-377
- SPP GEN-2024-343
- SPP GEN-2023-204
- SPP GEN-2023-059
- SPP GEN-2022-GR1
- SPP GEN-2022-147
- SPP GEN-2011-048
- SPP GEN-2006-015
- SPP GEN-2004-015
- SPP ERAS-2025-016
- SPP ERAS-2025-002
- ERCOT 18INR0009
- ERCOT 22INR0497
- ERCOT 23INR0029
- ERCOT 23INR0486
- ERCOT 24INR0145
- ERCOT 24INR0410
- ERCOT 24INR0567
- ERCOT 24INR0576
- ERCOT 25INR0008
- ERCOT 26INR0261
- ERCOT 26INR0294
- ERCOT 26INR0370
- ERCOT 26INR0396
- ERCOT 26INR0408
- ERCOT 26INR0519
- ERCOT 26INR0537
- ERCOT 26INR0560
- ERCOT 26INR0597
- ERCOT 26INR0664
- ERCOT 26INR0685
- ERCOT 27INR0071
- ERCOT 27INR0084
- ERCOT 27INR0095
- ERCOT 27INR0181
- ERCOT 27INR0297
- ERCOT 27INR0321
- ERCOT 27INR0324
- ERCOT 27INR0337
- ERCOT 27INR0497
- ERCOT 27INR0498
- ERCOT 27INR0572
- ERCOT 27INR0575
- ERCOT 27INR0581
- ERCOT 27INR0582
- ERCOT 27INR0606
- ERCOT 27INR0631
- ERCOT 27INR0651
- ERCOT 27INR0652
- ERCOT 27INR0653
- ERCOT 28INR0086
- ERCOT 28INR0087
- ERCOT 28INR0089
- ERCOT 28INR0090
- ERCOT 28INR0100
- ERCOT 28INR0105
- ERCOT 28INR0108
- ERCOT 28INR0109
- ERCOT 28INR0121
- ERCOT 28INR0219
- ERCOT 28INR0294
- ERCOT 28INR0325
- ERCOT 28INR0413
- ERCOT 28INR0456
- ERCOT 28INR0459
- ERCOT 28INR0494
- ERCOT 28INR0496
- ERCOT 28INR0497
- ERCOT 28INR0499
- ERCOT 28INR0508
- ERCOT 28INR0509
- ERCOT 28INR0524
- ERCOT 28INR0530
- ERCOT 28INR0532
- ERCOT 29INR0041
- ERCOT 29INR0068
- ERCOT 29INR0120
- ERCOT 29INR0150
- ERCOT 29INR0166
- ERCOT 29INR0167
- ERCOT 29INR0175
- ERCOT 29INR0176
- ERCOT 29INR0191
- ERCOT 29INR0199
- ERCOT 29INR0206
- ERCOT 29INR0248
- ERCOT 29INR0264
- ERCOT 29INR0287
- ERCOT 29INR0298
- ERCOT 29INR0333
- ERCOT 29INR0336
- ERCOT 29INR0340
- ERCOT 29INR0341
- ERCOT 29INR0354
- ERCOT 29INR0361
- ERCOT 29INR0363
- ERCOT 29INR0397
- ERCOT 29INR0410
- ERCOT 29INR0415
- ERCOT 29INR0416
- ERCOT 29INR0417
- ERCOT 29INR0418
- ERCOT 29INR0419
- ERCOT 29INR0420
- ERCOT 30INR0020
- ERCOT 30INR0031
- ERCOT 30INR0051
- ERCOT 30INR0052
- ERCOT 30INR0054
- ERCOT 30INR0071
- ERCOT 30INR0073
- ERCOT 30INR0077
- ERCOT 30INR0080
- ERCOT 30INR0084
- ERCOT 30INR0091
- ERCOT 30INR0105
- ERCOT 30INR0106
- ERCOT 30INR0107
- ERCOT 30INR0110
- ERCOT 30INR0113
- ERCOT 30INR0114
- ERCOT 30INR0143
- ERCOT 30INR0150
- ERCOT 31INR0010
- ERCOT 31INR0011
- ERCOT 31INR0013
- ERCOT 31INR0019
- ERCOT 31INR0021
- ERCOT 31INR0022
- ERCOT 31INR0025
- ERCOT 32INR0003
- ERCOT 32INR0006
- ERCOT 32INR0007
- ERCOT 32INR0008
- ERCOT 32INR0009
- ERCOT 33INR0005
- ERCOT 33INR0006

## Matched to GEM plants

### ABI-1 Electric Generating Unit power plant (L100001048429), Abilene, Shackelford County

No queue entry matched.

### Aegle Power Generation Station (L100000402414), Harlingen, Cameron County

- ERCOT 27INR0084; Gas; 1536.4 MW; Cameron County; Active; queued 2024-07-22; in service 2027-07-30; point of interconnection: (#79501) Kingfisher 345 kV; Aegle Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0410; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8759 WREN7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0415; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8759 WREN7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0416; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8318 RIOHONDO7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Air Products Gulf Coast Ammonia power station (L100001023663), Texas City,  County

No queue entry matched.

### Air Products Port Arthur power station (L100000401684), Port Arthur, Jefferson County

- MISO J3708; Gas; 735 MW; Jefferson County; Withdrawn; queued 2024-04-17; in service 2027-04-30; point of interconnection: LEGEND; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- MISO J3587; Gas; 110 MW; Jefferson County; Withdrawn; queued 2024-04-18; in service 2027-07-01; point of interconnection: PORT ACRES BULK; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- ERCOT 30INR0020; Gas; 1298 MW; Jefferson County; Active; queued 2025-09-09; in service 2031-06-01; point of interconnection: 40850 Jordan; Willow Oak Energy LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Alpha Digital Campus Power Plant (L100001084869), , Reeves County

- ERCOT 26INR0685; Gas; 400 MW; Reeves County; Active; queued 2025-07-22; in service 2027-05-01; point of interconnection: 38095 TNJACKRBT1 138kV; August Partners LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0297; Gas; 224.5 MW; Reeves County; Active; queued 2024-07-01; in service 2027-06-11; point of interconnection: Tap 138 KV 38045 IH20-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0572; Gas; 371 MW; Reeves County; Active; queued 2025-10-21; in service 2027-11-04; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0628; Gas; 39.78 MW; Reeves County; Active; queued 2026-11-04; in service 2027-07-01; point of interconnection: DIAMOND4A (60727); Diamond Power Generation Project (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0219; Gas; 113.8 MW; Reeves County; Active; queued 2024-12-19; in service 2028-03-15; point of interconnection: 11200 Longpast_T8 138kv; BPX Production Company (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0413; Gas; 224.5 MW; Reeves County; Active; queued 2025-07-29; in service 2027-09-29; point of interconnection: Tap 138 KV 38055 Saltdraw-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0459; Gas; 950 MW; Reeves County; Active; queued 2025-11-18; in service 2028-04-20; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0499; Gas; 58.26 MW; Reeves County; Active; queued 2026-04-28; in service 2027-12-31; point of interconnection: 38044 TNCOWPEN__3 345kV; PowerBridge LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0199; Gas; 1056 MW; Reeves County; Active; queued 2026-02-25; in service 2029-07-19; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0354; Gas; 1174.4 MW; Reeves County; Active; queued 2026-09-04; in service 2031-02-28; point of interconnection: TNMP Cowpen 345kV Substation POIB 38044 (4 mile transmission line will connect POI at customer substation to POIB in the Cowpen substation); NRG Wolf Bone Energy Center LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0645; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: Station Name: COYOTSPR Load Name: COYOTE_1 Bus#: 38113 Voltage: 138 kV DAC: COYOTSPR_LD8 COYOTSPR/COYOTE_1/38113/COYOTSPR_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0646; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: SADLBACK/SADLBK_1/38058/SADLBACK_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Antelope power station (L100000409202), , Hale County

- SPP GEN-2022-147; CTG; 203 MW; nearest town or county: Hale; IA FULLY EXECUTED/ON SCHEDULE; queued 2023-02-21; in service 2024-02-27; point of interconnection: Tuco 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2015-041; CT; 5 MW; nearest town or county: Hale County; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2015-09-30; in service 2015-07-01; point of interconnection: TUCO 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2013-016; CT; 203 MW; nearest town or county: Hale; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2013-03-29; in service 2016-12-01; point of interconnection: TUCO 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2012-037; CT; 203 MW; nearest town or county: Hale; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2012-09-30; in service 2015-03-01; point of interconnection: TUCO 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2006-018; CT; 168.1 MW; nearest town or county: Hale; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2010-06-01; in service 2007-06-01; point of interconnection: TUCO 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- ERCOT 27INR0181; Gas; 210 MW; Hale County; Active; queued 2024-04-09; in service 2027-02-28; point of interconnection: 141607 AEEC_5; Golden Spread Electric Cooperative, Inc. (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0175; Gas; 990.6 MW; Hale County; Active; queued 2025-08-27; in service 2030-04-16; point of interconnection: 345 kV Blackwater Draw Switch (#23920); Fort Worth Power Core LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Arthur Von Rosenberg power station (L100000401804), Elmendorf, Bexar County

- ERCOT 24INR0427; Gas; 11.3 MW; Bexar County; Synchronized 2023-12-04, commissioning; queued 2022-10-24; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0531; Gas; 23.2 MW; Bexar County; Synchronized 2024-11-22, commissioning; queued 2023-10-13; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### BASF Freeport Works power station (L100000402455), Feeeport, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Bacliff power station (L100000402201), Bacliff, Galveston County

- ERCOT 21INR0012; Gas; 14 MW; Galveston County; Synchronized 2024-07-10, commissioning; queued 2018-06-07; in service 2025-12-31; point of interconnection: 39140 TNTxCityMain 69kV (Will be upgraded to 138kV); Air Products (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Barney M Davis power station (L100000402152), Corpus Christi, Nueces County

- ERCOT 27INR0337; Gas; 167.8 MW; Nueces County; Active; queued 2024-08-16; in service 2029-05-31; point of interconnection: 8475 JAVELINA4A 138 KV; HEP Power Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0121; Gas; 183.6 MW; Nueces County; Active; queued 2024-08-16; in service 2029-05-31; point of interconnection: 8475 JAVELINA4A 138kV; HEP Power Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Bastrop County Power Plant (L100001045975), Cedar Creek, Bastrop County

- ERCOT 26INR0261; Gas; 1104 MW; Bastrop County; Active; queued 2024-02-02; in service 2027-12-07; point of interconnection: 7048 L_GARFIE5_1Y 345kV; MPH Bastrop Peakers, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0560; Gas; 506.38 MW; Bastrop County; Active; queued 2025-05-27; in service 2029-09-28; point of interconnection: Tap 345kV 7042 ZORN - 7040 AUSTROP; Fort Worth Power Core LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0166; Gas; 113.02 MW; Bastrop County; Active; queued 2025-07-07; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0052; Gas; 880 MW; Bastrop County; Active; queued 2025-06-19; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0010; Gas; 113.02 MW; Bastrop County; Active; queued 2025-07-07; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Bastrop energy center (L100000401742), Cedar Creek, Bastrop County

- ERCOT 26INR0261; Gas; 1104 MW; Bastrop County; Active; queued 2024-02-02; in service 2027-12-07; point of interconnection: 7048 L_GARFIE5_1Y 345kV; MPH Bastrop Peakers, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0560; Gas; 506.38 MW; Bastrop County; Active; queued 2025-05-27; in service 2029-09-28; point of interconnection: Tap 345kV 7042 ZORN - 7040 AUSTROP; Fort Worth Power Core LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0166; Gas; 113.02 MW; Bastrop County; Active; queued 2025-07-07; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0052; Gas; 880 MW; Bastrop County; Active; queued 2025-06-19; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0010; Gas; 113.02 MW; Bastrop County; Active; queued 2025-07-07; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Bayou cogeneration plant (L100000402437), Pasadena, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Baytown energy center (L100000402523), Baytown, Chambers County

No queue entry matched.

### Bell County Power Plant (L100001045977), Temple, Bell County

- ERCOT 28INR0508; Gas; 1139.69 MW; Bell County; Active; queued 2026-07-06; in service 2029-10-19; point of interconnection: Tap #3414 Temple Switch - #3780 Tower Switch 345kV DCKT Line; Kalnin Ventures, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0206; Gas; 636.9 MW; Bell County; Active; queued 2025-11-05; in service 2030-06-14; point of interconnection: Tap #3414 Temple Switch - #3780 Tower Switch 345kV DCKT Line; BKV-BPP Power (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Big Hill Energy Power Plant (L100001083410), Bay City, Matagorda County

No queue entry matched.

### Black Hawk Station (L100000402453), Borger, Hutchinson County

No queue entry matched.

### Boling Generation power plant (L100001045978), , Wharton County

- ERCOT 24INR0576; Gas; 400 MW; Wharton County; Active; queued 2023-12-04; in service 2028-12-16; point of interconnection: 43340 Gulftie 138kV; Boling Generation (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0605; Gas; 16.1 MW; Wharton County; Synchronized 2025-02-17, commissioning; queued 2023-07-31; in service 2025-03-27; point of interconnection: 43340 Gulftie 138 kV; Wharton County Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Bosque County Peaking power station (L100000401760), Laquna Park, Bosque County

No queue entry matched.

### Bowie County power plant (L100001083412), Hooks, Bowie County

No queue entry matched.

### Braes Bayou Plant (L100000407486), Richmond, Fort Bend County

No queue entry matched.

### Brotman power station (L100000408056), Rosharon, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Bulldog Power Plant (L100001045979), Sweeny, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Burr Computer Environments Energy Center (L100001083713), Cedar Creek, Bastrop County

- ERCOT 26INR0261; Gas; 1104 MW; Bastrop County; Active; queued 2024-02-02; in service 2027-12-07; point of interconnection: 7048 L_GARFIE5_1Y 345kV; MPH Bastrop Peakers, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0560; Gas; 506.38 MW; Bastrop County; Active; queued 2025-05-27; in service 2029-09-28; point of interconnection: Tap 345kV 7042 ZORN - 7040 AUSTROP; Fort Worth Power Core LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0166; Gas; 113.02 MW; Bastrop County; Active; queued 2025-07-07; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0052; Gas; 880 MW; Bastrop County; Active; queued 2025-06-19; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0010; Gas; 113.02 MW; Bastrop County; Active; queued 2025-07-07; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### C R Wing cogeneration plant (L100000402501), Big Spring, Howard County

No queue entry matched.

### CFB power plant (L100000401959), Point Comfort, Calhoun County

No queue entry matched.

### CPS Energy IRP 2023 power station 1 (L100001081904), ,  County

No queue entry matched.

### CPS Energy IRP 2023 power station 2 (L100001081905), ,  County

No queue entry matched.

### CPV Basin Ranch Energy Center (L100001025975), , Ward County

- ERCOT 25INR0008; Gas; 1350 MW; Ward County; Active; queued 2020-08-04; in service 2028-12-01; point of interconnection: tap 345kV Riverton Switch - Sand Lake Switch; CPV Basin Ranch, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0724; Gas; 18.2 MW; Ward County; Active; queued 2025-09-22; in service 2030-04-16; point of interconnection: Tap #1107 Monahans Tap 2 to #11117 Pecos Trail 138kV; Liberty Power Innovations LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0105; Gas; 440 MW; Ward County; Active; queued 2024-07-22; in service 2028-05-01; point of interconnection: Tap 345kV 11010 Wolf Switch - 11188 Quarry Field Switch Ckt 2; Permian Power I LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0109; Gas; 440 MW; Ward County; Active; queued 2024-07-22; in service 2028-06-30; point of interconnection: Tap 345kV 11010 Wolf Switch - 11188 Quarry Field Switch Ckt 2; Permian Power I LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Carson County Power Plant (L100001048149), Panhandle, Carson County

No queue entry matched.

### Cedar Bayou 4 power station (L100000401589), Eldon, Chambers County

No queue entry matched.

### Cedar Bayou power station (L100000402144), Baytown, Chambers County

- ERCOT 23INR0029; Gas; 697 MW; Chambers County; Active; queued 2020-03-26; in service 2028-03-31; point of interconnection: 40000 Cedar Bayou 345kV; NRG Cedar Bayou 5 LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Central Utility Plant - Texas A&M power station (L100000402533), College Station, Brazos County

- ERCOT 28INR0530; Gas; 1022.08 MW; Brazos County; Active; queued 2026-06-12; in service 2028-10-01; point of interconnection: Jack Creek Station 345 kV (#975); Wickson Creek Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Chamon power station (L100000402196), Houston, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Channel energy center LLC power station (L100000401683), Pasadena, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Channelview cogeneration plant (L100000401682), Channelview, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Cherokee County power plant (L100001083411), Reklaw, Cherokee County

No queue entry matched.

### Circe Energy Data Centers E. Monahans Campus (L100001083414), Monahans, Ward County

- ERCOT 25INR0008; Gas; 1350 MW; Ward County; Active; queued 2020-08-04; in service 2028-12-01; point of interconnection: tap 345kV Riverton Switch - Sand Lake Switch; CPV Basin Ranch, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0724; Gas; 18.2 MW; Ward County; Active; queued 2025-09-22; in service 2030-04-16; point of interconnection: Tap #1107 Monahans Tap 2 to #11117 Pecos Trail 138kV; Liberty Power Innovations LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0105; Gas; 440 MW; Ward County; Active; queued 2024-07-22; in service 2028-05-01; point of interconnection: Tap 345kV 11010 Wolf Switch - 11188 Quarry Field Switch Ckt 2; Permian Power I LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0109; Gas; 440 MW; Ward County; Active; queued 2024-07-22; in service 2028-06-30; point of interconnection: Tap 345kV 11010 Wolf Switch - 11188 Quarry Field Switch Ckt 2; Permian Power I LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Clear Springs energy center (L100000402397), New Braunfels, Guadalupe County

- ERCOT 28INR0532; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2028-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0363; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2029-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0143; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2030-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0025; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2031-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0007; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2032-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 23INR0483; Gas; 3.1 MW; Guadalupe County; Synchronized 2023-04-27, commissioning; in service 2026-08-07; point of interconnection: Rio Nogales Substation 5362 RIONOG 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0602; Gas; 3.1 MW; Guadalupe County; Synchronized 2024-04-03, commissioning; in service 2026-10-23; point of interconnection: 5362 RIONOG 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0665; Gas; 3.1 MW; Guadalupe County; Synchronized 2025-04-02, commissioning; in service 2026-10-23; point of interconnection: 5362 RIONOG 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### CloudBurst Data Center power plant (L100001047045), San Marcos, Hays County

- ERCOT 21INR0527; Gas; 18 MW; Hays County; Active; queued 2020-10-07; in service 2028-07-01; point of interconnection: 7043 Hays 345kV; HAYS ENERGY, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 22INR0586; Gas; 18 MW; Hays County; Active; queued 2022-02-21; in service 2028-07-01; point of interconnection: 7043 Haysen 345kV; HAYS ENERGY, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0694; Gas; 18 MW; Hays County; Active; queued 2024-10-18; in service 2028-07-01; point of interconnection: 7043 Hays Energy 345kV; HAYS ENERGY, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0695; Gas; 18 MW; Hays County; Active; queued 2024-10-29; in service 2028-07-01; point of interconnection: 7043 Hays Energy 345kV; HAYS ENERGY, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Coleto Creek power station (L100000104195), Fannin, Goliad County

- ERCOT 26INR0664; Gas; 655 MW; Goliad County; Active; queued 2025-04-21; in service 2026-12-15; point of interconnection: 8162 Coleto Creek 138kV; COLETO CREEK POWER LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Colorado Bend II power station (L100000401937), Wharton, Wharton County

- ERCOT 24INR0605; Gas; 16.1 MW; Wharton County; Synchronized 2025-02-17, commissioning; queued 2023-07-31; in service 2025-03-27; point of interconnection: 43340 Gulftie 138 kV; Wharton County Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Colorado Bend energy center power station (L100000401943), Wharton, Wharton County

- ERCOT 24INR0605; Gas; 16.1 MW; Wharton County; Synchronized 2025-02-17, commissioning; queued 2023-07-31; in service 2025-03-27; point of interconnection: 43340 Gulftie 138 kV; Wharton County Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Comanche Creek generating station (L100001045980), Fort Stockton, Pecos County

- ERCOT 26INR0537; Gas; 107 MW; Pecos County; Active; queued 2024-07-01; in service 2027-12-31; point of interconnection: TNCENTRY1_1 [138 kV] ( 38431); Longfellow Power LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0287; Gas; 162.3 MW; Pecos County; Active; queued 2026-02-10; in service 2031-02-28; point of interconnection: 60400 Lynx 138kV; Valentine Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0084; Gas; 1247.04 MW; Pecos County; Active; queued 2026-03-24; in service 2030-06-30; point of interconnection: Tap 345kV Solstice (60404) - Bakersfield (76002) Double circuit line; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0105; Gas; 1300 MW; Pecos County; Active; queued 2026-04-22; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 02; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0113; Gas; 1300 MW; Pecos County; Active; queued 2026-05-08; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 01; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0019; Gas; 1246.95 MW; Pecos County; Active; queued 2026-01-13; in service 2030-06-30; point of interconnection: Tap TNMP White Baker (38435)–Bottlebrush(38441) 345-kV double-circuit; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Copper power station (L100000401900), El Paso, El Paso County

- EPE 35; Gas; 348 MW; El Paso County; withdrawn; queued 2011-01-20; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 36; Gas; 348 MW; El Paso County; withdrawn; queued 2011-02-16; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 39; Gas; 420 MW; El Paso County; operational; queued 2012-03-07; in service 2016-05-01; point of interconnection: Montana Rd and Zaragosa Rd Intersection, El Paso, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE Q25-LG-6-10-0; Gas; 1033.6 MW; El Paso County; withdrawn; queued 2025-06-10; in service 2028-12-01; point of interconnection: Pine 345 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Corpus Christi energy center (L100000402518), Corpus Christi, Nueces County

- ERCOT 27INR0337; Gas; 167.8 MW; Nueces County; Active; queued 2024-08-16; in service 2029-05-31; point of interconnection: 8475 JAVELINA4A 138 KV; HEP Power Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0121; Gas; 183.6 MW; Nueces County; Active; queued 2024-08-16; in service 2029-05-31; point of interconnection: 8475 JAVELINA4A 138kV; HEP Power Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Cottonwood Energy Project (L100000402143), Deweyville, Newton County

No queue entry matched.

### Crusoe-Blue Energy data center power station (L100001080966), Port of Victoria, Victoria County

- ERCOT 29INR0248; Gas; 330 MW; Victoria County; Active; queued 2026-01-26; in service 2031-10-17; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0150; Gas; 780 MW; Victoria County; Active; queued 2026-09-04; in service 2030-05-02; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0009; Gas; 475 MW; Victoria County; Active; queued 2026-10-12; in service 2032-12-18; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Sister 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Dansby power station (L100000401779), Bryan, Brazos County

- ERCOT 28INR0530; Gas; 1022.08 MW; Brazos County; Active; queued 2026-06-12; in service 2028-10-01; point of interconnection: Jack Creek Station 345 kV (#975); Wickson Creek Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Data City Energy Center (L100001048059), Laredo, Webb County

No queue entry matched.

### DeCordova Steam Electric Station (L100000401576), Granbury, Hood County

No queue entry matched.

### Decker Creek power station (L100000401732), Austin, Travis County

No queue entry matched.

### Deer Park energy center (L100000402526), Deer Park, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Denton Energy Center (L100000409251), , Denton County

No queue entry matched.

### Dove Creek Technology Campus power station (L100001083722), San Angelo, Tom Green County

No queue entry matched.

### ELTEX power station (L100001045983), , Austin County

No queue entry matched.

### EMPower Odessa power plant (L100001045987), Odessa, Ector County

No queue entry matched.

### Eastman cogeneration facility (L100000402517), Longview, Harrison County

- SPP GEN-2024-377; Gas; 1694.13 MW; nearest town or county: Harrison; DISIS STAGE; queued 2025-03-01; in service 2030-01-05; point of interconnection: Pirkey 345 kV Substation; AEP (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2024-343; Gas; 510 MW; nearest town or county: Harrison; DISIS STAGE; queued 2025-03-01; in service 2029-12-01; point of interconnection: LeBrock 345 kV Substation; AEP (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive

### Ector County energy center (L100000402021), Goldsmith, Ector County

No queue entry matched.

### ElectriGen Power Plant (L100001084861), ,  County

No queue entry matched.

### Elk Station power plant (L100000401982), Abernathy, Hale County

- SPP GEN-2022-147; CTG; 203 MW; nearest town or county: Hale; IA FULLY EXECUTED/ON SCHEDULE; queued 2023-02-21; in service 2024-02-27; point of interconnection: Tuco 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2015-041; CT; 5 MW; nearest town or county: Hale County; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2015-09-30; in service 2015-07-01; point of interconnection: TUCO 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2013-016; CT; 203 MW; nearest town or county: Hale; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2013-03-29; in service 2016-12-01; point of interconnection: TUCO 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2012-037; CT; 203 MW; nearest town or county: Hale; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2012-09-30; in service 2015-03-01; point of interconnection: TUCO 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2006-018; CT; 168.1 MW; nearest town or county: Hale; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2010-06-01; in service 2007-06-01; point of interconnection: TUCO 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- ERCOT 27INR0181; Gas; 210 MW; Hale County; Active; queued 2024-04-09; in service 2027-02-28; point of interconnection: 141607 AEEC_5; Golden Spread Electric Cooperative, Inc. (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0175; Gas; 990.6 MW; Hale County; Active; queued 2025-08-27; in service 2030-04-16; point of interconnection: 345 kV Blackwater Draw Switch (#23920); Fort Worth Power Core LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Elmax power station (L100001045981), Huffman, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### EmberGreen power plant (L100001026078), , Wharton County

- ERCOT 24INR0605; Gas; 16.1 MW; Wharton County; Synchronized 2025-02-17, commissioning; queued 2023-07-31; in service 2025-03-27; point of interconnection: 43340 Gulftie 138 kV; Wharton County Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0090; Gas; 1036 MW; Wharton County; Active; queued 2024-06-13; in service 2028-01-01; point of interconnection: Tap 138kV 48050 Caney - 44150 Hungerford; EmberGreen Energy Center (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### EmberYork power plant (L100001026079), Austin, Austin County

- ERCOT 28INR0089; Gas; 900 MW; Austin County; Active; queued 2024-08-29; in service 2028-01-01; point of interconnection: TAP 138kV WALLIS 44740 - GERBHRT 44700; EmberYork Energy Center (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Enchanted Rock El Paso Data Center power plant (L100001080805), El Paso, El Paso County

- EPE 35; Gas; 348 MW; El Paso County; withdrawn; queued 2011-01-20; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 36; Gas; 348 MW; El Paso County; withdrawn; queued 2011-02-16; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 39; Gas; 420 MW; El Paso County; operational; queued 2012-03-07; in service 2016-05-01; point of interconnection: Montana Rd and Zaragosa Rd Intersection, El Paso, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE Q25-LG-6-10-0; Gas; 1033.6 MW; El Paso County; withdrawn; queued 2025-06-10; in service 2028-12-01; point of interconnection: Pine 345 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Ennis Power Company power station (L100000401908), Ennis, Ellis County

- ERCOT 28INR0100; Gas; 378 MW; Ellis County; Active; queued 2026-07-06; in service 2030-04-15; point of interconnection: Tap Old Country (2255) – Ironwood (2632) 345 kV; MCV 1 LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0264; Gas; 465.92 MW; Ellis County; Active; queued 2026-07-08; in service 2030-09-28; point of interconnection: Tap 345kV Nimbus (2249) – Big Onion (2466) & Stainback (2217) – Elrod Switch (3159) DCKT; Victory Ellis, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Exelon LaPorte generating station (L100000402044), LaPorte, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### ExxonMobil Baytown power station (L100000402441), Baytown, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### ExxonMobil Beaumont Refinery power station (L100000402494), Beaumont, Jefferson County

- MISO J3708; Gas; 735 MW; Jefferson County; Withdrawn; queued 2024-04-17; in service 2027-04-30; point of interconnection: LEGEND; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- MISO J3587; Gas; 110 MW; Jefferson County; Withdrawn; queued 2024-04-18; in service 2027-07-01; point of interconnection: PORT ACRES BULK; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- ERCOT 30INR0020; Gas; 1298 MW; Jefferson County; Active; queued 2025-09-09; in service 2031-06-01; point of interconnection: 40850 Jordan; Willow Oak Energy LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### FGE Eagle Pines Project (L100001045988), New Summerfield, Cherokee County

No queue entry matched.

### FGE Texas I power station (L100000402404), Westbrook, Mitchell County

- ERCOT 28INR0351; Gas; 334.36 MW; Mitchell County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### FGE Texas II power station (L100000401638), Westbrook, Mitchell County

- ERCOT 28INR0351; Gas; 334.36 MW; Mitchell County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### FO Permian Partners data center power station (L100001080965), , Midland County

- ERCOT 26INR0597; Gas; Midland County; Active; queued 2024-12-19; in service 2028-09-19; point of interconnection: #18664 SHAWPD 138kV; Electric E Power Marketing (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0305; Gas; 109.8 MW; Midland County; Cancelled (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Fannin County Power Plant (L100001080799), Savoy, Fannin County

- ERCOT 29INR0191; Gas; 990.59 MW; Fannin County; Active; queued 2026-06-04; in service 2030-04-26; point of interconnection: 345 KV #1729 Valley South; Black Mountain Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Featherwood Energies Pecos Plant (L100001080949), Pecos, Reeve County

No queue entry matched.

### Fermi America Project Matador power station (L100001048045), Amarillo, Carson County

No queue entry matched.

### Formosa Utility Venture power station (L100000402472), Point Comfort, Calhoun County

No queue entry matched.

### Forney energy center (L100000402062), Forney, Kaufman County

No queue entry matched.

### Freeport Energy power station (L100000402447), Freeport, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Freeport Pretreatment Facility power station (L100000401960), Freeport, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Freeport energy center (L100000401689), Freeport, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Freestone energy center (L100000401560), Fairfield, Freestone County

- ERCOT 27INR0651; Gas; Freestone County; Active; queued 2026-07-06; in service 2027-11-30; point of interconnection: #3344 Tarantula Switching Station; CleanAI, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0652; Gas; Freestone County; Active; queued 2026-07-06; in service 2027-11-30; point of interconnection: Tap on the 345 kV Outlaw Switch (bus #3386) to Limestone Plant Station (bus #46020) Transmission Line; CleanAI, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0150; Gas; 1274 MW; Freestone County; Active; queued 2025-10-21; in service 2029-11-01; point of interconnection: Tap #3391 JEWETT_N5 - #46020 LMEST_POI_5 and Tap #3390 JEWETT_S5 - #46020 LMEST_POI_5; Jewett Energy Center LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0298; Gas; 990.6 MW; Freestone County; Active; queued 2026-02-25; in service 2029-09-20; point of interconnection: Loop Big Brown E to Navarro Ckt 1(PTI#3380-68091) and Big Brown W to Tarantulla Ckt 1 (PTI#3381-3344) at 31.813367° -96.147730°; Black Mountain Energy Storage II (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0419; Gas; 990.6 MW; Freestone County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: Loop Big Brown E to Navarro Ckt 1(PTI#3380-68091) and Big Brown W to Tarantulla Ckt 1 (PTI#3381-3344) at 31.813367° -96.147730°; Black Mountain Energy Storage II (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0420; Gas; 990.6 MW; Freestone County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: Loop Big Brown E to Navarro Ckt 1(PTI#3380-68091) and Big Brown W to Tarantulla Ckt 1 (PTI#3381-3344) at 31.813367° -96.147730°; Black Mountain Energy Storage II (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Friendswood Energy power station (L100000401961), Houston, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### GW Ranch Energy Center (L100001080448), Fort Stockton, Pecos County

- ERCOT 29INR0287; Gas; 162.3 MW; Pecos County; Active; queued 2026-02-10; in service 2031-02-28; point of interconnection: 60400 Lynx 138kV; Valentine Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0084; Gas; 1247.04 MW; Pecos County; Active; queued 2026-03-24; in service 2030-06-30; point of interconnection: Tap 345kV Solstice (60404) - Bakersfield (76002) Double circuit line; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0105; Gas; 1300 MW; Pecos County; Active; queued 2026-04-22; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 02; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0113; Gas; 1300 MW; Pecos County; Active; queued 2026-05-08; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 01; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0019; Gas; 1246.95 MW; Pecos County; Active; queued 2026-01-13; in service 2030-06-30; point of interconnection: Tap TNMP White Baker (38435)–Bottlebrush(38441) 345-kV double-circuit; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Gaines County Power Plant (L100001046465), Seminole, Gaines County

- SPP GEN-2016-177; Gas Turbine; 17 MW; nearest town or county: Gaines; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2017-01-23; point of interconnection: XTO-Cornell 115 kV station; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive

### Galaxy Helios 1 power plant (L100001048155), Afton, Dickens County

No queue entry matched.

### Galveston power station 4 (L100000401659), Texas City, Galveston County

- ERCOT 21INR0012; Gas; 14 MW; Galveston County; Synchronized 2024-07-10, commissioning; queued 2018-06-07; in service 2025-12-31; point of interconnection: 39140 TNTxCityMain 69kV (Will be upgraded to 138kV); Air Products (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Goodnight Data Center power station (L100001083409), , Armstrong County

No queue entry matched.

### Graham power station (L100000402065), Graham, Young County

No queue entry matched.

### Granbury OpCo 1 power station (L100001048175), Granbury, Hood County

No queue entry matched.

### Green Power 2 power station (L100000401687), Texas City, Galveston County

- ERCOT 21INR0012; Gas; 14 MW; Galveston County; Synchronized 2024-07-10, commissioning; queued 2018-06-07; in service 2025-12-31; point of interconnection: 39140 TNTxCityMain 69kV (Will be upgraded to 138kV); Air Products (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Greens Bayou power station (L100000402145), Houston, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0410; Gas; 445 MW; Harris County; Active; queued 2022-08-16; in service 2028-05-01; point of interconnection: Position 1/0 PSSE 40710, Greens Bayou Substation, 138 kV; NRG Greens Bayou 6 LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 20INR0267; Gas; 140 MW; Harris County; Inactive (withdrawn from the queue) (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Gregory power facility (L100000402515), Gregory, San Patricio County

- ERCOT 28INR0496; Gas; 370.08 MW; San Patricio County; Active; queued 2026-03-10; in service 2030-08-29; point of interconnection: <Bus#8956> <WHITEPOINT> <345KV>; RWE Clean Energy Development, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0068; Gas; 469.9 MW; San Patricio County; Active; queued 2024-11-19; in service 2028-12-19; point of interconnection: 8580 Resnick 138kV; Gregory Power Partners LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Guadalupe generating station (L100000401994), Marion, Guadalupe County

- ERCOT 24INR0145; Gas; 450 MW; Guadalupe County; Active; queued 2021-11-15; in service 2030-05-30; point of interconnection: 7044 Marion 345kV; Guadalupe Peaking Energy Center, LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0532; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2028-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0363; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2029-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0143; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2030-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0025; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2031-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0007; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2032-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 23INR0483; Gas; 3.1 MW; Guadalupe County; Synchronized 2023-04-27, commissioning; in service 2026-08-07; point of interconnection: Rio Nogales Substation 5362 RIONOG 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0602; Gas; 3.1 MW; Guadalupe County; Synchronized 2024-04-03, commissioning; in service 2026-10-23; point of interconnection: 5362 RIONOG 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0665; Gas; 3.1 MW; Guadalupe County; Synchronized 2025-04-02, commissioning; in service 2026-10-23; point of interconnection: 5362 RIONOG 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### HO Clarke Generating power station (L100000402460), Houston, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Hal C Weaver power plant (L100000402483), Austin, Travis County

No queue entry matched.

### Hale County Power Plant (L100001048151), Abernathy, Hale County

- SPP GEN-2022-147; CTG; 203 MW; nearest town or county: Hale; IA FULLY EXECUTED/ON SCHEDULE; queued 2023-02-21; in service 2024-02-27; point of interconnection: Tuco 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2015-041; CT; 5 MW; nearest town or county: Hale County; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2015-09-30; in service 2015-07-01; point of interconnection: TUCO 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2013-016; CT; 203 MW; nearest town or county: Hale; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2013-03-29; in service 2016-12-01; point of interconnection: TUCO 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2012-037; CT; 203 MW; nearest town or county: Hale; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2012-09-30; in service 2015-03-01; point of interconnection: TUCO 345kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2006-018; CT; 168.1 MW; nearest town or county: Hale; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2010-06-01; in service 2007-06-01; point of interconnection: TUCO 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- ERCOT 27INR0181; Gas; 210 MW; Hale County; Active; queued 2024-04-09; in service 2027-02-28; point of interconnection: 141607 AEEC_5; Golden Spread Electric Cooperative, Inc. (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0175; Gas; 990.6 MW; Hale County; Active; queued 2025-08-27; in service 2030-04-16; point of interconnection: 345 kV Blackwater Draw Switch (#23920); Fort Worth Power Core LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Hallsville Natural Gas Plant (L100000104209), Hallsville, Harrison County

- SPP GEN-2024-377; Gas; 1694.13 MW; nearest town or county: Harrison; DISIS STAGE; queued 2025-03-01; in service 2030-01-05; point of interconnection: Pirkey 345 kV Substation; AEP (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2024-343; Gas; 510 MW; nearest town or county: Harrison; DISIS STAGE; queued 2025-03-01; in service 2029-12-01; point of interconnection: LeBrock 345 kV Substation; AEP (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive

### Halyard Henderson energy center (L100000402407), Athens, Henderson County

No queue entry matched.

### Halyard Wharton energy center (L100000402408), El Campo, Wharton County

- ERCOT 24INR0605; Gas; 16.1 MW; Wharton County; Synchronized 2025-02-17, commissioning; queued 2023-07-31; in service 2025-03-27; point of interconnection: 43340 Gulftie 138 kV; Wharton County Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Handley power station (L100000401940), Fort Worth, Tarrant County

No queue entry matched.

### Hardin County Peaking Facility (L100000401894), Kountze, Hardin County

No queue entry matched.

### Harrington Station (L100000104199), Amarillo, Potter County

No queue entry matched.

### Harrison County power project (L100000401553), Marshall, Harrison County

- SPP GEN-2024-377; Gas; 1694.13 MW; nearest town or county: Harrison; DISIS STAGE; queued 2025-03-01; in service 2030-01-05; point of interconnection: Pirkey 345 kV Substation; AEP (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2024-343; Gas; 510 MW; nearest town or county: Harrison; DISIS STAGE; queued 2025-03-01; in service 2029-12-01; point of interconnection: LeBrock 345 kV Substation; AEP (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive

### Hays Energy Project (L100000401999), San Marcos, Hays County

- ERCOT 21INR0527; Gas; 18 MW; Hays County; Active; queued 2020-10-07; in service 2028-07-01; point of interconnection: 7043 Hays 345kV; HAYS ENERGY, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 22INR0586; Gas; 18 MW; Hays County; Active; queued 2022-02-21; in service 2028-07-01; point of interconnection: 7043 Haysen 345kV; HAYS ENERGY, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0694; Gas; 18 MW; Hays County; Active; queued 2024-10-18; in service 2028-07-01; point of interconnection: 7043 Hays Energy 345kV; HAYS ENERGY, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0695; Gas; 18 MW; Hays County; Active; queued 2024-10-29; in service 2028-07-01; point of interconnection: 7043 Hays Energy 345kV; HAYS ENERGY, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Hidalgo energy center (L100000401537), Edinburg, Hidalgo County

- ERCOT 28INR0524; Gas; 250 MW; Hidalgo County; Active; queued 2026-06-24; in service 2031-01-30; point of interconnection: TAP 138 KV 8394 LISTON - 8392 BATES; Anawa La Solar LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Homestead power plant (L100001046016), Austin, New Ulm County

- ERCOT 29INR0041; Gas; 260.3 MW; Austin County; Active; queued 2024-07-30; in service 2029-12-15; point of interconnection: 138 kV New Bremen #7271; Homestead Power LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Houston Chemical Complex Battleground power station (L100000402482), Houston, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Imperial power plant (L100001043007), Sugar Land,  County

No queue entry matched.

### Imperial power station (L100001046728), Texas City, Galveston County

- ERCOT 21INR0012; Gas; 14 MW; Galveston County; Synchronized 2024-07-10, commissioning; queued 2018-06-07; in service 2025-12-31; point of interconnection: 39140 TNTxCityMain 69kV (Will be upgraded to 138kV); Air Products (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Ingleside cogeneration power station (L100000401685), Houston, San Patricio County

- ERCOT 28INR0496; Gas; 370.08 MW; San Patricio County; Active; queued 2026-03-10; in service 2030-08-29; point of interconnection: <Bus#8956> <WHITEPOINT> <345KV>; RWE Clean Energy Development, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0068; Gas; 469.9 MW; San Patricio County; Active; queued 2024-11-19; in service 2028-12-19; point of interconnection: 8580 Resnick 138kV; Gregory Power Partners LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### J Robert Massengale power station (L100000402466), Lubock, Lubbock County

- SPP GEN-2011-045; NG/CT; 205 MW; nearest town or county: Lubbock; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2011-09-29; in service 2013-06-01; point of interconnection: Jones 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2010-006; Gas; 205 MW; nearest town or county: Lubbock; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2010-03-24; in service 2012-06-01; point of interconnection: Jones 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- ERCOT 21INR0201; Gas; 21 MW; Lubbock County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 21INR0202; Gas; 58 MW; Lubbock County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### J. K. Spruce Station (L100000104200), San Antonio, Bexar County

- ERCOT 24INR0427; Gas; 11.3 MW; Bexar County; Synchronized 2023-12-04, commissioning; queued 2022-10-24; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0531; Gas; 23.2 MW; Bexar County; Synchronized 2024-11-22, commissioning; queued 2023-10-13; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Jack County Generation 3 power station (L100001043024), Jacksboro, Jack County

- ERCOT 28INR0509; Gas; 1272.8 MW; Jack County; Active; queued 2026-05-26; in service 2031-09-14; point of interconnection: Tap Double circuit line between Jacksbro_5 (1429) to Willowck_5 (1421) and Jacksbro_5 (1429) to Hendrch_5 (1443); BKV Power Ventures Jack, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0110; Gas; 1272.8 MW; Jack County; Active; queued 2026-07-08; in service 2030-09-14; point of interconnection: Tap Double circuit line between Jacksbro_5 (1429) to Willowck_5 (1421) and Jacksbro_5 (1429) to Hendrch_5 (1443); BKV Power Ventures Jack, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Jack County Power Plant (L100001046495), Bridgeport, Jack County

- ERCOT 28INR0509; Gas; 1272.8 MW; Jack County; Active; queued 2026-05-26; in service 2031-09-14; point of interconnection: Tap Double circuit line between Jacksbro_5 (1429) to Willowck_5 (1421) and Jacksbro_5 (1429) to Hendrch_5 (1443); BKV Power Ventures Jack, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0110; Gas; 1272.8 MW; Jack County; Active; queued 2026-07-08; in service 2030-09-14; point of interconnection: Tap Double circuit line between Jacksbro_5 (1429) to Willowck_5 (1421) and Jacksbro_5 (1429) to Hendrch_5 (1443); BKV Power Ventures Jack, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Jack County power station (L100000401748), Bridgeport, Wise County

No queue entry matched.

### Jack Fusco energy center (L100000401758), Thompsons, Fort Bend County

No queue entry matched.

### Javelina Power Plant (L100001043028), Corpus Christi, Nueces County

- ERCOT 27INR0337; Gas; 167.8 MW; Nueces County; Active; queued 2024-08-16; in service 2029-05-31; point of interconnection: 8475 JAVELINA4A 138 KV; HEP Power Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0121; Gas; 183.6 MW; Nueces County; Active; queued 2024-08-16; in service 2029-05-31; point of interconnection: 8475 JAVELINA4A 138kV; HEP Power Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Johnson County power station (L100000401749), Cleburne, Johnson County

No queue entry matched.

### Jones power station (L100000402298), Lubbock, Lubbock County

- SPP GEN-2011-045; NG/CT; 205 MW; nearest town or county: Lubbock; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2011-09-29; in service 2013-06-01; point of interconnection: Jones 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2010-006; Gas; 205 MW; nearest town or county: Lubbock; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2010-03-24; in service 2012-06-01; point of interconnection: Jones 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- ERCOT 21INR0201; Gas; 21 MW; Lubbock County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 21INR0202; Gas; 58 MW; Lubbock County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Kerrville power plant (L100001026080), Altair, Colorado County

- ERCOT 27INR0321; Gas; 121.8 MW; Colorado County; Active; queued 2024-07-22; in service 2027-06-01; point of interconnection: 57640 Rock Island 138 kV; Kerrville Public Utility Board Public Facility Corporation (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Kilby power plant (L100001080704), Pecos, Reeves County

- ERCOT 26INR0685; Gas; 400 MW; Reeves County; Active; queued 2025-07-22; in service 2027-05-01; point of interconnection: 38095 TNJACKRBT1 138kV; August Partners LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0297; Gas; 224.5 MW; Reeves County; Active; queued 2024-07-01; in service 2027-06-11; point of interconnection: Tap 138 KV 38045 IH20-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0572; Gas; 371 MW; Reeves County; Active; queued 2025-10-21; in service 2027-11-04; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0628; Gas; 39.78 MW; Reeves County; Active; queued 2026-11-04; in service 2027-07-01; point of interconnection: DIAMOND4A (60727); Diamond Power Generation Project (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0219; Gas; 113.8 MW; Reeves County; Active; queued 2024-12-19; in service 2028-03-15; point of interconnection: 11200 Longpast_T8 138kv; BPX Production Company (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0413; Gas; 224.5 MW; Reeves County; Active; queued 2025-07-29; in service 2027-09-29; point of interconnection: Tap 138 KV 38055 Saltdraw-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0459; Gas; 950 MW; Reeves County; Active; queued 2025-11-18; in service 2028-04-20; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0199; Gas; 1056 MW; Reeves County; Active; queued 2026-02-25; in service 2029-07-19; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0354; Gas; 1174.4 MW; Reeves County; Active; queued 2026-09-04; in service 2031-02-28; point of interconnection: TNMP Cowpen 345kV Substation POIB 38044 (4 mile transmission line will connect POI at customer substation to POIB in the Cowpen substation); NRG Wolf Bone Energy Center LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0645; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: Station Name: COYOTSPR Load Name: COYOTE_1 Bus#: 38113 Voltage: 138 kV DAC: COYOTSPR_LD8 COYOTSPR/COYOTE_1/38113/COYOTSPR_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0646; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: SADLBACK/SADLBK_1/38058/SADLBACK_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Knox Lee power station (L100000402294), Longview, Gregg County

No queue entry matched.

### Kodiak AGR1 power plant (L100001046496), Pecos, Reeves County

- ERCOT 26INR0396; Oil; 132 MW; Reeves County; Active; queued 2024-02-27; in service 2029-06-08; point of interconnection: 38113 TNCOYOTSPG1; Hunt Energy Network, LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0685; Gas; 400 MW; Reeves County; Active; queued 2025-07-22; in service 2027-05-01; point of interconnection: 38095 TNJACKRBT1 138kV; August Partners LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0297; Gas; 224.5 MW; Reeves County; Active; queued 2024-07-01; in service 2027-06-11; point of interconnection: Tap 138 KV 38045 IH20-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0572; Gas; 371 MW; Reeves County; Active; queued 2025-10-21; in service 2027-11-04; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0628; Gas; 39.78 MW; Reeves County; Active; queued 2026-11-04; in service 2027-07-01; point of interconnection: DIAMOND4A (60727); Diamond Power Generation Project (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0219; Gas; 113.8 MW; Reeves County; Active; queued 2024-12-19; in service 2028-03-15; point of interconnection: 11200 Longpast_T8 138kv; BPX Production Company (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0413; Gas; 224.5 MW; Reeves County; Active; queued 2025-07-29; in service 2027-09-29; point of interconnection: Tap 138 KV 38055 Saltdraw-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0459; Gas; 950 MW; Reeves County; Active; queued 2025-11-18; in service 2028-04-20; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0199; Gas; 1056 MW; Reeves County; Active; queued 2026-02-25; in service 2029-07-19; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0354; Gas; 1174.4 MW; Reeves County; Active; queued 2026-09-04; in service 2031-02-28; point of interconnection: TNMP Cowpen 345kV Substation POIB 38044 (4 mile transmission line will connect POI at customer substation to POIB in the Cowpen substation); NRG Wolf Bone Energy Center LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0645; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: Station Name: COYOTSPR Load Name: COYOTE_1 Bus#: 38113 Voltage: 138 kV DAC: COYOTSPR_LD8 COYOTSPR/COYOTE_1/38113/COYOTSPR_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0646; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: SADLBACK/SADLBK_1/38058/SADLBACK_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### LPI Palmer Generating Station (L100001084758), Palmer, Ellis County

- ERCOT 28INR0100; Gas; 378 MW; Ellis County; Active; queued 2026-07-06; in service 2030-04-15; point of interconnection: Tap Old Country (2255) – Ironwood (2632) 345 kV; MCV 1 LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0264; Gas; 465.92 MW; Ellis County; Active; queued 2026-07-08; in service 2030-09-28; point of interconnection: Tap 345kV Nimbus (2249) – Big Onion (2466) & Stainback (2217) – Elrod Switch (3159) DCKT; Victory Ellis, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Lake Hubbard power station (L100000402066), Sunnyvale, Dallas County

No queue entry matched.

### Lamar power project (L100000402063), Paris, Lamar County

- ERCOT 23INR0486; Gas; 66 MW; Lamar County; Active; queued 2022-06-02; in service 2027-12-18; point of interconnection: 1692 Paris Switch Station 345kV; La Frontera Holdings, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Laredo power station (L100000402153), Laredo, Webb County

No queue entry matched.

### Legend power station (L100001023653), Port Arthur, Jefferson County

- MISO J3708; Gas; 735 MW; Jefferson County; Withdrawn; queued 2024-04-17; in service 2027-04-30; point of interconnection: LEGEND; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- MISO J3587; Gas; 110 MW; Jefferson County; Withdrawn; queued 2024-04-18; in service 2027-07-01; point of interconnection: PORT ACRES BULK; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- ERCOT 30INR0020; Gas; 1298 MW; Jefferson County; Active; queued 2025-09-09; in service 2031-06-01; point of interconnection: 40850 Jordan; Willow Oak Energy LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Leon Creek power station (L100000401805), San Antonio, Bexar County

- ERCOT 24INR0427; Gas; 11.3 MW; Bexar County; Synchronized 2023-12-04, commissioning; queued 2022-10-24; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0531; Gas; 23.2 MW; Bexar County; Synchronized 2024-11-22, commissioning; queued 2023-10-13; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Lewis Creek power station (L100000401926), Willis, Montgomery County

No queue entry matched.

### Limitless Energy Hub Power Station (L100001084656), Vernon, Wilbarger County

- ERCOT 22INR0497; Gas; 680 MW; Wilbarger County; Active; queued 2021-03-16; in service 2029-10-31; point of interconnection: 6101 Riley 345 kV; Oklaunion Power Station, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0581; Gas; 1238.25 MW; Wilbarger County; Active; queued 2025-11-05; in service 2028-12-01; point of interconnection: Tap 345kV 6101 RILEY7A - 60505 EDITHCLA7B.; Limitless Energy Hub I LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0582; Gas; 1238.25 MW; Wilbarger County; Active; queued 2025-11-05; in service 2028-12-01; point of interconnection: Tap 345kV 6101 RILEY7A - 60505 EDITHCLA7B.; Limitless Energy Hub II LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0006; Gas; 1025.55 MW; Wilbarger County; Active; queued 2026-08-11; in service 2032-02-27; point of interconnection: Tap 345kV 6101 RILEY7A - 60505 EDITHCLA7B; H&C WILBARGER POWER I (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0008; Gas; 1025.55 MW; Wilbarger County; Active; queued 2026-08-11; in service 2032-02-27; point of interconnection: Tap 345kV 6101 RILEY7A - 60505 EDITHCLA7B; H&C WILBARGER POWER I (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Lone Star Data Center Power Plant (L100001084864), , Glassrock County

- ERCOT 27INR0324; Gas; 166 MW; Morris County; Active; queued 2024-09-04; in service 2028-05-11; point of interconnection: 1795 Monticello SES 138kV; LONE STAR INDUSTRIAL PARK, LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Lone Star Power Station - San Jacinto (L100001048153), Cleveland, San Jacinto County

No queue entry matched.

### Longhorn Data Center power station (L100001047091), Abilene, Taylor County

No queue entry matched.

### Longleaf Generation Station (L100001043022), , Angelina County

- ERCOT 26INR0294; Gas; 600 MW; Angelina County; Active; queued 2023-10-13; in service 2029-03-31; point of interconnection: Redland Substation (# 3321); WattBridge Texas Holdings, LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0114; Gas; 600 MW; Angelina County; Active; queued 2026-05-11; in service 2030-07-01; point of interconnection: 3321 Redland 345 kV; WattBridge Texas Holdings, LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Lost Pines 1 power project (L100000401573), Bastrop, Bastrop County

- ERCOT 26INR0261; Gas; 1104 MW; Bastrop County; Active; queued 2024-02-02; in service 2027-12-07; point of interconnection: 7048 L_GARFIE5_1Y 345kV; MPH Bastrop Peakers, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0560; Gas; 506.38 MW; Bastrop County; Active; queued 2025-05-27; in service 2029-09-28; point of interconnection: Tap 345kV 7042 ZORN - 7040 AUSTROP; Fort Worth Power Core LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0166; Gas; 113.02 MW; Bastrop County; Active; queued 2025-07-07; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0052; Gas; 880 MW; Bastrop County; Active; queued 2025-06-19; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0010; Gas; 113.02 MW; Bastrop County; Active; queued 2025-07-07; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### MMEX Pecos Power Plant (L100001047819), Fort Stockton, Pecos County

- ERCOT 29INR0287; Gas; 162.3 MW; Pecos County; Active; queued 2026-02-10; in service 2031-02-28; point of interconnection: 60400 Lynx 138kV; Valentine Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0084; Gas; 1247.04 MW; Pecos County; Active; queued 2026-03-24; in service 2030-06-30; point of interconnection: Tap 345kV Solstice (60404) - Bakersfield (76002) Double circuit line; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0105; Gas; 1300 MW; Pecos County; Active; queued 2026-04-22; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 02; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0113; Gas; 1300 MW; Pecos County; Active; queued 2026-05-08; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 01; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0019; Gas; 1246.95 MW; Pecos County; Active; queued 2026-01-13; in service 2030-06-30; point of interconnection: Tap TNMP White Baker (38435)–Bottlebrush(38441) 345-kV double-circuit; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Magic Valley generating station (L100000401763), Edinburg, Hidalgo County

- ERCOT 28INR0524; Gas; 250 MW; Hidalgo County; Active; queued 2026-06-24; in service 2031-01-30; point of interconnection: TAP 138 KV 8394 LISTON - 8392 BATES; Anawa La Solar LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Mark One power station (L100000408052), Angleton, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Maypearl Generation Plant (L100001047870), Auburn, Hill County

- ERCOT 33INR0005; Gas; 1400 MW; Hill County; Active; queued 2026-06-12; in service 2032-07-01; point of interconnection: BULLOCK 345 KV STATION (Bus# 68096); Bullock Data Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 33INR0006; Gas; 1400 MW; Hill County; Active; queued 2026-06-12; in service 2032-07-01; point of interconnection: LIBERTY 345 KV STATION (Bus# 68092); Liberty Data Center I, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Meitner Energy Center (L100001083724), Pampa, Gray County

No queue entry matched.

### Midlothian Energy Support Facility (L100001084691), Midlothian, Ellis County

- ERCOT 28INR0100; Gas; 378 MW; Ellis County; Active; queued 2026-07-06; in service 2030-04-15; point of interconnection: Tap Old Country (2255) – Ironwood (2632) 345 kV; MCV 1 LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0264; Gas; 465.92 MW; Ellis County; Active; queued 2026-07-08; in service 2030-09-28; point of interconnection: Tap 345kV Nimbus (2249) – Big Onion (2466) & Stainback (2217) – Elrod Switch (3159) DCKT; Victory Ellis, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Midlothian energy facility (L100000402088), Midlothian, Ellis County

- ERCOT 21INR0534; Gas; 18 MW; Ellis County; Active; queued 2021-01-25; in service 2028-06-03; point of interconnection: 1939 Midlothian ELP 345kV; MIDLOTHIAN ENERGY, LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 22INR0523; Gas; 18 MW; Ellis County; Active; queued 2021-04-26; in service 2028-06-03; point of interconnection: 1940 Midlothian ANP 345kV; MIDLOTHIAN ENERGY, LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 22INR0543; Gas; 18 MW; Ellis County; Active; queued 2021-05-24; in service 2028-06-03; point of interconnection: 1940 Midlothian ELP 345kV; MIDLOTHIAN ENERGY, LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0100; Gas; 378 MW; Ellis County; Active; queued 2026-07-06; in service 2030-04-15; point of interconnection: Tap Old Country (2255) – Ironwood (2632) 345 kV; MCV 1 LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0264; Gas; 465.92 MW; Ellis County; Active; queued 2026-07-08; in service 2030-09-28; point of interconnection: Tap 345kV Nimbus (2249) – Big Onion (2466) & Stainback (2217) – Elrod Switch (3159) DCKT; Victory Ellis, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Misae Dunamis power station (L100001083708), Stockdale, Wilson County

- ERCOT 28INR0494; Gas; 402.88 MW; Wilson County; Active; queued 2026-03-10; in service 2028-06-30; point of interconnection: Tap 345 kV 5133 ELMCREEK - 5901 MIGUEL5 CKT 1 Tap 345 kV 5133 ELMCREEK - 5901 MIGUEL5 CKT 2; Misae Gas Power (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Misae Wilson Power Plant (L100001081821), Stockdale, Wilson County

- ERCOT 28INR0494; Gas; 402.88 MW; Wilson County; Active; queued 2026-03-10; in service 2028-06-30; point of interconnection: Tap 345 kV 5133 ELMCREEK - 5901 MIGUEL5 CKT 1 Tap 345 kV 5133 ELMCREEK - 5901 MIGUEL5 CKT 2; Misae Gas Power (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Montana power station (L100000401901), El Paso, El Paso County

- EPE 35; Gas; 348 MW; El Paso County; withdrawn; queued 2011-01-20; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 36; Gas; 348 MW; El Paso County; withdrawn; queued 2011-02-16; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 39; Gas; 420 MW; El Paso County; operational; queued 2012-03-07; in service 2016-05-01; point of interconnection: Montana Rd and Zaragosa Rd Intersection, El Paso, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE Q25-LG-6-10-0; Gas; 1033.6 MW; El Paso County; withdrawn; queued 2025-06-10; in service 2028-12-01; point of interconnection: Pine 345 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Montgomery County power station (L100000402419), Willis, Montgomery County

No queue entry matched.

### Moon Hammer power plant (L100001084657), Wheeler, Wheeler County

- ERCOT 30INR0077; Gas; 1300 MW; Wheeler County; Active; queued 2026-01-13; in service 2030-11-30; point of interconnection: tap 345 kV Gray (79000) to Tesla (60501); Moon Hammer LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Morgan Creek power station (L100000402067), Colorado City, Mitchell County

- ERCOT 28INR0351; Gas; 334.36 MW; Mitchell County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Motiva Enterprises Port Arthur Refinery power station (L100000402497), Port Arthur, Jefferson County

- MISO J3708; Gas; 735 MW; Jefferson County; Withdrawn; queued 2024-04-17; in service 2027-04-30; point of interconnection: LEGEND; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- MISO J3587; Gas; 110 MW; Jefferson County; Withdrawn; queued 2024-04-18; in service 2027-07-01; point of interconnection: PORT ACRES BULK; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- ERCOT 30INR0020; Gas; 1298 MW; Jefferson County; Active; queued 2025-09-09; in service 2031-06-01; point of interconnection: 40850 Jordan; Willow Oak Energy LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Mountain Creek power station (L100000402103), Dallas, Dallas County

No queue entry matched.

### Mustang Station (TX) (L100000401983), Denver City, Yoakum County

- SPP GEN-2012-036; CT; 7 MW; nearest town or county: Yoakum; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2012-09-30; in service 2013-06-01; point of interconnection: Mustang 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2012-035; CT; 7 MW; nearest town or county: Yoakum; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2012-09-30; in service 2013-06-01; point of interconnection: Mustang 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2012-034; CT; 7 MW; nearest town or county: Yoakum; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2012-09-30; in service 2013-06-01; point of interconnection: Mustang 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive

### Mustang Station Unit 4 (L100000409265), Denver City, Yoakum County

- SPP GEN-2012-036; CT; 7 MW; nearest town or county: Yoakum; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2012-09-30; in service 2013-06-01; point of interconnection: Mustang 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2012-035; CT; 7 MW; nearest town or county: Yoakum; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2012-09-30; in service 2013-06-01; point of interconnection: Mustang 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2012-034; CT; 7 MW; nearest town or county: Yoakum; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2012-09-30; in service 2013-06-01; point of interconnection: Mustang 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive

### NET Power La Porte power station (L100000408884), La Porte, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### NRG Jewett Energy Center (L100001047728), Jewett, Freestone County

- ERCOT 27INR0651; Gas; Freestone County; Active; queued 2026-07-06; in service 2027-11-30; point of interconnection: #3344 Tarantula Switching Station; CleanAI, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0652; Gas; Freestone County; Active; queued 2026-07-06; in service 2027-11-30; point of interconnection: Tap on the 345 kV Outlaw Switch (bus #3386) to Limestone Plant Station (bus #46020) Transmission Line; CleanAI, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0150; Gas; 1274 MW; Freestone County; Active; queued 2025-10-21; in service 2029-11-01; point of interconnection: Tap #3391 JEWETT_N5 - #46020 LMEST_POI_5 and Tap #3390 JEWETT_S5 - #46020 LMEST_POI_5; Jewett Energy Center LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### NRG THW GT Electric Generating Station (L100000409270), Houston, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### NRG Tolar Power Center (L100001048065), Tolar, Hood County

No queue entry matched.

### NRG Wolf Bone Energy Center (L100001080706), Pecos, Reeves County

- ERCOT 26INR0685; Gas; 400 MW; Reeves County; Active; queued 2025-07-22; in service 2027-05-01; point of interconnection: 38095 TNJACKRBT1 138kV; August Partners LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0297; Gas; 224.5 MW; Reeves County; Active; queued 2024-07-01; in service 2027-06-11; point of interconnection: Tap 138 KV 38045 IH20-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0572; Gas; 371 MW; Reeves County; Active; queued 2025-10-21; in service 2027-11-04; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0628; Gas; 39.78 MW; Reeves County; Active; queued 2026-11-04; in service 2027-07-01; point of interconnection: DIAMOND4A (60727); Diamond Power Generation Project (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0219; Gas; 113.8 MW; Reeves County; Active; queued 2024-12-19; in service 2028-03-15; point of interconnection: 11200 Longpast_T8 138kv; BPX Production Company (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0413; Gas; 224.5 MW; Reeves County; Active; queued 2025-07-29; in service 2027-09-29; point of interconnection: Tap 138 KV 38055 Saltdraw-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0459; Gas; 950 MW; Reeves County; Active; queued 2025-11-18; in service 2028-04-20; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0199; Gas; 1056 MW; Reeves County; Active; queued 2026-02-25; in service 2029-07-19; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0354; Gas; 1174.4 MW; Reeves County; Active; queued 2026-09-04; in service 2031-02-28; point of interconnection: TNMP Cowpen 345kV Substation POIB 38044 (4 mile transmission line will connect POI at customer substation to POIB in the Cowpen substation); NRG Wolf Bone Energy Center LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0645; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: Station Name: COYOTSPR Load Name: COYOTE_1 Bus#: 38113 Voltage: 138 kV DAC: COYOTSPR_LD8 COYOTSPR/COYOTE_1/38113/COYOTSPR_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0646; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: SADLBACK/SADLBK_1/38058/SADLBACK_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Naples (Texas) power station (L100001023660), Naples, Morris County

- SPP GEN-2023-204; CTG; 914.6 MW; nearest town or county: Morris; IA FULLY EXECUTED/ON SCHEDULE; queued 2023-10-02; in service 2028-04-01; point of interconnection: Welsh-Lydia 345kV Line; AEP (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive

### New Gulf Energy Center (L100001047952), Boling, Wharton County

- ERCOT 24INR0605; Gas; 16.1 MW; Wharton County; Synchronized 2025-02-17, commissioning; queued 2023-07-31; in service 2025-03-27; point of interconnection: 43340 Gulftie 138 kV; Wharton County Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Newgulf cogeneration power station (L100000402068), NewGulf, Wharton County

- ERCOT 24INR0605; Gas; 16.1 MW; Wharton County; Synchronized 2025-02-17, commissioning; queued 2023-07-31; in service 2025-03-27; point of interconnection: 43340 Gulftie 138 kV; Wharton County Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Newman power station (L100000401902), El Paso, El Paso County

- EPE 35; Gas; 348 MW; El Paso County; withdrawn; queued 2011-01-20; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 36; Gas; 348 MW; El Paso County; withdrawn; queued 2011-02-16; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 39; Gas; 420 MW; El Paso County; operational; queued 2012-03-07; in service 2016-05-01; point of interconnection: Montana Rd and Zaragosa Rd Intersection, El Paso, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE Q25-LG-6-10-0; Gas; 1033.6 MW; El Paso County; withdrawn; queued 2025-06-10; in service 2028-12-01; point of interconnection: Pine 345 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Nextera-Comstock power station (L100001080951), Bethel, Andersoncounty County

No queue entry matched.

### Nexus Hubbard power plant (L100001048014), Hubbard, Hill County

- ERCOT 33INR0005; Gas; 1400 MW; Hill County; Active; queued 2026-06-12; in service 2032-07-01; point of interconnection: BULLOCK 345 KV STATION (Bus# 68096); Bullock Data Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 33INR0006; Gas; 1400 MW; Hill County; Active; queued 2026-06-12; in service 2032-07-01; point of interconnection: LIBERTY 345 KV STATION (Bus# 68092); Liberty Data Center I, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Nichols power station (L100000402300), Amarillo, Potter County

No queue entry matched.

### North Royal Energy Center (L100001080798), Deport, Lamar County

- ERCOT 23INR0486; Gas; 66 MW; Lamar County; Active; queued 2022-06-02; in service 2027-12-18; point of interconnection: 1692 Paris Switch Station 345kV; La Frontera Holdings, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0087; Gas; 479 MW; Lamar County; Active; queued 2024-06-13; in service 2030-08-01; point of interconnection: Tap 345kV 1695 MOSES_5 - 11699 WOODARD_5; Invenergy Energy Transition Development LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Northstar Station (L100001048428), Agua Dulce, El Paso County

- EPE 35; Gas; 348 MW; El Paso County; withdrawn; queued 2011-01-20; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 36; Gas; 348 MW; El Paso County; withdrawn; queued 2011-02-16; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 39; Gas; 420 MW; El Paso County; operational; queued 2012-03-07; in service 2016-05-01; point of interconnection: Montana Rd and Zaragosa Rd Intersection, El Paso, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE Q25-LG-6-10-0; Gas; 1033.6 MW; El Paso County; withdrawn; queued 2025-06-10; in service 2028-12-01; point of interconnection: Pine 345 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Nueces Bay power station (L100000402154), Corpus Christi, Nueces County

- ERCOT 27INR0337; Gas; 167.8 MW; Nueces County; Active; queued 2024-08-16; in service 2029-05-31; point of interconnection: 8475 JAVELINA4A 138 KV; HEP Power Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0121; Gas; 183.6 MW; Nueces County; Active; queued 2024-08-16; in service 2029-05-31; point of interconnection: 8475 JAVELINA4A 138kV; HEP Power Generation, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### O W Sommers power station (L100000401806), San Antonio, Bexar County

- ERCOT 24INR0427; Gas; 11.3 MW; Bexar County; Synchronized 2023-12-04, commissioning; queued 2022-10-24; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0531; Gas; 23.2 MW; Bexar County; Synchronized 2024-11-22, commissioning; queued 2023-10-13; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### ONE Nuclear power station 2 (L100001082618), ,  County

No queue entry matched.

### Odessa-Ector power plant (L100000402064), Odessa, Ector County

No queue entry matched.

### Oklaunion power station (L100000104207), Vernon, Wilbarger County

- ERCOT 22INR0497; Gas; 680 MW; Wilbarger County; Active; queued 2021-03-16; in service 2029-10-31; point of interconnection: 6101 Riley 345 kV; Oklaunion Power Station, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0006; Gas; 1025.55 MW; Wilbarger County; Active; queued 2026-08-11; in service 2032-02-27; point of interconnection: Tap 345kV 6101 RILEY7A - 60505 EDITHCLA7B; H&C WILBARGER POWER I (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0008; Gas; 1025.55 MW; Wilbarger County; Active; queued 2026-08-11; in service 2032-02-27; point of interconnection: Tap 345kV 6101 RILEY7A - 60505 EDITHCLA7B; H&C WILBARGER POWER I (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Optim Energy Altura cogeneration power station (L100000402496), Channelview, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Orange County Advanced power station (L100000407866), Bridge City, Orange County

- MISO J1834; Gas; 66.7 MW; Orange County; Done; queued 2021-12-16; in service 2025-04-25; point of interconnection: Sabine 138/230 kV Substation; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

### Oyster Creek Unit VIII power station (L100000401670), Freeport, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Pacifico Spunky power station (L100001048197), Cleburne, Hood County

No queue entry matched.

### Palestine Power peaking facility (L100000402422), Palestine, Anderson County

- ERCOT 31INR0021; Gas; 1263 MW; Anderson County; Active; queued 2026-06-04; in service 2032-07-01; point of interconnection: #3308 Pin Oak 345KV; Anderson Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0022; Gas; 1263 MW; Anderson County; Active; queued 2026-06-04; in service 2032-07-01; point of interconnection: #3308 Pin Oak 345KV; Anderson Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0003; Gas; 1263 MW; Anderson County; Active; queued 2025-11-18; in service 2031-07-01; point of interconnection: #3308 Pin Oak 345KV; Anderson Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Pampa Data Center power station (L100001048049), Pampa, Gray County

No queue entry matched.

### Panda Temple power station (L100000401598), Temple, Bell County

- ERCOT 28INR0508; Gas; 1139.69 MW; Bell County; Active; queued 2026-07-06; in service 2029-10-19; point of interconnection: Tap #3414 Temple Switch - #3780 Tower Switch 345kV DCKT Line; Kalnin Ventures, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0206; Gas; 636.9 MW; Bell County; Active; queued 2025-11-05; in service 2030-06-14; point of interconnection: Tap #3414 Temple Switch - #3780 Tower Switch 345kV DCKT Line; BKV-BPP Power (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Paris energy center (L100000402195), Paris, Lamar County

- ERCOT 23INR0486; Gas; 66 MW; Lamar County; Active; queued 2022-06-02; in service 2027-12-18; point of interconnection: 1692 Paris Switch Station 345kV; La Frontera Holdings, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Parish Generating Station (L100000104208), Thompsons, Fort Bend County

No queue entry matched.

### Parker power plant (L100001048154), Weatherford, Parker County

No queue entry matched.

### Pasadena cogenerationeration power station (L100000401678), Pasadena, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Pearsall power station (L100000409264), , Frio County

No queue entry matched.

### Pecos Power Plant (L100001047872), Pecos, Reeves County

- ERCOT 26INR0685; Gas; 400 MW; Reeves County; Active; queued 2025-07-22; in service 2027-05-01; point of interconnection: 38095 TNJACKRBT1 138kV; August Partners LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0297; Gas; 224.5 MW; Reeves County; Active; queued 2024-07-01; in service 2027-06-11; point of interconnection: Tap 138 KV 38045 IH20-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0572; Gas; 371 MW; Reeves County; Active; queued 2025-10-21; in service 2027-11-04; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0628; Gas; 39.78 MW; Reeves County; Active; queued 2026-11-04; in service 2027-07-01; point of interconnection: DIAMOND4A (60727); Diamond Power Generation Project (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0219; Gas; 113.8 MW; Reeves County; Active; queued 2024-12-19; in service 2028-03-15; point of interconnection: 11200 Longpast_T8 138kv; BPX Production Company (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0413; Gas; 224.5 MW; Reeves County; Active; queued 2025-07-29; in service 2027-09-29; point of interconnection: Tap 138 KV 38055 Saltdraw-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0459; Gas; 950 MW; Reeves County; Active; queued 2025-11-18; in service 2028-04-20; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0199; Gas; 1056 MW; Reeves County; Active; queued 2026-02-25; in service 2029-07-19; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0354; Gas; 1174.4 MW; Reeves County; Active; queued 2026-09-04; in service 2031-02-28; point of interconnection: TNMP Cowpen 345kV Substation POIB 38044 (4 mile transmission line will connect POI at customer substation to POIB in the Cowpen substation); NRG Wolf Bone Energy Center LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0645; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: Station Name: COYOTSPR Load Name: COYOTE_1 Bus#: 38113 Voltage: 138 kV DAC: COYOTSPR_LD8 COYOTSPR/COYOTE_1/38113/COYOTSPR_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0646; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: SADLBACK/SADLBK_1/38058/SADLBACK_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Pecos power plant (L100001047756), Pecos, Reeves County

- ERCOT 26INR0685; Gas; 400 MW; Reeves County; Active; queued 2025-07-22; in service 2027-05-01; point of interconnection: 38095 TNJACKRBT1 138kV; August Partners LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0297; Gas; 224.5 MW; Reeves County; Active; queued 2024-07-01; in service 2027-06-11; point of interconnection: Tap 138 KV 38045 IH20-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0572; Gas; 371 MW; Reeves County; Active; queued 2025-10-21; in service 2027-11-04; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0628; Gas; 39.78 MW; Reeves County; Active; queued 2026-11-04; in service 2027-07-01; point of interconnection: DIAMOND4A (60727); Diamond Power Generation Project (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0219; Gas; 113.8 MW; Reeves County; Active; queued 2024-12-19; in service 2028-03-15; point of interconnection: 11200 Longpast_T8 138kv; BPX Production Company (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0413; Gas; 224.5 MW; Reeves County; Active; queued 2025-07-29; in service 2027-09-29; point of interconnection: Tap 138 KV 38055 Saltdraw-38043 COWPEN; Pecos Power Plant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0459; Gas; 950 MW; Reeves County; Active; queued 2025-11-18; in service 2028-04-20; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0199; Gas; 1056 MW; Reeves County; Active; queued 2026-02-25; in service 2029-07-19; point of interconnection: #60404 Solstice Substation 345 kV; Energy Forge One LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0354; Gas; 1174.4 MW; Reeves County; Active; queued 2026-09-04; in service 2031-02-28; point of interconnection: TNMP Cowpen 345kV Substation POIB 38044 (4 mile transmission line will connect POI at customer substation to POIB in the Cowpen substation); NRG Wolf Bone Energy Center LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0645; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: Station Name: COYOTSPR Load Name: COYOTE_1 Bus#: 38113 Voltage: 138 kV DAC: COYOTSPR_LD8 COYOTSPR/COYOTE_1/38113/COYOTSPR_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0646; Oil; 9.95 MW; Reeves County; Active; in service 2026-06-23; point of interconnection: SADLBACK/SADLBK_1/38058/SADLBACK_LD8; HEN INFRASTRUCTURE, LLC 1 (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Pembrook Gas Plant Mobile Power Station (L100001048093), , Upton County

No queue entry matched.

### Penguin power plant (L100001083539), Kermit, Winkler County

- ERCOT 25INR0711; Gas; 9.9 MW; Winkler County; Active; in service 2027-03-05; point of interconnection: Station Name: COYANOSA Load Name: COYAN_2 TNMP Transformer Name: Xfmr T-2 (25kV) Bus#: 38380 Transmission Voltage: 138kV Node: 0033; RPC Merchant, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Permian Power power station (L100001043027), Mohanas, Ward County

- ERCOT 25INR0008; Gas; 1350 MW; Ward County; Active; queued 2020-08-04; in service 2028-12-01; point of interconnection: tap 345kV Riverton Switch - Sand Lake Switch; CPV Basin Ranch, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0724; Gas; 18.2 MW; Ward County; Active; queued 2025-09-22; in service 2030-04-16; point of interconnection: Tap #1107 Monahans Tap 2 to #11117 Pecos Trail 138kV; Liberty Power Innovations LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0105; Gas; 440 MW; Ward County; Active; queued 2024-07-22; in service 2028-05-01; point of interconnection: Tap 345kV 11010 Wolf Switch - 11188 Quarry Field Switch Ckt 2; Permian Power I LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0109; Gas; 440 MW; Ward County; Active; queued 2024-07-22; in service 2028-06-30; point of interconnection: Tap 345kV 11010 Wolf Switch - 11188 Quarry Field Switch Ckt 2; Permian Power I LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Perseus Peaking Power Generation Facility (L100001046729), Robstown, Neuces County

No queue entry matched.

### Pinecrest energy center (L100000402424), Lufkin, Angelina County

No queue entry matched.

### Plant X power station (L100000402301), Earth, Lamb County

No queue entry matched.

### Poolside Generating Station (L100001083413), Fort Stockton, Pecos County

- ERCOT 29INR0287; Gas; 162.3 MW; Pecos County; Active; queued 2026-02-10; in service 2031-02-28; point of interconnection: 60400 Lynx 138kV; Valentine Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0084; Gas; 1247.04 MW; Pecos County; Active; queued 2026-03-24; in service 2030-06-30; point of interconnection: Tap 345kV Solstice (60404) - Bakersfield (76002) Double circuit line; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0105; Gas; 1300 MW; Pecos County; Active; queued 2026-04-22; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 02; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0113; Gas; 1300 MW; Pecos County; Active; queued 2026-05-08; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 01; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0019; Gas; 1246.95 MW; Pecos County; Active; queued 2026-01-13; in service 2030-06-30; point of interconnection: Tap TNMP White Baker (38435)–Bottlebrush(38441) 345-kV double-circuit; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Port Comfort power station (L100000402197), Point Comfort, Calhoun County

No queue entry matched.

### Port Of Brownsville Energy Complex (L100001026042), Brownsville, Cameron County

- ERCOT 27INR0084; Gas; 1536.4 MW; Cameron County; Active; queued 2024-07-22; in service 2027-07-30; point of interconnection: (#79501) Kingfisher 345 kV; Aegle Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0410; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8759 WREN7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0415; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8759 WREN7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0416; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8318 RIOHONDO7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Power Infrastructure Partners power station (L100001080968), Jarrell,  County

No queue entry matched.

### Power Island power station (L100000402459), Alvin, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Power Lane Steam Plant (L100001063901), Greenville, Hunt County

- ERCOT 27INR0631; Gas; 104.5 MW; Hunt County; Active; queued 2026-08-17; in service 2027-08-15; point of interconnection: GREENV_IN_8 (977) via (future) GEUS_STM Substation; GEUS (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0489; Gas; 104.39 MW; Hunt County; Cancelled (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Prairie Energy Center (L100001083433), Grandview, Hill County

- ERCOT 33INR0005; Gas; 1400 MW; Hill County; Active; queued 2026-06-12; in service 2032-07-01; point of interconnection: BULLOCK 345 KV STATION (Bus# 68096); Bullock Data Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 33INR0006; Gas; 1400 MW; Hill County; Active; queued 2026-06-12; in service 2032-07-01; point of interconnection: LIBERTY 345 KV STATION (Bus# 68092); Liberty Data Center I, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0158; Gas; 1253 MW; Hill County; Cancelled (withdrawn from the queue) (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Project Horizon power station (L100001080969), Fort Stockton, Pecos County

- ERCOT 29INR0287; Gas; 162.3 MW; Pecos County; Active; queued 2026-02-10; in service 2031-02-28; point of interconnection: 60400 Lynx 138kV; Valentine Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0084; Gas; 1247.04 MW; Pecos County; Active; queued 2026-03-24; in service 2030-06-30; point of interconnection: Tap 345kV Solstice (60404) - Bakersfield (76002) Double circuit line; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0105; Gas; 1300 MW; Pecos County; Active; queued 2026-04-22; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 02; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0113; Gas; 1300 MW; Pecos County; Active; queued 2026-05-08; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 01; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0019; Gas; 1246.95 MW; Pecos County; Active; queued 2026-01-13; in service 2030-06-30; point of interconnection: Tap TNMP White Baker (38435)–Bottlebrush(38441) 345-kV double-circuit; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Project Permian power station (L100000408060), Odessa, Ector County

No queue entry matched.

### Quail Run energy center (L100000402247), Odessa, Ector County

No queue entry matched.

### R W Miller power station (L100000401750), Palo Pinto, Palo Pinto County

No queue entry matched.

### Ray Olinger power station (L100000401784), Navada, Collin County

No queue entry matched.

### Rayburn Energy Station (L100001043011), Sherman, Grayson County

- ERCOT 28INR0108; Gas; 570 MW; Grayson County; Active; queued 2025-01-13; in service 2028-02-26; point of interconnection: Double Tap 138 kV Haggerty (12677) - Progress Park (#12678) & Haggerty - Winding Oaks Switch; Rayburn Country Electric Cooperative, Inc. (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Rayburn Energy power station (L100000402193), Sherman, Grayson County

- ERCOT 28INR0108; Gas; 570 MW; Grayson County; Active; queued 2025-01-13; in service 2028-02-26; point of interconnection: Double Tap 138 kV Haggerty (12677) - Progress Park (#12678) & Haggerty - Winding Oaks Switch; Rayburn Country Electric Cooperative, Inc. (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Red Gate Power Plant (L100000409260), , Hidalgo County

- ERCOT 28INR0524; Gas; 250 MW; Hidalgo County; Active; queued 2026-06-24; in service 2031-01-30; point of interconnection: TAP 138 KV 8394 LISTON - 8392 BATES; Anawa La Solar LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Remy Jade power station (L100000408881), Crosby, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Rio Nogales power project (L100000401807), Seguin, Guadalupe County

- ERCOT 28INR0532; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2028-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0363; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2029-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0143; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2030-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0025; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2031-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0007; Gas; 400.1 MW; Guadalupe County; Active; queued 2026-07-10; in service 2032-12-31; point of interconnection: 345kV 7042 Zorn Substation; Palomino Alpha, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 23INR0483; Gas; 3.1 MW; Guadalupe County; Synchronized 2023-04-27, commissioning; in service 2026-08-07; point of interconnection: Rio Nogales Substation 5362 RIONOG 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 24INR0602; Gas; 3.1 MW; Guadalupe County; Synchronized 2024-04-03, commissioning; in service 2026-10-23; point of interconnection: 5362 RIONOG 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0665; Gas; 3.1 MW; Guadalupe County; Synchronized 2025-04-02, commissioning; in service 2026-10-23; point of interconnection: 5362 RIONOG 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Rock House Draw Generating Station (L100001080787), Fort Stockton, Pecos County

- ERCOT 27INR0653; Gas; 523 MW; Pecos County; Active; queued 2026-06-25; in service 2027-11-29; point of interconnection: 38431 TNCENTRY1_1 138 KV; Longfellow Power LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0287; Gas; 162.3 MW; Pecos County; Active; queued 2026-02-10; in service 2031-02-28; point of interconnection: 60400 Lynx 138kV; Valentine Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0084; Gas; 1247.04 MW; Pecos County; Active; queued 2026-03-24; in service 2030-06-30; point of interconnection: Tap 345kV Solstice (60404) - Bakersfield (76002) Double circuit line; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0105; Gas; 1300 MW; Pecos County; Active; queued 2026-04-22; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 02; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0113; Gas; 1300 MW; Pecos County; Active; queued 2026-05-08; in service 2030-12-24; point of interconnection: Bus #60404 SOLSTICE CKT 01; Powering Knowledge, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0019; Gas; 1246.95 MW; Pecos County; Active; queued 2026-01-13; in service 2030-06-30; point of interconnection: Tap TNMP White Baker (38435)–Bottlebrush(38441) 345-kV double-circuit; S&S Renewables, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Roman Energy Center (L100001084760), Hereord, Deaf Smith County

- ERCOT 29INR0361; Gas; 1100.96 MW; Deaf Smith County; Active; queued 2026-06-29; in service 2030-06-30; point of interconnection: 23908 Deaf Smith station 345 kV; IP Roman III Gas, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### SJRR power station (L100000402430), Houston, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### SWEPCO 2024 power station 7 (L100001063529), ,  County

No queue entry matched.

### SWEPCO 2024 power station 8 (L100001063530), ,  County

No queue entry matched.

### Sabine River Works power station (L100000402480), Orange, Orange County

- MISO J1834; Gas; 66.7 MW; Orange County; Done; queued 2021-12-16; in service 2025-04-25; point of interconnection: Sabine 138/230 kV Substation; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

### Sabine cogeneration power station (L100000401680), Orange, Orange County

- MISO J1834; Gas; 66.7 MW; Orange County; Done; queued 2021-12-16; in service 2025-04-25; point of interconnection: Sabine 138/230 kV Substation; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

### Sabine power station (L100000401927), Orange, Orange County

- MISO J1834; Gas; 66.7 MW; Orange County; Done; queued 2021-12-16; in service 2025-04-25; point of interconnection: Sabine 138/230 kV Substation; ENTERGY TEXAS, INC. ETTO (same county, gas or oil, check it is this plant). Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

### Sam Rayburn power station (L100000402467), Nursery, Victoria County

- ERCOT 29INR0248; Gas; 330 MW; Victoria County; Active; queued 2026-01-26; in service 2031-10-17; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0150; Gas; 780 MW; Victoria County; Active; queued 2026-09-04; in service 2030-05-02; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0009; Gas; 475 MW; Victoria County; Active; queued 2026-10-12; in service 2032-12-18; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Sister 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### San Jacinto County peaking facility (L100000401895), Shepherd, San Jacinto County

No queue entry matched.

### San Jacinto Steam electric station (L100000402147), La Porte, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Sand Hill power station (L100000401733), Austin, Travis County

No queue entry matched.

### Sandow Lakes CC power station (L100001023569), Rockdale, Lee County

No queue entry matched.

### Schlachter Realty Data Center Power Station (L100001084759), Wilmer, Dallas County

No queue entry matched.

### Sealy power peaking facility (L100000402428), Sealy, Austin County

No queue entry matched.

### Shell Deer Park power station (L100000407391), Deer Park, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Signal Hill Generating power station (L100000402484), Wichita Falls, Wichita County

No queue entry matched.

### Silas Ray power station (L100000401753), Brownsville, Cameron County

- ERCOT 27INR0084; Gas; 1536.4 MW; Cameron County; Active; queued 2024-07-22; in service 2027-07-30; point of interconnection: (#79501) Kingfisher 345 kV; Aegle Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0410; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8759 WREN7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0415; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8759 WREN7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0416; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8318 RIOHONDO7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Sim Gideon power station (L100000402059), Bastrop, Bastrop County

- ERCOT 26INR0261; Gas; 1104 MW; Bastrop County; Active; queued 2024-02-02; in service 2027-12-07; point of interconnection: 7048 L_GARFIE5_1Y 345kV; MPH Bastrop Peakers, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0560; Gas; 506.38 MW; Bastrop County; Active; queued 2025-05-27; in service 2029-09-28; point of interconnection: Tap 345kV 7042 ZORN - 7040 AUSTROP; Fort Worth Power Core LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0166; Gas; 113.02 MW; Bastrop County; Active; queued 2025-07-07; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0051; Gas; 880 MW; Bastrop County; Active; queued 2025-06-19; in service 2030-12-15; point of interconnection: (#7310) SIM GIDEON 138 kV; LCRA (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0052; Gas; 880 MW; Bastrop County; Active; queued 2025-06-19; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0010; Gas; 113.02 MW; Bastrop County; Active; queued 2025-07-07; in service 2033-06-01; point of interconnection: (#170174) LOST PINES 345 kV; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0011; Gas; 226.03 MW; Bastrop County; Active; queued 2025-07-29; in service 2031-05-10; point of interconnection: (#7310) SIM GIDEON 138 kV; LCRA (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Sky Global Power One power station (L100000409257), , Colorado County

- ERCOT 27INR0321; Gas; 121.8 MW; Colorado County; Active; queued 2024-07-22; in service 2027-06-01; point of interconnection: 57640 Rock Island 138 kV; Kerrville Public Utility Board Public Facility Corporation (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Sky Global West Houston power plant (L100001047826), Sealy, Austin County

- ERCOT 26INR0519; Gas; 324.58 MW; Austin County; Active; queued 2024-07-01; in service 2028-06-01; point of interconnection: tap 138kV 44700 Gebhardt - 44740 Wallis circuit 65; Sky Global Power Two, LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Snyder power station (L100000402038), Snyder, Scurry County

No queue entry matched.

### Socorro power station (L100001083709), Socorro, El Paso County

- EPE 35; Gas; 348 MW; El Paso County; withdrawn; queued 2011-01-20; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 36; Gas; 348 MW; El Paso County; withdrawn; queued 2011-02-16; in service 2015-05-01; point of interconnection: Socorro, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE 39; Gas; 420 MW; El Paso County; operational; queued 2012-03-07; in service 2016-05-01; point of interconnection: Montana Rd and Zaragosa Rd Intersection, El Paso, Texas (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- EPE Q25-LG-6-10-0; Gas; 1033.6 MW; El Paso County; withdrawn; queued 2025-06-10; in service 2028-12-01; point of interconnection: Pine 345 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Sommervell County Power Plant (L100001047778), Glen Rose, Somervell County

- ERCOT 27INR0497; Gas; 495.3 MW; Somervell County; Active; queued 2025-04-21; in service 2029-09-28; point of interconnection: Dinosaur Switch (#15208); Fort Worth Power Core LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### SpaceX power station (L100000407369), Boca Chica, Cameron County

- ERCOT 27INR0084; Gas; 1536.4 MW; Cameron County; Active; queued 2024-07-22; in service 2027-07-30; point of interconnection: (#79501) Kingfisher 345 kV; Aegle Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0410; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8759 WREN7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0415; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8759 WREN7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0416; Gas; 990.6 MW; Cameron County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: 345kV 8318 RIOHONDO7A Substation; Black Mountain Energy Storage II (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Spencer power station (L100000401785), Denton, Denton County

No queue entry matched.

### Spenser peaking power plant (L100001043009), , Denton County

No queue entry matched.

### Stone Creek Peaker Plant (L100001047890), Damon, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Stryker Creek power station (L100000402070), Jacksonville, Cherokee County

No queue entry matched.

### Sweeny cogeneration facility (L100000402450), Old Ocean, Brazoria County

- ERCOT 26INR0408; Gas; 204.71 MW; Brazoria County; Active; queued 2024-03-22; in service 2029-02-01; point of interconnection: Tap 138 kV (42980) Nash - (44010) WA Parish CKT02; Stone Creek Peaker LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0095; Gas; 311 MW; Brazoria County; Active; queued 2023-11-14; in service 2027-12-18; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0073; Gas; 311 MW; Brazoria County; Active; queued 2025-12-16; in service 2030-09-30; point of interconnection: 39703 TNMP FM524 Substation 138kV; Bulldog Power II LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### T H Wharton power station (L100000402148), Houston, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### TECO CHP-1 power station (L100000408057), Houston, Harris County

- ERCOT 22INR0546; Gas; 30 MW; Harris County; Active; queued 2021-11-10; in service 2026-02-28; point of interconnection: 40475 Deusen 138kV; Generate ER-NG, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0345; Gas; 25.5 MW; Harris County; Active; queued 2023-12-20; in service 2027-08-21; point of interconnection: 42360 Mirage POI 8 138kV; NET Power LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 17INR0022; Gas; 11 MW; Harris County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Temple Modular power station (L100001083720), Temple, Bell County

- ERCOT 28INR0508; Gas; 1139.69 MW; Bell County; Active; queued 2026-07-06; in service 2029-10-19; point of interconnection: Tap #3414 Temple Switch - #3780 Tower Switch 345kV DCKT Line; Kalnin Ventures, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0206; Gas; 636.9 MW; Bell County; Active; queued 2025-11-05; in service 2030-06-14; point of interconnection: Tap #3414 Temple Switch - #3780 Tower Switch 345kV DCKT Line; BKV-BPP Power (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Tenaska Frontier generation station (L100000401622), Shiro, Grimes County

- ERCOT 26INR0370; Gas; 750 MW; Grimes County; Active; queued 2024-03-22; in service 2027-05-01; point of interconnection: 967 Gibbons Creek 345kV; Hydra-Gen Energy Unlimited (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0333; Gas; 597.36 MW; Grimes County; Active; queued 2026-05-13; in service 2029-07-01; point of interconnection: Tap 345 kV Circuit 18 (#44920) Mission - (#967) Gibbons Creek; ProEnergy Services, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0336; Gas; 398.24 MW; Grimes County; Active; queued 2026-05-13; in service 2029-12-01; point of interconnection: Tap 345 kV Circuit 18 (#44920) Mission - (#967) Gibbons Creek; ProEnergy Services, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Tenaska Gateway generating station (L100000401623), Mt. Enterprise, Rusk County

No queue entry matched.

### Texas City power plant (L100000402499), Texas City, Galveston County

- ERCOT 21INR0012; Gas; 14 MW; Galveston County; Synchronized 2024-07-10, commissioning; queued 2018-06-07; in service 2025-12-31; point of interconnection: 39140 TNTxCityMain 69kV (Will be upgraded to 138kV); Air Products (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Texas Critical Data Center (L100001047866), , Ector County

No queue entry matched.

### Texas's Data Center power station (L100001047643), ,  County

No queue entry matched.

### Thomas C Ferguson power station (L100000401574), Marble Falls, Llano County

No queue entry matched.

### Timmerman power station (L100000408883), Maxwell, Caldwell County

- ERCOT 29INR0167; Gas; 448.98 MW; Caldwell County; Active; queued 2025-10-03; in service 2028-11-15; point of interconnection: Tapping the 345 kV Double circuit Line: Zorn (Bus# 7042) - Lytton Springs (Bus# 9074) and Zorn (Bus# 7042) - Austrop (Bus# 7040).; Big Watt Power Austin-1 LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0176; Gas; 113.02 MW; Caldwell County; Active; queued 2025-07-29; in service 2032-12-14; point of interconnection: Double Tap 345kV #7042 Zorn - #7040 Austrop and #7042 Zorn - #9074 Lytton Springs; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0340; Gas; 450 MW; Caldwell County; Active; queued 2026-06-24; in service 2029-11-01; point of interconnection: Between (7042) ZORN & (9074) LYTTON SPRINGS Substations on ONCOR 345kV.; Critical Grid Solutions Bobcat, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0031; Gas; 1500 MW; Caldwell County; Active; queued 2025-02-03; in service 2030-04-30; point of interconnection: #7051 Misty Substation 345kV; Caldwell County Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0054; Gas; 880 MW; Caldwell County; Active; queued 2025-07-29; in service 2033-05-10; point of interconnection: Double Tap 345kV #7042 Zorn - #7040 Austrop and #7042 Zorn - #9074 Lytton Springs; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0013; Gas; 113.02 MW; Caldwell County; Active; queued 2025-07-29; in service 2032-12-14; point of interconnection: Double Tap 345kV #7042 Zorn - #7040 Austrop and #7042 Zorn - #9074 Lytton Springs; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Titus data center power park (L100001080967), ,  County

No queue entry matched.

### Tolk Station (L100000104215), Muleshoe, Lamb County

No queue entry matched.

### Topaz Generating power station (L100000407376), Texas City, Galveston County

- ERCOT 21INR0012; Gas; 14 MW; Galveston County; Synchronized 2024-07-10, commissioning; queued 2018-06-07; in service 2025-12-31; point of interconnection: 39140 TNTxCityMain 69kV (Will be upgraded to 138kV); Air Products (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Tract Austin Power Plant (L100001084848), Lockhart, Caldwell County

- ERCOT 29INR0167; Gas; 448.98 MW; Caldwell County; Active; queued 2025-10-03; in service 2028-11-15; point of interconnection: Tapping the 345 kV Double circuit Line: Zorn (Bus# 7042) - Lytton Springs (Bus# 9074) and Zorn (Bus# 7042) - Austrop (Bus# 7040).; Big Watt Power Austin-1 LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0176; Gas; 113.02 MW; Caldwell County; Active; queued 2025-07-29; in service 2032-12-14; point of interconnection: Double Tap 345kV #7042 Zorn - #7040 Austrop and #7042 Zorn - #9074 Lytton Springs; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0340; Gas; 450 MW; Caldwell County; Active; queued 2026-06-24; in service 2029-11-01; point of interconnection: Between (7042) ZORN & (9074) LYTTON SPRINGS Substations on ONCOR 345kV.; Critical Grid Solutions Bobcat, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0031; Gas; 1500 MW; Caldwell County; Active; queued 2025-02-03; in service 2030-04-30; point of interconnection: #7051 Misty Substation 345kV; Caldwell County Energy Center, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0054; Gas; 880 MW; Caldwell County; Active; queued 2025-07-29; in service 2033-05-10; point of interconnection: Double Tap 345kV #7042 Zorn - #7040 Austrop and #7042 Zorn - #9074 Lytton Springs; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 31INR0013; Gas; 113.02 MW; Caldwell County; Active; queued 2025-07-29; in service 2032-12-14; point of interconnection: Double Tap 345kV #7042 Zorn - #7040 Austrop and #7042 Zorn - #9074 Lytton Springs; LCRA (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Trinidad (TX) power station (L100000402071), Trinidad, Henderson County

- ERCOT 18INR0009; Gas; 1173.5 MW; Cherokee County; Active; queued 2015-03-30; in service 2028-10-30; point of interconnection: tap 345kV 3109 Stryker - 3123 Trinidad; FGE Power (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Ty Cooke power station (L100000401797), Lubbock, Lubbock County

- SPP GEN-2011-045; NG/CT; 205 MW; nearest town or county: Lubbock; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2011-09-29; in service 2013-06-01; point of interconnection: Jones 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2010-006; Gas; 205 MW; nearest town or county: Lubbock; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2010-03-24; in service 2012-06-01; point of interconnection: Jones 230kV; SPS (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- ERCOT 21INR0201; Gas; 21 MW; Lubbock County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 21INR0202; Gas; 58 MW; Lubbock County; Inactive (withdrawn from the queue) (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 21INR0506; Gas; 33 MW; Lubbock County; Inactive (withdrawn from the queue) (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Tyler Rose Generating Station 1 & 2 (L100001084757), Navasota, Grimes County

- ERCOT 26INR0370; Gas; 750 MW; Grimes County; Active; queued 2024-03-22; in service 2027-05-01; point of interconnection: 967 Gibbons Creek 345kV; Hydra-Gen Energy Unlimited (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0333; Gas; 597.36 MW; Grimes County; Active; queued 2026-05-13; in service 2029-07-01; point of interconnection: Tap 345 kV Circuit 18 (#44920) Mission - (#967) Gibbons Creek; ProEnergy Services, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0336; Gas; 398.24 MW; Grimes County; Active; queued 2026-05-13; in service 2029-12-01; point of interconnection: Tap 345 kV Circuit 18 (#44920) Mission - (#967) Gibbons Creek; ProEnergy Services, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Union Valley energy center (L100000402432), Pandora, Wilson County

- ERCOT 28INR0494; Gas; 402.88 MW; Wilson County; Active; queued 2026-03-10; in service 2028-06-30; point of interconnection: Tap 345 kV 5133 ELMCREEK - 5901 MIGUEL5 CKT 1 Tap 345 kV 5133 ELMCREEK - 5901 MIGUEL5 CKT 2; Misae Gas Power (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### V H Braunig power station (L100000401808), Elmendorf, Bexar County

- ERCOT 24INR0427; Gas; 11.3 MW; Bexar County; Synchronized 2023-12-04, commissioning; queued 2022-10-24; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0531; Gas; 23.2 MW; Bexar County; Synchronized 2024-11-22, commissioning; queued 2023-10-13; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Van Alstyne energy center (L100000402433), Van Alstyne, Grayson County

No queue entry matched.

### Verdant Power Plant (L100001048156), Lufkin, Angelina County

No queue entry matched.

### Victoria City power station (L100000402434), Victoria, Victoria County

- ERCOT 29INR0248; Gas; 330 MW; Victoria County; Active; queued 2026-01-26; in service 2031-10-17; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0150; Gas; 780 MW; Victoria County; Active; queued 2026-09-04; in service 2030-05-02; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0009; Gas; 475 MW; Victoria County; Active; queued 2026-10-12; in service 2032-12-18; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Sister 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Victoria Port power II station (L100000402435), Victoria, Victoria County

- ERCOT 29INR0248; Gas; 330 MW; Victoria County; Active; queued 2026-01-26; in service 2031-10-17; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0150; Gas; 780 MW; Victoria County; Active; queued 2026-09-04; in service 2030-05-02; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0009; Gas; 475 MW; Victoria County; Active; queued 2026-10-12; in service 2032-12-18; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Sister 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Victoria Port power station (L100000401694), Victoria, Victoria County

- ERCOT 29INR0248; Gas; 330 MW; Victoria County; Active; queued 2026-01-26; in service 2031-10-17; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0150; Gas; 780 MW; Victoria County; Active; queued 2026-09-04; in service 2030-05-02; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0009; Gas; 475 MW; Victoria County; Active; queued 2026-10-12; in service 2032-12-18; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Sister 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Victoria Texas Plant (L100000402442), Victoria, Victoria County

- ERCOT 29INR0248; Gas; 330 MW; Victoria County; Active; queued 2026-01-26; in service 2031-10-17; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0150; Gas; 780 MW; Victoria County; Active; queued 2026-09-04; in service 2030-05-02; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0009; Gas; 475 MW; Victoria County; Active; queued 2026-10-12; in service 2032-12-18; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Sister 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Victoria power station (L100000402348), Victoria, Victoria County

- ERCOT 29INR0248; Gas; 330 MW; Victoria County; Active; queued 2026-01-26; in service 2031-10-17; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0150; Gas; 780 MW; Victoria County; Active; queued 2026-09-04; in service 2030-05-02; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Brother 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 32INR0009; Gas; 475 MW; Victoria County; Active; queued 2026-10-12; in service 2032-12-18; point of interconnection: Tap 345kV 80286 DULCE7A - 8676 STATIC7A; Sister 1, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### VoltaGrid SAT-2 Power Plant (L100001080800), San Antonio, Bexar County

- ERCOT 24INR0427; Gas; 11.3 MW; Bexar County; Synchronized 2023-12-04, commissioning; queued 2022-10-24; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0531; Gas; 23.2 MW; Bexar County; Synchronized 2024-11-22, commissioning; queued 2023-10-13; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### VoltaGrid power plant (L100001047862), San Antonio, Bexar County

- ERCOT 24INR0427; Gas; 11.3 MW; Bexar County; Synchronized 2023-12-04, commissioning; queued 2022-10-24; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 25INR0531; Gas; 23.2 MW; Bexar County; Synchronized 2024-11-22, commissioning; queued 2023-10-13; in service 2026-10-23; point of interconnection: 5475 Braunig 345kV; CPS Energy (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### W.A. Parish Carbon Capture Plant (L100000402200), Thompsons, Fort Bend County

No queue entry matched.

### Welsh Power Plant (L100000104218), Pittsburg, Titus County

No queue entry matched.

### West Royal Energy Center (L100001080782), McCamey, Upton County

- ERCOT 28INR0086; Gas; 888 MW; Upton County; Active; queued 2024-06-13; in service 2030-06-01; point of interconnection: Tap 345kV 76000 L_NORTMC5_1Y - 18668 ROCKDRAW_5; Invenergy Energy Transition Development LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Wheeler County Power Plant (L100001047757), Shamrock, Wheeler County

No queue entry matched.

### Wilkes power station (L100000402296), Avinger, Marion County

No queue entry matched.

### Williamson County Power Plant (L100001047780), Jonah, Williamson County

- ERCOT 27INR0606; Gas; 448.98 MW; Williamson County; Active; queued 2026-03-16; in service 2028-12-15; point of interconnection: Tapping the 138 kV line from Taylor (Bus#3658) to Thorndale North (Bus#3659); Big Watt Power Mustang LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Winchester power park (L100000402060), Winchester, Fayette County

No queue entry matched.

### Wise County power station (L100000402383), Poolville, Wise County

- ERCOT 20INR0286; Gas; 21 MW; Wise County; Active; queued 2019-07-25; in service 2026-12-19; point of interconnection: 1421 Willow Creek 345kV; Wise County Power Company LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Wolf Hollow I power station (L100000402384), Granbury, Hood County

No queue entry matched.

### Wolf Hollow II power station (L100000401942), Granbury, Hood County

No queue entry matched.

### Wolf Hollow III power station (L100001047825), Granberry, Hood County

- ERCOT 24INR0567; Gas; 306.32 MW; Hood County; Active; queued 2023-06-07; in service 2027-05-31; point of interconnection: 1877 Mitchell Bend 345KV; Wolf Hollow II Power LLC (point of interconnection or name matches the plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Woodrow Data Center power station (L100001083711), Sweetwater, Nolan County

- ERCOT 27INR0575; Gas; 1026 MW; Nolan County; Active; queued 2026-05-11; in service 2027-12-12; point of interconnection: 11420 Sweetwater East Switch 345 kV; Trailblazer Infrastructure LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

### Xenergy Monahans 1 power station (L100001080950), Monahans, Ward County

- ERCOT 25INR0008; Gas; 1350 MW; Ward County; Active; queued 2020-08-04; in service 2028-12-01; point of interconnection: tap 345kV Riverton Switch - Sand Lake Switch; CPV Basin Ranch, LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0724; Gas; 18.2 MW; Ward County; Active; queued 2025-09-22; in service 2030-04-16; point of interconnection: Tap #1107 Monahans Tap 2 to #11117 Pecos Trail 138kV; Liberty Power Innovations LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0105; Gas; 440 MW; Ward County; Active; queued 2024-07-22; in service 2028-05-01; point of interconnection: Tap 345kV 11010 Wolf Switch - 11188 Quarry Field Switch Ckt 2; Permian Power I LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0109; Gas; 440 MW; Ward County; Active; queued 2024-07-22; in service 2028-06-30; point of interconnection: Tap 345kV 11010 Wolf Switch - 11188 Quarry Field Switch Ckt 2; Permian Power I LLC (same county, gas or oil, check it is this plant). Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

## Gas and oil entries that match no GEM plant (possible new plants or uprates)

- ERCOT 26INR0111; Gas; 43.36 MW; Mclennan County; Active; queued 2024-01-11; in service 2027-03-04; point of interconnection: Tap 138kV 3446 Peppervine Switch - 3544 Castleman Substation; Graphic Packaging International. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 26INR0529; Gas; 43.64 MW; Loving County; Active; queued 2024-10-18; in service 2028-04-09; point of interconnection: #11166 ENPOD 138kV; Electric E Power Marketing. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0071; Gas; 1291.6 MW; Milam County; Active; queued 2024-03-22; in service 2028-04-01; point of interconnection: #13430 Sandow Switch 138kV; SL Energy Power Plant I, LLC. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 27INR0498; Gas; Mclennan County; Active; queued 2025-04-21; in service 2030-06-01; point of interconnection: 252 BOSQUESW8 138kV (Brazos Connection); Infrakey Capital LLC. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0294; Gas; 180 MW; Mclennan County; Active; queued 2025-04-21; in service 2030-06-01; point of interconnection: Tap 345kV 246 BOSQUESW5 – 3406 ELM_MOTT__5; Infrakey Capital LLC. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0325; Gas; 343.8 MW; Duval County; Active; queued 2025-08-18; in service 2029-03-30; point of interconnection: Tap 345kV Bus #5901 Miguel5 - Bus #80079 Cruce7A Ckt 1; Cielo Vista Power, LLC. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0456; Gas; 2992 MW; Fisher County; Active; queued 2025-10-21; in service 2030-09-22; point of interconnection: Tap 345 kV (Bus #1048) Tonkawa Switch – (Bus #11050) Dusty Road; Bair Energy LLC. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 28INR0497; Gas; 350.38 MW; Duval County; Active; queued 2026-07-06; in service 2029-03-30; point of interconnection: TAP 345 kV BUS # 5901 MIGUEL5 - BUS #80280 CRUCE SM 7A Ckt-1; Cielo Vista Power II, LLC. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0120; Gas; 846 MW; Milam County; Active; queued 2025-03-24; in service 2029-09-25; point of interconnection: Little Pond Switch (Bus #3377) – Hog Creek Switch (Bus #3704) 345 kV Line; LCC-TX8, LLC. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0341; Gas; 250.7 MW; Roberts County; Active; queued 2026-06-24; in service 2030-01-01; point of interconnection: CTT Ghost Town (#79008); IP Meitner Gas. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0397; Gas; 495.32 MW; Briscoe County; Active; queued 2026-09-18; in service 2030-07-01; point of interconnection: 23914, Tule Canyon Substation, 345 kV; Black Mountain Power LLC. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0417; Gas; 990.6 MW; Leon County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: Tap 345kV 79011 IRONHORSE TO 46020 LIMEST_POI_5 Ckt 18 and 345kV 79007 YELLOW WOLF 46020 TO LIMEST_POI_5 Ckt 50; Black Mountain Energy Storage II. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 29INR0418; Gas; 990.6 MW; Leon County; Active; queued 2026-11-01; in service 2029-05-15; point of interconnection: Tap 345kV 79011 IRONHORSE TO 46020 LIMEST_POI_5 Ckt 18 and 345kV 79007 YELLOW WOLF 46020 TO LIMEST_POI_5 Ckt 1; Black Mountain Energy Storage II. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0071; Gas; 1660.4 MW; Franklin County; Active; queued 2025-12-01; in service 2032-06-01; point of interconnection: Tap 345 kV 11699 Woodard – 1695 Monticello; Tenaska Power Generation, LLC. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0080; Gas; 370.08 MW; Glasscock County; Active; queued 2026-03-10; in service 2028-12-29; point of interconnection: 59902 SAND_BLUFF 345KV; RWE Clean Energy Development, LLC. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0091; Gas; 1981.2 MW; Leon County; Active; queued 2026-03-03; in service 2029-05-15; point of interconnection: Tap 345kV 79011 IRONHORSE TO 46020 LIMEST_POI_5 Ckt 18 and 345kV 79007 YELLOW WOLF 46020 TO LIMEST_POI_5 Ckt 1; Black Mountain Energy Storage II. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0106; Gas; 1485 MW; Callahan County; Active; queued 2026-10-21; in service 2032-07-01; point of interconnection: 68051 Reata Station 345kV; Ironwood Energy Center. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- ERCOT 30INR0107; Gas; 742.5 MW; Callahan County; Active; queued 2026-10-22; in service 2032-07-01; point of interconnection: 68051 Reata Station 345kV; Ironwood Energy Center II. Citation: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933
- MISO J3605; Gas; 430 MW; Liberty County; Withdrawn; queued 2024-04-17; in service 2027-10-15; point of interconnection: JACINTO; ENTERGY TEXAS, INC. ETTO. Citation: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/
- SPP ERAS-2025-002; Combustion Turbine; 217 MW; nearest town or county: Abernathy; IA FULLY EXECUTED/ON SCHEDULE; queued 2025-09-12; in service 2026-07-31; point of interconnection: Xcel Tuco 345kV Substation; SPS. Citation: https://opsportal.spp.org/Studies/GIActive
- SPP ERAS-2025-016; Combustion Turbine; 247.4 MW; nearest town or county: Earth; IA PENDING; queued 2025-10-02; in service 2028-10-31; point of interconnection: Tolk 230kV Substation; SPS. Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2004-015; CT; 150 MW; nearest town or county: Denver City/Yoakum; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2004-07-12; in service 2006-04-01; SPS. Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2006-015; Gas; 150 MW; nearest town or county: Denver City; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2006-04-24; in service 2007-04-01; point of interconnection: Mustang 230kV; SPS. Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2011-048; CT; 175 MW; nearest town or county: Denver City; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2011-09-30; in service 2013-03-01; point of interconnection: Mustang 230kV; SPS. Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2022-GR1; Gas; 513 MW; nearest town or county: Hallsville; IA FULLY EXECUTED/ON SCHEDULE; queued 2022-03-23; in service 2026-03-30; point of interconnection: Pirkey 138 kV; AEP. Citation: https://opsportal.spp.org/Studies/GIActive
- SPP GEN-2023-059; Solar\RECIP Gas; 200 MW; nearest town or county: Harrison and Panola; IA PENDING; queued 2023-09-11; in service 2026-09-30; point of interconnection: Tap Rockhill to South Shreveport 138 kV line; AEP. Citation: https://opsportal.spp.org/Studies/GIActive

## Entries with fuel not shown (state's own transmission owner with the state blanked, a PJM entry with no fuel, or an SPP thermal entry with no fuel)

MISO blanks state, fuel, county and point of interconnection on its newest entries. Sizes of 100 MW or more are worth a look when the sweep reaches the plant's utility.

- MISO R1003; (not shown); 1166 MW; Orange County; Done; queued 2020-08-05; in service 2026-05-31; point of interconnection: Sabine 138 & 230 kV (bus #334440, #334431, #334433; ENTERGY TEXAS, INC.
- MISO J4258; (not shown); 787.3 MW; Active; queued 2026-08-06; in service 2031-02-22; ENTERGY TEXAS, INC. ETTO
- MISO J4239; (not shown); 770 MW; Active; queued 2026-04-23; in service 2029-09-01; ENTERGY TEXAS, INC. ETTO
- MISO S1156; (not shown); 632 MW; Active; queued 2026-04-13; in service 2026-08-29; ENTERGY TEXAS, INC. ETTO
- MISO S1157; (not shown); 534 MW; Active; queued 2026-04-13; in service 2026-08-29; ENTERGY TEXAS, INC. ETTO
- MISO J4387; (not shown); 350 MW; Active; queued 2026-09-10; in service 2031-01-01; ENTERGY TEXAS, INC. ETTO
- MISO J4426; (not shown); 300 MW; Active; queued 2026-09-11; in service 2030-10-01; ENTERGY TEXAS, INC. ETTO
- MISO J4246; (not shown); 280 MW; Active; queued 2026-06-25; in service 2029-05-04; ENTERGY TEXAS, INC. ETTO
- MISO J4385; (not shown); 250 MW; Active; queued 2026-09-10; in service 2031-10-24; ENTERGY TEXAS, INC. ETTO
- MISO J4411; (not shown); 226 MW; Active; queued 2026-09-11; in service 2030-10-01; ENTERGY TEXAS, INC. ETTO
- MISO J4441; (not shown); 205 MW; Active; queued 2026-09-22; in service 2030-05-06; ENTERGY TEXAS, INC. ETTO
- MISO J4474; (not shown); 205 MW; Active; queued 2026-09-22; in service 2030-05-03; ENTERGY TEXAS, INC. ETTO
- MISO J4386; (not shown); 175 MW; Active; queued 2026-09-10; in service 2031-01-01; ENTERGY TEXAS, INC. ETTO
- MISO J4390; (not shown); 175 MW; Active; queued 2026-09-11; in service 2031-01-01; ENTERGY TEXAS, INC. ETTO
- MISO J4410; (not shown); 100 MW; Active; queued 2026-09-11; in service 2030-10-01; ENTERGY TEXAS, INC. ETTO
