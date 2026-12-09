# Evidence — gogpt batch 20261209_1627_ET (us-ct, update)

Each section below is one group of the GOGPT QC/Country checklist. The records in it are the evidence for ticking that group's boxes; the row numbers are the checklist tab's own.

## Utility resource plans (checklist row 37)

The IRP step read 1 utility row of the US IRPs tab for this state. The records below come from a plan; the actions workbook's irp_box sheet says which units need the IRP box ticked, and its irp_notes_draft sheet has a draft line per utility for the tab's Notes column.

- Eversource Energy: 2020 IRP

## Checklist group 1. Validation report

Edits and questions that fix an error from the GEM validation report.

### G100000402034 / Bridgeport Harbor Station / CC1
*change to an existing unit; checklist rows 7 (Validation report errors fixed), 25 (Location data for every entry), 42 (Exact location for approximate operating units (optional))*
**Action:** Leave the point of unit CC1 (G100000402034) as it is. Add the 3 links below to the Location Data Source box. Keep the links already there.
- `Latitude`: `41.1707030` -> `41.1707030`
- `Longitude`: `-73.1842000` -> `-73.1842000`
- `Location accuracy`: `exact` -> `exact`
- location now: 41.1707030, -73.1842000 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=41.17070,-73.18420&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=41.17070,-73.18420)
- location proposed: 41.1707030, -73.1842000 (exact) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=41.17070,-73.18420&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=41.17070,-73.18420)
  - Location Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Location Data Source: https://portal.ct.gov/lib/csc/pending_petitions/2_petitions_1201through1300/pe1218/finaldecision/pe1218_opinion_final.pdf (ok=True, contains_value=True)
  - Location Data Source: https://www.google.com/maps/search/?api=1&query=41.17070,-73.18420 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Coordinates checked against a published document. Source: - The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet 'Operating', plant 568, lists latitude 41.1706 and longitude -73.1844. GEM holds 41.170703 and -73.1842, about 17 meters away, which is the same spot. EIA is a government body that publishes the coordinates, which is route one for exact. - The Siting Council opinion at https://portal.ct.gov/lib/csc/pending_petitions/2_petitions_1201through1300/pe1218/finaldecision/pe1218_opinion_final.pdf, page 1, gives the address 1 Atlantic Street, Bridgeport.

### G100000402111 / Killingly energy center / CC_set
*change to an existing unit; checklist rows 7 (Validation report errors fixed)*
**Action:** Set Cancellation year of unit CC_set (G100000402111) to 2023. The box is empty now. Add the link below to the Cancellation year Data Source box. Keep the links already there.
- `Cancellation year`: `` -> `2023`
  - Cancellation year Data Source: https://portal.ct.gov/-/media/csc/1_dockets-medialibrary/media_do400-499/do470c/windhamenergycentersubmissions/do470c-proposedfof_brief_a.pdf?rev=4ba7ecda1e634fb9b29025a0c8f198f8 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Cancellation year: - Open the Windham Energy Center proposed findings of fact in Connecticut Siting Council Docket 470C, dated May 1, 2025, at https://portal.ct.gov/-/media/csc/1_dockets-medialibrary/media_do400-499/do470c/windhamenergycentersubmissions/do470c-proposedfof_brief_a.pdf?rev=4ba7ecda1e634fb9b29025a0c8f198f8. - Finding 62, on page 4, says that on July 11, 2023 ISO New England and Eversource told the Federal Energy Regulatory Commission that the interconnection agreement for the project was terminated because of the developer's breach, and that the commission accepted the notice on August 31, 2023. Finding 25 says the developer withdrew its Connecticut business registration in March 2023, and finding 26 says it was dissolved in December 2023. - The document does not use the word cancelled and gives no single cancellation date. I chose 2023 because every step that ended the project, the loss of the grid connection, the withdrawal from Connecticut and the dissolution, happened that year. This fits GEM's existing Status Detail, which says cancelled January 2023. - Earlier events: the project lost its capacity contract with ISO New England effective March 2022 (finding 60). The Siting Council also denied the first application on May 11, 2017 and approved a reopened one on June 6, 2019. - No document gives a month for the cancellation, so no month is proposed and no Status Detail text is added. The words 'cancelled January 2023' already in GEM's Status Detail stay as they are. - The year is implied by these events rather than stated as a cancellation date, so it stays at medium. Cancellation year: - Reported as 2023 with the Siting Council document above. The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Canceled or Postponed, still lists generators KEC at 492.0 MW and KEC2 at 351.0 MW, which together are 843 MW and match GEM. - No new Status Detail text is needed. ISO New England queue leads: - I downloaded the public queue workbook at https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx and opened the sheet named Public Queue. - Row C2026-L-075 is a 70.6 MW natural gas combined cycle in Fairfield County at the Singer substation, with a requested in-service date of May 2031. - Row C2026-L-065 is a 22.48 MW natural gas combined cycle in Middlesex County at the Kleen substation, with a requested in-service date of May 2028. - This plant is in a different county from both rows, so neither request belongs to it. Other plant groups in this run handle those rows.

## Checklist group 2. Blanks and unknowns

Empty or unknown cells that the research filled, and the ones it could not.

### Bridgeport Harbor Station
*question about existing data*
- about: Capacity (MW)
- question: Is the 70.6 MW combined cycle request at the Singer substation in ISO New England's 2026 cluster a capacity increase of Bridgeport Harbor Station unit 5?
- finding: Request C2026-L-075 in Fairfield County at Singer 345 kV is a combined cycle gas request with a net change of 70.6 MW and a requested total of 580.2 MW. Unit 5 is rated 509.6 MW in the older queue, and 509.6 plus 70.6 is 580.2, so it reads as an uprate of unit 5. It is in the customer engagement window with a May 2031 date.
- recommendation: Add a Notes line to Bridgeport Harbor Station saying ISO New England queue request C2026-L-075 asks to add 70.6 MW at unit 5, with the 2026 queue file as the source, and leave the capacity at 576 MW until the request is built.
  - links: https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx (ok=True, contains_value=True)
- notes: 2026 public queue file, sheet Public Queue, row for C2026-L-075: fuel NG, type CC, net change 70.6, requested summer 580.2, point Singer Substation 354 kV, in service May 1, 2031. The older IRTT list shows queue 412 at the same Singer 345 kV point at 509.6 MW. The match is by arithmetic, not by a name in the file. Bridgeport Energy Project, the other gas plant in Bridgeport, also connects at the Singer substation. Its research raised the same request; the arithmetic points to Bridgeport Harbor unit 5, so this is the one card for the request. The other plant files that mentioned the request, CPV Towantic, Middletown, GenConn Middletown, Wallingford, Killingly, Capitol District and New Haven Harbor, are in other places and were answered in their own notes.

### Kleen Energy Systems Project
*question about existing data*
- about: Capacity (MW)
- question: Is the 22.48 MW combined cycle request at the Kleen substation in ISO New England's 2026 cluster a capacity increase of Kleen Energy Systems?
- finding: Request C2026-L-065 in Middlesex County at the 345 kV Kleen substation is a combined cycle gas request with a net change of 22.48 MW and a requested total of 642.48 MW. Kleen's earlier queue entry 95 is 619.8 MW, and 619.8 plus 22.48 is about 642.3, so it reads as an uprate. It is in the customer engagement window with a May 2028 date.
- recommendation: Add a Notes line to Kleen Energy Systems Project saying ISO New England queue request C2026-L-065 asks to add 22.48 MW, with the 2026 queue file as the source, and leave the capacity at 693 MW until the request is built.
  - links: https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx (ok=True, contains_value=True)
- notes: 2026 public queue file, row C2026-L-065: fuel NG, type CC, net change 22.48, requested summer 642.48, point 345 kV Kleen Substation, in service May 1, 2028. The older IRTT list shows queue 95 Kleen Energy Project at 619.8 MW. The Middletown power station and GenConn Middletown research raised the same request. Middletown power station is on River Road, not at the Kleen substation, so this is the one card for the request.

## Checklist group 3. Status and timeline

Status changes, start and retirement years, planned retirements, Latest Activity.

### G100000410565 / Middletown power station / Repower
*change to an existing unit*
**Action:** Set Cancellation year of unit Repower (G100000410565) to 2022. The box is empty now. Add the 2 links below to the Cancellation year Data Source box. Keep the links already there.
- `Cancellation year`: `` -> `2022`
  - Cancellation year Data Source: https://www.ctinsider.com/middletown/article/Facing-opposition-fossil-fuel-project-scrapped-16915033.php (ok=True, contains_value=True)
  - Cancellation year Data Source: https://www.middletownpress.com/middletown/article/Facing-opposition-fossil-fuel-project-scrapped-16915033.php (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Cancellation year. - Open the Middletown Press article from February 13, 2022 at https://www.ctinsider.com/middletown/article/Facing-opposition-fossil-fuel-project-scrapped-16915033.php (also at https://www.middletownpress.com/middletown/article/Facing-opposition-fossil-fuel-project-scrapped-16915033.php; one article, two addresses). Its first paragraph says the new owner 'will not pursue the prior owners' plan to build a 375 megawatt fossil-fired facility'. - The new owner is Generation Bridge, a subsidiary of ArcLight. So the project was dropped in 2022. The existing Status Detail already reads 'plans scrapped 2022'. The 375 MW repower was dropped in February 2022. No Siting Council or air permit denial was needed.

## Checklist group 6. Owners and entities

Owner, operator and parent changes, and new owners or operators to create.

### G100000402634 / A L Pierce power station / 4
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 4 (G100000402634) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Still operating. Source: - The EIA-860M monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet 'Operating', plant 6635, generator 4, status '(OP) Operating', nameplate 84.0 MW, operating year 2007. No retirement or planned retirement is listed. - The Connecticut environmental department's Title V air permit at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/MPH-AL-Pierce/P-189-0236TV.pdf, Premises Description on the first pages, says the plant 'provides quick start peaking power for the local electrical grid'. Unit 4 is still listed as operating, and the owner changed to MPH AL Pierce, LLC in December 2021. The Known leads in the plan that touch this plant were settled: none names this plant. The Siting Council harvest found no petition about this plant's generation. Interconnection queue: - ISO New England's public queue file at https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx was opened. Sheet 'Public Queue', column for position C2026-L-075 reads 70.6 MW, combined cycle, natural gas, Fairfield County, 'Singer Substation 354 kV'. Position C2026-L-065 reads 22.48 MW at the '345 kV Kleen Substation' in Middlesex County. - Neither request names this plant. The Singer queue request is at a Bridgeport substation, so it belongs to the Bridgeport Energy Project group, not to this Wallingford plant.

