# Virginia update plan

Virginia is a full-state update for Amalia Llano's review page, planned 2026-11-24 on the Wisconsin, New Mexico, Kentucky and Oklahoma pattern (`scopes/us-wi/plan.md`, `scopes/us-nm/plan.md`, `scopes/us-ky/plan.md`, `scopes/us-ok/plan.md`). Every plant in the scoped export gets read and cited again, the whole state is searched for projects GEM lacks, and every data center generator fleet at or above the add threshold is answered. The context a researcher needs is in `note.md`. This plan is written to be run by another session, probably on a cheaper model, so it names every file and repeats what that session needs. Run every script from the repo root as `python scripts/<name>.py` unless a step says otherwise. Nothing below has been built yet; Stage A builds it.

## Decisions

Settled by the request (planning session 2026-11-24):

- The batch stages into Amalia's page (`amalia` in `review_app/artifacts.json`, https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL). Add `batches/us-va/staging` to that page's dirs before the rebuild.
- Mode is `update`, every plant, in the order `worklist.py` gives (19 priority-1 rows first, then the two shelved plants, then Clinch River's planned 2030 retirements, then the operating rest).
- The full data center backup fleet census runs as a second batch, `batches/us-va-dc`, right after this one and from the same DEQ harvest (Baird 2026-11-24, recorded in `note.md`). This batch covers every GEM plant, every utility and merchant lead, and every data center with on-site prime or bridge power (gas turbines or engines running full time).
- Models per step follow `docs/workflows.md`. The harvesters and the per-plant sweep run on Sonnet. The scope-wide agent, the resource plan reading and the location review run on Opus. Gates and merge calls stay in the main loop.

Someone is already working Virginia. Amalia Llano edited about eight plants from 2026-11-15 to 2026-11-20 and tagged 18 rows "ALQ42026": Chesterfield Energy Reliability Center (4 rows), CloudHQ MDC Campus (2), Cumberland Energy Center, Expedition, Remington Data Center, Vantage Ashburn II and Wolf Hills (5). Her values are the baseline. The run adds sources and questions around them and changes one of her values only when a document disagrees, saying so on the card. Natalia Fretz (38 rows) and Sarah Clark (27) made the earlier edits, and Natalia holds the one open comment thread.

Answered by Baird 2026-11-25:

- **Project calls are the run's to make, as suggestions on the review page.** Low Moor, Northern Neck and Buchanan, Commonwealth Chesapeake's status, the Remington fuel cells, and what each Dominion placeholder (IRP power stations 1, 5 and 7) becomes are researched and staged as the documents support, under the usual rules: an add on one verified source, a status change green only on two publishers, fuel cells out of scope. A placeholder that a filing ties to a named project is staged as that project's edit with a question card saying so. Nothing here waits for Baird.
- **Shared plans are read as often as each state needs.** This run reads Dominion's whole 2026 update for Virginia; the North Carolina run reads it again for its own plants. No hand-off between the two batches.
- **Virginia runs first**, then Wyoming, Utah, Arizona, Georgia and North Carolina.

## What the export already shows (2026-11-24 pull)

97 scoped rows at 43 plants: 58 operating, 11 pre-construction, 10 mothballed, 6 cancelled, 4 construction, 4 announced, 2 shelved and 2 retired. The roster row says 17 units in development, 12,490.2 MW. Researchers of record by row: Natalia Fretz 38, Sarah Clark 27, Jenny Martos 16, Amalia Llano 14 and 2 blank (Spruance).

- **In development (priority 1, 19 rows):**
  - Chesterfield Energy Reliability Center, Chesterfield County: four units at 250 MW, pre-construction, 2029. SCC case PUR-2025-00037, with the Rider CERC rate case PUR-2026-00022. Amalia's note: no sign construction started as of 2026-11-16, and Dominion held an open house on 2026-11-19.
  - Cumberland Energy Center, Cumberland County: two units of 1,466 MW (four Mitsubishi M501JAC turbines in total), pre-construction, 2033 and 2034. County permit CUP 26-03.
  - Expedition (Tenaska affiliates), Fluvanna County: two units of 776 MW, pre-construction, 2031. SCC case PUR-2026-00102 (opened 2026-07-17, certificates for Expedition Generating 1 and 11) and DEQ application 81947-1.
  - Dominion IRP placeholders 1, 5 and 7 (882, 882 and 1,466 MW, announced, 2032, 2036 and 2038).
  - NRG Data Center power stations 3 and 4: 1,500 MW each, pre-construction, 2030 and 2032.
  - CloudHQ MDC Campus: two backup fleets (120 MW and 495 MW), construction.
  - Remington Data Center: 503.1 MW backup unit, construction.
  - Vantage Fredericksburg (134.4 MW, construction), Vantage Ashburn III (42 MW, pre-construction) and Wise Innovation Hub Phase 1 (100 MW, announced).
- **Shelved (priority 2):** Gordonsville Energy unit 1 (1,295 MW) and Pittsylvania IC (300 MW).
- **Planned retirements (priority 4):** Clinch River units 1 and 2, second timepoint, 237.5 MW each, retire 2030.
- **Cancelled:** C4GT (1,060 MW), Chickahominy (3 x 572 MW) and Pittsylvania unit 1 (3,500 MW). **Retired:** Possum Point unit 5 (oil, 2020) and Yorktown 3 (882 MW oil, 2023). **Mothballed:** Elizabeth River (3 x 130 MW) and Commonwealth Chesapeake (7 oil units).
- **Operating fleet to re-read:** Bear Garden, Brunswick County, Chesterfield 7 and 8, Darbytown, Gravel Neck, Greensville, Ladysmith, Possum Point, Remington (4 x 190 MW), Warren County, Louisa and Marsh Run (ODEC), Doswell, Hopewell cogeneration, Potomac Energy Center, Tenaska Virginia, Wolf Hills and the Vantage and Cloud HQ fleets already in GEM.
- **Every Latest Activity is blank** except two rows with a 2025 date.
- **Start scripts, run 2026-11-24:**
  - **Validation report:** 22 fix items at 16 plants, all "a step in the status history has no date": C4GT, Chickahominy, Commonwealth Chesapeake (7 units), the three Dominion placeholders, Elizabeth River, Gordonsville, NRG Data Center 3 and 4 and Pittsylvania. 58 items on coal-only units are ignored. Each of the 22 gets a Status Detail edit with a dated milestone.
  - **Assigned Comments:** one open thread, Tenaska Virginia (Natalia Fretz): the owner change after JERA Americas moved its share to Tenaska and Tyr, and whether the Ownership team or the asset team settles it. Three completed threads (Doswell twice, Remington).
  - **No-tracker units and captive LNG rows:** none.
  - **Location:** 9 candidates. Chesterfield and Cumberland are marked exact but have no point in the dataset. The three placeholders, NRG Data Center 3 and 4, Pittsylvania and Wise Innovation Hub are approximate.
  - **IRP tab:** two utility rows, Dominion (2024 plan) and Appalachian Power (2022 plan, no longer filed in Virginia). No ODEC or other co-op row.
  - **ID join:** 20 tasks, 3 IDs to type, 3 possible new plants and 1 problem.
- **The unfiltered export** carries the coal side (Altavista, Bremo Bluff, Chesapeake, Clover, Glen Lyn, Potomac River, Virginia City Hybrid, Surry County cancelled, the Clinch River, Chesterfield, Yorktown and Spruance coal timepoints) and many biomass plants.

## ID join results to read with care

`work/ids_us-virginia.md` has these. The first group is false alarms to answer, not stage.

- **Conversion years.** Clinch River (EIA 1958, GEM 2016) and Spruance (EIA 1992, GEM 2019): GEM's second timepoint keeps the conversion year. Answer each in a question.
- **CloudHQ MDC** sits 1.8 km from EIA plant 7797 "Dominion/Lo Mar" (oil units, with DOM3 cancelled). Treat it as a near neighbor, not a match, unless a document ties them.
- **Remington Data Center:** the EIP sheet says "proposed", GEM says construction. Settle from DEQ permits and county records.
- **EIP row for IRP power station 3** points at L100001080157, which is not in the scoped export. Answer it in a question and do not type it anywhere.

Real tasks:

- **IDs to type:** EIP IDs for Dominion IRP placeholder 7, Cumberland and Remington Data Center. IDs have no Data Source and no lane; list them for the human.
- **Capacity gaps against EIA:** Bear Garden (559 against 642.8 MW), Louisa 5 (198.9 against 171) and Remington 2 (170 against 190).
- **Commonwealth Chesapeake:** EIA 55381 says operating (see Known leads).
- **Doswell** units GEN8 and GEN9: the Sierra Club list flags an owner change; the completed comment threads cover LS Power to NRG, so confirm and carry the answer.
- **Gordonsville:** EIP says proposed, Sierra Club says planned, GEM says shelved. PJM selected it for the Reliability Resource Initiative in May 2025 and the project was withdrawn in November 2025, so shelved is the starting view.
- **Pittsylvania:** two Sierra Club rows to paste, listed for Baird.
- **Possible new plants:** Low Moor (EIA 3799, 82.8 MW oil), Northern Neck (EIA 3800, 82.8 MW oil) and Buchanan Generation (EIA 55738, 88 MW gas, 2 x 44 MW). Also the Sierra Club's Surry County 438 MW planned lead, which looks like the cancelled coal row's neighbor and needs a Dominion or SCC source before anything is staged.

## State context the sweep needs

The full version is in `note.md`. In short:

- **Grid.** All of Virginia is in PJM. Dominion serves most of the state, Appalachian Power serves the southwest, and ODEC is the wholesale cooperative for the member co-ops.
- **Regulator.** The State Corporation Commission (SCC) issues certificates of public convenience and necessity (CPCN), case numbers `PUR-<year>-<n>`.
- **Resource plans.** Dominion's 2026 update was filed 2026-10-15 as PUR-2026-00163 (400 pages, on Dominion's plan page, with the SCC filing letter first). Its text confirms the plan is a Virginia update and a full North Carolina plan.
- **Air permits.** The Department of Environmental Quality (DEQ) permits the whole state through seven regional offices. Data center engine permits sit under Code section 10.1-1322.6 and DEQ guidance 2025-02.

