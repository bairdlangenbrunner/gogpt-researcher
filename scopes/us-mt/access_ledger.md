# Access ledger: us-mt

Written 2026-12-10 13:27:01. 22 sources are on the scope's list. 19 opened, 5 opened only in part, 5 could not be opened (5 of those still lack a route). 0 other cited pages load.

## Opened

### Montana DEQ Air Quality Bureau permit files (Permitting and Operator Assistance page, ARMpermits folder)

Address: https://deq.mt.gov/air/assistance

Read: 2 saved documents, a test read of 301,794 bytes. Saved copy: scopes/us-mt/work/access/deq-air-permits.txt.
Worked through: the fetch ladder (curl 200; the page links 502 permit files in the ARMpermits folder (334 permits, 76 operating permits, 76 technical reviews, 16 assessments).).
Routes tried: the fetch ladder worked on 2026-12-10 (curl 200; the page links 502 permit files in the ARMpermits folder (334 permits, 76 operating permits, 76 technical reviews, 16 assessments)); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### DEQ air permit document folder (deq.mt.gov/files/Air/AirQuality/Documents/ARMpermits)

Address: https://deq.mt.gov/files/Air/AirQuality/Documents/ARMpermits/5261-00.pdf

Read: 172 saved documents, a test read of 1,402,424 bytes. Saved copy: scopes/us-mt/work/access/deq-permit-docs.pdf.
Worked through: the fetch ladder (curl 200, a PDF; the Laurel Generating Station permit cover letter reads.).
Routes tried: the fetch ladder worked on 2026-12-10 (curl 200, a PDF; the Laurel Generating Station permit cover letter reads); the site's own data call failed on 2026-12-10 (a draft address guessed from the naming pattern answered 404; drafts are only found from a notice page link); a harvester script worked on 2026-12-10 (172 documents saved; harvest_permits: text of the permit document).

### DEQ environmental assessments under the Montana Environmental Policy Act (MEPA)

Address: https://deq.mt.gov/public/mepa

Read: 2 saved documents, a test read of 28,356 bytes. Saved copy: scopes/us-mt/work/access/deq-mepa-ea.txt.
Worked through: the fetch ladder (curl 200; MEPA article list is script built from the same feed.).
Routes tried: the fetch ladder worked on 2026-12-10 (curl 200; MEPA article list is script built from the same feed); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### DEQ data center regulation guide

Address: https://deq.mt.gov/files/Energy/Data%20Centers/Montana_DEQ_Data_Center_Regulation.pdf

Read: 2 saved documents, a test read of 117,945 bytes. Saved copy: scopes/us-mt/work/access/deq-data-center-faq.pdf.
Worked through: the fetch ladder (curl 200, 118 KB PDF.).
Routes tried: the fetch ladder worked on 2026-12-10 (curl 200, 118 KB PDF); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### DEQ Major Facility Siting Act (MFSA) applications and certificates

Address: https://deq.mt.gov/energy/Programs/renewable

Read: 2 saved documents, a test read of 96,576 bytes. Saved copy: scopes/us-mt/work/access/deq-mfsa.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); another form of the address failed on 2026-12-10 (404; the energy pages list no MFSA applications); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).
What a person must do: DEQ has no list page for MFSA applications that a script found: deq.mt.gov/energy/Programs/MFSA answers 404 and the energy pages carry only decommissioning and impact fee notes. A person asks DEQ Energy (DEQEnergy@mt.gov) for the list of MFSA applications and certificates since 2023, or opens the MEPA page for a facility named in a lead.

### Montana Public Service Commission REDDI docket system (guest view)

Address: https://reddi.mt.gov/prweb/PRAuth2/PSCWebUnAuth

