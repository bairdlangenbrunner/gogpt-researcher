# Access proof: us-nv

Checked 2026-12-09T17:14:19. 13 of 13 sources proven; 0 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| clark-air-atos | yes | curl | 200 | html | 168810 |  |
| clark-air-title-v | yes | curl | 200 | html | 23445 |  |
| epa-echo | yes | curl | 200 | json | 255 |  |
| irp-plans | yes | curl | 200 | html | 43524 |  |
| local-planning-records | yes | curl | 200 | html | 255415 |  |
| ndep-notices | yes | rate_limit_wait | 200 | html | 94817 |  |
| ndep-onbase-air | yes | direct_post | 200 | json | 2624 |  |
| nve-2026-irp-volume | yes | curl | 200 | pdf | 13949834 |  |
| puc-filed-pdf | yes | pdf_ocr, pdf_via_ladder | 200 | pdf | 38126 |  |
| puc-onbase-dockets | yes | direct_post | 200 | json | 2283 |  |
| queues-lbnl | yes | cf_impersonate | 200 | html | 50757 |  |
| queues-nvenergy | yes | curl | 200 | html | 26777 |  |
| washoe-air-nnph | yes | curl | 200 | html | 39290 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
