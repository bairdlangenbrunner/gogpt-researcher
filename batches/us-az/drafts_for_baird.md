# Arizona: what only a person can do

Batch of 2026-12-01. Packet `gogpt_batch_20261201_1514_ET_us-az_update`. Review page: Amalia's page, Arizona section.

## Most important

1. Look at the new plants first. The batch adds 9 plants: Steele Energy Center (1,420 MW), Sunridge Power (1,360 MW) and Eagle Eye Energy Center (700 MW) from Arizona Corporation Commission siting cases, Saddleback Generation Station (1,250 MW, announced), the North Loop turbines of Tucson Electric Power (107.8 MW, operating, missing from GEM), and four data center plants: ME-PHX Tech Campus (216 MW), Iron Mountain Phoenix, Microsoft El Mirage and Beale Infrastructure Tucson. The last three have capacity blank because no permit states a total.
2. Apache Generating Station: GT5 and GT6 are added as operating units of 60.5 MW each. EIA lists them as operating since 2025, and the cooperative says it commissioned two LM6000 turbines that year. GEM's existing GT7/8 record is a different pair. EIA's October 2026 table now lists GT7 and GT8 on its Canceled or Postponed sheet, so there is a question on that record asking whether its status should change.
3. Saguaro GT3 and GT4 (360 MW each, pre-construction) and the Cholla coal-to-gas units (Unit 1 and Unit 3 timepoint 2, 116 and 271 MW, announced, from the 2026 APS plan) are new units at existing plants.
4. One entity record: Arizona Public Service Co as owner of the new Saguaro units. Check it against the entity search before creating anything.

## Searches only a person can run

- Arizona Corporation Commission business search (arizonabusinesscenter.azcc.gov). Every route gets a Cloudflare check. Look up Steele Energy Center LLC, Sunridge Power LLC and EAGL LLC and note the members or managers. The adds stage each project company at 100% until a parent is known.
- Arizona Department of Environmental Quality permit pages that load only in a browser. Search for turbine and engine permits issued in 2025 and 2026.
- Utility transmission queues on OATI OASIS (APS, TEP, SRP). Open them in Chrome and save the active gas requests. This batch answered the queues from the copies that could be read.

## Requests to send

- Maricopa County Air Quality, permit P0013535 for Aligned Data Centers at 2500 West Union Hills Drive, Phoenix. Ask the permit desk (AQPermits) for the permit and technical support document. The notice of June 24, 2026 is all that could be read. It is a watch item until the generator count is known.
- Maricopa County Air Quality, draft permit for MECP1 Mesa 1 LLC, EdgeCore Mesa, facility F004157. Only a saved web copy exists and it did not load. Also a watch item.

## Clerks to email for meeting records

These bodies post no agendas or minutes a script can read. Ask each clerk for 2024 and later records that name a gas plant, a generator fleet or a data center power supply.

- Navajo County Clerk of the Board (928-524-4000). The county's agenda site holds only board and planning commission agendas from before 2024, and its pages link only to the meeting videos on YouTube. Ask for 2024 and later agendas and minutes that name Cholla Power Plant, its conversion to gas, or any other generation project.
- Casa Grande City Clerk.
- Eloy City Clerk.
- Coolidge City Clerk.
- Florence Town Clerk.
- Buckeye City Clerk.
- Queen Creek Town Clerk.
- Mohave County Clerk of the Board.
- Yuma County Clerk of the Board. Also ask whether any Invenergy gas plant has come before the board. Invenergy is a watch item because no site is named.
- La Paz County Clerk of the Board.

## Data center sites with no generator count

The Maricopa County permit lists and notices, saved copies of old county permit documents, state air permit notices and news were searched for each of these. None gave a generator count or rating. A permit request to Maricopa County for each would settle them: Microsoft Goodyear, Google Mesa, Meta Mesa, Apple Mesa, Novva Mesa, CyrusOne Chandler, QTS Phoenix, Stream Goodyear, Vantage Goodyear, NTT PH1 Mesa, Compass Goodyear, Tract Buckeye, Prime Phoenix, Zayo (facility F003358), Scottsdale AZS-1 (F002278), Dish (F043813) and the Harquahala Valley campus (cases CPA250009 and Z250027).

## Typing into the web form

- Other IDs: the confident missing codes are in `work/ids_us-arizona.md` under "IDs to add in the web UI".
- IRP checkboxes and the Notes line per utility: the `irp_box` and `irp_notes_draft` sheets of the actions workbook.

## Close calls to look at

- Griffin Energy Project is a watch item as a possible duplicate of the Copia Power record GEM already has.
- Five resource plan options (three from APS, one each from TEP and UNS Electric) are watch items because no site or developer is named.
- Grande Valley in Casa Grande and LMK-PHX were answered as under the bar from their draft permit tables. Confirm the totals before accepting.

## Gate check of 2026-12-10

Packet `gogpt_batch_20261210_1226_ET_us-az_update`, rebuilt from the same staging with a fresh export, validation report, queue and plan files, and access proof. It passes every gate, including the new access record. Nothing in the staging changed, so no follow-on folder was needed. Three sources still could not be opened after every route:

- The OATI queue pages for APS, TEP and SRP. The host has no address records from this machine. Open them in Chrome as above.
- The Arizona Corporation Commission business search service, which answers 401. Search it by hand as above.
- Tucson Electric Power's press release on ending coal at its Tucson plant, behind a Cloudflare check. The utility's infographic and a commission news item say the same thing and open.

Two addresses moved: Arizona Electric Power Cooperative is at aepco.com (aepco.coop has no address records), and the Salt River Project annual report for fiscal 2026 opens at its new content address, listed in `scopes/us-az/access_ledger.md`.
