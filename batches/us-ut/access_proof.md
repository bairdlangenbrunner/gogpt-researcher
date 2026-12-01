# Access proof: us-ut

Checked 2026-12-01T10:28:28. 26 of 27 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| captive-lng-sheet | yes | gws-gem | 200 |  | 0 |  |
| cooperatives-municipals | yes | no_ua_retry | 200 | html | 164825 |  |
| daq-permit-pdf | yes | curl | 200 | html | 37742 |  |
| daq-public-notices | yes | curl | 200 | html | 130967 |  |
| daq-register | yes | curl | 200 | html | 37742 |  |
| data-centers | yes | cf_clearance | 200 | html | 107759 |  |
| eia-860 | yes | curl | 200 | html | 67543 |  |
| eia-860m | yes | curl | 200 | html | 93626 |  |
| eip-oil-gas-watch | yes | disk_cache | 200 | html | 21612 |  |
| epa-campd | yes | curl | 200 | json | 17200 |  |
| epa-echo | yes | curl | 200 | json | 158334 |  |
| epa-rblc | yes | curl | 200 | html | 738 |  |
| ferc-elibrary | yes | cf_clearance | 200 | html | 22640 |  |
| ipa-ipp | yes | curl | 200 | html | 494189 |  |
| ladwp-deseret | yes | curl | 200 | html | 138885 |  |
| local-planning-records | yes | curl | 200 | html | 420826 |  |
| pacificorp-irp | yes | curl | 200 | html | 55638 |  |
| pacificorp-oasis | NO | insecure_tls | 200 | html | 455 | PERSON: The OATI OASIS page is a script shell that needs a browser and an insecure-certificate route; Baird opens it by hand in Chrome and pastes the active gas rows, or the batch answers from the Queued Up copy and says so. No script signs in. |
| possible-updates-sheet | yes | gws-gem | 200 |  | 0 |  |
| psc-dockets | yes | curl | 200 | json | 567 |  |
| pscdocs-filings | yes | curl | 200 | pdf | 69003 |  |
| sec-edgar | yes | sec_declared_ua | 200 | json | 49002 |  |
| state-news | yes | curl | 200 | html | 32791 |  |
| uamps | yes | curl | 200 | html | 119314 |  |
| utah-energy-office | yes | curl | 200 | html | 118474 |  |
| utah-legals | yes | curl | 200 | html | 172436 |  |
| utah-pmn | yes | curl | 200 | html | 12378 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
