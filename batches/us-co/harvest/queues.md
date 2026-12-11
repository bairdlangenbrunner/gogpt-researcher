# Colorado interconnection queues, gas and oil (2026-12-10)

A queue entry is a lead, not proof that a plant exists or will be built. The queue file or page below is the citation.

## Sources

- SPP generator interconnection active queue (includes ERAS rows): open CSV https://opsportal.spp.org/Studies/GenerateActiveCSV, plain GET; last updated 2026-12-09; 1018 requests, 75 in Colorado, 3 gas or oil, 0 thermal with no fuel shown (https://opsportal.spp.org/Studies/GIActive)
- PSCo queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 394 Colorado requests in the PSCo queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)
- TSGT queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 87 Colorado requests in the TSGT queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)
- PRPA queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 54 Colorado requests in the PRPA queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)
- BHCT queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 51 Colorado requests in the BHCT queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)
- CSU queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 6 Colorado requests in the CSU queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)
- WAPA queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 0 Colorado requests in the WAPA-RM queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)

## Completeness

- SPP generator interconnection active queue (includes ERAS rows): 1018 rows read, 75 for the state, 3 gas or oil, 0 fuel not shown
- PSCo queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 394 for the state, 26 gas or oil, 2 fuel not shown
- TSGT queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 87 for the state, 2 gas or oil, 0 fuel not shown
- PRPA queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 54 for the state, 2 gas or oil, 0 fuel not shown
- BHCT queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 51 for the state, 6 gas or oil, 0 fuel not shown
- CSU queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 6 for the state, 1 gas or oil, 0 fuel not shown
- WAPA queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 0 for the state, 0 gas or oil, 0 fuel not shown

Requests to answer in coverage.json under `queues`: 13.

- SPP CSUT-2025-7
- SPP 22-07251
- PSCo 5RSC-2024-01
- PSCo 5RSC-2024-02
- PSCo GI-2006-1a
- PSCo GI-2006-1d
- PSCo GI-2006-1e
- PSCo GI-2007-11
- PSCo GI-2011-4
- PSCo GI-2022-1
- TSGT GI-CS-2025-27
- PRPA 22-07251
- CSU CSUT-2025-7

## Matched to GEM plants

### Alamosa power station (L100001080902), Alamosa, Alamosa County

- PSCo 5RSC-2024-03; Gas; 49.5 MW; Alamosa County; withdrawn; queued 2024-01-24; in service 2027-03-31; point of interconnection: Alamosa 69 kV Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Arapahoe Station (L100000103804), Denver, Denver County

