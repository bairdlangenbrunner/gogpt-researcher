# Access proof: us-va

Checked 2026-12-01T10:06:23. 36 of 36 sources proven; 0 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| appalachian-power | yes | curl | 200 | html | 170157 |  |
| captive-lng-sheet | yes | gws-gem | 200 |  | 0 |  |
| cooperatives-municipals | yes | curl | 200 | html | 110645 |  |
| data-centers | yes | cf_clearance | 200 | html | 107775 |  |
| deq-active-applications | yes | cf_impersonate | 200 | html | 302691 |  |
| deq-dc-permits | yes | cf_impersonate | 200 | table | 272022 |  |
| deq-geohub | yes | curl | 200 | html | 80891 |  |
| deq-permit-pdf | yes | cf_impersonate, pdf_via_ladder | 200 | pdf | 419871 |  |
| deq-project-pages | yes | cf_impersonate | 200 | html | 178335 |  |
| deq-public-notices | yes | cf_impersonate | 200 | html | 182780 |  |
| deq-title-v | yes | cf_impersonate | 200 | table | 266916 |  |
| dominion-investors | yes | curl | 200 | pdf | 735018 |  |
| dominion-irp | yes | curl | 200 | html | 211962 |  |
| eia-860 | yes | curl | 200 | html | 67543 |  |
| eia-860m | yes | curl | 200 | html | 93626 |  |
| eip-oil-gas-watch | yes | disk_cache | 200 | html | 21612 |  |
| epa-campd | yes | curl | 200 | json | 67676 |  |
| epa-echo | yes | curl | 200 | json | 158334 |  |
| epa-rblc | yes | curl | 200 | html | 738 |  |
| ferc-elibrary | yes | cf_clearance | 200 | html | 22640 |  |
| local-land-use-portals | yes | curl | 200 | html | 27440 |  |
| local-planning-records | yes | curl | 200 | html | 266963 |  |
| nrg | yes | curl | 200 | html | 210103 |  |
| odec | yes | curl | 200 | html | 92758 |  |
| pjm-cycle | yes | direct_post | 200 | html | 3738211 |  |
| pjm-queue | yes | curl | 200 | html | 23243331 |  |
| possible-updates-sheet | yes | gws-gem | 200 |  | 0 |  |
| scc-business-entities | yes | curl | 200 | html | 29231 |  |
| scc-case-documents | yes | curl | 200 | json | 486 |  |
| scc-case-list | yes | curl | 200 | json | 421 |  |
| scc-filing-pdf | yes | curl | 200 | pdf | 146780521 |  |
| scc-fulltext | yes | curl | 200 | html | 8824 |  |
| sec-edgar | yes | sec_declared_ua | 200 | json | 6389 |  |
| state-news | yes | disk_cache | 200 | html | 311604 |  |
| tenaska | yes | disk_cache | 200 | html | 120136 |  |
| va-permit-transparency | yes | direct_get, insecure_tls, warm_cookie | 200 | html | 150821 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
