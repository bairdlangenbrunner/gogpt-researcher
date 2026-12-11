# Montana interconnection queues, gas and oil (2026-12-10)

A queue entry is a lead, not proof that a plant exists or will be built. The queue file or page below is the citation.

## Sources

- MISO generator interconnection queue (includes ERAS rows): open JSON https://www.misoenergy.org/api/giqueue/getprojects, plain GET; 4124 projects, 1 in Montana, 3 state-hidden leads of the state's own owners, 0 ERAS rows, 0 state-hidden entries of owners shared with other states not kept, 68 entries with neither state nor owner shown (https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/)
- SPP generator interconnection active queue (includes ERAS rows): open CSV https://opsportal.spp.org/Studies/GenerateActiveCSV, plain GET; last updated 2026-12-09; 1018 requests, 2 in Montana, 0 gas or oil, 0 thermal with no fuel shown (https://opsportal.spp.org/Studies/GIActive)
- NWMT queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 429 Montana requests in the NWMT queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)
- BPA queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 22 Montana requests in the BPA queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)
- PACE queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 19 Montana requests in the PacifiCorp queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)
- AVA queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 5 Montana requests in the Avista queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)
- WAPA queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 30 Montana requests in the WAPA-IS queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)

## Completeness

- MISO generator interconnection queue (includes ERAS rows): 4124 rows read, 4 for the state, 0 gas or oil, 2 fuel not shown
- SPP generator interconnection active queue (includes ERAS rows): 1018 rows read, 2 for the state, 0 gas or oil, 0 fuel not shown
- NWMT queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 429 for the state, 22 gas or oil, 2 fuel not shown
- BPA queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 22 for the state, 2 gas or oil, 3 fuel not shown
- PACE queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 19 for the state, 0 gas or oil, 0 fuel not shown
- AVA queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 5 for the state, 0 gas or oil, 0 fuel not shown
- WAPA queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 30 for the state, 2 gas or oil, 1 fuel not shown

Requests to answer in coverage.json under `queues`: 5.

- MISO J4492
- MISO R1000
- NWMT 378
- NWMT 464
- NWMT 465

## Matched to GEM plants

### Basin Creek Plant (L100000409201), , Silver Bow County

