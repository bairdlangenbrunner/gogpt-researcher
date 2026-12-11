# United States, South Carolina

Scope tag `us-sc`. The scoped export pulled on 2026-12-08 holds 67 unit rows at 24 plants: 39 operating, 9 retired, 6 pre-construction, 5 announced, 5 construction, 2 cancelled-inferred and 1 shelved. The roster row counts 11 units in development, 4,942 MW. The batch goes onto Amalia Llano's review page. Amalia marked South Carolina done this cycle and edited 21 units herself on 2026-11-06 and 2026-11-07 (listed in `batches/us-sc/baseline_rows.json`): treat her values as the baseline and change one only when a verified document disagrees, and say which document in the note.

## State context

- **Grid.** Duke Energy Carolinas and Duke Energy Progress (planned together with North Carolina), Dominion Energy South Carolina (Columbia and Charleston) and Santee Cooper, a state-owned agency that sells to 20 electric cooperatives through Central Electric Power Cooperative. City systems buy from Santee Cooper or Piedmont Municipal Power Agency. No regional market. Each of the three utilities runs an OATI OASIS queue.
- **Regulator.** The Public Service Commission (docket system https://dms.psc.sc.gov) certifies a major utility facility under the Utility Facility Siting and Environmental Protection Act, including Santee Cooper's. Dockets look like 2025-323-E (year, sequence, E for electric). Docket pages and attachments open to plain curl, the search form does not (reCAPTCHA).
- **Resource plans.** Duke (dockets 2026-8-E and 2026-10-E), Dominion (2026-9-E), Santee Cooper (2026-18-E, a triennial plan filed 2026-09-30) and Lockhart Power (2024-11-E). Cooperatives and city systems file none.
- **Air permits.** The Department of Environmental Services (SCDES, formerly DHEC) Bureau of Air Quality. Decisions on permits that went to public notice are on its department decisions page. Open notices are on ePermitting. The full permit-by-permit record (nSITE Explorer) cannot be read by script.
- **Data centers.** Valara Holdings in Spartanburg is in the export. Campuses in Berkeley, Colleton, Lexington and Aiken counties are leads. A backup engine fleet at a summed 50 MW is an add.

## Plants in development

- Anderson Natural Gas Plant Project (Anderson County): 1,365 MW combined cycle, Central Electric Power Cooperative with Duke, docket 2025-250-E (North Carolina docket E-7 Sub 1357 is the same project).
- Canadays power station (Colleton County): three units of 730 MW, 2033, Santee Cooper with Dominion Energy South Carolina, docket 2025-323-E.
- Winyah Generating Station (Georgetown County): CT 1 and CT 2, 53.5 MW each, construction, 2027, docket 2025-246-E.
- Urquhart Station (Aiken County): CT7, 193 MW, 2028.
- John S Rainey (Anderson County): steam unit ST2C, 184 MW, construction, 2028.
- Project Ballast Power Plant (Kershaw County, Bethune Energy): 500 MW, 2031.
- Valara Holdings High Performance Compute Center (Spartanburg): two units under construction (85 and 324 MW) and one operating (50.4 MW); the state's statement of basis names five 17 MW simple cycle turbines.
- Four plan placeholders: two Dominion (480 MW 2045, 466 MW 2040) and two Santee Cooper (two 648 MW units 2035, 449 MW 2039).

## Watch items to raise with the reviewer

- Valara's rows (85, 324 and 50.4 MW) against the permit's five 17 MW turbines.
- The Rainey cancelled-inferred 360 MW row.
- Whether Duke's North Carolina plants in docket 2026-30-E belong in the North Carolina batch only.

## Found while building the readers (2026-12-10)

- Docket 2025-250-E confirms the Anderson County plant is 1,365 MW, a 2x1 combined cycle, and a Duke letter of 2026-12-01 updates its air permit.
- Santee Cooper's aeroderivative turbine certificate is docket 2025-246-E (two dual-fuel turbines at a brownfield site).
- The state's air facility list (EPA ECHO) names power sites GEM lacks: Greenville Generating Company, Fork Shoals Energy, Greenville County Power and Gen Power Anderson (all Greenville and Anderson counties), Palmetto Energy Center (York County). Check each against the unfiltered export.
- The Berkeley Lab queue workbook holds 279 Duke, 118 Dominion and 317 Santee Cooper rows for South Carolina, through the end of 2025.
