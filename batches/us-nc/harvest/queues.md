# North Carolina interconnection queues, gas and oil (2026-12-10)

A queue entry is a lead, not proof that a plant exists or will be built. The queue file or page below is the citation.

## Sources

- PJM serial queue (A01 through AJ1): open XML https://www.pjm.com/pjmfiles/media/planning/queues-data/PlanningQueues.xml, plain GET; 0 North Carolina gas, oil or thermal-unknown entries (https://www.pjm.com/planning/service-requests/serial-service-request-status)
- PJM cycle queue (Transition Cycle 1 and 2, Cycle 1): open XML posted to https://www.pjm.com/m/ProjectTransition/GenerateXMLTransitionProjectsAll with an empty grid filter; 0 North Carolina gas, oil or thermal-unknown entries (https://www.pjm.com/planning/m/cycle-service-request-status)
- DUKE queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 409 North Carolina requests in the Duke queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)
- TVA queue, read from the Berkeley Lab Queued Up file: open workbook https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx, tab "03. Complete Queue Data", plain GET; 38201 requests in the file, 1 North Carolina requests in the TVA queue; newest queue date in the file 2025-12-24, so requests filed after that are missing (https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx)

## Completeness

- PJM serial queue (A01 through AJ1): 9263 rows read, 213 for the state, 0 gas or oil, 0 fuel not shown
- PJM cycle queue (Transition Cycle 1 and 2, Cycle 1): 1792 rows read, 54 for the state, 0 gas or oil, 0 fuel not shown
- DUKE queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 409 for the state, 97 gas or oil, 25 fuel not shown
- TVA queue, read from the Berkeley Lab Queued Up file: 38201 rows read, 1 for the state, 0 gas or oil, 1 fuel not shown

Requests to answer in coverage.json under `queues`: 33.

- DUKE 899759
- DUKE 960889
- DUKE 961188
- DUKE 961210
- DUKE 977564
- DUKE 977565
- DUKE 977726
- DUKE 977731
- DUKE 899771
- DUKE 958347
- DUKE 958348
- DUKE 977263
- DUKE 977298
- DUKE 977328
- DUKE 977444
- DUKE 977454
- DUKE 977773
- DUKE PP00035
- DUKE PP00036
- DUKE PP00037
- DUKE PP00038
- DUKE PP00040
- DUKE PP00041
- DUKE PP00042
- DUKE PP00043
- DUKE PP00044
- DUKE PP00045
- DUKE PP00046
- DUKE PP00047
- DUKE PP00048
- DUKE PP00049
- DUKE PP00050
- DUKE PP00051

## Matched to GEM plants

### Anson County generation facility (L100000402128), Lilesville, Anson County