- NWMT 27; Gas; 53 MW; Silver Bow County; operational; queued 2003-02-25; in service 2006-05-23; point of interconnection: MHD Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 377; Gas; 36 MW; Silver Bow County; suspended; queued 2020-05-07; in service 2022-07-01; point of interconnection: 161kV at MHD (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 389; Gas; 576 MW; Silver Bow County; withdrawn; queued 2020-07-15; in service 2025-12-31; point of interconnection: 230kV line in Silver Bow County (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 74; Gas; 280 MW; Silver Bow County; withdrawn; queued 2007-09-11; in service 2010-07-01; point of interconnection: ASMI 161kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- BPA G0650; Gas; 576 MW; Silver Bow County; withdrawn; queued 2020-07-06; in service 2025-12-31; point of interconnection: 500 kV Substation, approximately 21 miles from G0650 Generation Station. (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- BPA G6; Gas; 400 MW; Silver Bow County; withdrawn; queued 2000-08-22; in service 2002-03-31; point of interconnection: Silver Bow 230 kV Substation; Continental Energy Services, Inc. (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Culbertson generation station (L100000401737), Culbertson, Roosevelt County

- WAPA GI-0614a; Other; 7.5 MW; Roosevelt County; operational; queued 2006-09-14; in service 2009-09-01; point of interconnection: Culbertson 115kV (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- WAPA GI-0708; Gas; 120 MW; Roosevelt County; operational; queued 2007-05-09; in service 2010-06-15; point of interconnection: Culbertson 115kV; BEPC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Dave Gates generating station (L100000402141), Anaconda, Deer Lodge County

- NWMT 322; Gas; 113 MW; Silver Bow County; withdrawn; queued 2017-06-30; in service 2019-12-20; point of interconnection: 230kV line between Mill Creek and South Butte (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 77; Gas; 213 MW; Deer Lodge County; operational; queued 2007-12-06; in service 2010-07-12; point of interconnection: Millcreek Substation 230kV Switchyard (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Glendive GT power station (L100001047714), , Dawson County

No queue entry matched.

### Yellowstone County Generating Station (L100000408876), Laurel, Yellowstone County

- NWMT 130; Gas; 10 MW; Yellowstone County; withdrawn; queued 2010-12-08; in service 2012-06-30; point of interconnection: 100kV line near existing Hillcrest Tap (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 378; Gas; 175 MW; Yellowstone County; active; queued 2020-05-08; in service 2023-01-01; point of interconnection: 100kV at Laurel (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 392; Gas; 167.97 MW; Yellowstone County; withdrawn; queued 2020-09-08; in service 2023-12-31; point of interconnection: Billings Swtichyard (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Yellowstone Energy LP power station (L100000409222), Billings, Yellowstone County

- NWMT 130; Gas; 10 MW; Yellowstone County; withdrawn; queued 2010-12-08; in service 2012-06-30; point of interconnection: 100kV line near existing Hillcrest Tap (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 324; Gas+Battery; 200 MW; Yellowstone County; withdrawn; queued 2017-07-10; in service 2019-12-31; point of interconnection: Billings Steam Plant 100kV Switchyard (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 370; Gas; 175 MW; Yellowstone County; withdrawn; queued 2019-11-21; in service 2023-01-01; point of interconnection: 230kV at Billings Steam Plant Substation (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 392; Gas; 167.97 MW; Yellowstone County; withdrawn; queued 2020-09-08; in service 2023-12-31; point of interconnection: Billings Swtichyard (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

## Gas and oil entries that match no GEM plant (possible new plants or uprates)

- NWMT 103; Gas; 120 MW; Cascade County; withdrawn; queued 2009-02-10; in service 2011-05-01; point of interconnection: Great Falls 230kV Switchyard. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 170; Wind+Gas; 62.5 MW; Big Horn County; withdrawn; queued 2014-07-09; in service 2016-04-16; point of interconnection: NWE's 230kV Line-15 miles East of the South Huntley Substation, and 10 miles West of the Crossover Substation. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 173; Gas; 60 MW; Lewis And Clark County; withdrawn; queued 2014-09-26; in service 2014-11-01; point of interconnection: Secondary side of existing NWE transformer feeding the Training Support Facility. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 338; Gas; 127.5 MW; Sweet Grass County; withdrawn; queued 2018-01-08; in service 2019-12-31; point of interconnection: 230kV line near Big Timber Auto. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 352; Gas; 150 MW; Sweet Grass County; withdrawn; queued 2018-07-19; in service 2019-07-01; point of interconnection: 230kV between Stillwater Wind and Wilsall. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 441; Gas; 12 MW; Lewis And Clark County; active; queued 2023-01-25; in service 2023-12-31; point of interconnection: Helena Airport. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 464; Gas; 150 MW; Broadwater County; active; queued 2024-06-07; in service 2029-12-31; point of interconnection: Three Rivers Substation. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 465; Gas; 150 MW; Stillwater County; active; queued 2024-06-07; in service 2029-12-31; point of interconnection: Rapelje Substation. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 53; Gas; 277 MW; Cascade County; withdrawn; queued 2006-12-06; in service 2007-07-01; point of interconnection: Great Falls 230kV Switchyard. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 7; Gas; 280 MW; Cascade County; withdrawn; queued 2001-05-25; point of interconnection: Great Falls 230kV Switchyard. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- NWMT 94; Gas; 128 MW; Cascade County; withdrawn; queued 2008-07-16; in service 2010-06-01; point of interconnection: Great Falls 230kV Switchyard. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- WAPA GI-0102a; Gas; 14 MW; Valley County; withdrawn; queued 2001-05-02; point of interconnection: Whately. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

## Entries with fuel not shown (state's own transmission owner with the state blanked, a PJM entry with no fuel, or an SPP thermal entry with no fuel)

MISO blanks state, fuel, county and point of interconnection on its newest entries. Sizes of 100 MW or more are worth a look when the sweep reaches the plant's utility.

- MISO J4492; (not shown); 1200 MW; Active; queued 2026-09-11; in service 2030-07-01; point of interconnection: Coyote Switchyard - Center 345KV Switchyard 345.0kV; MONTANA-DAKOTA UTILITIES CO.MDU
- MISO R1000; (not shown); 103.1 MW; Morton County; Done; queued 2019-06-24; in service 2022-10-01; point of interconnection: R.M. Heskett Station; MONTANA-DAKOTA UTILITIES CO.
