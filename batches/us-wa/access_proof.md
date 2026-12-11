# Access proof: us-wa

Checked 2026-12-10T13:28:24. 27 of 28 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| benton-noc | yes | curl | 200 | html | 119755 |  |
| bpa-queue | yes | office, pdf_via_ladder | 200 | html | 284972 |  |
| data-centers | yes | curl | 200 | html | 67408 |  |
| ecology-comment-notices | yes | curl | 200 | html | 58953 |  |
| ecology-datacenters | yes | curl | 200 | html | 67408 |  |
| ecology-facilitysite | yes | curl | 200 | html | 195346 |  |
| efsec-documents | yes | curl | 200 | html | 278413 |  |
| eia-860m | yes | curl | 200 | html | 93649 |  |
| epa-echo | yes | curl | 200 | json | 254 |  |
| irp-plans | yes | curl | 200 | html | 91173 |  |
| local-planning-records | yes | curl | 200 | html | 102365 |  |
| nwcaa-permits | yes | curl | 200 | html | 437679 |  |
| nwcaa-public-notices | yes | curl | 200 | html | 454394 |  |
| orcaa-notices | yes | curl | 200 | html | 118267 |  |
| pscaa-new-projects | yes | curl | 200 | html | 101495 |  |
| pscaa-open-comment | yes | curl | 200 | html | 92002 |  |
| pscaa-title-v | yes | curl | 200 | html | 95731 |  |
| queues-avista-pacificorp-oasis | NO | insecure_tls | 200 | html | 444 | PERSON: Both OASIS sites are script shells that load their queue tables only in a browser. A person opens each in a browser and exports the queue table. The Berkeley Lab file covers both through 2025-12-24 (Avista 143 Washington rows, PacifiCorp 96). No script signs in. |
| queues-lbnl | yes | cf_impersonate | 200 | html | 50765 |  |
| queues-pse-oasis | yes | curl | 200 | html | 131199 |  |
| queues-scl | yes | curl | 200 | pdf | 96359 |  |
| spokane-permits | yes | curl | 200 | html | 85463 |  |
| state-news | yes | curl | 200 | html | 167960 |  |
| swcaa-adp | yes | direct_get, warm_cookie | 200 | html | 501067 |  |
| swcaa-comments | yes | curl | 200 | html | 48244 |  |
| utc-dockets | yes | curl | 200 | html | 290368 |  |
| utc-filings | yes | curl | 200 | html | 196848 |  |
| yakima-notices | yes | curl | 200 | html | 180942 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