Read: 9 saved documents, a test read of 373,378 bytes. Saved copy: scopes/us-mt/work/access/reddi-dockets.txt.
Worked through: a harvester script (harvest_psc.py read four of the nine featured dockets (2026.04.026, 2026.04.023, 2025.10.078, 2022.09.087) after a retry on the guest page.).
Routes tried: the fetch ladder worked on 2026-12-10 (route disk_cache); the fetch ladder partly worked on 2026-12-10 (curl 200 returns the REDDI login page only); a full Chrome page load worked on 2026-12-10 (full Chrome load opens the guest home (Dockets and Filings menu)); a full Chrome page load worked on 2026-12-10 (guest entry plus the encoded deep link from psc.mt.gov opens docket 2026.04.026 with 18 filings); a harvester script failed on 2026-12-10 (status 200; REDDI docket page (guest, full Chrome load) did not show a docket); a harvester script worked on 2026-12-10 (9 documents saved; access_check: access proof sample); a harvester script failed on 2026-12-10 (the search and a filing's attachments need clicks in the Pega page; not scripted in this stage, listed as a human step); a harvester script worked on 2026-12-10 (harvest_psc.py read four of the nine featured dockets (2026.04.026, 2026.04.023, 2025.10.078, 2022.09.087) after a retry on the guest page).
What a person must do: REDDI is a Pega application: its docket search and a filing's attached documents need clicks inside a browser page, and the encoded deep links work only for the dockets psc.mt.gov features. A person (or a supervised Chrome session) opens REDDI as a guest, searches Dockets and Filings for NorthWestern, Quantica, large load and generating, and saves the filings the research names. The public plan PDFs are read directly from NorthWestern's site.

### Montana PSC home page and news

Address: https://psc.mt.gov

Read: 2 saved documents, a test read of 43,782 bytes. Saved copy: scopes/us-mt/work/access/psc-home.txt.
Worked through: the fetch ladder (curl 200; nine featured docket deep links.).
Routes tried: the fetch ladder worked on 2026-12-10 (curl 200; nine featured docket deep links); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### NorthWestern Energy Montana electric supply planning (2026 integrated resource plan)

Address: https://northwesternenergy.com/docs/default-source/default-document-library/about-us/erp-irp/2026-mt-irp-public.pdf

Read: 2 saved documents, a test read of 7,834,733 bytes. Saved copy: scopes/us-mt/work/access/nwe-irp.pdf.
Worked through: the fetch ladder (curl 200, 7.8 MB PDF.).
Routes tried: the fetch ladder worked on 2026-12-10 (curl 200, 7.8 MB PDF); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample); another copy of the document failed on 2026-12-10 (404 for the workplan draft address a search listed).

### Resource plans of every planning utility serving Montana load (list in scopes/us-mt/irp_plans.json)

Address: https://montana-dakota.com/wp-content/uploads/PDFs/Rates-Tariffs/2024-MT-IRP-Vol-1-nonprint.pdf

