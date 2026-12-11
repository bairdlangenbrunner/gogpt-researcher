# Access proof: us-ma

Checked 2026-12-09T15:43:32. 10 of 11 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| business-registry | NO | curl | 302 | html | 0 | PERSON: The search is a form with a verification step. A person looks up each project company a lead names. |
| captive-lng | yes | curl | 200 | html | 115094 |  |
| data-centers | yes | cf_impersonate | 200 | html | 225545 |  |
| dpu-efsb-dockets | yes | curl | 200 | json | 16248313 |  |
| eia-860m | yes | curl | 200 | html | 93636 |  |
| epa-echo | yes | curl | 200 | json | 159 |  |
| irp-plans | yes | cf_impersonate | 200 | html | 240498 |  |
| local-planning-records | yes | curl | 200 | html | 1111880 |  |
| market ISO-NE | yes | curl | 200 | html | 70513 |  |
| massdep-notices | yes | cf_impersonate | 200 | html | 225545 |  |
| massdep-operating | yes | cf_impersonate | 200 | html | 265064 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
