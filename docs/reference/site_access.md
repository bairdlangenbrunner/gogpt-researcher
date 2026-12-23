# Site access playbook

The research has to read every page and document a person at a desk could read. When a page will not open for a script, that is a fact about the tool, not about the page. This file says how to get in, what each kind of failure means, and which sites have needed what. It grows with every country.

## The ladder `fetch.py` climbs on its own

`url_verifier.py`, `harvest_permits.py` and every research agent fetch through `scripts/fetch.py`. For an ad hoc check:

```bash
python scripts/fetch.py <url> --head 3000      # the whole ladder; the notes line says which step worked
python scripts/fetch.py <url> --render --text  # force the real-Chrome step
```

1. Plain curl with a browser user agent.
2. A plain "429 Too Many Requests" is a queue. It is waited out with growing pauses, one process per server at a time.
3. A 401, 403, 406 or a bot-check page: retry with the network fingerprint of Chrome, then Firefox (`curl_cffi`).
4. A JavaScript challenge (Cloudflare, Imperva): a real Chrome earns the cookie and curl retries with it.
5. Still walled: the page is opened in a real Chrome and read as a person's browser sees it. The cookies Chrome earns are kept, so later pages on that host open with plain curl again.
6. Only then does `url_verifier.py` turn to the Internet Archive. It looks for up to three different saved copies, newest first, and passes if any of them shows the value. A pass keeps the live address as the citation.

MDEQ's enSearch Online (`opcgis.deq.state.ms.us/ensearchonline`) is a WebForms site: a GET for the hidden form state, then a POST of the filled form (`scopes/us-ms/harvest_permits.py`). The activity search returns every application and issued permit since 2021, the active permit search takes air permit types and SIC codes, the public notice page has about 20 Wayback copies, and each facility page links its permit PDFs. The Permit Board agendas and minutes are PDF files on one page per year at www.mdeq.ms.gov, many of them scanned. The 2021 minutes page is missing from the minutes index.

The TVA OASIS (www.oasis.oati.com/tva/) is a script app inside a frame, and its server certificate fails a plain curl check (`fetch.py` falls back to `insecure_tls`). Its documents are plain files under `https://www.oasis.oati.com/woa/docs/TVA/TVAdocs/`. The interconnection queue was posted there as `OASIS_CurrentQueue.pdf` and `CurrentQ.pdf`, both 404 on the live site on 2026-10-23. List the folder in the Wayback index (`url=oasis.oati.com/woa/docs/TVA&matchType=prefix`) to find the newest queue and quarterly meeting files.

Every OATI OASIS provider's public folders can be listed without an account (found 2026-11-19 for PNM and Tri-State). First load `https://www.oasis.oati.com/webSmartOASIS/HomePage?ProviderName=<P>&Homepage=1` with a cookie jar; without `&Homepage=1` it sends you to a not-signed-in page. Then POST `https://www.oasis.oati.com/webSmartOASIS/HomePage/GetData` with the form body `providerName=<P>&group=-1&Public=1&node=root` (and `node=<folder id>` to open a folder). Send three headers: `X-Requested-With: XMLHttpRequest`, a Referer of the Homepage=1 address, `rcpt` set to the `woaUserID` cookie (or `99Chwn9V0xUS3I` when none is set), and `rcpi` set to a Java-style string hash (`h = (h << 5) - h + ord(c)`, 32-bit) of `/HomePage/GetData` plus the URL-decoded body with spaces removed, plus the `rcpt` value. Without them the server answers 403. The certificate chain is incomplete, so turn checks off. Files download from `https://www.oasis.oati.com/woa/docs/<P>/<P>docs/<file name>`. PNM's monthly request list is in Generation Interconnection-Transmission Delivery, Status of Interconnection Studies; Tri-State's lists are in Open Access Transmission Tariff, OATT Queues.

Links already in the database get the same ladder before every sweep: `check_existing_links.py --state <State>` (or `--country`) runs each Data Source link in the export through `fetch.py`, looks up a saved copy for every dead one, and stages the saved-copy address when it still states the value. A blocked or dead link with no saved copy becomes a task on the plant's brief.

Two things make the ladder learn:

- **Learned routes.** Each host that needed more than plain curl is written to `work/fetch_routes.json` with the step that worked. The next fetch to that host starts there.
- **The disk cache.** Any page that needed Chrome or a long wait, and every page from a throttled host, is kept in `work/fetch_cache/` for 30 days.

`LNGCT_NO_BROWSER=1` turns off the Chrome steps for runs nobody is watching.

Chrome works out of sight. By default it opens no window of its own and loads each page behind everything else, so it never takes focus. `LNGCT_BROWSER_MODE=headless` runs it with no window at all, and `LNGCT_BROWSER_MODE=visible` brings back the window in front. Signing in (`--login`) always opens a visible window. `python scripts/browser_mode_probe.py` loads one walled page of each kind in each mode, each in a fresh profile. It reports whether the wall cleared and whether Chrome ever came to the front. On 2026-10-07 the background and headless modes both cleared Cloudflare, AWS WAF, the energate puzzle page and the Cylex page, and neither came to the front. The DataDome check on waz.de was not tested, because the waz.de home page does not show it.

## What each failure means and what to do

Run `python scripts/access_audit.py <batch dir> --retry` at the end of a batch. It reads every failed citation check, and every page `fetch.py` could not open while the batch ran (logged to `work/fetch_failures.jsonl`, so pages an agent tried and gave up on show up too). It sorts each one into one of these kinds and re-runs it with the ladder as it is now.

| Kind | What it looks like | What to do |
|---|---|---|
| Rate limit | 429 that outlasts the waits | Run again later. If the host always throttles, add it to the paced hosts in `fetch.py` and harvest its pages before research starts, as with the German permit register. Meanwhile look for a copy of the same document on another site (see below). |
| Bot wall | 401, 403, 406, "Just a moment", "Access denied", a captcha page | The ladder passes most of these. If even Chrome is stopped, use the archive and record the host below. |
| Sign-in wall | A free or paid account is needed for the full text | A person signs in once: `python scripts/cf_clearance.py --login <site address>`. Chrome opens; sign in and close the tab. The session is kept and every later fetch to that site reads as that reader. The script never types a password. Creating an account is the user's call. |
| Geographic or network block | "The URL you requested has been blocked" even in Chrome | Use the archive. An in-country connection also works: curl honors the `https_proxy` setting. |
| Gone | 404, 410, or a "page not found" page | Search the site for the moved page. Official notices are often taken down after the display period, so look for the same document in the permit register or the agency's own archive. The verifier names an archived copy that still shows the value. A web.archive.org snapshot address is always citable (Baird 2026-10-22): verify the snapshot address itself and cite it, and prefer a live copy of the same document when one exists. |
| Dead host | No connection at all, or the domain no longer exists | The archive. Companies that merged or renamed usually moved their press archive to the new domain. |
| Server error | 400 or 5xx | Try again later. If it persists, the site was rebuilt. Search for the document title to find its new address. |
| Empty record | The page opens but shows the site's "no record" template, such as the permit register's "Keine Detailinformationen verfügbar" | The record may have been taken down, or the server sent the template under load. It is never cached. Try again later, open the record's documents by their own addresses, and look for a copy on another site (see below). |
| Old encryption | The secure connection fails | `fetch.py` retries without checking the certificate and notes `insecure_tls`. The page content is real. |
| Scanned PDF with no text | "PDF has no extractable text" | Check the OCR language packs (`fetch.OCR_LANG`); add the country's language. |
| Archive refused | The archive lookup failed or showed "Temporarily Offline" | The archive goes down for minutes at a time. Run again later. This is never a verdict on the page. |
| Value missing | The page opened but the claimed value is not on it | Usually a research question. Some pages fill in their text with JavaScript; `access_audit.py --retry --render-missing` reopens them in Chrome. |

