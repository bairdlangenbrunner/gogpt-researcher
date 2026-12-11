# Access ledger: us-tn

Written 2026-12-10 14:06:51. 47 sources are on the scope's list. 47 opened, 4 opened only in part, 25 could not be opened (25 of those still lack a route). 15 other cited pages load.

## Opened

### TDEC Division of Air Pollution Control: Air Pollution Control Permits and Inspections Data Viewer (the complete state air permit record: every permit, its application, calculations, emission summary, letters and public comments)

Address: https://dataviewers.tdec.tn.gov/dataviewers/f?p=19031

Read: 2 saved documents, 11 items listed as read in the run's answers, a test read of 35,515 bytes. Saved copy: scopes/us-tn/work/access/tdec-air-viewer.txt.
Worked through: a harvester script (2 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (One permit page loaded through the browser clearance, then the next call hung for ten minutes; the firewall window is still closed, so the viewer waits for the 10:45 retry); the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); the fetch ladder partly worked on 2026-12-10 (After about 40 requests in 20 minutes the AWS firewall answered HTTP 405 with a captcha action. The harvester must pace itself (about one request every two seconds) and earn a fresh clearance when it sees 202 or 405); the fetch ladder worked on 2026-12-10 (route cf_clearance); a full Chrome page load failed on 2026-12-10 (status 405); the site's own data call worked on 2026-12-10 (The Woolhawk permit, permit summary, calculations and application downloaded as PDFs and were read as text); the site's own data call worked on 2026-12-10 (Interactive report search works by POST of the APEX ajax call: p_widget_action QUICK_FILTER with f01 (toolbar element ids) and f02 (values); p_widget_num_return sets rows per page. A search for 'Kingston' returned the TVA Kingston Fossil Plant permits); the site's own data call partly worked on 2026-12-10 (Document list pagination (15 rows a page, 'Next') is an APEX classic report ajax call (apex.widget.report, action paginate). Two guesses returned only the first rows; the exact parameters are still to settle); the site's own data call worked on 2026-12-10 (Permit PDF for TVA Kingston Fossil Plant permit 981915 (gas plant, sources 25-48) downloaded: application/pdf, 1.38 MB); a harvester script failed on 2026-12-10 (status blocked; no firewall cookie could be earned); a harvester script worked on 2026-12-10 (2 documents saved; access_check: access proof sample); a Wayback copy partly worked on 2026-12-10 (Wayback holds the viewer's home page only (2023 to 2026), not permit records).
What a person must do: The viewer's firewall answers a captcha (HTTP 405) after about 40 calls in 20 minutes or after repeated page loads. A person opens https://dataviewers.tdec.tn.gov/dataviewers/f?p=19031 in Chrome, solves the check, waits a few minutes, and the harvester then earns a fresh cookie from that Chrome. No script solves a captcha.

### TDEC air notices and hearings (proposed permits, public meetings, draft rules)

Address: https://www.tn.gov/environment/ppo/air.html

Read: 6 saved documents, 3 items listed as read in the run's answers, a test read of 161,869 bytes. Saved copy: scopes/us-tn/work/access/tdec-air-notices.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample); a Wayback copy worked on 2026-12-10 (The Meta Gallatin generator notice is gone from tn.gov and was read from a December 2024 Wayback snapshot).

### Shelby County Health Department Pollution Control: the air permit record for Memphis and all of Shelby County (TVA Allen, xAI Colossus 1 and the second xAI site, every Memphis plant)

Address: https://www.shelbytnhealth.com/310/Air-Pollution-Control-Public-Notices

Read: 12 saved documents, 6 items listed as read in the run's answers, a test read of 77,900 bytes. Saved copy: scopes/us-tn/work/access/schd-permit-record.txt.
Worked through: a harvester script (12 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (12 documents saved; access_check: access proof sample); a Wayback copy partly worked on 2026-12-10 (Snapshot of the notices page 2026-10-18 only; no permit files for Allen or xAI); another copy of the document worked on 2026-12-10 (A clean energy group's April 2025 comment letter quotes the xAI application and the health department review: 15 Solar SMT-130 turbines at 16.48 MW each, continuous power); a search for the document worked on 2026-12-10 (A December 15, 2025 news report gives the appeal outcome and the site address, 3231 Paul R. Lowry Road); a search for the document partly worked on 2026-12-10 (Web search found news reports of the xAI permit of 2025-07-02 but not the permit file; records request needed).
What a person must do: A person sends a Tennessee Public Records Act request to the Shelby County Health Department Pollution Control Section (1826 Sycamore View Road, Memphis) for the air permit files, applications and application evaluations of the TVA Allen plant and every xAI or CTC Property LLC site, because the department posts no permit search or archive. No script can file a request.

### Shelby County Health Department air pollution control public notices

Address: https://www.shelbytnhealth.com/310/Air-Pollution-Control-Public-Notices

Read: 4 items listed as read in the run's answers, a test read of 77,900 bytes. Saved copy: scopes/us-tn/work/access/schd-notices.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl).

### Knox County Air Quality Management: air permits (Knoxville and Knox County issue their own)

Address: https://www.knoxcounty.org/airquality/title_v_operating_permit.php

Read: 7 saved documents, 4 items listed as read in the run's answers, a test read of 37,319 bytes. Saved copy: scopes/us-tn/work/access/knox-air-permits.txt.
Worked through: a harvester script (7 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (7 documents saved; access_check: access proof sample).
What a person must do: A person sends a Tennessee Public Records Act request to Knox County Air Quality Management for any permit file in Knox County the research needs. Knox County holds no GEM plant today, so ask only if a lead appears.

### Knox County Air Quality Management public notices

Address: https://www.knoxcounty.org/airquality/public_notices.php

Read: 6 saved documents, 3 items listed as read in the run's answers, a test read of 74,531 bytes. Saved copy: scopes/us-tn/work/access/knox-air-notices.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### Chattanooga-Hamilton County Air Pollution Control Bureau: air permits (it issues its own)

Address: https://apcb.org/businesses/

Read: 6 saved documents, 5 items listed as read in the run's answers, a test read of 138,966 bytes. Saved copy: scopes/us-tn/work/access/apcb-permits.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).
What a person must do: A person sends a Tennessee Public Records Act request to the Chattanooga-Hamilton County Air Pollution Control Bureau only if a Hamilton County lead appears. No script can file a request.

### Chattanooga-Hamilton County Air Pollution Control Bureau public notices

Address: https://apcb.org/public-notice-announcements/

Read: 6 saved documents, 3 items listed as read in the run's answers, a test read of 126,986 bytes. Saved copy: scopes/us-tn/work/access/apcb-notices.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### Metro Nashville Public Health Department Pollution Control: air permits (Davidson County issues its own)

Address: https://www.nashville.gov/departments/health/environmental-health/air-pollution-control

Read: 6 saved documents, 4 items listed as read in the run's answers, a test read of 96,682 bytes. Saved copy: scopes/us-tn/work/access/nashville-air-permits.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).
What a person must do: A person sends a Tennessee Public Records Act request to Metro Public Health Pollution Control (2500 Charlotte Avenue, Nashville) only if a Davidson County lead appears.

### Metro Nashville Public Health public notices for air permits

Address: https://www.nashville.gov/departments/health/news

Read: 6 saved documents, 4 items listed as read in the run's answers, a test read of 106,748 bytes. Saved copy: scopes/us-tn/work/access/nashville-air-notices.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder partly worked on 2026-12-10 (The Nashville construction notice pages load but the attached source lists were not read); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### TVA environmental reviews (National Environmental Policy Act record): notice of intent, scoping, draft and final environmental impact statements and assessments, records of decision for every new gas project

Address: https://www.tva.com/environment/environmental-stewardship/environmental-reviews

Read: 9 saved documents, 4 items listed as read in the run's answers, a test read of 266,283 bytes. Saved copy: scopes/us-tn/work/access/tva-nepa.txt.
Worked through: a harvester script (9 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (9 documents saved; access_check: access proof sample).

### TVA Final 2026 Integrated Resource Plan (approved by the Board in August 2026: 11 to 32 GW of new capacity needed through 2040, gas and storage first)

Address: https://www.tva.com/environment/final-2026-integrated-resource-plan

Read: 6 saved documents, 2 items listed as read in the run's answers, a test read of 207,122 bytes. Saved copy: scopes/us-tn/work/access/tva-irp-final.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### TVA Draft 2025 Integrated Resource Plan and the preliminary 2026 plan (the earlier drafts the plan page links)

Address: https://www.tva.com/environment/integrated-resource-plan

Read: 6 saved documents, 2 items listed as read in the run's answers, a test read of 220,569 bytes. Saved copy: scopes/us-tn/work/access/tva-irp-draft.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### TVA Board of Directors meetings: agendas, presentations, minutes, board actions

Address: https://www.tva.com/about-tva/our-leadership/board-of-directors

Read: 6 saved documents, 6 items listed as read in the run's answers, a test read of 185,411 bytes. Saved copy: scopes/us-tn/work/access/tva-board.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (HTTP 200, 180175 chars, title 'Board of Directors'; notes ['cf_impersonate']); the fetch ladder failed on 2026-12-10 (HTTP 404); the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample); a Wayback copy worked on 2026-12-10 (1 saved copies); a search for the document failed (agent gave up: dead: Existing link kept, not dropped. The live page fails after fetch.py. The Wayback copies of November 2024, January 2025 and June 2025 load but the meeting recap does not name Cheatham County; it covers nuclear funding, a rate increase and solar. The status now rests on the August 2026 board paper, FOX 17, the Nashville Focal and the Southern Environmental Law Center).

### TVA newsroom and investor relations (news releases, 10-K and 10-Q generation project tables)

Address: https://www.tva.com/newsroom

Read: 6 saved documents, 3 items listed as read in the run's answers, a test read of 198,805 bytes. Saved copy: scopes/us-tn/work/access/tva-newsroom.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404); the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample); a Wayback copy worked on 2026-12-10 (1 saved copies); a search for the document failed (agent gave up: dead: HTTP 404 live after fetch.py. The Wayback copy of April 25, 2025 loads and says TVA will build a 1,450-megawatt combined cycle plant on the Cumberland reservation to be in operation by 2026; it gives no per-unit figure, so it does not show 777.8 MW. That saved copy is logged below).

### TVA filings with the SEC (10-K, 10-Q, 8-K: construction in progress and new generation project tables)

Address: https://data.sec.gov/submissions/CIK0001376986.json

Read: 6 saved documents, 2 items listed as read in the run's answers, a test read of 60,969 bytes. Saved copy: scopes/us-tn/work/access/tva-sec.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route sec_declared_ua); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### TVA generator interconnection queue, as read from the Berkeley Lab Queued Up file (the TVA queue itself sits behind an OATI sign-in)

Address: https://emp.lbl.gov/queues

Read: 6 saved documents, 2 items listed as read in the run's answers, a test read of 50,765 bytes. Saved copy: scopes/us-tn/work/access/tva-queue-lbnl.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample); another copy of the document partly worked on 2026-12-10 (The August 31, 2026 Kingston order is sealed and is not on CourtListener, so its content was read from the Sixth Circuit opinion).

### TVA OASIS (OATI): generator interconnection queue and study reports

Address: https://www.oasis.oati.com/TVA/

Read: 6 saved documents, 2 items listed as read in the run's answers, a test read of 443 bytes. Saved copy: scopes/us-tn/work/access/tva-oasis.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (HTTP 200, 455 chars, title 'OATI OASIS'; notes ['insecure_tls']); the fetch ladder partly worked on 2026-12-10 (HTTP 200, 0 chars, title '-'; notes ['insecure_tls']); the fetch ladder failed on 2026-12-10 (HTTP 404); the fetch ladder failed on 2026-12-10 (status 200); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample); a Wayback copy partly worked on 2026-12-10 (Wayback holds TVA's own queue dated May 20, 2024, which was read in full; no newer saved copy exists); a Wayback copy partly worked on 2026-12-10 (Wayback holds only 2012-2014 copies of the OASIS login stub, no queue table); a Wayback copy worked on 2026-12-10 (1 saved copies); another copy of the document worked on 2026-12-10 (The Berkeley Lab queue workbook carries every TVA row through December 24, 2025 and was read in full); another copy of the document partly worked on 2026-12-10 (The queue table is not public; the Berkeley Lab Queued Up file and the January 2025 posted TVA queue list are the public copies (route lbnl in queues.json)); a search for the document failed (agent gave up: dead: The live address returns not found; Wayback copies were used).
What a person must do: A person with a TVA OASIS login (or a request to TVA Transmission Planning) exports the current generator interconnection queue table (queue number, MW, fuel, point of interconnection, county, status) so that requests filed after the Berkeley Lab file's cutoff can be answered. No script signs in.

### TVA generator interconnection programmatic environmental impact statement (how TVA studies the queue)

Address: https://www.tva.com/environment/environmental-stewardship/environmental-reviews/nepa-detail/generator-interconnection-programmatic-environmental-impact-statement

Read: 6 saved documents, 1 items listed as read in the run's answers, a test read of 68,289 bytes. Saved copy: scopes/us-tn/work/access/tva-gi-peis.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### Tennessee resource plans: TVA (the only planning utility for the 17 plants), Memphis Light, Gas and Water's own supply plan, and what the local power companies publish

Address: https://www.mlgw.com/images/content/files/pdf/MLGW-IRP-Final-Report_Siemens-PTI_R108-20.pdf

Read: 7 saved documents, 3 items listed as read in the run's answers, a test read of 17,560,729 bytes. Saved copy: scopes/us-tn/work/access/irp-plans.pdf.
Worked through: a harvester script (7 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder partly worked on 2026-12-10 (The live page returns MLGW's error page on 2026-12-10, so the plan list could not be read from it); the fetch ladder failed on 2026-12-10 (status 200); the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (7 documents saved; access_check: access proof sample); a Wayback copy worked on 2026-12-10 (The September 2025 saved copy lists every MLGW plan document; the newest plan is the 2020 Siemens report and none is later).

### Memphis Light, Gas and Water board and supply materials (the xAI power supply position, local generation)

Address: https://www.mlgw.com/about

Read: 5 saved documents, 2 items listed as read in the run's answers, a test read of 39,222 bytes. Saved copy: scopes/us-tn/work/access/mlgw-board.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (5 documents saved; access_check: access proof sample).

### City, county and township planning records (agendas, packets, minutes, rezonings, special use permits, development agreements, tax abatements, industrial development boards)

Address: https://www.memphistn.gov/city-council-meeting-agenda

Read: 28 saved documents, 8 items listed as read in the run's answers, a test read of 328,987 bytes. Saved copy: scopes/us-tn/work/access/local-records.txt.
Worked through: a harvester script (28 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); the site's own data call worked on 2026-12-10 (The Shelby County Archive Center works and gave the December 3, 2026 Land Use Control Board agenda, which has only a data center zoning text amendment); a harvester script worked on 2026-12-10 (28 documents saved; access_check: access proof sample); a search for the document worked on 2026-12-10 (A search found the real Stewart County site stewartcogov.com, whose calendar and commission meetings file load and show no gas plant items); a search for the document worked on 2026-12-10 (A search found the real Haywood County site haywoodtn.gov, whose news page loads and has no turbine items).
What a person must do: Stewart County and Cumberland City, Haywood County, Chattanooga and Hamilton County planning, Warren County and the smaller industrial development boards post no agendas a script could reach (the county sites did not connect on 2026-12-10). A person asks each clerk or industrial development board for the 2025 and 2026 agendas and any data center or power plant application, using the draft in drafts_for_baird.md.

### Metro Nashville Legistar web API (council, planning commission and zoning appeals meetings with agenda and minutes files)

Address: https://webapi.legistar.com/v1/nashville/bodies

Read: 6 saved documents, 1 items listed as read in the run's answers, a test read of 11,776 bytes. Saved copy: scopes/us-tn/work/access/nashville-legistar.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (HTTP 200, 1068338 chars, title 'Metropolitan Nashville and Davidson County, TN - Meeting Calendar'; notes []); the fetch ladder failed on 2026-12-10 (status 200); the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### Shelby County government Agenda Center (county commission and committees)

Address: https://www.shelbycountytn.gov/AgendaCenter

Read: 6 saved documents, 2 items listed as read in the run's answers, a test read of 127,353 bytes. Saved copy: scopes/us-tn/work/access/shelby-agenda-center.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); the site's own data call failed on 2026-12-10 (Category list calls for catID 1 to 40 return 404; the page holds no categories); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### Memphis City Council agendas and documents (planning and zoning committee packets carry the Land Use Control Board recommendations)

Address: https://www.memphistn.gov/city-council-meeting-agenda

Read: 1 items listed as read in the run's answers, a test read of 328,987 bytes. Saved copy: scopes/us-tn/work/access/local-memphis-council.txt.
Worked through: the fetch ladder (route cf_impersonate).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (1 items listed as read in the run's answers).

### City of Brownsville (Lagoon Creek, Brownsville Peaking, Memphis Regional Megasite)

Address: https://www.brownsvilletn.gov/

Read: 6 saved documents, 1 items listed as read in the run's answers, a test read of 40,480 bytes. Saved copy: scopes/us-tn/work/access/local-brownsville.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### Cheatham County government (Cheatham County Generation Site)

Address: https://www.cheathamcountytn.gov/

Read: 18 saved documents, 1 items listed as read in the run's answers, a test read of 16,379 bytes. Saved copy: scopes/us-tn/work/access/local-cheatham.txt.
Worked through: a harvester script (18 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (18 documents saved; access_check: access proof sample).

### Weakley County (Gleason)

Address: https://www.weakleycountytn.gov/

Read: 21 saved documents, 1 items listed as read in the run's answers, a test read of 117,235 bytes. Saved copy: scopes/us-tn/work/access/local-weakley.txt.
Worked through: a harvester script (21 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (21 documents saved; access_check: access proof sample).

### Hawkins County (John Sevier)

Address: https://www.hawkinscountytn.gov/

Read: 21 saved documents, 1 items listed as read in the run's answers, a test read of 20,184 bytes. Saved copy: scopes/us-tn/work/access/local-hawkins.txt.
Worked through: a harvester script (21 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (21 documents saved; access_check: access proof sample).

### Humphreys County (Johnsonville)

Address: https://www.humphreyscountytn.gov/

Read: 19 saved documents, 1 items listed as read in the run's answers, a test read of 13,547 bytes. Saved copy: scopes/us-tn/work/access/local-humphreys.txt.
Worked through: a harvester script (19 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (19 documents saved; access_check: access proof sample).

### Roane County (Kingston)

Address: https://www.roanecountytn.gov/

Read: 8 saved documents, 1 items listed as read in the run's answers, a test read of 156,207 bytes. Saved copy: scopes/us-tn/work/access/local-roane.txt.
Worked through: a harvester script (8 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (8 documents saved; access_check: access proof sample).

### Bradley County (Project River)

Address: https://www.bradleycountytn.gov/

Read: 6 saved documents, 2 items listed as read in the run's answers, a test read of 71,345 bytes. Saved copy: scopes/us-tn/work/access/local-bradley.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route no_ua_retry); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### City of Cleveland (Project River)

Address: https://www.clevelandtn.gov/

Read: 14 saved documents, 2 items listed as read in the run's answers, a test read of 165,213 bytes. Saved copy: scopes/us-tn/work/access/local-cleveland.txt.
Worked through: a harvester script (14 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (14 documents saved; access_check: access proof sample).

### Hamilton County government

Address: https://www.hamiltontn.gov/

Read: 16 saved documents, 1 items listed as read in the run's answers, a test read of 42,094 bytes. Saved copy: scopes/us-tn/work/access/local-hamilton.txt.
Worked through: a harvester script (16 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (16 documents saved; access_check: access proof sample).

### Knox County Commission

Address: https://www.knoxcounty.org/commission/

Read: 7 saved documents, 1 items listed as read in the run's answers, a test read of 136,519 bytes. Saved copy: scopes/us-tn/work/access/local-knox-commission.txt.
Worked through: a harvester script (7 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (1 items listed as read in the run's answers); a harvester script worked on 2026-12-10 (7 documents saved; access_check: access proof sample).

### Sumner County (Gallatin)

Address: https://www.sumnercountytn.gov/

Read: 6 saved documents, 2 items listed as read in the run's answers, a test read of 151,978 bytes. Saved copy: scopes/us-tn/work/access/local-sumner.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route no_ua_retry); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### City of Gallatin (Gallatin)

Address: https://www.gallatintn.gov/

Read: 18 saved documents, 2 items listed as read in the run's answers, a test read of 183,492 bytes. Saved copy: scopes/us-tn/work/access/local-gallatin.txt.
Worked through: a harvester script (18 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (18 documents saved; access_check: access proof sample).

### Anderson County (Bull Run site)

Address: https://www.andersoncountytn.gov/

Read: 17 saved documents, 1 items listed as read in the run's answers, a test read of 97,203 bytes. Saved copy: scopes/us-tn/work/access/local-anderson.txt.
Worked through: a harvester script (17 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (17 documents saved; access_check: access proof sample).

### Tennessee Secretary of State business search (owners of new project companies)

Address: https://tncab.tnsos.gov/business-entity-search

Read: 5 saved documents, 2 items listed as read in the run's answers, a test read of 254,970 bytes. Saved copy: scopes/us-tn/work/access/tn-sos.txt.
Worked through: a harvester script (5 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (5 documents saved; access_check: access proof sample).

### EPA ECHO air facility search (SIC 4911, 4931, 7374 in Tennessee)

Address: https://echodata.epa.gov/echo/air_rest_services.get_facilities?output=JSON&p_st=TN&p_sic=4911

Read: 6 saved documents, 3 items listed as read in the run's answers, a test read of 256 bytes. Saved copy: scopes/us-tn/work/access/epa-echo.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); the site's own data call partly worked on 2026-12-10 (The EPA ECHO air service lists 27 TVA facilities with industry codes and registry numbers but gives no equipment lists or permit documents); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### EPA Region 4 Tennessee Clean Air Act permitting page and proposed Title V permits under review

Address: https://www.epa.gov/caa-permitting/clean-air-act-permitting-tennessee

Read: 6 saved documents, 5 items listed as read in the run's answers, a test read of 59,276 bytes. Saved copy: scopes/us-tn/work/access/epa-region4-title5.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### EIA-860M newest monthly generator file

Address: https://www.eia.gov/electricity/data/eia860m/

Read: 12 saved documents, 2 items listed as read in the run's answers, a test read of 93,649 bytes. Saved copy: scopes/us-tn/work/access/eia-860m.txt.
Worked through: a harvester script (12 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (12 documents saved; access_check: access proof sample).

### Tennessee data center gas generation and backup fleets (xAI Colossus 1 and 2, the Southaven plant, the 2026 self-generation law, other large load sites)

Address: https://tennesseelookout.com/2026/04/28/tennessee-bill-gives-data-centers-ability-to-self-power-with-limited-regulation/

Read: 6 saved documents, 3 items listed as read in the run's answers, a test read of 238,517 bytes. Saved copy: scopes/us-tn/work/access/data-centers.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### Captive LNG workbook rows for Tennessee

Address: https://www.eia.gov/

Read: 6 saved documents, 1 items listed as read in the run's answers, a test read of 48,593 bytes. Saved copy: scopes/us-tn/work/access/captive-lng-sheet.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### Industrial cogeneration and captive plants in Tennessee (paper mills, chemical plants, Eastman Kingsport, universities)

Address: https://www.eia.gov/electricity/data/eia860m/

Read: 5 items listed as read in the run's answers, a test read of 93,649 bytes. Saved copy: scopes/us-tn/work/access/industrial-cogeneration.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl).

### xAI Memphis records held by advocacy groups and courts (permit documents, appeals, notices of intent to sue)

Address: https://www.selc.org/press-releases/mississippi-regulators-rubber-stamp-air-permit-for-xai-power-plant-ignoring-overwhelming-public-pushback/

Read: 6 saved documents, 3 items listed as read in the run's answers, a test read of 132,654 bytes. Saved copy: scopes/us-tn/work/access/xai-record.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route curl); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

### Tennessee news for power plant and data center announcements (Tennessee Lookout, WPLN, Daily Memphian, Commercial Appeal, Knox News, Times Free Press, Utility Dive, Power Engineering)

Address: https://tennesseelookout.com/?s=gas+turbines

Read: 6 saved documents, 3 items listed as read in the run's answers, a test read of 249,386 bytes. Saved copy: scopes/us-tn/work/access/tn-news.txt.
Worked through: a harvester script (6 documents saved; access_check: access proof sample).
Routes tried: the fetch ladder worked on 2026-12-10 (route cf_impersonate); a harvester script worked on 2026-12-10 (6 documents saved; access_check: access proof sample).

## Opened only in part

### cited page on actionnews5.com

Address: https://www.actionnews5.com/2025/12/30/health-department-clears-tva-build-6-gas-turbines-boxtown/

Read: nothing counted.
Routes tried: another copy of the document partly worked on 2026-12-10 (TDEC viewer is behind a firewall and Shelby County posts no permit file. Read the TVA final environmental statement and the TVA annual report instead; both say the construction air permit was approved in December 2025. Permit file itself not read).

### cited page on memphis.legistar.com

Address: https://memphis.legistar.com/Calendar.aspx

Read: nothing counted.
Routes tried: the fetch ladder partly worked on 2026-12-10 (HTTP 200, 19 chars, title '-'; notes []); a full Chrome page load partly worked on 2026-12-10 (HTTP 200, 58 chars, title '-'; notes ['browser_render']).

### cited page on mlgw.com

Address: https://www.mlgw.com/IRP

Read: nothing counted.
Routes tried: the fetch ladder partly worked on 2026-12-10 (HTTP 200, 28508 chars, title 'Memphis Light, Gas and Water - Error'; notes []).

### cited page on shelbycountytn.legistar.com

Address: https://shelbycountytn.legistar.com/Calendar.aspx

Read: nothing counted.
Routes tried: the fetch ladder partly worked on 2026-12-10 (HTTP 200, 19 chars, title '-'; notes []); a full Chrome page load partly worked on 2026-12-10 (HTTP 200, 58 chars, title '-'; notes ['browser_render']).

## Could not open

### cited page on "https:

Address: "https://webapi.legistar.com/v1/clevelandtn/events?$top=3"

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load failed: ClearanceError: CDP Page.navigate: {'code': -32000, 'message': 'Cannot navigate to invalid URL'}); another form of the address does not apply on 2026-12-10 (no variants: the address has no scheme and host to vary); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on "https:

Address: "https://webapi.legistar.com/v1/memphis/events?$top=3&$orderby=EventDate%20desc"

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load failed: ClearanceError: CDP Page.navigate: {'code': -32000, 'message': 'Cannot navigate to invalid URL'}); another form of the address does not apply on 2026-12-10 (no variants: the address has no scheme and host to vary); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on "https:

Address: "https://webapi.legistar.com/v1/nashville/events?$top=3&$orderby=EventDate%20desc"

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load failed: ClearanceError: CDP Page.navigate: {'code': -32000, 'message': 'Cannot navigate to invalid URL'}); another form of the address does not apply on 2026-12-10 (no variants: the address has no scheme and host to vary); a Wayback copy failed on 2026-12-10 (the Wayback index did not answer (lookup failed, try again later)); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index did not answer (lookup failed, try again later)); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on "https:

Address: "https://webapi.legistar.com/v1/shelbycountytn/events?$top=3&$orderby=EventDate%20desc"

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); a full Chrome page load failed on 2026-12-10 (retry next chase: the shared Chrome lock was held for over 2 minutes); another form of the address does not apply on 2026-12-10 (no variants: the address has no scheme and host to vary); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on airpollution.chattanooga.gov

Address: https://www.airpollution.chattanooga.gov/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 000 with 185534 characters); another form of the address failed on 2026-12-10 (no variant opened: https://airpollution.chattanooga.gov: 000; https://airpollution.chattanooga.gov/: 000; https://www.airpollution.chattanooga.gov: 000; http://airpollution.chattanooga.gov: 000; http://airpollution.chattanooga.gov/: 000; http://www.airpollution.chattanooga.gov: 000; http://www.airpollution.chattanooga.gov/: 000); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on andersoncountytn.org

Address: https://www.andersoncountytn.org/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); another form of the address worked on 2026-12-10 (https://andersoncountytn.org answered 200).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: a full Chrome page load, the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on cheathamcountytn.gov

Address: https://www.cheathamcountytn.gov/government/meeting-agendas/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404, 355 chars, title '404 Not Found'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 354 characters); another form of the address failed on 2026-12-10 (no variant opened: https://cheathamcountytn.gov/government/meeting-agendas: 404; https://cheathamcountytn.gov/government/meeting-agendas/: 404; https://www.cheathamcountytn.gov/government/meeting-agendas: 404; http://cheathamcountytn.gov/government/meeting-agendas: 404; http://cheathamcountytn.gov/government/meeting-agendas/: 404; http://www.cheathamcountytn.gov/government/meeting-agendas: 404; http://www.cheathamcountytn.gov/government/meeting-agendas/: 404); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on haywoodcounty-tn.org

Address: https://www.haywoodcounty-tn.org/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 000 with 185478 characters); another form of the address failed on 2026-12-10 (no variant opened: https://haywoodcounty-tn.org: 000; https://haywoodcounty-tn.org/: 000; https://www.haywoodcounty-tn.org: 000; http://haywoodcounty-tn.org: 000; http://haywoodcounty-tn.org/: 000; http://www.haywoodcounty-tn.org: 000; http://www.haywoodcounty-tn.org/: 000); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on haywoodcountytn.gov

Address: https://www.haywoodcountytn.gov/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 000 with 185471 characters); another form of the address failed on 2026-12-10 (no variant opened: https://haywoodcountytn.gov: 000; https://haywoodcountytn.gov/: 000; https://www.haywoodcountytn.gov: 000; http://haywoodcountytn.gov: 000; http://haywoodcountytn.gov/: 000; http://www.haywoodcountytn.gov: 000; http://www.haywoodcountytn.gov/: 000); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on haywoodcountytn.org

Address: https://www.haywoodcountytn.org

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000); a full Chrome page load failed on 2026-12-10 (Chrome load answered 000 with 185471 characters); another form of the address failed on 2026-12-10 (The Haywood County site does not connect from the fetch ladder); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); a search for the document failed (agent gave up: blocked: No connection).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on nashville.gov

Address: https://www.nashville.gov/departments/health/environmental-health/pollution-control

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404, 48761 chars, title 'Page not found | Nashville.gov'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 509690 characters); another form of the address failed on 2026-12-10 (HTTP 404; the real address is still to find); a Wayback copy partly worked on 2026-12-10 (no copy of the exact address; a copy under the same path: https://web.archive.org/web/20261022222511/https://www.nashville.gov/departments/health/environmental-health?ajax_form=1); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy partial (no copy of the exact address; a copy under the same path: https://web.archive.org/web/20261022222511/https://www.nashville.gov/departments/health/environmental-health?ajax_form=1); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on nashville.gov

Address: https://www.nashville.gov/Health-Department/Environmental-Health/Pollution-Control.aspx

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404, 48772 chars, title 'Page not found | Nashville.gov'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 509723 characters); another form of the address failed on 2026-12-10 (no variant opened: https://nashville.gov/Health-Department/Environmental-Health/Pollution-Control.aspx: 404; https://nashville.gov/Health-Department/Environmental-Health/Pollution-Control.aspx/: 404; https://www.nashville.gov/Health-Department/Environmental-Health/Pollution-Control.aspx/: 404; http://nashville.gov/Health-Department/Environmental-Health/Pollution-Control.aspx: 404; http://nashville.gov/Health-Department/Environmental-Health/Pollution-Control.aspx/: 404; http://www.nashville.gov/Health-Department/Environmental-Health/Pollution-Control.aspx: 404; http://www.nashville.gov/Health-Department/Environmental-Health/Pollution-Control.aspx/: 404); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on shelbycountytn.gov

Address: https://www.shelbycountytn.gov/3011/Land-Use-Control-Board

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404, 110081 chars, title 'Custom404 • Shelby County, TN • CivicEngage'; notes ['cf_impersonate']); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 148021 characters); another form of the address failed on 2026-12-10 (no variant opened: https://shelbycountytn.gov/3011/Land-Use-Control-Board: 404; https://shelbycountytn.gov/3011/Land-Use-Control-Board/: 404; https://www.shelbycountytn.gov/3011/Land-Use-Control-Board/: 404; http://shelbycountytn.gov/3011/Land-Use-Control-Board: 404; http://shelbycountytn.gov/3011/Land-Use-Control-Board/: 404; http://www.shelbycountytn.gov/3011/Land-Use-Control-Board: 404; http://www.shelbycountytn.gov/3011/Land-Use-Control-Board/: 404); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on shelbytnhealth.com

Address: https://www.shelbytnhealth.com/463/Air-Pollution-Control

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404, 72040 chars, title 'Custom404 • Shelby County Health Dept., TN • CivicEngage'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 104452 characters); another form of the address failed on 2026-12-10 (no variant opened: https://shelbytnhealth.com/463/Air-Pollution-Control: 404; https://shelbytnhealth.com/463/Air-Pollution-Control/: 404; https://www.shelbytnhealth.com/463/Air-Pollution-Control/: 404; http://shelbytnhealth.com/463/Air-Pollution-Control: 404; http://shelbytnhealth.com/463/Air-Pollution-Control/: 404; http://www.shelbytnhealth.com/463/Air-Pollution-Control: 404; http://www.shelbytnhealth.com/463/Air-Pollution-Control/: 404); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on stewartcountytn.gov

Address: https://www.stewartcountytn.gov/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 000 with 185471 characters); another form of the address failed on 2026-12-10 (no variant opened: https://stewartcountytn.gov: 000; https://stewartcountytn.gov/: 000; https://www.stewartcountytn.gov: 000; http://stewartcountytn.gov: 000; http://stewartcountytn.gov/: 000; http://www.stewartcountytn.gov: 000; http://www.stewartcountytn.gov/: 000); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on stewartcountytn.org

Address: https://www.stewartcountytn.org/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 000, 0 chars, title '-'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 000 with 185471 characters); another form of the address failed on 2026-12-10 (no variant opened: https://stewartcountytn.org: 000; https://stewartcountytn.org/: 000; https://www.stewartcountytn.org: 000; http://stewartcountytn.org: 000; http://stewartcountytn.org/: 000; http://www.stewartcountytn.org: 000; http://www.stewartcountytn.org/: 000); a Wayback copy worked on 2026-12-10 (saved copy https://web.archive.org/web/20221003234700/http://stewartcountytn.org/); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy ok (saved copy https://web.archive.org/web/20221003234700/http://stewartcountytn.org/); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on sumnertn.org

Address: https://www.sumnertn.org/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 301, 0 chars, title '-'; notes []); a full Chrome page load worked on 2026-12-10 (Chrome load answered 200); another form of the address failed on 2026-12-10 (no variant opened: https://sumnertn.org: 301; https://sumnertn.org/: 301; https://www.sumnertn.org: 301; http://sumnertn.org: 301; http://sumnertn.org/: 301; http://www.sumnertn.org: 301; http://www.sumnertn.org/: 301).
Archives: not looked up yet.
Other copies looked for: none recorded.
Still to try: the site's own data call, a Wayback copy, archive.today, another copy of the document.

### cited page on tfpdev.wehco.com

Address: https://tfpdev.wehco.com/news/2025/dec/29/tva-gas-construction-tops-3600-megawatts-after/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 883 characters); another form of the address failed on 2026-12-10 (no variant opened: https://tfpdev.wehco.com/news/2025/dec/29/tva-gas-construction-tops-3600-megawatts-after: 404; https://www.tfpdev.wehco.com/news/2025/dec/29/tva-gas-construction-tops-3600-megawatts-after: 000; https://www.tfpdev.wehco.com/news/2025/dec/29/tva-gas-construction-tops-3600-megawatts-after/: 000; http://tfpdev.wehco.com/news/2025/dec/29/tva-gas-construction-tops-3600-megawatts-after: 404; http://tfpdev.wehco.com/news/2025/dec/29/tva-gas-construction-tops-3600-megawatts-after/: 404; http://www.tfpdev.wehco.com/news/2025/dec/29/tva-gas-construction-tops-3600-megawatts-after: 000; http://www.tfpdev.wehco.com/news/2025/dec/29/tva-gas-construction-tops-3600-megawatts-after/: 000); a Wayback copy failed on 2026-12-10 (no saved copy); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); a search for the document failed (agent gave up: dead: The development copy of the Times Free Press address no longer loads. The same story is saved at https://web.archive.org/web/20260623003900/https://www.timesfreepress.com/news/2025/dec/29/tva-gas-construction-tops-3600-megawatts-after/ and passed the verifier with '350 megawatts expected 2030'. That saved copy is cited instead).
Archives: a Wayback copy fail (no saved copy); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on tfpdev.wehco.com

Address: https://tfpdev.wehco.com/news/2026/sep/18/wright-family-requests-project-river-delay-to/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 883 characters); another form of the address failed on 2026-12-10 (no variant opened: https://tfpdev.wehco.com/news/2026/sep/18/wright-family-requests-project-river-delay-to: 404; https://www.tfpdev.wehco.com/news/2026/sep/18/wright-family-requests-project-river-delay-to: 000; https://www.tfpdev.wehco.com/news/2026/sep/18/wright-family-requests-project-river-delay-to/: 000; http://tfpdev.wehco.com/news/2026/sep/18/wright-family-requests-project-river-delay-to: 404; http://tfpdev.wehco.com/news/2026/sep/18/wright-family-requests-project-river-delay-to/: 404; http://www.tfpdev.wehco.com/news/2026/sep/18/wright-family-requests-project-river-delay-to: 000; http://www.tfpdev.wehco.com/news/2026/sep/18/wright-family-requests-project-river-delay-to/: 000); a Wayback copy failed on 2026-12-10 (no saved copy); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); a search for the document failed (agent gave up: dead: The development copy of the Times Free Press address no longer loads. A saved copy exists at https://web.archive.org/web/20260925144523/https://www.timesfreepress.com/news/2026/sep/18/wright-family-requests-project-river-delay-to/; the NewsChannel 9 story of the same request is cited instead).
Archives: a Wayback copy fail (no saved copy); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on tn.gov

Address: https://www.tn.gov/environment/about-tdec/tdec-dataviewers.html

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404, 48453 chars, title '404 Broken Links Page'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 404 with 73529 characters); another form of the address failed on 2026-12-10 (no variant opened: https://tn.gov/environment/about-tdec/tdec-dataviewers.html: 404; https://tn.gov/environment/about-tdec/tdec-dataviewers.html/: 404; https://www.tn.gov/environment/about-tdec/tdec-dataviewers.html/: 404; http://tn.gov/environment/about-tdec/tdec-dataviewers.html: 400; http://tn.gov/environment/about-tdec/tdec-dataviewers.html/: 400; http://www.tn.gov/environment/about-tdec/tdec-dataviewers.html: 400; http://www.tn.gov/environment/about-tdec/tdec-dataviewers.html/: 400); a Wayback copy worked on 2026-12-10 (saved copy https://web.archive.org/web/20261015174718/https://www.tn.gov/environment/about-tdec/tdec-dataviewers.html); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy ok (saved copy https://web.archive.org/web/20261015174718/https://www.tn.gov/environment/about-tdec/tdec-dataviewers.html); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on tnbear.tn.gov

Address: https://tnbear.tn.gov/Ecommerce/FilingSearch.aspx

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (status 000); a full Chrome page load failed on 2026-12-10 (retry next chase: the shared Chrome lock was held for over 2 minutes); another form of the address failed on 2026-12-10 (no variant opened: https://tnbear.tn.gov/Ecommerce/FilingSearch.aspx/: 000; https://www.tnbear.tn.gov/Ecommerce/FilingSearch.aspx: 000; https://www.tnbear.tn.gov/Ecommerce/FilingSearch.aspx/: 000; http://tnbear.tn.gov/Ecommerce/FilingSearch.aspx: 000; http://tnbear.tn.gov/Ecommerce/FilingSearch.aspx/: 000; http://www.tnbear.tn.gov/Ecommerce/FilingSearch.aspx: 000; http://www.tnbear.tn.gov/Ecommerce/FilingSearch.aspx/: 000); a Wayback copy worked on 2026-12-10 (saved copy https://web.archive.org/web/20250210234646/https://tnbear.tn.gov/Ecommerce/FilingSearch.aspx); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy ok (saved copy https://web.archive.org/web/20250210234646/https://tnbear.tn.gov/Ecommerce/FilingSearch.aspx); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on tva.com

Address: https://www.tva.com/energy/transmission/generator-interconnection

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404, 0 chars, title '-'; notes ['cf_impersonate']); a full Chrome page load failed on 2026-12-10 (retry next chase: the shared Chrome lock was held for over 2 minutes); another form of the address failed on 2026-12-10 (no variant opened: https://tva.com/energy/transmission/generator-interconnection: 404; https://tva.com/energy/transmission/generator-interconnection/: 404; https://www.tva.com/energy/transmission/generator-interconnection/: 404; http://tva.com/energy/transmission/generator-interconnection: 404; http://tva.com/energy/transmission/generator-interconnection/: 404; http://www.tva.com/energy/transmission/generator-interconnection: 404; http://www.tva.com/energy/transmission/generator-interconnection/: 404); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on tva.com

Address: https://www.tva.com/energy/transmission/interconnection

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 404, 0 chars, title '-'; notes ['cf_impersonate']); a full Chrome page load failed on 2026-12-10 (retry next chase: the shared Chrome lock was held for over 2 minutes); another form of the address failed on 2026-12-10 (no variant opened: https://tva.com/energy/transmission/interconnection: 404; https://tva.com/energy/transmission/interconnection/: 404; https://www.tva.com/energy/transmission/interconnection/: 404; http://tva.com/energy/transmission/interconnection: 404; http://tva.com/energy/transmission/interconnection/: 404; http://www.tva.com/energy/transmission/interconnection: 404; http://www.tva.com/energy/transmission/interconnection/: 404); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on webapi.legistar.com

Address: https://webapi.legistar.com/v1/memphis/events?$top=3&$orderby=EventDate%20desc

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 403, 401 chars, title 'Access Denied'; notes []); a full Chrome page load failed on 2026-12-10 (Chrome load answered 403 with 315 characters); another form of the address failed on 2026-12-10 (no variant opened: https://webapi.legistar.com/v1/memphis/events/?$top=3&$orderby=EventDate%20desc: 403; https://www.webapi.legistar.com/v1/memphis/events?$top=3&$orderby=EventDate%20desc: 000; https://www.webapi.legistar.com/v1/memphis/events/?$top=3&$orderby=EventDate%20desc: 000; http://webapi.legistar.com/v1/memphis/events?$top=3&$orderby=EventDate%20desc: 403; http://webapi.legistar.com/v1/memphis/events/?$top=3&$orderby=EventDate%20desc: 403; http://www.webapi.legistar.com/v1/memphis/events?$top=3&$orderby=EventDate%20desc: 301; http://www.webapi.legistar.com/v1/memphis/events/?$top=3&$orderby=EventDate%20desc: 301); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on webapi.legistar.com

Address: https://webapi.legistar.com/v1/shelbycountytn/events?$top=3&$orderby=EventDate%20desc

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-10 (HTTP 403, 408 chars, title 'Access Denied'; notes ['browser_render']); a full Chrome page load failed on 2026-12-10 (Chrome load answered 403 with 322 characters); another form of the address failed on 2026-12-10 (no variant opened: https://webapi.legistar.com/v1/shelbycountytn/events/?$top=3&$orderby=EventDate%20desc: 403; https://www.webapi.legistar.com/v1/shelbycountytn/events?$top=3&$orderby=EventDate%20desc: 000; https://www.webapi.legistar.com/v1/shelbycountytn/events/?$top=3&$orderby=EventDate%20desc: 000; http://webapi.legistar.com/v1/shelbycountytn/events?$top=3&$orderby=EventDate%20desc: 403; http://webapi.legistar.com/v1/shelbycountytn/events/?$top=3&$orderby=EventDate%20desc: 403; http://www.webapi.legistar.com/v1/shelbycountytn/events?$top=3&$orderby=EventDate%20desc: 301; http://www.webapi.legistar.com/v1/shelbycountytn/events/?$top=3&$orderby=EventDate%20desc: 301); a Wayback copy failed on 2026-12-10 (the Wayback index has no copy of the address or of its path); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy fail (the Wayback index has no copy of the address or of its path); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.
