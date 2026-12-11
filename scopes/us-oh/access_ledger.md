# Access ledger: us-oh

Written 2026-12-10 23:50:02. 20 sources are on the scope's list. 20 opened, 0 opened only in part, 2 could not be opened (0 of those still lack a route). 4 other cited pages load.

## Opened

### Ohio EPA eDocument Search, air permit documents (Hyland OnBase public portal)

Address: https://h14221.hylandcloudgov.com/PublicPortal/edochome.aspx

Read: 1088 saved documents, 4 items listed as read in the run's answers, a test read of 52,381 bytes. Saved copy: scopes/us-oh/work/access/epa-edoc-air.txt.
Worked through: a harvester script (1088 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (The older eDocument address answers an F5 visual captcha to curl and a 500 to Chrome); the fetch ladder worked on 2026-12-10 (route curl); another form of the address worked on 2026-12-10 (The portal's real host is the Hyland cloud address; it needs no sign-in and answers plain requests); a harvester script worked on 2026-12-10 (1088 documents saved; access_check: access proof sample).

### Ohio EPA eDocument permit document (PDF served by docid)

Address: https://h14221.hylandcloudgov.com/PublicPortal/ViewDocument.aspx?docid=4341788

Read: 6 saved documents, 2 items listed as read in the run's answers, a test read of 20,812,778 bytes. Saved copy: scopes/us-oh/work/access/epa-edoc-pdf.pdf.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### Ohio EPA public notice search (ebiz.epa.ohio.gov Notices)

Address: https://ebiz.epa.ohio.gov/Notices/noticeSearch.action

Read: 4 saved documents, 2 items listed as read in the run's answers, a test read of 155 bytes. Saved copy: scopes/us-oh/work/access/epa-public-notices.txt.
Worked through: the fetch ladder (OK).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the fetch ladder worked on 2026-12-10 (OK); a full Chrome page load failed on 2026-12-10 (Chrome lands on the same OHID sign-in page); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample); another copy of the document worked on 2026-12-10 (The draft for public comment rows in eDocument carry the same notices, so they are listed from there).
What a person must do: ebiz.epa.ohio.gov sends every visitor to an OHID sign-in (a person's account), so no script opens the notice search. The eDocument draft for public comment rows hold the same notices and the harvester lists them, so a person needs this only to see a notice that never reached eDocument: sign in with an OHID account and search air notices by county for the last six months.

### Ohio EPA Division of Air Pollution Control, issued air permits and permit-to-install information

Address: https://epa.ohio.gov/divisions-and-offices/air-pollution-control/permits-and-registrations/issued-permits

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 198,271 bytes. Saved copy: scopes/us-oh/work/access/epa-air-page.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).
What a person must do: epa.ohio.gov builds its pages with a script and the permit lists on it are only links to eDocument, which the harvester reads in full. A person needs this page only to ask a district office (Central, Northeast, Northwest, Southeast, Southwest, or the Cleveland, Toledo, Dayton, Akron, Canton and Hamilton County local air agencies) for a permit file that eDocument does not hold.

### EPA ECHO air facility search for Ohio (SIC 4911, 4931 and 7374)

Address: https://echodata.epa.gov/echo/air_rest_services.get_facilities?output=JSON&p_st=OH&p_sic=7374

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 247 bytes. Saved copy: scopes/us-oh/work/access/echo-oh.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the site's own data call worked on 2026-12-10 (The two-step get_facilities then get_qid route returns Ohio facilities with coordinates); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Public Utilities Commission and Power Siting Board Docketing Information System: cases by industry, purpose and status

Address: https://dis.puc.state.oh.us/CasesByIndustryPurposeStatus.aspx?indcode=EL&purpcode=BGN&status=OPEN

Read: 179 saved documents, 2 items listed as read in the run's answers, a test read of 245 bytes. Saved copy: scopes/us-oh/work/access/opsb-dis-cases.txt.
Worked through: the fetch ladder (OK).
Routes tried: the fetch ladder failed on 2026-12-10 (A plain request gets an F5 Request Rejected page of 245 bytes, and the ladder reports it as a 200 without moving to Chrome); the fetch ladder failed on 2026-12-10 (status 200); the fetch ladder worked on 2026-12-10 (OK); a full Chrome page load worked on 2026-12-10 (Fetch with --render opened the case record in Chrome and returned 146 KB of page); another form of the address failed on 2026-12-10 (dis.puc.ohio.gov did not connect at all from curl or Chrome (a timeout), so the older host name dis.puc.state.oh.us was used); a harvester script worked on 2026-12-10 (179 documents saved; access_check: access proof sample).
What a person must do: dis.puc.state.oh.us answers every plain request with an F5 'Request Rejected' page (245 bytes), and fetch.py's ladder reports that as a 200 and does not move on to Chrome, so access_check.py cannot prove it. scopes/us-oh/oh_dis.py reads it through a real Chrome that earns a clearance cookie and replays it (proven 2026-12-10: the case lists, case records and a 34 MB filing PDF). If the harvester fails twice, a person opens the case on the site in a normal browser, or reads the same case on the Power Siting Board's own page opsb.ohio.gov/cases/<case number>, which loads for any request.

### DIS case record and all filings (CaseRecord.aspx, link=DIVA)

Address: https://dis.puc.state.oh.us/CaseRecord.aspx?CaseNo=26-0361

Read: 5 saved documents, 2 items listed as read in the run's answers, a test read of 146,521 bytes. Saved copy: scopes/us-oh/work/access/dis-case-record.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route disk_cache); a full Chrome page load worked on 2026-12-10 (Chrome page load (fetch.py --render) returned the case page; plain requests and url_verifier.py get the bot defense page); a harvester script worked on 2026-12-10 (The all filings view of a case was read through the cookie replay, with each filing's date and document link); a harvester script worked on 2026-12-10 (5 documents saved; access_check: access proof sample).
What a person must do: dis.puc.state.oh.us answers every plain request with an F5 'Request Rejected' page (245 bytes), and fetch.py's ladder reports that as a 200 and does not move on to Chrome, so access_check.py cannot prove it. scopes/us-oh/oh_dis.py reads it through a real Chrome that earns a clearance cookie and replays it (proven 2026-12-10: the case lists, case records and a 34 MB filing PDF). If the harvester fails twice, a person opens the case on the site in a normal browser, or reads the same case on the Power Siting Board's own page opsb.ohio.gov/cases/<case number>, which loads for any request.

