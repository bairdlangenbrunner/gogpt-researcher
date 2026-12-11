# Access ledger: us-in

Written 2026-12-10 23:48:23. 39 sources are on the scope's list. 38 opened, 0 opened only in part, 9 could not be opened (0 of those still lack a route). 0 other cited pages load.

## Opened

### PJM interconnection queue, the planning queues XML (serial, transition cycle and new rules rows, every status)

Address: https://www.pjm.com/planning/service-requests/interconnection-queues

Read: 4 saved documents, 5 items listed as read in the run's answers, a test read of 23,243,330 bytes. Saved copy: scopes/us-in/work/access/pjm-queue.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (5 items listed as read in the run's answers); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### PJM transition cycle and cycle projects list (the C01 and AH rows, the current new-rules queue)

Address: https://www.pjm.com/planning/service-requests/interconnection-queues

Read: 4 saved documents, 6 items listed as read in the run's answers, a test read of 3,739,332 bytes. Saved copy: scopes/us-in/work/access/pjm-cycle.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (6 items listed as read in the run's answers); the fetch ladder worked on 2026-12-10 (route direct_post); the site's own data call worked on 2026-12-10 (route direct_post); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### MISO generator interconnection queue (the JSON behind the public queue page)

Address: https://www.misoenergy.org/planning/resource-utilization/interconnection-queue/

Read: 4 saved documents, 9 items listed as read in the run's answers, a test read of 2,399,767 bytes. Saved copy: scopes/us-in/work/access/miso-queue.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (9 items listed as read in the run's answers); the fetch ladder worked on 2026-12-10 (route curl); the site's own data call worked on 2026-12-10 (443 rows with state IN); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### IDEM Virtual File Cabinet, the complete Office of Air Quality record (every air permit application, draft, proposed and final permit, with compliance, correspondence, inspection and enforcement documents, by source id)

Address: https://vfc.idem.in.gov/

Read: 2134 saved documents, 5 items listed as read in the run's answers, a test read of 27,478 bytes. Saved copy: scopes/us-in/work/access/idem-vfc.txt.
Worked through: a harvester script (2134 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (redirects to ecm.idem.in.gov/cs/idcplg, Oracle WebCenter Content, opens with a plain GET); the fetch ladder worked on 2026-12-10 (route direct_get, warm_cookie); the site's own data call worked on 2026-12-10 (IsJson=1 returns search rows as JSON; 18,006 permit documents since 2025-01-01, read in monthly windows because a query is capped at 10,000 hits); the site's own data call failed on 2026-12-10 (an empty SearchProviders value gives 'No instances were found with provider'; omit it and set SearchQueryFormat=UNIVERSAL); the site's own data call worked on 2026-12-10 (route direct_get, warm_cookie); a harvester script worked on 2026-12-10 (5 items listed as read in the run's answers); a harvester script worked on 2026-12-10 (scopes/us-in/harvest_permits.py searched by source id and read a draft permit (Project Maize 50515d.pdf, 66 generators of 3,490 kW)); a harvester script worked on 2026-12-10 (2134 documents saved; access_check: access proof sample).

### An IDEM Virtual File Cabinet permit PDF (a draft permit for a data center generator fleet)

Address: https://ecm.idem.in.gov/cs/idcplg?IdcService=GET_FILE&dID=84014329&dDocName=84022473&Rendition=web&allowInterrupt=1&noSaveAs=1

Read: 6 saved documents, 21 items listed as read in the run's answers, a test read of 1,320,415 bytes. Saved copy: scopes/us-in/work/access/idem-vfc-document.pdf.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (GET_FILE with dID, dDocName and Rendition=web downloads the PDF with no sign-in); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### IDEM list of currently permitted air sources (source id, company, county, address, permit level and dates; XLSX, 4,404 sources)

Address: https://www.in.gov/idem/airpermit/files/permitted_sources.xlsx

