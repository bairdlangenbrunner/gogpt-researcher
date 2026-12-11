# Access ledger: us-co

Written 2026-12-10 14:15:19. 17 sources are on the scope's list. 17 opened, 3 opened only in part, 7 could not be opened (7 of those still lack a route). 3 other cited pages load.

## Opened

### CDPHE Air Pollution Control Division permit records (CDPHERM Public Access, Hyland OnBase, query 298 CDPHERM Air Stationary Source Permitting)

Address: https://oitco.hylandcloud.com/CDPHERMPublicAccess/api/CustomQuery/KeywordSearch

Read: 147 saved documents, 6 items listed as read in the run's answers, a test read of 4,947 bytes. Saved copy: scopes/us-co/work/access/cdphe-hyland-air.txt.
Worked through: a harvester script (147 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route direct_post); the site's own data call worked on 2026-12-10 (The query list names query 298 for air stationary source permitting and the other air queries); the site's own data call worked on 2026-12-10 (A document row ID returns the permit PDF (512 KB, valid PDF header)); the site's own data call worked on 2026-12-10 (route direct_post); a harvester script worked on 2026-12-10 (147 documents saved; access_check: access proof sample); another copy of the document partly worked on 2026-12-10 (The citable pop-up address returns an HTML wrapper around the PDF rather than the PDF); a search for the document failed on 2026-12-10 (Catalog searches for air permits returned other states' datasets and no Colorado permit dataset).

### CDPHE Air Pollution Control Division air permit public notices (Google Drive folders per notice)

Address: https://cdphe.colorado.gov/apcd/air-permit-public-notices

Read: 3 saved documents, 2 items listed as read in the run's answers, a test read of 141,882 bytes. Saved copy: scopes/us-co/work/access/cdphe-notices.txt.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); another form of the address failed on 2026-12-10 (A guessed address returned 404); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample); another copy of the document worked on 2026-12-10 (The embedded folder view lists the draft permit, technical review, notice and application file names).

### CDPHE Title V operating permits (index by company, with each permit and its technical review document)

Address: https://cdphe.colorado.gov/apcd/title-v-operating-permits

Read: 3 saved documents, 1 items listed as read in the run's answers, a test read of 266,136 bytes. Saved copy: scopes/us-co/work/access/cdphe-title-v.txt.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (The records page links the interactive records map, the public access viewer and yearly permitting document lists); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

### CDPHE in-progress permits dashboard (Tableau)

Address: https://cohealthviz.dphe.state.co.us/t/APCDPublic/views/Inprogresspermits/Inprogresspermits

Read: 3 saved documents, 1 items listed as read in the run's answers, a test read of 1,275 bytes. Saved copy: scopes/us-co/work/access/cdphe-inprogress-tableau.txt.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (The data access page names the Tableau dashboards); the fetch ladder worked on 2026-12-10 (OK); the fetch ladder worked on 2026-12-10 (route curl); a full Chrome page load partly worked on 2026-12-10 (The dashboard draws as an image that shows 1,523 in-progress construction permits, but only the first rows of the table are visible); the site's own data call partly worked on 2026-12-10 (The csv address returns only the accessibility sheet, and the underlying data export of the table sheet returned 404 from the view server); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).
What a person must do: The in-progress permits view only draws in a browser. A person opens the address, filters to Electric Power Generation and to data centers, and exports the table as a CSV through the download button. No script signs in.

### Colorado Public Utilities Commission E-Filings: proceeding page (every filing, decision and document of one docket)

Address: https://www.dora.state.co.us/pls/efi/EFI.Show_Docket?p_session_id=&p_docket_id=24A-0442E