### DIS filing (DocumentRecord to ViewImage PDF)

Address: https://dis.puc.state.oh.us/DocumentRecord.aspx?DocID=1c6b7a0a-0000-0000-0000-000000000000

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 245 bytes. Saved copy: scopes/us-oh/work/access/dis-filing-pdf.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (url_verifier.py cannot read the DIS record or PDF, so no DIS address is cited; public bulletins carry the citations); the fetch ladder failed on 2026-12-10 (The ladder returns the reCAPTCHA page, not the PDF, so only the Chrome download route works); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (oh_dis.py Chrome download: read 20 filings (staff reports, orders, stipulation, in-service notices) as PDF text under batches/us-oh/work_scope/oh-records); a harvester script worked on 2026-12-10 (A filing PDF sits behind a reCAPTCHA; the harvester's own Chrome session downloaded a 34 MB PDF in about 18 seconds and three documents of case 26-0361-EL-BGN were read); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).
What a person must do: The filing PDF sits behind a reCAPTCHA that only the harvester's real Chrome session passes. If a download fails twice, a person opens the case on dis.puc.state.oh.us, picks the filing and saves the PDF; the Power Siting Board also posts its own case pages (opsb.ohio.gov/cases) with the application and staff report links.

### Ohio Power Siting Board cases pages and approvals

Address: https://opsb.ohio.gov/cases

Read: 4 saved documents, 2 items listed as read in the run's answers, a test read of 699,328 bytes. Saved copy: scopes/us-oh/work/access/opsb-site.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the fetch ladder failed on 2026-12-10 (HTTP 404); a full Chrome page load worked on 2026-12-10 (The cases page rendered through Chrome at 956 KB and lists a page per case with links to the commission's purpose lists); the site's own data call failed on 2026-12-10 (The case listing path returns a page saying no content found); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample); a Wayback copy failed on 2026-12-10 (no saved copy); a search for the document failed (agent gave up: dead: Brief says it no longer opens and has no saved copy. Replaced by the EPA page. Never delete the old link).

### Ohio Power Siting Board case page (one case)

Address: https://opsb.ohio.gov/cases/26-0361-el-bgn

Read: 4 saved documents, 2 items listed as read in the run's answers, a test read of 197,009 bytes. Saved copy: scopes/us-oh/work/access/opsb-case-page.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder partly worked on 2026-12-10 (Loads for any request but is a script shell; case facts come from the filings and PUCO bulletins); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### PUCO and OPSB news bulletins (GovDelivery)

Address: https://content.govdelivery.com/accounts/OHPUC/bulletins/4257dcc

Read: 4 saved documents, 6 items listed as read in the run's answers, a test read of 19,704 bytes. Saved copy: scopes/us-oh/work/access/puco-bulletins.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (Read the STY, Ashville and Fairfield, Neo hearing, Apollo and Socrates bulletins; all verified); the fetch ladder failed on 2026-12-10 (status 404); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### PJM interconnection queue (serial XML and cycle projects)

