# Access proof: us-ky

Checked 2026-11-24T12:18:06. 47 of 49 sources proven; 2 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| big-rivers | yes | curl | 200 | html | 21810 |  |
| business-registry | yes | curl | 200 | html | 15317 |  |
| captive-lng-sheet | yes | gws-gem | 200 |  | 0 |  |
| daq-draft-permit-pdf | yes | curl | 200 | pdf | 396006 |  |
| daq-public-notices | yes | curl | 200 | html | 201544 |  |
| data-centers | yes | cf_clearance | 200 | html | 105345 |  |
| dep-esearch | yes | direct_post | 200 | json | 45426 |  |
| dep-esearch-document | yes | curl | 200 | pdf | 416844 |  |
| duke-energy-news | yes | curl | 200 | html | 55894 |  |
| eia-860 | yes | curl | 200 | html | 67577 |  |
| eia-860m | yes | curl | 200 | html | 93651 |  |
| eip-oil-gas-watch | yes | disk_cache | 200 | html | 21612 |  |
| ekpc-new-generation | yes | curl | 200 | html | 85763 |  |
| epa-campd | yes | curl | 200 | json | 56585 |  |
| epa-echo | yes | curl | 200 | json | 158334 |  |
| epa-rblc | yes | curl | 200 | html | 62335 |  |
| industrial-cogeneration | yes | curl | 200 | html | 93651 |  |
| kentucky-power-news | yes | curl | 200 | html | 186248 |  |
| kymea | yes | curl | 200 | html | 221792 |  |
| lbnl-queued-up | yes | cf_impersonate | 200 | html | 50380 |  |
| lge-ku-newsroom | yes | curl | 200 | html | 271678 |  |
| lgee-oasis | NO | insecure_tls | 200 | html | 444 | PERSON: The LGEE OASIS queue needs an OATI account; Baird reads the queue by hand if a request number matters and saves the page under scopes/us-ky/work/queues/. No script signs in. |
| local-planning-records | yes | curl | 200 | pdf | 208473 |  |
| louisville-apcd-permit-pdf | yes | cf_impersonate | 200 | pdf | 991197 |  |
| louisville-apcd-permits | yes | cf_impersonate | 200 | html | 409251 |  |
| louisville-apcd-proposed | yes | cf_impersonate | 200 | html | 197718 |  |
| middle-river-power | yes | curl | 200 | html | 278878 |  |
| miso-queue | yes | curl | 200 | json | 2390707 |  |
| nrg | yes | curl | 200 | html | 210103 |  |
| omu-news | yes | cf_impersonate | 200 | html | 110847 |  |
| paducah-power | yes | curl | 200 | html | 217140 |  |
| pjm-cycle | yes | direct_post | 200 | html | 3737815 |  |
| pjm-queue | yes | curl | 200 | html | 23243279 |  |
| possible-updates-sheet | yes | gws-gem | 200 |  | 0 |  |
| ppl-investors | yes | curl | 200 | html | 87400 |  |
| psc-case-filings | yes | curl | 200 | html | 361932 |  |
| psc-case-list | yes | curl | 200 | html | 732200 |  |
| psc-filing-pdf | yes | curl | 200 | pdf | 441201 |  |
| psc-irp-filings | yes | curl | 200 | pdf | 244414 |  |
| psc-order-pdf | yes | curl | 200 | pdf | 1078479 |  |
| psc-siting-board | yes | curl | 200 | html | 45867 |  |
| psc-ums-directory | yes | curl | 200 | pdf | 553553 |  |
| public-notices | yes | curl | 200 | html | 49926 |  |
| sec-edgar | yes | sec_declared_ua | 200 | json | 87039 |  |
| state-news | yes | cf_impersonate | 200 | html | 268844 |  |
| tva-irp | yes | cf_impersonate | 200 | html | 208762 |  |
| tva-nepa | yes | cf_impersonate | 200 | html | 265912 |  |
| tva-newsroom | yes | cf_impersonate | 200 | html | 198807 |  |
| tva-oasis | NO | insecure_tls | 200 | html | 443 | PERSON: The OASIS queue pages need an OATI account; Baird reads the TVA generator interconnection queue by hand if a request number matters and saves the page under scopes/us-ky/work/queues/. No script signs in. |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
