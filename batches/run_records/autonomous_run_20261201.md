# Unattended run: Virginia, Wyoming, Utah, Arizona (started 2026-12-01)

Plan: `notes/autonomous_run_plan_2026-12-01.md`. Sections 1 to 7 were written on 2026-12-02, after the follow-on work that closed the open items.

## 1. Where things stand

All four states are staged, pass the gate and are on Amalia's review page (version 206, published 2026-12-02). Virginia and Wyoming were rebuilt on 2026-12-02 after follow-on work; Utah and Arizona keep their 2026-12-01 packets. Nothing was written to the database, nothing was pushed, and every packet is waiting for review.

| State | Plants read | Edits | New plants | New units | Questions | Watch items | Gate | Packet | Page |
|---|---|---|---|---|---|---|---|---|---|
| Virginia | 50 | 236 | 109 | 16 | 89 | 13 | clean | `gogpt_batch_20261202_1034_ET_us-va_update` | yes |
| Wyoming | 11 | 109 | 6 | 1 | 55 | 9 | clean | `gogpt_batch_20261202_1047_ET_us-wy_update` | yes |
| Utah | 14 | 96 | 15 | 9 | 29 | 6 | clean | `gogpt_batch_20261201_1451_ET_us-ut_update` | yes |
| Arizona | 45 | 281 | 9 | 6 | 84 | 10 | clean | `gogpt_batch_20261201_1514_ET_us-az_update` | yes |

Most of Virginia's 109 new plants are data center backup diesel fleets taken from state air permits.

## 2. What went right

- Splitting the statewide search into source families (queues, plans, permits, local records, data centers, federal sources), one agent each with a shared written contract, made Virginia's 158 data center sites tractable. Later states reused the contract with a section of lessons, and their first gate rounds were shorter.
- The state air permit records scripted cleanly in all four states: Virginia's DEQ document pages, Utah's approval order register, Arizona's ADEQ and county pages through the Chrome fingerprint, and Wyoming's Open Air system once the disclaimer session was scripted. Commission dockets scripted too: Virginia's case API, Arizona's eDocket JSON and Wyoming's docket system.
- Permit reading found real projects GEM lacked: the Microsoft Cheyenne generator fleets, Shute Creek, Rolling Cedar and Deer Creek in Wyoming; the Steele, Sunridge and Eagle Eye siting cases and the North Loop turbines in Arizona; and many Virginia and Utah data center fleets.
- Sonnet held up for plant research and for reading one plan or one source family. The gates caught every record-shape problem before a packet was built.
- Re-assembly reproduces the staging exactly. On 2026-12-02 both Virginia and Wyoming re-assembled to identical records, so follow-on findings could be merged into the statewide file and rebuilt safely.

## 3. What went wrong

- **A resource plan was missed.** Wyoming's plan reader wrote that no Cheyenne Light plan was public. The 2026 plan had been filed with the Wyoming commission on June 30, 2026. The harvester had saved only the first five filings of that docket, and the plan itself was not among them. It was found and read on 2026-12-02 (five watch items), and `fetch.py` now opens commission files by name so they can be cited.
- **The permit table reader was wrong on many Virginia permits.** It was repaired twice, and the remaining disagreements were counted by hand on 2026-12-02. The batch's own hand counts were right on most sites, but three were corrected: Gainesville Crossing (only one building of four had been counted; now 567.05 MW), NTT Gigabit Plaza (a de-rated figure had been used; now 306.2 MW at nameplate) and Equinix Culpeper CU1 to CU4 (two engines too many; now 59.5 MW). One plant agent left eight 1,250 kW house generators out of QTS Richmond V as "under the threshold", which misreads the rule; the question now recommends 627.5 MW.
- **Local records lagged.** Virginia's briefs were built from the harvest before five readers were fixed. A follow-on agent read the added records on 2026-12-02 and found two Greensville County data center campuses with on-site gas plants. Utah merged before its county records harvest finished, and that harvest had never written its output; it was rerun on 2026-12-02 (see the Utah line below).
- **Sources not reached.** Navajo County, Arizona, posts no 2024 or later board or planning agendas online. Its AgendaCenter holds only archives, its pages link only to YouTube, and no agenda service hosts it; it is listed for a records request. The other walls are in each state's drafts file: the Virginia and Arizona company lookups behind captchas, the Prince William County land use portal, the utility OASIS queues and blackhillsenergy.com.
- **Agents corrected after the fact.** Arizona's Apache GT5 and GT6 and Wyoming's Cheyenne Prairie 02A were written in the wrong record shape and had to be reshaped to stage as new units. Arizona's Cholla and Saguaro units came from two agents each and were merged by hand.
- **Look at these first on the page.** Virginia data center adds against Amalia's own newest rows, since she was adding the same sites; Digital Dulles (announced on one article); Remington's 534 MW; the two Greensville campuses, which may be one developer; Utah's Aligned West Valley City answered as under the bar; Wyoming's Evanston point moved 15 km to the Atlas site.
- **Older files.** Utah's statewide agents read the county records harvested by midday on 2026-12-01, not the full harvest.

