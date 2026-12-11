# Access proof: us-oh

Checked 2026-12-10T14:03:49. 19 of 20 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| amp-plan | yes | cf_impersonate, pdf_via_ladder | 200 | pdf | 35358 |  |
| buckeye-plan | yes | curl | 200 | pdf | 1214782 |  |
| dis-case-record | yes | disk_cache | 200 | html | 146521 |  |
| dis-filing-pdf | yes | curl | 200 | html | 245 |  |
| duke-in-irp | yes | curl | 200 | pdf | 10856560 |  |
| duke-ky-irp | yes | curl | 200 | html | 258579 |  |
| echo-oh | yes | curl | 200 | json | 247 |  |
| epa-air-page | yes | curl | 200 | html | 198271 |  |
| epa-edoc-air | yes | curl | 200 | html | 52381 |  |
| epa-edoc-pdf | yes | curl | 200 | pdf | 20812778 |  |
| epa-public-notices | yes | curl | 200 | html | 155 |  |
| local-planning-records | yes | cf_clearance | 200 | html | 830145 |  |
| new-albany-media | yes | cf_clearance | 200 | json | 23637 |  |
| opsb-case-page | yes | curl | 200 | html | 197009 |  |
| opsb-dis-cases | NO | curl | 200 | html | 245 | PERSON: dis.puc.state.oh.us answers every plain request with an F5 'Request Rejected' page (245 bytes), and fetch.py's ladder reports that as a 200 and does not move on to Chrome, so access_check.py cannot prove it. scopes/us-oh/oh_dis.py reads it through a real Chrome that earns a clearance cookie and replays it (proven 2026-12-10: the case lists, case records and a 34 MB filing PDF). If the harvester fails twice, a person opens the case on the site in a normal browser, or reads the same case on the Power Siting Board's own page opsb.ohio.gov/cases/<case number>, which loads for any request. |
| opsb-site | yes | curl | 200 | html | 699328 |  |
| pjm-load | yes | curl | 200 | pdf | 8750526 |  |
| pjm-queue | yes | curl | 200 | html | 21090304 |  |
| pjm-rtep-ohio | yes | curl | 200 | pdf | 2797395 |  |
| puco-bulletins | yes | curl | 200 | html | 19704 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
