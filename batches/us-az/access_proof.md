# Access proof: us-az

Checked 2026-12-01T10:38:56. 12 of 15 sources proven; 3 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| acc-docket-search | yes | curl | 200 | json | 79048 |  |
| acc-ecorp | NO | curl | 200 | html | 47246 | PERSON: A person opens ecorp.azcc.gov in a browser, solves the CAPTCHA and searches the project company name for its members and filing date. No script solves a CAPTCHA. |
| acc-filed-pdf | yes | curl | 200 | pdf | 195481 |  |
| adeq-azurite | yes | cf_impersonate | 200 | html | 37 |  |
| adeq-megasearch | yes | cf_impersonate, cf_clearance | 200 | html | 77715 |  |
| adeq-nodes | NO | cf_impersonate | 404 | html | 34651 | PERSON: A few ADEQ pages (for example air.azdeq.gov/node/11263) answer Access Denied to every script route. A person opens them in a browser and saves the permit PDF for any plant the batch names. |
| adeq-notices | yes | cf_impersonate | 200 | html | 50355 |  |
| epa-echo | yes | curl | 200 | json | 158334 |  |
| irp-plans | yes | curl | 200 | html | 54760 |  |
| local-planning-records | yes | cf_impersonate | 200 | html | 317070 |  |
| maricopa-air | yes | curl | 200 | html | 209685 |  |
| pima-air | yes | disk_cache | 200 | html | 1202233 |  |
| pinal-air | yes | cf_impersonate | 200 | html | 96170 |  |
| queues-lbnl | yes | cf_impersonate | 200 | html | 50600 |  |
| queues-oati | NO | curl | 000 | html | 0 | PERSON: The OATI OASIS pages need a browser session. A person opens each utility's generator interconnection queue page and compares it with the LBNL list. |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