## When one site will not give it up, find the copy

A person who cannot open a document on one site looks for it somewhere else. Official documents are almost never published once. A permit notice goes on the national register, the permit authority's notice page, the official gazette and often the town's website. A company filing goes to the regulator and the company's own site. A press release is re-posted by trade papers.

- Search the web for the document's exact file name or its title in quotes. This finds copies on other hosts directly.
- Search for the town or plant with the local word for "public notice" or "permit decision", plus the authority's name.
- Cite the copy that opens. It is the same document from an official publisher, so it is a full source, not an archive stand-in. Two copies of one document still count as one source.
- Write the hosts that carried copies into the country note, by state or region. The next batch in that country starts there.

`harvest_permits.py` says this in a plant's summary whenever a register page or file could not be saved.

## Sites that have needed something special

Add a row whenever a host needs more than plain curl, and copy anything country specific into that country's note under "Site access".

| Country | Host | What it needs | Seen |
|---|---|---|---|
| Germany | uvp-verbund.de and the uvp.<state>.de front ends | Throttles almost every request. Paced, cached, harvested ahead with `harvest_permits.py`. | 2026-10-05 |
| United States (Iowa) | idnraqrr.iowadnr.gov | Nothing special: plain pages that curl reads. The search page looks like a script form, but each facility has a page at ConstructionPermit?id=N and the directory endpoint lists every id. Permit PDFs come from the Download links. A permit rescinded later answers HTTP 500 on its Download link; the permit table row still stands as evidence. Details in the Iowa note. | 2026-10-19 |
| United States (Iowa) | programs.iowadnr.gov/easyair | The list of applications under review pages by form post (`scopes/us-ia/harvest_permits.py` does it). Each submitted form is a plain GET on the report viewer: `Public/EnSuite/Shared/Pages/Util/ServerRptViewer.aspx?sr=%2fIDNR%2fReports%2fEASY%2fRPT_Construction_Application&SUBMISSION_RID=N`, or `RPT_Construction_Pre_Application&SUBMISSION_RID=N&SUB_FORM_RID=M` for a pre-application. It returns a PDF with the equipment, manufacturer, model and nameplate MW. A pre-application can name a draft application; read that one too. | 2026-10-19 |
| United States (Iowa) | aqbi.linncounty.org, airquality.polkcountyiowa.gov | County air programs for Cedar Rapids and Des Moines. Linn's tables load from a JSON address (`IssuedPermits/GetTableData`, `ApplicationsUnderReview/GetTableData`, posted with `length=-1`). Polk's notices are plain pages: `Pages/ConstructionDrafts.aspx`, each with `ConstructionDetails.aspx?Permitid=N`. | 2026-10-19 |
| Germany | energate-messenger.de | A browser puzzle on the first visit; Chrome solves it and curl reuses the cookie. Full article text needs a free account (sign-in mode). | 2026-10-06 |
| Germany | waz.de, waz-online.de | DataDome bot check. Chrome passes it once and curl reuses the cookie. | 2026-10-06 |
| Germany | chemieindustrie-online.de | Answers 406 to curl. The Chrome fingerprint passes. | 2026-10-06 |
| Germany | uniper.energy | The Chrome fingerprint. Old file addresses answer "Access denied" instead of "not found"; take the current link from the reports page. | 2026-10-05 |
| Germany | waerme.hamburg, hamburger-energiewerke.de | A network block that stops even Chrome. Archive, or an in-country connection. | 2026-10-06 |
| United States (Wisconsin) | apps.psc.wi.gov, psc.wi.gov | A bare User-Agent gets a 404 page. A browser User-Agent plus Accept-Language answers with plain requests, no cookie. The docket title is in the Search Criteria box of the one-docket page (Docket ID row); statewide lists carry no titles and run 25 to 110 MB. Documents are viewdoc.aspx?docid=N (citable as apps.psc.wi.gov/pages/viewdoc.htm?docid=N). docketDetail.htm and pages/viewdoc.htm are script redirect stubs, never a title source. Commission case pages are found through HighlightedCases.aspx, not guessed. | 2026-11-17 |
| United States (Wisconsin) | apps.dnr.wi.gov (WARP) | Plain requests with a browser User-Agent. The facility page address uses the DNR's own number, not the facility id (id=<FID> answers 500), so search by facility id and follow the postback. Inactive and withdrawn permits show only after the inactive checkbox is turned on. AM_DownloadObject.aspx?id=N downloads anonymously by GET (HEAD answers 500). The notice feeds carry staff emails; never copy them into committed output. `scopes/us-wi/harvest_permits.py`. | 2026-11-17 |
| United States (Wisconsin) | cdxoarapps.epa.gov, echodata.epa.gov | Plain requests. The RBLC moved to cdxoarapps.epa.gov/oar-rblc/ (the old cfpub.epa.gov address answers 404); its JSON search is a POST to /oar-rblc/api/rblc/keyword-search. | 2026-11-17 |
| United States (Wisconsin) | jsonline.com, sheboyganpress.com, greenbaypressgazette.com (Gannett) | Plain and impersonated requests answer 402 'Access Restricted'. fetch.py treats 402 as a bot wall (2026-11-17) and the Chrome render reads the article and the news sitemap. | 2026-11-17 |
| United States (Wisconsin) | apps.dfi.wi.gov | Cloudflare. The form loads with an impersonated client; the results page loads only through the Chrome render. | 2026-11-17 |
| United States (Wisconsin) | investor.wecenergygroup.com | Answers 403 to plain requests; the impersonated client passes. | 2026-11-17 |
| United States (Wisconsin) | racinecounty.gov, wrightstown.us, brillionwi.gov, portwashingtonwi.gov | Bot challenges (Racine County is an Akamai bm-verify page); the Chrome render passes. townofparis.org answered 504 on the render and dodgecounty may need it too. | 2026-11-17 |
| United States (Wisconsin) | janesvillewi.gov, beloitwi.gov, Caledonia eboard | Laserfiche, PowerDMS or script portals with no listing a script reads. A person opens them; each becomes a not_posted line in the local records harvest. | 2026-11-17 |
| United States (New Mexico) | downloads.regulations.gov, www.epa.gov/publicnotices | The docket PDFs load through `fetch.py` (they answered 403 to plain requests on 2026-11-17). The listing API is `api.regulations.gov/v4/documents?filter[docketId]=<docket>` and needs a key (DEMO_KEY allows 10 calls an hour); each document's file is `downloads.regulations.gov/<document id>/content.pdf`. EPA takes its public notice pages down after the comment period. Use the region's permit actions table (Region 9: www.epa.gov/caa-permitting/r9-caa-permit-actions, docket number, final date and status per row) and the archive copy of the notice page, which states the capacity, units and site. | 2026-11-17 |
| United States (New Mexico) | Local government portals | Grant County's CivicPlus agenda center is empty; its agendas page embeds the CivicClerk portal (open API at grantconm.api.civicclerk.com/v1). CivicWeb type pages show one meeting each; the full list is the portal's Services/MeetingsService.svc/meetings?from=&to= JSON. The Albuquerque Development Commission's Legistar body holds no meetings; its documents are on cabq.gov/mra/albuquerque-development-commission. | 2026-11-17 |
| Germany | bra.nrw.de (district government public notices) | Notices are withdrawn after the display period and then answer 403 or 404. Use the permit register copy. | 2026-10-06 |
| Germany | neukieritzsch.de, lds.sachsen.de, lvwa.sachsen-anhalt.de, rp-darmstadt.hessen.de, regierung-schwaben.bayern.de and other authority and town sites | Plain curl. They re-post the permit register's notices and files without throttling. The country note lists them by state. | 2026-10-06 |
| Germany | pressearchiv.steag.com, kraftwerk-saarbruecken.com, pq-energy.com | Domains gone. Archive copies exist for some pages. Live replacements: cms.law and energie-saarlorlux.com carry the Steag and Saarbrücken facts, the Swabia government's reports carry PQ Gundelfingen. | 2026-10-06 |
| Germany | web2.cylex.de (business directory) | Opens only in a real Chrome. Learned route `browser_render`. | 2026-10-06 |
| Germany | infraserv.com | Old press release addresses answer 500. Releases moved to `/de/medien/pressemeldungen/`. | 2026-10-06 |
| United States | eia.gov (EIA-860M page) | Plain curl, but the page lists links for months not yet published, and those redirect (301) to an HTML landing page instead of answering 404. `eia860m.py` refuses redirects and checks the content type, so a download is only kept when it is a spreadsheet. | 2026-10-06 |
| United States | elibrary.ferc.gov | The file list page is a JavaScript shell with no document text, even in Chrome. `fetch.py` reads a `filelist?accession_number=` address through the site's own file API and returns the filing's first PDF, so cite the file list address. Search with the `eLibraryWebAPI/api/Search/AdvancedSearch` API. Officer reports filed under 18 C.F.R. 45.9 by a utility holding company list the project companies it controls, which ties a queue applicant company to its parent. | 2026-10-30 |
| United States (Illinois) | webapps.illinois.gov/EPA/DocumentExplorer, docuware7.illinois.gov | Document Explorer is a script form that only searches by facility, but every record page (`Documents/Index/<interest ID>`) links into a DocuWare cabinet with a plain query API. `scripts/iepa_docuware.py` holds the client: `bootstrap` opens one record page in Playwright to mint the cabinet session (`work/iepa_dw_session.json`), then queries by site ID, site name, document category (03K final air permit, 03M application, 03N correspondence) and date, downloads PDFs and renders pages for OCR when a scan has no text layer. A stale session answers HTTP 500 with "cryptographic operation" and the client re-bootstraps. `fetch.py` reads a record page through the same session (note `iepa_docuware`), so the record page is the address to cite; `scopes/us-il/harvest_permits.py` is the harvester. A `?dwdocid=` address is looked up as its own cabinet query, because a big record (Invenergy Nelson has over 200 documents) is cut off before its newest documents otherwise. | 2026-10-30 |
| United States (Oklahoma) | applications.deq.ok.gov/PermitsPublicReview (DEQ Permits for Public Review) | The certificate chain fails verification, so read it with certificate checks off (`verify=False`); `access_check.py` route `insecure_tls`. One plain table of every permit under review, all divisions; the air quality rows feed `scopes/us-ok/harvest_permits.py`. The staff name column is not kept. | 2026-11-03 |
| United States (Oklahoma) | okdeqonbaseexternal.databankcloud.com/pav (DEQ OnBase document search) | Answers 403 to any client without a Chrome user agent. Search is `POST api/CustomQuery/KeywordSearch` with QueryID 262 and keywords for object id, permit number (base plus `*`), facility or company; a date sweep sends no keywords with `FromDate` and `ToDate` (a `DateRange` body answers 400). A document downloads from `api/Document/<quoted ID>/?ViewerMode=PDF&ForceDownload=true`, and that address is citable, but the IDs change on every search, so re-run the search rather than reuse an old address. | 2026-11-03 |
| United States (Oklahoma) | applications.deq.ok.gov/permitspublic (DEQ public notice store) | Same failing certificate as the review table; read with checks off. No search: documents are numbered PDFs at `storedpermits/<n>.pdf`, dense from about 7916 to 9270 in 2026 and sparse below. A HEAD request answers 200 or 404, so probe the numbers and read only the hits; `scopes/us-ok/harvest_permits.py` keeps the text of each in `work/permits/notices/`. The index page is an ASP.NET table of the notices open now with latitude and longitude. | 2026-11-04 |
| United States (Oklahoma) | oklahoma.gov/content/dam/ok/en/deq/documents/air-quality (DEQ permit lists and public comment PDFs) | Plain curl. Four CSV lists (`Permits_In_Active_Review2.csv`, `Permits_Issued_During_Past_Year.csv`, `Petition_List2.csv`, `Permits_issued_PSD_permits.csv`); the PSD list is UTF-8 with a byte order mark, the others Latin-1. Comment PDFs are `<Facility in title case>-<permit>.pdf`; the folder cannot be listed (`.json` gives metadata only, `.1.json` answers 404) and names are case-sensitive, so a miss proves nothing. | 2026-11-04 |
| United States (Oklahoma) | oklahoma.gov/occ/court-dockets (Corporation Commission daily dockets) | Plain curl. One PDF per hearing day and courtroom, linked from `docket-results.html` (unescape the page first). Only the `-pud` files hold utility causes. An unlinked date answers a 404 page, so the index links are the list; never guess an address. | 2026-11-04 |
| United States (Oklahoma) | public.occ.ok.gov (Laserfiche WebLink, the Corporation Commission's document store) | No sign-in needed, but the services answer only with the cookie the welcome page sets: open `Welcome.aspx?dbid=0&repo=OCC` in a `requests.Session`, then post JSON to `SearchService.aspx/GetSearchListing` (headers `Content-Type: application/json`, `X-Lf-Suppress-Login-Redirect: 1`; `searchUuid` empty, `sortOrder` 0, or it answers 500) with any Laserfiche search string: `{LF:Name="PUD2026-000073*"}` lists a cause's filings, a Case Number field search its imaged orders, an ECF Docket Date range with ECF Division PUD a month of orders. Folder browsing returns empty lists; search is the only way in. An electronic filing (`entryProperties` says "0 pages") reads as a text PDF from `ElectronicFile.aspx?docid=<id>&dbid=0&repo=OCC` with no cookie, so cite that. An imaged order (a page count) is cited by its `DocView.aspx?id=<id>&dbid=0&repo=OCC` address, a script shell with no text; `fetch.py` reads it through the `occ_weblink` rule, which asks `DocumentService.aspx/GetBasicDocumentInfo` for the page count and `GetTextHtmlForPage` for each page's OCR text. Some pages have none, so a short order can come back short. The PDF export (`StartExport`, `GetExportJob`) never finished and answered HTML; don't use it. `access_check.py` proves the store with the `warm` field; `scopes/us-ok/harvest_psc.py` sweeps it. | 2026-11-04 |
| United States (Kentucky) | psc.ky.gov (Public Service Commission) | Plain curl, no sign-in. One page per year lists every case (`Case/searchCases/<year>`, with a filing date for each case); each case has a filings page (`Case/ViewCaseFilings/<case>`, the `tblCaseFiles` table with received dates and open PDF links) and sibling `Public`, `Hearings` and `Post` tabs (post-case correspondence such as construction notices and quarterly reports). Electronic filings are text PDFs under `pscecf/<case>/<filer email, percent-encoded>/<timestamp>/`, scanned filings and orders under `pscscf/<year>%20Cases/<case>/` (sometimes lowercase `cases`, sometimes a double slash). `ViewCaseDetails` redirects and the utility master search POST answers 500; the search form (`POST Case/SearchCases`, exact company text with a trailing space, CaseCode GUID) answered 500 on 2026-11-04. `scopes/us-ky/harvest_psc.py` sweeps it. | 2026-11-04 |
| United States (Kentucky) | dep.gateway.ky.gov/eSearch (Department for Environmental Protection permit record) | A script shell over a plain JSON API at `eSearch.WebApi/api/`: `POST AgencyInterest/Search` by name, `POST IssuedApprovals/Search` and `PendingApproval/Search` (JSON body with AgencyId, AgencyName, County, Municipality, Program, ActivityType, LastIssuedDays), `GET IssuedApproval/Lookup/<Programs|ActivityTypes|Counties|Municipalities>`, document lists at `issuedapprovals/Document/<percent-encoded JSON>` (unencoded JSON answers 400), PDFs at `documentGenerate/getDocument/<SourceDocId>` with plain curl. No full-text search. Jefferson County air permits are not here (Louisville APCD). `scopes/us-ky/harvest_permits.py` is the harvester. | 2026-11-04 |
| United States (Kentucky) | louisvilleky.gov (Louisville Metro: APCD permits and notices, planning pages) | Bot challenge to plain curl; the Chrome fingerprint passes (`cf_impersonate`). The active permit list and the proposed-actions page are plain lists of PDF links once loaded, and the PDFs download with plain curl. | 2026-11-04 |
| United States (Kentucky) | tva.com, omu.org, kentuckylantern.com, nkytribune.com, unioncountyky.org | Bot challenge to plain curl; the Chrome fingerprint passes. | 2026-11-04 |
| United States (Kentucky) | courier-journal.com, kentucky.com, thegleaner.com (Gannett and McClatchy papers) | Answer 402 to plain fetch and `fetch.py` does not escalate on a 402; run with `--render`. bizjournals.com, whas11.com and webstercountyky.com need the full Chrome page load (`browser_render`). | 2026-11-04 |
| United States (Kentucky) | pulaskigov.com, mccrackencountyky.gov, kypublicnotice.com | Answer 405 or 406 to a bare user agent; a Chrome user agent passes. McCracken County PDFs answer 404 to a plain GET and load through `fetch.py`. The public notice search is a POST to `index.php/main/search` after a cookie-jar GET of the home page; always set the date fields. | 2026-11-04 |
| United States (Kentucky) | louisville.legistar.com, madisonvilleky.civicclerk.com | Open APIs with no sign-in: Legistar at `webapi.legistar.com/v1/louisville/Events` (filter by EventBodyName; PDFs on legistar2.granicus.com), CivicClerk at `madisonvilleky.api.civicclerk.com/v1/Events` with `Meetings/GetMeetingFileStream(fileId=N,plainText=false)` for the files. Many other Kentucky county minutes are scans with no text layer (`pdftoppm -r 150 -png` then `tesseract`). `scopes/us-ky/harvest_local.py` reads both APIs, the CivicPlus AgendaCenter sites and the county WordPress media APIs (`/wp-json/wp/v2/media`). | 2026-11-04 |
| United States (Kentucky) | paducahpower.com, oasis.oati.com | The certificate fails verification; read with checks off (`insecure_tls`). The OASIS public folders open without an account through the GetData call described above (corrected 2026-11-19). | 2026-11-04 |
| United States (New Mexico) | rsmt.air.net.env.nm.gov (NMED APMAP) and cloud.env.nm.gov (its document collections) | APMAP is a map over an open JSON service (`get-facility-name-wildcards?facility=<name>` and the facility list on the azurewebsites host the map calls). The document search on cloud.env.nm.gov answers 403 unless the request carries a Chrome user agent and the Referer `https://rsmt.air.net.env.nm.gov/`; its key is read from the site's `utils.js`. `scopes/us-nm/harvest_permits.py` does all of it. | 2026-11-17 |
| United States (New Mexico) | coda.io (NMED Air Quality Bureau tables) | The published tables load rows only over a browser websocket, and the Coda API answers 401 without a personal token. `scopes/us-nm/coda_browser.py` reads a whole table in the installed Chrome: a 4,500 pixel wide window so every column draws, scroll the table's own scroll box, keep rows by `data-row-id`. | 2026-11-19 |
| United States (New Mexico) | cloud.env.nm.gov (NMED permit files) | Each facility's collection lists its documents; applications are .zip files of PDFs that `harvest_permits.py` skips, so unzip them to read the equipment table. A zip cannot be cited; cite the approval letter or the collection page. | 2026-11-19 |
| United States (New Mexico) | onbase.cabq.gov (Albuquerque OnBase) | Same OnBase interface as Oklahoma: `POST /publicaccess/api/CustomQuery/KeywordSearch` with QueryID 136 (keyword 412 board, 413 record type, 415 date), then `GET /publicaccess/api/Document/<ID>?ViewerMode=PDF`. | 2026-11-19 |
| United States (New Mexico) | e360.prc.nm.gov (Public Regulation Commission PRCe360) | A script portal over an open guest JSON API: an empty search lists every case in the guest index (about 2023 on; older cases such as 20-00194-UT are not there), and each document downloads through a token request whose body is in `scopes/us-nm/harvest_prc.py`. The old e-docket addresses are dead. | 2026-11-17 |
| United States (New Mexico) | enterprise.sos.nm.gov (Secretary of State business search) | A Cloudflare Turnstile check on the search; no script passes it. A person looks companies up by hand. | 2026-11-17 |
| United States (New Mexico) | newmexicopublicnotices.com | The press association's notice site (the nmpress.org page is gone). An ASP.NET form with the session in the path; results go to Search.aspx and Details.aspx. | 2026-11-17 |
| United States (New Mexico) | sourcenm.com, cityofcarlsbadnm.com, sanjuancountynm.gov | Bot challenge to plain curl; the Chrome fingerprint passes. lcsun-news.com is a Gannett paper (402; run with `--render`). | 2026-11-17 |
| United States (Virginia) | scc.virginia.gov (State Corporation Commission docket search) | A single-page app over an open Breeze OData API: `https://www.scc.virginia.gov/DocketSearchAPI/breeze/CASES_ESTABDATE/GetCasesEstDate?$filter=Case_Number eq 'PUR-2026-00102'` (or `substringof('<text>',Case_Caption) eq true`) returns case number, caption, date and `MATTER_NO` with plain curl. Documents download from `https://www.scc.virginia.gov/docketsearch/DOCS/<File>` once every `!` in the file name is written as `%21`; an unencoded name answers 403. | 2026-12-02 |
| United States (Virginia) | permits.virginia.gov (Virginia Permit Transparency) | Plain `curl` works; `curl_cffi` fails with certificate error 60 because the server sends an incomplete chain. An anonymous form POST to `/Permit/SearchDatatable` (`primarySearch`, `agencyIds[]`=3 for DEQ) returns JSON; it looks recent-only. www.deq.virginia.gov needs `cf_impersonate`, and its permit tables link PDFs at `/home/showpublisheddocument/<id>/<token>` (the weekly applications xlsx token changes on refresh). | 2026-11-24 |
| United States (Georgia) | air.gaepd.org (Georgia air permits; permitsearch.gaepd.org redirects here) | Open, no sign-in. `/Permits/Search?Name=<partial name>&Permit=&DateFrom=&DateTo=` is a plain GET and the page embeds the full facility list as JSON. `/Permits/View/OP-<id>` and `/Permits/View/ON-<id>` return the permit PDF and the narrative PDF directly. Plain curl works. | 2026-11-24 |
| United States (Georgia) | psc.ga.gov (Georgia Public Service Commission) | Plain curl and `fetch.py` both work. The docket page fills its document table from JSON at `/search/service-facts-docket/?docketId=<n>&sortDirection=DESC&sortColumn=&searchText=&pageSize=<n>` (`resultsCount`, `resultsItems` with `documentId`). Each document's file is `services.psc.ga.gov/api/v1/External/Public/Get/Document/DownloadFile/<documentId>/<attachmentId>`, which `fetch.py` opens (a large zip can come back). | 2026-11-24 |
| United States (Utah) | daqpermitting.utah.gov (Utah air permit register) | a Spring app whose tabs are DataTables fed by a POST. GET the tab with a cookie jar, read the hidden `_csrf` and `reportType`, then POST `/ajax_report_data` with `reportType`, `startDate` as the page's own quoted literal (`"07/01/1900"`, an empty or unquoted date gives HTTP 500), an empty `endDate`, `_csrf` and `X-Requested-With: XMLHttpRequest`. Returns every approval order since 2008 as JSON with `DocViewer?IntDocID=` PDF links. | 2026-11-24 |
| United States (Utah) | psc.utah.gov, pscdocs.utah.gov, www.utah.gov/pmn, deq.utah.gov | psc.utah.gov answers 403 to plain curl; `fetch.py` passes, and its WordPress JSON (`/wp-json/wp/v2/posts`) gives 40 posts a page. Filed documents on pscdocs.utah.gov are plain GETs. The public meeting notice search on www.utah.gov/pmn is a POST that needs the form's csrf token from a cookie-jar GET. deq.utah.gov reads through `fetch.py`. Eagle Mountain City and Salt Lake County post meetings on CivicClerk, whose open OData API (`eaglemountainut.api.civicclerk.com/v1/Events`, `saltlakecounty.api.civicclerk.com/v1/Events`) lists every meeting and file with no sign-in. Eagle Mountain's old `/AgendaCenter` address is a 404, and Grand County's AgendaCenter holds nothing after 2022. | 2026-12-02 |
| United States (Arizona) | azdeq.gov, legacy.azdeq.gov, air.azdeq.gov, megasearch.azdeq.gov, pinal.gov, maricopa.gov, pima.gov | ADEQ, Pinal County and Maricopa County pages need the Chrome fingerprint (`cf_impersonate`); MegaSearch and air.azdeq.gov also want a clearance cookie (`cf_clearance`). pima.gov loads only as a full Chrome page (`browser_render`). | 2026-12-02 |
| United States (Arizona) | efiling.azcc.gov, docket.images.azcc.gov (Corporation Commission eDocket) | Plain curl. Docket data is JSON at `efiling.azcc.gov/api/edocket/docket/<numeric id>` (the numeric id, not the E-01345A style docket number); each filing is a PDF at `docket.images.azcc.gov/<imageNumber>.pdf`. | 2026-12-02 |
| United States (Wyoming) | dms.wyo.gov, www.cheyennecity.org, cheyenne.granicus.com, laramiecounty.com, blackhillsenergy.com | The Public Service Commission document system is dms.wyo.gov with a plain session (dms.psc.wyo.gov is dead; `scopes/us-wy/harvest_psc.py` walks it). A docket file's address carries a per-visit `(S(...))/` part, but the file name is stable: cite `https://dms.wyo.gov/OpenAttachment.aspx?file=<name>`, which `fetch.py` opens with a fresh session after pressing the public users button (note `wydms_session`). Cheyenne city pages need the Chrome fingerprint; its Granicus agendas are plain. laramiecounty.com is dead; read Laramie County records through Legistar. blackhillsenergy.com refuses every route including real Chrome; read its plans through Wayback copies or the commission filings. | 2026-12-02 |
| United States | sec.gov | Not a bot wall. Needs a declared name and email in the user agent, which `fetch.py` sends. | 2026-10-02 |
| United States | conedison.gcs-web.com, spglobal.com | Akamai "Access Denied". The Chrome fingerprint passes. | 2026-10-02 |
| United States (Wyoming) | openair.wyo.gov | Open Air, the Air Quality Division permit record, is an Oracle page set that answers only inside a session that has accepted its disclaimer; a plain request for a permit file under `/filestore/` is sent to the disclaimer page. `scopes/us-wy/harvest_permits.py` opens the session (GET `/disclaimer.jsf`, POST the agree button) and harvests permits. `fetch.py` reads a filestore address through the same session (note `openair_session`), so the filestore address is the one to cite and `url_verifier.py` passes on it. Files stream at about 100 KB/s, so a large permit takes a few minutes. | 2026-12-01 |
| United States (Georgia) | air.gaepd.org | EPD's air permit search. A plain request works; search by facility name, and the Permit box matches the industry code prefix. `scopes/us-ga/harvest_permits.py`. | 2026-12-10 |
| United States (Georgia) | epd.georgia.gov | Weekly air permit notices are PDFs at `/document/document/pa<MMYY>-<n>[a|b]/download`. The host answers 429 when asked quickly; walk slowly and retry. | 2026-12-10 |
| United States (Georgia) | psc.ga.gov, services.psc.ga.gov | The commission's FACTS system. A plain request works; the filing list JSON needs `sortColumn=Filed&pageNumber=1`. `scopes/us-ga/harvest_psc.py`. | 2026-12-10 |
| United States (Georgia) | ecorp.sos.ga.gov | Secretary of State business search. Needs the Chrome fingerprint; the search is a form post, no captcha. `scopes/us-ga/sos_lookup.py`. | 2026-12-10 |
| United States | www.oasis.oati.com | OATI OASIS (Georgia Transmission, TVA and other utility queues). A framed application with no public queue file; needs certificate checks relaxed. A person exports the queue in a browser. | 2026-12-10 |
| United States | cdxoarapps.epa.gov | EPA's RBLC moved here from `cfpub.epa.gov/rblc`, which now gives 404. The new page is a script dashboard with no data address found yet. | 2026-12-10 |
| United States (North Carolina) | edocs.deq.nc.gov | DEQ's Laserfiche permit records. Get a session cookie, then post JSON to `SearchService.aspx/GetSearchListing`; PDFs come from `ElectronicFile.aspx` with plain requests. `scopes/us-nc/harvest_permits.py`. | 2026-12-10 |
| United States (North Carolina) | files.nc.gov | The air permit workbooks (active and pending) open with plain curl. | 2026-12-10 |
| United States (North Carolina) | starw1.ncuc.gov | Utilities Commission dockets behind Cloudflare. fetch.py earns the clearance cookie in Chrome and `scopes/us-nc/nc_lib.py` replays it with the Chrome fingerprint. The docket number search is a prefix match ("E-2 Sub 1349"). | 2026-12-10 |
| United States | *.api.civicclerk.com | CivicClerk meeting portals have an open JSON API: 15 events per call, page with `$skip`. North Carolina tenants: rowancountync, davieconc, brunswickconc, caldwellconc, cumberlandconc, lenoirnc. | 2026-12-10 |
| United States | webapi.legistar.com | Legistar's API refuses plain curl; the fetch ladder works. Gaston and Wake answer; fayettevillenc and gastonia are refused. | 2026-12-10 |
| United States (North Carolina) | laserfiche.personcountync.gov | Person County's Laserfiche WebLink folder listing opens. | 2026-12-10 |
| United States (North Carolina) | Duke Energy OASIS | Returns a 455-byte stub with an unverified certificate. The Berkeley Lab Queued Up workbook carries Duke's North Carolina requests as a lead list; the queue itself needs a free guest registration and an export by a person. | 2026-12-10 |
| United States (Missouri) | efis.psc.mo.gov | The commission's EFIS case system. Needs the Chrome clearance cookie, then plain requests (POST `/Case`). `scopes/us-mo/harvest_psc.py`. | 2026-12-10 |
| United States (Missouri) | dnr.mo.gov | Air permit lists and PDFs open with a plain request; PDFs sit under `/sites/dnr/files/vfc/`. | 2026-12-10 |
| United States | webapi.legistar.com (client names) | Send a browser User-Agent and the exact client name (kansascity, leessummit, jacksonco); a wrong client name returns 403, which looks like a block but is not. | 2026-12-10 |
| United States (Tennessee) | dataviewers.tdec.tn.gov | TDEC's air permit viewer: an Oracle APEX app behind an AWS firewall. Plain requests get an empty 202; after about 40 quick calls it answers a captcha (405). A Chrome-earned cookie replayed with the Chrome fingerprint works; pace calls (2.5 seconds or slower). The search is POST `wwv_flow.ajax` with `p_widget_action=QUICK_FILTER`, and the filter sticks to the session, so send a RESET between searches. `scopes/us-tn/tdec_lib.py`. | 2026-12-10 |
| United States | tva.com | TVA's pages, environmental reviews and board materials. The Chrome fingerprint passes. Shared readers in `scopes/us-tn/tva_lib.py` for Alabama, Mississippi and Kentucky. | 2026-12-10 |
| United States | webapi.legistar.com (format) | The API returns XML unless the call sends `Accept: application/json`. | 2026-12-10 |
| United States (Colorado) | oitco.hylandcloud.com | CDPHE air permit records (Hyland). A direct POST to query 298 works with no browser. The service stops at 5,000 rows, so list by month and split full windows down to one day; February 2023 holds bulk-loaded days that cannot be listed. `scopes/us-co/harvest_permits.py`. | 2026-12-10 |
| United States (Colorado) | www.dora.state.co.us | PUC E-Filings. Plain curl works, but give pages over 3 MB at least 300 seconds. The date list misses some older dockets; ask for application numbers one at a time. | 2026-12-10 |
| United States (Colorado) | cdphe.colorado.gov, drive.google.com/embeddedfolderview | The permit public notice page and its embedded Google Drive folders open with plain curl. The in-progress permits Tableau dashboard loads empty; a person exports its table in a browser. | 2026-12-10 |
| United States (Colorado) | www.weld.gov, www.larimer.gov, www.fortcollins.gov, www.c3gov.com | Refuse plain requests; the Chrome fingerprint passes. | 2026-12-10 |
| United States (Nebraska) | ecmp.nebraska.gov | The state air permit record (Hyland OnBase public access), an open JSON API by direct POST, the same system as Oklahoma and Nevada. It replaced `deq-iis.ne.gov`, which times out on every route and has no Wayback copy. `scopes/us-ne/harvest_permits.py`. | 2026-12-10 |
| United States (Nebraska) | powerreview.nebraska.gov | Power Review Board. Plain requests work, but the live pages list only recent applications; older documents come from the Wayback copy of the document folder. | 2026-12-10 |
| United States (Nebraska) | www.nppd.com, docs.nppd.com, dwee.nebraska.gov | Plain requests work. | 2026-12-10 |
| United States (Nebraska) | www.les.com, www.fremontne.gov, www.papillion.org | Refuse plain requests; the Chrome fingerprint passes. | 2026-12-10 |
| United States (Nebraska) | grand-island.com | A client challenge that only the full Chrome load passes. The council packets are also on the city's Granicus archive, which opens plainly. | 2026-12-10 |
| United States (Nebraska) | omaha.legistar.com, lincoln.legistar.com | The calendar page returns a 58-byte stub and the web API answered Access Denied, even from Chrome. Not yet tried with the exact client name and a browser User-Agent (the Missouri fix). | 2026-12-10 |
| Global | power-technology.com, nsenergybusiness.com, offshore-technology.com | Bare 403. The Chrome fingerprint passes. | 2026-10-02 |

## Kansas air permits (KDHE Bureau of Air)

Run `python scopes/us-ks/harvest_permits.py --scope us-ks` from the repo root before a Kansas sweep. It writes one index per plant under `scopes/us-ks/work/permits/`, plus `_unmatched.md`, `_notices.md` and `harvest_log.jsonl`. The permit PDFs hold staff contact details, so they stay under `work/` and are never committed.

KEIMS (the Kansas Environmental Information Management System, keims.kdhe.ks.gov/nsuite/ncore/) is a script-driven page. Its JSON services answer without a login for public notices only: `ss/publicnoticeslist` (every program currently on notice, filter `{"programAreaId":"AIR"}`, with the site address and latitude and longitude), `ss/publicnoticedocuments` (filter `{"publicNoticeId": id}`), and `DownloadFile/<document id>` for each PDF.

The site search, permit list, site document list and the Data Explorer are not open. The ncore services answer 401 "IAM session is invalid". The Data Explorer (keims.kdhe.ks.gov/nsuite/nsite/) loads, but every call it makes fails with HTTP 400 "Value cannot be null (uriString)" because the server's services host setting is empty. This is a server fault, not a block: retry it from time to time.

The KDHE public notice page (kdhe.ks.gov/413/Public-Notices) returns 403 to plain curl. The `cf_impersonate` route in `fetch.py` reads it. It lists only current notices, so the harvester also reads every Wayback snapshot of it (59 distinct ones from January 2022 to September 2026) through `https://web.archive.org/web/<timestamp>id_/<address>`. The Wayback service sometimes answers 503 for one snapshot; rerun to fill it.

The Kansas Register (old kssos.org links now go to rules.ks.gov, an Esper app whose API answers 403) was tried and gave nothing usable.

What this covers: permits and applications that went on public notice. A permit issued without a notice, such as a minor construction approval, is not visible without a KEIMS login. Ask KDHE for it with a Kansas Open Records Act (KORA) request, or look it up in KEIMS signed in. Older KDHE pages (kdheks.gov/bar, 2005 to 2020) exist only in the archive and were not harvested.

## Arkansas (probed 2026-12-08)

- The Division of Environmental Quality Permit Data System, applications database and draft permit list take a plain form POST at `adeq.state.ar.us`, up to 100 rows per page. The server drops connections after rapid posts; wait 1.5 seconds between posts.
- SEEK, the state's newer permit portal, serves public notices anonymously as JSON at `/ext/ncore/ss/publicnoticeslist` (gzip, browser User-Agent). Its other lists return 401 without an account.
- The Public Service Commission docket search takes a POST to `ActionSearch.asp`; filed documents open at `/olsv2/viewdoc/pdfview.asp?document=`.
- Jonesboro's Legistar API works. Little Rock's Legistar returns 403 on every route tried, and the Pulaski County, North Little Rock, Pine Bluff, Conway, Fayetteville and Springdale sites refused the plain fetch.

## California (probed 2026-12-08)

- Bay Area Air District tables load only their first rows in the page, even with `--render`. The full table comes from the site's own data call: `/en/api/admin/table/data/<page id>/<base64 data source id>/<hash>`.
- South Coast AQMD FIND needs a valid `OrderBy` value. Without one it returns a page that says "scheduled maintenance", which is misleading.
- San Joaquin Valley's public permits list is a DataTables table filled by POST requests; script the POST.
- Sacramento Metropolitan AQMD notices need `fetch.py --render`.
- The Legistar API allows four search terms per filter. A 403 for a client name usually means the city uses another platform, not a block.
- CEQAnet's text box is a Google search. Filter by `DevelopmentType` and dates instead.
- `kernair.org` (Eastern Kern) failed on three routes; read it by hand or call.

## West Virginia (probed 2026-12-08)

- Department of Environmental Protection air permit documents sit in open folders at `apps.dep.wv.gov/Documents/DAQ/NSRPermits/<id>/Draft` and `/Final`, alongside a published sheet of permits that downloads as CSV.
- The DEP ESS public query needs a GET to `publicLogin.cfm` for the session cookie, then a POST to `ApQuery.cfm`.
- The DEP public notice archive answers JSON at `listserv/api.cfc?method=searchArchive` (query, listID=1, startDate, endDate, offset, count).
- The Application Enhancer needs a sign-in (DEP posts a shared guest login; no script uses it). The old DEP project folders answer 401 to a listing.
- The Public Service Commission case search is a GET to `viewCaseForWebList.cfm`; filed documents open at `ViewDocument.cfm`. `ViewText.cfm` fails and the site root answers 403.

## South Dakota (probed 2026-12-08)

- The Department of Agriculture and Natural Resources facility registry is the ArcGIS layer `Facilities_NR34/MapServer/0` at sdgis.sd.gov. It needs no key.
- The department's public notice feed is a Caspio embed. Its reply is a script that holds an escaped HTML table.
- Public Utilities Commission docket pages are static.
- EPA ECHO `get_facilities` answers "Working" while `get_qid` still returns rows, so page through `get_qid`.
- Brookings and the other South Dakota Legistar sites answer 403 to the Legistar API.
- The Lange permit documents are listed in the registry but not served; ask the department for them.

## Minnesota (probed 2026-12-08)

- The Pollution Control Agency air permit records (WIMN, at services.pca.state.mn.us and webapp.pca.state.mn.us) and the Public Utilities Commission eFiling system (efiling.web.commerce.state.mn.us) answer plain requests and TLS impersonation with a Radware captcha page. A real Chrome session works: `scopes/us-mn/mn_browser.py` drives one, and the Minnesota permit and docket harvesters use it under the shared Chrome lock, so they cannot run beside another Chrome harvest.
- `fetch.py` does not yet recognize the Radware captcha page (`__uzdbm` or perfdrive in the body) and grades it as a success. Check the body before trusting a 200 from those hosts.
- Public comment documents at comment.pca.state.mn.us link to viewer pages; the file itself is the same address with `/download` added.
- The agency's Tableau trackers export only a count, and the Environmental Review program (EERA) pages gave nothing a script can read after three routes.

## New Jersey and Delaware (probed 2026-12-09)

- The Department of Environmental Protection registry is an ArcGIS layer (layer 15, about 17,000 rows) and reads without a key. NJEMS, mapsdep.nj.gov, the Board of Public Utilities Public Access site and Delaware's DelaFile need a TLS-impersonating session (curl_cffi with `impersonate="chrome"`).
- DataMiner searches and the department's public notice pages sit behind Imperva, which refuses POST on every route tried; the Wayback Machine has only a 2023 copy of the notices.
- Delaware's DNREC Environmental Navigator times out on every route, and its Wayback copy is a 404. The DNREC notice feed reads fine.
- `access_check.py` can hang on an nj.gov entry that needs the Chrome clearance step while another harvest holds the shared Chrome lock. Run it when no Chrome harvest is running.

## Connecticut and Massachusetts (probed 2026-12-09)

- mass.gov pages need a TLS-impersonating session (`cf_impersonate` in `fetch.py`, curl_cffi with `impersonate="chrome"`).
- The Massachusetts Department of Public Utilities Fileroom list (`GetAll`, about 11,650 dockets) answers only with the public `x-api-key` header the page's own script sends. Its filings and documents did not download on three routes.
- ISO New England's public interconnection queue file (xlsx) downloads without a sign-in. `pull_queues.py` has no reader for it yet, so each state reads it by hand and answers it as `market ISO-NE`.
- The Connecticut Siting Council docket and petition lists are static pages. The Public Utilities Regulatory Authority search is an XPages app capped at 100 results and is not scripted.
- Connecticut posts minor-source air permits nowhere online; only Title V permits and New Source Review PDFs for some sources are on the Department of Energy and Environmental Protection site.

## Idaho and Alaska (probed 2026-12-09)

- Alaska's Department of Environmental Conservation (dec.alaska.gov) and the Regulatory Commission of Alaska (rca.alaska.gov) sit behind DataDome. One real-Chrome clearance (`cf_clearance` in `fetch.py`) earns a cookie that curl_cffi then reuses; plain requests are refused, and GET requests must not carry `X-Requested-With` or `Origin` headers. The Alaska harvesters open a background Chrome for the clearance, so they take the shared Chrome lock.
- Anchorage meeting documents (meetings.muni.org) download only through `/DownloadFileBytes/`; agenda packets run to about 170 MB each, so the harvester lists them rather than reading them.
- Idaho's Department of Environmental Quality permit system (www2.deq.idaho.gov/admin/LEIA/) answers JSON only with a session cookie plus the token from `api/Security/GetSecurityModel`. Ada County's file browser (apps.adacounty.id.gov/AdaFileBrowse/) embeds its file tree as JSON; files open at `Home/OpenDocument?papp=<app>&doc=<path>&puid=null`.
- Idaho Power's and PacifiCorp's own interconnection queues are on OATI OASIS, which needs a browser; the Berkeley Lab queue file is the scripted cross-check, and the utility pages are read by hand.

## Nevada (probed 2026-12-09)

- The Division of Environmental Protection (ndep-onbase.nv.gov) and the Public Utilities Commission (puc-onbase.nv.gov) both run an open OnBase JSON API with no sign-in; `scopes/us-nv/harvest_permits.py` and `harvest_psc.py` read it in full. Data center permits share the prefix `AP7374`.
- ndep.nv.gov itself timed out on every route on 2026-12-09; its notices come from Wayback, which can lag by days. The commission moved to www.puc.nv.gov, so old puc.nv.gov document addresses return 404.
- Washoe County air quality moved to nnph.org (Northern Nevada Public Health); its permit files sit behind Accela. Clark County minor-source permit files are by records request only.
- lyon-county.org answers only without a browser User-Agent (`no_ua_retry`); cityofhenderson.com and cityofnorthlasvegas.com need TLS impersonation (`cf_impersonate`). The Legistar tenants are `clark` and `washoe-nv`.
- NV Energy's own interconnection queue is on OASIS and not scripted; the Berkeley Lab queue file is the cross-check.

## Texas (probed 2026-12-10)

- TCEQ (tceq.texas.gov and its www2, www14, www15 and records hosts): in a declared cyber incident on 2026-12-10, so pages 404 or time out and the homepage is a temporary page. Read the Wayback copy of the pending permit lists, and the Central Registry open data on data.texas.gov for RNs and permit numbers. Recheck before concluding anything about a TCEQ record.
- PUC Interchange, the Comptroller Chapter 313 and JETI lists, and data.texas.gov open with plain curl.

## Pennsylvania (probed 2026-12-10)

- DEP eFACTS (www.ahs.dep.pa.gov) is ASP.NET with an incomplete certificate chain. A name search works, a date range search does not, and the pager needs a Referer header.
- DEP's open folder of issued air permit PDFs is at `files.dep.state.pa.us/Air/AirQuality/AQPortalFiles/Permits/PermitDocuments/`. Brackets in file names must be percent-encoded. The folder is not complete (Homer City's operating permit is missing), so eFACTS stays the main record.
- Allegheny County pages and PDFs need the browser-fingerprint route. Its Regulated Entities Portal shows a sign-in page.
- The PUC document search takes a `ufprt` token and a POST. Its docket search is unusable.
- The Legistar web API answers 403, so the county calendar pages are read instead.
- The Lancaster County agenda center rate-limits and timed out for several minutes after repeated requests.

