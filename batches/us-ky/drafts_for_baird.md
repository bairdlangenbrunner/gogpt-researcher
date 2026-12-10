# Kentucky: what only a person can do

Gate check of 2026-12-10 on the November batch. Packet `gogpt_batch_20261210_1226_ET_us-ky_update`. The staging is the November research with four records moved out because they are already in the database. No new research was run.

## Most important

1. Four records were taken off the review list because the December 10 export already holds their values: the equipment model and operator on one unit of plant L100000103932, the owner of plant L100001089536, and the status detail of plant L100001089535. The last plant was moved by you into Spurlock as unit 5 (G100001103240) on December 8. They are listed in `staging/applied_in_db.json`.
2. The review log holds 15 calls (14 accepted, 1 confirmed) out of about 330 records. The packet was built from all records, not only the accepted ones, so the rest still need a call on the review page.
3. The Kentucky Division for Air Quality draft permit that coverage pointed at (Bluegrass) had expired from the state site. Coverage now points at the Century Aluminum Sebree draft permit V-26-005, which loads.

## Requests to send

- McCracken County Fiscal Court clerk: the notice and agenda for the May 2, 2025 meeting. The county's address answers 404, its media listing is closed to the public, and no saved web copy exists.
- Pulaski County Fiscal Court clerk: the April 3, 2025 agenda and the minutes of the September 8, 2026 meeting. The county's media listing still names both files, but both answer 404 and no saved web copy exists.

## Addresses that moved

- Boone County Fiscal Court minutes: the addresses in the November harvest carry a wrong `government/boone_county_fiscal_court` prefix. Without it all 80 files open, at `https://www.boonecountyky.org/Documents/Government/Boone County Fiscal Court/...`.
- Louisville Metro Council attachments: the `louisville.legistar1.com/model/attachments` links answer 404. The same 107 files open through the Legistar web service, `https://webapi.legistar.com/v1/louisville/Matters/<matter id>/Attachments/<attachment id>/File`.
- Neither set is cited in a staged record. Both come from the harvest notes, so no edit changes.
