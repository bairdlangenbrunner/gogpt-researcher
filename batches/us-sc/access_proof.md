# Access proof: us-sc

Checked 2026-12-10T09:30:35. 30 of 33 sources proven; 3 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| cepc | yes | curl | 200 | html | 199731 |  |
| desc-oasis | NO | insecure_tls | 200 | html | 444 | PERSON: Framed OATI application with no public file. A person opens the queue in a browser and exports it, or asks Dominion Energy South Carolina. The Berkeley Lab workbook covers requests through 2025. |
| dominion-sc | yes | curl | 200 | html | 194327 |  |
| duke-crp | yes | curl | 200 | html | 943698 |  |
| duke-oasis | NO | insecure_tls | 200 | html | 443 | PERSON: The OASIS page is a framed OATI application with the queue behind a script session and no public file (the same wall North Carolina found: oasis.oati.com/DUK answers a 455 byte stub). A person opens the queue in a browser and exports it, or asks Duke. The Berkeley Lab workbook covers requests through 2025. |
| duke-sc-irp-update | yes | curl | 200 | pdf | 16560455 |  |
| eia-860m | yes | curl | 200 | html | 93636 |  |
| epa-echo-air-sc | yes | curl | 200 | json | 256 |  |
| lbnl-queued-up | yes | cf_impersonate | 200 | html | 50757 |  |
| local-anderson | yes | curl | 200 | html | 844403 |  |
| local-berkeley | yes | cf_impersonate | 200 | html | 10857 |  |
| local-colleton | yes | curl | 200 | html | 117622 |  |
| local-records | yes | curl | 200 | json | 3184 |  |
| pmpa | yes | curl | 200 | html | 141696 |  |
| psc-dms | yes | curl | 200 | html | 31411 |  |
| psc-dms-anderson | yes | curl | 200 | html | 274416 |  |
| psc-dms-attachment | yes | curl | 200 | pdf | 521655 |  |
| psc-dms-canadys | yes | curl | 200 | html | 682687 |  |
| psc-ors | yes | curl | 200 | html | 127116 |  |
| santee-board | yes | curl | 200 | html | 49340 |  |
| santee-canadys | yes | curl | 200 | html | 31150 |  |
| santee-generation-projects | yes | curl | 200 | html | 53718 |  |
| santee-irp | yes | curl | 200 | html | 51942 |  |
| santee-irp-pdf | yes | curl | 200 | pdf | 4433162 |  |
| santee-oasis | NO | insecure_tls | 404 | html | 1245 | PERSON: The OATI provider code is not confirmed: oasis.oati.com/SCPA answers 404 on 2026-12-10 and Santee Cooper's transmission page names no queue address. A person asks Santee Cooper transmission planning for its interconnection queue posting address and export. The Berkeley Lab workbook (entity S-C) covers requests through 2025. |
| sc-news | yes | curl | 200 | html | 211728 |  |
| scdes-decision-pdf | yes | curl | 200 | pdf | 207996 |  |
| scdes-decisions | yes | curl | 200 | html | 418131 |  |
| scdes-epermitting-notices | yes | curl | 200 | json | 654321 |  |
| scdes-epermitting-search | yes | curl | 200 | html | 53851 |  |
| scdes-nsite-explorer | yes | curl | 200 | html | 1222 |  |
| scdes-public-notices-map | yes | curl | 200 | html | 56371 |  |
| scdes-tracker | yes | curl | 200 | html | 14375 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