Read: 171 saved documents, 2 items listed as read in the run's answers, a test read of 49,387 bytes. Saved copy: scopes/us-in/work/access/idem-permitted-sources.txt.
Worked through: a harvester script (171 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (status 200); the fetch ladder failed on 2026-12-10 (status 404); the fetch ladder worked on 2026-12-10 (route curl); the fetch ladder failed on 2026-12-10 (HTTP 404); a harvester script failed on 2026-12-10 (status 404; local record); a harvester script worked on 2026-12-10 (171 documents saved; access_check: access proof sample); a Wayback copy failed on 2026-12-10 (no saved copy); a search for the document failed (agent gave up: dead: Address from a search result returned 404 on fetch.py. Not relevant after that).

### IDEM public notices, all regions (one table row per notice under each county, with the air permit number and the notice PDF)

Address: https://www.in.gov/idem/public-notices/public-notices-all-regions/

Read: 4 saved documents, 2 items listed as read in the run's answers, a test read of 226,509 bytes. Saved copy: scopes/us-in/work/access/idem-public-notices.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### IDEM Air Quality Permit Status Search (CAATS), the pending permit status tool

Address: https://caats.idem.in.gov/home.xhtml

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 9,010 bytes. Saved copy: scopes/us-in/work/access/idem-caats.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a full Chrome page load failed on 2026-12-10 (fetch.py --render returned a nearly empty page); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample); another copy of the document worked on 2026-12-10 (EPA ECHO carries the same source ids and permits).
What a person must do: The CAATS search page does not render for a script or for Chrome through fetch.py (empty document). A person can open https://caats.idem.in.gov/ in a browser and search by source name or county; the Virtual File Cabinet gives the same permits, so this is a convenience, not a gap.

### IDEM air permitting pages: pending and issued permits, permit programs, Title V and construction permit guidance

Address: https://www.in.gov/idem/airpermit/information-about/pending-and-issued-permits

Read: 2 items listed as read in the run's answers, a test read of 49,387 bytes. Saved copy: scopes/us-in/work/access/idem-permit-pages.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl).

### EPA Enforcement and Compliance History Online (ECHO) facility search and detailed facility reports

Address: https://echo.epa.gov/facilities/facility-search

Read: 4 saved documents, 2 items listed as read in the run's answers, a test read of 159,433 bytes. Saved copy: scopes/us-in/work/access/epa-echo.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (2 items listed as read in the run's answers); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### IURC Online Services Portal, case search (companion web service behind the Advanced Search page)

Address: https://iurc.portal.in.gov/advanced-search/

Read: 14 saved documents, 3 items listed as read in the run's answers, a test read of 824 bytes. Saved copy: scopes/us-in/work/access/iurc-case-search.txt.
Worked through: a harvester script (14 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder partly worked on 2026-12-10 (Power Apps page with a reCAPTCHA; the check is only in the browser); the fetch ladder worked on 2026-12-10 (route direct_post); the site's own data call worked on 2026-12-10 (route direct_post); a harvester script worked on 2026-12-10 (14 documents saved; access_check: access proof sample); a harvester script failed on 2026-12-10 (status 500; commission call failed three times).

### IURC docketed case page (caption, parties, hearings, orders, filings)

Address: https://iurc.portal.in.gov/docketed-case-details/?id=a0029252-4a84-f111-ab0f-001dd80a623a

Read: 4 saved documents, 9 items listed as read in the run's answers, a test read of 57,772 bytes. Saved copy: scopes/us-in/work/access/iurc-case-page.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### An IURC filing PDF (the portal's sharepointdocumentlocation link)

Address: https://iurc.portal.in.gov/_entity/sharepointdocumentlocation/4075f422-ebb8-e711-811d-1458d04ef938/bb9c6bba-fd52-45ad-8e64-a444aef13c39?file=45000%20201710241412.pdf

