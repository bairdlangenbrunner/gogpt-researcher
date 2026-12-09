# Access proof: us-nj

Checked 2026-12-09T15:46:52. 16 of 17 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| bpu-dockets | yes | cf_clearance | 200 | html | 12969 |  |
| bpu-resource-adequacy | yes | cf_clearance | 200 | pdf | 1158616 |  |
| business-registry | yes | curl | 200 | html | 11578 |  |
| captive-lng-sheet | yes | curl | 200 | html | 48302 |  |
| data-centers | yes | cf_clearance | 200 | html | 57487 |  |
| echo | yes | curl | 200 | json | 259 |  |
| eia-860m | yes | curl | 200 | html | 93636 |  |
| industrial-cogeneration | yes | curl | 200 | html | 93636 |  |
| irp-plans | yes | cf_clearance | 200 | html | 16509 |  |
| local-records | NO | curl | 000 | html | 0 | PERSON: Woodbridge, Kearny, Linden, Newark, West Deptford, Pennsville, Burlington, Elmwood Park and the Gloucester County planning board post agendas only in a viewer or on pages that refuse a script. A person opens each (addresses in the harvest file's not scripted list) and searches the last two years of agendas for a plant, data center, generator, turbine or cogeneration. |
| njdep-dataminer | yes | cf_clearance | 200 | html | 31682 |  |
| njdep-notices | yes | disk_cache | 200 | html | 521 |  |
| njdep-registry | yes | cf_clearance | 200 | json | 2126 |  |
| pinelands-highlands | yes | cf_clearance | 200 | html | 65215 |  |
| pjm-deactivations | yes | curl | 200 | html | 47633 |  |
| queues-pjm | yes | curl | 200 | html | 43042 |  |
| state-news | yes | curl | 200 | html | 50885 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
