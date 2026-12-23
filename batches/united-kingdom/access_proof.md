# Access proof: united-kingdom

Checked 2026-12-21T17:51:34. 24 of 25 sources proven; 1 behind a person's action.

| id | ok | route | status | kind | bytes | reason or person |
|---|---|---|---|---|---|---|
| bff-comparison | yes | curl | 200 | html | 143904 |  |
| capacity-auctions | yes | curl | 200 | csv | 8332967 |  |
| captive-lng-sheet | yes | gws-gem | 200 | html | 0 |  |
| ccus-clusters | yes | curl | 200 | html | 68484 |  |
| data-centers | yes | curl | 200 | html | 79327 |  |
| dno-embedded-capacity | yes | curl | 200 | html | 270516 |  |
| dukes-5-11 | yes | curl | 200 | html | 132564 |  |
| ea-govuk-notices | yes | curl | 200 | json | 1160 |  |
| ea-public-register | yes | curl | 200 | csv | 206419 |  |
| ecu-scotland | yes | curl | 200 | html | 27276 |  |
| elexon-bm-units | yes | curl | 200 | json | 2204961 |  |
| local-planning-records | yes | curl | 200 | html | 195959 |  |
| national-plans | yes | curl | 200 | html | 1275364 |  |
| neso-tec-register | yes | curl | 200 | csv | 419193 |  |
| ni-planning | yes | curl | 200 | html | 52210 |  |
| niea-registers | NO | curl | 000 | html | 0 | PERSON: The register host public-registers.daera-ni.gov.uk does not answer connections from outside the United Kingdom (no reply on every rung of fetch.py and in real Chrome on 2026-12-21; the Wayback Machine holds one file copy and no search page). A person on a UK internet connection opens the register and saves the entries for the five Northern Ireland plants and any lead into scopes/united-kingdom/work/permits/niea/; until then the council and Department for Infrastructure planning files and the operators' own documents cover Northern Ireland. |
| nrw-register | yes | curl | 200 | html | 79960 |  |
| ofgem-licences | yes | curl | 200 | html | 195473 |  |
| operator-pages | yes | curl | 200 | html | 34450 |  |
| pins-nsip | yes | curl | 200 | csv | 224514 |  |
| possible-updates-sheet | yes | gws-gem | 200 | html | 0 |  |
| semo-ni-auctions | yes | curl | 200 | html | 74773 |  |
| sepa-register | yes | curl | 200 | json | 1930 |  |
| trade-press | yes | curl | 200 | html | 487407 |  |
| wales-sip-pedw | yes | curl | 200 | html | 28295 |  |

Samples are under the scope's work folder (`access/`), never committed. A NO with no PERSON line blocks the batch: fix the route (fetch.py --render, a harvester, the real document's address) and run the check again.