## Access, probed 2026-11-24

Four Sonnet probes opened every source family. Their notes, scripts and samples are copied to `scopes/us-va/work/probe/` (`deq/`, `scc/`, `local/`, `news/`; gitignored, local only). The earlier draft of this plan is beside them as `work/plan_draft_before_probes.md`. What matters is repeated here.

- **DEQ (`www.deq.virginia.gov`).** Plain curl answers 403; `curl_cffi` with chrome impersonation works, and `fetch.py` routes it as `cf_impersonate`. Guessed addresses return 404, so follow the page's own links. There is no single public document archive. The complete record (`permit_record`) is four sources together:
  - **Issued Air Permits for Data Centers:** `/news-info/shortcuts/permits/air/issued-air-permits-for-data-centers`. About 195 rows with site, registration or application number, issuance date, program type, city or county, regional office and a link to the permit PDF (`/home/showpublisheddocument/<id>/<ticks>`). The latest row is 2026-08-05 (DataBank Culpeper 74348-1). The Remington 74172-3 permit has a text layer and lists 24 Caterpillar G3520H engines at 2,485 ekW each.
  - **Active Air Permit Applications:** a weekly xlsx at `/home/showpublisheddocument/5205/<ticks>`. The ticks change with each refresh, so read the link from the air permits page. The 2026-11-23 file has 199 rows (facility, registration number, application number, region, county, permit type, received date, NAICS, SIC, principal product); 32 are SIC 7374. Regions: Northern 58, Piedmont 42, Blue Ridge 33, Tidewater 28, Valley 18, Southwest 16, Central Office 4. Power-like rows to settle: the Amazon Data Services sites, Cloud HQ 74107-7, Equinix, Microsoft Gainesville, NTT VA10, Vantage VA3 74284-3, Remington Technology Park 74172-5 (2026-07-24), Takanock Tallmadge (a data center with power generation, Strasburg), Peanut LLC, Scout Development, Expedition Generation Holdings 81947-1, Dominion Ladysmith 40960-27, Bear Garden 32004-15, Greensville 52525-13 and Hopewell Power Generation 50967-14 to 16.
  - **Title V permits:** `/news-info/shortcuts/permits/air/issued-title-v-permits`, 231 rows in the same shape.
  - **Project pages for contested permits:** the Chesterfield Energy Reliability Center page and `/news-info/shortcuts/topics-of-interest/expedition-generating-station`, plus the controversial permits list (Amazon Caroline County, Amazon Louisa County, Expedition, Powerhouse 95 Phase II).
  - **Public notices (`permit_notices`):** `/permits/public-notices/air`. The single notice event pages sit behind an Akamai interstitial that the probe did not pass. Try `fetch.py --render` in Stage A; if that fails it is a human wall.
  - DEQ GeoHub (`geohub-vadeq.hub.arcgis.com`) is linked but not probed. Check it for a permit layer with document links.
  - Anything older than these lists reach (permits issued before the data center table started, superseded permits, application files) goes to a public records request, drafted for Baird.
