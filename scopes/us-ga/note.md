# United States — Georgia

Scope tag `us-ga`. This note covers the US state, never the country of Georgia. The scoped export pulled on 2026-11-24 holds 158 unit rows at 64 plants: 108 operating, 22 announced, 13 pre-construction, 11 construction, 3 cancelled and 1 retired. The roster row counts 46 units in development, 23,898.8 MW. The batch goes onto Amalia Llano's review page. Nobody is working Georgia in the Q4 2026 cycle. The last edits were by Natalia Fretz and Sarah Clark in May 2026, and the notes are dated to match, so their values are the starting point.

## State context

- **Grid.** There is no regional market. Southern Company runs the balancing authority. Georgia Power, Oglethorpe's Georgia Transmission Corporation, MEAG Power and Dalton Utilities own the lines. New plants ask to connect through the Southern queue, a public report on southerncompany.info.
- **Regulator.** The Georgia Public Service Commission (PSC) regulates Georgia Power. Its filing system is FACTS (`psc.ga.gov`), open without a sign-in. The 2025 resource plan is docket 56002, and the 2025 certification application (about 10 GW of mostly gas, batteries and purchased power) is docket 56003. Docket 55378 is the 2023 plan update. Co-ops, MEAG and cities are mostly outside the commission.
- **Resource plans.** Georgia Power's 2025 plan was approved in July 2025. Oglethorpe, MEAG, Dalton and the membership cooperatives have their own plans. All are listed in `scopes/us-ga/irp_plans.json` and read in full each batch. The 22 "Georgia Power IRP CC/CT power station" plants in GEM stand in for projects the 2025 plan lists without a site.
- **Air permits.** The Environmental Protection Division (EPD) Air Protection Branch permits the whole state. Its complete record is the Air Permit Search at `air.gaepd.org/Permits`. Each facility has an ID like 097-00102, and every permit and its narrative open as PDFs. Draft permits also go to public notice.
- **Utilities and owners to read.**
  - Georgia Power: Bowen, Wansley, Yates, McIntosh, McDonough and Scherer, plus every placeholder.
  - Southern Power: Wansley combined cycle and Dahlberg.
  - Oglethorpe Power: Smarr, Talbot County Energy, Thomas A Smith, Hawk Road, Chattahoochee and Doyle.
  - MEAG Power: Wansley Unit 9, W R Clayton and Sewell Creek.
  - Tenaska: Enon Grove and Tenaska Georgia.
  - Mills: Georgia-Pacific and International Paper.
- **Data centers.** Metro Atlanta is a very large market. Already in GEM: the two DCB Atlanta sites (Douglas County), Microsoft ATL06, CCO06 and FTY01, QTS Fayetteville I, Stanton Springs and VoltaGrid. The EPD facility list also names Amazon (ATL057, ATL068, ATL078), Google and others. Diesel backup fleets at 50 MW or more are adds, and each site is answered.
- **Southern's large load.** Southern said in 2026 that about 17 GW of data center and other large load was under contract across Georgia, Alabama and Mississippi. That is why the 2025 plan asks for so much new gas.

## Recent events

- **November 2024.** Georgia Power files the 2025 resource plan (docket 56002). It is still open for related filings.
- **July 2025.** The commission approves the plan. Its options for the Bowen coal units are retirement by 2032, carbon capture by 2032, or 40 percent gas co-firing by 2030.
- **2025.** Georgia Power files the roughly 10 GW certification application (docket 56003).
- **November 2025.** EPD issues the air permit for Smarr. Georgia Power files the air application for new McIntosh units 12 and 13, and groups challenge the certification.
- **December 2025.** The Department of Energy approves the McIntosh Steam Plant combustion turbine project, with upgrades planned for 2027 and 2028.
- **January 2026.** EPD approves the permit for 76 diesel generators at DCB Atlanta West and issues the Talbot County Energy permit.
- **May 2026.** Construction starts at Smarr.

## Watch items to raise with the reviewer

- **The 22 placeholder plants.** They hold capacity and years from the plan's workbook but no site, owner detail or real project name. The run tries to match each to a named project.
- **Third-party "proposed" rows.** The EIP and Sierra Club lists and EIA show Wansley 10 and 11, Yates 9 and 10 and Smarr unit 2 as planned. GEM says construction. The run looks for a Georgia Power, Oglethorpe or commission document that says so.
- **Baconton CT4 and CT6.** EIA shows them retired in 2023. GEM says operating.
- **International Paper Savannah Mill unit 9.** The EIA code in GEM reads "EIA: 9" and should read "EIA: GEN9". EIA also shows a 1981 start where GEM shows 2015.
- **Two possible new plants.** Savannah River Mill (Georgia-Pacific, 140.4 MW) and Walton Bainbridge Power Facility (80 MW petroleum liquids) are in EIA but not in GEM.
- **Yates 6 and 7.** These are gas conversions, second timepoints. The conversion year is 2015 in GEM and EIA shows 1974 for the original start.

## Still open

- Whether the placeholders become real projects or stay placeholders.
- The missing numbers, combined cycle 3, 6, 7 and 8 and combustion turbine 1 to 3, which the IRP tab says were treated as shelved or excluded.
- The Georgia Transmission and TVA queues have no public file. A person exports them from the OASIS application, or the sweep uses the Southern queue and interconnection.fyi numbers as leads only.
- The EPA RBLC table for Georgia needs a person to export it.
- Docket 56003 is the demand-side plan, not the certification. The roughly 10 GW certification is in dockets 56298 and 56310, with the order filed 2025-12-30.
- The EPD public notice page lists only the newest notices. Older weeks are PDFs at `epd.georgia.gov/document/document/pa<MMYY>-<n>/download`.
- The Georgia Secretary of State search works through `scopes/us-ga/sos_lookup.py`.
- Local bodies no script reads are listed in the not-scripted section of the local records harvest. Heard, Monroe and Talbot counties have the corrected sites `heardcountyga.com`, `monroecoga.org` and `talbotcountyga.org`.
- Leads to settle: Amazon Data Services ATL057, ATL068, ATL078 and ATL089, the two Google sites, Aligned ATL01, Vantage GA1 and GA2, Edged Atlanta, Project Lighthouse, Walton Bainbridge Power Facility, Genpower McIntosh, Bobby C. Smith Jr. Energy Facility, Rumble Road Energy Facility, Live Oaks Power Plant, Paul Creek Energy Center and County Line Power, all with EPD facility IDs in the permit harvest.
