# Access proof: us-mo

Checked 2026-12-10T13:11:05. 21 of 23 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| aeci-new-gas | yes | curl | 200 | html | 63535 |  |
| ameren-irp-2026 | yes | cf_clearance, pdf_via_ladder | 200 | pdf | 90493 |  |
| cu-irp | yes | curl | 200 | pdf | 1678596 |  |
| dnr-issued | yes | curl | 200 | html | 187755 |  |
| dnr-pending | yes | curl | 200 | html | 190310 |  |
| dnr-permit-page | yes | curl | 200 | pdf | 20216922 |  |
| dnr-public-notices | yes | curl | 200 | html | 122678 |  |
| efis-cases | yes | cf_clearance | 200 | html | 107718 |  |
| efis-docket | yes | cf_clearance | 200 | html | 96544 |  |
| efis-filed-pdf | yes | cf_clearance | 200 | pdf | 646732 |  |
| epa-echo | yes | curl | 200 | json | 257 |  |
| evergy-irp-page | yes | curl | 200 | html | 26542 |  |
| irp-plans | yes | cf_clearance | 200 | html | 96544 |  |
| jeffco-data-center | yes | curl | 200 | html | 102805 |  |
| kcbpu-irp | yes | curl | 200 | html | 210925 |  |
| local-agenda-center | yes | curl | 200 | html | 517689 |  |
| local-civicclerk-api | yes | curl | 200 | json | 4170 |  |
| local-legistar-api | NO | cf_impersonate | 200 | json | 1528 | not JSON: the body does not parse |
| local-planning-records | yes | curl | 200 | html | 441240 |  |
| mjmeuc-site | NO | curl | 000 | html | 0 | PERSON: mjmeuc.com did not answer. A person opens it from a browser, or reads the same projects on the MPUA pages above and in the Department of Natural Resources permit lists, which cover Marshall, Hannibal and Fulton. |
| mpua-building-mo-power | yes | cf_impersonate | 200 | html | 33174 |  |
| queues-miso | yes | curl | 200 | html | 48954 |  |
| queues-spp | yes | curl | 200 | html | 772992 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
