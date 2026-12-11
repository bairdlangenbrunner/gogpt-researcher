# Access proof: us-ne

Checked 2026-12-10T09:28:04. 27 of 28 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| dwee-air-notices | yes | curl | 200 | html | 203240 |  |
| dwee-data-center-hub | yes | curl | 200 | html | 234194 |  |
| dwee-local-air | yes | curl | 200 | html | 175185 |  |
| dwee-onbase-air | yes | direct_post | 200 | json | 28740 |  |
| dwee-onbase-document | yes | curl | 200 | json | 6859 |  |
| epa-echo-air | yes | curl | 200 | json | 268 |  |
| fremont-agenda | yes | cf_impersonate | 200 | html | 472172 |  |
| grand-island-council | yes | curl | 200 | html | 215195 |  |
| hastings-agenda | yes | curl | 200 | html | 99943 |  |
| irp-plans | yes | curl | 200 | pdf | 1405328 |  |
| lancaster-county-board | yes | cf_impersonate | 200 | html | 130001 |  |
| les-board | yes | cf_impersonate | 200 | html | 88334 |  |
| news-leads | yes | cf_impersonate | 200 | html | 119518 |  |
| nmpp-board | yes | curl | 200 | html | 54254 |  |
| nppd-board | yes | curl | 200 | html | 23871 |  |
| nppd-board-sample | yes | curl | 200 | pdf | 2815203 |  |
| nprb-agenda | yes | curl | 200 | html | 34225 |  |
| nprb-application-sample | yes | curl | 200 | pdf | 593095 |  |
| nprb-load-capability | yes | curl | 200 | pdf | 1405328 |  |
| nprb-minutes | yes | curl | 200 | html | 31050 |  |
| nprb-orders | yes | curl | 200 | html | 47399 |  |
| omaha-lincoln-legistar | NO | disk_cache | 200 | html | 58 | PERSON: The Legistar web API answers Access Denied to curl and to the real-Chrome step, and the calendar page returns a stub, on 2026-12-10. A person opens omaha.legistar.com and lincoln.legistar.com in a browser and searches Princeton Road, Terry Bundy, Standing Bear, North Omaha, data center, generator and turbine, then saves the item addresses. |
| oppd-board | yes | curl | 200 | html | 245317 |  |
| oppd-committee | yes | curl | 200 | html | 245858 |  |
| papillion-agenda | yes | cf_impersonate | 200 | html | 244234 |  |
| sarpy-agenda | yes | curl | 200 | html | 124725 |  |
| spp-queue | yes | curl | 200 | csv | 242413 |  |
| wapa-interconnection | yes | curl | 200 | html | 125443 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