## 4. Decisions made without you

Fixed by the plan: the order Virginia, Wyoming, Utah, Arizona; every "for Baird to confirm" default taken; colleagues' recent values changed only when a document disagrees; project calls staged as suggestions or questions, never held back; one review page (Amalia's); local commits on `baird`, no push.

Logged calls, by state (the full wording and how to reverse each is in the decision log below):

- **Virginia.** The data center census was staged in this batch rather than a later one, because the data center gate requires it. Digital Dulles is announced, not pre-construction. Seven Amazon and other sites with no engines named are watch items. Remington's question recommends 534 MW. The batch's hand counts were kept over the reader except where a recount on 2026-12-02 proved the reader right. Gainesville Crossing was widened to the whole campus. Otterdam Technology Group and MAMaC Tech Campus One are two plants, not one. Amazon Warrenton is a watch item because its approvals are under a court stay (the gate notes that data center generators are normally an add, not a watch item).
- **Utah.** Merged without waiting for the county harvest. Central Utah Agri-Park is a duplicate check, not an add. Aligned West Valley City is under the bar at 24 MW from its approval order. Fairfield cites the project file, not the scanned order. Baccara's point accepted as exact.
- **Arizona.** The resource plan agent's Cholla units were kept over the plant agent's. The docket agent's Saguaro records were kept. Apache GT5 and GT6 are adds, and the GT7 and GT8 status is a question. A place-only location card keeps the current point (assembler and gate change).
- **Wyoming.** The main Microsoft campus stages with capacity blank (horsepower only). Cheyenne Prairie 02A was reshaped to a new unit. In the Cheyenne Light 2026 plan, the preferred 36 MW engine tranches and the Wygen II conversion are watch items, not adds: the engines are under 50 MW with no site, and the conversion is not in the preferred plan. Say if you want the conversion staged as a unit.

## 5. What only a person can do

- Virginia: [drafts_for_baird.md](../us-va/drafts_for_baird.md). Top three: check the data center adds against Amalia's newest rows; open the Loudoun land use portal for Digital Dulles; confirm Remington's permit total.
- Wyoming: [drafts_for_baird.md](../us-wy/drafts_for_baird.md). Top three: check the six entity records; paste the Prometheus and Evanston reply on the open comment; compare the Evanston points on the map.
- Utah: [drafts_for_baird.md](../us-ut/drafts_for_baird.md). Top three: check the 15 new plants against the database; look for a Division of Air Quality application for QTS North Virtual Drive; tell Central Utah Agri-Park apart from Currant Creek and queue request C2-02.
- Arizona: [drafts_for_baird.md](../us-az/drafts_for_baird.md). Top three: check the nine new plants; look up the Steele, Sunridge and Eagle Eye project companies in the Corporation Commission business search; send the Maricopa County permit requests and the clerk emails, Navajo County included.
- All states: the review page holds 352 decisions by Amalia and Baird from October and November that are not in the store spreadsheet yet. They are safe in the page's own database. Importing them needs each reviewer's address: `python review_app/import_log.py <files> --reviewer AL=<Amalia's address> --reviewer B=<Baird's address>`.

## 6. Cost and effort