Address: https://www.pjm.com/pjmfiles/media/planning/queues-data/PlanningQueues.xml

Read: 4 saved documents, 6 items listed as read in the run's answers, a test read of 21,090,304 bytes. Saved copy: scopes/us-oh/work/access/pjm-queue.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the fetch ladder failed on 2026-12-10 (HTTP 404); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample); a search for the document failed (agent gave up: blocked: A form post; the verifier uses GET, so cycle 1 requests are cited from interconnection.fyi. The XML was read directly with the same post).

### PJM 2026 Long-Term Load Forecast Report

Address: https://www.pjm.com/-/media/DotCom/library/reports-notices/load-forecast/2026-load-report.pdf

Read: 4 saved documents, 4 items listed as read in the run's answers, a test read of 8,750,526 bytes. Saved copy: scopes/us-oh/work/access/pjm-load.pdf.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### PJM 2025 RTEP Ohio state report

Address: https://www.pjm.com/-/media/DotCom/library/reports-notices/state-specific-reports/2025/ohio.pdf

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 2,797,395 bytes. Saved copy: scopes/us-oh/work/access/pjm-rtep-ohio.pdf.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Duke Energy Kentucky 2024 resource plan case (Kentucky commission)

Address: https://psc.ky.gov/Case/ViewCaseFilings/2024-00197

Read: 4 saved documents, 1 items listed as read in the run's answers, a test read of 258,579 bytes. Saved copy: scopes/us-oh/work/access/duke-ky-irp.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Duke Energy Indiana 2024 resource plan (Indiana commission)

Address: https://in.gov/iurc/files/2024-dei-irp-executive-summary.pdf

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 10,856,560 bytes. Saved copy: scopes/us-oh/work/access/duke-in-irp.pdf.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### Buckeye Power resource planning presentation (Ohio Electric Cooperatives winter conference, February 2026)

Address: https://ohioec.org/sites/default/files/2026-02/Kevin_Resouce%20Planning_Winter_Conferece_26.pdf

Read: 4 saved documents, 2 items listed as read in the run's answers, a test read of 1,214,782 bytes. Saved copy: scopes/us-oh/work/access/buckeye-plan.pdf.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### American Municipal Power 2025 Annual Report (integrated resource planning)

Address: https://www.amppartners.org/wp-content/uploads/2026/07/AMP-2025-Annual-Report.pdf

Read: 4 saved documents, 3 items listed as read in the run's answers, a test read of 35,358 bytes. Saved copy: scopes/us-oh/work/access/amp-plan.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate, pdf_via_ladder); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

### City, township and county commissioner records (agendas, packets, minutes, zoning, development and tax agreements)

Address: https://newalbanyohio.org/natural-gas-power/