Read: 2 saved documents, a test read of 1,789,194 bytes. Saved copy: scopes/us-mt/work/access/irp-plans.pdf.
Worked through: another copy of the document (PacifiCorp's plan update through the Utah commission copy, 14.6 MB PDF.).
Routes tried: the fetch ladder worked on 2026-12-10 (curl 200, 1.8 MB PDF); the fetch ladder worked on 2026-12-10 (curl 200, 5.8 MB PDF); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample); another copy of the document worked on 2026-12-10 (PacifiCorp's plan update through the Utah commission copy, 14.6 MB PDF).

### Berkeley Lab Queued Up interconnection data (NorthWestern, BPA, PacifiCorp, Avista, WAPA rows for Montana)

Address: https://emp.lbl.gov/queues

Read: 2 saved documents, a test read of 50,765 bytes. Saved copy: scopes/us-mt/work/access/queues-lbnl.txt.
Worked through: a harvester script (pull_queues.py --state MT read 511 entries: NWMT 429 Montana rows, BPA 22, PACE 19, AVA 5, WAPA 30, MISO 4, SPP 2.).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (pull_queues.py --state MT read 511 entries: NWMT 429 Montana rows, BPA 22, PACE 19, AVA 5, WAPA 30, MISO 4, SPP 2).

### NorthWestern Energy transmission interconnection queue (OATI OASIS, NWMT)

Address: https://www.oasis.oati.com/NWMT/

Read: 3 saved documents, a test read of 444 bytes. Saved copy: scopes/us-mt/work/access/nwe-oasis-queue.txt.
Worked through: another copy of the document (the Berkeley Lab Queued Up file carries 429 NWMT Montana rows through 2025; used by pull_queues.py until the live list is exported by a person.).
Routes tried: the fetch ladder failed on 2026-12-10 (no response from curl with the certificate checked); a full Chrome page load failed on 2026-12-10 (full Chrome load stops at a certificate privacy error page); another form of the address partly worked on 2026-12-10 (curl with the certificate check off returns a one-line frame to /webSmartOASIS/HomePage?ProviderName=NWMT); the site's own data call failed on 2026-12-10 (300 KB ExtJS shell; queue data loads by script in a session, no queue address found in the page); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample); a Wayback copy failed on 2026-12-10 (CDX lookup returned no usable snapshot; a saved shell would hold no queue rows in any case); another copy of the document worked on 2026-12-10 (the Berkeley Lab Queued Up file carries 429 NWMT Montana rows through 2025; used by pull_queues.py until the live list is exported by a person).
What a person must do: oasis.oati.com/NWMT answers only with an untrusted certificate (curl succeeds with the certificate check off) and returns a one-line frame that loads the OATI webSmartOASIS ExtJS application; the queue lists load by script inside a browser session, and the plain, impersonated and Chrome routes record no queue rows (checked 2026-12-10). A person opens the NWMT OASIS Generation Interconnection Queue in a browser, exports the list, and saves it in scopes/us-mt/work/queues/; or asks NorthWestern Transmission for the active queue.

### Bonneville Power Administration generator interconnection queue and cluster study

Address: https://www.bpa.gov/energy-and-services/transmission/interconnection

Read: 2 saved documents, a test read of 107,966 bytes. Saved copy: scopes/us-mt/work/access/bpa-queue.txt.
Worked through: the fetch ladder (curl 200.).
Routes tried: the fetch ladder worked on 2026-12-10 (curl 200); another form of the address failed on 2026-12-10 (404; BPA's interconnection page is the working address); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### EIA 860M monthly generator inventory (Montana)

Address: https://www.eia.gov/electricity/data/eia860m/

Read: 2 saved documents, a test read of 93,649 bytes. Saved copy: scopes/us-mt/work/access/eia-860m.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### EPA ECHO air facilities in Montana (SIC 4911, 4931, 7374)

Address: https://echodata.epa.gov/echo/air_rest_services.get_facilities?output=JSON&p_st=MT&p_sic=4911&p_act=Y

Read: 2 saved documents, a test read of 247 bytes. Saved copy: scopes/us-mt/work/access/echo.txt.
Worked through: the site's own data call (five Montana SIC 4911 facilities (Colstrip, Lewis and Clark Station, Yellowstone Power Plant, Rocky Mountain Power).).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the site's own data call worked on 2026-12-10 (five Montana SIC 4911 facilities (Colstrip, Lewis and Clark Station, Yellowstone Power Plant, Rocky Mountain Power)); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### Yellowstone County commissioners agendas and packets (and Billings and Laurel)

Address: https://www.yellowstonecountymt.gov/Commissioners/BOCC_Agenda.asp

Read: 6 saved documents, a test read of 35,130 bytes. Saved copy: scopes/us-mt/work/access/local-records-yellowstone.txt.
Worked through: the fetch ladder (curl 200; links BOCCDocs PDFs (agenda and packet) per meeting.).
Routes tried: the fetch ladder worked on 2026-12-10 (curl 200; links BOCCDocs PDFs (agenda and packet) per meeting); another form of the address failed on 2026-12-10 (404; the working pages are the BOCC_Agenda.asp family); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).
What a person must do: Billings (billingsmt.gov AgendaCenter holds no files; its Legistar answers an error), Big Horn, Helena and the Lewis and Clark agendas (calendar entries only), Richland (no connection), Golden Valley and Musselshell counties and Great Falls are listed in batches/us-mt/harvest/local_records.md with the clerk to ask; a person asks each clerk for agendas and packets since 2025 naming Quantica, Big Sky Campus, a data center, NYDIG, Crusoe or NorthWestern generation.

### CivicClerk portals: City of Laurel and Missoula County

Address: https://laurelmt.api.civicclerk.com/v1/Events

Read: 6 saved documents, a test read of 58,265 bytes. Saved copy: scopes/us-mt/work/access/local-records-civicclerk.txt.
Worked through: the site's own data call (Missoula County uses CivicClerk; 1,070 documents since 2024 across all boards.).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the site's own data call worked on 2026-12-10 (found from the City of Laurel meetings page (cityoflaurelmontana.com links the CivicClerk portal); 653 documents since 2024); the site's own data call worked on 2026-12-10 (Missoula County uses CivicClerk; 1,070 documents since 2024 across all boards); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample); a search for the document worked on 2026-12-10 (Guessed host names for the City of Laurel (laurelmt.gov, laurel.mt.gov, laurelmt.org) did not connect and cityoflaurel.org is Laurel, Maryland; a web search found cityoflaurelmontana.com, which links the CivicClerk portal and its open API).

### CivicPlus AgendaCenter: Butte-Silver Bow, Gallatin and Cascade

Address: https://www.bsbmt.gov/AgendaCenter

Read: 4 saved documents, a test read of 1,250,627 bytes. Saved copy: scopes/us-mt/work/access/local-records-agendacenter.txt.
Worked through: the fetch ladder (332 documents since 2024.).
Routes tried: the fetch ladder worked on 2026-12-10 (curl 200, 155 documents since 2024 (several hundred rows)); the fetch ladder worked on 2026-12-10 (18 documents since 2024); the fetch ladder worked on 2026-12-10 (332 documents since 2024); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Montana Secretary of State business search (owner and project LLC names)

Address: https://biz.sosmt.gov/search

Read: 3 saved documents, a test read of 413,874 bytes. Saved copy: scopes/us-mt/work/access/mt-corp-search.txt.
Worked through: a full Chrome page load (access_check.py opened it through the full Chrome load.).
Routes tried: the fetch ladder partly worked on 2026-12-10 (sosmt.gov answers 403 to curl); a full Chrome page load worked on 2026-12-10 (access_check.py opened it through the full Chrome load); a harvester script worked on 2026-12-10 (3 documents saved; access_check: access proof sample).

### Montana news on data centers and gas plants (Billings Gazette, Montana Free Press, Northern Plains Resource Council)

Address: https://montanafreepress.org/

Read: 2 saved documents, a test read of 285,450 bytes. Saved copy: scopes/us-mt/work/access/state-news.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

## Opened only in part

### DEQ news feed: air quality public notices and decisions

Address: https://deq.mt.gov/News/article_source.json

Read: 2 saved documents, a test read of 373,993 bytes. Saved copy: scopes/us-mt/work/access/deq-notices-feed.txt.
Worked through: the site's own data call (the page's own data call (data-location on the news widget); 323 articles with tags, 33 tagged Air.).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the site's own data call worked on 2026-12-10 (the page's own data call (data-location on the news widget); 323 articles with tags, 33 tagged Air); a harvester script partly worked on 2026-12-10 (Python requests to deq.mt.gov fails with a connection error; the harvester falls back to the curl based fetch ladder, which works).

