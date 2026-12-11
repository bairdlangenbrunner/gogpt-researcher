# Access proof: us-ri

Checked 2026-12-10T13:04:28. 20 of 20 sources proven; 0 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| business-registry | yes | curl | 200 | html | 46602 |  |
| captive-lng | yes | curl | 200 | html | 115558 |  |
| data-centers | yes | cf_impersonate | 200 | html | 339620 |  |
| dem-air-notices | yes | cf_impersonate | 200 | html | 92528 |  |
| dem-eplover | yes | curl | 200 | html | 20125 |  |
| dem-events | yes | cf_impersonate | 200 | html | 81997 |  |
| dem-file-review | yes | cf_impersonate | 200 | html | 85456 |  |
| dem-major-source-list | yes | cf_impersonate | 200 | pdf | 31572 |  |
| dem-operating-permits | yes | cf_impersonate | 200 | html | 341802 |  |
| dem-preconstruction-permits | yes | cf_impersonate | 200 | html | 339620 |  |
| eia-860m | yes | curl | 200 | html | 93649 |  |
| epa-echo | yes | curl | 200 | json | 247 |  |
| irp-plans | yes | cf_impersonate | 200 | html | 101014 |  |
| irtt-public-queue | yes | direct_get, warm_cookie | 200 | html | 3670861 |  |
| local-planning-records | yes | curl | 200 | html | 415453 |  |
| market ISO-NE | yes | curl | 200 | html | 70514 |  |
| providence-legistar | yes | curl | 200 | html | 171992 |  |
| ripuc-dockets | yes | cf_impersonate | 200 | html | 512412 |  |
| ripuc-efsb | yes | cf_impersonate | 200 | html | 82022 |  |
| smithfield-planning-board | yes | cf_impersonate | 200 | html | 134319 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