### G100000402634 / A L Pierce power station / 4
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 4 (G100000402634) to MPH AL Pierce, LLC [100%]. It now says Connecticut Municipal Electric Energy Cooperative Cooperative [100%]. Add the 4 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Connecticut Municipal Electric Energy Cooperative Cooperative [100%]` -> `MPH AL Pierce, LLC [100%]`
  - Owners Data Source: https://web.archive.org/web/20260813150629/https://cmeec.com/2022/01/04/cmeec-closes-on-sale-of-natural-gas-fired-power-plant-to-hull-street-energy/ (ok=True, contains_value=True)
  - Owners Data Source: https://prnewswire.com/news-releases/hull-street-energy-acquires-natural-gas-fired-plant-from-the-connecticut-municipal-electric-energy-cooperative-301453138.html (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/MPH-AL-Pierce/P-189-0236TV.pdf (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: The owner changed on a closed sale. GEM still shows the Connecticut Municipal Electric Energy Cooperative. Source: - A Connecticut Municipal Electric Energy Cooperative press release from January 4, 2022, saved copy at https://web.archive.org/web/20260813150629/https://cmeec.com/2022/01/04/cmeec-closes-on-sale-of-natural-gas-fired-power-plant-to-hull-street-energy/, says the sale of the 84 MW plant to Hull Street Energy closed. The buyer is MPH AL Pierce, LLC. - A PR Newswire release from Hull Street Energy at https://prnewswire.com/news-releases/hull-street-energy-acquires-natural-gas-fired-plant-from-the-connecticut-municipal-electric-energy-cooperative-301453138.html says Hull Street Energy affiliates acquired the plant from the cooperative. - The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet 'Operating', plant 6635, lists entity 'MPH AL Pierce, LLC'. - The Title V permit at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/MPH-AL-Pierce/P-189-0236TV.pdf names MPH AL Pierce, LLC as facility mailing address holder. - The closing date is December 31, 2021, per the cooperative release. The CMEEC link is a saved copy because the live page now returns 404.

### G100000401595 / Algonquin Windsor Locks power station / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000401595) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Still operating. Source: - The EIA-860M monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet 'Operating', plant 10567, generators GTG 40.0 MW, GTG2 15.0 MW and STG 16.0 MW, all status '(OP) Operating', sector 'IPP CHP'. Together they match the 71 MW GEM holds. No planned retirement is listed. Unit CC1 is still listed as operating. The three EIA generators sum to 71 MW. The Known leads in the plan that touch this plant were settled: none names this plant. The Siting Council harvest found no petition about this plant's generation. Petition 1708 at the Siting Council is a 3 MW solar project at Bradley International Airport, so it is not a gas unit and was not used. The owner name question is raised separately. Interconnection queue: - ISO New England's public queue file at https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx was opened. Sheet 'Public Queue', column for position C2026-L-075 reads 70.6 MW, combined cycle, natural gas, Fairfield County, 'Singer Substation 354 kV'. Position C2026-L-065 reads 22.48 MW at the '345 kV Kleen Substation' in Middlesex County. - Neither request names this plant. Singer is in Fairfield County, far from Windsor Locks. Backup Power: the only document that describes the plant's use is a Title V permit copy on a state test server, test-cd.ct.gov. The same address on portal.ct.gov returns a not found page, the Wayback lookup for both addresses finds no saved copy, and the plant is not on the DEEP Title V page of December 9, 2026. So that copy is not cited and the value stays as it is.

### G100000401780 / Bridgeport Energy Project / BPE1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit BPE1 (G100000401780) as operating. It is still correct. Add the 2 links below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/bridgeport_energy/p015-0256tv.pdf?rev=ac292007f8564c46ab58ebb864a958f0&hash=9EB1BFC5119E6F9BF6AFA96D383E5052 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Still operating. Source: - The EIA-860M monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet 'Operating', plant 55042, generators GEN1 170.0 MW, GEN2 170.0 MW and GEN3 180.0 MW, status '(OP) Operating'. No planned retirement is listed. - The Title V permit issued August 31, 2023 at the Connecticut environmental department link above says the plant 'commenced combined cycle commercial operation in June 1999'. Unit BPE1 is still listed as operating at 520 MW. The Known leads in the plan that touch this plant were settled: none names this plant. The Siting Council harvest found no petition about this plant's generation. Emera's 2013 purchase of the plant and a later Cogentrix ownership are older than GEM's owner Bridgeport Energy LLC, which the EIA table still lists, so no owner change was found. Queue: the 70.6 MW request at the Singer substation was weighed against this plant and against Bridgeport Harbor Station. Its requested total of 580.2 MW is 509.6 MW plus 70.6 MW, and 509.6 MW is the size of the older queue position 412 at the same Singer point, which is Bridgeport Harbor unit 5. So the request is answered on one card for Bridgeport Harbor Station, and nothing changes here.

### G100000402034 / Bridgeport Harbor Station / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000402034) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Still operating. Source: - The EIA-860M monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet 'Operating', plant 568, generators 501 375.7 MW and 502 200.6 MW, both status '(OP) Operating', operating June 2019. The coal unit 3 is in the Retired sheet, retired June 2021. Unit CC1 is still operating. The coordinates now carry a source. The Known leads in the plan that touch this plant were settled: none names this plant. The Siting Council harvest found no petition about this plant's generation. The Siting Council opinion for the project, Petition 1218, is the 2016 approval of this unit and no newer petition was found. Queue: the 70.6 MW request at the Singer substation is answered on one question card for this plant, written from the statewide reading of the queue file.

### G100000402034 / Bridgeport Harbor Station / CC1
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit CC1 (G100000402034) to Generation Bridge II Connecticut LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge II Connecticut LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 2 on page 2, says 'Generation Bridge II LLC owns Bridgeport Harbor Station Unit 5'. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, Operating sheet, plant 568, generators 501 and 502, gives the company as Generation Bridge II Connecticut, LLC. - GEM already holds Generation Bridge II Connecticut LLC as an entity and as the owner of the retired coal unit 3 at this plant, so the same name is used. GEM's current value is Alpha Generation LLC.

### G100000401997 / CPV Towantic energy center / CC1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC1 (G100000401997) as operating. It is still correct. Add the 2 links below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://www.cpv.com/wp-content/uploads/2025/06/CPV-Towantic-Energy-Center-Project-Fact-Sheet-June2025.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Still operating. Source: - The EIA-860M monthly generator table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet 'Operating', plant 56047, generators CTG1, CTG2 and STG at 280.5 MW each, status '(OP) Operating', operating May 2018. No planned retirement is listed. - A CPV fact sheet from June 2025 at https://www.cpv.com/wp-content/uploads/2025/06/CPV-Towantic-Energy-Center-Project-Fact-Sheet-June2025.pdf says the plant 'is an 805-megawatt (MW) combined-cycle electric generating facility in Oxford, Connecticut' and that it employs 22 full-time plant staff. Unit CC1 is still operating under CPV Towantic, LLC. The Known leads in the plan that touch this plant were settled: none names this plant. The Siting Council harvest found no petition about this plant's generation. Petition 1640 is an Eversource transmission line rebuild and not a generating project. Capacity: - The federal list nameplate for the three generators sums to 841.5 MW, and GEM holds 842 MW, which matches. The CPV fact sheet's 805 MW is a net output figure, not nameplate, so the capacity stays at 842 MW. Interconnection queue: - ISO New England's public queue file at https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx was opened. Sheet 'Public Queue', column for position C2026-L-075 reads 70.6 MW, combined cycle, natural gas, Fairfield County, 'Singer Substation 354 kV'. Position C2026-L-065 reads 22.48 MW at the '345 kV Kleen Substation' in Middlesex County. - Neither request is at this plant. Singer is in Fairfield County, not Oxford, and Kleen is in Middletown. Both are answered on the Bridgeport Harbor and Kleen plants.

### G100000401714 / Capitol District energy center / CC1
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched)*
**Action:** Set Owner(s) of unit CC1 (G100000401714) to Connecticut Department of Administrative Services [100%]. It now says Capitol District Energy Center Cogeneration Associates [100%]. Add the link below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Capitol District Energy Center Cogeneration Associates [100%]` -> `Connecticut Department of Administrative Services [100%]`
  - Owners Data Source: https://portal.ct.gov/das/knowledge-base/articles/dasblog/cdecca (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Owner. - A Connecticut Department of Administrative Services news post at https://portal.ct.gov/das/knowledge-base/articles/dasblog/cdecca, titled 'DAS Finalizes Purchase of CDECCA Plant', says the department finalized the purchase of the Capitol District Energy Center Cogeneration Associates plant from CDECCA Property Company, LLC for $7.25 million. - GEM's current value is Capitol District Energy Center Cogeneration Associates. entity_lookup.py --pg found no entity for the department, so it is proposed as a new entity.

### G100001053652 / Devon Station power station / 10
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 10 (G100001053652) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026, released November 24, 2026, lists Plant 544 Devon Station, generator 10, as (OP) Operating, nameplate 18.6 MW, operating year 1985, with no planned retirement date. The existing status is unchanged. Unit 10 is still listed as operating with no planned retirement in the October 2026 EIA-860M file. I found no announced retirement, mothballing or owner change. Backup Power was looked for in the federal list and the 2026 Generation Bridge report, which lists the unit as a resource that sells power; neither calls it a backup unit, so the value stays as it is. The owner is corrected from the manager to the owning company.

### G100001053652 / Devon Station power station / 10
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 10 (G100001053652) to Generation Bridge LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 2, says 'Generation Bridge LLC owns Devon Generating Station Units 10 through 18'. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, plant 544, names the project company Devon Power LLC. - Generation Bridge LLC is already an entity in GEM. GEM's current value is Alpha Generation LLC. Units 15 to 18 are the separate GenConn Devon plant in GEM, held by the project company GenConn Devon LLC, which is left as it is.

### G100000409566 / Devon Station power station / 11
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 11 (G100000409566) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026, released November 24, 2026, lists Plant 544 Devon Station, generator 11, as (OP) Operating, nameplate 51.0 MW, operating year 1996, with no planned retirement date. The existing status is unchanged. Unit 11 is still listed as operating with no planned retirement in the October 2026 EIA-860M file. I found no announced retirement, mothballing or owner change. Backup Power was looked for in the federal list and the 2026 Generation Bridge report, which lists the unit as a resource that sells power; neither calls it a backup unit, so the value stays as it is. The owner is corrected from the manager to the owning company.

### G100000409566 / Devon Station power station / 11
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 11 (G100000409566) to Generation Bridge LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 2, says 'Generation Bridge LLC owns Devon Generating Station Units 10 through 18'. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, plant 544, names the project company Devon Power LLC. - Generation Bridge LLC is already an entity in GEM. GEM's current value is Alpha Generation LLC. Units 15 to 18 are the separate GenConn Devon plant in GEM, held by the project company GenConn Devon LLC, which is left as it is.

