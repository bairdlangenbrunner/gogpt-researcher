# Access proof: us-hi

Checked 2026-12-10T13:12:14. 29 of 30 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| data-centers | yes | curl | 200 | html | 258192 |  |
| doh-admin-records | yes | curl | 200 | json | 4858 |  |
| doh-cab-notices | yes | curl | 200 | html | 62625 |  |
| doh-cab-permit-record | yes | curl | 200 | html | 62856 |  |
| doh-cip-reports | yes | curl | 200 | pdf | 436263 |  |
| doh-epermit | NO | curl | 503 | html | 326 | PERSON: eha-cloud.doh.hawaii.gov answered 503 Service Unavailable from this network on 2026-12-10 (curl, the fetch ladder and a Wayback lookup, which holds only the sign-in page). A person opens the ePermit site from a browser when it is up, searches the facility names Kahe, Waiau, Campbell, Kalaeloa, Maalaea, Keahole, Hamakua, Port Allen and any data center, and saves what turns up. |
| eia-860m | yes | curl | 200 | html | 93649 |  |
| epa-echo | yes | curl | 200 | json | 259 |  |
| heco-igp | yes | curl | 200 | html | 20400 |  |
| heco-igp-rfp | yes | curl | 200 | html | 139361 |  |
| heco-power-supply | yes | curl | 200 | html | 95456 |  |
| heco-procurement | yes | curl | 200 | html | 100401 |  |
| heco-status-board | yes | curl | 200 | pdf | 130972 |  |
| irp-plans | yes | curl | 200 | html | 93218 |  |
| jera-letter-of-intent | yes | curl | 200 | pdf | 5007132 |  |
| kiuc-board | yes | curl | 200 | html | 218547 |  |
| kiuc-generation | yes | curl | 200 | html | 111985 |  |
| local-hawaii-county | yes | disk_cache | 200 | html | 4762922 |  |
| local-honolulu | yes | curl | 200 | html | 306244 |  |
| local-kauai | yes | cf_impersonate | 200 | html | 122368 |  |
| local-maui | yes | cf_impersonate | 200 | html | 975539 |  |
| puc-cdms | yes | disk_cache | 200 | html | 282549 |  |
| puc-igp-page | yes | curl | 200 | html | 93218 |  |
| puc-legacy-dms | yes | curl | 200 | html | 22697 |  |
| puc-news-firm | yes | curl | 200 | html | 60442 |  |
| puc-procurement-page | yes | curl | 200 | html | 65563 |  |
| queues-none | yes | curl | 200 | html | 97912 |  |
| state-energy-office | yes | curl | 200 | html | 130121 |  |
| state-luc | yes | curl | 200 | html | 56805 |  |
| ten-bulletin | yes | curl | 200 | pdf | 1051789 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