Read: 908 saved documents, 5 items listed as read in the run's answers, a test read of 830,145 bytes. Saved copy: scopes/us-oh/work/access/local-planning-records.txt.
Worked through: a harvester script (908 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder partly worked on 2026-12-10 (Meeting list loads; the document search is a form post. City news pages on hilliardohio.gov were read instead); the fetch ladder failed on 2026-12-10 (The domain is parked for sale; the real county site is pikecountyohcommissioners.gov); the fetch ladder partly worked on 2026-12-10 (A script-built page with no agenda files in its text); the fetch ladder partly worked on 2026-12-10 (Lists the members and a calendar of meeting days, with no agenda or minutes files); the fetch ladder partly worked on 2026-12-10 (A script-built archive page with no document links in the text); the fetch ladder failed on 2026-12-10 (Answers a 114-byte script redirect to every request); the fetch ladder failed on 2026-12-10 (The site answered a 502 gateway error on 2026-12-10); the fetch ladder failed on 2026-12-10 (Answers 403 to every plain request); the fetch ladder partly worked on 2026-12-10 (A CivicWeb meeting portal that lists meetings through a script); the fetch ladder worked on 2026-12-10 (route cf_clearance); a full Chrome page load partly worked on 2026-12-10 (Chrome returns the same page with no meeting files listed); another form of the address failed on 2026-12-10 (Commissioner pages return 404; the Mapsys portal is a script app with no listable index. The commissioners are a party in case 26-0627, so their position is in the stipulation); another form of the address failed on 2026-12-10 (No connection on .gov or .org; .com is a chamber of commerce site); another form of the address failed on 2026-12-10 (No Jersey Township site connects at any address tried); another form of the address worked on 2026-12-10 (The first address alone opens the 2025 annual meeting minutes as a PDF; harvest_local.py now cuts a pasted link at the second address); the site's own data call partly worked on 2026-12-10 (Yearly minutes are single zip files; the WordPress media API lists the individual 2026 files); a harvester script worked on 2026-12-10 (The minutes page lists PDF links; 98 documents since 2024); a harvester script worked on 2026-12-10 (The minutes page lists PDF links; 41 documents since 2024); a harvester script worked on 2026-12-10 (The commissioners' yearly pages list agenda and minutes PDFs; 384 documents); a harvester script worked on 2026-12-10 (The AgendaCenter search returns 213 agendas and minutes since 2024); a harvester script worked on 2026-12-10 (908 documents saved; access_check: access proof sample); a Wayback copy failed on 2026-12-10 (oregonohio.org and oregonohio.gov return 502; Wayback has a September 2026 copy of the home page only); a Wayback copy failed on 2026-12-10 (The Wayback lookup shows no snapshot of the document, which is not needed because the live address works); a search for the document partly worked on 2026-12-10 (A web search found the commissioners' site and no agenda or minutes files); a search for the document partly worked on 2026-12-10 (A web search for Licking County commissioner agendas returned only news about OPSB approvals); a search for the document failed on 2026-12-10 (A web search for Jersey Township trustee minutes found no township site, only news about the Neo project).
What a person must do: Licking County Commissioners, Jersey Township, Union County and Pike County Commissioners, Hilliard, Oregon, Wood County and Bowling Green, Carroll County, and Franklin County and Columbus post nothing a script can list (no site, a script-built page, a CivicWeb portal or a 403 to every request). They are named under not_posted in local_records.json with what to ask for. A person asks each clerk for the records that name the plant or lead in that county, Licking County (the Neo, PowerConneX, Socrates and EdgeConneX sites) and Pike County (Portsmouth Powered Land) first. No script signs in.

### City of New Albany document library (WordPress media API)

Address: https://newalbanyohio.org/wp-json/wp/v2/media?per_page=5&mime_type=application/pdf

Read: 4 saved documents, 2 items listed as read in the run's answers, a test read of 23,637 bytes. Saved copy: scopes/us-oh/work/access/new-albany-media.txt.
Worked through: a harvester script (4 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_clearance); a harvester script worked on 2026-12-10 (The WordPress media API returns the council, planning commission and zoning appeals packets through the ladder (768 documents since 2024)); a harvester script worked on 2026-12-10 (4 documents saved; access_check: access proof sample).

## Opened only in part

None.

## Could not open

### cited page on alphastruxure.com

Address: https://alphastruxure.com/projects/millersport-energy-center/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404); a full Chrome page load failed on 2026-12-10 (A full Chrome load of the address also returns the site's Page not found screen with status 404); another form of the address failed on 2026-12-10 (The www form, the form without the trailing slash and the case-studies path all return 404); the site's own data call failed on 2026-12-10 (The site's search service at /wp-json/wp/v2/search?search=millersport returns an empty list, so no page by that name exists now); a Wayback copy worked on 2026-12-10 (5 saved copies); archive.today failed on 2026-12-10 (archive.ph answers with a human check page, not a saved copy); another copy of the document worked on 2026-12-10 (A Wayback Machine copy dated July 30, 2025 was read and cited. It says 480 MW combined cycle and engines, design stage, construction expected in 2026); a search for the document failed (agent gave up: dead: The live page now answers not found. A saved copy exists and is cited next).
Archives: a Wayback copy ok (5 saved copies); archive.today fail (archive.ph answers with a human check page, not a saved copy.).
Other copies looked for: A Wayback Machine copy dated July 30, 2025 was read and cited. It says 480 MW combined cycle and engines, design stage, construction expected in 2026..
Every route that applies has been tried.

### cited page on citybiz.co

Address: https://www.citybiz.co/?p=939009

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 403); a full Chrome page load failed on 2026-12-10 (A full Chrome load stays on the Cloudflare Attention Required page with status 403); another form of the address failed on 2026-12-10 (The form without www returns the same 403 Cloudflare page); the site's own data call failed on 2026-12-10 (The site's wp-json posts address returns 403); a Wayback copy failed on 2026-12-10 (The Wayback availability lookup returns no snapshot for the address); archive.today failed on 2026-12-10 (archive.ph answers with a human check page, not a saved copy); another copy of the document worked on 2026-12-10 (The same news is in MARA's press release of November 30, 2026 and in a Crypto Briefing article, both read and cited); a search for the document failed (agent gave up: blocked: The site answers 403 with a Cloudflare check to a plain fetch, to the clearance route and to a full Chrome load, and the Wayback Machine holds no copy. The sale is covered by a MARA press release and Crypto Briefing instead).
Archives: a Wayback copy fail (The Wayback availability lookup returns no snapshot for the address.); archive.today fail (archive.ph answers with a human check page, not a saved copy.).
Other copies looked for: The same news is in MARA's press release of November 30, 2026 and in a Crypto Briefing article, both read and cited..
Every route that applies has been tried.
