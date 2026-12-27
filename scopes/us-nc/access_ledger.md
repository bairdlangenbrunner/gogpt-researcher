# Access ledger: us-nc

Written 2026-12-24 23:25:19. 21 sources are on the scope's list. 21 opened, 1 opened only in part, 8 could not be opened (0 of those still lack a route). 13 other cited pages load.

## Opened

### NC DEQ Division of Air Quality, list of every active permitted facility (AAPA all_permitted workbook, 1,625 facilities with Facility ID, permit number, permit type and status)

Address: https://files.nc.gov/deq/Air%20Quality/permits/aapa_reports/all_permitted.xlsx

Read: 5 saved documents, 1 items listed as read in the run's answers, a test read of 2,215,139 bytes. Saved copy: scopes/us-nc/work/access/daq-aapa-active.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route office, zip, pdf_via_ladder); a harvester script worked on 2026-12-10 (5 documents saved; access_check: access proof sample); another copy of the document worked on 2026-12-10 (plain curl 200, 280 KB workbook, 1,625 active facilities with Facility ID, county, SIC, permit number and class).

### NC DEQ Division of Air Quality, applications under review (aapa workbook, about 360 applications received and not yet issued)

Address: https://files.nc.gov/deq/Air%20Quality/permits/aapa_reports/aapa.xlsx

Read: 5 saved documents, 1 items listed as read in the run's answers, a test read of 382,239 bytes. Saved copy: scopes/us-nc/work/access/daq-aapa-pending.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route office, zip, pdf_via_ladder); a harvester script worked on 2026-12-10 (5 documents saved; access_check: access proof sample); another copy of the document worked on 2026-12-10 (plain curl 200, 52 KB workbook of applications under review (363 rows, with received date and status)).

### NC DEQ Air Quality Laserfiche WebLink: every permit, application review, public participation file and inspection by Facility ID (edocs.deq.nc.gov/AirQuality)

Address: https://edocs.deq.nc.gov/AirQuality/Welcome.aspx?dbid=0&repo=AirQuality

