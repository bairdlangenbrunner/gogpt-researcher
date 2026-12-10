# United States — Louisiana

Scope tag `us-la`. The scoped export holds 122 unit rows at 65 plants (checked 2026-12-10): 76 operating, 21 pre-construction, 9 announced, 7 construction, 4 retired, 3 mothballed and 2 cancelled. Louisiana has a large fleet of industrial plants at refineries, chemical complexes and LNG terminals, and the newest load is data centers.

## State context

- **Grid.** Most of the state is in the MISO South market. Entergy Louisiana, Cleco Power and the electric cooperatives are there. Northwest Louisiana is in the SPP market, served by SWEPCO. Entergy New Orleans is regulated by the New Orleans City Council.
- **Regulator.** The Louisiana Public Service Commission issues certificates and reviews resource plans. Application dockets start with U- and plan dockets with I-. The New Orleans City Council uses UD- dockets for Entergy New Orleans.
- **Air permits.** The Department of Environmental Quality issues air permits and keeps every document in its EDMS system under an agency interest number. A project can appear there before any notice.
- **Data centers.** The Meta Hyperion campus in Richland Parish is served by three new Entergy combined cycle plants. Other campuses plan their own gas or engine fleets. Check the permit lists for backup engine fleets.
- **LNG terminals.** Export terminals build electric plants and also run gas turbines that drive compressors. Only the electrical capacity counts. Never record compressor drive turbines.
- **Tax breaks.** Industrial Tax Exemption Program applications on the Board of Commerce and Industry agendas often name a project months before a permit.

## Where records live

- **Permits and documents.** The Department of Environmental Quality EDMS search, its public notice table and the quarterly Air Permits Issued workbooks. `harvest_permits.py` reads all three and saves the text of scanned documents.
- **Commission cases.** The commission's Valence portal and the New Orleans council docket pages. `harvest_psc.py` reads both.
- **Parish records.** Each parish posts its own agendas. `harvest_local.py` reads Ascension, East Baton Rouge, Plaquemines, St. James, Jefferson, Lafayette, Cameron, Bossier, St. Charles, Terrebonne, Caddo, New Orleans and the Board of Commerce and Industry. Calcasieu and Richland need a person.

## Things that trip people up

- **Quote the name.** An EDMS facility search without quotation marks matches any word and returns thousands of rows. The harvester quotes every name.
- **Scans.** Most permits in EDMS are scans. The page images are read by tesseract, so numbers can be misread. Check a capacity against a second page of the same document.
- **The whole-document download** asks for a reCAPTCHA check. The viewer address is public and can be cited.
- **Placeholder plants.** Seven plants are named after Cleco or SWEPCO plan years, not real projects. Match one only when a filing names a real site.
- **New Orleans.** Entergy New Orleans plans are filed with the city council, not the state commission.
