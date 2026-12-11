# Access ledger: us-ut

Written 2026-12-10 08:48:04. 27 sources are on the scope's list. 26 opened, 0 opened only in part, 3 could not be opened (3 of those still lack a route). 1 other cited pages load.

## Opened

### Utah DAQ permitting register (every approval order, notice of intent and source record, with permit PDFs)

Address: https://daqpermitting.utah.gov/

Read: 18 saved documents, 2 items listed as read in the run's answers, a test read of 37,742 bytes. Saved copy: scopes/us-ut/work/access/daq-register.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl); a harvester script worked on 2026-12-01 (18 documents saved; harvest_permits: POST /ajax_report_data opsoutforepa).

### Utah DAQ public comment notices

Address: https://deq.utah.gov/general/public-notices

Read: 1 items listed as read in the run's answers, a test read of 130,967 bytes. Saved copy: scopes/us-ut/work/access/daq-public-notices.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder failed on 2026-12-01 (status 404); the fetch ladder worked on 2026-12-01 (route curl).

### DAQ permit and approval order PDFs (DocViewer)

Address: https://daqpermitting.utah.gov/

Read: 1 items listed as read in the run's answers, a test read of 37,742 bytes. Saved copy: scopes/us-ut/work/access/daq-permit-pdf.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl).

### Utah Public Service Commission electric dockets (docket list and filings)

Address: https://psc.utah.gov/

Read: 4 items listed as read in the run's answers, a test read of 567 bytes. Saved copy: scopes/us-ut/work/access/psc-dockets.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (4 items listed as read in the run's answers); the fetch ladder failed on 2026-12-01 (status 504); the fetch ladder worked on 2026-12-01 (route curl); a harvester script failed on 2026-12-01 (status 200; psc docket list); a harvester script failed on 2026-12-01 (status 504; psc docket list).

### Utah PSC filing PDFs (pscdocs.utah.gov)

Address: https://pscdocs.utah.gov/electric/

Read: 8 saved documents, 3 items listed as read in the run's answers, a test read of 69,003 bytes. Saved copy: scopes/us-ut/work/access/pscdocs-filings.pdf.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder failed on 2026-12-01 (status 404); the fetch ladder worked on 2026-12-01 (route curl); a harvester script worked on 2026-12-01 (8 documents saved; us-ut harvest_psc (text)).

### Utah Public Notice Website, statewide notices and agendas for every public body

Address: https://www.utah.gov/pmn/search.html

Read: 12563 saved documents, 4 items listed as read in the run's answers, a test read of 12,378 bytes. Saved copy: scopes/us-ut/work/access/utah-pmn.txt.
Worked through: a harvester script (12563 documents saved; us-ut harvest_local (pmn notice text)).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl); the fetch ladder failed on 2026-12-02 (status 200); the fetch ladder failed on 2026-12-02 (status 404); a harvester script failed on 2026-12-02 (status 200; local record); a harvester script failed on 2026-12-02 (status 404; local record); a harvester script worked on 2026-12-04 (12563 documents saved; us-ut harvest_local (pmn notice text)).

### City and county agendas and minutes on CivicPlus AgendaCenter (Cedar City, Saratoga Springs, Box Elder County, Nephi, Grand County, Eagle Mountain)

Address: https://www.cedarcityut.gov/AgendaCenter

Read: 544 saved documents, 5 items listed as read in the run's answers, a test read of 420,826 bytes. Saved copy: scopes/us-ut/work/access/local-planning-records.txt.
Worked through: a harvester script (544 documents saved; harvest_local: text of the document (plain request 200, Word, Excel or RTF file read)).
Routes tried: the fetch ladder worked on 2026-12-02 (5 items listed as read in the run's answers); a harvester script worked on 2026-12-04 (544 documents saved; harvest_local: text of the document (plain request 200, Word, Excel or RTF file read)).
What a person must do: Fillmore City (HTTP 521 on every route), Tooele County (no host answers), Delta, Juab, Iron and West Jordan post no agenda archive; the Salt Lake County and Utah County portals are script viewers covered only through the statewide notice site. Baird or the reviewer emails each clerk for records that name a plant, from the list in local_records.json not_posted. No script signs in.

### Utah Legals public notices (utahlegals.com)

Address: https://www.utahlegals.com/

Read: 1 items listed as read in the run's answers, a test read of 172,436 bytes. Saved copy: scopes/us-ut/work/access/utah-legals.txt.
Worked through: the fetch ladder (OK).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl); the fetch ladder worked on 2026-12-01 (OK).

### EPA ECHO facility search and detailed facility reports, Utah

Address: https://echo.epa.gov/facilities/facility-search

Read: 1 items listed as read in the run's answers, a test read of 158,334 bytes. Saved copy: scopes/us-ut/work/access/epa-echo.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (1 items listed as read in the run's answers); the fetch ladder worked on 2026-12-01 (route curl).

### EPA RACT/BACT/LAER Clearinghouse (RBLC), Utah determinations

Address: https://cdxoarapps.epa.gov/oar-rblc/

