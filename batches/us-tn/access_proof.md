# Access proof: us-tn

Checked 2026-12-10T13:28:07. 46 of 47 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| apcb-notices | yes | curl | 200 | html | 126986 |  |
| apcb-permits | yes | curl | 200 | html | 138966 |  |
| captive-lng-sheet | yes | curl | 200 | html | 48593 |  |
| data-centers | yes | cf_impersonate | 200 | html | 238517 |  |
| eia-860m | yes | curl | 200 | html | 93649 |  |
| epa-echo | yes | curl | 200 | json | 256 |  |
| epa-region4-title5 | yes | curl | 200 | html | 59276 |  |
| industrial-cogeneration | yes | curl | 200 | html | 93649 |  |
| irp-plans | yes | curl | 200 | pdf | 17560729 |  |
| knox-air-notices | yes | curl | 200 | html | 74531 |  |
| knox-air-permits | yes | curl | 200 | html | 37319 |  |
| local-anderson | yes | cf_impersonate | 200 | html | 97203 |  |
| local-bradley | yes | no_ua_retry | 200 | html | 71345 |  |
| local-brownsville | yes | cf_impersonate | 200 | html | 40480 |  |
| local-cheatham | yes | curl | 200 | html | 16379 |  |
| local-cleveland | yes | curl | 200 | html | 165213 |  |
| local-gallatin | yes | curl | 200 | html | 183492 |  |
| local-hamilton | yes | curl | 200 | html | 42094 |  |
| local-hawkins | yes | curl | 200 | html | 20184 |  |
| local-humphreys | yes | curl | 200 | html | 13547 |  |
| local-knox-commission | yes | curl | 200 | html | 136519 |  |
| local-memphis-council | yes | cf_impersonate | 200 | html | 328987 |  |
| local-records | yes | cf_impersonate | 200 | html | 328987 |  |
| local-roane | yes | curl | 200 | html | 156207 |  |
| local-sumner | yes | no_ua_retry | 200 | html | 151978 |  |
| local-weakley | yes | curl | 200 | html | 117235 |  |
| mlgw-board | yes | curl | 200 | html | 39222 |  |
| nashville-air-notices | yes | curl | 200 | html | 106748 |  |
| nashville-air-permits | yes | curl | 200 | html | 96682 |  |
| nashville-legistar | yes | cf_impersonate | 200 | json | 11776 |  |
| schd-notices | yes | curl | 200 | html | 77900 |  |
| schd-permit-record | yes | curl | 200 | html | 77900 |  |
| shelby-agenda-center | yes | cf_impersonate | 200 | html | 127353 |  |
| tdec-air-notices | yes | curl | 200 | html | 161869 |  |
| tdec-air-viewer | yes | cf_clearance | 200 | html | 35515 |  |
| tn-news | yes | cf_impersonate | 200 | html | 249386 |  |
| tn-sos | yes | curl | 200 | html | 254970 |  |
| tva-board | yes | cf_impersonate | 200 | html | 185411 |  |
| tva-gi-peis | yes | cf_impersonate | 200 | html | 68289 |  |
| tva-irp-draft | yes | cf_impersonate | 200 | html | 220569 |  |
| tva-irp-final | yes | cf_impersonate | 200 | html | 207122 |  |
| tva-nepa | yes | cf_impersonate | 200 | html | 266283 |  |
| tva-newsroom | yes | cf_impersonate | 200 | html | 198805 |  |
| tva-oasis | NO | insecure_tls | 200 | html | 443 | PERSON: A person with a TVA OASIS login (or a request to TVA Transmission Planning) exports the current generator interconnection queue table (queue number, MW, fuel, point of interconnection, county, status) so that requests filed after the Berkeley Lab file's cutoff can be answered. No script signs in. |
| tva-queue-lbnl | yes | cf_impersonate | 200 | html | 50765 |  |
| tva-sec | yes | sec_declared_ua | 200 | json | 60969 |  |
| xai-record | yes | curl | 200 | html | 132654 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