## Ohio (probed 2026-12-10)

- Ohio EPA eDocument's real host is `h14221.hylandcloudgov.com/PublicPortal`; `edocpub.epa.ohio.gov` gives a captcha. The public notice search at `ebiz.epa.ohio.gov/Notices` needs an OHID sign-in, so the draft-for-comment rows in eDocument stand in for it.
- The PUCO and Power Siting Board docket system (`dis.puc.state.oh.us`) answers scripts with a 245-byte "Request Rejected" page that `fetch.py` takes for a success. The harvester passes with a real Chrome cookie; the Power Siting Board's own case pages are a second copy. Filing PDFs sit behind a reCAPTCHA that only the harvester's Chrome passes.
- PJM's queue XML sometimes arrives cut short when PJM is busy; rerun `pull_queues.py` if it errors.

## Louisiana (probed 2026-12-10)

- LDEQ EDMS has an open JSON API at `/edmsv2/aiSearch/filter` and `/edmsv2/documentSearch/filter`; quote the facility keyword. Page images come through `ImageProvider.ashx` and are read with tesseract, because the whole-PDF download needs a reCAPTCHA check.
- The Public Service Commission portal takes anonymous form posts only with a non-empty `sort` value.
- St. Charles Parish is on Legistar: `webapi.legistar.com/v1/stcharlesgov`.
- Calcasieu Parish Police Jury did not connect by any route on 2026-12-10, and Richland Parish Police Jury's domain is parked; a person reads or asks for their agendas.
- Entergy Louisiana's site answers 403 to plain curl; the browser-fingerprint route and a Chrome render both work.