- PSCo GI-2008-1; Gas; 675 MW; Denver County; withdrawn; queued 2008-02-29; in service 2013-05-30; point of interconnection: Arapahoe Station Switchyard (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Blue Spruce energy center (L100000402222), Aurora, Adams County

- PSCo GI-2006-1c; Gas; 264 MW; Adams County; withdrawn; queued 2006-01-10; in service 2007-05-01; point of interconnection: Spruce Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2006-1f; Gas; 169 MW; Adams County; withdrawn; queued 2006-01-10; in service 2009-05-01; point of interconnection: Silver Saddle Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Brush generation facility (L100000401524), Brush, Morgan County

No queue entry matched.

### Burlington (CO) power station (L100000409242), Burlington, Kit Carson County

No queue entry matched.

### Canyon Peak Power Station (L100001048228), Bennett, Arapahoe County

- PSCo GI-2011-1; Gas; 6.3 MW; Arapahoe County; withdrawn; queued 2011-02-23; in service 2012-03-01; point of interconnection: TBD (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Cherokee Station (L100000103806), Denver, Adams County

- PSCo GI-2006-1c; Gas; 264 MW; Adams County; withdrawn; queued 2006-01-10; in service 2007-05-01; point of interconnection: Spruce Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2006-1f; Gas; 169 MW; Adams County; withdrawn; queued 2006-01-10; in service 2009-05-01; point of interconnection: Silver Saddle Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2011-4; Gas; 687 MW; Denver County; active; queued 2011-04-07; in service 2015-06-30; point of interconnection: Cherokee Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Coyote Clean power project (L100000407696), Southern Ute Indian Reservation, La Plata County

No queue entry matched.

### Fort Lupton 2 power station (L100001080899), Fort Lupton, Weld County

- PSCo 5RSC-2024-01; Gas; 200 MW; Weld County; active; queued 2024-01-24; in service 2027-05-31; point of interconnection: Fort Lupton 115 kV Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2006-1b; Gas; 91 MW; Weld County; withdrawn; queued 2006-01-10; in service 2007-05-01; point of interconnection: Ft Lupton Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2008-33; Gas; 270 MW; Morgan County; withdrawn; queued 2008-12-31; in service 2011-10-01; point of interconnection: Pawnee-Fort Lupton 230kV Line (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2016-10; Gas; 6.5 MW; Weld County; withdrawn; queued 2016-05-20; in service 2018-09-01; point of interconnection: Mewbourne Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-15; Gas; 10.6 MW; Weld County; withdrawn; queued 2017-05-17; in service 2019-12-01; point of interconnection: Mewbourne 115kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-22; Gas; 6.4 MW; Weld County; withdrawn; queued 2017-07-14; in service 2018-05-01; point of interconnection: Load Serving Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2023-1; Gas; 40.5 MW; Weld County; withdrawn; queued 2023-05-12; in service 2025-10-01; point of interconnection: Monfort 115 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Fort Lupton power station (L100000402224), Ft. Lupton, Weld County

- PSCo 5RSC-2024-01; Gas; 200 MW; Weld County; active; queued 2024-01-24; in service 2027-05-31; point of interconnection: Fort Lupton 115 kV Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2006-1b; Gas; 91 MW; Weld County; withdrawn; queued 2006-01-10; in service 2007-05-01; point of interconnection: Ft Lupton Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2008-33; Gas; 270 MW; Morgan County; withdrawn; queued 2008-12-31; in service 2011-10-01; point of interconnection: Pawnee-Fort Lupton 230kV Line (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2016-10; Gas; 6.5 MW; Weld County; withdrawn; queued 2016-05-20; in service 2018-09-01; point of interconnection: Mewbourne Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-15; Gas; 10.6 MW; Weld County; withdrawn; queued 2017-05-17; in service 2019-12-01; point of interconnection: Mewbourne 115kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-22; Gas; 6.4 MW; Weld County; withdrawn; queued 2017-07-14; in service 2018-05-01; point of interconnection: Load Serving Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2023-1; Gas; 40.5 MW; Weld County; withdrawn; queued 2023-05-12; in service 2025-10-01; point of interconnection: Monfort 115 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Fort St Vrain power station (L100000402225), Platteville, Weld County

- PSCo 5RSC-2024-02; Gas; 400 MW; Weld County; active; queued 2024-01-24; in service 2027-05-31; point of interconnection: Fort St Vrain 230 kV Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2006-1d; Gas; 269 MW; Weld County; active; queued 2006-01-10; in service 2007-06-01; point of interconnection: Fort St. Vrain ‚ÄìNiwot 230kV Line (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2007-11; Gas; 380 MW; Weld County; active; queued 2007-10-14; in service 2009-05-31; point of interconnection: Fort St. Vrain Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2008-29; Gas; 256 MW; Weld County; withdrawn; queued 2008-11-21; in service 2015-05-31; point of interconnection: Fort St. Vrain Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2016-10; Gas; 6.5 MW; Weld County; withdrawn; queued 2016-05-20; in service 2018-09-01; point of interconnection: Mewbourne Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-15; Gas; 10.6 MW; Weld County; withdrawn; queued 2017-05-17; in service 2019-12-01; point of interconnection: Mewbourne 115kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-22; Gas; 6.4 MW; Weld County; withdrawn; queued 2017-07-14; in service 2018-05-01; point of interconnection: Load Serving Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2020-05; Gas; 24 MW; Weld County; active; queued 2020-03-09; in service 2020-11-01; point of interconnection: Ft. St. Vrain (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2021-2; Gas; 49 MW; Weld County; active; queued 2021-03-22; in service 2022-04-01; point of interconnection: Fort St Vrain Unit #2 (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2021-3; Gas; 35 MW; Weld County; active; queued 2021-03-22; in service 2021-11-01; point of interconnection: Fort St Vrain Unit #3 (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2023-1; Gas; 40.5 MW; Weld County; withdrawn; queued 2023-05-12; in service 2025-10-01; point of interconnection: Monfort 115 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Frank Knutson power station (L100000402328), Commerce City, Adams County

- PSCo GI-2006-1c; Gas; 264 MW; Adams County; withdrawn; queued 2006-01-10; in service 2007-05-01; point of interconnection: Spruce Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2006-1f; Gas; 169 MW; Adams County; withdrawn; queued 2006-01-10; in service 2009-05-01; point of interconnection: Silver Saddle Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Front Range power plant (L100000401783), Fountain, El Paso County

- SPP CSUT-2025-7; Gas; 412 MW; nearest town or county: El Paso; DISIS STAGE; queued 2025-03-03; in service 2028-03-15; point of interconnection: Horizon Substation 230; CSU (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP CSU-2020-002; Gas; 178 MW; nearest town or county: El Paso; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2020-07-08; in service 2023-06-07; point of interconnection: South Plant Substation 115; CSU (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- CSU CSUT-2025-7; Gas; 412 MW; El Paso County; active; queued 2025-03-03; in service 2028-03-15; point of interconnection: Horizon Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### JM Shafer generating station (L100000402329), Ft. Lupton, Weld County

- PSCo GI-2016-10; Gas; 6.5 MW; Weld County; withdrawn; queued 2016-05-20; in service 2018-09-01; point of interconnection: Mewbourne Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-15; Gas; 10.6 MW; Weld County; withdrawn; queued 2017-05-17; in service 2019-12-01; point of interconnection: Mewbourne 115kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-22; Gas; 6.4 MW; Weld County; withdrawn; queued 2017-07-14; in service 2018-05-01; point of interconnection: Load Serving Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2023-1; Gas; 40.5 MW; Weld County; withdrawn; queued 2023-05-12; in service 2025-10-01; point of interconnection: Monfort 115 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Limon generating station (L100000402330), Limon, Lincoln County

No queue entry matched.

### Manchief Electric generating station (L100000402076), Brush, Morgan County

No queue entry matched.

### Martin Drake Power Plant (L100000103810), Colorado Springs, El Paso County

- SPP CSUT-2025-7; Gas; 412 MW; nearest town or county: El Paso; DISIS STAGE; queued 2025-03-03; in service 2028-03-15; point of interconnection: Horizon Substation 230; CSU (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP CSU-2020-002; Gas; 178 MW; nearest town or county: El Paso; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2020-07-08; in service 2023-06-07; point of interconnection: South Plant Substation 115; CSU (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- CSU CSUT-2025-7; Gas; 412 MW; El Paso County; active; queued 2025-03-03; in service 2028-03-15; point of interconnection: Horizon Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Moffat power station (L100001047680), Craig, Moffat County

- TSGT GI-RSC-2025-01; Gas; 307 MW; Moffat County; withdrawn; queued 2025-07-18; in service 2029-05-01; point of interconnection: Craig 230kV Sub (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Mountain Peak Power Plant (L100001025813), Keenesburg, Weld County

- PSCo GI-2016-10; Gas; 6.5 MW; Weld County; withdrawn; queued 2016-05-20; in service 2018-09-01; point of interconnection: Mewbourne Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-15; Gas; 10.6 MW; Weld County; withdrawn; queued 2017-05-17; in service 2019-12-01; point of interconnection: Mewbourne 115kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-22; Gas; 6.4 MW; Weld County; withdrawn; queued 2017-07-14; in service 2018-05-01; point of interconnection: Load Serving Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2023-1; Gas; 40.5 MW; Weld County; withdrawn; queued 2023-05-12; in service 2025-10-01; point of interconnection: Monfort 115 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Pawnee Station (L100000103812), Brush, Morgan County

- PSCo GI-2008-33; Gas; 270 MW; Morgan County; withdrawn; queued 2008-12-31; in service 2011-10-01; point of interconnection: Pawnee-Fort Lupton 230kV Line (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2008-34; Gas; 270 MW; Elbert County; withdrawn; queued 2008-12-31; in service 2011-10-01; point of interconnection: Pawnee-Daniels Park 230kV Line (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2008-7; Gas; 650 MW; Morgan County; withdrawn; queued 2008-06-12; in service 2013-06-01; point of interconnection: Pawnee-Story 230kV Line (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2014-3; Other; 15 MW; Morgan County; withdrawn; queued 2014-03-03; in service 2015-12-31; point of interconnection: Pawnee Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Plains End II power station (L100000409262), Arvada, Jefferson County

- PSCo GI-2006-1a; Gas; 115 MW; Jefferson County; active; queued 2006-01-10; in service 2007-05-01; point of interconnection: Plains End Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Plains End power station (L100000409263), Arvada, Jefferson County

- PSCo GI-2006-1a; Gas; 115 MW; Jefferson County; active; queued 2006-01-10; in service 2007-05-01; point of interconnection: Plains End Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Pueblo Airport generating station (L100000401529), Pueblo, Pueblo County

- PSCo GI-2006-1e; Gas; 483 MW; El Paso County; active; queued 2006-01-10; in service 2007-05-01; point of interconnection: Comanche-Daniels Park 345 kV Line (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- BHCT BHCT-G1; Gas; 240 MW; Pueblo County; withdrawn; queued 2009-02-12; in service 2011-10-01; point of interconnection: Reader 115 kV; Black Hills Electric Generation LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- BHCT BHCT-G2; Gas; 120 MW; Pueblo County; withdrawn; queued 2009-04-01; in service 2011-10-01; point of interconnection: Reader 115 kV; Black Hills Electric Generation LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- BHCT BHCT-G3; Gas; 200 MW; Pueblo County; operational; queued 2009-04-03; in service 2011-10-01; point of interconnection: Airport Tap 115 kV; Black Hills Electric Generation LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- BHCT BHCT-G4; Gas; 100 MW; Pueblo County; operational; queued 2009-04-03; in service 2011-10-01; point of interconnection: Airport Tap 115 kV; Black Hills Electric Generation LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- BHCT BHCT-G5; Gas; 100 MW; Pueblo County; operational; queued 2009-04-03; in service 2011-10-01; point of interconnection: Airport Tap 115 kV; Black Hills Electric Generation LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- BHCT BHCT-G6; Gas; 40 MW; Pueblo County; operational; queued 2010-12-03; in service 2016-06-06; point of interconnection: Baculite Mesa; Black Hills Electric Generation LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### QTS Aurora Denver 1 Data Center power station (L100001088558), Aurora, Arapahoe County

- PSCo GI-2011-1; Gas; 6.3 MW; Arapahoe County; withdrawn; queued 2011-02-23; in service 2012-03-01; point of interconnection: TBD (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Rawhide Energy Station (L100000103813), Wellington, Larimer County

- SPP 22-07251; Gas; 250 MW; nearest town or county: Wellington; IA FULLY EXECUTED/ON SCHEDULE; queued 2022-07-25; in service 2028-03-01; point of interconnection: Rawhide 230; PRPA (point of interconnection or name matches the plant). Citation: https://opsportal.spp.org/Studies/GIActive
- PRPA 22-06281; Gas; 120 MW; Larimer County; withdrawn; queued 2022-06-28; in service 2027-07-01; point of interconnection: Ault-Carey 230kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PRPA 22-07251; Gas+Oil; 250 MW; Larimer County; active; queued 2022-07-25; in service 2028-03-01; point of interconnection: Rawhide 230kV (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Rifle generating station (L100000402479), Rifle, Garfield County

No queue entry matched.

### Rocky Mountain energy center (L100000402226), Keenesburg, Weld County

- PSCo GI-2016-10; Gas; 6.5 MW; Weld County; withdrawn; queued 2016-05-20; in service 2018-09-01; point of interconnection: Mewbourne Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-15; Gas; 10.6 MW; Weld County; withdrawn; queued 2017-05-17; in service 2019-12-01; point of interconnection: Mewbourne 115kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-22; Gas; 6.4 MW; Weld County; withdrawn; queued 2017-07-14; in service 2018-05-01; point of interconnection: Load Serving Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2022-1; Gas; 52 MW; Weld County; active; queued 2022-03-22; in service 2023-04-01; point of interconnection: Rocky Mountain Energy Center Unit 1 and Unit 2 (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2023-1; Gas; 40.5 MW; Weld County; withdrawn; queued 2023-05-12; in service 2025-10-01; point of interconnection: Monfort 115 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Spindle Hill energy center (L100000402025), Fort Lupton, Weld County

- PSCo GI-2016-10; Gas; 6.5 MW; Weld County; withdrawn; queued 2016-05-20; in service 2018-09-01; point of interconnection: Mewbourne Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-15; Gas; 10.6 MW; Weld County; withdrawn; queued 2017-05-17; in service 2019-12-01; point of interconnection: Mewbourne 115kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2017-22; Gas; 6.4 MW; Weld County; withdrawn; queued 2017-07-14; in service 2018-05-01; point of interconnection: Load Serving Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- PSCo GI-2023-1; Gas; 40.5 MW; Weld County; withdrawn; queued 2023-05-12; in service 2025-10-01; point of interconnection: Monfort 115 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Valmont Station (L100000103815), Boulder, Boulder County

No queue entry matched.

### Williams Creek Generating Station (L100001048229), Fountain, El Paso County

- SPP CSUT-2025-7; Gas; 412 MW; nearest town or county: El Paso; DISIS STAGE; queued 2025-03-03; in service 2028-03-15; point of interconnection: Horizon Substation 230; CSU (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- SPP CSU-2020-002; Gas; 178 MW; nearest town or county: El Paso; IA FULLY EXECUTED/COMMERCIAL OPERATION; queued 2020-07-08; in service 2023-06-07; point of interconnection: South Plant Substation 115; CSU (same county, gas or oil, check it is this plant). Citation: https://opsportal.spp.org/Studies/GIActive
- CSU CSUT-2025-7; Gas; 412 MW; El Paso County; active; queued 2025-03-03; in service 2028-03-15; point of interconnection: Horizon Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Xcel IRP 2024 power stations (L100001080903), ,  County

No queue entry matched.

## Gas and oil entries that match no GEM plant (possible new plants or uprates)

- PSCo GI-2010-22; Gas; 6.3 MW; Hudson County; withdrawn; queued 2010-12-27; point of interconnection: TBD. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- TSGT GI-CS-2025-27; Gas; 199 MW; Delta County; active; queued 2025-10-03; in service 2029-04-01; point of interconnection: Starr Nelson 115kV Substation. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

## Entries with fuel not shown (state's own transmission owner with the state blanked, a PJM entry with no fuel, or an SPP thermal entry with no fuel)

MISO blanks state, fuel, county and point of interconnection on its newest entries. Sizes of 100 MW or more are worth a look when the sweep reaches the plant's utility.

- PSCo GI-2006-1j; Other; 50 MW; Weld County; withdrawn; queued 2006-02-02; in service 2009-03-02; point of interconnection: Hudson Substation
