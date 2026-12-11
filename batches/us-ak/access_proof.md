# Access proof: us-ak

Checked 2026-12-09T16:40:18. 18 of 18 sources proven; 0 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| aea | yes | curl | 200 | html | 46339 |  |
| ak-public-notices | yes | curl | 200 | html | 85398 |  |
| data-centers | yes | curl | 200 | html | 272457 |  |
| dec-applications | yes | cf_impersonate | 200 | html | 29858 |  |
| dec-documents | yes | cf_impersonate | 200 | html | 29858 |  |
| dec-notices | yes | cf_impersonate | 200 | html | 29858 |  |
| dec-permits | yes | cf_impersonate | 200 | html | 29858 |  |
| dnr-land-leases | yes | cf_clearance | 200 | html | 46392 |  |
| eia-860m | yes | curl | 200 | html | 93636 |  |
| epa-echo | yes | curl | 200 | json | 250 |  |
| irp-plans | yes | curl | 200 | html | 139933 |  |
| local-records | yes | curl | 200 | html | 11989 |  |
| queues-none | yes | curl | 200 | html | 139933 |  |
| rca-daily-filings | yes | disk_cache | 200 | html | 29600 |  |
| rca-dockets | yes | disk_cache | 200 | html | 92705 |  |
| rca-documents | yes | disk_cache | 200 | html | 40160 |  |
| rrc | yes | curl | 200 | html | 139933 |  |
| state-news | yes | curl | 200 | html | 214062 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
