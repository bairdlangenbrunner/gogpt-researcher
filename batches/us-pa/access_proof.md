# Access proof: us-pa

Checked 2026-12-10T10:35:20. 23 of 23 sources proven; 0 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| achd-notice-pdf | yes | cf_impersonate, pdf_via_ladder | 200 | pdf | 6779 |  |
| achd-notices | yes | cf_impersonate | 200 | html | 293637 |  |
| achd-title-v | yes | cf_impersonate | 200 | html | 340058 |  |
| dep-air-permit-documents | yes | curl | 200 | pdf | 133787 |  |
| dep-air-permits-page | yes | curl | 200 | html | 491955 |  |
| dep-efacts | yes | curl | 200 | html | 25943 |  |
| epa-echo | yes | curl | 200 | json | 265 |  |
| irp-plans | yes | curl | 200 | pdf | 8750526 |  |
| local-allegheny | yes | curl | 200 | html | 815042 |  |
| local-beaver | yes | curl | 200 | html | 126084 |  |
| local-falls-township | yes | curl | 200 | html | 657368 |  |
| local-indiana | yes | curl | 200 | html | 183490 |  |
| local-lackawanna | yes | curl | 200 | html | 179816 |  |
| local-lancaster-westmoreland | yes | cf_impersonate | 200 | html | 480988 |  |
| local-luzerne | yes | curl | 200 | html | 1572768 |  |
| local-washington-greene | yes | disk_cache | 200 | html | 23848 |  |
| pa-bulletin | yes | curl | 200 | html | 7572 |  |
| phila-ams-notices | yes | curl | 200 | html | 306361 |  |
| pjm-rtep | yes | curl | 200 | pdf | 2499421 |  |
| puc-document-search | yes | curl | 200 | html | 90152 |  |
| puc-filed-pdf | yes | curl | 200 | pdf | 828273 |  |
| puc-large-load | yes | curl | 200 | html | 92653 |  |
| queues-pjm | yes | curl | 200 | html | 42143 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