- Stage A builds: 3 Sonnet agents (Wyoming, Utah, Arizona), plus 1 Sonnet agent for the Virginia reader fixes.
- Virginia: 50 per-plant Sonnet agents, 16 statewide Sonnet agents, an Opus merge. About 1.5 hours from briefs to packet (10:00 to 11:30 ET). Two gate rounds.
- Utah: 6 Sonnet plant groups (14 plants), 4 Opus statewide agents, location reviews on Opus. About 2.5 hours (12:30 to 14:50 ET). Three gate rounds.
- Arizona: Sonnet plant agents for 45 plants, 4 Opus statewide agents, location reviews on Opus. Built alongside Utah, packet at 15:14 ET. Three gate rounds.
- Wyoming: 7 Sonnet plant groups (11 plants), 4 Opus statewide agents, 1 Sonnet follow-up on permit links, an Opus location review. About 1.3 hours (15:22 to 16:36 ET). Two gate rounds.
- Follow-on on 2026-12-02: 3 Sonnet agents (Cheyenne Light plan, Virginia local records, Virginia permit hand count), about 1.5 hours of wall clock, mostly waiting on the plan reader.
- Plant agents rerun: none failed outright; the follow-up agent in Wyoming rechecked 14 permit links after the Open Air route was fixed.

## 7. Suggested rule changes

- Commission docket harvesters should download every filing of a docket whose caption names a resource plan, not the first five. Wyoming's cap is what hid the Cheyenne Light plan.
- A plan reader that writes "no plan is public" should be required to list the commission docket search it ran; gate `irp-plans` could reject that note without one.
- The data center rule should say plainly in the statewide contract that small house and admin generators count toward the fleet total. One plant agent left them out.
- The Virginia permit table reader still cannot read one-row-per-engine Title V permits. Build a separate reader before the next Virginia data center batch, or keep the hand count step.
- The assembler writes the export's full local path into every staging file. It should write a repo-relative path, so the staging can be committed without a cleanup step.
- The decision log could carry a `date` stamp on every line; some 2026-12-01 lines have none, which made the timings above approximate.

## 8. Decision log

