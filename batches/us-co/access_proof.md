# Access proof: us-co

Checked 2026-12-10T14:09:17. 16 of 17 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| cdphe-hyland-air | yes | direct_post | 200 | json | 4947 |  |
| cdphe-inprogress-tableau | yes | curl | 200 | html | 1275 |  |
| cdphe-notices | yes | curl | 200 | html | 141882 |  |
| cdphe-title-v | yes | curl | 200 | html | 266136 |  |
| csu-front-range | yes | curl | 200 | html | 595238 |  |
| epa-echo | yes | curl | 200 | json | 348 |  |
| holycross-power-supply-roadmap | yes | curl | 200 | pdf | 11232921 |  |
| irp-plans | yes | curl | 200 | html | 1869756 |  |
| local-planning-records | yes | curl | 200 | html | 160888 |  |
| prpa-2024-irp | yes | curl | 200 | pdf | 7006676 |  |
| puc-efilings-docket | yes | curl | 200 | html | 1869756 |  |
| puc-efilings-document | yes | curl | 200 | pdf | 87916 |  |
| puc-efilings-list | yes | curl | 200 | html | 3903 |  |
| queues-lbnl | yes | cf_impersonate | 200 | html | 50765 |  |
| queues-spp | yes | curl | 200 | html | 772992 |  |
| queues-utility-oasis | NO | curl | 000 | html | 0 | PERSON: oasis.oati.com gave no reply on 2026-12-10 on any route from this network (plain request, browser fingerprint, host variants, Wayback has no copy of the queue tables). A person opens oasis.oati.com/PSCO in a browser, chooses the generator interconnection queue under the Interconnection menu (public, no sign-in) and exports the table; the same for TSGT (Tri-State), PRPA and BHCT; Colorado Springs Utilities posts its requests on csu.org. No script signs in. |
| tristate-resource-planning | yes | curl | 200 | html | 97800 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