Read: 437 saved documents, 3 items listed as read in the run's answers, a test read of 1,869,756 bytes. Saved copy: scopes/us-co/work/access/puc-efilings-docket.txt.
Worked through: a harvester script (437 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the site's own data call failed on 2026-12-10 (The document search endpoint timed out once and the harvester reads proceeding pages instead); a harvester script partly worked on 2026-12-10 (The 2021 plan page is 3.4 MB and takes about 68 seconds, so fetch.py gives up at its default wait but a five minute request loads it); a harvester script worked on 2026-12-10 (437 documents saved; access_check: access proof sample).

### Colorado PUC E-Filings: proceeding list by date window

Address: https://www.dora.state.co.us/pls/efi/EFI_SEARCH_UI.getProceedingResults?p_session_id=&p_proceeding=&p_title=&p_industry=&p_docket_status=&p_after=12/01/2026&p_before=12/10/2026&p_cache=ac1&p_sort=START_DATE&p_direction=DESC

Read: 3 saved documents, 1 items listed as read in the run's answers, a test read of 3,903 bytes. Saved copy: scopes/us-co/work/access/puc-efilings-list.txt.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the site's own data call failed on 2026-12-10 (A request with a missing parameter returned an Oracle argument error, and a title-only search returned no rows); a harvester script partly worked on 2026-12-10 (The date list returned 507 electric proceedings from 2021 on but missed docket 21A-0141E, so application numbers are asked one at a time); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

### Colorado PUC E-Filings: a filed document (an application or testimony PDF)

Address: https://www.dora.state.co.us/pls/efi/efi.show_document?p_dms_document_id=1079242&p_session_id=

Read: 3 saved documents, 1 items listed as read in the run's answers, a test read of 87,916 bytes. Saved copy: scopes/us-co/work/access/puc-efilings-document.pdf.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

### EPA ECHO air facility list for Colorado electric services (SIC 4911)

Address: https://echodata.epa.gov/echo/echo_rest_services.get_facilities?output=JSON&p_st=CO&p_sic=4911

Read: 3 saved documents, 2 items listed as read in the run's answers, a test read of 348 bytes. Saved copy: scopes/us-co/work/access/epa-echo.txt.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the site's own data call worked on 2026-12-10 (ECHO lists 268 Colorado electric services facilities); the site's own data call worked on 2026-12-10 (The air service and its query ID paging return facility rows); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

### City and county planning records (agendas, packets, minutes, special use permits, use by special review, rezonings, development agreements, tax abatements)

Address: https://adcogov.legistar.com/Calendar.aspx

Read: 3 saved documents, 13 items listed as read in the run's answers, a test read of 160,888 bytes. Saved copy: scopes/us-co/work/access/local-planning-records.txt.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (A plain request returned 403 Access Denied); the fetch ladder failed on 2026-12-10 (A plain request returned 403 with a browser check); the fetch ladder failed on 2026-12-10 (A plain request returned 403); the fetch ladder failed on 2026-12-10 (A plain request returned 403 and redirected to fortcollins.gov); the fetch ladder failed on 2026-12-10 (The host did not connect from this network); the fetch ladder worked on 2026-12-10 (The county or city home page answers; no listable agenda archive was found by script, so its pages are read as index pages or by name search); the fetch ladder worked on 2026-12-10 (fetch.py's browser-fingerprint route returns the Weld commissioners meetings page that a plain request gets Access Denied for); the fetch ladder worked on 2026-12-10 (fetch.py's browser-fingerprint route returns the Larimer commissioners page that a plain request gets a browser check for); the fetch ladder worked on 2026-12-10 (The browser-fingerprint route returns the Fort Collins agendas page that fcgov.com blocked for a plain request); the fetch ladder worked on 2026-12-10 (The browser-fingerprint route returns the Commerce City council meetings page); the fetch ladder worked on 2026-12-10 (The El Paso County agenda suite address is linked from the commissioners page); the fetch ladder worked on 2026-12-10 (Boulder County meetings are on an eSCRIBE site linked from its home page); the fetch ladder failed on 2026-12-10 (No connection on a plain request or the browser-fingerprint route); the fetch ladder worked on 2026-12-10 (route curl); the site's own data call worked on 2026-12-10 (The Legistar web API answers for adcogov and lists meetings with agenda files); the site's own data call worked on 2026-12-10 (The Legistar web API answers for arapahoe and lists meetings with agenda files); the site's own data call worked on 2026-12-10 (The Legistar web API answers for denver and lists meetings with agenda files); the site's own data call worked on 2026-12-10 (The Legistar web API answers for pueblocounty and lists meetings with agenda files); the site's own data call worked on 2026-12-10 (The Legistar web API answers for coloradosprings and lists meetings with agenda files); the site's own data call worked on 2026-12-10 (The Legistar web API answers for douglascounty and lists meetings with agenda files); the site's own data call worked on 2026-12-10 (The Legistar web API answers for mesa and lists meetings with agenda files); the site's own data call failed on 2026-12-10 (The Legistar web API has no client named weld); the site's own data call failed on 2026-12-10 (The Legistar web API has no client named larimer); the site's own data call failed on 2026-12-10 (The Legistar web API has no client named elpasoco); the site's own data call failed on 2026-12-10 (The Legistar web API has no client named jeffco); the site's own data call failed on 2026-12-10 (The Legistar web API has no client named bouldercounty); the site's own data call failed on 2026-12-10 (The Legistar web API has no client named aurora); the site's own data call failed on 2026-12-10 (The Legistar web API has no client named fortcollins); the site's own data call worked on 2026-12-10 (The PrimeGov portal lists Longmont meetings with compiled document links); the site's own data call worked on 2026-12-10 (The CivicPlus Agenda Center lists council, planning commission and board of adjustment agendas by year); the site's own data call worked on 2026-12-10 (The City of Pueblo Agenda Center lists city council agendas by year); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).
What a person must do: Fort Lupton, Keenesburg, Platteville, Brush, Limon, Wellington, Estes Park, Loveland and the small town boards post nothing a script could list on 2026-12-10 (no connection on any route, or no archive). They are named under not_scripted in local_records.json. A person asks each clerk for the agendas and packets that name the plant. Weld and Larimer counties answer only the browser-fingerprint route of fetch.py, which the harvester uses. No script signs in.

