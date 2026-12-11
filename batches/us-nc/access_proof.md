# Access proof: us-nc

Checked 2026-12-10T13:57:11. 20 of 21 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| business-registry | yes | cf_clearance | 200 | html | 35943 |  |
| captive-lng-sheet | yes | curl | 200 | html | 1251549 |  |
| daq-aapa-active | yes | office, zip, pdf_via_ladder | 200 | html | 2215139 |  |
| daq-aapa-pending | yes | office, zip, pdf_via_ladder | 200 | html | 382239 |  |
| daq-edocs | yes | direct_post, warm_cookie | 200 | json | 13110 |  |
| daq-notices | yes | curl | 200 | html | 74106 |  |
| data-centers | yes | curl | 200 | html | 74156 |  |
| dominion-irp | yes | curl | 200 | html | 211828 |  |
| duke-crp | yes | curl | 200 | html | 976902 |  |
| duke-nc-projects | yes | curl | 200 | html | 999736 |  |
| duke-oasis | NO | insecure_tls | 200 | html | 455 | PERSON: A person with an OASIS login (a free guest registration at oasis.oati.com/DUK) opens Duke's generation interconnection queue list for North Carolina and exports it. The Berkeley Lab workbook stands in until then, and its Duke rows are read by pull_queues.py. |
| echo | yes | curl | 200 | html | 90578 |  |
| eia-860m | yes | curl | 200 | html | 93649 |  |
| lbnl-queued-up | yes | cf_impersonate | 200 | html | 50765 |  |
| local-records | yes | curl | 200 | json | 3851 |  |
| ncuc-ceps-plans | yes | cf_impersonate, pdf_via_ladder | 200 | pdf | 47304 |  |
| ncuc-dockets | yes | disk_cache | 200 | html | 31945 |  |
| ncuc-longrange | yes | curl | 200 | pdf | 553188 |  |
| ncuc-viewfile | yes | cf_impersonate, cf_clearance, pdf_via_ladder | 200 | pdf | 583680 |  |
| pjm-queue | yes | curl | 200 | html | 43510 |  |
| state-news | yes | cf_impersonate | 200 | html | 209503 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