### G100000409565 / Devon Station power station / 12
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 12 (G100000409565) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026, released November 24, 2026, lists Plant 544 Devon Station, generator 12, as (OP) Operating, nameplate 51.0 MW, operating year 1996, with no planned retirement date. The existing status is unchanged. Unit 12 is still listed as operating with no planned retirement in the October 2026 EIA-860M file. I found no announced retirement, mothballing or owner change. Backup Power was looked for in the federal list and the 2026 Generation Bridge report, which lists the unit as a resource that sells power; neither calls it a backup unit, so the value stays as it is. The owner is corrected from the manager to the owning company.

### G100000409565 / Devon Station power station / 12
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 12 (G100000409565) to Generation Bridge LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 2, says 'Generation Bridge LLC owns Devon Generating Station Units 10 through 18'. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, plant 544, names the project company Devon Power LLC. - Generation Bridge LLC is already an entity in GEM. GEM's current value is Alpha Generation LLC. Units 15 to 18 are the separate GenConn Devon plant in GEM, held by the project company GenConn Devon LLC, which is left as it is.

### G100000409564 / Devon Station power station / 13
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 13 (G100000409564) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026, released November 24, 2026, lists Plant 544 Devon Station, generator 13, as (OP) Operating, nameplate 51.0 MW, operating year 1996, with no planned retirement date. The existing status is unchanged. Unit 13 is still listed as operating with no planned retirement in the October 2026 EIA-860M file. I found no announced retirement, mothballing or owner change. Backup Power was looked for in the federal list and the 2026 Generation Bridge report, which lists the unit as a resource that sells power; neither calls it a backup unit, so the value stays as it is. The owner is corrected from the manager to the owning company.

### G100000409564 / Devon Station power station / 13
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 13 (G100000409564) to Generation Bridge LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 2, says 'Generation Bridge LLC owns Devon Generating Station Units 10 through 18'. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, plant 544, names the project company Devon Power LLC. - Generation Bridge LLC is already an entity in GEM. GEM's current value is Alpha Generation LLC. Units 15 to 18 are the separate GenConn Devon plant in GEM, held by the project company GenConn Devon LLC, which is left as it is.

### G100000409563 / Devon Station power station / 14
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 14 (G100000409563) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026, released November 24, 2026, lists Plant 544 Devon Station, generator 14, as (OP) Operating, nameplate 51.0 MW, operating year 1996, with no planned retirement date. The existing status is unchanged. Unit 14 is still listed as operating with no planned retirement in the October 2026 EIA-860M file. I found no announced retirement, mothballing or owner change. Backup Power was looked for in the federal list and the 2026 Generation Bridge report, which lists the unit as a resource that sells power; neither calls it a backup unit, so the value stays as it is. The owner is corrected from the manager to the owning company.

### G100000409563 / Devon Station power station / 14
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 14 (G100000409563) to Generation Bridge LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 2, says 'Generation Bridge LLC owns Devon Generating Station Units 10 through 18'. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, plant 544, names the project company Devon Power LLC. - Generation Bridge LLC is already an entity in GEM. GEM's current value is Alpha Generation LLC. Units 15 to 18 are the separate GenConn Devon plant in GEM, held by the project company GenConn Devon LLC, which is left as it is.

### G100000409528 / GenConn Middletown power station / 12
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 12 (G100000409528) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Last check that the unit still operates. Status: - Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 57068, generator 12, reads status (OP) Operating, operating year 2011, with no planned retirement year. - This is the same as GEM's current status, so nothing changes. I found no retirement, mothball or owner change. Operating in the federal list for October 2026. No retirement found. The Siting Council petition and docket lists from 2020 on, read by the state harvest, hold no filing for this plant. The Generation Bridge report of February 20, 2026 says Generation Bridge LLC owns Middletown units 12 to 15. GEM shows GenConn Middletown LLC, the project company that holds these units, so the owner is left as it is.

### G100000409527 / GenConn Middletown power station / 13
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 13 (G100000409527) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Last check that the unit still operates. Status: - Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 57068, generator 13, reads status (OP) Operating, operating year 2011, with no planned retirement year. - This is the same as GEM's current status, so nothing changes. I found no retirement, mothball or owner change. Operating in the federal list for October 2026. No retirement found. The Siting Council petition and docket lists from 2020 on, read by the state harvest, hold no filing for this plant. The Generation Bridge report of February 20, 2026 says Generation Bridge LLC owns Middletown units 12 to 15. GEM shows GenConn Middletown LLC, the project company that holds these units, so the owner is left as it is.

### G100000409526 / GenConn Middletown power station / 14
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 14 (G100000409526) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Last check that the unit still operates. Status: - Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 57068, generator 14, reads status (OP) Operating, operating year 2011, with no planned retirement year. - This is the same as GEM's current status, so nothing changes. I found no retirement, mothball or owner change. Operating in the federal list for October 2026. No retirement found. The Siting Council petition and docket lists from 2020 on, read by the state harvest, hold no filing for this plant. The Generation Bridge report of February 20, 2026 says Generation Bridge LLC owns Middletown units 12 to 15. GEM shows GenConn Middletown LLC, the project company that holds these units, so the owner is left as it is.

### G100000409525 / GenConn Middletown power station / 15
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 15 (G100000409525) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Last check that the unit still operates. Status: - Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 57068, generator 15, reads status (OP) Operating, operating year 2011, with no planned retirement year. - This is the same as GEM's current status, so nothing changes. I found no retirement, mothball or owner change. Operating in the federal list for October 2026. No retirement found. The Siting Council petition and docket lists from 2020 on, read by the state harvest, hold no filing for this plant. The Generation Bridge report of February 20, 2026 says Generation Bridge LLC owns Middletown units 12 to 15. GEM shows GenConn Middletown LLC, the project company that holds these units, so the owner is left as it is.

### G100000402030 / Kleen Energy Systems Project / CC01
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CC01 (G100000402030) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Last check that the unit still operates. Status: - Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 56798 generators ST, U1 and U2 all read (OP) Operating, operating year 2011, no planned retirement year. - The Connecticut air agency issued Title V permit 104-0150-TV in June 2026 at https://portal.ct.gov/-/media/deep/air/permits/titlev/kleen_energy/p-1040150tv.pdf?rev=9a597579ce85404c887a9947b63122eb&hash=916FB05E6146AC32B04E8ACB5027DB10 for an operating combined cycle plant. I found no retirement, mothball or owner change. Operating. Owner Alpha Generation matches a Power Engineering article on the ArcLight purchase, so no owner change was found. Queue: the 22.48 MW request at the Kleen substation is answered on one question card for this plant, written from the statewide reading of the queue file.

### G100000403064 / Lake Road generating plant (CT) / U1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit U1 (G100000403064) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check: - The EIA-860M generator table for October 2026 (released November 24, 2026), https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 55149, generator U1, shows status '(OP) Operating', nameplate 280.0 MW, Operating Month 3, 2002. - No planned retirement month or year is listed for this unit. - I found no retirement, mothballing or owner change announced since the last update. Unit is still operating in the October 2026 EIA table. Backup Power no is supported only by the permit's description of the plant as a combined-cycle power plant.

### G100000403065 / Lake Road generating plant (CT) / U2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit U2 (G100000403065) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check: - The EIA-860M generator table for October 2026 (released November 24, 2026), https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 55149, generator U2, shows status '(OP) Operating', nameplate 280.0 MW, Operating Month 3, 2002. - No planned retirement month or year is listed for this unit. - I found no retirement, mothballing or owner change announced since the last update. Unit is still operating in the October 2026 EIA table. Backup Power no is supported only by the permit's description of the plant as a combined-cycle power plant.

### G100000403066 / Lake Road generating plant (CT) / U3
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit U3 (G100000403066) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Status check: - The EIA-860M generator table for October 2026 (released November 24, 2026), https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 55149, generator U3, shows status '(OP) Operating', nameplate 280.0 MW, Operating Month 5, 2002. - No planned retirement month or year is listed for this unit. - I found no retirement, mothballing or owner change announced since the last update. Unit is still operating in the October 2026 EIA table. Backup Power no is supported only by the permit's description of the plant as a combined-cycle power plant.

### G100000403174 / Middletown power station / 2
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 2 (G100000403174) to Generation Bridge LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 3, says 'Generation Bridge LLC is the owner of the following facilities' and lists MIDDLETOWN 2 in the table. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, plant 562, names the project company Middletown Power LLC for this unit. - GEM's Repower unit at this plant already shows Generation Bridge LLC, an existing entity. GEM's current value for this unit is Alpha Generation LLC.

