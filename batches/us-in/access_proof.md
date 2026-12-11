# Access proof: us-in

Checked 2026-12-10T17:26:51. 38 of 39 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| aes-indiana | yes | curl | 200 | html | 71973 |  |
| captive-lng-sheet | yes | gws-gem | 200 |  | 0 |  |
| centerpoint-indiana | yes | curl | 200 | html | 337712 |  |
| data-centers | yes | cf_clearance | 200 | html | 105854 |  |
| duke-energy-indiana | yes | curl | 200 | html | 926623 |  |
| eia-860 | yes | curl | 200 | html | 67566 |  |
| eia-860m | yes | curl | 200 | html | 93649 |  |
| eip-oil-gas-watch | yes | disk_cache | 200 | html | 21612 |  |
| epa-campd | yes | curl | 200 | json | 56585 |  |
| epa-echo | yes | curl | 200 | json | 159433 |  |
| hoosier-energy | yes | curl | 200 | html | 201531 |  |
| idem-caats | yes | curl | 200 | html | 9010 |  |
| idem-permit-pages | yes | curl | 200 | html | 49387 |  |
| idem-permitted-sources | yes | curl | 200 | html | 49387 |  |
| idem-public-notices | yes | curl | 200 | html | 226509 |  |
| idem-vfc | yes | direct_get, warm_cookie | 200 | json | 27478 |  |
| idem-vfc-document | yes | curl | 200 | pdf | 1320415 |  |
| iedc | yes | curl | 200 | html | 91167 |  |
| impa | yes | curl | 200 | html | 482881 |  |
| inbiz | NO | browser_render | 403 | html | 919 | PERSON: The Secretary of State business search (bsd.sos.in.gov) answers 403 to every script and to Chrome through fetch.py on 2026-12-10. A person looks up a project company in a browser; the formation date and registered agent are the only facts taken from it, and the permit and the commission case usually name the owner already. |
| indiana-michigan-power | yes | curl | 200 | html | 178759 |  |
| industrial-cogeneration | yes | curl | 200 | html | 93649 |  |
| iurc-case-page | yes | curl | 200 | html | 57772 |  |
| iurc-case-search | yes | direct_post | 200 | json | 824 |  |
| iurc-filing-pdf | yes | curl | 200 | pdf | 771532 |  |
| iurc-irp-page | yes | curl | 200 | html | 139746 |  |
| iurc-retirement-reports | yes | curl | 200 | html | 100516 |  |
| iurc-weekly-filings | yes | curl | 200 | html | 113839 |  |
| local-planning-records | yes | curl | 200 | html | 99505 |  |
| miso-queue | yes | curl | 200 | json | 2399767 |  |
| nipsco | yes | curl | 200 | html | 275789 |  |
| oucc | yes | curl | 200 | html | 48190 |  |
| pjm-cycle | yes | direct_post | 200 | html | 3739332 |  |
| pjm-queue | yes | curl | 200 | html | 23243330 |  |
| possible-updates-sheet | yes | gws-gem | 200 |  | 0 |  |
| public-notices | yes | curl | 200 | html | 242953 |  |
| sec-edgar | yes | sec_declared_ua | 200 | json | 65102 |  |
| state-news | yes | cf_impersonate | 200 | html | 212203 |  |
| wvpa | yes | curl | 200 | html | 62117 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
