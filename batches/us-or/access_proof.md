# Access proof: us-or

Checked 2026-12-10T13:24:31. 16 of 18 sources proven; 2 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| deq-data-center-permits | yes | curl | 200 | html | 118000 |  |
| deq-legacy-air-permits | yes | curl | 200 | html | 87228 |  |
| deq-ydo-notices | yes | direct_post | 200 | json | 633 |  |
| deq-ydo-permits | yes | direct_post | 200 | json | 633 |  |
| efsc-projects | yes | curl | 200 | html | 103908 |  |
| eia-860m | yes | curl | 200 | html | 93649 |  |
| epa-echo | yes | curl | 200 | json | 250 |  |
| irp-plans | yes | curl | 200 | pdf | 28355968 |  |
| local-planning-records | yes | curl | 200 | html | 257044 |  |
| lrapa-notices | yes | curl | 200 | html | 509881 |  |
| opuc-edockets | yes | curl | 200 | html | 65058 |  |
| opuc-edocs-files | yes | curl | 200 | pdf | 28355968 |  |
| queues-bpa | yes | curl | 200 | html | 107966 |  |
| queues-idaho-power | yes | curl | 200 | html | 163736 |  |
| queues-lbnl | yes | cf_impersonate | 200 | html | 50765 |  |
| queues-pacificorp | NO | insecure_tls | 200 | html | 443 | PERSON: The OASIS queue page for PacifiCorp is a browser script page that no script reaches. A person opens https://www.oasis.oati.com/PPW/ (Generator Interconnection, Queue), lists every Oregon gas or oil request with its number, megawatts, point of interconnection and date, and compares it with the Berkeley Lab rows. No script signs in. |
| queues-pge | NO | insecure_tls | 200 | html | 443 | PERSON: The OASIS queue page for Portland General Electric is a browser script page that no script reaches. A person opens https://www.oasis.oati.com/PGE/ (Generator Interconnection, Queue), lists every  gas or oil request with its number, megawatts, point of interconnection and date, and compares it with the Berkeley Lab rows. No script signs in. |
| state-news | yes | cf_impersonate | 200 | html | 1758019 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