- **Virginia Permit Transparency (`https://permits.virginia.gov`).** Plain curl with a cookie jar works (GET `/Permit/Search` first); `curl_cffi` fails with certificate error 60 because the server sends an incomplete chain. Search is a form POST to `/Permit/SearchDatatable` (`draw`, `start`, `length`, `primarySearch`, `agencyIds[]` with 3 for DEQ and 6 for Energy, `programTypeIds[]` with 1 for air, `permitTypeIds`, `localityIds`, `applicationStatus`, `startDate`, `endDate`). DEQ air returned 204 records: open applications, or permits closed in the last 30 days. Names seen include Expedition 81947-1 PSD, Remington 74172-5, Vantage VA3 and Microsoft Gainesville. Details are at `/Permit/Details/<id>`, with no documents. It is a cross-check on the weekly list, not the record. PEEP (DEQ's Shiny app) shows the same data.
- **SCC docket search.** The page is a single-page app on an open Breeze OData API, plain GET, no session:
  - Case list: `https://www.scc.virginia.gov/DocketSearchAPI/breeze/CASES_ESTABDATE/GetCasesEstDate` with `$filter` (for example `Case_Number eq 'PUR-2026-00102'` or `substringof('Generating',Case_Caption) eq true`), `$select`, `$top` and `$skip`. It returns case number, name, caption, established date, status and `MATTER_NO`.
  - Case detail: `CaseDetails/GetDetail?$filter=MATTER_NO eq <n>`.
  - Documents: `CaseDetails/GetDocuments?$filter=MATTER_NO eq <n>&$select=Document_Name,Date_Filed,DocID,FileName`. The `$select` is required.
  - Download: `https://www.scc.virginia.gov/docketsearch/DOCS/<FileName>`, with each `!` written as `%21`. The PDFs have a text layer.
  - Full-text search across filings: `/DocketSearch/Home/FilterPdfSearch`.
  - The probe's helper is `work/probe/scc/scc_cases.py`, and `cases.json` holds 104 matching cases.
  - Cases found: Dominion resource plans PUR-2023-00066, PUR-2024-00184 (matter 145558), PUR-2025-00184 (146551) and PUR-2026-00163 (147281, filed 2026-10-15, main PDF `8f6q01!.PDF`, 401 pages). Chesterfield Energy Reliability Center certificate PUR-2025-00037 (145916) and Rider CERC PUR-2026-00022. Expedition PUR-2026-00102 (147008, 39 documents) and its affiliate agreements PUR-2026-00121. Tallmadge Power certificate PUR-2026-00151 (147203, Shenandoah County). Rappahannock Electric Cooperative and Hyperscale Generation Services PUR-2026-00091. Data center load growth PUR-2024-00144. Appalachian Power's newest plan PUR-2022-00051.
- **SCC Clerk's Information System (business entities, `cis.scc.virginia.gov`).** The cookie consent and the search page load, but the search POST needs a reCAPTCHA v3 token and redirects without one. Try `fetch.py --render` in Stage A. If that fails it is a human wall (below). OpenCorporates and the LLC names in SCC and DEQ filings are the fallback for most owners.
- **PJM queue.** `pull_queues.py` already reads both files. The serial file `PlanningQueues.xml` downloads with plain curl and has 1,505 Virginia rows. The cycle file is a POST to `/m/ProjectTransition/GenerateXMLTransitionProjectsAll`: 489 Virginia rows, 45 of them gas. Leads are under "Known leads".
- **EPA.** ECHO `air_rest_services.get_facilities?output=JSON&p_st=VA&p_sic=4911&p_act=Y` answers with plain curl (159 facilities). The NAICS parameter is ignored, so filter SIC 4911, 4931 and 7374 locally. The RBLC moved to `cdxoarapps.epa.gov/oar-rblc/` with an open JSON search (found in the Wisconsin run); search Virginia there.
- **Dominion.** `https://www.dominionenergy.com/about/our-company/irp` loads with plain curl and links the 2024 plan, the 2025 update and the 2026 update (`.../irp/pdfs/2026-integrated-resource-plan-update.pdf`, 10.4 MB, 400 pages, text layer). The SCC copy is the same filing. A first read: the update names the Chesterfield Energy Reliability Center in its Rider CERC tables and a Possum Point 6 combined cycle uprate (2030), says combined cycle gas is the preferred firm resource, and SELC's summary says it adds about 9 GW of gas. Cumberland and Expedition did not turn up in a first text search, so read the placeholders and the request for proposals section (line 1539 on in the extracted text) in full. The Q3 2026 earnings deck is `https://s2.q4cdn.com/510812146/files/content_files/2026-10-30-DE-IR-3Q-2026-earnings-call-slides-vTC.pdf`; the investor site itself needs the ladder. Per-project pages on dominionenergy.com were not found.
- **ODEC.** `www.odec.com` loads with a browser User-Agent; the generation page says Marsh Run is a 504 MW gas peaking plant built in 2004. The resource plan page answers 404. Search for ODEC's plan, its SCC and FERC filings, and any Louisa or Marsh Run expansion.
- **Appalachian Power.** `www.appalachianpower.com` answers 200. Its plan page `/community/projects/irp/powering-our-future` is not read yet. The 2022 Virginia plan is in SCC case PUR-2022-00051; read the newest West Virginia or AEP-wide plan for Clinch River.
- **Cooperatives and municipal utilities.** No plan files found yet for NOVEC, Rappahannock, the other member cooperatives, Danville, Martinsville, Bedford, Front Royal, Manassas, Salem or Harrisonburg. Search each in Stage A.
- **Local records (37 bodies probed, list and download proven for 23).** Plain curl with a browser User-Agent works for most. `fetch.py` is needed for Fauquier, Frederick and Leesburg (Cloudflare), Manassas Park (`--render`), eSCRIBE file downloads and Culpeper County's front page. No Virginia body uses Legistar except Richmond (`webapi.legistar.com/v1/richmondva`).
  - **CivicPlus AgendaCenter** (list, search and download proven). Search is a GET: `https://www.<domain>/AgendaCenter/Search/?term=<t>&CIDs=all&startDate=&endDate=&dateRange=&dateSelector=`. Files are `/AgendaCenter/ViewFile/Agenda/_<MMDDYYYY>-<n>` (Minutes the same way). It searches minutes text. A multi-word term is an OR of its words; a quoted phrase narrows it ("Cumberland Energy Center" went from 117 hits to 27), so post-filter by downloading the PDFs. Bodies: Cumberland (`cumberlandcounty.virginia.gov`), Louisa (`louisacounty.gov`), Hanover (`hanovercounty.gov`), Caroline (`co.caroline.va.us`), Wise (`wisecounty.org`), Mecklenburg (`mecklenburgva.com`), Surry (`surrycountyva.gov`), Chesapeake (`cityofchesapeake.net`), Orange (`orangecountyva.gov`), Powhatan (`powhatanva.gov`), Goochland (`goochlandva.us`), Dinwiddie (`dinwiddieva.us`), Russell (`russellcountyva.us`), King George (`kinggeorgecountyva.gov`), Charles City (`charlescityva.us`) and Botetourt (`botetourtva.gov`, commission minutes unconfirmed).
  - **CivicClerk** (API proven). Chesterfield `https://chesterfieldcova.api.civicclerk.com/v1/Events?$filter=...` and Stafford `staffordcova` on the same API. Each event lists `publishedFiles`; download with `/v1/Meetings/GetMeetingFileStream(fileId=<n>,plainText=false)`. Pages hold 15 events, so follow `@odata.nextLink`. Search works on event names only, so list every Board of Supervisors, Planning Commission and Board of Zoning Appeals event since 2024 and grep the files. Stafford's older static agenda pages (`staffordcountyva.gov/residents/connect/agenda_center/`) hold earlier PDFs.
  - **Granicus** (RSS lists proven, no keyword search). Prince William `pwcgov.granicus.com/ViewPublisherRSS.php?view_id=23&mode=agendas` (and `mode=minutes`; the agenda viewer returned HTML, so prove a PDF in Stage A). Fauquier `fauquier-va.granicus.com` views 3 to 6 (4 Board of Supervisors, 6 Planning Commission; `AgendaViewer.php` redirects to an S3 PDF). Frederick `fcva.granicus.com` views 1 and 4. Leesburg `leesburgva.granicus.com` view 2. Manassas `manassascity.granicus.com` view 1 (one clip returned an empty PDF). Loudoun before 2026-07-14 is `loudoun.granicus.com` view 92.
  - **eSCRIBE.** Loudoun since July 2026: `https://pub-loudoun.escribemeetings.com`, calendar API `POST /MeetingsCalendarView.aspx/GetCalendarMeetings` with `{"calendarStartDate":...,"calendarEndDate":...}`, meeting pages `/Meeting.aspx?Id=<guid>&Agenda=Agenda&lang=English`, files `/FileStream.ashx?DocumentId=<n>` through `fetch.py` (plain curl gets a browser check). Loudoun's Laserfiche WebLink (`lfportal.loudoun.gov`) sent search to a sign-in page; browse its folders instead.
  - **BoardDocs** (meeting lists proven, no search). Accomack `https://go.boarddocs.com/va/coa/Board.nsf`, committee `A9HDJ935F0C9`: `POST BD-GetMeetingsList?open` with `current_committee_id`, then `BD-GetAgenda?open` with `id`. Files need the session cookie from `/Public` and a Referer. Culpeper County `go.boarddocs.com/va/ccva/Board.nsf/Public`, committee `A9HDKP3626D7` (prove a file). `va/tocva` is the Town of Culpeper.
  - **Static pages.** Fluvanna `fluvanna.gov/meetings` (direct PDFs), Henrico `henrico.gov/supervisors/supervisors-agenda-o-gram/` (find the Planning Commission page), Brunswick and Greensville (direct PDFs) and the Town of Remington (`remington-va.gov/government/agendas` and `/minutes`, a Wix site with PDFs on `usrfiles.com`).
  - **Land use and permit portals.** Tyler EnerGov self-service answers an anonymous keyword search through `/api/energov/search/criteria`, then `/search/search` (the probe's `work/probe/local/energov.py` does both): Loudoun LandMARC `loudouncountyvaeg.tylerhost.net/prod/selfservice` (found site plan STPL-2001-0064, "Loudoun Energy Center Peaker Power Plant"), Manassas `energovcss24.manassasva.gov/energov_prod/selfservice`, Accomack, Goochland (conditional use case CU-2026-00014, VALCO2 Goochland), Dinwiddie and Fauquier `commdevpay.fauquiercounty.gov/Energov_Prod/SelfService`. Chesterfield and Chesapeake use Accela Citizen Access (`aca-prod.accela.com/CHESTERFIELD`, `/CHESAPEAKE`) and Hanover uses eTRAKiT; all three are ASP.NET postback forms to script in Stage A. Only "data center", "generator" and "power plant" were tried, so the harvester runs every plant and lead name.
  - **Not solved yet:** Pittsylvania's AgendaCenter loads empty and its `/129/Agendas-Minutes` page has no links in the HTML (try `--render`). Spotsylvania's Board of Supervisors and Planning Commission location. Prince William's Tyler portal (`egcss.pwcgov.org/SelfService`, every search call answered 500) and `eservice.pwcgov.org` (Cloudflare 403 even after clearance). Buchanan and Alleghany county sites (domains not found). Culpeper County planning cases, Leesburg planning cases and Frederick's land use portal. Henrico, Hanover and Frederick Planning Commission agendas.
- **News.** Plain curl works for Cardinal News (`/feed/` and sitemap), Utility Dive, RTO Insider, the Lee papers (richmond.com, Daily Progress, Danville Register and Bee, InsideNoVa, Loudoun Times-Mirror, Prince William Times, each with `/search/?f=rss&t=article&l=25`), WTOP and VPM. Virginia Mercury pages need `cf_impersonate`, but its `/feed/` works with curl. Virginia Business and Data Center Dynamics need `fetch.py`. The Washington Post failed every route; use Wayback copies. Loudoun Now, Fauquier Now, WHRO and SWVA Today have no feed, so search their sites.

## Human walls (expected)

Each becomes a `human_wall` sentence in `coverage.json` unless Stage A finds a way through. No script signs in with Baird's credentials.

- **SCC business entity search,** if the browser render cannot pass reCAPTCHA: Baird looks up the named LLCs by hand (list drafted).
- **DEQ permits older than the public lists,** and application files: a public records request to DEQ, drafted for Baird with the facility names and registration numbers.
- **DEQ notice event pages,** if the render cannot pass the Akamai check: Baird opens the named notices in a browser.
- **Local records not posted online** (Buchanan, Alleghany and any town Stage A cannot find): an email to the clerk, drafted for Baird.
- **Prince William's land use portal,** if the search keeps failing: Baird runs the Digital Gateway and data center searches in a browser.

## Manual rules the run leans on

The repo CLAUDE.md hard requirements apply in full. Virginia leans on these:

- **Adds.** One verified source is enough: a PJM queue row, an SCC case, a DEQ application or a county record. A data center backup fleet at 50 MW summed nameplate is an add with Backup Power yes. Owner goes on every add.
- **Merchant plants.** Expedition is a Tenaska affiliate project; keep the named LLCs at 100 percent. Excursion, Tallmadge, Stack Danville and the other queue projects carry the queue applicant or project LLC at 100 percent. Doswell and Tenaska Virginia owners come from the settled comment threads and the open one.
- **Status changes.** Green needs two independent publishers. An SCC order and a Dominion filing count as two.
- **Conversions.** Clinch River (2016) and Spruance (2019) are second timepoints that keep the conversion year. A coal unit that later burned gas (Bremo 3 and 4, Possum Point 3 and 4) is a conversion record only with a document that gives the gas years.
- **Fuel cells.** Gas fuel cells are out of scope because the gas is not burned.
- **Units.** A combined cycle block is one unit. Capacity is electrical nameplate only; engine fleets are summed nameplate.
- **Status Detail and Notes** are additive, newest on top, and Status Detail carries its own links.
- **Dates.** Start year never goes on shelved or cancelled units, and retired year never goes on mothballed ones.
- **Sources.** Wayback copies are citable. gem.wiki is never cited, and the Sierra Club list is reference only. Cleanview, interconnection.fyi and everydatacenter.com start a search but never carry a value alone.
- **North Carolina overlap.** The Dominion update serves both states. The Virginia run stages only Virginia plants and the placeholders GEM puts in Virginia; the North Carolina run reads the same plan again for its own plants (Baird 2026-11-25).

## Guardrails (all exist; nothing to build)

- Run `access_check.py --scope us-va` before anything else reads the web.
- `state_gate.py` gates: `access-proof`, `statewide-coverage`, `permit-system`, `local-records`, `chase`, `ids_followup`, `dedup`, `queues`, `data-centers`, `irp-plans`, `validation`, `location`, `additive`, `questions`, `watch-case`, `add-basics`, `access`, `unit-names` and `headers`.
- `qc_checks.py --staged` with zero errors.
- `url_verifier.py` on every URL.
- `entity_lookup.py` before every new owner.
- `access_audit.py batches/us-va --retry` on every give-up.

## New tooling (build in Stage A, each with an offline test on saved sample pages)

Follow the Kentucky, Wisconsin and Oklahoma harvesters and their tests (`tests/test_harvest_permits_kentucky.py`, `tests/test_harvest_psc_kentucky.py`, `tests/test_harvest_local_kentucky.py`). Build on `scripts/harvest_lib.py` (`get`, `wayback_url`, `harvest_out`, `docket_cache`, `report_failure`, `tag_batch`). When a server answers a document request with an HTML page, detect it by content type and the `%PDF` bytes and fall back to Wayback. The probe samples in `scopes/us-va/work/probe/` are the test fixtures; copy the ones a test needs into `tests/fixtures/` and keep them small.

1. **`scopes/us-va/harvest_permits.py`**
   - Read the DEQ data center table, the Title V table and the weekly active applications xlsx (read the xlsx link from the air permits page), and the project pages for contested permits. Download every permit PDF for a GEM plant, an owner, a lead, or a power-like or data center row. Data center rows are all downloaded, because `us-va-dc` uses the same harvest.
   - Search Virginia Permit Transparency by name for every GEM plant, owner and lead, and by data center terms, and record how far back it reaches.
   - Read ECHO for SIC 4911, 4931 and 7374, and the RBLC for Virginia.
   - Read the notice page, and the notice event pages if the render route works.
   - Any power-like name with no GEM match goes to `_unmatched.md` (power, generating, energy center, turbine, engine, data center, generator, fuel cell).
   - Download under `scopes/us-va/work/permits/docs/<registration>/`, extract with `pdftotext -layout` and OCR scans. Pull units, MW or ekW, make and model, engine counts, fuel, operating limits and dates.
   - Write `scopes/us-va/work/permits/<plant_id>.md` and `.json` plus `index.json`.
2. **`scopes/us-va/harvest_psc.py`** (the SCC; the name keeps the `build_state_brief.py --harvest` contract)
   - From the Breeze API, list every `PUR` case since 2021 whose caption names a generating facility, a certificate, a retirement, a rate adjustment clause for a plant, a resource plan, a data center tariff or contract, a large load, or an acquisition. Search by caption for every GEM plant and lead name and every owner (Dominion, Virginia Electric and Power, Appalachian Power, ODEC, Tenaska, Expedition, Excursion, Tallmadge, Hyperscale, Rappahannock, NOVEC, NRG, LS Power, Doswell). Add every case named above.
   - Run the full-text search (`FilterPdfSearch`) for the plant and lead names.
   - For each kept case, list its documents and download the application, the testimony that describes the plant, the hearing examiner's report, the final order and every answer to a data request that names a unit, into `scopes/us-va/work/psc/<case>/`. Extract them.
   - Write `batches/us-va/harvest/psc_dockets.json` in the `build_state_brief.py --harvest` contract.
3. **`scopes/us-va/harvest_local.py`**
   - One reader per platform (AgendaCenter, CivicClerk, Granicus RSS, eSCRIBE, BoardDocs, static pages, Legistar for Richmond) and one per land use portal type (EnerGov, Accela, eTRAKiT). Start from the probe's `work/probe/local/energov.py` and `cp_search.py`.
   - Read every agenda, packet and minutes file since 2024-01-01 from every body listed under Access, plus the ones Stage A finds (Pittsylvania, Spotsylvania, Shenandoah County and Strasburg for Tallmadge, Henry County and Danville for Stack Danville, Fluvanna for Excursion, Hanover for the Doswell expansion, Charles City, Buchanan, Alleghany, Culpeper's town, Warrenton and Leesburg).
   - Search each for the plant names, the leads, "data center", "generator", "turbine", "natural gas", "power plant", "Dominion", "Tenaska", "conditional use permit", "special use permit", rezoning, "comprehensive plan amendment" and tax abatement. Quote multi-word terms on AgendaCenter.
   - Search each land use portal for every plant and lead name and for data center, generator and power plant.
   - Write `batches/us-va/harvest/local_records.json` and `.md`. Bodies with nothing posted go to `not_posted`, each with the clerk's contact for the drafted email.
4. **`scopes/us-va/queues.json`**
   - `{"state":"VA","name":"Virginia","markets":["PJM"],"pjm_states":["VA"],"known":{...}}` on the Maryland pattern.
   - `known` patterns: Chesterfield (AF1-128), Cumberland (Cunningham-Elmont, C01-1111 and C01-1112), Expedition (AH1-712, AH1-723, C01-2122, C01-2123), Excursion (C01-2124, C01-2125), Tallmadge (C01-1401), Stack Danville (C01-1931), Doswell (C01-1760), Possum Point (AH1-696), Louisa (C01-1167), Marsh Run (C01-1238), Gordonsville (AH1-676), Greensville, Remington, Wise, Pittsylvania and C4GT. Check each string against the XML.
5. **`scopes/us-va/irp_plans.json`** and `irp_sheet.py` aliases, newest first:
   - Dominion Energy Virginia's 2026 update (PUR-2026-00163, the SCC copy and the Dominion copy), the 2025 update (PUR-2025-00184) and the 2024 plan (PUR-2024-00184), each read in full with every alternative portfolio. The North Carolina sections are read for shared content only.
   - Dominion's Q3 2026 earnings deck and the data center load case PUR-2024-00144.
   - Appalachian Power's newest plan (PUR-2022-00051 in Virginia, and the newest West Virginia or AEP plan) and its `powering-our-future` page.
   - ODEC's integrated resource plan and its Marsh Run and Louisa documents.
   - The member cooperatives (Rappahannock, including PUR-2026-00091, NOVEC, Shenandoah Valley, A&N, Mecklenburg and the others) and the municipal utilities, each searched for a plan or a generation filing.
   - Add each utility as a row on the US IRPs tab draft for Baird (the repo never writes the tab).
6. **`fetch.py` host rules** in `work/fetch_routes.json`: `www.deq.virginia.gov` and `virginiamercury.com` use `cf_impersonate`; `permits.virginia.gov` uses plain curl, not `curl_cffi`; Fauquier, Frederick and Leesburg Granicus hosts and `datacenterdynamics.com` use the clearance route; `manassasparkva.gov` and `pub-loudoun.escribemeetings.com` files use `--render` or the eSCRIBE route; `investors.dominionenergy.com` uses the ladder. Add a Virginia row to `docs/reference/site_access.md` for each.

## Known leads the run must settle (each becomes a record or a coverage answer)

- **Chesterfield Energy Reliability Center.** Rider CERC (PUR-2026-00022), the air permit appeal, construction status after the 2026-11-19 open house, and the 2029 start. The news gives 944 MW, GEM 4 x 250 MW and the PJM row AF1-128 569 MW; settle nameplate from the certificate order and the air permit and explain the queue figure. Answer Amalia's note with a document.
- **Cumberland Energy Center.** Dominion announced it in May 2026 and the county approved CUP 26-03 in October. PJM rows C01-1111 and C01-1112 (Cunningham-Elmont, 1,619 MW each) are the likely match against GEM's 1,466 MW units. Find the SCC certificate case or the Dominion release, the turbine model, the unit years and whether placeholders 1 and 2 are the same project.
- **Expedition.** PUR-2026-00102, the affiliate case PUR-2026-00121 and DEQ application 81947-1 (PSD). PJM rows AH1-712 (611 MW), AH1-723 (712 MW), C01-2122 (108 MW) and C01-2123 (209 MW). Get the turbine model, the unit MW, the owner LLCs and the in-service year, and say whether the C01 rows are uprates or new units.
- **Excursion Generating I and II (new).** PJM C01-2124 and C01-2125, 780 MW each, at the Bremo 230 kV substation in Fluvanna County. Not in GEM. Find the developer (possibly a Tenaska affiliate, like Expedition next door), any SCC case, any DEQ application and Fluvanna records. The add threshold is one source, so the queue row alone adds it at announced.
- **Tallmadge Power (new).** SCC certificate PUR-2026-00151, Shenandoah County, PJM C01-1401 (376.6 MW). DEQ's weekly list has Takanock Tallmadge, a data center with power generation, at Strasburg. Read the application for units, technology and owner. A gas plant serving a data center is an add like any other.
- **Stack Danville Gen Power 4 (new).** PJM C01-1931, 520 MW, Henry County. Find the developer and any county record, and check the Danville and Pittsylvania data center news.
- **Doswell expansion (new unit or plant).** PJM C01-1760, 449.6 MW, Hanover County. Match to Doswell and stage a new unit if a document gives the technology.
- **Rappahannock Electric Cooperative and Hyperscale Generation Services.** PUR-2026-00091. Read what is generated, where and by whom.
- **Possum Point.** The 2026 update's unit 6 combined cycle uprate (2030) and PJM AH1-696 (94 MW). Also the gas history of units 3 and 4 against the tracking rule (only from 2020 on).
- **Louisa and Marsh Run (ODEC).** PJM C01-1167 (65.8 MW at Louisa) and C01-1238 (59.3 MW at Marsh Run), plus Louisa 5's 198.9 against 171 MW and Marsh Run's cancelled unit 4.
- **Other PJM gas rows** AH1-677 (67 MW) and AH1-687 (51 MW): match or add.
- **Bremo.** Coal units 3 and 4 burned gas after 2014; check whether any gas years fall from 2020 on, and whether Excursion reuses the site.
- **Dominion placeholders 1, 5 and 7** against the 2026 update (see Decisions). The update adds about 9 GW of gas; list every gas resource it names, by year and MW, and match each to a GEM plant, a lead or a placeholder.
- **Gordonsville and Pittsylvania IC.** Both shelved: check for revival in PJM or SCC. Gordonsville's AH1-676 is withdrawn.
- **Remington Data Center and Remington Technology Park.** Permit 74172-3 (24 Caterpillar G3520H engines at 2,485 ekW, about 59.6 MW), application 74172-5 (2026-07-24), the 488 fuel cells, and the EIP "proposed" status. Settle what still burns gas or diesel at 50 MW or more.
- **Vantage fleets.** VA2 (eight Solar SMT-130 turbines, about 132 MW, permitted 2023) against Ashburn II; VA3 application 74284-3; Ashburn III; Fredericksburg; Sterling VA16; and any later campus.
- **CloudHQ MDC and MCC.** Reconcile the two MDC fleets (120 and 495 MW) with permits and the Cloud HQ application 74107-7. EIA's neighbor 7797 is not a match.
- **NRG Data Center 3 and 4.** Find the site, the gas source and a document for the 2030 and 2032 years.
- **Wise Innovation Hub.** The February 2026 report of 600 MW in phases against GEM's 100 MW first phase.
- **Data centers with on-site prime or bridge power.** Digital Dulles in Loudoun (23 gas turbines proposed), the Charles City County data center's pending turbine application, Goochland's VALCO2 (CU-2026-00014), the Loudoun Energy Center peaker site plan STPL-2001-0064 (check whether it was built and whether GEM has it), and Tallmadge. FuelCell Energy's up to 360 MW at Virginia data centers is out of scope unless a site also burns gas. Every site `data_center_fleets.py` lists at 50 MW summed nameplate or with unknown capacity is answered under `data_centers`; the full backup-only census is `us-va-dc`.
- **Wolf Hills.** AEP Generation Resources bought 100 percent in August 2026; the rows still say Last Updated 2021. Settle owner and notes.
- **Tenaska Virginia.** Answer Natalia's open thread with a document (the FERC or Tenaska filing for the JERA Americas share transfer).
- **Clinch River.** Appalachian Power's 2030 retirement and any later statement.
- **Commonwealth Chesapeake.** Mothballed or operating: EIA 55381 says operating; stage the status the documents support.
- **Low Moor, Northern Neck and Buchanan Generation.** Adds on the EIA record plus one document each where they are in scope and live.
- **Out of scope:** Dominion's 2.6 GW in Grant County, West Virginia. Say so in the scope-wide notes; it belongs to a West Virginia batch.
- **Capacity gaps** at Bear Garden and Remington 2.
- **Ownership.** Tenaska Virginia, Doswell, Hopewell, Potomac Energy Center (Blackstone), Possum Point and any pending sales.
- **Every EIA plant missing from GEM** in `work/ids_us-virginia.md` (gate `ids_followup`), every queue row in `needs_answer` (gate `queues`), every data center site (gate `data-centers`), and every plan in `irp_plans.json` (gate `irp-plans`).

## The run

A. **Start and build.**
   - From `scripts/`: fresh pull, `pull_gem_db.py --map-only`, `scope_filter.py`, `export_to_dump.py`.
   - Check Amalia's latest edits against the 2026-11-24 list above and record what changed in this plan.
   - Rerun `worklist.py --state Virginia`, `validation_report.py --state Virginia`, `assigned_comments.py --state Virginia`, `no_tracker.py --state Virginia`, `eia860m.py` (the October file is due 2026-11-24; use it if out), `match_ids.py --state Virginia`, `irp_sheet.py --state Virginia`, `captive_lng.py --state Virginia` and `location_candidates.py`.
   - Write `scopes/us-va/note.md` updates, `coverage.json` (every source above, each proven live, with `permit_record` for the four DEQ sources, `permit_notices` for the notice page, and `local_records` for the county and town bodies and land use portals), `queues.json`, `irp_plans.json` and `batches/us-va/extra_tasks.json`. The extra tasks are the Tenaska thread, the ID false alarms with the answer to give, the three EIA plants, and the new leads above.
   - Settle the open probe items: the SCC entity search render, the DEQ notice render, the GeoHub, the Permit Transparency window, Pittsylvania, Spotsylvania, Prince William's portal, Buchanan, Alleghany, the unproven Granicus and BoardDocs downloads, the Accela and eTRAKiT forms, and the cooperative and municipal plan files.
   - Build the three harvesters with tests.
   - Run `access_check.py --scope us-va` and fix or wall every unproven entry.
B. **Harvest.**
   - `scopes/us-va/harvest_permits.py`, `harvest_psc.py` and `harvest_local.py`.
   - `pull_queues.py --state VA`, then `data_center_fleets.py --state Virginia`.
   - `irp_plans.py --state Virginia`.
   - `check_existing_links.py --state Virginia --batch batches/us-va`.
   - `access_audit.py batches/us-va --retry`.
   - No stop before the sweep (changed 2026-12-01; the unattended run rules are in `notes/autonomous_run_plan_2026-12-01.md`).
C. **Briefs and sweep.**
   - `build_state_brief.py --state Virginia --mode update --scope all --batch batches/us-va --worklist work/worklist_us-va.csv --extra-tasks batches/us-va/extra_tasks.json --validation work/validation_us-virginia.json --ids work/ids_us-virginia.json --irp work/irp_us-virginia.json --captive work/captive_us-virginia.json --location work/location_us-va.json --existing-links batches/us-va/existing_links.json --harvest batches/us-va/harvest --data-centers`.
   - `build_sweep_args.py --batch batches/us-va`.
   - The `state-sweep` workflow: Sonnet per plant or plant group, and Opus for the scope-wide agent. The scope-wide agent reads `briefs/_irp.md`, every plan in `irp_plans.json`, the queue answers, the data center list, the local records index, the SCC case index and every statewide `coverage.json` entry, recording `read` and `date` for each.
D. **Location.** The nine candidates through `docs/reference/location.md`, then `build_sweep_args.py --location-review` for the short Opus pass on any plant handed back with `location_needs_review: true`.
E. **Assemble and gate.**
   - `assemble_state.py --batch batches/us-va` and `dedup_check.py --batch batches/us-va`.
   - `state_gate.py --batch batches/us-va --validation work/validation_us-virginia.json --entity-check --strict-questions --strict-proof`.
   - `qc_checks.py --staged` with zero errors (run it per lane file if it trips on `_state.json`, as in Wisconsin).
   - `entity_lookup.py` for the Tenaska, Excursion, Tallmadge and Stack Danville LLCs, NRG, AEP Generation Resources and every new owner.
F. **Deliverables and page.**
   - `build_review_package.py --staging-dir batches/us-va/staging --scope us-va --mode update --irp` with a fresh stamp.
   - Add `batches/us-va/staging` to the `amalia` page dirs, then `review_app/build_all.py --only amalia`.
   - Publish to https://claude.ai/artifact/7bnX9RMity3Yw5mdaojNaL from the work profile, then `build_all.py --mark-published amalia`.
G. **Drafts for a person** in `batches/us-va/drafts_for_baird.md`.
   - IDs to type, and the EIP and Sierra Club rows to paste.
   - The IRP boxes to tick, and draft US IRPs tab rows and Notes lines for each utility beyond Dominion.
   - The reply for Natalia's Tenaska thread.
   - The DEQ public records request, the clerk emails, the LLC lookups and any browser steps the walls leave.
   - The North Carolina reconciliation note.
   - The close-out checks before the roster row moves: `validation_report.py --closeout` prints CLOSE-OUT CLEAN and `assigned_comments.py --closeout` prints COMMENTS CLEAN.

## After this batch: `us-va-dc`

The backup fleet census reuses the DEQ harvest. Its own plan is written when this batch reaches Stage F: every data center permit in the DEQ table and the weekly list, summed engine nameplate per campus, the 50 MW threshold, Backup Power yes, owner, and the county record for each site. Expect well over a hundred campuses, mostly in Loudoun, Prince William, Fauquier, Culpeper and Stafford, so it runs as its own sweep with its own review page dirs entry.

### Engine totals to recheck (settled 2026-12-02)

The repaired permit table reader was run again on 2026-12-02 and every site where it disagreed with the batch was counted by hand from the permit text (`scratchpad` hand count, results below). Corrections were made in the batch's statewide file and the batch was rebuilt.

- Gainesville Crossing, permit file 74241: the reader was right. The file holds three permits (Building 1, Building 2, Buildings 4 and 5 with the security center): 229 engines, 567.05 MW. The batch had counted Building 1 only. The record is now the whole campus.
- NTT Gigabit Plaza, permit 74120-7: 306.2 MW. The batch used the de-rated 1,500 ekW for 27 Kohler sets whose nameplate is 1,600 ekW.
- Equinix Culpeper CU1 to CU4, permit 41064-8: 26 engines and 59.5 MW; the batch had 18 sets of 2,500 kWe where the table has 16.
- The batch was right on QTS Ashburn Shellhorn (65, 162.5 MW), Digital Loudoun 3 and 4 (245, 715.85 MW), Equinix Filigree Court (41, 94.65 MW; the site is in Ashburn, all under permit 73233-8), Amazon IAD-264, IAD-7, Digital Western Lands, Microsoft Leesburg, and the two Microsoft Mecklenburg sites (horsepower only, capacity stays blank).
- CyrusOne Kincora and Amazon IAD-55 now read the same as the batch.
- QTS Richmond V (L100001089971): the question on the plant now recommends 255 engines and 627.5 MW, adding the eight 1,250 kW house generators in permit 53259-1.
- Still read wrong by the reader, hand counts stand: Digital Realty Ashburn (73370-12, -13), Equinix Ashburn (73946), Equinix DC-21 and DC-22 (74189), Nova Mango Farms (74216).

## What done looks like

- Every plant in the scoped export has a record, a question or a re-verified blue cell, each with a verified source.
- Every validation item is cleared by an edit.
- The Tenaska thread is answered.
- Every gate passes, `qc_checks.py --staged` shows zero errors and `access_check.py --scope us-va` is fresh.
- Every data center site, queue row, EIA gap and resource plan has its answer in `coverage.json`.
- Amalia's page is rebuilt and published, and the drafts for a person are listed.
- `batches/us-va-dc` is queued with the DEQ harvest it needs (every data center permit downloaded).

## Stage status

- Stage A (2026-11-25): fresh pull and start scripts rerun on the October 2026 EIA file (validation 14 fixes, 1 open comment thread, 20 ID tasks, 7 location candidates). No Virginia row changed after the 2026-11-24 list, so Amalia's baseline is as above. `queues.json` (known patterns from the first run; 24 requests to answer), `extra_tasks.json`, `coverage.json` (36 sources, all proven by `access_check.py`), `irp_plans.json` and the SCC harvester with its test are written. The DEQ and local harvesters are being built.
- Stage B (2026-11-30): permit, commission, queue, resource plan, existing link and data center steps ran 2026-11-25. The local harvest stopped on 2026-11-27 after 13 bodies and was rerun in full: 49 bodies, 4,274 records with findings in `batches/us-va/harvest/local_records.json`. Surry and Orange moved from AgendaCenter (frozen at May 2021) to CivicClerk (`surrycova`, `orangecova`). Still open before the sweep: Greensville, Warrenton and Strasburg list no documents (Strasburg's meeting pages do load through `fetch.py --render`, so the reader needs fixing; Warrenton's AgendaCenter answers), Chesapeake's Accela listing failed, Hanover's eTRAKiT read only the first page for Doswell and Chickahominy, and the EnerGov keyword search (module 2) returns HTTP 500 on all six portals. `access_audit.py --retry`: 57 give-ups, 36 now pass, 17 gone (no saved copy either), 4 other.
- Fresh pull 2026-12-01 (108 Virginia unit rows, 34 tagged ALQ42026, up from 18). Amalia is working Virginia data centers herself: since 2026-11-24 she added Amazon IAD-120/121/122, Digital Carver Brickyard, Chirisa Richmond, Clean Arc VA-1, Iron Mountain Henrico, Iron Mountain Manassas and QTS Richmond V, edited Cloud HQ MCC, NRG Data Center 3 and 4, and set Pittsylvania to cancelled. Commonwealth Chesapeake, Vantage Ashburn I, the three Dominion placeholders, Gordonsville and Wise were also touched. All of these are baseline: the sweep cites around them and `dedup_check.py` runs on a pull taken at assembly time, so her adds are never staged twice. Re-pull before assembly and again before the page is built.
- Stages C to F (2026-12-01): 50 per-plant Sonnet agents, 16 scope-wide Sonnet agents, Opus merge. Two gate fix rounds (record shapes, coverage ids, milestones, chase wording, access notes); GATE CLEAN at 11:25 ET. Packet `gogpt_batch_20261201_1129_ET_us-va_update` built and published on Amalia's page. Stage G: `drafts_for_baird.md`, roster row and `INDEX.md` written. Open: the local records rerun with the repaired readers was still running at the build; its finds go to a follow-on batch. `clean_work.py` waits until that run ends.
- Follow-on (2026-12-02): data center step rerun with the repaired reader, every disagreement hand-counted (Gainesville Crossing, NTT Gigabit Plaza and Equinix Culpeper corrected; QTS Richmond V question fixed); local records the fixed readers added read by one Sonnet agent (two Greensville County adds, one watch item, three questions). GATE CLEAN, packet `gogpt_batch_20261202_1034_ET_us-va_update`, Amalia's page version 205.