### Indiana (probed 2026-12-10)

- The Indiana Department of Environmental Management (IDEM) Virtual File Cabinet content server answers `IsJson=1` with `SearchQueryFormat=UNIVERSAL`. A query stops at 10,000 hits, so read it in monthly windows. The CAATS permit search page renders empty even in Chrome; the file cabinet holds the same permits.
- The Indiana Utility Regulatory Commission portal checks its reCAPTCHA only in the browser, so its companion service needs no token. A search needs both date ends and returns 10 rows a page, and the filings list is slow (about 9 seconds a page). Wabash Valley Power is filed as "Association".
- The Secretary of State business search (`bsd.sos.in.gov`) returns 403 to curl and to Chrome through `fetch.py`. A person looks up project companies in a browser.
- The Marion County meetings site on Municode returns 403 to curl and 500 to `fetch.py`. Indianapolis, South Bend and Fort Wayne do not use Legistar.

### Ohio (more, 2026-12-10)

- Ohio EPA eDocument's real host is `h14221.hylandcloudgov.com/PublicPortal`; `edocpub.epa.ohio.gov` shows a captcha. `ebiz.epa.ohio.gov/Notices` needs an OHID sign-in, so a person reads it.

## Maricopa County, Arizona air permits (probed 2026-12-22)