Read: 2700 saved documents, 11 items listed as read in the run's answers, a test read of 771,532 bytes. Saved copy: scopes/us-in/work/access/iurc-filing-pdf.pdf.
Worked through: a harvester script (2700 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (filing PDFs download with a plain GET); the fetch ladder worked on 2026-12-10 (route curl); a harvester script failed on 2026-12-10 (status 400; commission document); a harvester script worked on 2026-12-10 (2700 documents saved; access_check: access proof sample).

### IURC integrated resource plan page (each utility's submitted plan and appendices, the public comments, the director's draft and final reports)

Address: https://www.in.gov/iurc/energy-division/electricity-industry/integrated-resource-plans

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 139,746 bytes. Saved copy: scopes/us-in/work/access/iurc-irp-page.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### IURC weekly filings and new-case lists (the commission's list of what was filed each week)

Address: https://www.in.gov/iurc/docketed-cases/find-a-docketed-case/weekly-agendas

Read: 4 saved documents, 8 items listed as read in the run's answers, a test read of 113,839 bytes. Saved copy: scopes/us-in/work/access/iurc-weekly-filings.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### IURC staff reports on generation retirements (IC 8-1-8.5-13)

Address: https://www.in.gov/iurc/research-policy-and-planning-division/generation-retirements-iurc-staff-reports

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 100,516 bytes. Saved copy: scopes/us-in/work/access/iurc-retirement-reports.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Office of Utility Consumer Counselor (the consumer advocate's testimony and comments on plans and certificates)

Address: https://www.in.gov/oucc/

Read: 4 saved documents, 2 items listed as read in the run's answers, a test read of 48,190 bytes. Saved copy: scopes/us-in/work/access/oucc.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Duke Energy Indiana news and plans (Cayuga, Gibson, Edwardsport, Cayuga 2 new gas units, Noblesville, Wheatland)

Address: https://www.duke-energy.com/our-company/about-us/power-plants

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 926,623 bytes. Saved copy: scopes/us-in/work/access/duke-energy-indiana.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### NIPSCO generation plans (Schahfer, Michigan City, Sugar Creek, the Malden project, new gas and storage)

Address: https://www.nipsco.com/our-company/about-us

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 275,789 bytes. Saved copy: scopes/us-in/work/access/nipsco.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (status 404); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### AES Indiana integrated resource plan and generation (Petersburg gas conversion, Eagle Valley, Harding Street)

Address: https://www.aesindiana.com/integrated-resource-plan

Read: 4 saved documents, 2 items listed as read in the run's answers, a test read of 71,973 bytes. Saved copy: scopes/us-in/work/access/aes-indiana.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### CenterPoint Energy Indiana South generation (A. B. Brown, Culley, the new gas units)

Address: https://www.centerpointenergy.com/en-us/corporate/about-us

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 337,712 bytes. Saved copy: scopes/us-in/work/access/centerpoint-indiana.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (status 404); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Indiana Michigan Power generation (Rockport, the 1,520 MW Rockport energy center, Fort Wayne data center load)

Address: https://www.indianamichiganpower.com/

Read: 4 saved documents, 7 items listed as read in the run's answers, a test read of 178,759 bytes. Saved copy: scopes/us-in/work/access/indiana-michigan-power.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Hoosier Energy generation and resource plan (Lawrence County, Worthington, the 2026 plan)

Address: https://www.hepn.com/

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 201,531 bytes. Saved copy: scopes/us-in/work/access/hoosier-energy.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Indiana Municipal Power Agency generation (Anderson, Richmond, the certificate case 46395)

Address: https://www.impa.com/

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 482,881 bytes. Saved copy: scopes/us-in/work/access/impa.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the fetch ladder failed on 2026-12-10 (HTTP 404); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample); a Wayback copy worked on 2026-12-10 (1 saved copies); a search for the document failed (agent gave up: dead: The page returns an error on the live site. The Wayback lookup at archive.org/wayback/available found the August 2, 2024 snapshot, which shows the values).

### Wabash Valley Power Association generation (Vermillion, Wabash River, Hoosier-area additions, the certificate case 46505)

Address: https://www.wvpa.com/

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 62,117 bytes. Saved copy: scopes/us-in/work/access/wvpa.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### EPA Clean Air Markets Program Data (CAMPD) unit-level emissions and operating data

Address: https://campd.epa.gov/

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 56,585 bytes. Saved copy: scopes/us-in/work/access/epa-campd.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (1 items listed as read in the run's answers); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).
What a person must do: The DEMO_KEY route is rate limited; a full pull needs a free API key from https://www.epa.gov/power-sector/cam-api-portal, which Baird registers by hand and stores outside the repo. No script registers or signs in for him.

### EIA-860M newest monthly generator file

Address: https://www.eia.gov/electricity/data/eia860m/

Read: 8 saved documents, 2 items listed as read in the run's answers, a test read of 93,649 bytes. Saved copy: scopes/us-in/work/access/eia-860m.txt.
Worked through: a harvester script (8 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (8 documents saved; access_check: access proof sample).

### EIA-860 annual survey, ownership and plant tables

Address: https://www.eia.gov/electricity/data/eia860/

Read: 4 saved documents, 4 items listed as read in the run's answers, a test read of 67,566 bytes. Saved copy: scopes/us-in/work/access/eia-860.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### SEC EDGAR full-text search for NiSource, IPALCO (AES Indiana), Duke Energy, AEP (Indiana Michigan Power), Vistra, Talen and other filers naming Indiana plants

Address: https://efts.sec.gov/LATEST/search-index?q=%22Rockport%22%20%22combined%20cycle%22&forms=10-K,10-Q,8-K

Read: 4 saved documents, 5 items listed as read in the run's answers, a test read of 65,102 bytes. Saved copy: scopes/us-in/work/access/sec-edgar.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route sec_declared_ua); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Environmental Integrity Project Oil and Gas Watch, Indiana power plant projects

Address: https://oilandgaswatch.org/

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 21,612 bytes. Saved copy: scopes/us-in/work/access/eip-oil-gas-watch.txt.
Worked through: the fetch ladder (OK).
Routes tried: the fetch ladder worked on 2026-12-10 (route disk_cache); the fetch ladder worked on 2026-12-10 (OK); the fetch ladder failed on 2026-12-10 (HTTP 000); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample); a search for the document failed (agent gave up: blocked: Not fetched; the sister facility page showed only a script shell).

### Industrial cogeneration and captive plants in Indiana (steel mills, refineries, corn and food processing, universities)

Address: https://www.eia.gov/electricity/data/eia860m/

Read: 5 items listed as read in the run's answers, a test read of 93,649 bytes. Saved copy: scopes/us-in/work/access/industrial-cogeneration.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl).

### Data center news and trackers for Indiana (Amazon in New Carlisle and Portage, Lavender Fields in Michigan City, RadiusDC in Hendricks County, Microsoft and Amazon in Tipton County, Fort Wayne, Lebanon)

Address: https://www.datacenterdynamics.com/en/search/?q=Indiana%20gas%20generators

Read: 4 saved documents, 14 items listed as read in the run's answers, a test read of 105,854 bytes. Saved copy: scopes/us-in/work/access/data-centers.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_clearance); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Possible updates sheet, Indiana rows

Address: https://docs.google.com/spreadsheets/d/1GAXwGdI0UFeW9mFSxJhhR6MRBW7VDtlWBqsooVZyUzs

Read: 1 items listed as read in the run's answers.
Worked through: the fetch ladder (route gws-gem).
Routes tried: the fetch ladder worked on 2026-12-10 (route gws-gem).

### Captive LNG sheet, Indiana rows

Address: https://docs.google.com/spreadsheets/d/19YvVT918PYHq_DkdvKWtoXYJ2Xl7l7R3

Read: 2 items listed as read in the run's answers.
Worked through: the fetch ladder (route gws-gem).
Routes tried: the fetch ladder worked on 2026-12-10 (route gws-gem); a harvester script worked on 2026-12-10 (2 items listed as read in the run's answers).

### Indiana news: Indiana Capital Chronicle, Inside Indiana Business, Indiana Economic Digest, local papers (Michigan City News-Dispatch, South Bend Tribune, Evansville Courier & Press, Terre Haute Tribune-Star)

Address: https://indianacapitalchronicle.com/

Read: 4 saved documents, 7 items listed as read in the run's answers, a test read of 212,203 bytes. Saved copy: scopes/us-in/work/access/state-news.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Indiana public notices (Hoosier State Press Association, public notice Indiana)

Address: https://publicnoticeindiana.com/

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 242,953 bytes. Saved copy: scopes/us-in/work/access/public-notices.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Indiana Economic Development Corporation (incentive awards and large project announcements, including data center campuses)

Address: https://www.iedc.in.gov/

Read: 4 saved documents, 2 items listed as read in the run's answers, a test read of 91,167 bytes. Saved copy: scopes/us-in/work/access/iedc.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### County and city commissioners, councils, plan commissions, boards of zoning appeals and tax abatement (economic revitalization area) resolutions around the GEM plants and the leads

Address: https://www.portercountyin.gov/

Read: 128 saved documents, 5 items listed as read in the run's answers, a test read of 99,505 bytes. Saved copy: scopes/us-in/work/access/local-planning-records.txt.
Worked through: a harvester script (128 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (curl gets 403; the browser-fingerprint route opens it); the fetch ladder worked on 2026-12-10 (browser-fingerprint route); the fetch ladder failed on 2026-12-10 (403 from curl and 500 from fetch.py on 2026-12-10); the fetch ladder worked on 2026-12-10 (route curl); another form of the address failed on 2026-12-10 (Indianapolis, South Bend, Fort Wayne, Evansville and others are not Legistar clients (Access Denied or not found)); the site's own data call worked on 2026-12-10 (WordPress media API lists agenda PDFs); a harvester script worked on 2026-12-10 (AgendaCenter search by date range); a harvester script partly worked on 2026-12-10 (opens, but the harvester finds no dated links on the index); a harvester script worked on 2026-12-10 (128 documents saved; access_check: access proof sample).
What a person must do: The harvester reads 34 bodies (Porter, Hamilton, Lawrence, Henry, La Porte, Boone, St. Joseph, Allen, Noblesville, Anderson, Plainfield, Avon, Fort Wayne, Michigan City, New Carlisle, Portage, Burns Harbor, East Chicago, Whiting, Plymouth, Spencer, Gibson, Pike, Knox, Wells, Morgan, Terre Haute and others; see local_records.md). A person must open the records of the bodies it cannot page through and read them for a plant, a lead or a data center: Tipton County and Hendricks County commissioners (CivicPlus document centers), the Town of Plainfield petition files on iWorQ (RadiusDC), Marshall County commissioners, Lake County and the cities of Gary and Hammond, Jasper, Greene and Vigo counties, Sullivan County, Warrick, Posey and Vermillion counties, Marion County and Indianapolis (Municode Meetings refuses scripts), and Madison, Dearborn and the cities of Lawrenceburg and Rockport. Each is listed with its reason in not_posted in local_records.json. Ask the clerk or auditor for minutes that name a plant or a data center, and the sweep says in each plant's note which bodies were read.

## Opened only in part

None.

## Could not open

### Indiana Secretary of State business search (INBiz, who is behind a project company)

Address: https://bsd.sos.in.gov/PublicBusinessSearch

Read: a test read of 919 bytes.
Routes tried: the fetch ladder failed on 2026-12-10 (status 403); a full Chrome page load failed on 2026-12-10 (status 403); another form of the address failed on 2026-12-10 (no variant opened: https://bsd.sos.in.gov/PublicBusinessSearch/: 403; https://www.bsd.sos.in.gov/PublicBusinessSearch: 000; https://www.bsd.sos.in.gov/PublicBusinessSearch/: 000; http://bsd.sos.in.gov/PublicBusinessSearch: 403; http://bsd.sos.in.gov/PublicBusinessSearch/: 403; http://www.bsd.sos.in.gov/PublicBusinessSearch: 000; http://www.bsd.sos.in.gov/PublicBusinessSearch/: 000); the site's own data call failed on 2026-12-10 (The search posts a form to the same host; the posted address answered 403 from the same CDN block as the page on 2026-12-10. The state's open data portal was searched by name for the project companies and lists none); a Wayback copy worked on 2026-12-10 (saved copy https://web.archive.org/web/20260601155318/https://bsd.sos.in.gov/publicbusinesssearch); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document failed on 2026-12-10 (Web search for the project companies (Sycamore Riverside Energy, Hatchworks, Lavender Fields Holdings, Maple Creek Energy) found no other copy of the state's company record; the permits and commission cases name the owners).
Archives: a Wayback copy ok (saved copy https://web.archive.org/web/20260601155318/https://bsd.sos.in.gov/publicbusinesssearch); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: Web search for the project companies (Sycamore Riverside Energy, Hatchworks, Lavender Fields Holdings, Maple Creek Energy) found no other copy of the state's company record; the permits and commission cases name the owners..
Every route that applies has been tried.
What a person must do: The Secretary of State business search (bsd.sos.in.gov) answers 403 to every script and to Chrome through fetch.py on 2026-12-10. A person looks up a project company in a browser; the formation date and registered agent are the only facts taken from it, and the permit and the commission case usually name the owner already.

### cited page on indianaeconomicdigest.net

Address: https://indianaeconomicdigest.net/MobileContent/Default/Top-Story/Article/NIPSCO-looking-to-build-massive-natural-gas-plant-in-Jasper-County-to-serve-data-centers/-3/5309/119990

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 161 characters); another form of the address failed on 2026-12-10 (no variant opened: https://indianaeconomicdigest.net/MobileContent/Default/Top-Story/Article/NIPSCO-looking-to-build-massive-natural-gas-plant-in-Jasper-County-to-serve-data-centers/-3/5309/119990/: 404; https://www.indianaeconomicdigest.net/MobileContent/Default/Top-Story/Article/NIPSCO-looking-to-build-massive-natural-gas-plant-in-Jasper-County-to-serve-data-centers/-3/5309/119990: 404; https://www.indianaeconomicdigest.net/MobileContent/Default/Top-Story/Article/NIPSCO-looking-to-build-massive-natural-gas-plant-in-Jasper-County-to-serve-data-centers/-3/5309/119990/: 404; http://indianaeconomicdigest.net/MobileContent/Default/Top-Story/Article/NIPSCO-looking-to-build-massive-natural-gas-plant-in-Jasper-County-to-serve-data-centers/-3/5309/119990: 404; http://indianaeconomicdigest.net/MobileContent/Default/Top-Story/Article/NIPSCO-looking-to-build-massive-natural-gas-plant-in-Jasper-County-to-serve-data-centers/-3/5309/119990/: 404; http://www.indianaeconomicdigest.net/MobileContent/Default/Top-Story/Article/NIPSCO-looking-to-build-massive-natural-gas-plant-in-Jasper-County-to-serve-data-centers/-3/5309/119990: 404; http://www.indianaeconomicdigest.net/MobileContent/Default/Top-Story/Article/NIPSCO-looking-to-build-massive-natural-gas-plant-in-Jasper-County-to-serve-data-centers/-3/5309/119990/: 404); the site's own data call does not apply on 2026-12-10 (The site is a news page with no data interface to call); a Wayback copy failed on 2026-12-10 (no saved copy); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document worked on 2026-12-10 (The same story is cited from a second news site, the InkFreeNews article already in the Schahfer record); a search for the document failed (agent gave up: dead: already listed as gone in the brief; no saved copy; replaced by the InkFreeNews article).
Archives: a Wayback copy fail (no saved copy); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: The same story is cited from a second news site, the InkFreeNews article already in the Schahfer record..
Every route that applies has been tried.

### cited page on kindle-energy.com

Address: https://kindle-energy.com/about-us/about-kindle-energy/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 5717 characters); another form of the address failed on 2026-12-10 (no variant opened: https://kindle-energy.com/about-us/about-kindle-energy: 404; https://www.kindle-energy.com/about-us/about-kindle-energy: 404; https://www.kindle-energy.com/about-us/about-kindle-energy/: 404; http://kindle-energy.com/about-us/about-kindle-energy: 404; http://kindle-energy.com/about-us/about-kindle-energy/: 404; http://www.kindle-energy.com/about-us/about-kindle-energy: 404; http://www.kindle-energy.com/about-us/about-kindle-energy/: 404); the site's own data call does not apply on 2026-12-10 (Company about page with no data interface to call); a Wayback copy worked on 2026-12-10 (26 saved copies); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document worked on 2026-12-10 (The Talen Energy quarterly report of June 30, 2026 states the Lawrenceburg ownership, and a saved copy of this page from April 12, 2026 loads and passed the verifier); a search for the document failed (agent gave up: dead: Not re-fetched; brief says it no longer opens and the saved copy lacks the value).
Archives: a Wayback copy ok (26 saved copies); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: The Talen Energy quarterly report of June 30, 2026 states the Lawrenceburg ownership, and a saved copy of this page from April 12, 2026 loads and passed the verifier..
Every route that applies has been tried.

### cited page on knoxcounty.in.gov

Address: https://knoxcounty.in.gov/county-commissioners-2020

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (status 404); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 8617 characters); another form of the address failed on 2026-12-10 (no variant opened: https://knoxcounty.in.gov/county-commissioners-2020/: 404; https://www.knoxcounty.in.gov/county-commissioners-2020: 000; https://www.knoxcounty.in.gov/county-commissioners-2020/: 000; http://knoxcounty.in.gov/county-commissioners-2020: 404; http://knoxcounty.in.gov/county-commissioners-2020/: 404; http://www.knoxcounty.in.gov/county-commissioners-2020: 000; http://www.knoxcounty.in.gov/county-commissioners-2020/: 000); the site's own data call does not apply on 2026-12-10 (County page that lists minutes by month; no data interface to call); a harvester script failed on 2026-12-10 (status 404; local records index page failed three times); a Wayback copy worked on 2026-12-10 (saved copy https://web.archive.org/web/20250624154710/http://knoxcounty.in.gov/county-commissioners-2020); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document failed on 2026-12-10 (Web search for Knox County commissioner minutes of 2020 returned only this index page and unrelated counties; no second copy exists).
Archives: a Wayback copy ok (saved copy https://web.archive.org/web/20250624154710/http://knoxcounty.in.gov/county-commissioners-2020); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: Web search for Knox County commissioner minutes of 2020 returned only this index page and unrelated counties; no second copy exists..
Every route that applies has been tried.

### cited page on maplecreekenergy.com

Address: https://maplecreekenergy.com/news/advanced-powers-640-mw-maple-creek-development-secures-ge-vernova-h-class-equipment-accelerating-development-timeline

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 16490 characters); another form of the address failed on 2026-12-10 (no variant opened: https://maplecreekenergy.com/news/advanced-powers-640-mw-maple-creek-development-secures-ge-vernova-h-class-equipment-accelerating-development-timeline/: 404; https://www.maplecreekenergy.com/news/advanced-powers-640-mw-maple-creek-development-secures-ge-vernova-h-class-equipment-accelerating-development-timeline: 404; https://www.maplecreekenergy.com/news/advanced-powers-640-mw-maple-creek-development-secures-ge-vernova-h-class-equipment-accelerating-development-timeline/: 404; http://maplecreekenergy.com/news/advanced-powers-640-mw-maple-creek-development-secures-ge-vernova-h-class-equipment-accelerating-development-timeline: 404; http://maplecreekenergy.com/news/advanced-powers-640-mw-maple-creek-development-secures-ge-vernova-h-class-equipment-accelerating-development-timeline/: 404; http://www.maplecreekenergy.com/news/advanced-powers-640-mw-maple-creek-development-secures-ge-vernova-h-class-equipment-accelerating-development-timeline: 404; http://www.maplecreekenergy.com/news/advanced-powers-640-mw-maple-creek-development-secures-ge-vernova-h-class-equipment-accelerating-development-timeline/: 404); the site's own data call does not apply on 2026-12-10 (Company news page with no data interface to call); a Wayback copy worked on 2026-12-10 (4 saved copies); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document worked on 2026-12-10 (The commission petition of December 2025 gives the same 640 MW first phase and a saved copy of this release from December 26, 2025 passed the verifier); a search for the document failed (agent gave up: dead: Existing link, not retried beyond the saved copy already staged. Replacement: POWER magazine article for owners and turbine).
Archives: a Wayback copy ok (4 saved copies); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: The commission petition of December 2025 gives the same 640 MW first phase and a saved copy of this release from December 26, 2025 passed the verifier..
Every route that applies has been tried.

### cited page on noblesville.in.gov

Address: https://www.noblesville.in.gov/AgendaCenter/ViewFile/Agenda/_12042026-382?packet=true

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (status 403); a full Chrome page load worked on 2026-12-10 (Chrome load answered 200); another form of the address failed on 2026-12-10 (no variant opened: https://noblesville.in.gov/AgendaCenter/ViewFile/Agenda/_12042026-382?packet=true: 403; https://noblesville.in.gov/AgendaCenter/ViewFile/Agenda/_12042026-382/?packet=true: 403; https://www.noblesville.in.gov/AgendaCenter/ViewFile/Agenda/_12042026-382/?packet=true: 403; http://noblesville.in.gov/AgendaCenter/ViewFile/Agenda/_12042026-382?packet=true: 403; http://noblesville.in.gov/AgendaCenter/ViewFile/Agenda/_12042026-382/?packet=true: 403; http://www.noblesville.in.gov/AgendaCenter/ViewFile/Agenda/_12042026-382?packet=true: 403; http://www.noblesville.in.gov/AgendaCenter/ViewFile/Agenda/_12042026-382/?packet=true: 403); the site's own data call does not apply on 2026-12-10 (A CivicPlus agenda center file address with no separate data interface; the plain request is refused with 403 by the site); a harvester script failed on 2026-12-10 (status 403; local record); a Wayback copy failed on 2026-12-10 (The archive.org availability lookup lists no snapshot of this address (2026-12-10)); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy); another copy of the document failed on 2026-12-10 (Web search for the Noblesville December 4, 2026 packet returned no copy on any other site).
Archives: a Wayback copy fail (The archive.org availability lookup lists no snapshot of this address (2026-12-10).); archive.today fail (archive.today answered 200 and gave no copy.).
Other copies looked for: Web search for the Noblesville December 4, 2026 packet returned no copy on any other site..
Every route that applies has been tried.

### cited page on sycamoreriverside.invenergy.com

Address: https://sycamoreriverside.invenergy.com/assets/img/INV_ProjectFactSheet_Dev_SycamoreRiverside_v1-002.pdf

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 57285 characters); another form of the address failed on 2026-12-10 (no variant opened: https://sycamoreriverside.invenergy.com/assets/img/INV_ProjectFactSheet_Dev_SycamoreRiverside_v1-002.pdf/: 404; https://www.sycamoreriverside.invenergy.com/assets/img/INV_ProjectFactSheet_Dev_SycamoreRiverside_v1-002.pdf: 404; https://www.sycamoreriverside.invenergy.com/assets/img/INV_ProjectFactSheet_Dev_SycamoreRiverside_v1-002.pdf/: 404; http://sycamoreriverside.invenergy.com/assets/img/INV_ProjectFactSheet_Dev_SycamoreRiverside_v1-002.pdf: 404; http://sycamoreriverside.invenergy.com/assets/img/INV_ProjectFactSheet_Dev_SycamoreRiverside_v1-002.pdf/: 404; http://www.sycamoreriverside.invenergy.com/assets/img/INV_ProjectFactSheet_Dev_SycamoreRiverside_v1-002.pdf: 404; http://www.sycamoreriverside.invenergy.com/assets/img/INV_ProjectFactSheet_Dev_SycamoreRiverside_v1-002.pdf/: 404); the site's own data call does not apply on 2026-12-10 (A static file with no data interface to call); a Wayback copy worked on 2026-12-10 (1 saved copies); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document worked on 2026-12-10 (The commission order in cause 46295 and Invenergy's own news releases give the plant size, and a saved copy of the fact sheet from March 7, 2025 passed the verifier); a search for the document failed (agent gave up: dead: Brief says the link no longer opens and the saved copy lacks the values. Not retried further in this run).
Archives: a Wayback copy ok (1 saved copies); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: The commission order in cause 46295 and Invenergy's own news releases give the plant size, and a saved copy of the fact sheet from March 7, 2025 passed the verifier..
Every route that applies has been tried.

### cited page on townofplainfield.com

Address: https://www.townofplainfield.com/AgendaCenter/ViewFile/Agenda/_12032026-761

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (status 403); a full Chrome page load worked on 2026-12-10 (Chrome load answered 200); another form of the address failed on 2026-12-10 (no variant opened: https://townofplainfield.com/AgendaCenter/ViewFile/Agenda/_12032026-761: 403; https://townofplainfield.com/AgendaCenter/ViewFile/Agenda/_12032026-761/: 403; https://www.townofplainfield.com/AgendaCenter/ViewFile/Agenda/_12032026-761/: 403; http://townofplainfield.com/AgendaCenter/ViewFile/Agenda/_12032026-761: 403; http://townofplainfield.com/AgendaCenter/ViewFile/Agenda/_12032026-761/: 403; http://www.townofplainfield.com/AgendaCenter/ViewFile/Agenda/_12032026-761: 403; http://www.townofplainfield.com/AgendaCenter/ViewFile/Agenda/_12032026-761/: 403); the site's own data call does not apply on 2026-12-10 (A CivicPlus agenda center file address with no separate data interface; the plain request is refused with 403 by the site); a harvester script failed on 2026-12-10 (status 403; local record); a Wayback copy failed on 2026-12-10 (The archive.org availability lookup lists no snapshot of this address (2026-12-10)); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy); another copy of the document failed on 2026-12-10 (Web search for the Plainfield December 3, 2026 packet found no copy; the town's own page and storage bucket were not indexed).
Archives: a Wayback copy fail (The archive.org availability lookup lists no snapshot of this address (2026-12-10).); archive.today fail (archive.today answered 200 and gave no copy.).
Other copies looked for: Web search for the Plainfield December 3, 2026 packet found no copy; the town's own page and storage bucket were not indexed..
Every route that applies has been tried.

### cited page on whitingindiana.com

Address: https://www.whitingindiana.com/documents/Goverment/Agendas%20and%20Minutes/City%20Council/2026/CC_2026_04-21.pdf?t=202605140944220

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (status 200); a full Chrome page load worked on 2026-12-10 (Chrome load answered 200); another form of the address failed on 2026-12-10 (no variant opened: https://whitingindiana.com/documents/Goverment/Agendas%20and%20Minutes/City%20Council/2026/CC_2026_04-21.pdf?t=202605140944220: 200; https://whitingindiana.com/documents/Goverment/Agendas%20and%20Minutes/City%20Council/2026/CC_2026_04-21.pdf/?t=202605140944220: 404; https://www.whitingindiana.com/documents/Goverment/Agendas%20and%20Minutes/City%20Council/2026/CC_2026_04-21.pdf/?t=202605140944220: 404; http://whitingindiana.com/documents/Goverment/Agendas%20and%20Minutes/City%20Council/2026/CC_2026_04-21.pdf?t=202605140944220: 200; http://whitingindiana.com/documents/Goverment/Agendas%20and%20Minutes/City%20Council/2026/CC_2026_04-21.pdf/?t=202605140944220: 404; http://www.whitingindiana.com/documents/Goverment/Agendas%20and%20Minutes/City%20Council/2026/CC_2026_04-21.pdf?t=202605140944220: 200; http://www.whitingindiana.com/documents/Goverment/Agendas%20and%20Minutes/City%20Council/2026/CC_2026_04-21.pdf/?t=202605140944220: 404); the site's own data call does not apply on 2026-12-10 (A static document address with no data interface to call); a harvester script failed on 2026-12-10 (status 200; local record); a Wayback copy failed on 2026-12-10 (The archive.org availability lookup lists no snapshot of this address, with or without the query string (2026-12-10)); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy); another copy of the document failed on 2026-12-10 (Web search for the Whiting City Council minutes of April 21, 2026 returned only other cities and a school board story).
Archives: a Wayback copy fail (The archive.org availability lookup lists no snapshot of this address, with or without the query string (2026-12-10).); archive.today fail (archive.today answered 200 and gave no copy.).
Other copies looked for: Web search for the Whiting City Council minutes of April 21, 2026 returned only other cities and a school board story..
Every route that applies has been tried.
