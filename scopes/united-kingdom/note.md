# United Kingdom

Scope: 148 plants and 249 unit rows in the GOGPT export of 21 December 2026 (the worklist of the same day has 226 rows, and the database's validation report checked 150 plants with a gas or oil fuel). By unit: 152 operating, 31 pre-construction, 10 announced, 9 under construction, 10 shelved, 6 shelved by inference, 8 cancelled, 8 cancelled by inference, 8 mothballed and 7 retired. 184 rows are in England, 28 in Wales, 17 in Scotland and 15 in Northern Ireland. Five Drax rows carry "North Yorkshire" in the State/Province box instead of "England"; treat that as a data slip to fix, not a fifth nation. Every source below was opened on 21 December 2026.

GEM tracks units of 20 MW or more in the United Kingdom, the same threshold as the European Union. The fleet is mostly large combined cycle plants owned by a few companies (RWE, SSE Thermal, Uniper, VPI, EP UK, Statera, Triton Power, Drax). The new growth is in three places: open cycle and engine peakers (many just under 50 MW or at 299 MW to stay under a consent line), carbon capture plants tied to the government's carbon capture clusters, and gas plants and diesel backup fleets at data centres.

## The four nations each consent power plants differently

The consent route depends on where the plant is and how big it is. A consent of any kind is a permit: it makes a project pre-construction, never construction. Date pre-construction by the application, not the decision.

### England

- Above 50 MW, a gas or oil plant is a nationally significant infrastructure project under section 15 of the Planning Act 2008: https://www.legislation.gov.uk/ukpga/2008/29/section/15 . The developer applies for a development consent order. The Planning Inspectorate examines it and the Energy Secretary decides.
- Every project has a page on the Planning Inspectorate's service, with the application, the examination library and the decision letter: https://national-infrastructure-consenting.planninginspectorate.gov.uk/ . Project pages have the form `/projects/EN010xxx` (generating stations use EN01). Documents sit at `https://nsip-documents.planninginspectorate.gov.uk/published-documents/<file>.pdf`. Older files are on the old host infrastructure.planninginspectorate.gov.uk.
- At 50 MW or less the local council decides under ordinary planning law. That is why so many peakers are 49.9 MW or 49.5 MW. Council planning portals differ by council. The Planning Portal (https://www.planningportal.co.uk/) is where applications are lodged, not a national search.
- Since 8 January 2026 a data centre can be directed into the same national regime under section 35 of the Planning Act 2008 (the Infrastructure Planning (Business or Commercial Projects) (Amendment) Regulations 2026). The Questpit request below says so in paragraph 1.2.

### Wales

- Above 350 MW, a non-wind plant in Wales is a nationally significant project under the same section 15 (subsection 3A), decided in London.
- From 50 MW to 350 MW, a plant is a significant infrastructure project under section 2 of the Infrastructure (Wales) Act 2024: https://www.legislation.gov.uk/asc/2024/3/section/2 . The Welsh Ministers decide and grant an infrastructure consent order. Planning and Environment Decisions Wales examines the case. The regime came into effect on 15 December 2025, according to the Chief Planner's letter of that day: https://www.gov.wales/sites/default/files/publications/2025-12/implementation-of-significant-infrastructure-projects-system-15-december-2025.pdf . Overview page: https://www.gov.wales/significant-infrastructure-projects-sip-overview
- The new regime replaced Developments of National Significance (which covered 10 MW to 350 MW). Cases already started may still run under the old rules (section 146 of the 2024 Act). An older Welsh plant's file may therefore call itself a Development of National Significance.
- Casework, old and new: https://planningcasework.service.gov.wales/ (a script-driven page).
- Below 50 MW the council decides. Curtis Hall's gas plant for a Cardiff data centre campus was sized at 49.9 MW, "just under the threshold required for Welsh gov't approval", Data Center Dynamics, 19 October 2026: https://datacenterdynamics.com/en/news/curtis-hall-proposes-temporary-499mw-gas-power-plant-for-cardiff-data-center-campus-report

### Scotland

- Above 50 MW, the Scottish Ministers grant consent under section 36 of the Electricity Act 1989, usually with deemed planning permission. The Energy Consents Unit runs the process and its portal holds the application, the environmental report and the decision: https://www.energyconsents.scot/ . The Planning Act 2008 does not apply to plants in Scotland.
- At 50 MW or less the council decides.
- The Scottish Government also publishes requests for information on its own site (for example the Peterhead releases at https://www.gov.scot/publications/foi-202600523783/ ). These often hold the correspondence that dates a step.

### Northern Ireland

- Councils decide most applications under the Planning Act (Northern Ireland) 2011. The Department for Infrastructure decides regionally significant applications and the ones it calls in: https://www.infrastructure-ni.gov.uk/topics/regionally-significant-developments-and-called-applications
- The schedule of the Planning (Development Management) Regulations (Northern Ireland) 2015 makes a generating station of 5 MW or more a major development, and one of 30 MW or more falls in the class prescribed under section 26(1) of the 2011 Act, the route to the Department: https://www.legislation.gov.uk/nisr/2015/71/schedule/made
- Search applications on the Northern Ireland Planning Portal (a script-driven app): https://planningregister.planningsystemni.gov.uk/ . The old planningni.gov.uk site no longer answers.
- Northern Ireland plants sit in the all-island Single Electricity Market. Their capacity auctions are the SEMO T-4 and T-1 auctions, not the GB Capacity Market. Those rounds were read in the Ireland batch of November 2026 (see scopes/ireland/note.md and the rule in docs/reference/capacity_auctions.json): an award goes in Status Detail with the results report as the link and never changes the status by itself. Northern Ireland units in those reports are United Kingdom in GEM, never Ireland. The grid operator is SONI.
- GEM's Northern Ireland plants: Ballylumford, Coolkeeragh, Kilroot (including the announced 500 MW replacement of the coal units), Belfast Harbour Estate (cancelled) and Seagoe Industrial Estate (announced, no capacity).

## The GB Capacity Market

- Great Britain (England, Wales and Scotland) runs T-4 and T-1 auctions each year. NESO is the delivery body. The Capacity Market Register lists every unit with an agreement: https://www.neso.energy/data-portal/capacity-market-register . The component file of 16 December 2026 has 29,868 rows with auction, unit code, technology class, fuel, connection capacity, derated capacity, a description, postcode and grid reference: https://api.neso.energy/dataset/0b3ab475-5622-4465-8825-9d35d03bb28b/resource/790f5fa0-f8eb-4d82-b98d-0d34d3e404e8/download/component_20261216.csv . The newest round in it is the 2029-30 T-4 auction. The file name changes with each update, so take the current link from the register page.
- The auction results and derating factors workbook is on the delivery body's portal: https://emrdeliverybody.nationalenergyso.com/IG/s/article/Auction-Results-and-De-rating-Factors-Summary-Data-Workbook . The old emrdeliverybody.com register page now answers "not found".
- Agreements are in derated MW. Never record them as capacity. The "Connection or DSR Capacity" column is closer to nameplate but is still not the nameplate; take nameplate from the owner, the consent or DUKES.
- The award rule (Dan O'Beirne, 21 December 2026, docs/reference/capacity_auctions.md): as in Ireland, a Capacity Market agreement is important Status Detail but never by itself a reason to change the status. Put it in Status Detail with the register entry or the results document as the link, and set the status only from other evidence (a consent, financing, work on site) by the usual ladder.
- A new-build unit with a 15-year agreement that misses its milestones loses the agreement. The register's history files show terminations, which are a useful sign that a project has stalled.

## National data sources

### DUKES table 5.11, power stations in the United Kingdom

- Page: https://www.gov.uk/government/statistics/electricity-chapter-5-digest-of-united-kingdom-energy-statistics-dukes . Workbook: https://assets.publishing.service.gov.uk/media/6a6a365b0ddb7e4831c629f3/DUKES_5.11.xlsx (the address changes each year; take the current link from the page).
- The 2026 edition covers stations operating at the end of May 2026. Sheet "5.11 Full list" has company, site name, technology, type, CHP flag, primary and secondary fuel, installed capacity in MW, country, region, postcode, grid coordinates and year commissioned. The sheet "Changed and converted stations" lists openings, closures and conversions since 2010, which is the best official check for a retired year. Older editions are kept as sheets "DUKES 2025" back to "DUKES 2004".
- DUKES gives installed capacity, which is the figure GEM records. It lists operating stations only.

### NESO Transmission Entry Capacity register

- Page: https://www.neso.energy/data-portal/transmission-entry-capacity-tec-register . The CSV of 17 December 2026 has 2,195 rows: https://api.neso.energy/dataset/cbd45e54-e6e2-4a38-99f1-8de6fd96d7c1/resource/17becbab-e3e8-473f-b303-3806f43a6a10/download/tec-register-17-december-2026.csv
- Columns: project name, customer, connection site, MW connected, MW change, cumulative MW, date effective, project status (Built, Under Construction/Commissioning, Consents Approved, Awaiting Consents, Scoping), agreement type, host transmission owner, plant type, project ID, project number, Gate. 120 rows have a gas plant type (CCGT, OCGT, CHP, gas reciprocating, oil and advanced gas turbine).
- The status column is the grid company's view and is not a GEM status by itself. "Consents Approved" matches a consent; "Scoping" only shows a grid agreement. The register covers transmission connections and large embedded plants in England and Wales; Scotland's thresholds are lower.
- **A row on this register is a lead, never an add by itself (UK only, Dan O'Beirne 2026-12-23).** In Great Britain a register row shows only that someone holds a grid agreement. It does not show planning consent, money or a decision to build. The US rule that a queue entry is an add at announced does not apply here. Before adding an unbuilt plant from this register, find at least one other document that names the project: a planning application or decision (council portal, Planning Inspectorate, a GOV.UK section 36 page, Scottish Energy Consents Unit), an environmental permit, a developer or owner page, or a news report. Without one, the row is a watch item (`not_committed`) with a recheck date. Rows marked Built that are running are not affected.
- **Read the Gate column.** Since the 2025 connections reform, Gate 2 marks a project that has shown it holds land and is moving through planning; Gate 1 or blank means only an application. No unbuilt gas row on the December 2026 register is at Gate 2. A blank Gate does not prove a project is dead (it stays blank until agreements are countersigned), but it is no sign of progress either. Record the Gate value in the note of every watch item or add that uses a register row.
- **A row with several plant types is not a gas plant until a document gives the gas part.** Rows such as "CCGT; Energy Storage System; PV Array; Wind Onshore" or "Energy Storage System; Gas Reciprocating" are often template applications. Telis Energy files the same 1,000 MW "High Impact Green Energy Hub" row at eight sites, only one of them tagged gas. Make such a row a watch item (`drive_or_storage`) unless a planning record or developer page names a gas generator and its size.
- **The register's MW is the export capacity agreed with the grid, not the nameplate.** Take the capacity from the consent, the permit or the developer when one exists.
- **"Under Construction/Commissioning" describes the grid connection, not the plant.** Read the consent's time limit before giving any status. Powersite @ Drakelow has carried that label since October 2020, but its consent had to be started by 12 January 2021 and no work on site has been reported.
- Gas rows on the December 2026 register with no plant of that name in the export: Bute Hydrogen Projects 1 to 6 (Haldane Energy, CCGT, 2,400 MW to 4,800 MW each), Nursling Flexible Generation (1,500 MW), Keadby North Power Station (892 MW), Mablethorpe Storage (Theddlethorpe Flexible Generation Limited, 1,500 MW, probably the same project as GEM's Theddlethorpe plant), Didcot High Impact Green Energy Hub (Telis Energy, 1,000 MW, mixed plant types), Powersite at Drakelow (380 MW, labelled under construction since 2020, consent start date 12 January 2021) and Severn Road Avonmouth (135 MW, storage and gas engines). Check each as a lead; none is an add on the register row alone (see above). The December 2026 run turned Nursling, Protos, Didcot and Severn Road into watch items and Drakelow into a question.

### Elexon balancing mechanism units

- Every unit that trades in the balancing mechanism, with lead party, generation capacity and fuel type, in one open JSON list: https://data.elexon.co.uk/bmrs/api/v1/reference/bmunits/all . The BMRS site (https://bmrs.elexon.co.uk/) is a script-driven app over the same service.
- A unit that stopped submitting physical notifications has stopped trading, which can help date a closure. Unit capacities here are registered, not nameplate.

### Ofgem generation licences

- Page: https://www.ofgem.gov.uk/energy-policy-and-regulation/industry-licensing/licences-and-licence-conditions . The licence register itself is at https://epr.ofgem.gov.uk/ , a script-driven app.
- A licence shows a company can generate. Most plants under 100 MW are exempt, so a missing licence proves nothing.

### Distribution network embedded capacity registers

- Each distribution network operator publishes a register of generators of 1 MW or more connected or accepted to connect to its network (SP Energy Networks lists from 50 kW). These catch the 20 MW to 50 MW gas engine peakers that the transmission register misses.
  - SSEN: https://data.ssen.co.uk/@ssen-distribution/embedded_capacity_register
  - SP Energy Networks: https://www.spenergynetworks.co.uk/pages/embedded_capacity_register.aspx
  - UK Power Networks: https://connectionsplan.ukpowernetworks.co.uk/project/embedded-capacity-register-ecr
  - National Grid Electricity Distribution: https://www.nationalgrid.co.uk/our-network/embedded-capacity-register
  - Electricity North West: https://www.enwl.co.uk/get-connected/network-information/embedded-capacity-register/
  - Northern Powergrid: https://www.northernpowergrid.com/embedded-capacity-register (opens only through the real-Chrome route)
- Field names vary by operator. Filter for gas, diesel and "reciprocating engine" rows.

## Environmental permit registers

Combustion of 50 MW thermal input or more is a Part A(1) installation activity (section 1.1 of the environmental permitting rules). Medium combustion plant of 1 MW to 50 MW thermal and specified generators need their own permits. A diesel or gas generator fleet of about 20 MW electrical has a thermal input near 50 MW, so most fleets at GEM's threshold hold an installation permit, and smaller ones hold a medium combustion plant or specified generator permit. Permits state thermal input (MWth). Never record MWth as capacity; find the generators' electrical rating (kWe, kVA or MWe) in the application or decision document.

The permit harvest (scopes/united-kingdom/harvest_permits.py) reads these registers before the research starts. Each plant's index is in scopes/united-kingdom/work/permits/<plant_id>.md; permits that match no GEM plant are in _unmatched.md there.

- **England, Environment Agency.** Public register search: https://environment.data.gov.uk/public-register (installations, waste, water and others). It has a JSON and CSV interface, and the whole installations register downloads as one zip: https://environment.data.gov.uk/public-register/downloads/industrial-installations (5,202 permits on 21 December 2026). Medium combustion plant and specified generator permits are in this same installations register, under the activities "MCP", "Medium Combustion Plant and Specified Generator", "Specified Generator" and "Medium Combustion Plant collectively =>50MW". Large plants carry "Combustion; Any Fuel =>50MW". 1,574 permits have one of these combustion activities. Decision documents and permits are published on GOV.UK as "<postcode>, <operator>: environmental permit issued" and "environmental permit application advertisement" pages, with the PDFs at assets.publishing.service.gov.uk. The GOV.UK search service finds them by permit number: https://www.gov.uk/api/search.json?q=TP3120LE . Consultation files are at https://consult.environment-agency.gov.uk/ . Guidance: https://www.gov.uk/guidance/medium-combustion-plant-and-specified-generators-environmental-permits
- **Wales, Natural Resources Wales.** Public register: https://publicregister.naturalresources.wales/ . It is a document search by plain address, for example https://publicregister.naturalresources.wales/Search/Results?searchTerm=power%20station&pageNumber=1 . The main naturalresources.wales site refused connections on 21 December 2026 (see Site access).
- **Scotland, SEPA.** Public register page: https://www.sepa.org.uk/regulation/public-register/ . Search authorisations at https://search-the-register.sepa.org.uk/find-authorisations and applications at https://search-the-register.sepa.org.uk/find-applications . The search page reads an open service that returns every authorisation as data: https://webservices.sepa.org.uk/web.SEPA.PublicRegister.api.live/api/authorisations?regulatoryArea=Industrial%20Activities&pageSize=100&pageNumber=1 (2,242 industrial authorisations on 21 December 2026). It gives holder, address, level, status and grid reference, but not the activity or the size. Industrial authorisations issued before 1 November 2025 are still found by their old Pollution Prevention and Control numbers. SEPA says some documents are only available on request.
- **Northern Ireland, Northern Ireland Environment Agency.** Public registers page: https://www.daera-ni.gov.uk/articles/public-registers . The Pollution Prevention and Control register is at https://public-registers.daera-ni.gov.uk/pollution-prevention-control (timed out on 21 December 2026). Smaller Part C processes sit with the councils.

## Carbon capture projects

The government's carbon capture clusters are HyNet (North West England and North Wales) and the East Coast Cluster (Teesside and the Humber) in Track-1, and Acorn (Scotland) and Viking (Humber) in Track-2.

- **Net Zero Teesside Power (742 MW in GEM, 860 MW on the transmission register).** Financial close in December 2024. The project site says building work is under way with nine contractors, and the first major equipment arrived at Redcar Bulk Terminal on 20 April 2026: https://www.netzeroteesside.co.uk/news/redcar-bulk-terminal-upgrade-drives-jobs-boost-as-first-nzt-power-equipment-arrives/ and https://www.netzeroteesside.co.uk/nzt-power-construction/ . GEM still has it as pre-construction; this needs a construction status dated by the start of work.
- **Connah's Quay Low Carbon Power (Uniper, Wales, GEM units CC1 and CC2 at pre-construction).** The government removed it from the HyNet negotiation list on 20 November 2026: https://www.gov.uk/government/publications/hynet-track-1-expansion-selected-projects/hynet-cluster-project-negotiation-list-update . Uniper withdrew the development consent application on 4 December 2026; the Planning Inspectorate page now says "This project has been withdrawn": https://national-infrastructure-consenting.planninginspectorate.gov.uk/projects/EN010166 . Local report: https://nation.cymru/news/8bn-low-carbon-power-station-plans-axed/ . This is a cancellation with two sources.
- **Peterhead Carbon Capture Power Station (SSE Thermal and Equinor, 910 MW).** The Scottish Ministers granted section 36 consent in late 2026 (Carbon Herald, 17 November 2026: https://carbonherald.com/scotland-approves-910-mw-peterhead-carbon-capture-power-station/ ). The Energy Consents Unit case ECU00003433 gives the dates: application received 18 February 2022, consented 27 October 2026, up to 910 MW electrical, fuel gas: https://energyconsents.scot/ApplicationDetails.aspx?cr=ECU00003433 . SSE says final investment depends on the Acorn transport and storage network.
- **Keadby 3 (SSE Thermal and Equinor, 910 MW).** Consented in December 2022, the first power carbon capture plant in the UK to be: https://www.ssethermal.com/flexible-generation/development/keadby-3-carbon-capture/ . It was not taken forward in the 2023 cluster sequencing round. Check whether it entered the East Coast Cluster selection process that opened on 5 February 2026 (application window closed 10 April 2026): https://www.gov.uk/government/publications/ccus-east-coast-cluster-updated-selection-process
- Also in GEM with carbon capture: Whitetail Clean Energy (8 Rivers and Sembcorp), Stallingborough (RWE), Damhead Creek 4 (VPI), Immingham B, North Killingholme (Uniper), Tees Combined-Cycle (Sembcorp, shelved) and Theddlethorpe. The transmission register lists Wilton CCGT Projects 1 and 2 (Sembcorp, 850 MW and 700 MW, consents approved), which may be the same as GEM's Tees plant.

## Data centres

Data centre growth is concentrated west of London (Slough, Park Royal, Hayes, Iver, Stockley Park), along the M4 to Newport and Cardiff, at Didcot and Culham in Oxfordshire, in the North East (Cambois, Blyth, Cobalt Park) and on Teesside. The government's AI growth zones (Oxfordshire, North Wales, South Wales, the North East and Lanarkshire) are listed at https://www.gov.uk/government/collections/ai-growth-zones . Teesworks bid for growth zone status in July 2025 (https://www.placenortheast.co.uk/teesside-tapped-for-ai-growth-zone/ ).

- **Diesel backup fleets.** Almost every large campus holds an Environment Agency installation permit for its standby generators. Examples: Amazon Data Services' Thorney Lane facility at Thorney Business Park near Iver, 38 standby generators of about 280 MWth in total, permit EPR/MP3824MG granted 30 November 2026: https://assets.publishing.service.gov.uk/media/6b169b1eae6f3e4b9fd52f13/Application_Bespoke_A001_Decision_Document_-_30112026.pdf . Iron Mountain in Slough, 17 generators of 113.31 MWth, permit EPR/TP3120LE granted 7 January 2026: https://assets.publishing.service.gov.uk/media/6968eb326958e5645144b0d1/Application_Bespoke_A001_Decision_document_-_07012026.pdf . A fleet at 20 MW electrical summed is an add with Backup Power yes; capacity unknown means add with capacity blank. GEM has only the Virtus fleets so far.
- **What the permit harvest found (21 December 2026).** The Environment Agency register holds 120 combustion permits for data centres. scopes/united-kingdom/work/permits/_data_centers.md groups them into 63 sites. One fleet adds up from its decision document: Equinix in Slough, 41 generators, 190 MW (permit EPR/LP3303PR). 38 sites have generators whose documents give only thermal input (MWth) or kVA, so their electrical size is unknown, and 10 have no document online yet. Eight sites are GEM plants already. Six sites read as "no generators" only because the harvest found nothing but a GOV.UK page for them; each holds a permit for 50 MW thermal input or more, so treat them as unknown until the permit documents are read. The decision documents name the generator models (for example sixteen Rolls-Royce 20V4000G94LF sets at Iron Mountain Slough). Take each model's kWe from the maker's data sheet or the planning file.
- **Gas plants for data centres.** GEM has Wapseys Wood (350 MW, given national significance status in 2026: https://www.computerweekly.com/news/366640595/Bucks-landfill-datacentre-first-to-get-Nationally-Significant-status ), Thurrock Data Centre, Virtus Stockley Park and QTS Cambois. Not in GEM by name: Quest Park on a former clay pit at Ampthill Road near Bedford (Questpit Limited asked for a section 35 direction in 2026 for a 1 GW campus with an integrated gas generating station that "would constitute an NSIP in its own right", so over 50 MW: https://assets.publishing.service.gov.uk/media/6a2fc930c39255c595b5084f/Request_Statement_on_behalf_of_Questpit_Limited.pdf ) and Curtis Hall in Cardiff (49.9 MW of gas turbines, July 2028 to July 2033, link above). Both are leads.
- A draft national policy statement for data centres was laid in 2026 and says behind-the-meter power will be considered as part of each application: https://assets.publishing.service.gov.uk/media/6ae37e6183b993d8d93eb7d4/draft-national-policy-statement-for-data-centres.pdf

## How the sources' status words map to GEM statuses

This is a working mapping from the repo's lifecycle rules. The leads should confirm it.

| What the source says | GEM status | Note |
|---|---|---|
| In DUKES 5.11, trading as a balancing mechanism unit, "Built" on the transmission register | operating | Check the unit runs, not only that it is connected. |
| Development consent order granted, section 36 consent, infrastructure consent, planning permission | pre-construction | A consent is a permit. Date by the application. |
| Application submitted, accepted for examination, under examination, scoping or pre-application consultation with a submitted scoping report | pre-construction | Actively seeking approvals. |
| Transmission register "Scoping" or a grid connection offer only | no add; a watch item until another document names the project | UK only, Dan O'Beirne 2026-12-23. A grid agreement shows neither consent nor a decision to build. With a planning record, developer page or news report, the add takes the status that document supports (announced for a public plan). |
| Transmission register "Under Construction/Commissioning" | no status by itself | It describes the grid connection. Use the consent, the permit or reports of work on site. |
| Capacity Market agreement (GB) | no status change by itself | Status Detail with the register entry. Derated MW. Ruling of 21 December 2026. |
| SEMO award (Northern Ireland) | no status change by itself | Ireland ruling of 17 November 2026. |
| Environmental permit granted | pre-construction for a new plant | A permit is not a start of construction. |
| Final investment decision, main contractor appointed with notice to proceed, work on site | construction | Date by the reported start of work. |
| "Withdrawn" on the Planning Inspectorate page, removed from a cluster list with the application withdrawn | cancelled | Two sources make it green. |
| Consent lapsed (a consent must be started within its time limit, often five years) | check for an extension; else shelved or cancelled by the usual ladder | Read the consent's time limit. |

## Known patterns

- **Consent lines shape plant sizes.** 299 MW open cycle plants (Hirwaun, Progress, Millbrook, Wrexham, Immingham B) sit just under 300 MW, the size at which a plant must show it is ready for carbon capture (the Carbon Capture Readiness (Electricity Generating Stations) Regulations 2013). 49.9 MW and 49.5 MW plants stay under the 50 MW national line. Read the consent to find the real nameplate.
- **Flexible generation engine sites.** Statera, Forsa Energy, Landmark Power, Whitewall Power, Conrad Energy and others build gas engine peakers of 20 MW to 50 MW with council planning permission. They show up in Capacity Market agreements ("Reciprocating engines" class), embedded capacity registers and council portals, rarely in national news. Many units of 22.5 MW are already in GEM.
- **Timepoints and replacements.** Several GEM plants carry "timepoint" units for a new build on an old site (Keadby, Kilroot, Immingham, Damhead Creek). A Capacity Market agreement for "refurbishing" plant is often a life extension, not a new unit.
- **Names.** Grid and market registers use the company's project name (for example "Mablethorpe Storage" for the Theddlethorpe site). Match by owner, connection site and capacity, not by name alone.
- **North Yorkshire rows.** The five Drax rows have "North Yorkshire" as State/Province. Flag it for a fix in the web form.

## Search vocabulary

DCO (development consent order), NSIP (nationally significant infrastructure project), section 36 consent, SIP and infrastructure consent order (Wales), DNS (the older Welsh regime), regionally significant development (Northern Ireland), OCGT and CCGT (open and combined cycle gas turbine), peaker, reciprocating engine, flexible generation, TEC (transmission entry capacity), CMU (capacity market unit), T-4 and T-1, derated capacity, MWth (thermal input, never capacity), MCP (medium combustion plant), specified generator, Part A(1) installation, standby generator, energy centre, behind the meter, carbon capture power station, FID (final investment decision).

## Site access

Checked through scripts/fetch.py on 21 December 2026.

- gov.uk, assets.publishing.service.gov.uk, legislation.gov.uk, gov.wales, gov.scot: plain fetch works.
- neso.energy and api.neso.energy: plain fetch works; the CSV files download directly.
- national-infrastructure-consenting.planninginspectorate.gov.uk and nsip-documents.planninginspectorate.gov.uk: plain fetch works.
- energyconsents.scot: the www address redirects to the bare host energyconsents.scot, and the search only works there. The bare host's certificate chain is incomplete, so Python reads it with certificate checks off (curl and browsers accept it). The search is a form post that carries the page's hidden view state; the harvester scripts it. Case pages are plain addresses: https://energyconsents.scot/ApplicationDetails.aspx?cr=ECU00003433 (the Peterhead Low Carbon CCGT case)
- webservices.sepa.org.uk: open JSON service behind the SEPA register search; plain requests work.
- www.gov.uk/api/search.json and www.gov.uk/api/content/...: open JSON; plain requests work.
- data.elexon.co.uk: open JSON. bmrs.elexon.co.uk, epr.ofgem.gov.uk, planningcasework.service.gov.wales and planningregister.planningsystemni.gov.uk are script-driven apps: script them or read them through the real-Chrome route. None is a reason to stop.
- environment.data.gov.uk/public-register: plain fetch works, and the JSON API answers.
- naturalresources.wales refused the connection outright, and public-registers.daera-ni.gov.uk and planningni.gov.uk timed out, by plain fetch and every rung of fetch.py (status 000 with no reply). The Wayback Machine answers for naturalresources.wales. publicregister.naturalresources.wales works. These look like hosts that refuse connections from outside the UK; try the real-Chrome route, then Wayback, before calling them blocked.
- emrdeliverybody.com/CM/Registers.aspx: gone (404). Use the NESO register.
- infrastructure-ni.gov.uk/articles/regionally-significant-planning-applications and daera-ni.gov.uk/articles/industrial-pollution-public-registers: gone (404). Use the topic pages above.
- northernpowergrid.com: fetch.py needed the real-Chrome page load.
- energynetworks.org: Cloudflare challenge, cleared by fetch.py's Chrome clearance; the embedded capacity register page address returned a "not found" page, so use the operators' own registers above.

## Open questions for the team

- Northern Ireland units follow the Ireland ruling on SEMO awards (Status Detail only). The Ireland batch covered Irish plants only, so this batch reads the T-4 2029/2030 and T-1 2026/2027 reports again for the Northern Ireland units.
- The captive LNG memo for the UK used a 50 MW threshold. GEM's UK threshold is 20 MW. Check the script's country list.
- Wilton CCGT Projects 1 and 2 on the transmission register and GEM's Tees Combined-Cycle Power Plant: same project?
- Whether the Bute Hydrogen Projects (Haldane Energy) are gas plants with hydrogen as a later fuel, or hydrogen only, and so in scope or not.