Read: 1 items listed as read in the run's answers, a test read of 738 bytes. Saved copy: scopes/us-ut/work/access/epa-rblc.txt.
Worked through: the fetch ladder (OK).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl); the fetch ladder worked on 2026-12-01 (OK).

### EPA Clean Air Markets Program Data (CAMPD) unit-level emissions and operating data

Address: https://campd.epa.gov/

Read: 3 items listed as read in the run's answers, a test read of 17,200 bytes. Saved copy: scopes/us-ut/work/access/epa-campd.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (3 items listed as read in the run's answers); the fetch ladder worked on 2026-12-01 (route curl).
What a person must do: The DEMO_KEY route is rate limited; a full pull needs a free API key from https://www.epa.gov/power-sector/cam-api-portal, which Baird registers by hand and stores outside the repo. No script registers or signs in for him.

### PacifiCorp integrated resource plans (2025 plan and update) and Utah resource filings

Address: https://www.pacificorp.com/energy/integrated-resource-plan.html

Read: 5 items listed as read in the run's answers, a test read of 55,638 bytes. Saved copy: scopes/us-ut/work/access/pacificorp-irp.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl).

### Intermountain Power Agency, Intermountain Power Project renewal (units 3 and 4, coal units)

Address: https://www.ipautah.com/ipp-renewed/

Read: 1 items listed as read in the run's answers, a test read of 494,189 bytes. Saved copy: scopes/us-ut/work/access/ipa-ipp.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl).

### Utah Associated Municipal Power Systems (UAMPS) projects and resource plan

Address: https://www.uamps.com/

Read: 5 items listed as read in the run's answers, a test read of 119,314 bytes. Saved copy: scopes/us-ut/work/access/uamps.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl); the fetch ladder failed on 2026-12-02 (HTTP 404); a Wayback copy worked on 2026-12-02 (5 saved copies); a search for the document failed (agent gave up: dead: Returns 404 live. fetch.py tried, Wayback copy found and used).

### LADWP and Deseret Power resource plans touching Utah

Address: https://www.ladwp.com/

Read: 4 items listed as read in the run's answers, a test read of 138,885 bytes. Saved copy: scopes/us-ut/work/access/ladwp-deseret.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl).

### Utah cooperatives and municipal electric systems

Address: https://www.umpa.energy/

Read: 3 items listed as read in the run's answers, a test read of 164,825 bytes. Saved copy: scopes/us-ut/work/access/cooperatives-municipals.txt.
Worked through: the fetch ladder (route no_ua_retry).
Routes tried: the fetch ladder worked on 2026-12-01 (route no_ua_retry).

### FERC eLibrary (ownership filings, section 203 applications, market-based rate notices)

Address: https://elibrary.ferc.gov/eLibrary/search

Read: 1 items listed as read in the run's answers, a test read of 22,640 bytes. Saved copy: scopes/us-ut/work/access/ferc-elibrary.txt.
Worked through: the fetch ladder (route cf_clearance).
Routes tried: the fetch ladder worked on 2026-12-01 (route cf_clearance).

### SEC EDGAR full-text search (Berkshire Hathaway Energy, Chevron, Calpine, NRG and data center developers)

Address: https://efts.sec.gov/LATEST/search-index?q=%22Intermountain%20Power%22&forms=10-K,10-Q,8-K

Read: 1 items listed as read in the run's answers, a test read of 49,002 bytes. Saved copy: scopes/us-ut/work/access/sec-edgar.txt.
Worked through: the fetch ladder (route sec_declared_ua).
Routes tried: the fetch ladder worked on 2026-12-01 (route sec_declared_ua).

### EIA-860M newest monthly generator file

Address: https://www.eia.gov/electricity/data/eia860m/

Read: 2 items listed as read in the run's answers, a test read of 93,626 bytes. Saved copy: scopes/us-ut/work/access/eia-860m.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl).

### EIA-860 annual survey, ownership and plant tables

Address: https://www.eia.gov/electricity/data/eia860/

Read: 1 items listed as read in the run's answers, a test read of 67,543 bytes. Saved copy: scopes/us-ut/work/access/eia-860.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl); a harvester script worked on 2026-12-01 (1 items listed as read in the run's answers).

### Environmental Integrity Project Oil and Gas Watch, Utah power plant projects

Address: https://oilandgaswatch.org/

Read: 2 items listed as read in the run's answers, a test read of 21,612 bytes. Saved copy: scopes/us-ut/work/access/eip-oil-gas-watch.txt.
Worked through: the fetch ladder (OK).
Routes tried: the fetch ladder worked on 2026-12-01 (route disk_cache); the fetch ladder worked on 2026-12-01 (OK).

### Utah Office of Energy Development and Operation Gigawatt

Address: https://energy.utah.gov/

Read: 1 items listed as read in the run's answers, a test read of 118,474 bytes. Saved copy: scopes/us-ut/work/access/utah-energy-office.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl).

### Possible updates sheet, Utah rows

Address: https://docs.google.com/spreadsheets/d/1GAXwGdI0UFeW9mFSxJhhR6MRBW7VDtlWBqsooVZyUzs

