# Access proof: us-tx

Checked 2026-12-18T16:57:08. 21 of 25 sources proven; 4 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| comptroller-ch313 | yes | curl | 200 | html | 301196 |  |
| comptroller-jeti | yes | curl | 200 | html | 90009 |  |
| epa-echo | yes | curl | 200 | json | 263 |  |
| epa-rblc | yes | curl | 200 | html | 738 |  |
| epa-region6-permits | yes | curl | 200 | html | 72564 |  |
| irp-plans | yes | curl | 200 | html | 143525 |  |
| local-county-agendas | yes | curl | 200 | html | 194936 |  |
| puc-interchange | yes | curl | 200 | html | 42097 |  |
| puc-interchange-document | yes | curl | 200 | pdf | 577673 |  |
| queues-epe | yes | curl | 200 | pdf | 204701 |  |
| queues-ercot | yes | curl | 200 | html | 105925 |  |
| queues-miso | yes | curl | 200 | json | 2399765 |  |
| queues-spp | yes | curl | 200 | html | 838332 |  |
| soah-dockets | yes | curl | 200 | html | 57020 |  |
| tceq-air-permits-online | NO | curl | 522 | html | 7287 | PERSON: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system. |
| tceq-central-registry | NO | curl | 522 | html | 7292 | PERSON: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system. |
| tceq-egu-standard-permit | yes | curl | 200 | html | 61571 |  |
| tceq-nsr-pending | yes | disk_cache | 200 | html | 215846 |  |
| tceq-pending-permits | yes | disk_cache | 200 | html | 117178 |  |
| tceq-public-notices | NO | curl | 522 | html | 7292 | PERSON: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system. |
| tceq-records-online | NO | curl | 522 | html | 7303 | PERSON: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system. |
| tceq-registry-open-data | yes | curl | 200 | json | 4760 |  |
| tceq-titlev-pending | yes | disk_cache | 200 | html | 102078 |  |
| texas-newspaper-notices | yes | curl | 200 | html | 835456 |  |
| texas-register | yes | curl | 200 | html | 85299 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