- 2026-12-01 10:00 ET. Fresh database pull taken (108 Virginia unit rows). Amalia's new and edited Virginia data center rows since 2026-11-24 are treated as the baseline and cited around, not redone. To change: say which of her rows to research again.
- 2026-12-01 10:03 ET. The Amalia, Dan and Baird review pages were rebuilt on the fresh pull and republished (Amalia version 198, Dan 164, Baird 186). The live Dan and Baird pages matched their last builds, so nothing was merged.
- 2026-12-01. Surry and Orange county records read from CivicClerk instead of AgendaCenter, which stopped updating in May 2021. A Sonnet agent is fixing the Strasburg, Warrenton, Greensville, Chesapeake, Hanover and EnerGov readers under the three-attempt limit.
- 2026-12-01. Wyoming, Utah and Arizona Stage A builds started on Sonnet, one agent each, in the background while Virginia continues.
- 2026-12-01 10:20 ET. Virginia access proof renewed (36 of 36 sources pass), queue file and existing link check rerun (24 queue requests to answer; 116 links, 109 live, 5 dead, 1 of those with a verified saved copy), data center list rerun on the fresh pull: 158 sites, 92 at 50 MW or more not in GEM, 29 of unknown size, 19 already in GEM, 14 with no documents.
- 2026-12-01 10:25 ET. The data center census is staged inside the Virginia batch, not left for a later `us-va-dc` batch. The run plan put the census outside this run, but the data center gate and the workflow notes require every site at 50 MW to be an add or already in GEM before the Virginia batch can pass, and a build without a clean gate is not allowed. The adds come from the air permits already downloaded, worked by Sonnet agents in groups of sites. To reverse: reject the data center cards on the page; nothing else in the batch depends on them.
- 2026-12-01 10:28 ET. The per-plant briefs were built from the 2026-11-30 local records harvest (49 bodies) instead of waiting hours for the rerun with the fixed readers. The bodies the fix adds (Strasburg, Warrenton, Greensville, Chesapeake permits, Hanover paging, EnerGov keyword search) go to the scope-wide local records agent, which reads the rerun output. To change: rebuild the briefs and rerun the affected plants.
- 2026-12-01 10:32 ET. Virginia scope-wide search split across 16 Sonnet agents instead of one: four resource plan readers (Dominion main volume, Dominion appendices, Appalachian Power, Kentucky Utilities with the two cooperatives), six source families (queues, federal and company sources with the three EIA plants GEM lacks, commission dockets, local records, state permits other than data centers, news) and six data center groups of about 26 sites each. They share one written contract (`batches/us-va/shards/_state.parts/CONTRACT.md`) and each writes its own part file; an Opus merge then writes `_state.json` and `coverage.json`. Sites for one campus may land in two groups; the merge removes duplicates and the duplicate check runs before the gate.
- 2026-12-01 11:05 ET. Virginia gate round 1. Record shapes fixed in place by script (unit verifications, milestones, not_found as sentences, unit names). The contract for later states was corrected so Wyoming, Utah and Arizona agents write the right shapes from the start.
- 2026-12-01 11:10 ET. Digital Dulles staged as announced, not pre-construction. The Loudoun County special exception record could not be read by any route, so the add rests on a Piedmont Environmental Council article of June 22, 2026. To reverse: if the county record is read, change the status card to pre-construction.
- 2026-12-01 11:10 ET. Amazon IAD-175, IAD-310 to 312, IAD-319, Skyward Holdings and Twin Creeks kept as watch items (no generation named). Their public application pages name no engines or capacity, so fuel and technology cannot be verified. The gate's advisory says backup fleets are never watch items; this is the case where no fleet is named at all. To reverse: open the permit files and turn each into an add.
- 2026-12-01 11:15 ET. Remington Data Center question recommends 534 MW, the sum of the 178 main generators in the air permit, in place of 503.1 MW.
- 2026-12-01 11:25 ET. Virginia gate round 2 clean (orphan link on Digital Dulles dropped, two chase sentences rewritten, five access notes answered with saved copies read: PointOne Remington and Vantage Fredericksburg). Plain-language pass on notes. Advisory lines left: 60 status edits without a milestone, 40 notes with leftover words, 18 lead-only values.
- 2026-12-01 11:30 ET. Virginia packet `gogpt_batch_20261201_1129_ET_us-va_update` built. Amalia (version 199), Dan (165) and Baird (187) pages republished and marked published.
- 2026-12-01 12:00 ET. The data center permit table reader was repaired a second time: counts pair with their own row, fire pumps and horsepower figures are skipped, a de-rated figure is not a second engine, and either-size rows keep the larger size. The Virginia rerun disagrees with the batch on six sites by more than a few engines and on nine by one to three. The batch's cards stay as built, since their agents read each permit by hand. The list for the follow-up batch is in `scopes/us-va/plan.md` under Engine totals to recheck. To change: hold the six data center cards named there until the follow-up batch settles them.
- 2026-12-01 12:30 ET. Utah briefs built with every flag (14 plants, 328 tasks, all plants briefed) while the full county records harvest was still running; the statewide agents wait for it before their last pass over the county records. Task list for the scope written from the plan's known leads (`batches/us-ut/extra_tasks.json`). Per-plant sweep started on Sonnet in 6 groups. Statewide search split across 4 Opus agents (resource plans, data centers, state and county records, queues with federal sources and news), sharing `batches/us-ut/shards/_state.parts/CONTRACT.md` adapted from Virginia's. To change: rebuild the briefs after the county harvest and rerun the affected plants.
- 2026-12-01 14:00 ET. Utah merged without waiting for the county records harvester, which was still running after three hours; its finds go to a follow-on batch. The statewide agents read the county records already harvested and the public notice site directly.
- 2026-12-01 14:00 ET. Central Utah Agri-Park changed from a new-to-tracker watch item to a duplicate check, since it may be the Currant Creek expansion or queue request C2-02 at Clover. To reverse: if a document separates them, turn it into an add.
- 2026-12-01 14:00 ET. Aligned West Valley City answered as under the bar at 24 MW from approval order DAQE-AN160640001-21 (eight 3,000 kilowatt generators), overriding the harvester's 51-generator figure from the 2021 project file. To reverse: if a later order permits more engines, add it.
- 2026-12-01 14:00 ET. Fairfield cites the Division of Air Quality project file in place of the scanned approval order, which the verifier cannot read; the project file states 53,900 and the emergency engines.
- 2026-12-01 14:00 ET. Baccara accepted as exact from the location review.
- 2026-12-01 14:50 ET. Utah gate clean after three fix rounds (unit numbering, owner and backup power sources, queue keys and decisions, data center fleet answers, plan owners listed as not planners, chase wording). QC zero errors. Packet `gogpt_batch_20261201_1451_ET_us-ut_update` built; Amalia's page republished (version 200) and marked published.
- 2026-12-01 14:30 ET. Arizona merged. Cholla's coal-to-gas units came from two agents; the resource plan agent's Unit 1 and Unit 3 timepoint 2 (116 and 271 MW) were kept and the other agent's sources moved onto them. Saguaro GT3 and GT4 came from both a plant agent and the docket agent; the docket agent's records were kept. Apache GT5 and GT6 were written in the wrong record shape and would have staged as watch items; they were reshaped so they stage as new units.
- 2026-12-01 14:45 ET. The assembler and gate were changed so a location card that sets the accuracy or the place fields without a new point keeps the current point and is not held to the distance rule (`location_point_kept`). To reverse: revert the two small edits in `scripts/assemble_state.py` and `scripts/state_gate.py`.
- 2026-12-01 14:45 ET. Watch item ids in the Arizona coverage file were remapped to the ids the assembler gives statewide watch items, so the resource plan answers point at real records. The same step will be needed for later states until the merge script writes the final ids itself.
- 2026-12-01 15:00 ET. Apache GT5 and GT6 kept as adds: EIA lists them operating since 2025 and they are a different pair from GEM's GT7/8. EIA now lists GT7 and GT8 as Canceled or Postponed, so a question on GT7/8 asks whether the status should change. It stays a question because a status change needs two sources. To reverse: if the cooperative confirms GT7/8 are going ahead, reject the question.
- 2026-12-01 15:15 ET. Arizona gate clean after three fix rounds (record shapes, saved copy cited for the TEP Sundt release, commission-wide cases listed as other cases, plan sheet names matched to the IRP tab, resource plan owners that do not plan listed as not planners, queue decision words, chase wording). QC zero errors. Packet `gogpt_batch_20261201_1514_ET_us-az_update` built; Amalia's page republished (versions 201 and 202, the second after local paths were removed from the staged files) and marked published.