Read: 523 saved documents, 3 items listed as read in the run's answers, a test read of 13,110 bytes. Saved copy: scopes/us-nc/work/access/daq-edocs.txt.
Worked through: a harvester script (523 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (status 200); the fetch ladder worked on 2026-12-10 (route direct_post, warm_cookie); the site's own data call worked on 2026-12-10 (route direct_post, warm_cookie); a harvester script worked on 2026-12-10 (Facility ID plus Document Group Permitting returns 58 documents for Roxboro (7300029) in a few seconds; Public Participation holds public notices, draft permits and fact sheets); a harvester script failed on 2026-12-10 (status 000; HTTP 200, 2126 bytes, not a PDF); a harvester script failed on 2026-12-10 (status 000; HTTP 200, 85860235 bytes); a harvester script worked on 2026-12-10 (523 documents saved; access_check: access proof sample).

### NC DEQ air quality public notices and hearings (event cards, newest first)

Address: https://www.deq.nc.gov/public-notices-hearings?field_agency_department_target_id=122&title=

Read: 2 saved documents, 1 items listed as read in the run's answers, a test read of 74,106 bytes. Saved copy: scopes/us-nc/work/access/daq-notices.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### North Carolina Utilities Commission eDockets: every certificate (CPCN, E-2, E-7, EC-67, E-34 and E-100 dockets), the plan dockets and the documents filed in each

Address: https://starw1.ncuc.gov/NCUC/page/Dockets/portal.aspx

Read: 556 saved documents, 5 items listed as read in the run's answers, a test read of 31,945 bytes. Saved copy: scopes/us-nc/work/access/ncuc-dockets.txt.
Worked through: a harvester script (556 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (OK); the fetch ladder worked on 2026-12-10 (route disk_cache); the site's own data call worked on 2026-12-10 (ASP.NET search form posts with the replayed clearance cookie; docket number search is a prefix match written like E-2 Sub 1349; the docket page, Documents tab and paging all load); the site's own data call worked on 2026-12-10 (found E-2 Sub 1420 filed 2026-12-03: certificate for a 255 MW simple cycle turbine at 198 Energy Way, Hamlet, Richmond County); a harvester script worked on 2026-12-10 (556 documents saved; access_check: access proof sample).

### An NCUC filed document (Duke E-100 Sub 207 order of November 16, 2026, opened as a PDF)

Address: https://starw1.ncuc.gov/NCUC/ViewFile.aspx?Id=1cf27c90-9edb-42e4-a59e-e70f1782b717

Read: 2 saved documents, 2 items listed as read in the run's answers, a test read of 583,680 bytes. Saved copy: scopes/us-nc/work/access/ncuc-viewfile.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (fetch.py returned the PDF text after the Chrome clearance cookie; the same cookie and User-Agent replayed from curl_cffi or requests returns the PDF bytes (689 KB)); the fetch ladder worked on 2026-12-10 (route cf_impersonate, cf_clearance, pdf_via_ladder); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### Duke Energy Carolinas Resource Plan page (2025 plan: summary, chapters, appendices A to M, attachments)

Address: https://www.duke-energy.com/our-company/about-us/irp-carolinas/2025-crp

Read: 2 saved documents, 6 items listed as read in the run's answers, a test read of 976,902 bytes. Saved copy: scopes/us-nc/work/access/duke-crp.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample); a Wayback copy failed on 2026-12-10 (no saved copy); a search for the document failed (agent gave up: dead: Returned 404. The working page is https://www.duke-energy.com/info/smith).

### Dominion Energy integrated resource plan page (joint Virginia and North Carolina plans)

Address: https://www.dominionenergy.com/about/our-company/irp

Read: 2 saved documents, 2 items listed as read in the run's answers, a test read of 211,828 bytes. Saved copy: scopes/us-nc/work/access/dominion-irp.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### NCUC compliance plan dockets for cooperatives and municipal suppliers (E-100 Sub 210 and Sub 217: NCEMC, NCEMPA, NCMPA1, Fayetteville PWC, EnergyUnited, Carolina Power Partners, TVA)

Address: https://starw1.ncuc.gov/NCUC/ViewFile.aspx?Id=75784975-5c56-4f5f-9388-cc484fb9c4f5

Read: 2 saved documents, 5 items listed as read in the run's answers, a test read of 47,304 bytes. Saved copy: scopes/us-nc/work/access/ncuc-ceps-plans.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate, pdf_via_ladder); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### Berkeley Lab Queued Up interconnection queue workbook (Duke, PJM for Dominion and TVA requests in North Carolina)

Address: https://emp.lbl.gov/queues

Read: 2 saved documents, 1 items listed as read in the run's answers, a test read of 50,765 bytes. Saved copy: scopes/us-nc/work/access/lbnl-queued-up.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### Duke Energy OASIS (oasis.oati.com/DUK) interconnection queue

Address: https://www.oasis.oati.com/DUK/index.html

Read: 2 saved documents, 2 items listed as read in the run's answers, a test read of 455 bytes. Saved copy: scopes/us-nc/work/access/duke-oasis.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (status 200); a full Chrome page load partly worked on 2026-12-10 (The application shell loads but the queue lists need a signed-in session, which no script may create); the site's own data call partly worked on 2026-12-10 (Commission filings in E-2 Sub 1349, E-7 Sub 1297 and E-7 Sub 1330 describe which cluster each Duke project entered and were used to match requests); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample); a Wayback copy partly worked on 2026-12-10 (The Wayback index of the document folder lists only a few files; live guesses at file names found the Carolinas reports but no Duke Energy Progress report for 2024 or 2025); another copy of the document worked on 2026-12-10 (Duke posts its cluster study reports as public files on the OASIS document server; this one names each 2025 request with its size, fuel, county and point of interconnection); another copy of the document worked on 2026-12-10 (The 2024 Duke Energy Carolinas cluster report is public and read in full); another copy of the document worked on 2026-12-10 (queue read from the LBNL Queued Up workbook instead: 409 Duke rows for NC); a search for the document partly worked on 2026-12-10 (An aggregator lists the same requests as unnamed projects, so it adds no names).
What a person must do: A person with an OASIS login (a free guest registration at oasis.oati.com/DUK) opens Duke's generation interconnection queue list for North Carolina and exports it. The Berkeley Lab workbook stands in until then, and its Duke rows are read by pull_queues.py.

### PJM new services queue (Dominion North Carolina and Duke zone requests in PJM)

Address: https://www.pjm.com/planning/service-requests/services-request-status

Read: 3 saved documents, 2 items listed as read in the run's answers, a test read of 43,510 bytes. Saved copy: scopes/us-nc/work/access/pjm-queue.txt.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (status 200); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

### City, county and town planning records for every plant, in-development project and data center lead (agendas, packets, minutes, rezonings, special use permits, development agreements)

Address: https://rowancountync.api.civicclerk.com/v1/Events?$top=1

Read: 62 saved documents, 7 items listed as read in the run's answers, a test read of 3,851 bytes. Saved copy: scopes/us-nc/work/access/local-records.txt.
Worked through: a harvester script (62 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (Catawba County board page answered 404 through the fetch ladder; no agenda system link was found); the fetch ladder partly worked on 2026-12-10 (Cleveland County home page opens but lists a schedule PDF and recordings only; CivicClerk guesses clevelandcountync and clevelandconc answered 404); the fetch ladder failed on 2026-12-10 (Anson County home page did not open through the fetch ladder in this run; no agenda system was found); the fetch ladder worked on 2026-12-10 (route curl); another form of the address partly worked on 2026-12-10 (Gastonia moved to gastonianc.gov; the council page redirects there but the agenda system was not found; CivicClerk guesses for Gastonia answered 404); the site's own data call failed on 2026-12-10 (Catawba County CivicClerk tenant guesses catawbacountync, catawbacounty and catawbaconc answered 404 or no host); the site's own data call failed on 2026-12-10 (Legistar API for guessed clients (cityofgastonia, catawbacounty, greenvillenc, newhanover, nhcgov, wayne, clevelandcounty, halifax) gave an Akamai Access Denied page to plain requests with a browser User-Agent and Accept application/json); the site's own data call failed on 2026-12-10 (Greenville, New Hanover County, Anson County, Roanoke Rapids and Hamlet CivicClerk tenant guesses answered 404 or no host); the site's own data call worked on 2026-12-10 (Wake County Legistar file addresses read by exact client name wake; 160 agenda, minutes and packet files since 2025 saved and searched); the site's own data call worked on 2026-12-10 (Gaston County Legistar file addresses read by exact client name gaston; 29 agenda files since 2025 saved and searched); the site's own data call worked on 2026-12-10 (Goldsboro CivicClerk tenant goldsboronc answered; 206 files since 2025 saved and searched); the site's own data call worked on 2026-12-10 (Halifax County CivicClerk tenant halifaxconc answered; 100 files since 2025 saved and searched); the site's own data call worked on 2026-12-10 (Wayne County CivicClerk tenant wayneconc answered; files since 2025 listed and searched); a harvester script worked on 2026-12-10 (62 documents saved; access_check: access proof sample).
What a person must do: Catawba County, Cleveland County, Gastonia city, Hamlet and Anson County, Halifax and Roanoke Rapids, Greenville, New Hanover and Wayne County and Goldsboro post agendas in viewers or pages that refuse a script (what was tried is in harvest_local.py NOT_SCRIPTED). A person opens each and searches the last two years of agendas for a plant, data center, generator, turbine or battery-gas hybrid.

### EIA-860M newest monthly generator file

Address: https://www.eia.gov/electricity/data/eia860m/

Read: 2 saved documents, 1 items listed as read in the run's answers, a test read of 93,649 bytes. Saved copy: scopes/us-nc/work/access/eia-860m.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### EPA ECHO facility search (air emission sources by state and SIC)

Address: https://echo.epa.gov/facilities/facility-search

Read: 2 saved documents, 1 items listed as read in the run's answers, a test read of 90,578 bytes. Saved copy: scopes/us-nc/work/access/echo.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### North Carolina data center projects (Amazon Hamlet, Apple Maiden, Microsoft Catawba, Google Lenoir, T5 Kings Mountain, Compass, CyrusOne, others)

Address: https://www.deq.nc.gov/public-notices-hearings?field_agency_department_target_id=122&title=data+center

Read: 2 saved documents, 2 items listed as read in the run's answers, a test read of 74,156 bytes. Saved copy: scopes/us-nc/work/access/data-centers.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### Captive LNG workbook and LNG tracker download (lead list)

Address: https://docs.google.com/spreadsheets/

Read: 2 saved documents, 1 items listed as read in the run's answers, a test read of 1,251,549 bytes. Saved copy: scopes/us-nc/work/access/captive-lng-sheet.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).
What a person must do: Opened only through the work Google profile (captive_lng.py); no script signs in as a person. If it fails, a person shares the workbook rows for North Carolina.

### North Carolina Secretary of State business entity search (owner names behind project LLCs)

Address: https://www.sosnc.gov/online_services/search/by_title/_Business_Registration

Read: 2 saved documents, 1 items listed as read in the run's answers, a test read of 35,943 bytes. Saved copy: scopes/us-nc/work/access/business-registry.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_clearance); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).
What a person must do: The search sits behind a Cloudflare Turnstile check that no script passes. A person searches the project LLC names listed in the batch's leads and copies the registered agent and parent.

### North Carolina news for gas plant, data center and generator announcements (WRAL, News and Observer, Charlotte Observer, Charlotte Business Journal, Utility Dive, Canary Media, Inside Climate News, NC Newsline)

Address: https://ncnewsline.com/?s=data+center+gas

Read: 2 saved documents, 2 items listed as read in the run's answers, a test read of 209,503 bytes. Saved copy: scopes/us-nc/work/access/state-news.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### Duke Energy North Carolina grid and generation projects page (Roxboro, Marshall, Buck, Sherwood Smith, Person and Davie county plants)

Address: https://www.duke-energy.com/our-company/grid-infrastructure/north-carolina

Read: 2 saved documents, 1 items listed as read in the run's answers, a test read of 999,736 bytes. Saved copy: scopes/us-nc/work/access/duke-nc-projects.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### NCUC annual long-range report on electric supply (every utility's capacity and planned units)

Address: https://www.ncuc.gov/reports/longrange25.pdf

Read: 2 saved documents, 1 items listed as read in the run's answers, a test read of 553,188 bytes. Saved copy: scopes/us-nc/work/access/ncuc-longrange.pdf.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

## Opened only in part

### cited page on google.com

Address: https://www.google.com/search?q=NCEMC+integrated+resource+plan

Read: nothing counted.
Routes tried: a search for the document partly worked on 2026-12-10 (web search found no NCEMC, ElectriCities, Fayetteville PWC or Greenville Utilities resource plan; their CEPS compliance plans are in NCUC dockets E-100 Sub 210 and 217).

## Could not open

### cited page on catawbacountync.gov

Address: https://www.catawbacountync.gov/county-government/board-of-commissioners/

Read: nothing counted.
Routes tried: the fetch ladder worked on 2026-12-10 (The page opened on retry with status 200 and the title Catawba County, North Carolina); a full Chrome page load worked on 2026-12-10 (Chrome load answered 200); another form of the address failed on 2026-12-10 (no agenda link; CivicClerk tenant guess catawbacountync 404; civicweb host does not resolve; Legistar not found); the site's own data call does not apply on 2026-12-10 (The live page opens, so no data call was needed. The agendas and minutes page at the same site also answers 200); a Wayback copy worked on 2026-12-10 (A saved copy exists at http://web.archive.org/web/20260516113859/https://www.catawbacountync.gov/county-government/board-of-commissioners/); archive.today does not apply on 2026-12-10 (The live page and a Wayback copy both open, so archive.today was not needed); another copy of the document does not apply on 2026-12-10 (The live page opens, so no other copy was needed).
Archives: a Wayback copy ok (A saved copy exists at http://web.archive.org/web/20260516113859/https://www.catawbacountync.gov/county-government/board-of-commissioners/.); archive.today na (The live page and a Wayback copy both open, so archive.today was not needed.).
Other copies looked for: The live page opens, so no other copy was needed..
Every route that applies has been tried.

### cited page on clevelandcounty.com

Address: https://www.clevelandcounty.com/government/board_of_county_commissioners/agendas___minutes.php

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (the fetch ladder ended with status 404); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 744 characters); another form of the address failed on 2026-12-10 (404); the site's own data call partly worked on 2026-12-10 (The county runs its own document center. Guesses at an AgendaCenter address, and at CivicPlus, Legistar, BoardDocs and Granicus, found nothing, but the county's document center PDFs open); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document worked on 2026-12-10 (The county's own Document Center holds the commissioners meeting PDFs by year. The May 20, 2025 regular meeting PDF opened at https://www.clevelandcounty.com/main/Document%20Center/Agendas%20and%20Minutes/BOARD%20OF%20COUNTY%20COMMISSIONERS/2025/050202025%20Regular%20Meeting.pdf and shows the board's minutes).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: The county's own Document Center holds the commissioners meeting PDFs by year. The May 20, 2025 regular meeting PDF opened at https://www.clevelandcounty.com/main/Document%20Center/Agendas%20and%20Minutes/BOARD%20OF%20COUNTY%20COMMISSIONERS/2025/050202025%20Regular%20Meeting.pdf and shows the board's minutes..
Every route that applies has been tried.

