# Access proof: us-wy

Checked 2026-12-01T10:39:20. 23 of 24 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| campbell-agendas | yes | curl | 200 | html | 594995 |  |
| captive-lng-sheet | yes | curl | 200 | html | 1252340 |  |
| cheyenne-granicus | yes | curl | 200 | html | 78661 |  |
| converse-agendas | yes | curl | 200 | html | 283492 |  |
| county-city-unposted | yes | curl | 200 | html | 125091 |  |
| data-centers | yes | curl | 200 | html | 7802 |  |
| eia-860m | yes | curl | 200 | html | 93626 |  |
| epa-echo | yes | curl | 200 | html | 71492 |  |
| epa-rblc | yes | curl | 200 | html | 62335 |  |
| ferc-elibrary | yes | cf_clearance | 200 | html | 22640 |  |
| govdelivery-air-nsr | yes | curl | 200 | html | 267147 |  |
| govdelivery-title-v | yes | curl | 200 | html | 232748 |  |
| industrial-siting | yes | curl | 200 | html | 299133 |  |
| irp-plans | yes | curl | 200 | html | 249828 |  |
| isd-drive | yes | curl | 200 | html | 63549 |  |
| laramie-legistar | yes | curl | 200 | json | 1090 |  |
| open-air | yes | curl | 200 | html | 7802 |  |
| pacificorp-irp | yes | curl | 200 | html | 55638 |  |
| possible-updates-sheet | yes | curl | 200 | html | 1252880 |  |
| psc-dms | yes | curl | 200 | html | 7137 |  |
| psc-site | yes | curl | 200 | html | 300343 |  |
| sec-edgar | yes | sec_declared_ua | 200 | html | 5328 |  |
| wy-news | yes | curl | 200 | html | 244674 |  |
| wy-queues | NO | insecure_tls | 200 | html | 443 | PERSON: The live PacifiCorp, Black Hills and WAPA OASIS queue pages are served by OATI and answer with a stub page to a script. A person opens them in a browser and reads the newest queue list. |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