### DEQ Public Participation, Air and open public comment pages

Address: https://deq.mt.gov/public/publiccomment

Read: 2 saved documents, a test read of 28,864 bytes. Saved copy: scopes/us-mt/work/access/deq-public-notice-page.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the fetch ladder partly worked on 2026-12-10 (the page loads but lists articles by script from the news feed; the feed is read instead); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample).

### cited page on bighorncountymt.gov

Address: https://www.bighorncountymt.gov/AgendaCenter

Read: nothing counted.
Routes tried: the fetch ladder partly worked on 2026-12-10 (page loads, no files; meetings are calendar entries only).

### cited page on billingsmt.gov

Address: https://www.billingsmt.gov/AgendaCenter

Read: nothing counted.
Routes tried: the fetch ladder partly worked on 2026-12-10 (page loads, 0 files in the listing for 2024 to 2026).

### cited page on gis.mtdeq.us

Address: https://gis.mtdeq.us/portal/sharing/rest/search?q=air%20permit&f=json

Read: nothing counted.
Routes tried: the site's own data call partly worked on 2026-12-10 (DEQ's ArcGIS portal lists 61 layers with no air permit facility layer (non-attainment areas and burn restrictions only)).

## Could not open

### Energy and Telecommunications Interim Committee: NorthWestern 2026 IRP draft briefing

Address: https://archive.legmt.gov/content/Committees/Interim/2025-2026/ETIC/January-2026/3.%20NWE_2026IRPDRAFT_ETIC.pdf

Read: 2 saved documents, a test read of 1,139,562 bytes. Saved copy: scopes/us-mt/work/access/legislature-etic-irp.pdf.
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample); a search for the document worked on 2026-12-10 (found by web search; curl 200, 1.1 MB PDF).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on billingsmt.legistar.com

Address: https://billingsmt.legistar.com/Calendar.aspx

Read: nothing counted.
Routes tried: the fetch ladder worked on 2026-12-10 (fetch.py answered status 200, title '-'); a full Chrome page load worked on 2026-12-10 (fetch.py with --render answered status 200, title '-'); another form of the address failed on 2026-12-10 (answers 'Invalid parameters!').
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on lccountymt.gov

Address: https://www.lccountymt.gov/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (403 from curl; helenamt.gov also 403); a full Chrome page load worked on 2026-12-10 (fetch.py with --render answered status 200, title 'Home - Lewis & Clark County').
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: another form of the address, the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on lewisandclarkcounty.org

Address: https://www.lewisandclarkcounty.org/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (fetch.py answered status 000, title '-'); a full Chrome page load failed on 2026-12-10 (fetch.py with --render answered status 000, title 'www.lewisandclarkcounty.org'); another form of the address failed on 2026-12-10 (no connection; co.lewis-clark.mt.us also no connection).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on richlandcountymt.gov

Address: https://www.richlandcountymt.gov

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (fetch.py answered status 000, title '-'); a full Chrome page load failed on 2026-12-10 (fetch.py with --render answered status 000, title 'www.richlandcountymt.gov'); another form of the address failed on 2026-12-10 (no connection at richlandcountymt.gov or the www form).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: the site's own data call, a Wayback copy, archive.today, another copy of the document.
