# Access proof: us-de

Checked 2026-12-09T15:48:33. 14 of 14 sources proven; 0 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| business-registry | yes | curl | 200 | html | 48034 |  |
| captive-lng-sheet | yes | curl | 200 | html | 48302 |  |
| county-land-use | yes | cf_impersonate | 200 | html | 991871 |  |
| data-centers | yes | curl | 200 | html | 63625 |  |
| depsc-delafile | yes | curl | 200 | html | 83083 |  |
| depsc-electric-page | yes | curl | 200 | html | 106326 |  |
| dnrec-notices | yes | curl | 200 | json | 120 |  |
| dnrec-permit-record | yes | curl | 200 | html | 80673 |  |
| echo | yes | curl | 200 | json | 258 |  |
| eia-860m | yes | curl | 200 | html | 93636 |  |
| industrial-cogeneration | yes | curl | 200 | html | 93636 |  |
| irp-plans | yes | pdf_ocr | 200 | pdf | 14843051 |  |
| queues-pjm | yes | curl | 200 | html | 43067 |  |
| state-news | yes | curl | 200 | html | 311479 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