Read: 1 items listed as read in the run's answers.
Worked through: the fetch ladder (route gws-gem).
Routes tried: the fetch ladder worked on 2026-12-01 (route gws-gem); a harvester script worked on 2026-12-01 (1 items listed as read in the run's answers).

### Captive LNG sheet, Utah rows

Address: https://docs.google.com/spreadsheets/d/19YvVT918PYHq_DkdvKWtoXYJ2Xl7l7R3

Read: 1 items listed as read in the run's answers.
Worked through: the fetch ladder (route gws-gem).
Routes tried: the fetch ladder worked on 2026-12-01 (route gws-gem); a harvester script worked on 2026-12-01 (1 items listed as read in the run's answers).

### Data center gas generation in Utah

Address: https://www.datacenterdynamics.com/en/search/?q=Utah%20gas%20turbines

Read: 41 items listed as read in the run's answers, a test read of 107,759 bytes. Saved copy: scopes/us-ut/work/access/data-centers.txt.
Worked through: the fetch ladder (route cf_clearance).
Routes tried: the fetch ladder worked on 2026-12-01 (route cf_clearance).

### Utah news for power plant announcements (Salt Lake Tribune, Deseret News, KSL, Utah News Dispatch, Standard-Examiner, Daily Herald, Utility Dive, RTO Insider, Data Center Dynamics)

Address: https://www.sltrib.com/search/?q=gas+plant

Read: 1 items listed as read in the run's answers, a test read of 32,791 bytes. Saved copy: scopes/us-ut/work/access/state-news.txt.
Worked through: the fetch ladder (route curl).
Routes tried: the fetch ladder worked on 2026-12-01 (route curl).

## Opened only in part

None.

## Could not open

### PacifiCorp OASIS generator interconnection queue (live posting)

Address: https://www.oasis.oati.com/ppw/index.html

Read: 6 items listed as read in the run's answers, a test read of 455 bytes. Saved copy: scopes/us-ut/work/access/pacificorp-oasis.txt.
Routes tried: the fetch ladder failed on 2026-12-01 (status 200); a full Chrome page load failed on 2026-12-10 (Chrome load answered 000 with 145196 characters); another form of the address failed on 2026-12-10 (no variant opened: https://oasis.oati.com/ppw/index.html: 000; https://oasis.oati.com/ppw/index.html/: 000; https://www.oasis.oati.com/ppw/index.html/: 404; http://oasis.oati.com/ppw/index.html: 000; http://oasis.oati.com/ppw/index.html/: 000; http://www.oasis.oati.com/ppw/index.html: 000; http://www.oasis.oati.com/ppw/index.html/: 000); a Wayback copy worked on 2026-12-10 (saved copy https://web.archive.org/web/20250428045054/http://www.oasis.oati.com/ppw/index.html); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy ok (saved copy https://web.archive.org/web/20250428045054/http://www.oasis.oati.com/ppw/index.html); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.
What a person must do: The OATI OASIS page is a script shell that needs a browser and an insecure-certificate route; Baird opens it by hand in Chrome and pastes the active gas rows, or the batch answers from the Queued Up copy and says so. No script signs in.

### cited page on pub-utahcounty.escribemeetings.com

Address: https://pub-utahcounty.escribemeetings.com/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-02 (HTTP 000); a full Chrome page load failed on 2026-12-10 (Chrome load answered 000 with 185548 characters); another form of the address failed on 2026-12-10 (no variant opened: https://pub-utahcounty.escribemeetings.com//: 000; https://www.pub-utahcounty.escribemeetings.com/: 000; https://www.pub-utahcounty.escribemeetings.com//: 000; http://pub-utahcounty.escribemeetings.com/: 000; http://pub-utahcounty.escribemeetings.com//: 000; http://www.pub-utahcounty.escribemeetings.com/: 000; http://www.pub-utahcounty.escribemeetings.com//: 000); a Wayback copy failed on 2026-12-02 (no saved copy); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)); a search for the document failed (agent gave up: dead: No answer on three host forms; Utah County moved to agenda.utahcounty.gov).
Archives: a Wayback copy fail (no saved copy); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.

### cited page on thestratosproject.com

Address: https://thestratosproject.com/

Read: nothing counted.
Routes tried: the fetch ladder failed on 2026-12-01 (HTTP 404); a full Chrome page load failed on 2026-12-10 (retry next chase: the shared Chrome lock was held for over 2 minutes); another form of the address failed on 2026-12-10 (no variant opened: https://thestratosproject.com//: 404; https://www.thestratosproject.com/: 404; https://www.thestratosproject.com//: 404; http://thestratosproject.com/: 404; http://thestratosproject.com//: 404; http://www.thestratosproject.com/: 404; http://www.thestratosproject.com//: 404); a Wayback copy worked on 2026-12-01 (6 saved copies); archive.today failed on 2026-12-10 (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Archives: a Wayback copy ok (6 saved copies); archive.today fail (archive.today answered 200 and gave no copy (it often asks a script for a puzzle)).
Other copies looked for: none recorded.
Still to try: the site's own data call, another copy of the document.
