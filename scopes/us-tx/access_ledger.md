# Access ledger: us-tx

Written 2026-12-14 08:57:05. 20 sources are on the scope's list. 17 opened, 1 opened only in part, 26 could not be opened (26 of those still lack a route). 9 other cited pages load.

## Opened

### TCEQ Central Registry files on data.texas.gov (five regional datasets, Socrata JSON, RN to air permit number)

Address: https://data.texas.gov/resource/msah-s2rv.json?$limit=5

Read: 4 saved documents, 8 items listed as read in the run's answers, a test read of 4,760 bytes. Saved copy: scopes/us-tx/work/access/tceq-registry-open-data.txt.
Worked through: the fetch ladder (8 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-11 (8 items listed as read in the run's answers); the site's own data call worked on 2026-12-10 (Socrata JSON answered; five regional datasets hold RN, site, county, customer and air permit numbers (programs AIRNSR and AIROP)); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample); a search for the document partly worked on 2026-12-10 (The Socrata catalog lists the five Central Registry datasets but no air permit, pending permit or standard permit registration dataset).

### TCEQ pending permits datatable (every application on public notice with links to the notice, application and draft permit)

Address: https://www.tceq.texas.gov/assets/public/comm_exec/permits/permit-datatables.html

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 117,178 bytes. Saved copy: scopes/us-tx/work/access/tceq-pending-permits.txt.
Worked through: a harvester script (1 items listed as read in the run's answers).
Routes tried: the fetch ladder failed on 2026-12-10 (404 from the curl, browser fingerprint and Chrome render routes; www.tceq.texas.gov shows a temporary homepage because of a cyber incident); the fetch ladder worked on 2026-12-10 (route rate_limit_wait); a full Chrome page load failed on 2026-12-10 (Chrome render also returned 404 Not Found); a harvester script worked on 2026-12-11 (1 items listed as read in the run's answers); a Wayback copy worked on 2026-12-10 (The 2025-12-23 Wayback copy loaded (117 KB, 277 rows; air rows read 'Air Quality Permit Number N')); a search for the document failed (agent gave up: dead: Live address returns 404. The Wayback snapshot of 2026-11-30 loads and is cited); a search for the document failed (agent gave up: blocked: Live address returned 404 during the TCEQ outage. A Wayback copy exists but was not cited); a search for the document failed (agent gave up: blocked: The commission's sites were down after the December 10, 2026 cyber incident. I used the open data copy on data.texas.gov instead. A person can request the registry page later); a search for the document failed (agent gave up: blocked: Live address returns 404 during the agency outage and the Wayback availability lookup shows no snapshot); a search for the document failed (agent gave up: dead: Live address returned 404. The agency's sites were in a cyber incident on December 10, 2026. A Wayback copy is cited instead); a search for the document failed (agent gave up: dead: 404 via fetch.py; no Wayback snapshot in the availability API); a search for the document failed (agent gave up: dead: Live address returns 404 on 2026-12-10. fetch.py failed; Wayback snapshot from 2026-11-29 exists and was used); a search for the document failed (agent gave up: blocked: Live copy 404 during the outage. Saved copy cited); a search for the document failed (agent gave up: blocked: 404 while TCEQ is down; Wayback availability API timed out and the CDX API reported the Internet Archive offline).
What a person must do: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system.

### TCEQ Title V pending applications list

Address: https://www.tceq.texas.gov/assets/public/permitting/air/reports/applications/titlev-pending-permits.html

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 102,078 bytes. Saved copy: scopes/us-tx/work/access/tceq-titlev-pending.txt.
Worked through: the fetch ladder (3 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the fetch ladder worked on 2026-12-11 (3 items listed as read in the run's answers); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample); a Wayback copy worked on 2026-12-10 (A 2025-05-24 Wayback copy loaded with 350 rows of applicant, area, permit number and received date); a search for the document failed (agent gave up: blocked: Existing database link. The state sites were down on December 10, 2026 for a cyber incident. A person can file a records request for permit 182248); a search for the document failed (agent gave up: blocked: Agency site down on December 10, 2026. Not dead); a search for the document failed (agent gave up: dead: Live address returns 404. The Wayback copy at 20250915161852 is a corrupt one-page PDF that cannot be read. Replaced by the 2025-1310 permit backup saved copy); a search for the document failed (agent gave up: blocked: Same agency outage. The environmental assessment replaces it for the values); a search for the document failed (agent gave up: dead: Live address returns 404 (TCEQ down December 10, 2026). A 2025 saved copy is a one page portfolio cover with no readable text); a search for the document failed (agent gave up: blocked: 404 live, Wayback copy lacks the values); a search for the document failed (agent gave up: dead: Existing link. Live fetch failed; the Wayback copy above shows the values, so it is kept); a search for the document failed (agent gave up: dead: Live address returns 404 and TCEQ sites were down. A saved copy exists on the Wayback Machine at web.archive.org/web/20250805184957/ but is about 100 MB and was not searched. A replacement source for these values was not found); a search for the document failed (agent gave up: blocked: Live site down on December 10, 2026. The saved copy loads but is a portfolio with no readable text. Not dead. A records request can get it); a search for the document failed (agent gave up: blocked: Agency sites were down on December 10, 2026 and no snapshot shows the value); a search for the document failed (agent gave up: dead: Live address returns 404. Wayback snapshot of February 6, 2026 is a one-page stub that says the real files are inside a portfolio. The draft permit above replaces it as a source); a search for the document failed (agent gave up: blocked: Live link is 404 because TCEQ is offline. A saved copy from November 30, 2026 loads as a 27 MB portfolio PDF but its text could not be read); a search for the document failed (agent gave up: blocked: Existing database link, not reopened; TCEQ down on 2026-12-10); a search for the document failed (agent gave up: blocked: Live address 404. Wayback snapshots exist but do not show Big Hill or Doosan. Not marked dead); a search for the document failed (agent gave up: blocked: Commission site down on December 10, 2026 after a cyber incident. The old link is kept. The state registry data is used in its place. A person can request the record); a search for the document failed (agent gave up: blocked: 404 from the commission's temporary site; no Wayback copy).
What a person must do: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system.

### TCEQ NSR pending applications list

Address: https://www.tceq.texas.gov/assets/public/permitting/air/reports/applications/nsr-pending-permits.html

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 215,846 bytes. Saved copy: scopes/us-tx/work/access/tceq-nsr-pending.txt.
Worked through: a harvester script (1 items listed as read in the run's answers).
Routes tried: the fetch ladder failed on 2026-12-10 (404 live while the TCEQ site is on its temporary homepage); the fetch ladder worked on 2026-12-10 (route rate_limit_wait); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample); a harvester script worked on 2026-12-11 (1 items listed as read in the run's answers); a Wayback copy worked on 2026-12-10 (A 2026-01-07 Wayback copy loaded).
What a person must do: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system.

### TCEQ public notice search (eNotice) and the Commissioners' agenda for contested permits

Address: https://www14.tceq.texas.gov/epic/eNotice/index.cfm?fuseaction=main.PublicNoticeShortResults

Read: 1 items listed as read in the run's answers.
Worked through: the fetch ladder (1 items listed as read in the run's answers).
Routes tried: the fetch ladder failed on 2026-12-10 (Connection failed on 2026-12-10); the fetch ladder worked on 2026-12-11 (1 items listed as read in the run's answers).
What a person must do: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system.

### TCEQ air quality standard permit for natural gas electric generating units (permit 6005) program page

Address: https://www.tceq.texas.gov/permitting/air/newsourcereview/combustion/ng-egu-sp

Read: 6 items listed as read in the run's answers, a test read of 236 bytes.
Worked through: the fetch ladder (6 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-11 (6 items listed as read in the run's answers); a search for the document failed (agent gave up: blocked: State site down on 2026-12-10; the full application was not opened); a search for the document partly worked on 2026-12-10 (A web search returns this page and many Records Online packets under standard permit 6005; the live page answers 404 during the outage).
What a person must do: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system.

### EPA ECHO air facility search (SIC 4911, 4931, 7374 in Texas)

Address: https://echodata.epa.gov/echo/air_rest_services.get_facilities?output=JSON&p_st=TX&p_sic=4911

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 263 bytes. Saved copy: scopes/us-tx/work/access/epa-echo.txt.
Worked through: a harvester script (1 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-11 (1 items listed as read in the run's answers).

### Public Utility Commission of Texas Interchange (cases, filings, documents)

Address: https://interchange.puc.texas.gov/search/filings/?UtilityType=A&ControlNumber=55826&ItemMatch=Equal&DocumentType=ALL&SortOrder=Ascending

Read: 4 saved documents, 8 items listed as read in the run's answers, a test read of 42,097 bytes. Saved copy: scopes/us-tx/work/access/puc-interchange.txt.
Worked through: the fetch ladder (8 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-11 (8 items listed as read in the run's answers); a harvester script worked on 2026-12-10 (GET form works with Description, UtilityName and DateFiledFrom; returns control number, filing count, utility and case style); a harvester script worked on 2026-12-10 (Filing list of the Texas Energy Fund loan program case loaded; documents listed at /search/documents/ and downloaded as PDFs); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### PUC Interchange filed document (PDF)

Address: https://interchange.puc.texas.gov/Documents/55826_50_1427514.PDF

Read: 469 saved documents, 3 items listed as read in the run's answers, a test read of 577,673 bytes. Saved copy: scopes/us-tx/work/access/puc-interchange-document.pdf.
Worked through: a harvester script (3 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-11 (3 items listed as read in the run's answers).

### Texas Comptroller Chapter 313 school district value limitation agreements (all applications since 2002)

Address: https://comptroller.texas.gov/economy/development/prop-tax/ch313/agreement-docs.php

Read: 4 saved documents, 8 items listed as read in the run's answers, a test read of 301,196 bytes. Saved copy: scopes/us-tx/work/access/comptroller-ch313.txt.
Worked through: the fetch ladder (8 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-11 (8 items listed as read in the run's answers); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Texas Comptroller JETI (Jobs, Energy, Technology and Innovation Act) agreements

Address: https://comptroller.texas.gov/economy/development/prop-tax/jeti/current-agreements.php

Read: 4 saved documents, 6 items listed as read in the run's answers, a test read of 90,009 bytes. Saved copy: scopes/us-tx/work/access/comptroller-jeti.txt.
Worked through: the fetch ladder (6 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-11 (6 items listed as read in the run's answers); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### County commissioners court agenda centers (Ector, Taylor, Cameron and the counties listed in harvest_local.py NOT_POSTED)

Address: https://www.ectorcountytx.gov/AgendaCenter

Read: 160 saved documents, 36 items listed as read in the run's answers, a test read of 193,070 bytes. Saved copy: scopes/us-tx/work/access/local-county-agendas.txt.
Worked through: the fetch ladder (36 items listed as read in the run's answers).
Routes tried: the fetch ladder failed on 2026-12-10 (403 to a plain request; not yet tried with Chrome render); the fetch ladder worked on 2026-12-11 (36 items listed as read in the run's answers); the site's own data call failed on 2026-12-10 (Legistar web API answers Access Denied to a plain request for every county client tried (bexar, hays, williamson, travis, harris, dallas)); a harvester script worked on 2026-12-10 (12 files listed since 2024; scanned files read by OCR); a harvester script worked on 2026-12-10 (78 agenda and minutes PDFs listed since 2024); a harvester script partly worked on 2026-12-10 (Agendas are web pages per meeting, not PDFs, so the file reader found none; listed for a person); a harvester script worked on 2026-12-10 (160 documents saved; access_check: access proof sample).

### ERCOT Generator Interconnection Status (GIS) monthly report

Address: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 105,925 bytes. Saved copy: scopes/us-tx/work/access/queues-ercot.txt.
Worked through: the fetch ladder (OK).
Routes tried: the fetch ladder worked on 2026-12-10 (Page loaded (141 KB); the monthly GIS report listing is at misapp/GetReports.do?reportTypeId=15933 and is read by the ERCOT reader in pull_queues.py); the fetch ladder worked on 2026-12-11 (OK); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### SPP generator interconnection active queue (Texas panhandle, Southwestern Public Service)

Address: https://opsportal.spp.org/Studies/GIActive

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 772,992 bytes. Saved copy: scopes/us-tx/work/access/queues-spp.txt.
Worked through: the fetch ladder (OK).
Routes tried: the fetch ladder worked on 2026-12-11 (OK); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### MISO generator interconnection queue (Entergy Texas, southeast Texas)

Address: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 2,399,767 bytes. Saved copy: scopes/us-tx/work/access/queues-miso.txt.
Worked through: the fetch ladder (1 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the fetch ladder worked on 2026-12-11 (1 items listed as read in the run's answers); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### El Paso Electric active generator interconnection queue (PDF, no reader)

Address: https://www.epelectric.com/el-paso-electric/uploads/epes-interconnection-queue-active.pdf

Read: 6 saved documents, 1 items listed as read in the run's answers, a test read of 204,701 bytes. Saved copy: scopes/us-tx/work/access/queues-epe.pdf.
Worked through: the fetch ladder (1 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-11 (1 items listed as read in the run's answers); another form of the address worked on 2026-12-10 (Found on epelectric.com/company/generator-interconnection; PDF downloaded, lists gas requests Q26-LG-3-26-4, Q26-LG-3-30 and Q26-LG-3-31); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample); a search for the document failed on 2026-12-10 (The address a web search returned answers 404).

### Resource plans and system assessments of Texas planners

Address: https://www.ercot.com/gridinfo/resource

Read: 4 saved documents, 4 items listed as read in the run's answers, a test read of 141,347 bytes. Saved copy: scopes/us-tx/work/access/irp-plans.txt.
Worked through: a harvester script (4 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-11 (4 items listed as read in the run's answers).

## Opened only in part

### TCEQ Records Online (document images by RN, permit number or name)

Address: https://records.tceq.texas.gov/cs/idcplg?IdcService=TCEQ_SEARCH

Read: 2 items listed as read in the run's answers.
Routes tried: the fetch ladder failed on 2026-12-10 (status 000); a search for the document failed (agent gave up: blocked: Records Online is down in the cyber incident); a search for the document failed (agent gave up: blocked: TCEQ sites were down after the 10 December 2026 cyber incident. No saved copy exists. Not marked dead. A person can retry or file a records request); a search for the document failed (agent gave up: blocked: Agency site down after a cyber incident on December 10, 2026. A records request would be needed); a search for the document failed (agent gave up: blocked: TCEQ sites down on 2026-12-10 per the brief. Not opened); a search for the document failed (agent gave up: blocked: The agency's Records Online site was down after a cyber incident on December 10, 2026. Not dead. A person can file a records request later); a search for the document failed (agent gave up: blocked: The Commission's records site was down on December 10, 2026 after a cyber incident. The link is kept. A person can request the record. A saved copy is already staged); a search for the document failed (agent gave up: blocked: Agency site down on December 10, 2026. Tried fetch.py and Wayback lookup with no copy. Not dead. A records request for permit 178987 would open it); a search for the document failed (agent gave up: blocked: TCEQ down December 10, 2026. No Wayback copy found. Kept in the database); a search for the document failed (agent gave up: blocked: Texas environmental agency sites were down on December 10, 2026); a search for the document failed (agent gave up: blocked: State records site down on December 10, 2026 and no saved copy exists); a search for the document failed (agent gave up: blocked: TCEQ down December 10, 2026. Replaced with commission letters); a search for the document failed (agent gave up: blocked: Same outage and no saved copy found. A records request can be filed for document ID 9958811); a search for the document failed (agent gave up: blocked: No response from the live site, and the web archive had no snapshot of the address); a search for the document failed (agent gave up: blocked: Agency site down; no Wayback snapshot via the availability API); a search for the document failed (agent gave up: blocked: Agency records site down December 10, 2026. No saved copy); a search for the document failed (agent gave up: dead: Live page gone. The state's sites were down on December 10, 2026. The saved copy is cited instead); a search for the document failed (agent gave up: blocked: Agency records site down on December 10, 2026. Kept in the database. Replaced by the permit copy above); a search for the document failed (agent gave up: blocked: TCEQ down; Wayback availability check returned no snapshot); a search for the document failed (agent gave up: blocked: Same); a search for the document failed (agent gave up: blocked: TCEQ down in cyber incident. Wayback availability lookup returned no snapshot. Existing link kept); a search for the document failed (agent gave up: blocked: TCEQ sites down after the December 10, 2026 cyber incident; no Wayback copy was tried beyond the verifier lookup); a search for the document failed (agent gave up: blocked: TCEQ was down after its December 10, 2026 cyber incident. No Wayback copy of this exact address was checked beyond the verifier's fallback. A person can request the document from TCEQ with a records request); a search for the document failed (agent gave up: blocked: The agency's records site was down on December 10, 2026. No saved copy and no replacement found. A person can search the agency records for RN112163985); a search for the document failed (agent gave up: blocked: agency offline; Wayback lookup returned no snapshot; verifier run did not finish); a search for the document failed (agent gave up: blocked: Texas environmental agency sites were down in a declared cyber incident on December 10, 2026. No saved copy exists. The link is kept in the database); a search for the document failed (agent gave up: blocked: Existing link not reached because TCEQ was down; not marked dead); a search for the document failed (agent gave up: blocked: State records site was down on 2026-12-10. The live supabase copy of the same permit review was used instead); a search for the document failed (agent gave up: blocked: The agency sites were down on December 10, 2026); a search for the document failed (agent gave up: blocked: The investigation report cited by the notice; no response and no Wayback snapshot); a search for the document failed (agent gave up: blocked: No response during the TCEQ outage. No Wayback snapshot. Other dID links gave the same result in the Wayback lookup); a search for the document failed (agent gave up: blocked: The agency's records site was down on December 10, 2026. The replacement sources above carry the values. The location source and the 2027 start year are covered by the news sources; location was not reopened); a search for the document failed (agent gave up: blocked: Agency sites were down December 10, 2026); a search for the document failed (agent gave up: blocked: Texas agency sites were down on 10 December 2026. Not marked dead. A records request by a person is the route); a search for the document failed (agent gave up: blocked: Texas Commission on Environmental Quality was down on December 10, 2026. Not retried through Wayback within budget. Replaced by the application links); a search for the document failed (agent gave up: blocked: The Texas environmental agency's own sites were down on December 10, 2026 after a reported cyber incident, and the verifier run on this address did not return. The address is kept in the database and is not dropped. A saved copy was already attached in the earlier staging, and a person can file a records request with the agency for the document); a search for the document failed (agent gave up: blocked: The state records system was down on December 10, 2026 after a cyber incident. Not marked dead. A person can request the withdrawal letter from the state); a search for the document failed (agent gave up: blocked: The agency site was down on December 10, 2026 after a cyber incident. Not marked dead. A person can file a records request); a search for the document failed (agent gave up: blocked: Wayback availability lookup returned no snapshot; site down December 10, 2026); a search for the document failed (agent gave up: blocked: Agency records site was down. Kept in the database); a search for the document failed (agent gave up: blocked: Not read. Agency records site down. Kept in the database); a search for the document failed (agent gave up: blocked: No response and no Wayback snapshot through the verifier on December 10, 2026; the agency sites were down); a search for the document failed (agent gave up: blocked: TCEQ down on December 10, 2026. fetch.py and the verifier timed out. Wayback availability returned no snapshot. Retry when TCEQ returns); a search for the document failed (agent gave up: blocked: Same as above); a search for the document failed (agent gave up: blocked: No Wayback copy; TCEQ down on 2026-12-10); a search for the document failed (agent gave up: blocked: Records Online timed out because of the Commission's December 10, 2026 cyber incident; no Wayback copy; replacement sources given above. Not marked dead); a search for the document failed (agent gave up: blocked: The Commission's own site was down on December 10, 2026 after a cyber incident. The public storage copy of the same letter at the permit file address above is cited instead and is a saved copy. A person can request the record from the Commission); a search for the document failed (agent gave up: blocked: Agency site down December 10, 2026. No Wayback copy); a search for the document failed (agent gave up: blocked: State site down because of the December 10, 2026 cyber incident. Not retried; replaced by the public copy of the draft permit); a search for the document failed (agent gave up: blocked: TCEQ down on 2026-12-10. Wayback availability lookup returned no snapshot); a search for the document failed (agent gave up: blocked: Agency records site down December 10, 2026. No saved copy found. Replacements given); a search for the document failed (agent gave up: blocked: The TCEQ Records Online links in the database all returned no response on 10 December 2026, the day TCEQ reported a cyber incident. The Internet Archive was also offline for the snapshot lookup, so no saved copy was reached); a search for the document failed (agent gave up: blocked: The agency's records site was down in a cyber incident on December 10, 2026. Not marked dead. The same review is cited at a public storage copy above); a search for the document failed (agent gave up: blocked: TCEQ sites were down in a cyber incident on December 10, 2026. A replacement mirror was cited instead); a search for the document failed (agent gave up: blocked: Agency site down December 10, 2026 after a cyber incident. Not marked dead); a search for the document failed (agent gave up: blocked: The agency's sites were down on December 10, 2026 after a cyber incident. A web archive lookup was not run for this address. A person can request the file when the site returns); a search for the document failed (agent gave up: blocked: The Commission's records site was down on December 10, 2026 after a cyber incident. The link is kept. No saved copy exists in the Wayback Machine for this address, checked through the availability index. A person can request the record from the Commission); a search for the document failed (agent gave up: blocked: Agency site down December 10, 2026. Not marked dead); a search for the document failed (agent gave up: blocked: State records site down on 2026-12-10. The same review is read from the supabase copy); a search for the document failed (agent gave up: blocked: No response; no Wayback snapshot via the verifier; the agency sites were down on December 10, 2026); a search for the document failed (agent gave up: blocked: Tried fetch.py, which returned HTTP 000, and a Wayback lookup, which has no snapshot. TCEQ Records Online is down in the cyber incident. A person opens it when it returns); a search for the document failed (agent gave up: blocked: fetch.py returned status 000 once; also tried 10110009; no Wayback snapshot for either address); a search for the document failed (agent gave up: blocked: fetch.py returned status 000 once; also tried 8664904; no Wayback snapshot for either address); a search for the document failed (agent gave up: blocked: Records Online down; fetch.py status 000 and the verifier found no Wayback copy. One check only); a search for the document failed (agent gave up: blocked: Timed out; Wayback lookup returned 429 and the CDX had no entry. Human wall); a search for the document partly worked on 2026-12-10 (A web search returns stable dID document addresses for standard permit registrations; opening them needs the site back).
What a person must do: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system.

## Could not open

### TCEQ Central Registry public search (RN and customer number, www15.tceq.texas.gov/crpub)

Address: https://www15.tceq.texas.gov/crpub/

Read: 2 items listed as read in the run's answers.
Routes tried: the fetch ladder failed on 2026-12-10 (status 000); a search for the document failed (agent gave up: blocked: TCEQ down; fetch and verifier failed, no Wayback copy); a search for the document failed (agent gave up: blocked: TCEQ was down after its December 10, 2026 cyber incident. The page fetch gave HTTP 000 and no Wayback copy exists for the exact address. A person can file a TCEQ records request or retry when the site returns); a search for the document failed (agent gave up: blocked: Verifier got no response and no Wayback copy; TCEQ down since the December 10, 2026 cyber incident. Record request route: TCEQ Central Registry); a search for the document failed (agent gave up: blocked: No response during the TCEQ incident; verifier found no Wayback copy); a search for the document failed (agent gave up: blocked: TCEQ down after the 2026-12-10 cyber incident, no Wayback copy. Open data used); a search for the document failed (agent gave up: blocked: TCEQ site down after the December 10, 2026 cyber incident. No Wayback snapshot found. The registry open data was used instead. A person can retry the TCEQ page after the site returns); a search for the document failed (agent gave up: blocked: Agency site down after the cyber incident; no Wayback copy found); a search for the document failed (agent gave up: blocked: TCEQ was down after its December 10, 2026 cyber incident. The fetch ladder returned HTTP 000 and no Wayback copy exists. The harvest names RN105295927 by name and county match for East Texas Electric Cooperative; not confirmed, so not staged in Notes); a search for the document failed (agent gave up: blocked: TCEQ down after cyber incident 2026-12-10; no Wayback copy found. Open data used); a search for the document failed (agent gave up: blocked: TCEQ cyber incident; fetch.py gave no page and no Wayback copy exists. Records request can be filed with TCEQ); a search for the document failed (agent gave up: blocked: TCEQ site down after the December 10, 2026 cyber incident. Direct fetch failed and no Wayback snapshot exists. Not marked dead; the open data covers the same record); a search for the document failed (agent gave up: blocked: TCEQ down since the December 10 cyber incident. Verifier got no connection and no Wayback snapshot. A person can open it later); a search for the document failed (agent gave up: blocked: TCEQ sites were down after the cyber incident of 2026-12-10. Open data used instead); a search for the document failed (agent gave up: blocked: TCEQ down after the cyber incident; fetch.py and the verifier both failed and no Wayback copy exists); a search for the document failed (agent gave up: blocked: TCEQ was down on 2026-12-10 and no Wayback copy exists. Not marked dead); a search for the document failed (agent gave up: blocked: TCEQ down after the December 10, 2026 cyber incident; no Wayback copy. Not dead. Used open data instead); a search for the document failed (agent gave up: blocked: TCEQ site down December 10, 2026; no Wayback snapshot. Open data used); a search for the document failed (agent gave up: blocked: TCEQ down after cyber incident 2026-12-10; fetch ladder and Wayback lookup found no copy. Open data used instead. A person can read this page once TCEQ is back); a search for the document failed (agent gave up: blocked: HTTP 000, TCEQ down after cyber incident, no Wayback copy. Not marked dead); a search for the document failed (agent gave up: blocked: TCEQ down after cyber incident); a search for the document failed (agent gave up: blocked: TCEQ site down after the 2026-12-10 cyber incident. Fetch ladder returned no response and Wayback has no snapshot. Not marked dead. State open data used instead); a search for the document failed (agent gave up: blocked: TCEQ site down after the 2026-12-10 cyber incident; no Wayback copy; used open data instead); a search for the document failed (agent gave up: blocked: The Texas Commission on Environmental Quality site was down after its December 10, 2026 incident and no Wayback copy exists. Not marked dead. The same record was read from the open data copy on data.texas.gov instead); a search for the document failed (agent gave up: blocked: TCEQ down after the December 10, 2026 incident; verifier found no Wayback copy; used the open data instead); a search for the document failed (agent gave up: blocked: TCEQ site down after the December 10, 2026 cyber incident; fetch ladder failed and no Wayback snapshot exists. Used the open data copy instead. Not marked dead); a search for the document failed (agent gave up: blocked: TCEQ down after cyber incident; no Wayback snapshot found by the verifier); a search for the document failed (agent gave up: blocked: TCEQ cyber incident; no Wayback copy); a search for the document failed (agent gave up: blocked: Agency sites down after the December 10, 2026 incident. Fetch ladder failed with HTTP 000 and the Wayback lookup found no copy. Not dead; the open data was used instead); a search for the document failed (agent gave up: blocked: Agency site down December 10, 2026. No Wayback copy. Used open data); a search for the document failed (agent gave up: blocked: No response (HTTP 000) and no saved copy. The agency's sites were down); a search for the document failed (agent gave up: blocked: TCEQ sites down after the 10 December 2026 cyber incident; open data used instead); a search for the document failed (agent gave up: blocked: TCEQ down on 2026-12-10, fetch ladder returned no response and no Wayback copy); a search for the document failed (agent gave up: blocked: No response on December 10, 2026 during the TCEQ outage. Tried fetch.py and the Wayback lookup. No saved copy); a search for the document failed (agent gave up: blocked: HTTP 000, agency site down, no Wayback copy); a search for the document failed (agent gave up: blocked: fetch.py returned status 000; harvested permit index gives the 2025-10-10 date); a search for the document failed (agent gave up: blocked: No response on 10 December 2026 through fetch.py); a search for the document failed (agent gave up: blocked: TCEQ down on 2026-12-10. Wayback availability lookup returned no snapshot. Not marked dead).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, a Wayback copy, archive.today, another copy of the document, a harvester script.
What a person must do: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system.

### TCEQ Air Permits online (NSR permit and standard permit search, www2.tceq.texas.gov/airperm)

Address: https://www2.tceq.texas.gov/airperm/index.cfm

Read: 1 items listed as read in the run's answers.
Routes tried: the fetch ladder failed on 2026-12-10 (status 000); a search for the document failed (agent gave up: blocked: Fetch ladder status 000; Wayback has no copy).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, a Wayback copy, archive.today, another copy of the document, a harvester script.
What a person must do: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system.

### cited page on calpine.com

Address: https://www.calpine.com/About-Us/News/CALPINE-AFFIRMS-AMBITIOUS-TEXAS-POWER-DEVELOPMENT-PROGRAM

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (21 saved copies); a search for the document failed (agent gave up: dead: Listed as gone in the brief. Replaced by the EIA table; Power Engineering carries the same release content).
Archives: a Wayback copy ok (21 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on calpine.com

Address: https://www.calpine.com/hidalgo-energy-center

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (81 saved copies); a search for the document failed (agent gave up: dead: Live page returns 404; Wayback copy exists at web.archive.org/web/20240805032136/https://www.calpine.com/hidalgo-energy-center).
Archives: a Wayback copy ok (81 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on calpine.com

Address: https://www.calpine.com/operations/power-operations/plant-locations/CorpusChristi

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (68 saved copies); a search for the document failed (agent gave up: dead: Live page returns 404. Saved copy from July 2024 loads and names the plant).
Archives: a Wayback copy ok (68 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on ci.pecos.tx.us

Address: https://www.ci.pecos.tx.us/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 000); a search for the document failed (agent gave up: blocked: No connection from the ladder).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on cleco.com

Address: https://www.cleco.com/about/generation-assets/unregulated-facilities/cottonwood

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (7 saved copies); a search for the document failed (agent gave up: dead: Live page returns 404 after the fetch ladder. The Wayback copy from April 2024 shows the ownership sentence).
Archives: a Wayback copy ok (7 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on cloudburstdc.com

Address: https://cloudburstdc.com/our-flagship/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (12 saved copies); a search for the document failed (agent gave up: dead: The live address no longer opens and the saved copy does not show the values. Other sources were found, listed below: a Power magazine article on the Energy Transfer gas supply deal and a W.Media article on the groundbreaking).
Archives: a Wayback copy ok (12 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on en.wikipedia.org

Address: https://en.wikipedia.org/wiki/Sand_Hill_Energy_Center

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy failed on 2026-12-11 (no saved copy); a search for the document failed (agent gave up: dead: Guessed address, 404; not relied on).
Archives: a Wayback copy fail (no saved copy).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on energyabundance.com

Address: https://www.energyabundance.com/data-city

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (3 saved copies); a search for the document failed (agent gave up: dead: The live address no longer opens and the saved copy does not show the values. Other sources were found, listed below: a Data Center Dynamics article and a Bisnow article on Data City near Laredo).
Archives: a Wayback copy ok (3 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on georgetown.org

Address: https://georgetown.org/agendas/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (116 saved copies); a search for the document failed (agent gave up: dead: 404 with a certificate problem; used Swagit view 129 instead).
Archives: a Wayback copy ok (116 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on gisweb.tceq.texas.gov

Address: https://gisweb.tceq.texas.gov/LocationMapper/?marker=-100.392531,31.334289&level=13

Read: nothing counted.
Routes tried: a search for the document failed (agent gave up: blocked: TCEQ sites were down on December 10, 2026. The same marker is printed in the notice above, which is used instead).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: the fetch ladder, a full Chrome page load, another form of the address, the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on gisweb.tceq.texas.gov

Address: https://gisweb.tceq.texas.gov/LocationMapper/?marker=-97.082333,32.251225&level=13

Read: nothing counted.
Routes tried: a search for the document failed (agent gave up: blocked: Commission site down on December 10, 2026).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: the fetch ladder, a full Chrome page load, another form of the address, the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on houston.org

Address: https://www.houston.org/news/calpine-selected-advance-major-carbon-capture-project-baytown-facility-0

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (6 saved copies); a search for the document failed (agent gave up: dead: Existing link; kept in the database, replaced by the two links above. Brief says saved copy lacks the value).
Archives: a Wayback copy ok (6 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on lspower.com

Address: https://www.lspower.com/?p=19263

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy failed on 2026-12-11 (no saved copy); a search for the document failed (agent gave up: dead: HTTP 404 on fetch.py and verifier, no Wayback snapshot found by verifier).
Archives: a Wayback copy fail (no saved copy).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on mmexresources.com

Address: https://mmexresources.com/projects/low-carbon-natural-gas-power-generation-permian-basin-tx/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (8 saved copies); a search for the document failed (agent gave up: dead: Live page returns 404 on fetch.py. A Wayback snapshot exists and is cited).
Archives: a Wayback copy ok (8 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on netpower.com

Address: https://netpower.com/la-porte-test-facility/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (24 saved copies); a search for the document failed (agent gave up: dead: The live address no longer opens and the saved copy does not show the fuel or status values. Another source was found for them, listed below: a Power magazine article and the Department of Energy's page on the project).
Archives: a Wayback copy ok (24 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on nuecesco.com

Address: https://www.nuecesco.com/county-government/commissioners-court/agendas

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a search for the document failed (agent gave up: blocked: 404 on the address, 403 on the site; one ladder run with browser impersonation).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on pampadatacenter.com

Address: https://pampadatacenter.com/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 000); a Wayback copy worked on 2026-12-11 (16 saved copies); a search for the document failed (agent gave up: dead: Live page returned no connection; the verifier found the Wayback copy).
Archives: a Wayback copy ok (16 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on poolside.ai

Address: https://poolside.ai/blog/announcing-project-horizon

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy worked on 2026-12-11 (16 saved copies); a search for the document failed (agent gave up: dead: Live page does not open. A Wayback snapshot exists and was used instead).
Archives: a Wayback copy ok (16 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on tceq.texas.gov

Address: https://tceq.texas.gov/

Read: nothing counted.
Routes tried: the fetch ladder partly worked on 2026-12-10 (Answers 200 but the page is a temporary homepage about a cyber incident; no permit pages are linked); another form of the address failed on 2026-12-10 (Bare host did not connect).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: a full Chrome page load, the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on totalenergies.com

Address: https://totalenergies.com/media/news/press-releases/united-states-totalenergies-acquires-15-gw-flexible-power-generation

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 000); a Wayback copy worked on 2026-12-11 (13 saved copies); a search for the document failed (agent gave up: dead: fetch.py reached HTTP 410 at the canonical address totalenergies.com/news/press-releases/united-states-totalenergies-acquires-15-gw-flexible-power-generation-capacity-texas. No Wayback snapshot found by the verifier. Replacement is the Business Wire copy).
Archives: a Wayback copy ok (13 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on totalenergies.com

Address: https://www.totalenergies.com/news/press-releases/united-states-totalenergies-acquires-15-gw-flexible-power-generation

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 404); a Wayback copy failed on 2026-12-11 (no saved copy); a search for the document failed (agent gave up: dead: HTTP 404, no Wayback snapshot found by the verifier. A saved copy is already staged per the brief).
Archives: a Wayback copy fail (no saved copy).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on totalenergies.com

Address: https://totalenergies.com/node/23071

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 410); a Wayback copy failed on 2026-12-11 (no saved copy); a search for the document failed (agent gave up: dead: HTTP 410 live and no Wayback copy found by the verifier).
Archives: a Wayback copy fail (no saved copy).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on ukozvhzgrcnkcatjqfoo.supabase.co

Address: https://ukozvhzgrcnkcatjqfoo.supabase.co/storage/v1/object/public/03-08-other-permits/2026.05.14_MPH_Bastrop_Peaker_Plant_J0033_Application_08017a0e

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 400); a Wayback copy worked on 2026-12-11 (1 saved copies); a search for the document failed (agent gave up: dead: Returned not found on fetch.py. The same tax application is cited at the comptroller address).
Archives: a Wayback copy ok (1 saved copies).
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, archive.today, another copy of the document.

### cited page on webapi.legistar.com

Address: https://webapi.legistar.com/v1/bexar/matters

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-11 (HTTP 403); a search for the document failed (agent gave up: blocked: 403 Access Denied to curl and to the browser ladder; the Calendar address returns the text Invalid parameters; the same for Midland, Fort Worth, Denton and Georgetown city sites).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: a full Chrome page load, another form of the address, the site's own data call, a Wayback copy, archive.today, another copy of the document.