### LBNL Queued Up interconnection data for the Colorado entities (PSCo, TSGT, PRPA, BHCT, CSU, WAPA-RM, SPP)

Address: https://emp.lbl.gov/queues

Read: 3 saved documents, 2 items listed as read in the run's answers, a test read of 50,765 bytes. Saved copy: scopes/us-co/work/access/queues-lbnl.txt.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

### SPP generator interconnection active queue (Colorado rows)

Address: https://opsportal.spp.org/Studies/GIActive

Read: 2 saved documents, 1 items listed as read in the run's answers, a test read of 772,992 bytes. Saved copy: scopes/us-co/work/access/queues-spp.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### Xcel Energy (PSCo), Tri-State, Platte River, Black Hills Colorado and Colorado Springs Utilities own interconnection queues (OATI OASIS)

Address: https://oasis.oati.com/PSCO/

Read: 5 items listed as read in the run's answers.
Worked through: another copy of the document (Tri-State and Colorado Springs Utilities requests that moved to the Southwest Power Pool are in its open queue file, read in full.).
Routes tried: the fetch ladder failed on 2026-12-10 (status 000); another form of the address partly worked on 2026-12-10 (The www host answers with a frame that loads the webSmartOASIS home page, but the queue postings are drawn by script after sign-in and no file list is returned to a plain request); another form of the address failed on 2026-12-10 (The Tri-State OASIS host gave no connection on a plain request or browser fingerprint); the site's own data call failed on 2026-12-10 (Guessed posting folder addresses for Public Service Company of Colorado, Tri-State, Platte River and Black Hills all returned 404); a Wayback copy failed on 2026-12-10 (No saved copy of the Public Service Company of Colorado OASIS queue page was found); a Wayback copy partly worked on 2026-12-10 (Correction to the earlier wayback line: snapshots from April 2025 and November 2025 exist, but they hold only the empty frame page, not any queue posting); a Wayback copy partly worked on 2026-12-10 (Correction to the earlier archive line: the Tri-State snapshot of November 30, 2025 also holds only the frame page with no queue posting); a Wayback copy failed on 2026-12-10 (No saved copy of a queue table was found); archive.today failed on 2026-12-10 (No saved copy of the Tri-State, Platte River or Black Hills OASIS pages was found); another copy of the document worked on 2026-12-10 (A queue tracker lists every Public Service Company of Colorado request through GI-2026-38 filed in April 2026, which fills the gap after the Berkeley Lab file ends); another copy of the document worked on 2026-12-10 (Tri-State and Colorado Springs Utilities requests that moved to the Southwest Power Pool are in its open queue file, read in full).
What a person must do: oasis.oati.com gave no reply on 2026-12-10 on any route from this network (plain request, browser fingerprint, host variants, Wayback has no copy of the queue tables). A person opens oasis.oati.com/PSCO in a browser, chooses the generator interconnection queue under the Interconnection menu (public, no sign-in) and exports the table; the same for TSGT (Tri-State), PRPA and BHCT; Colorado Springs Utilities posts its requests on csu.org. No script signs in.

### Colorado utility resource plans (Xcel, Black Hills, Tri-State, Platte River, Colorado Springs Utilities, Holy Cross, United Power and the municipals)

Address: https://www.dora.state.co.us/pls/efi/EFI.Show_Docket?p_session_id=&p_docket_id=21A-0141E

