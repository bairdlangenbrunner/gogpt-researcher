# Access proof: us-ks

Checked 2026-12-10T13:25:45. 26 of 27 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| bpu | yes | curl | 200 |  | 165815 |  |
| captive-lng-sheet | yes | gws-gem | 200 |  | 0 |  |
| data-centers | yes | cf_clearance | 200 | html | 105842 |  |
| eia-860 | yes | curl | 200 |  | 67566 |  |
| eia-860m | yes | curl | 200 |  | 93649 |  |
| eip-oil-gas-watch | yes | disk_cache | 200 |  | 21612 |  |
| evergy-irp | yes | cf_impersonate, pdf_via_ladder | 200 |  | 5881 |  |
| evergy-news | yes | curl | 200 |  | 33485 |  |
| kansas-power-pool | yes | curl | 200 |  | 60566 |  |
| kansas-register | yes | curl | 200 | html | 30854 |  |
| kcc-connect | yes | curl | 200 | html | 420355 |  |
| kcc-estar | NO | curl | 000 | html | 0 | PERSON: The host estar.kcc.ks.gov did not answer from this machine on 2026-12-10 by any route: the secure and plain web addresses time out, a real-Chrome render fails with a connection timeout, and the Wayback Machine has no copy of the search page. Everything it held is also in KCC-Connect, which the harvest reads. A person opens the old portal in a browser from another network only for a document link that KCC-Connect does not carry. |
| kcc-filed-pdf | yes | curl | 200 | pdf | 215681 |  |
| kdhe-air-notices | yes | cf_impersonate | 200 | html | 124050 |  |
| kdhe-keims | yes | curl | 200 | json | 12486 |  |
| keims-document | yes | curl | 200 | pdf | 1291890 |  |
| keims-explorer | yes | direct_post | 200 | json | 65384 |  |
| kmea | yes | curl | 200 |  | 122648 |  |
| liberty-empire | yes | curl | 200 |  | 40522 |  |
| local-edgerton | yes | curl | 200 | html | 545904 |  |
| local-planning-records | yes | curl | 200 | html | 254373 |  |
| local-pottawatomie | yes | curl | 200 | html | 287260 |  |
| midwest-energy | yes | curl | 200 |  | 48765 |  |
| possible-updates-sheet | yes | gws-gem | 200 |  | 0 |  |
| spp-eras | yes | curl | 200 | html | 75997 |  |
| spp-gi-active | yes | curl | 200 | csv | 242413 |  |
| sunflower | yes | cf_impersonate | 200 |  | 726662 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