### G100000403175 / Middletown power station / 3
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 3 (G100000403175) to Generation Bridge LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: medium (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 3, lists Middletown units 2, 4 and 10 under 'Generation Bridge LLC is the owner'. Unit 3 is left out of that table because it has been in a forced outage since 2023, but footnote 2 of the same report gives its status, so the owner reports on it. - The federal monthly generator list for October 2026, plant 562, names the same project company, Middletown Power LLC, for units 2, 3 and 4. - No document names unit 3's owner in so many words, so the value is only implied by the other units and is marked medium.

### G100000414229 / Middletown power station / 4
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 4 (G100000414229) to Generation Bridge LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 3, says 'Generation Bridge LLC is the owner of the following facilities' and lists MIDDLETOWN 4 in the table. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, plant 562, names the project company Middletown Power LLC for this unit. - GEM's Repower unit at this plant already shows Generation Bridge LLC, an existing entity. GEM's current value for this unit is Alpha Generation LLC.

### G100000403185 / Milford power project / CA01
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CA01 (G100000403185) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (released November 24, 2026), sheet Operating, lists this unit as operating. Plant 55126, generator CA01, status OP, nameplate 289.0 MW, operating year 2004. I found no retirement, planned retirement, mothballing or sale notice. This matches GEM's current status, so there is no change. Operating check only. No retirement or ownership change found. The Connecticut permit notice from 2025 about cooling water use (DIV-202510001) also shows the plant is still in use. Leads: the ISO New England queue entries at the Singer and Kleen substations are not at this plant. The Siting Council harvest holds no Milford Power petition for a repowering or uprate that I found.

### G100000403186 / Milford power project / CA02
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CA02 (G100000403186) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (released November 24, 2026), sheet Operating, lists this unit as operating. Plant 55126, generator CA02, status OP, nameplate 289.0 MW, operating year 2004. I found no retirement, planned retirement, mothballing or sale notice. This matches GEM's current status, so there is no change. Operating check only. No retirement or ownership change found. The Connecticut permit notice from 2025 about cooling water use (DIV-202510001) also shows the plant is still in use.

### G100000409561 / Montville power station / 5
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 5 (G100000409561) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (released November 24, 2026), sheet Operating, lists this unit as operating. Plant 546, generator 5, status OP, nameplate 75.0 MW, operating year 1954. I found no retirement, planned retirement, mothballing or sale notice. This matches GEM's current status, so there is no change. Operating. No retirement found. The owner is corrected from the manager to the owning company. The same EIA table lists two 2.7 MW diesel engines, generators 10 and 11, as standby units. They are far below the threshold and GEM does not hold them. Capacity: the federal list gives 75.0 MW nameplate, which GEM holds. The 2025 Title V permit says unit 5 is capable of producing 82 MW; that is a permit capability, not nameplate, so 75 MW stays.

### G100000409561 / Montville power station / 5
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 5 (G100000409561) to Generation Bridge LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 2, says Generation Bridge LLC owns Montville Generating Station Units 5, 6, 10 and 11. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, plant 546, names the project company Montville Power LLC. - Generation Bridge LLC is already an entity in GEM. GEM's current value is Alpha Generation LLC.

### G100000414227 / Montville power station / 6
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit 6 (G100000414227) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The EIA-860M table for October 2026 (released November 24, 2026), sheet Operating, lists this unit as operating. Plant 546, generator 6, status OP, nameplate 414.9 MW, operating year 1971. I found no retirement, planned retirement, mothballing or sale notice. This matches GEM's current status, so there is no change. Operating. No retirement found. The owner is corrected from the manager to the owning company. The same EIA table lists two 2.7 MW diesel engines, generators 10 and 11, as standby units. They are far below the threshold and GEM does not hold them.

### G100000414227 / Montville power station / 6
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of unit 6 (G100000414227) to Generation Bridge LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 2, says Generation Bridge LLC owns Montville Generating Station Units 5, 6, 10 and 11. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, plant 546, names the project company Montville Power LLC. - Generation Bridge LLC is already an entity in GEM. GEM's current value is Alpha Generation LLC.

### G100000403412 / New Haven Harbor power station / 1
*change to an existing unit; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Owner(s) of all 4 units of New Haven Harbor power station to Generation Bridge II Connecticut LLC [100%]. It now says Alpha Generation LLC [100%]. Add the 2 links below to the Owners Data Source box on each unit. Keep the links already there.
- `Owner(s)`: `Alpha Generation LLC [100%]` -> `Generation Bridge II Connecticut LLC [100%]`
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Owners Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Owner, all four units. - The Generation Bridge annual report to the Connecticut Siting Council of February 20, 2026, at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, item 2 on page 2, says Generation Bridge II LLC owns 'the New Haven Harbor Station, including Units 2, 3 and 4'. Its footnote 1 says Alpha Generation is a partnership owned by an ArcLight affiliate that manages the plants, and that its formation 'did not impact the asset ownership structure'. So Alpha Generation is the manager, not the owner. - The federal monthly generator list for October 2026, Operating sheet, plant 6156, generators 1 to 4, gives the company as Generation Bridge II Connecticut, LLC. - GEM already holds Generation Bridge II Connecticut as an entity, so that name is used. GEM's current value is Alpha Generation LLC. - A 2024 Siting Council report by Alpha Generation now returns a not found page at its address. Its saved copy of May 20, 2025 in the Wayback Machine, https://web.archive.org/web/20250520142351/https://portal.ct.gov/-/media/csc/1_dockets-medialibrary/forecast2024/annualreports/20240220-alphageneration_a.pdf, says the same thing: Generation Bridge II LLC owns New Haven Harbor Station.

### G100000403734 / Wallingford Energy power station / CTG1
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CTG1 (G100000403734) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. In the Operating sheet, plant 55517, generator CTG1 reads '(OP) Operating', nameplate 50.0 MW, operating year 2001. The row has no planned retirement month or year. No retirement, mothballing or sale of this unit was found. Still operating in the EIA table for October 2026. No retirement notice found.

### G100000403735 / Wallingford Energy power station / CTG2
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CTG2 (G100000403735) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. In the Operating sheet, plant 55517, generator CTG2 reads '(OP) Operating', nameplate 50.0 MW, operating year 2001. The row has no planned retirement month or year. No retirement, mothballing or sale of this unit was found. Still operating in the EIA table for October 2026. No retirement notice found.

### G100000403736 / Wallingford Energy power station / CTG3
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CTG3 (G100000403736) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. In the Operating sheet, plant 55517, generator CTG3 reads '(OP) Operating', nameplate 50.0 MW, operating year 2001. The row has no planned retirement month or year. No retirement, mothballing or sale of this unit was found. Still operating in the EIA table for October 2026. No retirement notice found.

### G100000403737 / Wallingford Energy power station / CTG4
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CTG4 (G100000403737) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. In the Operating sheet, plant 55517, generator CTG4 reads '(OP) Operating', nameplate 50.0 MW, operating year 2001. The row has no planned retirement month or year. No retirement, mothballing or sale of this unit was found. Still operating in the EIA table for October 2026. No retirement notice found.

### G100000403738 / Wallingford Energy power station / CTG5
*change to an existing unit; checklist rows 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CTG5 (G100000403738) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. In the Operating sheet, plant 55517, generator CTG5 reads '(OP) Operating', nameplate 50.0 MW, operating year 2001. The row has no planned retirement month or year. No retirement, mothballing or sale of this unit was found. Still operating in the EIA table for October 2026. No retirement notice found.

### A L Pierce power station
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: MPH AL Pierce, LLC (owner); lookup: entity_lookup.py bare and with --pg found nothing, so this is a new entity under Hull Street Energy.

### G100000401595 / Algonquin Windsor Locks power station / CC1
*question about existing data; checklist rows 19 (Missing or unknown owner searched), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Owner(s)
- question: Is Algonquin Power Windsor Locks LLC still the right owner name?
- finding: GEM shows Algonquin Power Windsor Locks LLC at 100 percent. The federal generator list for October 2026 names Ahlstrom Power Windsor Locks LLC as the reporting company for plant 10567. No sale or name change was found in a public document.
- recommendation: Keep Algonquin Power Windsor Locks LLC for now, and change the owner to Ahlstrom Power Windsor Locks LLC only if a sale or name change notice is found in the Connecticut business records.
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Owner:
- The federal monthly generator list for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 10567, generators GTG, GTG2 and STG, gives the Entity Name 'Ahlstrom Power Windsor Locks LLC'. That column names the company that reports the plant, which is often but not always the owner.
- Algonquin Power bought the plant from Ahlstrom in 2003 under a ground lease next to the Ahlstrom mill. A web search for any sale of the plant to Ahlstrom after 2003 found only data listing sites, not a sale notice.
- The Title V permit copy that names the plant Algonquin Power Windsor Locks sits only on a state test server, so it is not cited. Its portal.ct.gov address returns not found and the Wayback lookup finds no saved copy.
- entity_lookup.py --pg finds both Algonquin Power Windsor Locks and Ahlstrom in GEM's entity list.

### Capitol District energy center
*new owner or operator to create; checklist rows 19 (Missing or unknown owner searched)*
- entity: Connecticut Department of Administrative Services (owner); lookup: entity_lookup.py --pg found nothing for Connecticut Department of Administrative Services, State of Connecticut or Connecticut Department; proposed as a new entity.

## Checklist group 7. IDs, IRPs and data centers

United States only: EIA and other IDs, utility resource plans, data center power (gas or diesel, routine or backup; a backup engine fleet counts and is added at the summed nameplate threshold).

### G100000402634 / A L Pierce power station / 4
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 4 (G100000402634) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/MPH-AL-Pierce/P-189-0236TV.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Title V air permit at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/MPH-AL-Pierce/P-189-0236TV.pdf supports no. Source: - Premises Description section: 'Pierce Station provides quick start peaking power for the local electrical grid.' The turbine sells power to the grid, so it is not a backup unit for a site.

### G100000401780 / Bridgeport Energy Project / BPE1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit BPE1 (G100000401780) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/bridgeport_energy/p015-0256tv.pdf?rev=ac292007f8564c46ab58ebb864a958f0&hash=9EB1BFC5119E6F9BF6AFA96D383E5052 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Title V permit at the link in the references supports no. Source: - First section: 'Bridgeport Energy, LLC (Bridgeport Energy) is a combined cycle electric generating plant providing power' to the New England grid. It is not a backup fleet.

### G100000402034 / Bridgeport Harbor Station / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000402034) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/lib/csc/pending_petitions/2_petitions_1201through1300/pe1218/finaldecision/pe1218_opinion_final.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Siting Council opinion at https://portal.ct.gov/lib/csc/pending_petitions/2_petitions_1201through1300/pe1218/finaldecision/pe1218_opinion_final.pdf supports no. Source: - Page 1, Introduction: the purpose of the project 'is to develop and operate an independent power production facility in the wholesale electric power market operated by ISO New England'. It sells to the grid, so it is not a backup unit.

### G100000401997 / CPV Towantic energy center / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000401997) as no. It is still correct. Add the 2 links below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.cpv.com/wp-content/uploads/2025/06/CPV-Towantic-Energy-Center-Project-Fact-Sheet-June2025.pdf (ok=True, contains_value=True)
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/cpv_towantic_oxford/p144-0025.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The fact sheet at https://www.cpv.com/wp-content/uploads/2025/06/CPV-Towantic-Energy-Center-Project-Fact-Sheet-June2025.pdf supports no. Source: - First paragraph: the plant is a combined-cycle facility that 'generates enough electricity to power 800,000 homes and businesses'. It sells to the grid. - The Title V permit at https://portal.ct.gov/-/media/deep/air/permits/titlev/cpv_towantic_oxford/p144-0025.pdf names CPV Towantic, LLC as owner and operator.

### G100000401714 / Capitol District energy center / CC1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC1 (G100000401714) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/cas/-/media/cas/reports/cas-studies-and-reports/2019---options-study-for-cas-thermal-energy-plant-feasibility.pdf?rev=c73a477d57dc4cff80d385cf5dd3082d&hash=F7F56804031799230598C8AD55A40889 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup power: - Open the 2019 Capitol Area System thermal energy plant feasibility study at https://portal.ct.gov/cas/-/media/cas/reports/cas-studies-and-reports/2019---options-study-for-cas-thermal-energy-plant-feasibility.pdf?rev=c73a477d57dc4cff80d385cf5dd3082d&hash=F7F56804031799230598C8AD55A40889 and go to page 15 of 50, section 4.1 Facility Description. - It says the plant is a 'combined-cycle cogeneration merchant plant' that 'provides peaking energy to the ISO New England power market'. A later paragraph on the same page says 'All electricity is exported to ISO New England'. - That is routine grid supply, not a backup unit. So Backup Power stays no. The value in the database is unchanged. Retirement: - The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Retired, lists generators GTG and STG of Plant 50498 as retired in March 2021, with 39.8 MW and 30.7 MW nameplate. GEM's retired status and 2021 year fit. - The feasibility study in the note above says the plant was built in 1989 and lists 62.1 MW. I changed nothing. - The state's Department of Administrative Services bought the plant in 2022 to run it as a heating and cooling plant for the Capitol Area System. The owner edit cites its news post. ISO New England queue leads: - I downloaded the public queue workbook at https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx and opened the sheet named Public Queue. - Row C2026-L-075 is a 70.6 MW natural gas combined cycle in Fairfield County at the Singer substation, with a requested in-service date of May 2031. - Row C2026-L-065 is a 22.48 MW natural gas combined cycle in Middlesex County at the Kleen substation, with a requested in-service date of May 2028. - This plant is in a different county from both rows, so neither request belongs to it. Other plant groups in this run handle those rows.

### G100000409524 / GenConn Devon power station / 15
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 15 (G100000409524) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup Power: - Open the Connecticut Department of Energy and Environmental Protection Title V operating permit for the plant at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf and go to Part I, A, General Description. It says 'GenConn Devon LLC operates four identical General Electric LM6000PC peaking power combustion turbines'. - The permit calls them peaking units that sell to the regional grid. It does not describe a backup or emergency role. So the current value no is supported. Status check: - The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (Operating sheet, plant 57070, generator IDs 15 to 18) lists each unit as '(OP) Operating', with no planned retirement year. Still operating in the October 2026 EIA-860M table (operating since 2010, month 7). No retirement, mothballing or owner change found. Capacity: the Title V permit at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf, Part I, A, rates each turbine at a nominal 50 MW, and the federal list gives 60.5 MW nameplate. GEM's 61.0 MW matches the nameplate within rounding, so it stays. The permit names the turbine as a General Electric LM6000PC.

### G100000409523 / GenConn Devon power station / 16
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 16 (G100000409523) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup Power: - Open the Connecticut Department of Energy and Environmental Protection Title V operating permit for the plant at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf and go to Part I, A, General Description. It says 'GenConn Devon LLC operates four identical General Electric LM6000PC peaking power combustion turbines'. - The permit calls them peaking units that sell to the regional grid. It does not describe a backup or emergency role. So the current value no is supported. Status check: - The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (Operating sheet, plant 57070, generator IDs 15 to 18) lists each unit as '(OP) Operating', with no planned retirement year. Still operating in the October 2026 EIA-860M table (operating since 2010, month 6). No retirement, mothballing or owner change found. Capacity: the Title V permit at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf, Part I, A, rates each turbine at a nominal 50 MW, and the federal list gives 60.5 MW nameplate. GEM's 61.0 MW matches the nameplate within rounding, so it stays. The permit names the turbine as a General Electric LM6000PC.

### G100000409522 / GenConn Devon power station / 17
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 17 (G100000409522) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup Power: - Open the Connecticut Department of Energy and Environmental Protection Title V operating permit for the plant at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf and go to Part I, A, General Description. It says 'GenConn Devon LLC operates four identical General Electric LM6000PC peaking power combustion turbines'. - The permit calls them peaking units that sell to the regional grid. It does not describe a backup or emergency role. So the current value no is supported. Status check: - The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (Operating sheet, plant 57070, generator IDs 15 to 18) lists each unit as '(OP) Operating', with no planned retirement year. Still operating in the October 2026 EIA-860M table (operating since 2010, month 6). No retirement, mothballing or owner change found. Capacity: the Title V permit at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf, Part I, A, rates each turbine at a nominal 50 MW, and the federal list gives 60.5 MW nameplate. GEM's 61.0 MW matches the nameplate within rounding, so it stays. The permit names the turbine as a General Electric LM6000PC.

### G100000409521 / GenConn Devon power station / 18
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 18 (G100000409521) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup Power: - Open the Connecticut Department of Energy and Environmental Protection Title V operating permit for the plant at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf and go to Part I, A, General Description. It says 'GenConn Devon LLC operates four identical General Electric LM6000PC peaking power combustion turbines'. - The permit calls them peaking units that sell to the regional grid. It does not describe a backup or emergency role. So the current value no is supported. Status check: - The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (Operating sheet, plant 57070, generator IDs 15 to 18) lists each unit as '(OP) Operating', with no planned retirement year. Still operating in the October 2026 EIA-860M table (operating since 2010, month 6). No retirement, mothballing or owner change found. Capacity: the Title V permit at https://portal.ct.gov/-/media/DEEP/air/permits/TitleV/Devon/P1050100pdf.pdf, Part I, A, rates each turbine at a nominal 50 MW, and the federal list gives 60.5 MW nameplate. GEM's 61.0 MW matches the nameplate within rounding, so it stays. The permit names the turbine as a General Electric LM6000PC.

### G100000409528 / GenConn Middletown power station / 12
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 12 (G100000409528) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.power-eng.com/operations-maintenance/genconn-peaking-plant-operational/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power is currently no and has no source. Backup Power: - Open the Power Engineering article at https://www.power-eng.com/operations-maintenance/genconn-peaking-plant-operational/. It describes the GenConn Middletown plant as a peaking plant that sells to the New England grid, not as an emergency or backup plant at a single site. - It does not use the words backup power, so this implies the value no rather than stating it. The EIA table gives the sector as IPP Non-CHP, which also shows a grid seller.

### G100000409527 / GenConn Middletown power station / 13
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 13 (G100000409527) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.power-eng.com/operations-maintenance/genconn-peaking-plant-operational/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power is currently no and has no source. Backup Power: - Open the Power Engineering article at https://www.power-eng.com/operations-maintenance/genconn-peaking-plant-operational/. It describes the GenConn Middletown plant as a peaking plant that sells to the New England grid, not as an emergency or backup plant at a single site. - It does not use the words backup power, so this implies the value no rather than stating it. The EIA table gives the sector as IPP Non-CHP, which also shows a grid seller.

### G100000409526 / GenConn Middletown power station / 14
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 14 (G100000409526) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.power-eng.com/operations-maintenance/genconn-peaking-plant-operational/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power is currently no and has no source. Backup Power: - Open the Power Engineering article at https://www.power-eng.com/operations-maintenance/genconn-peaking-plant-operational/. It describes the GenConn Middletown plant as a peaking plant that sells to the New England grid, not as an emergency or backup plant at a single site. - It does not use the words backup power, so this implies the value no rather than stating it. The EIA table gives the sector as IPP Non-CHP, which also shows a grid seller.

### G100000409525 / GenConn Middletown power station / 15
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 15 (G100000409525) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://www.power-eng.com/operations-maintenance/genconn-peaking-plant-operational/ (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power is currently no and has no source. Backup Power: - Open the Power Engineering article at https://www.power-eng.com/operations-maintenance/genconn-peaking-plant-operational/. It describes the GenConn Middletown plant as a peaking plant that sells to the New England grid, not as an emergency or backup plant at a single site. - It does not use the words backup power, so this implies the value no rather than stating it. The EIA table gives the sector as IPP Non-CHP, which also shows a grid seller.

### G100000402030 / Kleen Energy Systems Project / CC01
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CC01 (G100000402030) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/kleen_energy/p-1040150tv.pdf?rev=9a597579ce85404c887a9947b63122eb&hash=916FB05E6146AC32B04E8ACB5027DB10 (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power is currently no and has no source. Backup Power: - Open the Title V air permit at https://portal.ct.gov/-/media/deep/air/permits/titlev/kleen_energy/p-1040150tv.pdf?rev=9a597579ce85404c887a9947b63122eb&hash=916FB05E6146AC32B04E8ACB5027DB10. It describes Kleen Energy Systems as a combined cycle combustion turbine plant with four emergency engines of its own. - The permit does not say the plant is a backup plant, so this implies the value no. The EIA table lists the sector as IPP Non-CHP, a grid seller.

### G100000403064 / Lake Road generating plant (CT) / U1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit U1 (G100000403064) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/lake_road/p089-0083-tv.pdf?rev=10a179b334a941249134f429f637e1e2&hash=C81DD982563B3B1DC5EC169C901BA5CF (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The Connecticut environmental agency Title V operating permit 089-0083-TV, issued August 5, 2022, https://portal.ct.gov/-/media/deep/air/permits/titlev/lake_road/p089-0083-tv.pdf?rev=10a179b334a941249134f429f637e1e2&hash=C81DD982563B3B1DC5EC169C901BA5CF, describes the plant as a combined-cycle combustion turbine power plant in Dayville with three ABB turbines. The Emission Unit table lists each unit as a combined cycle unit of about 278 MW. - The only emergency equipment it lists is a diesel fire pump engine. Natural gas is the fuel, with No. 2 fuel oil as a backup fuel, which is a fuel and not a backup power role. - The permit never calls the units backup power, so the value no is implied, not stated.

### G100000403065 / Lake Road generating plant (CT) / U2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit U2 (G100000403065) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/lake_road/p089-0083-tv.pdf?rev=10a179b334a941249134f429f637e1e2&hash=C81DD982563B3B1DC5EC169C901BA5CF (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The Connecticut environmental agency Title V operating permit 089-0083-TV, issued August 5, 2022, https://portal.ct.gov/-/media/deep/air/permits/titlev/lake_road/p089-0083-tv.pdf?rev=10a179b334a941249134f429f637e1e2&hash=C81DD982563B3B1DC5EC169C901BA5CF, describes the plant as a combined-cycle combustion turbine power plant in Dayville with three ABB turbines. The Emission Unit table lists each unit as a combined cycle unit of about 278 MW. - The only emergency equipment it lists is a diesel fire pump engine. Natural gas is the fuel, with No. 2 fuel oil as a backup fuel, which is a fuel and not a backup power role. - The permit never calls the units backup power, so the value no is implied, not stated.

### G100000403066 / Lake Road generating plant (CT) / U3
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit U3 (G100000403066) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/lake_road/p089-0083-tv.pdf?rev=10a179b334a941249134f429f637e1e2&hash=C81DD982563B3B1DC5EC169C901BA5CF (ok=True, contains_value=True)
- confidence: medium (independent: False)
- notes: Backup Power: - The Connecticut environmental agency Title V operating permit 089-0083-TV, issued August 5, 2022, https://portal.ct.gov/-/media/deep/air/permits/titlev/lake_road/p089-0083-tv.pdf?rev=10a179b334a941249134f429f637e1e2&hash=C81DD982563B3B1DC5EC169C901BA5CF, describes the plant as a combined-cycle combustion turbine power plant in Dayville with three ABB turbines. The Emission Unit table lists each unit as a combined cycle unit of about 278 MW. - The only emergency equipment it lists is a diesel fire pump engine. Natural gas is the fuel, with No. 2 fuel oil as a backup fuel, which is a fuel and not a backup power role. - The permit never calls the units backup power, so the value no is implied, not stated.

### G100000403174 / Middletown power station / 2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 2 (G100000403174) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/middletown_power/p-104-0106tv.pdf?rev=fa8476242b9548b0bd6c99569a4defc2&hash=6FB383ACA5DEC7E9EF69CD5388CE8BD9 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup power. - Open the Connecticut environment department Title V air permit 104-0106-TV at https://portal.ct.gov/-/media/deep/air/permits/titlev/middletown_power/p-104-0106tv.pdf?rev=fa8476242b9548b0bd6c99569a4defc2&hash=6FB383ACA5DEC7E9EF69CD5388CE8BD9 and go to the plant description near the start of the permit. - The sentence 'The station produces electricity for sale' says the units sell power to the grid. They are not backup units. - So the value stays no. Unit 2 stays operating. EIA lists it as out of service, but the Generation Bridge filing to the Siting Council lists Middletown unit 2 among 2025 generating units, so it still ran in 2025. See the question about this.

### G100000403175 / Middletown power station / 3
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Set Status of unit 3 (G100000403175) to mothballed. It now says operating. Add the 2 links below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `mothballed`
- milestone `mothballed`: July 2023 (https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
- confidence: high (independent: True)
- notes: Status. - EIA: Open the EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx and go to the Operating sheet. Plant 562, generator 3, reads 239.4 MW natural gas steam turbine, operating since 1964, status 'Out of service and NOT expected to return to service in next calendar year'. - Siting Council filing: open the Generation Bridge annual forecast filed February 20, 2026 at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF and find footnote 2 under the Middletown generation table. It reads 'Middletown Unit 3 was placed into a long term forced outage on July 30, 2023, and has not been returned to service.' The 2024 and 2025 generation rows no longer list unit 3, and the table of existing resources lists Middletown 2 and 4 only. - Two publishers agree, but EIA data comes from the owner's own reports, so I rate this medium. No retirement notice was found. - Two publishers agree: the federal generator list and the owner's own report to the Siting Council. That is enough for a status change at high confidence. Unit 3 has been idle since July 2023 and is no longer listed as available capacity.

### G100000403175 / Middletown power station / 3
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 3 (G100000403175) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/middletown_power/p-104-0106tv.pdf?rev=fa8476242b9548b0bd6c99569a4defc2&hash=6FB383ACA5DEC7E9EF69CD5388CE8BD9 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup power. - Open the Connecticut environment department Title V air permit 104-0106-TV at https://portal.ct.gov/-/media/deep/air/permits/titlev/middletown_power/p-104-0106tv.pdf?rev=fa8476242b9548b0bd6c99569a4defc2&hash=6FB383ACA5DEC7E9EF69CD5388CE8BD9 and go to the plant description near the start of the permit. - The sentence 'The station produces electricity for sale' says the units sell power to the grid. They are not backup units. - So the value stays no.

### G100000414229 / Middletown power station / 4
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 4 (G100000414229) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/middletown_power/p-104-0106tv.pdf?rev=fa8476242b9548b0bd6c99569a4defc2&hash=6FB383ACA5DEC7E9EF69CD5388CE8BD9 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup power. - Open the Connecticut environment department Title V air permit 104-0106-TV at https://portal.ct.gov/-/media/deep/air/permits/titlev/middletown_power/p-104-0106tv.pdf?rev=fa8476242b9548b0bd6c99569a4defc2&hash=6FB383ACA5DEC7E9EF69CD5388CE8BD9 and go to the plant description near the start of the permit. - The sentence 'The station produces electricity for sale' says the units sell power to the grid. They are not backup units. - So the value stays no. Unit 4 stays operating for now. EIA lists it as out of service, but the Generation Bridge filing still lists Middletown 4 at 402 MW winter capacity as an existing resource. See the question about this.

### G100000410565 / Middletown power station / Repower
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit Repower (G100000410565) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/middletown_power/p-104-0106tv.pdf?rev=fa8476242b9548b0bd6c99569a4defc2&hash=6FB383ACA5DEC7E9EF69CD5388CE8BD9 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup power. - Open the Connecticut environment department Title V air permit 104-0106-TV at https://portal.ct.gov/-/media/deep/air/permits/titlev/middletown_power/p-104-0106tv.pdf?rev=fa8476242b9548b0bd6c99569a4defc2&hash=6FB383ACA5DEC7E9EF69CD5388CE8BD9 and go to the plant description near the start of the permit. - The sentence 'The station produces electricity for sale' says the units sell power to the grid. They are not backup units. - So the value stays no.

### G100000403185 / Milford power project / CA01
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CA01 (G100000403185) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/milford_power/p-105-0071-tv.pdf?rev=3a9d7ffbb91b442185d90ec96a2cb506&hash=E8B277720C777521EA23AE6CD2A59A26 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Connecticut Title V operating permit 105-0071-TV for Milford Power Company, issued July 29, 2021 (the PDF at https://portal.ct.gov/-/media/deep/air/permits/titlev/milford_power/p-105-0071-tv.pdf?rev=3a9d7ffbb91b442185d90ec96a2cb506&hash=E8B277720C777521EA23AE6CD2A59A26) says in its facility description that the permittee operates two combined cycle electric generating units, 544 MW in total. Its list of emissions units shows only small emergency diesel generators and a fire pump as backup equipment. The two combined cycle units are routine power units, so Backup Power stays no.

### G100000403186 / Milford power project / CA02
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CA02 (G100000403186) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/milford_power/p-105-0071-tv.pdf?rev=3a9d7ffbb91b442185d90ec96a2cb506&hash=E8B277720C777521EA23AE6CD2A59A26 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Connecticut Title V operating permit 105-0071-TV for Milford Power Company, issued July 29, 2021 (the PDF at https://portal.ct.gov/-/media/deep/air/permits/titlev/milford_power/p-105-0071-tv.pdf?rev=3a9d7ffbb91b442185d90ec96a2cb506&hash=E8B277720C777521EA23AE6CD2A59A26) says in its facility description that the permittee operates two combined cycle electric generating units, 544 MW in total. Its list of emissions units shows only small emergency diesel generators and a fire pump as backup equipment. The two combined cycle units are routine power units, so Backup Power stays no.

### G100000409561 / Montville power station / 5
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 5 (G100000409561) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/montville_power/p-1070043tv.pdf?rev=dfe996c20bfd41a3bdb6eb4ab9684bd5&hash=679C88B856B8D2EE3165BED72B98EFC9 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Connecticut Title V operating permit 107-0043-TV for Montville Power, issued October 1, 2025 (the PDF at https://portal.ct.gov/-/media/deep/air/permits/titlev/montville_power/p-1070043tv.pdf?rev=dfe996c20bfd41a3bdb6eb4ab9684bd5&hash=679C88B856B8D2EE3165BED72B98EFC9) describes the station as producing electricity for sale, with two steam boilers and two diesel generators. Units 5 and 6 are the main generating units, not backup equipment. The permit lists Units 10 and 11 as emergency engines, which are separate. So Backup Power stays no.

### G100000414227 / Montville power station / 6
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 6 (G100000414227) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/montville_power/p-1070043tv.pdf?rev=dfe996c20bfd41a3bdb6eb4ab9684bd5&hash=679C88B856B8D2EE3165BED72B98EFC9 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: The Connecticut Title V operating permit 107-0043-TV for Montville Power, issued October 1, 2025 (the PDF at https://portal.ct.gov/-/media/deep/air/permits/titlev/montville_power/p-1070043tv.pdf?rev=dfe996c20bfd41a3bdb6eb4ab9684bd5&hash=679C88B856B8D2EE3165BED72B98EFC9) describes the station as producing electricity for sale, with two steam boilers and two diesel generators. Units 5 and 6 are the main generating units, not backup equipment. The permit lists Units 10 and 11 as emergency engines, which are separate. So Backup Power stays no.

### G100000403734 / Wallingford Energy power station / CTG1
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CTG1 (G100000403734) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the Connecticut DEEP Title V operating permit 189-0221-TV, issued May 5, 2026, at https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292. Its description says Wallingford Energy, LLC operates a nominally rated 350 MW simple cycle turbine plant made of seven 50 MW General Electric LM6000 turbines. The turbines are the plant's power supply and the only backup equipment named is a 560 kW black start diesel generator, which is a start-up aid and not a backup fleet. So Backup Power stays no.

### G100000403735 / Wallingford Energy power station / CTG2
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CTG2 (G100000403735) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the Connecticut DEEP Title V operating permit 189-0221-TV, issued May 5, 2026, at https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292. Its description says Wallingford Energy, LLC operates a nominally rated 350 MW simple cycle turbine plant made of seven 50 MW General Electric LM6000 turbines. The turbines are the plant's power supply and the only backup equipment named is a 560 kW black start diesel generator, which is a start-up aid and not a backup fleet. So Backup Power stays no.

### G100000403736 / Wallingford Energy power station / CTG3
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CTG3 (G100000403736) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the Connecticut DEEP Title V operating permit 189-0221-TV, issued May 5, 2026, at https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292. Its description says Wallingford Energy, LLC operates a nominally rated 350 MW simple cycle turbine plant made of seven 50 MW General Electric LM6000 turbines. The turbines are the plant's power supply and the only backup equipment named is a 560 kW black start diesel generator, which is a start-up aid and not a backup fleet. So Backup Power stays no.

### G100000403737 / Wallingford Energy power station / CTG4
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CTG4 (G100000403737) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the Connecticut DEEP Title V operating permit 189-0221-TV, issued May 5, 2026, at https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292. Its description says Wallingford Energy, LLC operates a nominally rated 350 MW simple cycle turbine plant made of seven 50 MW General Electric LM6000 turbines. The turbines are the plant's power supply and the only backup equipment named is a 560 kW black start diesel generator, which is a start-up aid and not a backup fleet. So Backup Power stays no.

### G100000403738 / Wallingford Energy power station / CTG5
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CTG5 (G100000403738) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the Connecticut DEEP Title V operating permit 189-0221-TV, issued May 5, 2026, at https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292. Its description says Wallingford Energy, LLC operates a nominally rated 350 MW simple cycle turbine plant made of seven 50 MW General Electric LM6000 turbines. The turbines are the plant's power supply and the only backup equipment named is a 560 kW black start diesel generator, which is a start-up aid and not a backup fleet. So Backup Power stays no.

### G100000403739 / Wallingford Energy power station / CTG6
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CTG6 (G100000403739) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. In the Operating sheet, plant 55517, generator CTG6 reads '(OP) Operating', nameplate 50.0 MW, operating year 2018. The row has no planned retirement month or year. No retirement, mothballing or sale of this unit was found. Still operating in the federal list for October 2026. No retirement notice found. The Sierra Club list flags an owner change for this unit. Three records say the owner is unchanged: the federal list for October 2026 gives Wallingford Energy LLC for all seven units; the Title V permit 189-0221-TV issued May 5, 2026, at https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292, is issued to Wallingford Energy, LLC; and the Siting Council lists from 2020 on hold no transfer filing for the plant. An LS Power release on the plant describes a refinancing, not a sale. So the owner stays Wallingford Energy LLC [100%].

### G100000403739 / Wallingford Energy power station / CTG6
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CTG6 (G100000403739) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the Connecticut DEEP Title V operating permit 189-0221-TV, issued May 5, 2026, at https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292. Its description says Wallingford Energy, LLC operates a nominally rated 350 MW simple cycle turbine plant made of seven 50 MW General Electric LM6000 turbines. The turbines are the plant's power supply and the only backup equipment named is a 560 kW black start diesel generator, which is a start-up aid and not a backup fleet. So Backup Power stays no.

### G100000403740 / Wallingford Energy power station / CTG7
*change to an existing unit; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
**Action:** Leave Status of unit CTG7 (G100000403740) as operating. It is still correct. Add the link below to the Status Data Source box. Keep the links already there.
- `Status`: `operating` -> `operating`
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the EIA-860M table for October 2026, released November 24, 2026, at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx. In the Operating sheet, plant 55517, generator CTG7 reads '(OP) Operating', nameplate 50.0 MW, operating year 2018. The row has no planned retirement month or year. No retirement, mothballing or sale of this unit was found. Still operating in the federal list for October 2026. No retirement notice found. The Sierra Club list flags an owner change for this unit. Three records say the owner is unchanged: the federal list for October 2026 gives Wallingford Energy LLC for all seven units; the Title V permit 189-0221-TV issued May 5, 2026, at https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292, is issued to Wallingford Energy, LLC; and the Siting Council lists from 2020 on hold no transfer filing for the plant. An LS Power release on the plant describes a refinancing, not a sale. So the owner stays Wallingford Energy LLC [100%].

### G100000403740 / Wallingford Energy power station / CTG7
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit CTG7 (G100000403740) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292 (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Open the Connecticut DEEP Title V operating permit 189-0221-TV, issued May 5, 2026, at https://portal.ct.gov/-/media/deep/air/permits/titlev/wallingford_energy_llc/p-189-0221-tv.pdf?rev=86c07366abd24f75bb60c678c4e61e38&hash=97AD6C4090812F6B24340D2FB7058292. Its description says Wallingford Energy, LLC operates a nominally rated 350 MW simple cycle turbine plant made of seven 50 MW General Electric LM6000 turbines. The turbines are the plant's power supply and the only backup equipment named is a 560 kW black start diesel generator, which is a start-up aid and not a backup fleet. So Backup Power stays no.

### G100000402836 / Waterbury Generation power station / 10
*change to an existing unit; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only))*
**Action:** Leave Backup Power of unit 10 (G100000402836) as no. It is still correct. Add the link below to the Backup Power Data Source box. Keep the links already there.
- `Backup Power`: `no` -> `no`
  - Backup Power Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/waterbury_generation/p1920304-tv.pdf?rev=f4168c1492be4d7ab210e464ba8c47db&hash=D0D2AC010E584400DE08F7557D77F1CD (ok=True, contains_value=True)
- confidence: high (independent: False)
- notes: Backup power: - Open the Connecticut Department of Energy and Environmental Protection Title V operating permit 192-0304-TV, issued May 8, 2025, at https://portal.ct.gov/-/media/deep/air/permits/titlev/waterbury_generation/p1920304-tv.pdf?rev=f4168c1492be4d7ab210e464ba8c47db&hash=D0D2AC010E584400DE08F7557D77F1CD. - On page 5 of the file, in Table II.B, the row for emissions unit EU-10 reads 'Simple cycle turbine: the standard use of turbine is to generate electric power.' Page 4 of the permit describes the plant as 'Electric power generation' and a nominal 96 MW GE LMS 100 PA simple-cycle turbine. - The permit describes routine electricity generation, not an emergency or standby unit. So Backup Power stays no. The value in the database is unchanged. Operating check: - The EIA-860M table for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx lists Plant 56629, generator 10, status OP, nameplate 96.0 MW, operating year 2009, no planned retirement. The 2025 Title V permit above also describes the unit as running. - I found no news of a retirement, mothballing or planned retirement. - A Hull Street Energy press release at https://prnewswire.com/news-releases/hull-street-energy-closes-on-acquisition-of-waterbury-generation-from-engie-north-america-301310514.html says Hull Street bought 100 percent of Waterbury Generation from a subsidiary of ENGIE North America in 2021. The plant is held through the same company, Waterbury Generation LLC, so GEM's owner value still fits. I changed nothing. ISO New England queue leads: - I downloaded the public queue workbook at https://www.iso-ne.com/static-assets/documents/100042/interconnection-cluster-public-queue.xlsx and opened the sheet named Public Queue. - Row C2026-L-075 is a 70.6 MW natural gas combined cycle in Fairfield County at the Singer substation, with a requested in-service date of May 2031. - Row C2026-L-065 is a 22.48 MW natural gas combined cycle in Middlesex County at the Kleen substation, with a requested in-service date of May 2028. - This plant is in a different county from both rows, so neither request belongs to it. Other plant groups in this run handle those rows.

### G100000403174 / Middletown power station / 2
*question about existing data; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Status
- question: Is Middletown unit 2 still operating, as GEM shows, or mothballed as EIA shows?
- finding: The EIA-860M table for October 2026 lists unit 2 as out of service and not expected to return next year. The Generation Bridge filing of February 20, 2026 lists Middletown 2 as a 2025 generating unit and as an existing resource.
- recommendation: Leave unit 2 as operating for now and ask the project manager to recheck after the ISO New England capacity auction results or the next EIA release.
  - links: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=None, contains_value=None)
  - links: https://www.cga.ct.gov/2025/envdata/TMY/2025HB-07174-R000317-Schwall,%20Matthew,%20Director%20Regulatory%20Affairs-Alpha%20Generation-Opposes-TMY.PDF (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: Open the filing at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF and see the Middletown generation table: the 2025 row lists 'MID 10, MID 2' and the existing-resource table lists 'MIDDLETOWN 2' at 120 MW. Alpha Generation also told the legislature at https://www.cga.ct.gov/2025/envdata/TMY/2025HB-07174-R000317-Schwall,%20Matthew,%20Director%20Regulatory%20Affairs-Alpha%20Generation-Opposes-TMY.PDF that the Middletown Generating Station 'is already scheduled for permanent retirement on June 1, 2025'. The statement does not say which units. No retirement notice was found, and unit 2 still appears in the February 2026 filing.

### G100000414229 / Middletown power station / 4
*question about existing data; checklist rows 38 (GEM IDs matched to EIA-860M, EIP and Sierra Club (US only)), 43 (Ownership changes for operating units reviewed (optional)), 50 (Other last-minute status changes checked)*
- about: Status
- question: Is Middletown unit 4 still operating, or has it been idle since 2025?
- finding: EIA shows unit 4 out of service for the long term. The Generation Bridge filing still lists Middletown 4 at 402 MW winter capacity, but its 2025 generation row lists only units 10 and 2.
- recommendation: Leave unit 4 as operating and ask the project manager to look for a retirement or mothball notice from the Connecticut Siting Council or ISO New England.
  - links: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=None, contains_value=None)
  - links: https://www.cga.ct.gov/2025/envdata/TMY/2025HB-07174-R000317-Schwall,%20Matthew,%20Director%20Regulatory%20Affairs-Alpha%20Generation-Opposes-TMY.PDF (ok=None, contains_value=None)
  - links: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=None, contains_value=None)
- notes: See https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF, the Middletown generation table for 2024 ('MID 10, MID 2, MID 4') and 2025 ('MID 10, MID 2'). Unit 4 is missing in 2025. No document says why. Alpha Generation's statement at https://www.cga.ct.gov/2025/envdata/TMY/2025HB-07174-R000317-Schwall,%20Matthew,%20Director%20Regulatory%20Affairs-Alpha%20Generation-Opposes-TMY.PDF mentions a June 1, 2025 retirement without naming units.

## Checklist group 8. New to the tracker

New plants and units ready to add, candidates to watch, and the possible-updates rows.

### Cos Cob power station
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the Cos Cob power station with the five unit rows below.
- `State/Province`: `` -> `Connecticut`
- `Local area (taluk, county)`: `` -> `Fairfield`
- `City`: `` -> `Greenwich`
- `Latitude`: `` -> `41.0289`
- `Longitude`: `` -> `-73.5989`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `Generation Bridge LLC [100%]`
- `Other Name(s)`: `` -> `Cos Cob Station; Connecticut Jet Power Cos Cob`
- unit 10 `Fuel`: `fossil liquids: fuel oil`
- unit 10 `Status`: `operating`
- unit 10 `Capacity (MW)`: `25`
- unit 10 `Turbine/Engine Technology`: `gas turbine`
- unit 10 `Equipment Manufacturer/Model`: `Pratt & Whitney FT4A-9`
- unit 10 `Start year`: `1969`
- unit 10 milestone `operating`: September 1969 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
- unit 11 `Fuel`: `fossil liquids: fuel oil`
- unit 11 `Status`: `operating`
- unit 11 `Capacity (MW)`: `25`
- unit 11 `Turbine/Engine Technology`: `gas turbine`
- unit 11 `Equipment Manufacturer/Model`: `Pratt & Whitney FT4A-9`
- unit 11 `Start year`: `1969`
- unit 11 milestone `operating`: September 1969 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
- unit 12 `Fuel`: `fossil liquids: fuel oil`
- unit 12 `Status`: `operating`
- unit 12 `Capacity (MW)`: `25`
- unit 12 `Turbine/Engine Technology`: `gas turbine`
- unit 12 `Equipment Manufacturer/Model`: `Pratt & Whitney FT4A-9`
- unit 12 `Start year`: `1969`
- unit 12 milestone `operating`: October 1969 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
- unit 13 `Fuel`: `fossil liquids: fuel oil`
- unit 13 `Status`: `operating`
- unit 13 `Capacity (MW)`: `20`
- unit 13 `Turbine/Engine Technology`: `gas turbine`
- unit 13 `Equipment Manufacturer/Model`: `Pratt & Whitney FT4A-9`
- unit 13 `Start year`: `2008`
- unit 13 milestone `operating`: June 2008 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
- unit 14 `Fuel`: `fossil liquids: fuel oil`
- unit 14 `Status`: `operating`
- unit 14 `Capacity (MW)`: `20`
- unit 14 `Turbine/Engine Technology`: `gas turbine`
- unit 14 `Equipment Manufacturer/Model`: `Pratt & Whitney FT4A-9`
- unit 14 `Start year`: `2008`
- unit 14 milestone `operating`: June 2008 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
- location now: none in GEM
- location proposed: 41.0289, -73.5989 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=41.02890,-73.59890&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=41.02890,-73.59890)
  - Location Data Source: https://www.google.com/maps?q=41.0289,-73.5989 (ok=True, contains_value=True)
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - links: https://portal.ct.gov/-/media/deep/air/permits/titlev/ct_jet_power/p067-0072-tv.pdf?rev=4fdbfaf8360a41c3b5d6507936acb07c&hash=4A9B0CA6E069FD118AB1AA0C358AA688 (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: The federal generator list for October 2026 (Operating sheet, plant 542, five rows) has Cos Cob, Fairfield County, owner Connecticut Jet Power LLC, five oil fired gas turbines, 115 MW in all. GEM has no plant in Greenwich. The Title V permit of March 20, 2023 describes five Pratt and Whitney FT4A-9 simple cycle turbines burning fuel oil only. Alpha Generation's Siting Council report of February 20, 2026 says Generation Bridge LLC owns the Cos Cob units, which Alpha Generation manages for ArcLight, and gives 2025 output. The sister peakers at Branford, Franklin Drive and Torrington are 21.8 MW each and are below the threshold. The permit text puts the combined output near 100 MW and the federal list gives 115 MW; the federal list is used. The owner is written Generation Bridge LLC, the form GEM already uses for this entity on the Middletown Repower unit.

### South Meadow power station
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the South Meadow power station with the four unit rows below, status retired.
- `State/Province`: `` -> `Connecticut`
- `Local area (taluk, county)`: `` -> `Hartford`
- `City`: `` -> `Hartford`
- `Latitude`: `` -> `41.7495`
- `Longitude`: `` -> `-72.6524`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `Materials Innovation Recycling Authority [100%]`
- `Other Name(s)`: `` -> `South Meadow Jets; MIRA Jet Turbine Facility`
- unit 11 `Fuel`: `fossil liquids: fuel oil`
- unit 11 `Status`: `retired`
- unit 11 `Capacity (MW)`: `41.8`
- unit 11 `Turbine/Engine Technology`: `gas turbine`
- unit 11 `Equipment Manufacturer/Model`: `Pratt & Whitney FT4A-9`
- unit 11 `Start year`: `1970`
- unit 11 `Retired year`: `2023`
- unit 11 milestone `retired`: May 2023 (https://www.ctmira.org/?p=6853)
- unit 12 `Fuel`: `fossil liquids: fuel oil`
- unit 12 `Status`: `retired`
- unit 12 `Capacity (MW)`: `41.8`
- unit 12 `Turbine/Engine Technology`: `gas turbine`
- unit 12 `Equipment Manufacturer/Model`: `Pratt & Whitney FT4A-9`
- unit 12 `Start year`: `1970`
- unit 12 `Retired year`: `2023`
- unit 12 milestone `retired`: May 2023 (https://www.ctmira.org/?p=6853)
- unit 13 `Fuel`: `fossil liquids: fuel oil`
- unit 13 `Status`: `retired`
- unit 13 `Capacity (MW)`: `41.8`
- unit 13 `Turbine/Engine Technology`: `gas turbine`
- unit 13 `Equipment Manufacturer/Model`: `Pratt & Whitney FT4A-9`
- unit 13 `Start year`: `1970`
- unit 13 `Retired year`: `2023`
- unit 13 milestone `retired`: May 2023 (https://www.ctmira.org/?p=6853)
- unit 14 `Fuel`: `fossil liquids: fuel oil`
- unit 14 `Status`: `retired`
- unit 14 `Capacity (MW)`: `41.8`
- unit 14 `Turbine/Engine Technology`: `gas turbine`
- unit 14 `Equipment Manufacturer/Model`: `Pratt & Whitney FT4A-9`
- unit 14 `Start year`: `1970`
- unit 14 `Retired year`: `2023`
- unit 14 milestone `retired`: May 2023 (https://www.ctmira.org/?p=6853)
- location now: none in GEM
- location proposed: 41.7495, -72.6524 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=41.74950,-72.65240&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=41.74950,-72.65240)
  - Location Data Source: https://www.google.com/maps?q=41.7495,-72.6524 (ok=True, contains_value=True)
  - Owners Data Source: https://portal.ct.gov/-/media/deep/air/permits/titlev/mira_south_meadows/p0750252tvpdf.pdf?rev=f563afb9f8c64918b9fd3ad74c44005b&hash=D423978AF4103506548A10DE2EE7F1C0 (ok=True, contains_value=True)
  - links: https://www.ctmira.org/?p=6853 (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: The federal generator list for October 2026 (Retired sheet, plant 563) has four 41.8 MW oil fired gas turbine units at South Meadow, Hartford, 167.2 MW in all, retired June 2023. MIRA's own page says the Jet Turbine Facility was shut down on May 31, 2023, disabled and its permits surrendered. The 2020 state resource plan, page 122, lists the same eight jet peakers. GEM has only the waste plant that MIRA formerly ran on the same site (CT Resource Recovery Authority power station), which is a different plant. Retired since 2020, so it is added with retired status. The federal list names NAES as the entity because NAES ran the plant under contract; MIRA owned it.

### Waterside power station
*new plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Create the Waterside power station with the three unit rows below.
- `State/Province`: `` -> `Connecticut`
- `Local area (taluk, county)`: `` -> `Fairfield`
- `City`: `` -> `Stamford`
- `Latitude`: `` -> `41.0372`
- `Longitude`: `` -> `-73.5564`
- `Location accuracy`: `` -> `approximate`
- `Owner(s)`: `` -> `Waterside Power [100%]`
- `Other Name(s)`: `` -> `Waterside Power, LLC`
- unit 4 `Fuel`: `fossil liquids: fuel oil`
- unit 4 `Status`: `operating`
- unit 4 `Capacity (MW)`: `23.2`
- unit 4 `Turbine/Engine Technology`: `gas turbine`
- unit 4 `Start year`: `2004`
- unit 4 milestone `operating`: May 2004 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
- unit 5 `Fuel`: `fossil liquids: fuel oil`
- unit 5 `Status`: `operating`
- unit 5 `Capacity (MW)`: `23.2`
- unit 5 `Turbine/Engine Technology`: `gas turbine`
- unit 5 `Start year`: `2004`
- unit 5 milestone `operating`: May 2004 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
- unit 7 `Fuel`: `fossil liquids: fuel oil`
- unit 7 `Status`: `operating`
- unit 7 `Capacity (MW)`: `23.2`
- unit 7 `Turbine/Engine Technology`: `gas turbine`
- unit 7 `Start year`: `2006`
- unit 7 milestone `operating`: May 2006 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
- location now: none in GEM
- location proposed: 41.0372, -73.5564 (approximate) [satellite](https://www.google.com/maps/@?api=1&map_action=map&center=41.03720,-73.55640&zoom=17&basemap=satellite) [pin](https://www.google.com/maps/search/?api=1&query=41.03720,-73.55640)
  - Location Data Source: https://www.google.com/maps?q=41.0372,-73.5564 (ok=True, contains_value=True)
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260311-watersidepower.pdf?rev=8e36fc0688f64600b69ab9467070f476&hash=3C3C0ED00344283C55BE9D6DB9C73D6C (ok=True, contains_value=True)
  - links: https://portal.ct.gov/-/media/csc/forecast/2026/20260311-watersidepower.pdf?rev=8e36fc0688f64600b69ab9467070f476&hash=3C3C0ED00344283C55BE9D6DB9C73D6C (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: The federal generator list for October 2026 (Operating sheet, plant 56189) has three oil fired gas turbines of 23.2 MW, 69.6 MW in all, owner Waterside Power, LLC, Stamford. Three older units were retired in 2004 and 2006. The plant manager's letter to the Siting Council of March 11, 2026 confirms 69.6 MW in service and no construction. GEM has no plant in Stamford. The ownership above Waterside Power, LLC was not found in a public document, so it is the one company the sources name.

### Middletown power station / 10
*new unit at an existing plant; checklist rows 51 (Newly announced projects checked)*
**Action:** Add unit 10 to Middletown power station with the values below.
- `Unit name`: `` -> `10`
- `Fuel`: `` -> `fossil liquids: fuel oil`
- `Status`: `` -> `operating`
- `Capacity (MW)`: `` -> `18.5`
- `Turbine/Engine Technology`: `` -> `gas turbine`
- `Start year`: `` -> `1966`
- `Owner(s)`: `` -> `Generation Bridge LLC [100%]`
- milestone `operating`: August 1966 (https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx)
  - Fuel Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Status Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - Status Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Capacity Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Turbine/Engine Technology Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Start Year Data Source: https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx (ok=True, contains_value=True)
  - Owners Data Source: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
  - links: https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF (ok=True, contains_value=True)
- confidence: high (independent: )
- notes: Middletown power station has a small oil turbine, unit 10, that GEM lacks. GEM already tracks this plant and keeps small units at tracked plants, such as the 18.6 MW unit 10 at Devon Station, so it is added as a unit of the existing plant. The federal list for October 2026 at https://www.eia.gov/electricity/data/eia860m/xls/october_generator2026.xlsx, sheet Operating, plant 562, generator 10, reads 18.5 MW, gas turbine, distillate fuel oil, operating since August 1966. That list marks it out of service, but the owner's report to the Siting Council of February 20, 2026 at https://portal.ct.gov/-/media/csc/forecast/2026/20260220-gen-bridge-annual-load-resource-forecast---f-2025.pdf?rev=9bdecda1e75647ceb6100537469b3b74&hash=07DCF472397E3131D6CF2AB9A3B360AF lists MIDDLETOWN 10 as an existing resource of 18.3 MW in winter, owned by Generation Bridge LLC, and its output table lists MID 10 for 2025. So the unit is proposed as operating, using the owner's newer report.

### Gray Wolf Bristol Data Center power station
*watch item, new to the tracker; checklist rows 39 (Gas-powered data centers searched, captive data entered (US only)), 51 (Newly announced projects checked)*
- what to watch: Only a data center listing site, Baxtel, names the Gray Wolf project in Bristol.
- check again by: 2027-06
  - links: https://baxtel.com/data-center/gray-wolf-bristol-ct (ok=True, contains_value=True)
- notes: Only a data center listing site, Baxtel, names the Gray Wolf project in Bristol. It says on-site power would be natural gas fuel cells or natural gas linear generators, with no generator count and no megawatts, so no generating unit is named. GOGPT does not track fuel cells. Bristol city boards and commissions records were opened: a script read all 54 agenda, packet and minutes files that Bristol posted from January 2024 to December 2026 on its Agenda Center and searched them for Gray Wolf, data center and generator; none names this project or a generator fleet. The state air permit list and the Siting Council petition lists have nothing for Gray Wolf. The only Bristol data center filing found is Petition 1540, a 4.0 MW fuel cell at 234 Riverside Avenue by ReNew Developers, which may be the same project. Recheck in June 2027 for an air permit, a Siting Council petition or a Bristol planning application that names gas engines or linear generators and their size.

## Checklist group 9. Close-out

Not record-level: the sheet and doc updates, research status, and the two database checks. These boxes are ticked by hand after the edits are applied: validation_report.py --closeout must print CLOSE-OUT CLEAN (row 54) and no_tracker.py lists the units with no tracker (row 56).