`https://edms.maricopa.gov/aq/index.html?OBKey__3635_1=F004157` lists every document for a facility; swap in the facility number. No login. Find the number by name in the county map layer `https://gis.maricopa.gov/arcgis/rest/services/AQD/ImpactFacility/MapServer/0` (query `facility_nm LIKE '%NAME%'`), or in the viewer at `https://gis.maricopa.gov/aqd/recordsviewer/`. A script reads the list with `POST https://edms.maricopa.gov/aq/api/CustomQuery/KeywordSearch` and `{"QueryID":391,"Keywords":[{"ID":"3635","Value":"F004157","KeywordOperator":"="}],"QueryLimit":0}`, then downloads `https://edms.maricopa.gov/aq/api/Document/<url-encoded ID>/`. Document IDs change between sessions, so cite the list link and name the document. A dead `maricopa.gov/DocumentCenter` link is not a dead document: try this first.

## Archive tips

- The archive's index (CDX) lists every saved copy: `http://web.archive.org/cdx/search/cdx?url=<address>&filter=statuscode:200&collapse=digest&fl=timestamp,original`. Add `&matchType=prefix` to list every saved page under a folder, which finds moved or renamed documents on a dead site.
- A saved copy is read at `https://web.archive.org/web/<timestamp>/<address>`. Adding `id_` after the timestamp gives the raw file without the archive's toolbar.
- The archive throttles and goes offline for minutes at a time. `url_verifier.py` takes turns with other processes and retries; a refused lookup is reported as "try again later", never as "no copy".

## When a new country starts

1. Run the batch as usual. The ladder handles most sites without help.
2. At the end, run `access_audit.py --retry` on the batch and read the table.
3. Add every host that needed something special to the table above and to the country note.
4. A host that throttles everything gets a paced-host entry in `fetch.py` and a harvest step, like the German register.
5. A sign-in wall goes to the user with the site name and what it holds. Signing up is their decision.
