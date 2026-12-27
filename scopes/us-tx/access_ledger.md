# Access ledger: us-tx

Written 2026-12-24 23:25:20. 25 sources are on the scope's list. 22 opened, 2 opened only in part, 25 could not be opened (0 of those still lack a route). 12 other cited pages load.

## Opened

### TCEQ Central Registry files on data.texas.gov (five regional datasets, Socrata JSON, RN to air permit number)

Address: https://data.texas.gov/resource/msah-s2rv.json?$limit=5

Read: 5 saved documents, 8 items listed as read in the run's answers, a test read of 4,760 bytes. Saved copy: scopes/us-tx/work/access/tceq-registry-open-data.txt.
Worked through: the fetch ladder (8 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-18 (8 items listed as read in the run's answers); the site's own data call worked on 2026-12-10 (Socrata JSON answered; five regional datasets hold RN, site, county, customer and air permit numbers (programs AIRNSR and AIROP)); a harvester script worked on 2026-12-17 (5 documents saved; access_check: access proof sample); a search for the document partly worked on 2026-12-10 (The Socrata catalog lists the five Central Registry datasets but no air permit, pending permit or standard permit registration dataset).

### TCEQ pending permits datatable (every application on public notice with links to the notice, application and draft permit)

Address: https://www.tceq.texas.gov/assets/public/comm_exec/permits/permit-datatables.html

Read: 1529 saved documents, 3 items listed as read in the run's answers, a test read of 117,178 bytes. Saved copy: scopes/us-tx/work/access/tceq-pending-permits.txt.
Worked through: a harvester script (1529 documents saved; merge-local-central).
Routes tried: the fetch ladder worked on 2026-12-14 (OK); the fetch ladder worked on 2026-12-17 (3 items listed as read in the run's answers); the fetch ladder worked on 2026-12-17 (route disk_cache); the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-10 (Chrome render also returned 404 Not Found); a harvester script worked on 2026-12-18 (1529 documents saved; merge-local-central); a Wayback copy worked on 2026-12-10 (The 2025-12-23 Wayback copy loaded (117 KB, 277 rows; air rows read 'Air Quality Permit Number N')); a Wayback copy worked on 2026-12-14 (3 saved copies); a Wayback copy worked on 2026-12-14 (2 saved copies); a Wayback copy worked on 2026-12-17 (1 saved copies); a Wayback copy failed on 2026-12-17 (no saved copy); a search for the document failed (agent gave up: blocked: Live address returns 404 during the agency outage and the Wayback availability lookup shows no snapshot); a search for the document failed (agent gave up: dead: Live address returned 404. The agency's sites were in a cyber incident on December 10, 2026. A Wayback copy is cited instead); a search for the document failed (agent gave up: dead: 404 via fetch.py; no Wayback snapshot in the availability API).

### TCEQ Title V pending applications list

Address: https://www.tceq.texas.gov/assets/public/permitting/air/reports/applications/titlev-pending-permits.html

Read: 46 saved documents, 5 items listed as read in the run's answers, a test read of 102,078 bytes. Saved copy: scopes/us-tx/work/access/tceq-titlev-pending.txt.
Worked through: a harvester script (46 documents saved; permian-owner-check (text copy)).
Routes tried: the fetch ladder worked on 2026-12-14 (OK); the fetch ladder worked on 2026-12-17 (5 items listed as read in the run's answers); the fetch ladder worked on 2026-12-17 (route disk_cache); the fetch ladder worked on 2026-12-17 (OK); a harvester script worked on 2026-12-23 (46 documents saved; permian-owner-check (text copy)); a Wayback copy worked on 2026-12-10 (A 2025-05-24 Wayback copy loaded with 350 rows of applicant, area, permit number and received date); a Wayback copy worked on 2026-12-14 (2 saved copies); a Wayback copy worked on 2026-12-14 (5 saved copies); a Wayback copy worked on 2026-12-14 (1 saved copies).

### TCEQ NSR pending applications list

Address: https://www.tceq.texas.gov/assets/public/permitting/air/reports/applications/nsr-pending-permits.html

Read: 8 saved documents, 3 items listed as read in the run's answers, a test read of 215,846 bytes. Saved copy: scopes/us-tx/work/access/tceq-nsr-pending.txt.
Worked through: a harvester script (8 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-17 (3 items listed as read in the run's answers); the fetch ladder worked on 2026-12-17 (route disk_cache); a harvester script worked on 2026-12-17 (8 documents saved; access_check: access proof sample); a Wayback copy worked on 2026-12-10 (A 2026-01-07 Wayback copy loaded).

### TCEQ public notice search (eNotice) and the Commissioners' agenda for contested permits

Address: https://www14.tceq.texas.gov/epic/eNotice/index.cfm?fuseaction=main.PublicNoticeShortResults

Read: 3 items listed as read in the run's answers, a test read of 7,292 bytes.
Worked through: the fetch ladder (3 items listed as read in the run's answers).
Routes tried: the fetch ladder failed on 2026-12-10 (Connection failed on 2026-12-10); the fetch ladder worked on 2026-12-18 (3 items listed as read in the run's answers); a full Chrome page load failed on 2026-12-17 (Chrome load answered 503 with 7843 characters); another form of the address failed on 2026-12-17 (no variant opened: https://www.www14.tceq.texas.gov/epic/eNotice/index.cfm?fuseaction=main.PublicNoticeShortResults: 000; https://www.www14.tceq.texas.gov/epic/eNotice/index.cfm/?fuseaction=main.PublicNoticeShortResults: 000; https://www14.tceq.texas.gov/epic/eNotice/index.cfm/?fuseaction=main.PublicNoticeShortResults: 522; http://www.www14.tceq.texas.gov/epic/eNotice/index.cfm?fuseaction=main.PublicNoticeShortResults: 000; http://www.www14.tceq.texas.gov/epic/eNotice/index.cfm/?fuseaction=main.PublicNoticeShortResults: 000; http://www14.tceq.texas.gov/epic/eNotice/index.cfm?fuseaction=main.PublicNoticeShortResults: 522; http://www14.tceq.texas.gov/epic/eNotice/index.cfm/?fuseaction=main.PublicNoticeShortResults: 522); the site's own data call failed on 2026-12-17 (The search results come from the same host's index.cfm calls (fuseaction=main.PublicNoticeShortResults and PublicNoticeDescResults); every such address answered 522 on 2026-12-17, the same as the search page); a Wayback copy partly worked on 2026-12-17 (no copy of the exact address; a copy under the same path: https://web.archive.org/web/20231215100728/https://www14.tceq.texas.gov/epic/eNotice/index.cfm?main.home=); archive.today failed on 2026-12-17 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); another copy of the document partly worked on 2026-12-17 (The Texas Register In Addition section was read in full for 2025-01-03 to 2026-12-11; it prints TCEQ public meeting and preliminary decision notices for large air permits but not notices of receipt of ordinary applications. TCEQ's pending lists, which link each application's notices, were read live on 2026-12-17).
What a person must do: TCEQ declared a cyber incident on 2026-12-10. On 2026-12-17 its main site and pending lists were back, but this host still answered 522 (connection timed out) to every route tried: fetch ladder, Chrome render, host variants and Wayback. The batch uses the Central Registry open data on data.texas.gov and saved copies instead. When this host answers, rerun scopes/us-tx/harvest_permits.py; until then a person calls the regional office or the main line, 512-239-1000, for any plant whose air permit is only on this system (list in scopes/us-tx/tceq_call_list.md).

### Texas Register, In Addition section (TCEQ notices of public meeting and preliminary decision for large air permits, agreed orders)

Address: https://www.sos.texas.gov/rules-and-meetings/texreg-previous-issues

Read: 198 saved documents, 4 items listed as read in the run's answers, a test read of 85,299 bytes. Saved copy: scopes/us-tx/work/access/texas-register.txt.
Worked through: a harvester script (198 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-17 (route curl); the fetch ladder failed on 2026-12-17 (HTTP 404); a harvester script worked on 2026-12-17 (198 documents saved; access_check: access proof sample); a Wayback copy failed on 2026-12-17 (no saved copy); a search for the document failed (agent gave up: dead: The new site starts at the issue of November 7, 2025; earlier issue addresses return 404).

### TCEQ air quality standard permit for natural gas electric generating units (permit 6005) program page

Address: https://www.tceq.texas.gov/permitting/air/newsourcereview/combustion/ng-egu-sp

Read: 4 saved documents, 7 items listed as read in the run's answers, a test read of 61,571 bytes. Saved copy: scopes/us-tx/work/access/tceq-egu-standard-permit.txt.
Worked through: a harvester script (4 documents saved; tx-other-copies).
Routes tried: the fetch ladder worked on 2026-12-14 (OK); the fetch ladder worked on 2026-12-17 (route curl); a harvester script worked on 2026-12-18 (4 documents saved; tx-other-copies); a search for the document partly worked on 2026-12-10 (A web search returns this page and many Records Online packets under standard permit 6005; the live page answers 404 during the outage).
What a person must do: TCEQ announced a cyber incident (its temporary homepage, checked 2026-12-10) and this host timed out or answered 404 from every route tried (fetch ladder, Chrome render, host variants, Wayback). The harvester reads the newest Wayback copy and the Central Registry open data on data.texas.gov instead. When TCEQ restores the system, rerun scopes/us-tx/harvest_permits.py; until then a person with the TCEQ Central Registry or Records Online open (or a call to the regional office, 512-239-1000) checks any plant whose air permit is only on this system.

### EPA ECHO air facility search (SIC 4911, 4931, 7374 in Texas)

Address: https://echodata.epa.gov/echo/air_rest_services.get_facilities?output=JSON&p_st=TX&p_sic=4911

Read: 5 saved documents, 2 items listed as read in the run's answers, a test read of 263 bytes. Saved copy: scopes/us-tx/work/access/epa-echo.txt.
Worked through: the fetch ladder (2 items listed as read in the run's answers).
Routes tried: the fetch ladder worked on 2026-12-18 (2 items listed as read in the run's answers); a harvester script worked on 2026-12-17 (5 documents saved; access_check: access proof sample).

### Public Utility Commission of Texas Interchange (cases, filings, documents)

Address: https://interchange.puc.texas.gov/search/filings/?UtilityType=A&ControlNumber=55826&ItemMatch=Equal&DocumentType=ALL&SortOrder=Ascending

Read: 5 saved documents, 8 items listed as read in the run's answers, a test read of 42,097 bytes. Saved copy: scopes/us-tx/work/access/puc-interchange.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-17 (route curl); a harvester script worked on 2026-12-10 (GET form works with Description, UtilityName and DateFiledFrom; returns control number, filing count, utility and case style); a harvester script worked on 2026-12-10 (Filing list of the Texas Energy Fund loan program case loaded; documents listed at /search/documents/ and downloaded as PDFs); a harvester script worked on 2026-12-17 (5 documents saved; access_check: access proof sample).

### PUC Interchange filed document (PDF)

Address: https://interchange.puc.texas.gov/Documents/55826_50_1427514.PDF

Read: 470 saved documents, 3 items listed as read in the run's answers, a test read of 577,673 bytes. Saved copy: scopes/us-tx/work/access/puc-interchange-document.pdf.
Worked through: a harvester script (470 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-17 (route curl); a harvester script worked on 2026-12-17 (470 documents saved; access_check: access proof sample).

### Texas Comptroller Chapter 313 school district value limitation agreements (all applications since 2002)

Address: https://comptroller.texas.gov/economy/development/prop-tax/ch313/agreement-docs.php

Read: 5 saved documents, 8 items listed as read in the run's answers, a test read of 301,196 bytes. Saved copy: scopes/us-tx/work/access/comptroller-ch313.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-17 (route curl); a harvester script worked on 2026-12-17 (5 documents saved; access_check: access proof sample).

### Texas Comptroller JETI (Jobs, Energy, Technology and Innovation Act) agreements

Address: https://comptroller.texas.gov/economy/development/prop-tax/jeti/current-agreements.php

Read: 5 saved documents, 6 items listed as read in the run's answers, a test read of 90,009 bytes. Saved copy: scopes/us-tx/work/access/comptroller-jeti.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-17 (route curl); a harvester script worked on 2026-12-17 (5 documents saved; access_check: access proof sample).

### County commissioners court agenda centers (Ector, Taylor, Cameron and the counties listed in harvest_local.py NOT_POSTED)

Address: https://www.ectorcountytx.gov/AgendaCenter

Read: 161 saved documents, 108 items listed as read in the run's answers, a test read of 194,936 bytes. Saved copy: scopes/us-tx/work/access/local-county-agendas.txt.
Worked through: a harvester script (161 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (403 to a plain request; not yet tried with Chrome render); the fetch ladder worked on 2026-12-17 (route curl); the site's own data call failed on 2026-12-10 (Legistar web API answers Access Denied to a plain request for every county client tried (bexar, hays, williamson, travis, harris, dallas)); a harvester script worked on 2026-12-10 (12 files listed since 2024; scanned files read by OCR); a harvester script worked on 2026-12-10 (78 agenda and minutes PDFs listed since 2024); a harvester script partly worked on 2026-12-10 (Agendas are web pages per meeting, not PDFs, so the file reader found none; listed for a person); a harvester script worked on 2026-12-17 (161 documents saved; access_check: access proof sample).

### ERCOT Generator Interconnection Status (GIS) monthly report

Address: https://www.ercot.com/misapp/GetReports.do?reportTypeId=15933

Read: 8 saved documents, 3 items listed as read in the run's answers, a test read of 105,925 bytes. Saved copy: scopes/us-tx/work/access/queues-ercot.txt.
Worked through: a harvester script (8 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (Page loaded (141 KB); the monthly GIS report listing is at misapp/GetReports.do?reportTypeId=15933 and is read by the ERCOT reader in pull_queues.py); the fetch ladder worked on 2026-12-17 (route curl); a harvester script worked on 2026-12-17 (8 documents saved; access_check: access proof sample).

### SPP generator interconnection active queue (Texas panhandle, Southwestern Public Service)

Address: https://opsportal.spp.org/Studies/GIActive

Read: 5 saved documents, 3 items listed as read in the run's answers, a test read of 838,332 bytes. Saved copy: scopes/us-tx/work/access/queues-spp.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-17 (route curl); a harvester script worked on 2026-12-17 (5 documents saved; access_check: access proof sample).

### MISO generator interconnection queue (Entergy Texas, southeast Texas)

Address: https://www.misoenergy.org/planning/resource-utilization/GI_Queue/gi-interactive-queue/

Read: 5 saved documents, 1 items listed as read in the run's answers, a test read of 2,399,765 bytes. Saved copy: scopes/us-tx/work/access/queues-miso.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-11 (1 items listed as read in the run's answers); the fetch ladder worked on 2026-12-17 (route curl); a harvester script worked on 2026-12-17 (5 documents saved; access_check: access proof sample).

### El Paso Electric active generator interconnection queue (PDF, no reader)

Address: https://www.epelectric.com/el-paso-electric/uploads/epes-interconnection-queue-active.pdf

Read: 7 saved documents, 1 items listed as read in the run's answers, a test read of 204,701 bytes. Saved copy: scopes/us-tx/work/access/queues-epe.pdf.
Worked through: a harvester script (7 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-17 (route curl); another form of the address worked on 2026-12-10 (Found on epelectric.com/company/generator-interconnection; PDF downloaded, lists gas requests Q26-LG-3-26-4, Q26-LG-3-30 and Q26-LG-3-31); a harvester script worked on 2026-12-17 (7 documents saved; access_check: access proof sample); a search for the document failed on 2026-12-10 (The address a web search returned answers 404).

### Resource plans and system assessments of Texas planners

Address: https://www.ercot.com/gridinfo/resource

Read: 5 saved documents, 4 items listed as read in the run's answers, a test read of 143,525 bytes. Saved copy: scopes/us-tx/work/access/irp-plans.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-17 (route curl); a harvester script worked on 2026-12-17 (5 documents saved; access_check: access proof sample).

### Texas Press Association public notice search (newspaper legal notices, including TCEQ air permit notices)

Address: https://www.texaspublicnotices.com/Search.aspx

Read: 1 saved documents, 4 items listed as read in the run's answers, a test read of 835,456 bytes. Saved copy: scopes/us-tx/work/access/texas-newspaper-notices.txt.
Worked through: a harvester script (1 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-18 (route curl); a harvester script worked on 2026-12-18 (1 documents saved; access_check: access proof sample).

### EPA RACT/BACT/LAER Clearinghouse (control technology records for issued permits)

Address: https://cdxoarapps.epa.gov/oar-rblc/

Read: 35 saved documents, 2 items listed as read in the run's answers, a test read of 738 bytes. Saved copy: scopes/us-tx/work/access/epa-rblc.txt.
Worked through: a harvester script (35 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-18 (route curl); a harvester script worked on 2026-12-18 (35 documents saved; access_check: access proof sample).

### EPA permit hub and Region 6 Clean Air Act permit pages

Address: https://www.epa.gov/caa-permitting/operating-permit-timeline-texas

Read: 2 saved documents, 2 items listed as read in the run's answers, a test read of 72,564 bytes. Saved copy: scopes/us-tx/work/access/epa-region6-permits.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-18 (route curl); a harvester script worked on 2026-12-18 (2 documents saved; access_check: access proof sample).

### TCEQ commissioners' agendas and State Office of Administrative Hearings contested permit dockets

Address: https://www.tceq.texas.gov/agency/decisions/agendas

Read: 2 saved documents, 3 items listed as read in the run's answers, a test read of 57,020 bytes. Saved copy: scopes/us-tx/work/access/soah-dockets.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-18 (route curl); a harvester script worked on 2026-12-18 (2 documents saved; access_check: access proof sample).

## Opened only in part

### TCEQ Records Online (document images by RN, permit number or name)

Address: https://records.tceq.texas.gov/cs/idcplg?IdcService=TCEQ_SEARCH

Read: 5 items listed as read in the run's answers, a test read of 7,303 bytes.
Routes tried: the fetch ladder failed on 2026-12-17 (status 522); the fetch ladder failed on 2026-12-17 (HTTP 522); a Wayback copy worked on 2026-12-17 (1 saved copies); a search for the document failed (agent gave up: blocked: Records Online is down in the cyber incident); a search for the document failed (agent gave up: blocked: TCEQ sites were down after the 10 December 2026 cyber incident. No saved copy exists. Not marked dead. A person can retry or file a records request); a search for the document failed (agent gave up: blocked: Agency site down after a cyber incident on December 10, 2026. A records request would be needed); a search for the document failed (agent gave up: blocked: TCEQ sites down on 2026-12-10 per the brief. Not opened); a search for the document failed (agent gave up: blocked: The agency's Records Online site was down after a cyber incident on December 10, 2026. Not dead. A person can file a records request later); a search for the document failed (agent gave up: blocked: The Commission's records site was down on December 10, 2026 after a cyber incident. The link is kept. A person can request the record. A saved copy is already staged); a search for the document failed (agent gave up: blocked: Agency site down on December 10, 2026. Tried fetch.py and Wayback lookup with no copy. Not dead. A records request for permit 178987 would open it); a search for the document failed (agent gave up: blocked: TCEQ down December 10, 2026. No Wayback copy found. Kept in the database); a search for the document failed (agent gave up: blocked: Texas environmental agency sites were down on December 10, 2026); a search for the document failed (agent gave up: blocked: State records site down on December 10, 2026 and no saved copy exists); a search for the document failed (agent gave up: blocked: TCEQ down December 10, 2026. Replaced with commission letters); a search for the document failed (agent gave up: blocked: Same outage and no saved copy found. A records request can be filed for document ID 9958811); a search for the document failed (agent gave up: blocked: No response from the live site, and the web archive had no snapshot of the address); a search for the document failed (agent gave up: blocked: Agency site down; no Wayback snapshot via the availability API); a search for the document failed (agent gave up: blocked: Agency records site down December 10, 2026. No saved copy); a search for the document failed (agent gave up: dead: Live page gone. The state's sites were down on December 10, 2026. The saved copy is cited instead); a search for the document failed (agent gave up: blocked: Agency records site down on December 10, 2026. Kept in the database. Replaced by the permit copy above); a search for the document failed (agent gave up: blocked: TCEQ down; Wayback availability check returned no snapshot); a search for the document failed (agent gave up: blocked: Same); a search for the document failed (agent gave up: blocked: TCEQ down in cyber incident. Wayback availability lookup returned no snapshot. Existing link kept); a search for the document failed (agent gave up: blocked: TCEQ sites down after the December 10, 2026 cyber incident; no Wayback copy was tried beyond the verifier lookup); a search for the document failed (agent gave up: blocked: TCEQ was down after its December 10, 2026 cyber incident. No Wayback copy of this exact address was checked beyond the verifier's fallback. A person can request the document from TCEQ with a records request); a search for the document failed (agent gave up: blocked: The agency's records site was down on December 10, 2026. No saved copy and no replacement found. A person can search the agency records for RN112163985); a search for the document failed (agent gave up: blocked: agency offline; Wayback lookup returned no snapshot; verifier run did not finish); a search for the document failed (agent gave up: blocked: Texas environmental agency sites were down in a declared cyber incident on December 10, 2026. No saved copy exists. The link is kept in the database); a search for the document failed (agent gave up: blocked: Existing link not reached because TCEQ was down; not marked dead); a search for the document failed (agent gave up: blocked: State records site was down on 2026-12-10. The live supabase copy of the same permit review was used instead); a search for the document failed (agent gave up: blocked: The agency sites were down on December 10, 2026); a search for the document failed (agent gave up: blocked: The investigation report cited by the notice; no response and no Wayback snapshot); a search for the document failed (agent gave up: blocked: No response during the TCEQ outage. No Wayback snapshot. Other dID links gave the same result in the Wayback lookup); a search for the document failed (agent gave up: blocked: The agency's records site was down on December 10, 2026. The replacement sources above carry the values. The location source and the 2027 start year are covered by the news sources; location was not reopened); a search for the document failed (agent gave up: blocked: Agency sites were down December 10, 2026); a search for the document failed (agent gave up: blocked: Texas agency sites were down on 10 December 2026. Not marked dead. A records request by a person is the route); a search for the document failed (agent gave up: blocked: Texas Commission on Environmental Quality was down on December 10, 2026. Not retried through Wayback within budget. Replaced by the application links); a search for the document failed (agent gave up: blocked: The Texas environmental agency's own sites were down on December 10, 2026 after a reported cyber incident, and the verifier run on this address did not return. The address is kept in the database and is not dropped. A saved copy was already attached in the earlier staging, and a person can file a records request with the agency for the document); a search for the document failed (agent gave up: blocked: The state records system was down on December 10, 2026 after a cyber incident. Not marked dead. A person can request the withdrawal letter from the state); a search for the document failed (agent gave up: blocked: The agency site was down on December 10, 2026 after a cyber incident. Not marked dead. A person can file a records request); a search for the document failed (agent gave up: blocked: Wayback availability lookup returned no snapshot; site down December 10, 2026); a search for the document failed (agent gave up: blocked: Agency records site was down. Kept in the database); a search for the document failed (agent gave up: blocked: Not read. Agency records site down. Kept in the database); a search for the document failed (agent gave up: blocked: No response and no Wayback snapshot through the verifier on December 10, 2026; the agency sites were down); a search for the document failed (agent gave up: blocked: TCEQ down on December 10, 2026. fetch.py and the verifier timed out. Wayback availability returned no snapshot. Retry when TCEQ returns); a search for the document failed (agent gave up: blocked: Same as above); a search for the document failed (agent gave up: blocked: No Wayback copy; TCEQ down on 2026-12-10); a search for the document failed (agent gave up: blocked: Records Online timed out because of the Commission's December 10, 2026 cyber incident; no Wayback copy; replacement sources given above. Not marked dead); a search for the document failed (agent gave up: blocked: The Commission's own site was down on December 10, 2026 after a cyber incident. The public storage copy of the same letter at the permit file address above is cited instead and is a saved copy. A person can request the record from the Commission); a search for the document failed (agent gave up: blocked: Agency site down December 10, 2026. No Wayback copy); a search for the document failed (agent gave up: blocked: State site down because of the December 10, 2026 cyber incident. Not retried; replaced by the public copy of the draft permit); a search for the document failed (agent gave up: blocked: TCEQ down on 2026-12-10. Wayback availability lookup returned no snapshot); a search for the document failed (agent gave up: blocked: Agency records site down December 10, 2026. No saved copy found. Replacements given); a search for the document failed (agent gave up: blocked: The TCEQ Records Online links in the database all returned no response on 10 December 2026, the day TCEQ reported a cyber incident. The Internet Archive was also offline for the snapshot lookup, so no saved copy was reached); a search for the document failed (agent gave up: blocked: The agency's records site was down in a cyber incident on December 10, 2026. Not marked dead. The same review is cited at a public storage copy above); a search for the document failed (agent gave up: blocked: TCEQ sites were down in a cyber incident on December 10, 2026. A replacement mirror was cited instead); a search for the document failed (agent gave up: blocked: Agency site down December 10, 2026 after a cyber incident. Not marked dead); a search for the document failed (agent gave up: blocked: The agency's sites were down on December 10, 2026 after a cyber incident. A web archive lookup was not run for this address. A person can request the file when the site returns); a search for the document failed (agent gave up: blocked: The Commission's records site was down on December 10, 2026 after a cyber incident. The link is kept. No saved copy exists in the Wayback Machine for this address, checked through the availability index. A person can request the record from the Commission); a search for the document failed (agent gave up: blocked: Agency site down December 10, 2026. Not marked dead); a search for the document failed (agent gave up: blocked: State records site down on 2026-12-10. The same review is read from the supabase copy); a search for the document failed (agent gave up: blocked: No response; no Wayback snapshot via the verifier; the agency sites were down on December 10, 2026); a search for the document failed (agent gave up: blocked: Tried fetch.py, which returned HTTP 000, and a Wayback lookup, which has no snapshot. TCEQ Records Online is down in the cyber incident. A person opens it when it returns); a search for the document failed (agent gave up: blocked: fetch.py returned status 000 once; also tried 10110009; no Wayback snapshot for either address); a search for the document failed (agent gave up: blocked: fetch.py returned status 000 once; also tried 8664904; no Wayback snapshot for either address); a search for the document failed (agent gave up: blocked: Records Online down; fetch.py status 000 and the verifier found no Wayback copy. One check only); a search for the document failed (agent gave up: blocked: Timed out; Wayback lookup returned 429 and the CDX had no entry. Human wall); a search for the document partly worked on 2026-12-10 (A web search returns stable dID document addresses for standard permit registrations; opening them needs the site back).
What a person must do: TCEQ declared a cyber incident on 2026-12-10. On 2026-12-17 its main site and pending lists were back, but this host still answered 522 (connection timed out) to every route tried: fetch ladder, Chrome render, host variants and Wayback. The batch uses the Central Registry open data on data.texas.gov and saved copies instead. When this host answers, rerun scopes/us-tx/harvest_permits.py; until then a person calls the regional office or the main line, 512-239-1000, for any plant whose air permit is only on this system (list in scopes/us-tx/tceq_call_list.md).

### cited page on tceq.texas.gov

Address: https://tceq.texas.gov/

Read: nothing counted.
Routes tried: the fetch ladder partly worked on 2026-12-10 (Answers 200 but the page is a temporary homepage about a cyber incident; no permit pages are linked); a full Chrome page load partly worked on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 200, TCEQ temporary homepage about the cyber incident); another form of the address failed on 2026-12-10 (Bare host did not connect); the site's own data call failed on 2026-12-14 (tceq.texas.gov/rss gave 404); a Wayback copy partly worked on 2026-12-14 (Wayback copy of 2026-12-11 19:34 loads and passes url_verifier: https://web.archive.org/web/20261211193409/https://www.tceq.texas.gov/ . It shows the same temporary homepage); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (https://www.tceq.texas.gov/ answers 200 with the temporary incident homepage; no permit pages).

## Could not open

### TCEQ Central Registry public search (RN and customer number, www15.tceq.texas.gov/crpub)

Address: https://www15.tceq.texas.gov/crpub/

Read: 2 items listed as read in the run's answers, a test read of 7,292 bytes.
Routes tried: the fetch ladder failed on 2026-12-17 (status 522); the fetch ladder failed on 2026-12-17 (HTTP 522); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: the browser showed only its own connection error page, no status); another form of the address failed on 2026-12-14 (https gave no answer, http gave 522, bare tceq.texas.gov gave no answer or redirected to the dead https address); the site's own data call partly worked on 2026-12-14 (The search page itself did not answer (fuseaction=regent.main, no response). The publisher's open data JSON on data.texas.gov (dataset msah-s2rv) answered with registry rows: RN, site, county, customer, program number); a harvester script partly worked on 2026-12-14 (scopes/us-tx/harvest_permits.py reads the Central Registry open data instead of this search; its 2026-12-10 run wrote the RN table. The portal itself was not read); a Wayback copy partly worked on 2026-12-14 (Wayback copy of 2026-12-01 00:04 loads and passes url_verifier: https://web.archive.org/web/20261201000449/https://www15.tceq.texas.gov/crpub/ . It is citable but is only the search form, not any entity record); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (data.texas.gov Central Registry open data answers with the same registry fields; it is not the search page or its detail records); a search for the document failed (agent gave up: blocked: TCEQ down; fetch and verifier failed, no Wayback copy); a search for the document failed (agent gave up: blocked: TCEQ was down after its December 10, 2026 cyber incident. The page fetch gave HTTP 000 and no Wayback copy exists for the exact address. A person can file a TCEQ records request or retry when the site returns); a search for the document failed (agent gave up: blocked: Verifier got no response and no Wayback copy; TCEQ down since the December 10, 2026 cyber incident. Record request route: TCEQ Central Registry); a search for the document failed (agent gave up: blocked: No response during the TCEQ incident; verifier found no Wayback copy); a search for the document failed (agent gave up: blocked: TCEQ down after the 2026-12-10 cyber incident, no Wayback copy. Open data used); a search for the document failed (agent gave up: blocked: TCEQ site down after the December 10, 2026 cyber incident. No Wayback snapshot found. The registry open data was used instead. A person can retry the TCEQ page after the site returns); a search for the document failed (agent gave up: blocked: Agency site down after the cyber incident; no Wayback copy found); a search for the document failed (agent gave up: blocked: TCEQ was down after its December 10, 2026 cyber incident. The fetch ladder returned HTTP 000 and no Wayback copy exists. The harvest names RN105295927 by name and county match for East Texas Electric Cooperative; not confirmed, so not staged in Notes); a search for the document failed (agent gave up: blocked: TCEQ down after cyber incident 2026-12-10; no Wayback copy found. Open data used); a search for the document failed (agent gave up: blocked: TCEQ cyber incident; fetch.py gave no page and no Wayback copy exists. Records request can be filed with TCEQ); a search for the document failed (agent gave up: blocked: TCEQ site down after the December 10, 2026 cyber incident. Direct fetch failed and no Wayback snapshot exists. Not marked dead; the open data covers the same record); a search for the document failed (agent gave up: blocked: TCEQ down since the December 10 cyber incident. Verifier got no connection and no Wayback snapshot. A person can open it later); a search for the document failed (agent gave up: blocked: TCEQ sites were down after the cyber incident of 2026-12-10. Open data used instead); a search for the document failed (agent gave up: blocked: TCEQ down after the cyber incident; fetch.py and the verifier both failed and no Wayback copy exists); a search for the document failed (agent gave up: blocked: TCEQ was down on 2026-12-10 and no Wayback copy exists. Not marked dead); a search for the document failed (agent gave up: blocked: TCEQ down after the December 10, 2026 cyber incident; no Wayback copy. Not dead. Used open data instead); a search for the document failed (agent gave up: blocked: TCEQ site down December 10, 2026; no Wayback snapshot. Open data used); a search for the document failed (agent gave up: blocked: TCEQ down after cyber incident 2026-12-10; fetch ladder and Wayback lookup found no copy. Open data used instead. A person can read this page once TCEQ is back); a search for the document failed (agent gave up: blocked: HTTP 000, TCEQ down after cyber incident, no Wayback copy. Not marked dead); a search for the document failed (agent gave up: blocked: TCEQ down after cyber incident); a search for the document failed (agent gave up: blocked: TCEQ site down after the 2026-12-10 cyber incident. Fetch ladder returned no response and Wayback has no snapshot. Not marked dead. State open data used instead); a search for the document failed (agent gave up: blocked: TCEQ site down after the 2026-12-10 cyber incident; no Wayback copy; used open data instead); a search for the document failed (agent gave up: blocked: The Texas Commission on Environmental Quality site was down after its December 10, 2026 incident and no Wayback copy exists. Not marked dead. The same record was read from the open data copy on data.texas.gov instead); a search for the document failed (agent gave up: blocked: TCEQ down after the December 10, 2026 incident; verifier found no Wayback copy; used the open data instead); a search for the document failed (agent gave up: blocked: TCEQ site down after the December 10, 2026 cyber incident; fetch ladder failed and no Wayback snapshot exists. Used the open data copy instead. Not marked dead); a search for the document failed (agent gave up: blocked: TCEQ down after cyber incident; no Wayback snapshot found by the verifier); a search for the document failed (agent gave up: blocked: TCEQ cyber incident; no Wayback copy); a search for the document failed (agent gave up: blocked: Agency sites down after the December 10, 2026 incident. Fetch ladder failed with HTTP 000 and the Wayback lookup found no copy. Not dead; the open data was used instead); a search for the document failed (agent gave up: blocked: Agency site down December 10, 2026. No Wayback copy. Used open data); a search for the document failed (agent gave up: blocked: No response (HTTP 000) and no saved copy. The agency's sites were down); a search for the document failed (agent gave up: blocked: TCEQ sites down after the 10 December 2026 cyber incident; open data used instead); a search for the document failed (agent gave up: blocked: TCEQ down on 2026-12-10, fetch ladder returned no response and no Wayback copy); a search for the document failed (agent gave up: blocked: No response on December 10, 2026 during the TCEQ outage. Tried fetch.py and the Wayback lookup. No saved copy); a search for the document failed (agent gave up: blocked: HTTP 000, agency site down, no Wayback copy); a search for the document failed (agent gave up: blocked: fetch.py returned status 000; harvested permit index gives the 2025-10-10 date); a search for the document failed (agent gave up: blocked: No response on 10 December 2026 through fetch.py); a search for the document failed (agent gave up: blocked: TCEQ down on 2026-12-10. Wayback availability lookup returned no snapshot. Not marked dead).
Archives: a Wayback copy partial (Wayback copy of 2026-12-01 00:04 loads and passes url_verifier: https://web.archive.org/web/20261201000449/https://www15.tceq.texas.gov/crpub/ . It is citable but is only the search form, not any entity record.); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: data.texas.gov Central Registry open data answers with the same registry fields; it is not the search page or its detail records..
Every route that applies has been tried.
What a person must do: TCEQ declared a cyber incident on 2026-12-10. On 2026-12-17 its main site and pending lists were back, but this host still answered 522 (connection timed out) to every route tried: fetch ladder, Chrome render, host variants and Wayback. The batch uses the Central Registry open data on data.texas.gov and saved copies instead. When this host answers, rerun scopes/us-tx/harvest_permits.py; until then a person calls the regional office or the main line, 512-239-1000, for any plant whose air permit is only on this system (list in scopes/us-tx/tceq_call_list.md).

### TCEQ Air Permits online (NSR permit and standard permit search, www2.tceq.texas.gov/airperm)

Address: https://www2.tceq.texas.gov/airperm/index.cfm

Read: 1 items listed as read in the run's answers, a test read of 7,287 bytes.
Routes tried: the fetch ladder failed on 2026-12-17 (status 522); the fetch ladder failed on 2026-12-17 (HTTP 522); a full Chrome page load failed on 2026-12-22 (Loaded in a real Chrome on 2026-12-22. The server answers, but the search page reads 'We're sorry, but that page does not exist', so no search form loads); another form of the address failed on 2026-12-14 (https gave no answer, http gave 522, bare tceq.texas.gov gave no answer or redirected to the dead https address); the site's own data call failed on 2026-12-14 (fuseaction=airpermits.project_report gave no response. The open data JSON on data.texas.gov carries air permit numbers and status (program AIRNSR) but not this portal's project records); a harvester script partly worked on 2026-12-14 (scopes/us-tx/harvest_permits.py takes permit numbers from the open data and saved copies of the pending lists; it cannot search this portal while it is down); a Wayback copy partly worked on 2026-12-14 (Wayback copy of 2026-11-29 03:39 loads and passes url_verifier: https://web.archive.org/web/20261129033903/https://www2.tceq.texas.gov/airperm/index.cfm . Citable, but only the search form); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (data.texas.gov Central Registry open data lists AIRNSR permit numbers and their status; no permit documents or project records); a search for the document failed (agent gave up: blocked: Fetch ladder status 000; Wayback has no copy).
Archives: a Wayback copy partial (Wayback copy of 2026-11-29 03:39 loads and passes url_verifier: https://web.archive.org/web/20261129033903/https://www2.tceq.texas.gov/airperm/index.cfm . Citable, but only the search form.); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: data.texas.gov Central Registry open data lists AIRNSR permit numbers and their status; no permit documents or project records..
Every route that applies has been tried.
What a person must do: TCEQ declared a cyber incident on 2026-12-10. On 2026-12-17 its main site and pending lists were back, but this host still answered 522 (connection timed out) to every route tried: fetch ladder, Chrome render, host variants and Wayback. The batch uses the Central Registry open data on data.texas.gov and saved copies instead. When this host answers, rerun scopes/us-tx/harvest_permits.py; until then a person calls the regional office or the main line, 512-239-1000, for any plant whose air permit is only on this system (list in scopes/us-tx/tceq_call_list.md).

### cited page on calpine.com

Address: https://www.calpine.com/About-Us/News/CALPINE-AFFIRMS-AMBITIOUS-TEXAS-POWER-DEVELOPMENT-PROGRAM

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 Page not found - Calpine); another form of the address failed on 2026-12-14 (http, https, with and without www all gave 404); the site's own data call worked on 2026-12-14 (Calpine's post sitemap lists the release at a new address, https://www.calpine.com/calpine-affirms-ambitious-texas-power-development-program/ (also reached by ?p=3516). It answers 200 and passes url_verifier for Freestone and 425); a Wayback copy worked on 2026-12-17 (21 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document worked on 2026-12-14 (Same release, live: https://www.calpine.com/calpine-affirms-ambitious-texas-power-development-program/); a search for the document failed (agent gave up: dead: Listed as gone in the brief. Replaced by the EIA table; Power Engineering carries the same release content).
Archives: a Wayback copy ok (21 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Same release, live: https://www.calpine.com/calpine-affirms-ambitious-texas-power-development-program/.
Every route that applies has been tried.

### cited page on calpine.com

Address: https://www.calpine.com/hidalgo-energy-center

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 Page not found - Calpine); another form of the address failed on 2026-12-14 (http, https, with and without www all gave 404); the site's own data call failed on 2026-12-14 (None of Calpine's sitemaps lists a Hidalgo page); a Wayback copy worked on 2026-12-17 (81 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document failed on 2026-12-14 (Web search found no second copy of Calpine's plant page; the mirror host dnnt93026-sandbox2.evoqondemand.com answered 503. Third party profiles in the results are different documents); a search for the document failed (agent gave up: dead: Live page returns 404; Wayback copy exists at web.archive.org/web/20240805032136/https://www.calpine.com/hidalgo-energy-center).
Archives: a Wayback copy ok (81 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Web search found no second copy of Calpine's plant page; the mirror host dnnt93026-sandbox2.evoqondemand.com answered 503. Third party profiles in the results are different documents..
Every route that applies has been tried.

### cited page on calpine.com

Address: https://www.calpine.com/operations/power-operations/plant-locations/CorpusChristi

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 Page not found - Calpine); another form of the address failed on 2026-12-14 (http, https, with and without www all gave 404); the site's own data call failed on 2026-12-14 (None of Calpine's sitemaps lists a Corpus Christi page); a Wayback copy worked on 2026-12-17 (68 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document failed on 2026-12-14 (Web search found no second copy of Calpine's plant page; the mirror host dnnt93026-sandbox2.evoqondemand.com answered 503. Third party profiles in the results are different documents); a search for the document failed (agent gave up: dead: Live page returns 404. Saved copy from July 2024 loads and names the plant).
Archives: a Wayback copy ok (68 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Web search found no second copy of Calpine's plant page; the mirror host dnnt93026-sandbox2.evoqondemand.com answered 503. Third party profiles in the results are different documents..
Every route that applies has been tried.

### cited page on ci.pecos.tx.us

Address: https://www.ci.pecos.tx.us/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 000); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: the browser showed only its own connection error page, no status); another form of the address failed on 2026-12-14 (ci.pecos.tx.us with and without www, http and https, gave no answer); the site's own data call failed on 2026-12-14 (sitemap.xml gave no answer); a Wayback copy failed on 2026-12-14 (Availability and CDX lookups for the exact address found no saved copy); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document failed on 2026-12-14 (Web search found no copy of the city home page; the news and summary pages it listed are different documents); a search for the document failed (agent gave up: blocked: No connection from the ladder).
Archives: a Wayback copy fail (Availability and CDX lookups for the exact address found no saved copy.); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Web search found no copy of the city home page; the news and summary pages it listed are different documents..
Every route that applies has been tried.

### cited page on cleco.com

Address: https://www.cleco.com/about/generation-assets/unregulated-facilities/cottonwood

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: the fetch ladder ended at a 404 Page for this address); another form of the address failed on 2026-12-14 (curl got 403 on http and https, with and without www; bare host redirected to the home page); the site's own data call failed on 2026-12-14 (sitemap.xml gave 403 to curl); a Wayback copy worked on 2026-12-17 (7 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document failed on 2026-12-14 (Web search also lists a regulated-facilities/cottonwood address; it gave 404 too. The April 2024 Wayback copy already recorded is the copy that exists); a search for the document failed (agent gave up: dead: Live page returns 404 after the fetch ladder. The Wayback copy from April 2024 shows the ownership sentence).
Archives: a Wayback copy ok (7 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Web search also lists a regulated-facilities/cottonwood address; it gave 404 too. The April 2024 Wayback copy already recorded is the copy that exists..
Every route that applies has been tried.

### cited page on cloudburstdc.com

Address: https://cloudburstdc.com/our-flagship/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 Page Not Found - CloudBurst Data Centers); another form of the address failed on 2026-12-14 (http, https, with and without www all gave 404); the site's own data call worked on 2026-12-14 (The site's page sitemap lists a replacement page, https://cloudburstdc.com/texas-flagship-campus/ (WordPress page API for the old slug was empty)); a Wayback copy worked on 2026-12-17 (12 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document worked on 2026-12-14 (Replacement page on the same site is live and passes url_verifier for CloudBurst and gas: https://cloudburstdc.com/texas-flagship-campus/ . Not the same page text); a search for the document failed (agent gave up: dead: The live address no longer opens. The saved copy from July 2025 was read and is listed below).
Archives: a Wayback copy ok (12 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Replacement page on the same site is live and passes url_verifier for CloudBurst and gas: https://cloudburstdc.com/texas-flagship-campus/ . Not the same page text..
Every route that applies has been tried.

### cited page on en.wikipedia.org

Address: https://en.wikipedia.org/wiki/Sand_Hill_Energy_Center

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404, no article of that name); another form of the address failed on 2026-12-14 (en.wikipedia.org gave 404 on http and https; www.en.wikipedia.org does not connect); the site's own data call failed on 2026-12-14 (Wikipedia's search API answered but lists no Sand Hill Energy Center article; it mentions the plant inside the Austin Energy article. The summary API gave 404); a Wayback copy failed on 2026-12-17 (no saved copy); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (Different document naming the plant: https://www.austinenergy.com/about/company-profile/electric-system/power-plants passes url_verifier for Sand Hill); a search for the document failed (agent gave up: dead: Guessed address, 404; not relied on).
Archives: a Wayback copy fail (no saved copy); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Different document naming the plant: https://www.austinenergy.com/about/company-profile/electric-system/power-plants passes url_verifier for Sand Hill..
Every route that applies has been tried.

### cited page on energyabundance.com

Address: https://www.energyabundance.com/data-city

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 Energy Abundance); another form of the address failed on 2026-12-14 (http, https, with and without www all gave 404); the site's own data call failed on 2026-12-14 (sitemap.xml and the WordPress page API both gave 404); a Wayback copy worked on 2026-12-17 (3 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (Not the same page. Press coverage of the Data City project opens: https://www.bisnow.com/news/national/data-center/hydrogen-powered-data-city-ai-megacampus-planned-in-texas-128626 (passes url_verifier for Data City and Laredo)); a search for the document failed (agent gave up: dead: The live address no longer opens. The saved copy from July 2025 was read and is listed below).
Archives: a Wayback copy ok (3 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Not the same page. Press coverage of the Data City project opens: https://www.bisnow.com/news/national/data-center/hydrogen-powered-data-city-ai-megacampus-planned-in-texas-128626 (passes url_verifier for Data City and Laredo)..
Every route that applies has been tried.

### cited page on georgetown.org

Address: https://georgetown.org/agendas/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: Chrome showed a privacy (certificate) error page); another form of the address failed on 2026-12-14 (https gave no answer; http gave 404, with and without www); the site's own data call failed on 2026-12-14 (Page API and sitemap.xml gave no answer); a Wayback copy worked on 2026-12-17 (1 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (Different page: https://georgetowntx.new.swagit.com/views/129 answers 200 (city meeting video index, not the agendas page)); a search for the document failed (agent gave up: dead: The old address no longer opens. A saved copy and the city's current meeting list are listed below).
Archives: a Wayback copy ok (1 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Different page: https://georgetowntx.new.swagit.com/views/129 answers 200 (city meeting video index, not the agendas page)..
Every route that applies has been tried.

### cited page on gisweb.tceq.texas.gov

Address: https://gisweb.tceq.texas.gov/LocationMapper/?marker=-100.392531,31.334289&level=13

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 522); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: the browser load timed out, nothing shown); another form of the address failed on 2026-12-14 (gisweb.tceq.texas.gov with and without www, http and https, gave no answer); the site's own data call failed on 2026-12-14 (The map server's ArcGIS services address gave no response); a Wayback copy partly worked on 2026-12-14 (Wayback copy of 2026-08-10 02:29 loads and passes url_verifier: https://web.archive.org/web/20260810022912/https://gisweb.tceq.texas.gov/LocationMapper/?marker=-100.392531,31.334289&level=13 . It is the map viewer shell; the marker comes from the address); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document worked on 2026-12-14 (The Dove Creek notice of receipt (NORI) PDF already in the Dove Creek shard source log opens and prints this exact map address with the marker -100.392531,31.334289); a search for the document failed (agent gave up: blocked: TCEQ sites were down on December 10, 2026. The same marker is printed in the notice above, which is used instead).
Archives: a Wayback copy partial (Wayback copy of 2026-08-10 02:29 loads and passes url_verifier: https://web.archive.org/web/20260810022912/https://gisweb.tceq.texas.gov/LocationMapper/?marker=-100.392531,31.334289&level=13 . It is the map viewer shell; the marker comes from the address.); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: The Dove Creek notice of receipt (NORI) PDF already in the Dove Creek shard source log opens and prints this exact map address with the marker -100.392531,31.334289..
Every route that applies has been tried.

### cited page on gisweb.tceq.texas.gov

Address: https://gisweb.tceq.texas.gov/LocationMapper/?marker=-97.082333,32.251225&level=13

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 522); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: the browser load timed out, nothing shown); another form of the address failed on 2026-12-14 (gisweb.tceq.texas.gov with and without www, http and https, gave no answer); the site's own data call failed on 2026-12-14 (The map server's ArcGIS services address gave no response); a Wayback copy failed on 2026-12-14 (Availability lookup for the exact address found no saved copy); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document failed on 2026-12-14 (The Grandview public hearing notice on noticeregistry.com opens but does not print these coordinates; no other copy found); a search for the document failed (agent gave up: blocked: Commission site down on December 10, 2026).
Archives: a Wayback copy fail (Availability lookup for the exact address found no saved copy.); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: The Grandview public hearing notice on noticeregistry.com opens but does not print these coordinates; no other copy found..
Every route that applies has been tried.

### cited page on houston.org

Address: https://www.houston.org/news/calpine-selected-advance-major-carbon-capture-project-baytown-facility-0

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 for the address ending in -0); another form of the address failed on 2026-12-14 (curl got 403 on every host and scheme form); the site's own data call failed on 2026-12-14 (WordPress post search gave 404, RSS feed gave 403); a Wayback copy worked on 2026-12-17 (6 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document worked on 2026-12-14 (Same article, live, without the -0 suffix: https://houston.org/news/calpine-selected-advance-major-carbon-capture-project-baytown-facility . Passes url_verifier for Baytown and Calpine (needs the browser clearance)); a search for the document failed (agent gave up: dead: Existing link; kept in the database, replaced by the two links above. Brief says saved copy lacks the value).
Archives: a Wayback copy ok (6 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Same article, live, without the -0 suffix: https://houston.org/news/calpine-selected-advance-major-carbon-capture-project-baytown-facility . Passes url_verifier for Baytown and Calpine (needs the browser clearance)..
Every route that applies has been tried.

### cited page on lspower.com

Address: https://www.lspower.com/?p=19263

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 Page not found - LS Power); another form of the address failed on 2026-12-14 (http, https, with and without www all gave 404); the site's own data call failed on 2026-12-14 (WordPress post API for id 19263 gave 404; the feed address returns an ordinary HTML page); a Wayback copy failed on 2026-12-17 (no saved copy); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document failed on 2026-12-14 (Web search cannot tell what page 19263 was; no copy identified); a search for the document failed (agent gave up: dead: HTTP 404 on fetch.py and verifier, no Wayback snapshot found by verifier).
Archives: a Wayback copy fail (no saved copy); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Web search cannot tell what page 19263 was; no copy identified..
Every route that applies has been tried.

### cited page on mmexresources.com

Address: https://mmexresources.com/projects/low-carbon-natural-gas-power-generation-permian-basin-tx/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 Page Not Found - MMEX Resources); another form of the address failed on 2026-12-14 (http, https, with and without www all gave 404); the site's own data call failed on 2026-12-14 (WordPress page API for the slug was empty; the sitemap lists a different page, projects/trans-permian-energy); a Wayback copy worked on 2026-12-17 (8 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (Different document on the company's project: the SEC 10-Q https://www.sec.gov/Archives/edgar/data/1440799/000147793225001722/mmex_10q.htm opens and names Pecos); a search for the document failed (agent gave up: dead: Live page returns 404 on fetch.py. A Wayback snapshot exists and is cited).
Archives: a Wayback copy ok (8 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Different document on the company's project: the SEC 10-Q https://www.sec.gov/Archives/edgar/data/1440799/000147793225001722/mmex_10q.htm opens and names Pecos..
Every route that applies has been tried.

### cited page on netpower.com

Address: https://netpower.com/la-porte-test-facility/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 Page not found - Net Power); another form of the address failed on 2026-12-14 (http, https, with and without www all gave 404); the site's own data call failed on 2026-12-14 (WordPress page API for the slug was empty; sitemaps list no La Porte page); a Wayback copy worked on 2026-12-17 (24 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (Not the facility page. NET Power's own release on PR Newswire opens and passes url_verifier for La Porte: https://www.prnewswire.com/news-releases/net-power-delivers-electricity-to-grid-in-major-technological-breakthrough-301425894.html); a search for the document failed (agent gave up: dead: The live address no longer opens. The saved copy from March 2023 was read and is listed below. It shows the facility running but does not name the fuel).
Archives: a Wayback copy ok (24 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Not the facility page. NET Power's own release on PR Newswire opens and passes url_verifier for La Porte: https://www.prnewswire.com/news-releases/net-power-delivers-electricity-to-grid-in-major-technological-breakthrough-301425894.html.
Every route that applies has been tried.

### cited page on nuecesco.com

Address: https://www.nuecesco.com/county-government/commissioners-court/agendas

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 page titled Nueces County, TX); another form of the address failed on 2026-12-14 (403 to curl on every host and scheme form); the site's own data call failed on 2026-12-14 (sitemap.xml and wp-json gave 403); a Wayback copy failed on 2026-12-14 (Availability and CDX lookups for the exact address found no saved copy); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (Different document: https://www.kristv.com/news/local-news/in-your-neighborhood/corpus-christi/calallen/beacon-point-ai-massive-data-center-planned-for-nueces-county opens. No copy of the agenda list found); a search for the document failed (agent gave up: blocked: 404 on the address, 403 on the site; one ladder run with browser impersonation).
Archives: a Wayback copy fail (Availability and CDX lookups for the exact address found no saved copy.); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Different document: https://www.kristv.com/news/local-news/in-your-neighborhood/corpus-christi/calallen/beacon-point-ai-massive-data-center-planned-for-nueces-county opens. No copy of the agenda list found..
Every route that applies has been tried.

### cited page on pampadatacenter.com

Address: https://pampadatacenter.com/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 000); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: the browser showed only its own connection error page, no status); another form of the address failed on 2026-12-14 (with and without www, http and https, no answer); the site's own data call failed on 2026-12-14 (sitemap.xml gave no answer); a Wayback copy worked on 2026-12-17 (16 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document failed on 2026-12-14 (Web search found no copy of this site elsewhere. The Wayback copy already recorded is the one that exists); a search for the document failed (agent gave up: dead: Live page returned no connection; the verifier found the Wayback copy).
Archives: a Wayback copy ok (16 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: Web search found no copy of this site elsewhere. The Wayback copy already recorded is the one that exists..
Every route that applies has been tried.

### cited page on poolside.ai

Address: https://poolside.ai/blog/announcing-project-horizon

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 Not found - Poolside); another form of the address failed on 2026-12-14 (http, https, with and without www all gave 404); the site's own data call failed on 2026-12-14 (The sitemap lists no Project Horizon post; blog RSS gave 404); a Wayback copy worked on 2026-12-17 (16 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (A trade newsletter's account of the announcement opens: https://press.airstreet.com/p/poolside-launches-project-horizon-ai-compute (passes url_verifier for Horizon and Texas). Not the Poolside text); a search for the document failed (agent gave up: dead: Live page does not open. A Wayback snapshot exists and was used instead).
Archives: a Wayback copy ok (16 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: A trade newsletter's account of the announcement opens: https://press.airstreet.com/p/poolside-launches-project-horizon-ai-compute (passes url_verifier for Horizon and Texas). Not the Poolside text..
Every route that applies has been tried.

### cited page on totalenergies.com

Address: https://totalenergies.com/media/news/press-releases/united-states-totalenergies-acquires-15-gw-flexible-power-generation

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 410); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 410 Client error - TotalEnergies); another form of the address failed on 2026-12-14 (curl got 403 on http and https, with and without www); the site's own data call failed on 2026-12-14 (The site sitemap does not list this release; rss.xml gave 404); a Wayback copy worked on 2026-12-17 (13 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document worked on 2026-12-14 (The same press release is live at https://corporate.totalenergies.us/news/totalenergies-acquires-15-gw-flexible-power-generation-capacity-texas and passes url_verifier for 1.5 GW and Texas); a search for the document failed (agent gave up: dead: fetch.py reached HTTP 410 at the canonical address totalenergies.com/news/press-releases/united-states-totalenergies-acquires-15-gw-flexible-power-generation-capacity-texas. No Wayback snapshot found by the verifier. Replacement is the Business Wire copy).
Archives: a Wayback copy ok (13 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: The same press release is live at https://corporate.totalenergies.us/news/totalenergies-acquires-15-gw-flexible-power-generation-capacity-texas and passes url_verifier for 1.5 GW and Texas..
Every route that applies has been tried.

### cited page on totalenergies.com

Address: https://www.totalenergies.com/news/press-releases/united-states-totalenergies-acquires-15-gw-flexible-power-generation

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 404); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 404 Page not found - TotalEnergies); another form of the address failed on 2026-12-14 (curl got 403 on http and https, with and without www); the site's own data call failed on 2026-12-14 (The site sitemap does not list this release; rss.xml gave 404); a Wayback copy failed on 2026-12-17 (no saved copy); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document worked on 2026-12-14 (The same press release is live at https://corporate.totalenergies.us/news/totalenergies-acquires-15-gw-flexible-power-generation-capacity-texas and passes url_verifier for 1.5 GW and Texas); a search for the document failed (agent gave up: dead: HTTP 404, no Wayback snapshot found by the verifier. A saved copy is already staged per the brief).
Archives: a Wayback copy fail (no saved copy); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: The same press release is live at https://corporate.totalenergies.us/news/totalenergies-acquires-15-gw-flexible-power-generation-capacity-texas and passes url_verifier for 1.5 GW and Texas..
Every route that applies has been tried.

### cited page on totalenergies.com

Address: https://totalenergies.com/node/23071

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 410); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 410 Client error - TotalEnergies); another form of the address failed on 2026-12-14 (curl got 403 on http and https, with and without www); the site's own data call failed on 2026-12-14 (The site sitemap does not list this release; rss.xml gave 404); a Wayback copy failed on 2026-12-17 (no saved copy); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document worked on 2026-12-14 (The same press release is live at https://corporate.totalenergies.us/news/totalenergies-acquires-15-gw-flexible-power-generation-capacity-texas and passes url_verifier for 1.5 GW and Texas); a search for the document failed (agent gave up: dead: HTTP 410 live and no Wayback copy found by the verifier).
Archives: a Wayback copy fail (no saved copy); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: The same press release is live at https://corporate.totalenergies.us/news/totalenergies-acquires-15-gw-flexible-power-generation-capacity-texas and passes url_verifier for 1.5 GW and Texas..
Every route that applies has been tried.

### cited page on ukozvhzgrcnkcatjqfoo.supabase.co

Address: https://ukozvhzgrcnkcatjqfoo.supabase.co/storage/v1/object/public/03-08-other-permits/2026.05.14_MPH_Bastrop_Peaker_Plant_J0033_Application_08017a0e

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 400); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 400, object not found (NoSuchKey)); another form of the address failed on 2026-12-14 (http and https gave 400; a www form of the host does not connect); the site's own data call failed on 2026-12-14 (The storage list API gave 400); a Wayback copy worked on 2026-12-17 (1 saved copies); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document worked on 2026-12-14 (The J0033 application supplement for MPH Bastrop Peakers opens on the Comptroller site and passes url_verifier: https://assets.comptroller.texas.gov/open-data/jeti/J0033/J0033-mphbastrop-bastropisd-appsupp1.pdf); a search for the document failed (agent gave up: dead: Returned not found on fetch.py. The same tax application is cited at the comptroller address).
Archives: a Wayback copy ok (1 saved copies); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: The J0033 application supplement for MPH Bastrop Peakers opens on the Comptroller site and passes url_verifier: https://assets.comptroller.texas.gov/open-data/jeti/J0033/J0033-mphbastrop-bastropisd-appsupp1.pdf.
Every route that applies has been tried.

### cited page on webapi.legistar.com

Address: https://webapi.legistar.com/v1/bexar/matters

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-17 (HTTP 403); a full Chrome page load failed on 2026-12-14 (Loaded in a real Chrome on 2026-12-12 or 12-14: 403 Access Denied); another form of the address failed on 2026-12-14 (403 on http and https; the www form does not connect or only redirects); the site's own data call failed on 2026-12-14 (The events API on the same service also gave 403; bexar.legistar.com/Calendar.aspx says Invalid parameters); a Wayback copy failed on 2026-12-14 (Availability and CDX lookups for the exact address found no saved copy); archive.today failed on 2026-12-14 (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up); another copy of the document partly worked on 2026-12-14 (The county posts agendas on its own site, https://www.bexar.org/AgendaCenter , which answers 200. It is not the Legistar matters list); a search for the document failed (agent gave up: blocked: Access Denied for every name that is not a real Legistar client; those counties use other systems read by the second pass).
Archives: a Wayback copy fail (Availability and CDX lookups for the exact address found no saved copy.); archive.today fail (archive.ph/newest/ for this address returned a CAPTCHA page on 2026-12-12 (same 59 KB page for every address tried), so no saved copy could be looked up.).
Other copies looked for: The county posts agendas on its own site, https://www.bexar.org/AgendaCenter , which answers 200. It is not the Legistar matters list..
Every route that applies has been tried.