### cited page on futuregrid.io

Address: https://futuregrid.io/genprojects/gastonia-energy-center/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 502); a full Chrome page load worked on 2026-12-10 (Chrome load answered 200); another form of the address failed on 2026-12-10 (no variant opened: https://futuregrid.io/genprojects/gastonia-energy-center: 502; https://www.futuregrid.io/genprojects/gastonia-energy-center: 502; https://www.futuregrid.io/genprojects/gastonia-energy-center/: 502; http://futuregrid.io/genprojects/gastonia-energy-center: 502; http://futuregrid.io/genprojects/gastonia-energy-center/: 502; http://www.futuregrid.io/genprojects/gastonia-energy-center: 502; http://www.futuregrid.io/genprojects/gastonia-energy-center/: 502); the site's own data call partly worked on 2026-12-10 (The site's WordPress search address lists the Gastonia Energy Center record, but its record address answered 404 and the page address answered 502 to scripts. Only the Chrome load opened it); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document failed on 2026-12-10 (Searches for the Gastonia Energy Center found only tracker pages and electricity directories, no news story, commission filing or utility page with the same facts); a search for the document failed (agent gave up: blocked: 502 Bad Gateway on plain and render routes; no Wayback copy. Logged in the access ledger).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: Searches for the Gastonia Energy Center found only tracker pages and electricity directories, no news story, commission filing or utility page with the same facts..
Every route that applies has been tried.