### 15:22 ET, Wyoming stage C

- Contract written from the Arizona one, with a section of lessons from the Arizona and Utah gates.
- Plant sweep started on Sonnet: 11 plants in 7 groups. Evanston and Prometheus share a group so one agent answers the open comment on whether they are the same project.
- Four statewide agents started on Opus: resource plans, data center permits read by hand (the permit table parser found no engine counts), state and local record systems, and queues with federal sources. The Berkeley Lab queue file turned three Cheyenne Light request numbers into dates; the queue agent reads the Black Hills queue directly for the real numbers.

### 15:36 ET, Wyoming plant results

- All 11 plant agents finished. Four said the link checker could not open Wyoming air permit files, which answer only after the site's disclaimer is accepted. fetch.py now opens that disclaimer first for these files (578c122, with a test and a site_access row), and the checker passes on a Cheyenne Prairie permit.
- A Sonnet follow-up agent is re-checking the 14 permit links in five plant files and opening the leads two agents left unopened (Dave Johnston's Windstar queue lead and Deer Creek agenda; Naughton's two 48 MW queue rows and the Oil and Gas Watch page).
- Plant agents also raised: Prometheus withdrew its Casper project on October 28, 2026; a January 2026 filing shows a dual fuel burner project placed in service at Neil Simpson, which conflicts with its cancelled status (a question for the reviewer).
- Harvest quotes no longer carry email addresses (0617eb1); Kentucky, Wisconsin and Virginia harvest files cleaned (7515ead, 4d5bd55).

### 16:40 ET, Wyoming finished

