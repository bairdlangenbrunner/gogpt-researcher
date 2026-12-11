# Access proof: us-al

Checked 2026-12-10T09:53:31. 26 of 29 sources proven; 3 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| adem-efile | yes | curl | 200 | html | 199478 |  |
| adem-efile-pdf | yes | curl | 200 | pdf | 1821063 |  |
| adem-permit-applications | yes | curl | 200 | table | 104524 |  |
| adem-public-notices | yes | curl | 200 | html | 81383 |  |
| al-com | yes | cf_impersonate | 200 | html | 597519 |  |
| al-reflector | yes | cf_impersonate | 200 | html | 212387 |  |
| al-sos-business-search | yes | curl | 200 | html | 43887 |  |
| alabama-power-generating-plants | yes | curl | 200 | html | 272513 |  |
| alabama-power-irp | yes | curl | 200 | pdf | 3696488 |  |
| alabama-power-rfp | yes | curl | 200 | pdf | 524016 |  |
| eia-860m | yes | curl | 200 | html | 93636 |  |
| energy-southeast | yes | curl | 200 | html | 57232 |  |
| epa-echo-al | yes | direct_get | 200 | json | 254 |  |
| huntsville-air-permits | yes | direct_get | 200 | json | 2117 |  |
| jcdh-air | yes | curl | 200 | html | 157444 |  |
| local-records | yes | curl | 200 | html | 2808 |  |
| powersouth | yes | curl | 200 | html | 636424 |  |
| powersouth-lowman-ea | yes | cf_impersonate, pdf_via_ladder | 200 | pdf | 245569 |  |
| powersouth-queue | NO | cf_impersonate | 526 |  | 7755 | PERSON: PowerSouth's site answered Cloudflare error 526 on every route on 2026-12-10, and its queue is in an OATI OASIS application. A person opens the queue in a browser and saves it (pull_queues_alabama.py --powersouth-file reads a CSV), or asks PowerSouth transmission for the current list. Answer it under queues, key market PowerSouth. |
| psc-docket-page | yes | curl | 200 | html | 13402 |  |
| psc-minutes | yes | curl | 200 | pdf | 277823 |  |
| psc-public-access | yes | curl | 200 | html | 58948 |  |
| rblc | NO | curl | 404 | html | 8836 | PERSON: The old address cfpub.epa.gov/rblc returns 404 and the new dashboard is a script application with no data address found. A person filters the dashboard to Alabama (turbines and engines) and exports the table to scopes/us-al/work/. |
| sec-edgar-alabama-power | yes | direct_get | 200 | json | 148067 |  |
| southern-queue | yes | curl | 200 | html | 32654 |  |
| tva-irp | yes | cf_impersonate | 200 | html | 207122 |  |
| tva-queue | NO | insecure_tls | 200 | html | 443 | PERSON: The OASIS page is a framed OATI application with the queue behind a script session. A person opens the TVA queue in a browser and saves the list, or asks TVA transmission planning for the current list. Requests filed after the Berkeley Lab file's cutoff are answered by hand under queues, key market TVA. |
| tva-reviews | yes | cf_impersonate | 200 | html | 266263 |  |
| utility-dive-al | yes | curl | 200 | html | 280400 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