Read: 20 items listed as read in the run's answers, a test read of 1,869,756 bytes. Saved copy: scopes/us-co/work/access/irp-plans.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder partly worked on 2026-12-10 (United Power's home and Innovating Energy pages load and name the 162 MW Mountain Peak gas plant, but the site has no resource plan page and its about-us address answers 404); the fetch ladder failed on 2026-12-10 (status 000); the fetch ladder worked on 2026-12-10 (Xcel's filings page answers; its electric resource plan page address returned 404); the fetch ladder worked on 2026-12-10 (route curl); another form of the address failed on 2026-12-10 (A guessed Colorado Springs Utilities plan page returned 404 and the site search shows no resource plan); another form of the address failed on 2026-12-10 (A guessed United Power plan page returned 404); another form of the address failed on 2026-12-10 (A guessed Black Hills regulatory page returned 404; the plan is read from the commission docket); a search for the document partly worked on 2026-12-10 (Web searches for a United Power resource plan or clean energy plan found news about its Tri-State exit and Guzman Energy supply but no plan document).

### Platte River Power Authority 2024 Integrated Resource Plan (PDF)

Address: https://prpa.org/wp-content/uploads/2023/04/2024-Integrated-Resource-Plan.pdf

Read: 3 saved documents, 4 items listed as read in the run's answers, a test read of 7,006,676 bytes. Saved copy: scopes/us-co/work/access/prpa-2024-irp.pdf.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); another form of the address failed on 2026-12-10 (That host is not Platte River Power Authority and did not connect; the real site is prpa.org); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

### Holy Cross Energy power supply roadmap (PDF)

Address: https://www.holycross.com/wp-content/uploads/2024/05/HCE_PowerSupplyRoadmap2023_upload.pdf

Read: 3 saved documents, 1 items listed as read in the run's answers, a test read of 11,232,921 bytes. Saved copy: scopes/us-co/work/access/holycross-power-supply-roadmap.pdf.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

### Tri-State Generation and Transmission resource planning page

Address: https://tristate.coop/resource-planning/

Read: 3 saved documents, 7 items listed as read in the run's answers, a test read of 97,800 bytes. Saved copy: scopes/us-co/work/access/tristate-resource-planning.txt.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); another form of the address failed on 2026-12-10 (A guessed OASIS page returned 404); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

### Colorado Springs Utilities power plant pages (Front Range, Nixon)

Address: https://www.csu.org/facilities/front-range-power-plant

Read: 3 saved documents, 1 items listed as read in the run's answers, a test read of 595,238 bytes. Saved copy: scopes/us-co/work/access/csu-front-range.txt.
Worked through: a harvester script (3 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

## Opened only in part

### cited page on adamscountyco.gov

Address: https://adamscountyco.gov/about-adams-county/public-meetings/

Read: nothing counted.
Routes tried: a search for the document partly worked on 2026-12-10 (These bodies were searched by name in news and notices but their agenda files were not read in full).

### cited page on webapi.legistar.com

Address: https://webapi.legistar.com/v1/adcogov/events

Read: nothing counted.
Routes tried: the site's own data call partly worked on 2026-12-10 (The Legistar interface answers but its newest meeting is September 2022, so 2026 agendas are not there).

### cited page on webapi.legistar.com

Address: https://webapi.legistar.com/v1/pueblocounty/events

Read: nothing counted.
Routes tried: the site's own data call partly worked on 2026-12-10 (Sorting by newest date still ends in October 2021. The Pueblo City Commission on Energy agenda of December 9, 2026 was read through the city's CivicClerk site instead).

## Could not open

### cited page on alamosanews.com

Address: https://alamosanews.com/article/xcel-to-replace-aging-alamosa-plant

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 51876 characters); another form of the address failed on 2026-12-10 (no variant opened: https://alamosanews.com/article/xcel-to-replace-aging-alamosa-plant/: 404; https://www.alamosanews.com/article/xcel-to-replace-aging-alamosa-plant: 404; https://www.alamosanews.com/article/xcel-to-replace-aging-alamosa-plant/: 404; http://alamosanews.com/article/xcel-to-replace-aging-alamosa-plant: 404; http://alamosanews.com/article/xcel-to-replace-aging-alamosa-plant/: 404; http://www.alamosanews.com/article/xcel-to-replace-aging-alamosa-plant: 404; http://www.alamosanews.com/article/xcel-to-replace-aging-alamosa-plant/: 404); a Wayback copy worked on 2026-12-10 (1 saved copies); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); a search for the document failed (agent gave up: dead: Returned 404 through fetch.py on December 10, 2026. The Wayback Machine has a saved copy of December 20, 2023, read and listed below).
Archives: a Wayback copy ok (1 saved copies); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on minutes.weld.gov

Address: https://minutes.weld.gov/WebLink/ElectronicFile.aspx?docid=162271&dbid=0&repo=CTBIMAGES

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (the fetch ladder ended with status 200); a full Chrome page load failed on 2026-12-10 (Chrome load answered 200 with 39 characters); another form of the address failed on 2026-12-10 (The electronic file and page image addresses return an error page, not the PDF, even with a session cookie); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on moffatcounty.colorado.gov

Address: https://moffatcounty.colorado.gov/sites/moffatcounty/files/Tri-State23ERPDefSttlmnt%20Agreement.pdf

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 204256 characters); another form of the address failed on 2026-12-10 (no variant opened: https://moffatcounty.colorado.gov/sites/moffatcounty/files/Tri-State23ERPDefSttlmnt%20Agreement.pdf/: 404; https://www.moffatcounty.colorado.gov/sites/moffatcounty/files/Tri-State23ERPDefSttlmnt%20Agreement.pdf: 000; https://www.moffatcounty.colorado.gov/sites/moffatcounty/files/Tri-State23ERPDefSttlmnt%20Agreement.pdf/: 000; http://moffatcounty.colorado.gov/sites/moffatcounty/files/Tri-State23ERPDefSttlmnt%20Agreement.pdf: 404; http://moffatcounty.colorado.gov/sites/moffatcounty/files/Tri-State23ERPDefSttlmnt%20Agreement.pdf/: 404; http://www.moffatcounty.colorado.gov/sites/moffatcounty/files/Tri-State23ERPDefSttlmnt%20Agreement.pdf: 000; http://www.moffatcounty.colorado.gov/sites/moffatcounty/files/Tri-State23ERPDefSttlmnt%20Agreement.pdf/: 000); a Wayback copy worked on 2026-12-10 (5 saved copies); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); a search for the document failed (agent gave up: dead: HTTP 404 live through fetch.py and the verifier. The Wayback snapshot of March 15, 2025 loads and is listed below as read).
Archives: a Wayback copy ok (5 saved copies); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on oilandgaswatch.org

Address: https://oilandgaswatch.org/facility/rec_d4f1u5oq7easr8ra1fk0

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (soft-error page (title: '404 Not Found | EIP Oil &amp; Gas Watch')); another form of the address worked on 2026-12-10 (https://oilandgaswatch.org/facility/rec_d4f1u5oq7easr8ra1fk0/ answered 200); a Wayback copy failed on 2026-12-10 (no saved copy); a search for the document failed (agent gave up: dead: Opened with fetch.py and with its real Chrome load on December 10, 2026. The site answers Page not found for this project. The status rests on Tri-State's notice and Big Pivots).
Archives: a Wayback copy fail (no saved copy).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, the site's own data call, archive.today, another copy of the document.

### cited page on spp.org

Address: https://www.spp.org/documents/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (status 404); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 62175 characters); another form of the address failed on 2026-12-10 (no variant opened: https://spp.org/documents: 404; https://spp.org/documents/: 404; https://www.spp.org/documents: 404; http://spp.org/documents: 404; http://spp.org/documents/: 404; http://www.spp.org/documents: 404; http://www.spp.org/documents/: 404); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on webapi.legistar.com

Address: https://webapi.legistar.com/v1/adamscounty/events

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (the fetch ladder ended with status 403); a full Chrome page load failed on 2026-12-10 (Chrome load answered 403 with 316 characters); another form of the address failed on 2026-12-10 (A second Legistar client name for Adams County answered Access Denied; the working client adcogov stops in September 2022); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on webapi.legistar.com

Address: https://webapi.legistar.com/v1/elpasoco/events

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (the fetch ladder ended with status 403); a full Chrome page load failed on 2026-12-10 (Chrome load answered 403 with 315 characters); another form of the address failed on 2026-12-10 (no variant opened: https://webapi.legistar.com/v1/elpasoco/events/: 403; https://www.webapi.legistar.com/v1/elpasoco/events: 000; https://www.webapi.legistar.com/v1/elpasoco/events/: 000; http://webapi.legistar.com/v1/elpasoco/events: 403; http://webapi.legistar.com/v1/elpasoco/events/: 403; http://www.webapi.legistar.com/v1/elpasoco/events: 301; http://www.webapi.legistar.com/v1/elpasoco/events/: 301); the site's own data call failed on 2026-12-10 (The Legistar web interface refused the client names elpasoco and auroragov with Access Denied, so their agendas were searched by name in news and county notices instead); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: another copy of the document.
