# Access proof: us-id

Checked 2026-12-09T16:28:35. 13 of 14 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| data-centers | yes | curl | 200 | html | 301985 |  |
| deq-issued-permits | yes | curl | 200 | html | 1063146 |  |
| deq-leia-documents | yes | curl | 200 | pdf | 456148 |  |
| deq-notices | yes | curl | 200 | json | 1561 |  |
| eia-860m | yes | curl | 200 | html | 93636 |  |
| epa-echo | yes | curl | 200 | json | 248 |  |
| ipuc-case-files | yes | curl | 200 | pdf | 778800 |  |
| ipuc-cases | yes | curl | 200 | html | 62312 |  |
| irp-plans | yes | curl | 200 | pdf | 4155417 |  |
| local-planning-records | yes | curl | 200 | html | 232588 |  |
| queues-idaho-power | yes | curl | 200 | html | 163736 |  |
| queues-lbnl | yes | cf_impersonate | 200 | html | 50765 |  |
| queues-pacificorp | NO | insecure_tls | 200 | html | 443 | PERSON: A person opens PacifiCorp's OASIS queue page (https://www.oasis.oati.com/PPW/) in a browser, filters to Idaho points of interconnection and lists every gas or oil request, or writes that none is posted. The page is a script shell for curl. No script signs in. |
| state-news | yes | curl | 200 | html | 249064 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
