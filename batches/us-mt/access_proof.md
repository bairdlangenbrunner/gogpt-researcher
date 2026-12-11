# Access proof: us-mt

Checked 2026-12-10T13:26:53. 21 of 22 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| bpa-queue | yes | curl | 200 | html | 107966 |  |
| deq-air-permits | yes | curl | 200 | html | 301794 |  |
| deq-data-center-faq | yes | curl | 200 | pdf | 117945 |  |
| deq-mepa-ea | yes | curl | 200 | html | 28356 |  |
| deq-mfsa | yes | curl | 200 | html | 96576 |  |
| deq-notices-feed | yes | curl | 200 | json | 373993 |  |
| deq-permit-docs | yes | curl | 200 | pdf | 1402424 |  |
| deq-public-notice-page | yes | curl | 200 | html | 28864 |  |
| echo | yes | curl | 200 | json | 247 |  |
| eia-860m | yes | curl | 200 | html | 93649 |  |
| irp-plans | yes | curl | 200 | pdf | 1789194 |  |
| legislature-etic-irp | yes | curl | 200 | pdf | 1139562 |  |
| local-records-agendacenter | yes | curl | 200 | html | 1250627 |  |
| local-records-civicclerk | yes | curl | 200 | json | 58265 |  |
| local-records-yellowstone | yes | curl | 200 | html | 35130 |  |
| mt-corp-search | yes | disk_cache | 200 | html | 413874 |  |
| nwe-irp | yes | curl | 200 | pdf | 7834733 |  |
| nwe-oasis-queue | NO | insecure_tls | 200 | html | 444 | PERSON: oasis.oati.com/NWMT answers only with an untrusted certificate (curl succeeds with the certificate check off) and returns a one-line frame that loads the OATI webSmartOASIS ExtJS application; the queue lists load by script inside a browser session, and the plain, impersonated and Chrome routes record no queue rows (checked 2026-12-10). A person opens the NWMT OASIS Generation Interconnection Queue in a browser, exports the list, and saves it in scopes/us-mt/work/queues/; or asks NorthWestern Transmission for the active queue. |
| psc-home | yes | curl | 200 | html | 43782 |  |
| queues-lbnl | yes | cf_impersonate | 200 | html | 50765 |  |
| reddi-dockets | yes | disk_cache | 200 | html | 373378 |  |
| state-news | yes | cf_impersonate | 200 | html | 285450 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
