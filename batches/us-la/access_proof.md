# Access proof: us-la

Checked 2026-12-10T11:21:53. 17 of 19 sources proven; 2 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| data-centers | yes | curl | 200 | html | 105473 |  |
| eia-860m | yes | curl | 200 | html | 93649 |  |
| irp-plans | yes | disk_cache | 200 | html | 83688 |  |
| itep-board | yes | curl | 200 | html | 649347 |  |
| ldeq-air-issued | yes | curl | 200 | html | 99637 |  |
| ldeq-edms-ai | yes | direct_post | 200 | json | 122251 |  |
| ldeq-edms-docs | yes | direct_post | 200 | json | 18414 |  |
| ldeq-permit-status | yes | curl | 200 | html | 18262 |  |
| ldeq-public-notices | yes | curl | 200 | html | 105473 |  |
| local-ascension | yes | curl | 200 | json | 17743 |  |
| local-calcasieu | NO | curl | 000 | html | 0 | PERSON: The Calcasieu Parish site gives no answer from this machine by any route tried (see access_attempts.jsonl). A person opens calcasieuparish.gov in a browser, reads the police jury agendas since 2024 and searches them for LNG, power plant, generator and data center. |
| local-ebr | yes | curl | 200 | html | 611419 |  |
| local-index-parishes | yes | curl | 200 | html | 262649 |  |
| local-richland | NO | curl | 200 | html | 114 | PERSON: No working Richland Parish site was found. A person asks the Richland Parish Police Jury clerk or reads the Richland Parish Journal for the zoning and servitude actions for the Hyperion campus and the Entergy plants. |
| lpsc-pdf | yes | curl | 200 | pdf | 358642 |  |
| lpsc-valence | yes | curl | 200 | html | 41634 |  |
| nola-council-utility | yes | curl | 200 | html | 138361 |  |
| queues-miso | yes | curl | 200 | json | 2399767 |  |
| queues-spp | yes | curl | 200 | html | 772992 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