- DUKE 977444; Gas; 495 MW; Anson County; active; queued 2025-06-24; point of interconnection: Lilesville 230KV Switching Station (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 977454; Gas; 990 MW; Anson County; active; queued 2025-06-24; point of interconnection: Lilesville 230KV Switching Station (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Asheville Plant (L100000104071), Skyland, Buncombe County

- DUKE 8597; Gas; 280 MW; Buncombe County; operational; queued 2015-12-15; in service 2019-12-27; point of interconnection: Asheville Energy Complex 115 kV Switchyard; Asheville Plant; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 8598; Gas; 280 MW; Buncombe County; operational; queued 2015-12-15; in service 2019-12-27; point of interconnection: Asheville Energy Complex 230 kV Switchyard; Asheville Plant; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 8599; Gas; 470 MW; Buncombe County; withdrawn; queued 2015-05-18; point of interconnection: Asheville Energy Complex 115 kV Switchyard; Asheville Plant; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 8600; Gas; 280 MW; Buncombe County; withdrawn; queued 2015-05-18; point of interconnection: Asheville Energy Complex 230 kV Switchyard; Asheville Plant; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 900843; Gas; 19.9 MW; Buncombe County; active; queued 2023-06-27; in service 2025-04-01; point of interconnection: Asheville Plant Station 115 kV; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 900845; Gas; 19.9 MW; Buncombe County; active; queued 2023-06-27; in service 2025-04-01; point of interconnection: Asheville Plant Station 230 kV; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957688; Gas; 5 MW; Buncombe County; active; queued 2024-06-20; point of interconnection: Asheville Plant Substation 115kV; Duke Energy Progress LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957691; Gas; 5 MW; Buncombe County; active; queued 2024-06-20; point of interconnection: Asheville Plant Substation 115kV; Duke Energy Progress LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00019; Gas; 5 MW; Buncombe County; active; queued 2025-04-01; in service 2026-11-22; point of interconnection: Asheville (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00020; Gas; 5 MW; Buncombe County; active; queued 2025-04-01; in service 2027-05-30; point of interconnection: Asheville (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Belews Creek Combustion Turbine power station (L100001080696), , Rockingham County

- DUKE 957437; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957447; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957509; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957510; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957511; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Buck Steam Station (L100000104073), Spencer, Rowan County

- DUKE 17301; Gas; 1235 MW; Rowan County; withdrawn; queued 2017-09-01; in service 2029-10-01; point of interconnection: Buck (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 63826; Gas; 692 MW; Rowan County; withdrawn; queued 2020-01-15; point of interconnection: Woodleaf 500kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 956971; Gas; 28 MW; Rowan County; active; queued 2024-06-11; point of interconnection: BUCK CTCC STA YARD 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 960889; Gas; 455 MW; Rowan County; active; queued 2024-06-20; point of interconnection: Buck Steam Switchyard 100 kV (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 977563; Gas; 703 MW; Rowan County; withdrawn; queued 2025-06-24 (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 977726; Gas; 1620 MW; Rowan County; active; queued 2025-06-30; point of interconnection: Woodleaf SW STA (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Butler-Warner generation plant (L100000401946), Fayetteville, Cumberland County

- DUKE 132808; Diesel; 38 MW; Cumberland County; withdrawn; queued 2020-09-21; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 24735; Gas; 1235 MW; Cumberland County; withdrawn; queued 2016-12-12; point of interconnection: Cumberland 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 24745; Gas; 1235 MW; Cumberland County; withdrawn; queued 2016-12-12; point of interconnection: Cumberland 500 kV; Duke Energy Progress - Cumberland South - 500 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Cleveland County generating facility (L100000402282), Kings Mountain, Cleveland County

- DUKE 977564; Gas; 810 MW; Cleveland County; active; queued 2025-06-24 (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 977565; Gas; 88.4 MW; Cleveland County; active; queued 2025-06-24 (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Dan River Steam Station (L100000104076), Eden, Rockingham County

- DUKE 956974; Gas; 28 MW; Rockingham County; active; queued 2024-06-11; point of interconnection: Dan River CTCC Station 100 kV (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957437; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957447; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957509; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957510; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957511; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Davie-Davidson Combined-Cycle Project (L100001080698), Lexinton, Davidson County

- DUKE 567758; Gas; 500 MW; Davidson County; withdrawn; queued 2022-06-27; point of interconnection: Tyro 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 73054; Gas; 1503 MW; Davidson County; withdrawn; queued 2019-07-15; point of interconnection: Tyro BL/WH 230kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 977731; Gas; 1394.93 MW; Davidson County; active; queued 2025-06-25; point of interconnection: Tyro Bl/Wh 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Duke Energy 2025 IRP CC power station 6 (L100001083364), ,  County

No queue entry matched.

### Fayetteville NetZero Data Center power station (L100001080717), Fayetteville,  County

No queue entry matched.

### Gastonia Energy Center (L100001080712), Gastonia,  County

No queue entry matched.

### Google Lenoir Data Center power station (L100001083380), Lenoir, Caldwell County

No queue entry matched.

### Hamlet Generating Facility (L100000402129), Hamlet, Richmond County

- DUKE 25667; Gas; 32 MW; Richmond County; operational; queued 2012-01-30; in service 2012-11-01; point of interconnection: Richmond Plant 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 63790; Gas; 18 MW; Richmond County; operational; queued 2020-01-20; in service 2022-12-30; point of interconnection: Richmond 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64646; Gas; 22 MW; Richmond County; operational; queued 2020-01-20; in service 2022-12-30; point of interconnection: Richmond 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64734; Gas; 20 MW; Richmond County; operational; queued 2020-01-20; in service 2023-12-31; point of interconnection: Richmond 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64750; Gas; 21 MW; Richmond County; operational; queued 2020-01-20; in service 2023-12-31; point of interconnection: Richmond 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64758; Gas; 20 MW; Richmond County; operational; queued 2020-01-20; in service 2023-12-31; point of interconnection: Richmond 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00013; Gas; 46.8 MW; Richmond County; active; queued 2025-04-01; in service 2025-11-12; point of interconnection: Smith (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00014; Gas; 35 MW; Richmond County; active; queued 2025-04-01; in service 2026-05-23; point of interconnection: Smith (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### James E. Rogers Energy Complex (L100000104075), Cliffside, Cleveland County

- DUKE 977564; Gas; 810 MW; Cleveland County; active; queued 2025-06-24 (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 977565; Gas; 88.4 MW; Cleveland County; active; queued 2025-06-24 (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Kings Mountain energy center (L100000402150), Kings Mountain, Cleveland County

- DUKE 977564; Gas; 810 MW; Cleveland County; active; queued 2025-06-24 (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 977565; Gas; 88.4 MW; Cleveland County; active; queued 2025-06-24 (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Kingsboro NetZero Data Center power station (L100001080716), Rocky Mount, Edgecombe County

No queue entry matched.

### L V Sutton Combined Cycle power station (L100000401883), Wilmington, New Hanover County

- DUKE 4903; Gas; 104 MW; Brunswick County; operational; queued 2014-10-27; in service 2017-06-30; point of interconnection: Sutton Plant; Sutton CT (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957670; Gas; 8 MW; New Hanover County; active; queued 2024-06-24; point of interconnection: Sutton Plant Substation 115kV; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957687; Gas; 8 MW; New Hanover County; active; queued 2024-06-24; point of interconnection: Sutton Plant Substation 115kV; Duke Energy Progress LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957709; Gas; 8 MW; New Hanover County; active; queued 2024-06-10; point of interconnection: Sutton Plant Substation 115kV; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957712; Gas; 17 MW; New Hanover County; active; queued 2024-06-10; point of interconnection: Sutton Plant Substation 230kV; Duke Energy Progress LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00015; Gas; 8 MW; New Hanover County; active; queued 2025-04-01; in service 2026-10-23; point of interconnection: Sutton (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00016; Gas; 17 MW; New Hanover County; active; queued 2025-04-01; in service 2026-10-23; point of interconnection: Sutton (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00024; Gas; 8 MW; New Hanover County; active; queued 2025-04-01; in service 2029-01-01; point of interconnection: Sutton (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00025; Gas; 8 MW; New Hanover County; active; queued 2025-04-01; in service 2029-01-01; point of interconnection: Sutton (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Lee Steam Plant (L100000104080), Goldsboro, Wayne County

- DUKE 63806; Gas; 12 MW; Wayne County; withdrawn; queued 2020-01-20; point of interconnection: Lee 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64626; Gas; 14 MW; Wayne County; withdrawn; queued 2020-01-20; point of interconnection: Lee 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64628; Gas; 16 MW; Wayne County; withdrawn; queued 2020-01-20; point of interconnection: Lee 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 899581; Gas; 20 MW; Wayne County; active; queued 2023-06-28; point of interconnection: Lee Substation 115 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 904269; Gas; 26 MW; Wayne County; active; queued 2023-06-28; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00011; Gas; 20 MW; Wayne County; active; queued 2025-04-01; in service 2025-11-20; point of interconnection: HF Lee (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00012; Gas; 26 MW; Wayne County; active; queued 2025-04-01; in service 2025-11-20; point of interconnection: HF Lee (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP999999; Other; 72 MW; Wayne County; withdrawn; queued 2025-06-30; in service 2029-12-01; point of interconnection: Goldsboro - Kinston Dupont 115 (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Lincoln Combustion power station (L100000401861), Stanley, Lincoln County

No queue entry matched.

### Marshall Steam Station (L100000104082), Terrell, Catawba County

- DUKE 191136; Gas; 920 MW; Catawba County; withdrawn; queued 2021-08-13 (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 899759; Gas; 136 MW; Catawba County; active; queued 2023-06-28; in service 2028-08-31; point of interconnection: Marshall Steam Station 230KV Switchyard (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### New Hill Digital Campus power station (L100001083381), New Hill, Wake County

- DUKE 17238; Gas; 1235 MW; Wake County; withdrawn; queued 2017-08-08; point of interconnection: Harris 230kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 30612; Gas; 1350 MW; Wake County; withdrawn; queued 2019-02-12; point of interconnection: Harris 230kV; Harris 230kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 897221; Diesel; 9 MW; Wake County; withdrawn; queued 2023-06-27; point of interconnection: Holly Springs Utley Creek 230 kV Substation (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 897777; Diesel; 2 MW; Wake County; active; queued 2023-06-27; in service 2025-11-06 (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Reidsville energy center (L100000402425), Reidsville, Rockingham County

- DUKE 957437; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957447; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957509; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957510; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957511; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Rockingham County CT Station (L100000401863), Reidsville, Rockingham County

- DUKE 957437; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957447; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957509; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957510; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957511; Gas; 33 MW; Rockingham County; active; queued 2024-06-20; point of interconnection: Ernest SW Station 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Rosemary Power Station (L100000409223), Roanoke Rapids, Halifax County

No queue entry matched.

### Rowan power station (L100000402288), Salisbury, Rowan County

- DUKE 17301; Gas; 1235 MW; Rowan County; withdrawn; queued 2017-09-01; in service 2029-10-01; point of interconnection: Buck (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 63826; Gas; 692 MW; Rowan County; withdrawn; queued 2020-01-15; point of interconnection: Woodleaf 500kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 956971; Gas; 28 MW; Rowan County; active; queued 2024-06-11; point of interconnection: BUCK CTCC STA YARD 230 kV (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 977563; Gas; 703 MW; Rowan County; withdrawn; queued 2025-06-24 (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 977726; Gas; 1620 MW; Rowan County; active; queued 2025-06-30; point of interconnection: Woodleaf SW STA (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Roxboro Steam Plant (L100000104086), Roxboro, Person County

- DUKE 113970; Gas; 1350 MW; Person County; withdrawn; queued 2020-03-25; point of interconnection: Person 500 kV substation; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 33170; Gas; 1350 MW; Person County; withdrawn; queued 2019-03-26; point of interconnection: Mayo 500 kV substation; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 33182; Gas; 602 MW; Person County; withdrawn; queued 2019-03-26; point of interconnection: Mayo 500 kV substation; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 43466; Gas; 1350 MW; Person County; withdrawn; queued 2019-08-26; point of interconnection: Roxboro 230 kV substation; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 43484; Gas; 1350 MW; Person County; withdrawn; queued 2019-08-26; point of interconnection: Roxboro 230 kV substation; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 43498; Gas; 1350 MW; Person County; withdrawn; queued 2019-08-26; point of interconnection: Person 500 kV substation; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 43510; Gas; 1350 MW; Person County; withdrawn; queued 2019-08-26; point of interconnection: Person 500 kV substation; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 72278; Gas; 1350 MW; Person County; withdrawn; queued 2020-03-25; point of interconnection: Roxboro 230 kV substation; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 899771; Gas; 313 MW; Person County; active; queued 2023-06-28; point of interconnection: Roxboro Steam Station 230 kV Switchyard; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 958347; Gas; 1455 MW; Person County; active; queued 2024-06-19; point of interconnection: Person 500kV Station - 230kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 958348; Gas; 89 MW; Person County; active; queued 2024-06-19; point of interconnection: Roxboro Steam Station 230 kV Switchyard; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Sherwood H Smith Jr energy complex (L100000401885), Hamlet, Richmond County

- DUKE 25667; Gas; 32 MW; Richmond County; operational; queued 2012-01-30; in service 2012-11-01; point of interconnection: Richmond Plant 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 63790; Gas; 18 MW; Richmond County; operational; queued 2020-01-20; in service 2022-12-30; point of interconnection: Richmond 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64646; Gas; 22 MW; Richmond County; operational; queued 2020-01-20; in service 2022-12-30; point of interconnection: Richmond 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64734; Gas; 20 MW; Richmond County; operational; queued 2020-01-20; in service 2023-12-31; point of interconnection: Richmond 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64750; Gas; 21 MW; Richmond County; operational; queued 2020-01-20; in service 2023-12-31; point of interconnection: Richmond 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64758; Gas; 20 MW; Richmond County; operational; queued 2020-01-20; in service 2023-12-31; point of interconnection: Richmond 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 899591; Gas; 46.75 MW; Richmond County; active; queued 2023-06-28; point of interconnection: Richmond County Plant 230 kV; Duke Energy Progress, LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957700; Gas; 35 MW; Richmond County; active; queued 2024-06-10; point of interconnection: Richmond County Plant Substation 230kV; Duke Energy Progress LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 977773; Gas; 260 MW; Richmond County; active; queued 2025-06-26; point of interconnection: Richmond County Plant Substation 230kV (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00013; Gas; 46.8 MW; Richmond County; active; queued 2025-04-01; in service 2025-11-12; point of interconnection: Smith (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00014; Gas; 35 MW; Richmond County; active; queued 2025-04-01; in service 2026-05-23; point of interconnection: Smith (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

### Tarboro NetZero Data Center power station (L100001080720), Tarboro, Edgecombe County

No queue entry matched.

### Wayne County power station (L100000401886), Goldsboro, Wayne County

- DUKE 63806; Gas; 12 MW; Wayne County; withdrawn; queued 2020-01-20; point of interconnection: Lee 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64626; Gas; 14 MW; Wayne County; withdrawn; queued 2020-01-20; point of interconnection: Lee 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 64628; Gas; 16 MW; Wayne County; withdrawn; queued 2020-01-20; point of interconnection: Lee 230 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 899581; Gas; 20 MW; Wayne County; active; queued 2023-06-28; point of interconnection: Lee Substation 115 kV; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 904269; Gas; 26 MW; Wayne County; active; queued 2023-06-28; Duke Energy Progress, LLC (same county, gas or oil, check it is this plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957692; Gas; 5 MW; Wayne County; active; queued 2024-06-21; point of interconnection: Wayne County Plant Substation 230kV; Duke Energy Progress LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957693; Gas; 5 MW; Wayne County; active; queued 2024-06-21; point of interconnection: Wayne County Plant Substation 230kV; Duke Energy Progress LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957694; Gas; 10 MW; Wayne County; active; queued 2024-06-21; point of interconnection: Wayne County Plant Substation 230kV; Duke Energy Progress LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957695; Gas; 10 MW; Wayne County; active; queued 2024-06-21; point of interconnection: Wayne County Plant Substation 230kV; Duke Energy Progress LLC (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 957699; Gas; 10 MW; Wayne County; active; queued 2024-06-21; point of interconnection: Wayne County Plant Substation 230kV; Duke Energy Progress, LLC. (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00017; Gas; 10 MW; Wayne County; active; queued 2025-04-01; in service 2026-04-11; point of interconnection: Wayne County (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00018; Gas; 10 MW; Wayne County; active; queued 2025-04-01; in service 2026-10-10; point of interconnection: Wayne County (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00021; Gas; 5 MW; Wayne County; active; queued 2025-04-01; in service 2028-04-08; point of interconnection: Wayne County (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00022; Gas; 5 MW; Wayne County; active; queued 2025-04-01; in service 2028-10-14; point of interconnection: Wayne County (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE PP00023; Gas; 5 MW; Wayne County; active; queued 2025-04-01; in service 2029-04-07; point of interconnection: Wayne County (point of interconnection or name matches the plant). Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

## Gas and oil entries that match no GEM plant (possible new plants or uprates)

- DUKE 138414; Gas; 348 MW; Gaston County; withdrawn; queued 2020-10-22; point of interconnection: Sampson 230 kV. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 31964; Gas; 803 MW; Wilson County; withdrawn; queued 2019-02-28; point of interconnection: Wilson 230 kV Sub; Duke Energy Progress, LLC. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 31968; Gas; 602 MW; Johnston County; withdrawn; queued 2019-02-28; point of interconnection: Selma Substation; Duke Energy Progress, LLC. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 40614; Gas; 223.5 MW; Chatham County; withdrawn; queued 2012-07-18; Duke Energy Progress, LLC. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 41114; Gas; 223.5 MW; Chatham County; withdrawn; queued 2012-07-18; Duke Energy Progress, LLC. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 41118; Gas; 260 MW; Chatham County; withdrawn; queued 2012-07-18; Duke Energy Progress, LLC. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 897247; Diesel; 30.5 MW; Johnston County; active; queued 2023-06-27; in service 2026-05-01; point of interconnection: Glen Laurel Industrial 230 kV Substation. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 897773; Diesel; 10 MW; Johnston County; active; queued 2023-06-27; in service 2026-05-01; point of interconnection: Glen Laurel Industrial 230 kV Substation. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 956754; Gas; 940 MW; Stokes County; withdrawn; queued 2024-06-20. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 961188; Gas; 455 MW; Stokes County; active; queued 2024-06-20. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx
- DUKE 961210; Gas; 455 MW; Stokes County; active; queued 2024-06-20. Citation: https://emp.lbl.gov/sites/default/files/2026-05/LBNL_Ix_Queue_Data_File_thru2025.xlsx

## Entries with fuel not shown (state's own transmission owner with the state blanked, a PJM entry with no fuel, or an SPP thermal entry with no fuel)

MISO blanks state, fuel, county and point of interconnection on its newest entries. Sizes of 100 MW or more are worth a look when the sweep reaches the plant's utility.

- DUKE 977298; Other; 300 MW; Wake County; active; queued 2025-06-23; point of interconnection: HARRIS PLANT - RTP 230KV
- DUKE PP00041; Other; 300 MW; Wake County; active; queued 2025-08-04; in service 2030-08-15; point of interconnection: Harris Plant - RTP 230
- DUKE PP00046; Other; 275 MW; Richmond County; active; queued 2025-08-12; in service 2029-01-01; point of interconnection: LAURINBURG - RICHMOND 230
- DUKE 977328; Other; 199 MW; Robeson County; active; queued 2025-06-23; point of interconnection: Weatherspoon Plant 230V
- DUKE PP00047; Other; 199 MW; Robeson County; active; queued 2025-08-29; in service 2030-01-31; point of interconnection: (blank)
- DUKE PP00048; Other; 199 MW; Onslow County; active; queued 2025-08-29; in service 2030-03-15; point of interconnection: Grants Creek Substation
- DUKE PP00049; Other; 199 MW; Onslow County; active; queued 2025-08-29; in service 2030-03-15; point of interconnection: Grants Creek Substation
- DUKE 977263; Other; 150 MW; Durham County; active; queued 2025-06-23; point of interconnection: Durham 500KV Substation - 230kV
- DUKE PP00040; Other; 150 MW; Durham County; active; queued 2025-08-04; in service 2030-06-28; point of interconnection: Durham 500/230
- DUKE PP00032; Other; 100 MW; Wake County; withdrawn; queued 2025-06-06; in service 2028-01-15; point of interconnection: Harris - Wake 230
- DUKE PP00035; Other; 80 MW; Wilson County; active; queued 2025-06-30; in service 2029-12-01; point of interconnection: Greenville - Wilson 230
- DUKE PP00042; Other; 80 MW; Granville County; active; queued 2025-06-30; in service 2027-12-15; point of interconnection: Henderson - Person 230
- DUKE PP00043; Other; 80 MW; Jones County; active; queued 2025-08-22; in service 2029-12-13; point of interconnection: Havelock - New Bern 230
- DUKE PP00044; Other; 80 MW; Duplin County; active; queued 2025-08-22; in service 2029-12-13; point of interconnection: Clinton - Mt Olive 115
- DUKE PP00051; Other; 80 MW; Duplin County; active; queued 2025-08-19; in service 2029-02-28; point of interconnection: Tri-County EMC Mt Olive POD 115 Tap Line
- DUKE PP999999; Other; 72 MW; Wayne County; withdrawn; queued 2025-06-30; in service 2029-12-01; point of interconnection: Goldsboro - Kinston Dupont 115
- DUKE PP00036; Other; 70 MW; Robeson County; active; queued 2025-07-17; in service 2028-09-01; point of interconnection: Weatherspoon - Fayetteville 230
- DUKE PP00045; Other; 70 MW; Lenoir County; active; queued 2025-08-22; in service 2029-12-13; point of interconnection: Lee - Wommack 230
- DUKE PP00037; Other; 67 MW; Wayne County; active; queued 2025-07-30; in service 2029-01-15; point of interconnection: (blank)
- DUKE PP00050; Other; 65 MW; Cumberland County; active; queued 2025-09-12; in service 2029-01-01; point of interconnection: Clinton - Vander 115
- DUKE PP00038; Other; 50 MW; Nash County; active; queued 2025-07-25; in service 2029-04-30; point of interconnection: Spring Hope 115 Switching Station