- fetch.py's disk cache held the Open Air disclaimer page for one permit file from before the session route existed, so the checker kept failing on it. A cached Open Air file that is not a PDF is now ignored and fetched again. To reverse: drop the two lines after `cached = _cache_get(url)` in `scripts/fetch.py`.
- The Microsoft main campus diesel sets (61 engines) stage with capacity blank and a not-found sentence, because the permits give horsepower for most engines and no electrical rating. The Microsoft unit names were changed to 1 to 5 as the manual does.
- Cheyenne Prairie 02A (40 MW, EIA plant 57703, operating since October 2014) was written as a watch item by its agent because of its record shape; it was reshaped and stages as a new unit.
- The Wayback copy of the Black Hills docket page and the FERC agreement listing were opened; neither holds values, so both are recorded as not relevant, and the FERC files are listed for a person.
- Wyoming gate clean after two fix rounds (Microsoft data sources, unit names and milestones, saved copies, queue keys, data center totals, duplicate answers, local record notes, question lengths, the Neil Simpson validation item). Packet `gogpt_batch_20261201_1636_ET_us-wy_update` built: 108 edits, 55 questions, 6 new plants, 1 new unit, 4 watch items, 6 entity records. Amalia's page republished (version 203) and marked published.

### 2026-12-02, follow-on to close the open items

- 10:00 ET. Shared lines from the finish notes applied: site access rows for Utah, Arizona and Wyoming, the Virginia commission document address, two learned web routes, and the Tucson Electric Power and UniSource name variants in `irp_sheet.py`.
- 10:05 ET. Navajo County, Arizona: three routes tried (its AgendaCenter, the county pages, the Legistar, CivicClerk and NovusAGENDA services). Only archives before 2024 exist online. Listed for a records request. To change: if the clerk sends records, read them for Cholla.
- 10:10 ET. Wyoming plan list corrected from the documents: Rocky Mountain Power docket 20000-676-EA-24, Cheyenne Light 2026 plan docket 20003-275-EA-26, Basin's North Dakota case 25-0086 is its Bison siting application and not a plan, Tri-State's plan is dated December 1, 2023, Gillette's due date is July 1, 2025. Wyoming's two Google Sheets entries now name the real sheets.
- 10:15 ET. The Cheyenne Light 2026 plan was found in the Wyoming docket and read by a Sonnet agent. Five watch items, no adds: the preferred engines are 36 MW each with no site, and the Wygen II conversion is not in the preferred plan. To change: stage the conversion as a Wygen II gas unit at status announced, start year 2040.
- 10:20 ET. Virginia data center step rerun with the repaired reader (158 sites, 106 at 50 MW or more). Twelve disagreements counted by hand by a Sonnet agent: batch right on 8, reader on 3, neither on 1. Gainesville Crossing, NTT Gigabit Plaza and Equinix Culpeper corrected; the QTS Richmond V question rewritten to add eight house generators. Digital Realty Lemur VA3 answered as under the bar (18 sets, 37.08 MW, the whole facility per its permit).
- 10:25 ET. A Sonnet agent read 343 local records entries the fixed Virginia readers added. Two adds (Otterdam Technology Group and MAMaC Tech Campus One, Greensville County, gas plants on data center campuses, capacity blank), one watch item (Amazon Warrenton, court stay) and three questions. Kept as two plants because each has its own special use permit and approval date. To change: reject one and merge the notes if the developer confirms one site.
- 10:35 ET. Virginia re-assembled, gate clean after one round (record id after the Gainesville rename, two new site answers, one note wording, one recommendation length). Packet `gogpt_batch_20261202_1034_ET_us-va_update`.
- 10:47 ET. Wyoming re-assembled, gate clean after two rounds (the plan answer's evidence and additions fields, watch item ids). Packet `gogpt_batch_20261202_1047_ET_us-wy_update`. Amalia's page republished as version 205 after checking the live page was the 16:39 build unchanged.
- 10:50 ET. Download caches cleared with `clean_work.py` for Virginia (22 GB), Wyoming (3.4 GB) and Arizona (6.9 GB); text copies kept, manifests in each scope's `cleanups/`. Virginia has 675 files with no recorded web address; their text copies stay.
- 10:55 ET. Committed as 2961b8b. Utah's county records harvest, which never wrote its output on 2026-12-01, rerun in full.
