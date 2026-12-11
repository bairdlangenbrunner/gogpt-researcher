# Access proof: us-ga

Checked 2026-12-10T23:36:55. 19 of 21 sources proven; 2 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| epa-echo-ga | yes | direct_get | 200 | json | 258 |  |
| epa-rblc | yes | disk_cache | 200 | html | 1864106 |  |
| epd-advisory-pdf | yes | cf_clearance, pdf_via_ladder | 200 | pdf | 11180 |  |
| epd-air-permit-search | yes | curl | 200 | table | 539917 |  |
| epd-permit-pdf | yes | curl | 200 | pdf | 330111 |  |
| epd-public-advisories | yes | cf_clearance | 200 | html | 126307 |  |
| ga-sos-business-search | yes | cf_impersonate | 200 | html | 16774 |  |
| georgia-recorder | yes | cf_impersonate | 200 | html | 213007 |  |
| georgia-transmission-queue | NO | insecure_tls | 200 | html | 443 | PERSON: The OASIS page is a framed OATI application (iframe to /webSmartOASIS/HomePage?ProviderName=GTC) with the queue behind a script session, and guessed document addresses under woa/docs/GTC return 404 or empty. A person opens the queue in a browser and exports it, or asks Georgia Transmission for the current list. Until then interconnection.fyi lists GTC-GI numbers as a lead only, never cited. |
| georgia-transmission-site | yes | curl | 200 | html | 75286 |  |
| irp-plans | yes | curl | 200 | html | 33536 |  |
| local-records | yes | curl | 200 | html | 2808 |  |
| meag-power | yes | curl | 200 | html | 71303 |  |
| oglethorpe-power | yes | curl | 200 | html | 94240 |  |
| psc-facts-docket | yes | curl | 200 | html | 33603 |  |
| psc-facts-document | yes | curl | 200 | html | 28862 |  |
| psc-facts-documents | yes | direct_get | 200 | json | 169753 |  |
| sec-edgar-southern | yes | direct_get | 200 | json | 159598 |  |
| southern-queue | yes | curl | 200 | html | 32644 |  |
| tva-queue | NO | insecure_tls | 200 | html | 443 | PERSON: The queue is behind the OATI OASIS framed application with no public file. A person opens it in a browser, or asks TVA. Only requests in Georgia counties matter. |
| utility-dive-ga | yes | curl | 200 | html | 279544 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
