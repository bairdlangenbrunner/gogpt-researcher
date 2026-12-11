# Access proof: us-nh

Checked 2026-12-10T13:05:48. 23 of 23 sources proven; 0 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| captive-lng | yes | curl | 200 | html | 115558 |  |
| data-centers | yes | cf_impersonate | 200 | html | 447577 |  |
| des-air-notices | yes | cf_impersonate | 200 | json | 233846 |  |
| des-ard-guidance | yes | cf_impersonate | 200 | html | 447577 |  |
| des-onestop-air | yes | cf_impersonate | 200 | html | 320886 |  |
| des-public-comment | yes | cf_impersonate | 200 | html | 432788 |  |
| eia-860m | yes | curl | 200 | html | 93649 |  |
| epa-echo | yes | curl | 200 | json | 159 |  |
| irp-plans | yes | curl | 200 | html | 102305 |  |
| local-bow | yes | curl | 200 | html | 623616 |  |
| local-hampton | yes | curl | 200 | html | 507389 |  |
| local-londonderry | yes | curl | 200 | html | 794319 |  |
| local-merrimack | yes | curl | 200 | html | 470065 |  |
| local-newington | yes | curl | 200 | html | 304671 |  |
| local-unscripted | yes | curl | 200 | html | 70197 |  |
| market ISO-NE | yes | curl | 200 | html | 70514 |  |
| nh-sos-business | yes | cf_impersonate | 200 | html | 1449 |  |
| nhenviro-explorer | yes | curl | 200 | json | 19800 |  |
| puc-docket-book | yes | cf_impersonate | 200 | html | 48020 |  |
| puc-docket-filings | yes | cf_impersonate | 200 | html | 351998 |  |
| puc-docket-page | yes | cf_impersonate | 200 | html | 35593 |  |
| puc-gas-lcirp | yes | cf_impersonate, pdf_via_ladder | 200 | pdf | 573959 |  |
| sec-docket-pages | yes | cf_impersonate | 200 | html | 49401 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
