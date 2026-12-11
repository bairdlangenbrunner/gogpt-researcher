# Access proof: us-mn

Checked 2026-12-09T15:48:42. 15 of 17 sources proven; 2 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| captive-lng-sheet | yes | curl | 200 | html | 48302 |  |
| data-centers | yes | curl | 200 | html | 371646 |  |
| eia-860m | yes | curl | 200 | html | 93636 |  |
| epa-echo | yes | curl | 200 | json | 255 |  |
| industrial-cogeneration | yes | curl | 200 | html | 93636 |  |
| irp-plans | yes | disk_cache | 200 | html | 1773113 |  |
| local-records | yes | curl | 200 | json | 589571 |  |
| mpca-application-trackers | yes | curl | 200 | html | 15097 |  |
| mpca-eqb | yes | curl | 200 | json | 3250 |  |
| mpca-public-notices | yes | curl | 200 | html | 238717 |  |
| mpca-wimn | yes | curl | 200 | html | 1100 |  |
| mpca-wimn-service | NO | curl | 200 | json | 15140 | PERSON: A person with Chrome can open the address above (change nameSearchString) and read the JSON; the harvester does the same through its own Chrome, so a person needs to step in only when Chrome fails to start. |
| puc-efiling | NO | curl | 200 | html | 5406 | PERSON: Nothing while Chrome runs. If it does not, a person opens a docket's filing list in a browser and saves the application, order and plan PDFs; no sign-in is needed. |
| puc-irp-page | yes | disk_cache | 200 | html | 130520 |  |
| puc-power-plants | yes | curl | 200 | html | 67695 |  |
| queues-miso | yes | curl | 200 | json | 2399682 |  |
| state-news | yes | cf_impersonate | 200 | html | 111545 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