### cited page on newsobserver.com

Address: https://www.newsobserver.com/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (status 000 on the ladder, no body); a full Chrome page load worked on 2026-12-10 (Chrome load answered 200); another form of the address failed on 2026-12-10 (no variant opened: https://newsobserver.com: 301; https://newsobserver.com/: 301; https://www.newsobserver.com: 000; http://newsobserver.com: 301; http://newsobserver.com/: 301; http://www.newsobserver.com: 000; http://www.newsobserver.com/: 000); the site's own data call does not apply on 2026-12-10 (This is a newspaper homepage, not a document. It has no single record to fetch by data call); a Wayback copy worked on 2026-12-10 (saved copy https://web.archive.org/web/20261207120358/https://www.newsobserver.com/); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document does not apply on 2026-12-10 (This is a newspaper homepage, not a document, so there is no other copy to look for).
Archives: a Wayback copy ok (saved copy https://web.archive.org/web/20261207120358/https://www.newsobserver.com/); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: This is a newspaper homepage, not a document, so there is no other copy to look for..
Every route that applies has been tried.

### cited page on newsobserver.com

Address: https://www.newsobserver.com/news/business/article313027720.html

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000); a full Chrome page load worked on 2026-12-10 (Chrome load answered 200); another form of the address failed on 2026-12-10 (no variant opened: https://newsobserver.com/news/business/article313027720.html: 301; https://newsobserver.com/news/business/article313027720.html/: 301; https://www.newsobserver.com/news/business/article313027720.html/: 000; http://newsobserver.com/news/business/article313027720.html: 301; http://newsobserver.com/news/business/article313027720.html/: 301; http://www.newsobserver.com/news/business/article313027720.html: 000; http://www.newsobserver.com/news/business/article313027720.html/: 000); the site's own data call does not apply on 2026-12-10 (The saved copy route already opened the article, so a data call was not needed); a Wayback copy worked on 2026-12-10 (6 saved copies); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document worked on 2026-12-10 (A Wayback copy opened at https://web.archive.org/web/20260811150013/https://www.newsobserver.com/news/business/article313027720.html with the headline about the developer behind North Carolina's data center sites and its Tarboro appeal); a search for the document failed (agent gave up: dead: Live page is gone. The saved copy https://web.archive.org/web/20260811150013/https://www.newsobserver.com/news/business/article313027720.html shows the value and passes the verifier).
Archives: a Wayback copy ok (6 saved copies); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: A Wayback copy opened at https://web.archive.org/web/20260811150013/https://www.newsobserver.com/news/business/article313027720.html with the headline about the developer behind North Carolina's data center sites and its Tarboro appeal..
Every route that applies has been tried.

### cited page on reidsvilleenergy.com

Address: https://www.reidsvilleenergy.com/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000); a full Chrome page load failed on 2026-12-10 (Chrome load answered 000 with 185478 characters); another form of the address failed on 2026-12-10 (no variant opened: https://reidsvilleenergy.com: 000; https://reidsvilleenergy.com/: 000; https://www.reidsvilleenergy.com: 000; http://reidsvilleenergy.com: 000; http://reidsvilleenergy.com/: 000; http://www.reidsvilleenergy.com: 000; http://www.reidsvilleenergy.com/: 000); the site's own data call does not apply on 2026-12-10 (The site is a small Squarespace brochure page for the project, with no data feed or document list to call); a Wayback copy worked on 2026-12-10 (1 saved copies); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document worked on 2026-12-10 (A Wayback copy of the home page opened at http://web.archive.org/web/20220426170740/https://www.reidsvilleenergy.com/ titled Reidsville Energy Center. A Power Technology plant profile also opened at https://www.power-technology.com/marketdata/power-plant-profile-reidsville-energy-center-us/); a search for the document failed (agent gave up: dead: The domain no longer exists: the name server answers that www.reidsvilleenergy.com is not found, and fetch.py got no reply on any route. The Wayback Machine has a copy from April 26, 2022 at https://web.archive.org/web/20220426170740/https://www.reidsvilleenergy.com/, a one-page project site with no dates newer than the earlier permit).
Archives: a Wayback copy ok (1 saved copies); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: A Wayback copy of the home page opened at http://web.archive.org/web/20220426170740/https://www.reidsvilleenergy.com/ titled Reidsville Energy Center. A Power Technology plant profile also opened at https://www.power-technology.com/marketdata/power-plant-profile-reidsville-energy-center-us/..
Every route that applies has been tried.

### cited page on reuters.com

Address: https://www.reuters.com/article/marketsNews/idUSN0222027920091002

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 333579 characters); another form of the address failed on 2026-12-10 (no variant opened: https://reuters.com/article/marketsNews/idUSN0222027920091002: 404; https://reuters.com/article/marketsNews/idUSN0222027920091002/: 401; https://www.reuters.com/article/marketsNews/idUSN0222027920091002/: 404; http://reuters.com/article/marketsNews/idUSN0222027920091002: 401; http://reuters.com/article/marketsNews/idUSN0222027920091002/: 401; http://www.reuters.com/article/marketsNews/idUSN0222027920091002: 404; http://www.reuters.com/article/marketsNews/idUSN0222027920091002/: 404); the site's own data call does not apply on 2026-12-10 (This is a 2009 wire story that Reuters retired, and it has no data feed. The old address answers 404); a Wayback copy worked on 2026-12-10 (1 saved copies); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document worked on 2026-12-10 (A Wayback copy opened at http://web.archive.org/web/20220709064802/https://www.reuters.com/article/marketsNews/idUSN0222027920091002 titled Progress plan to replace NC coal unit approved. It says a 950 MW gas plant in Wayne County would replace a 406 MW coal plant); a search for the document failed (agent gave up: dead: The live Reuters address is gone. fetch.py and the Wayback lookup were run; the saved copy of July 9, 2022 opens and is listed below).
Archives: a Wayback copy ok (1 saved copies); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: A Wayback copy opened at http://web.archive.org/web/20220709064802/https://www.reuters.com/article/marketsNews/idUSN0222027920091002 titled Progress plan to replace NC coal unit approved. It says a 950 MW gas plant in Wayne County would replace a 406 MW coal plant..
Every route that applies has been tried.

### cited page on rowancountync.gov

Address: https://www.rowancountync.gov/AgendaCenter/Search/?term=

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (the fetch ladder ended with status 500); a full Chrome page load failed on 2026-12-10 (Chrome load answered 500 with 92921 characters); another form of the address failed on 2026-12-10 (no variant opened: https://rowancountync.gov/AgendaCenter/Search?term=: 500; https://rowancountync.gov/AgendaCenter/Search/?term=: 500; https://www.rowancountync.gov/AgendaCenter/Search?term=: 500; http://rowancountync.gov/AgendaCenter/Search?term=: 500; http://rowancountync.gov/AgendaCenter/Search/?term=: 500; http://www.rowancountync.gov/AgendaCenter/Search?term=: 500; http://www.rowancountync.gov/AgendaCenter/Search/?term=: 500); the site's own data call failed on 2026-12-10 (CivicPlus AgendaCenter search returned no ViewFile links on Rowan, Gaston or Caldwell: those counties use other systems (Rowan, Caldwell: CivicClerk)); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document worked on 2026-12-10 (The county's AgendaCenter home page opened at https://www.rowancountync.gov/AgendaCenter, and the search address with term blank and CIDs=all opened with status 200).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: The county's AgendaCenter home page opened at https://www.rowancountync.gov/AgendaCenter, and the search address with term blank and CIDs=all opened with status 200..
Every route that applies has been tried.
