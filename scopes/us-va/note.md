# United States — Virginia

Scope tag `us-va`. The scoped export pulled on 2026-11-24 holds 97 unit rows at 43 plants: 58 operating, 11 pre-construction, 10 mothballed, 6 cancelled, 4 construction, 4 announced, 2 shelved and 2 retired. The roster row (older count) says 17 units in development, 12,490.2 MW. The batch goes onto Amalia Llano's review page. Amalia edited Virginia rows from November 15 to 20, 2026, and tagged her notes "ALQ42026". Her values are the starting point. Change one only when a document says otherwise, and name the document.

## State context

- **Grid.** All of Virginia is in PJM. Dominion Energy Virginia (Virginia Electric and Power Company) serves most of the state, Appalachian Power (part of American Electric Power) serves the southwest, and Old Dominion Electric Cooperative (ODEC) supplies the member cooperatives (NOVEC, Rappahannock Electric Cooperative and others). PJM's queue files are open, and its Reliability Resource Initiative (RRI) list of 2025 names fast-tracked projects (Expedition AH1-712 and AH1-723, Gordonsville AH1-676).
- **Regulator.** The State Corporation Commission (SCC) issues certificates for utility plants and approves Dominion's integrated resource plans. Its cases are numbered `PUR-<year>-<n>`, and its docket search runs on an open API behind `scc.virginia.gov/docketsearch` that lists cases and their documents and downloads the PDFs. Merchant plants also need SCC approval (Expedition is case PUR-2026-00102). The SCC's Clerk's Information System holds the business entity register; its search is behind a Google bot check (reCAPTCHA).
- **Resource plans.** Dominion files a full plan in even years and an update in odd years, jointly for Virginia and North Carolina. GEM split the 2025 update's gas evenly between the two states as placeholder plants ("Dominion Energy VA and NC 2025 IRP power station <n>"). Dominion filed its 2026 update on October 15, 2026 (SCC case PUR-2026-00163, a 400-page PDF on its resource plan page), and the batch must reconcile the placeholders with it. Appalachian Power no longer has to file plans in Virginia; its newest plan and any later statement are still read. ODEC's plan and the municipal utilities are read too.
- **Virginia Clean Economy Act.** The 2020 law requires Dominion and Appalachian Power to retire carbon-emitting units by 2045 (2050 for biomass) unless the SCC grants a reliability exception. Dominion's newest plans ask for that exception, so a planned retirement year tied to the law needs a document that still commits to it.
- **Air permits.** The Department of Environmental Quality (DEQ) permits the whole state through seven regional offices; Northern Regional Office covers Loudoun, Prince William, Fauquier and Stafford. There is no single public archive of permit documents. The complete record is pieced together from four DEQ sources: the "Issued Air Permits for Data Centers" table (each row links its permit PDF), the weekly spreadsheet of active air permit applications (with NAICS and SIC codes), the Title V permit list, and DEQ's project pages for contested permits (Chesterfield Energy Reliability Center, Expedition). Virginia Permit Transparency (`permits.virginia.gov`) has an open JSON search, but for DEQ air it holds only open applications and permits closed in the last 30 days (204 records on 2026-11-24), with no documents, so it is a cross-check only. Anything older than these sources reach goes to a public records request, drafted for Baird.
- **Utilities and owners to read.**
  - Dominion: Bear Garden, Brunswick County, Chesterfield 7 and 8, Chesterfield Energy Reliability Center, Cumberland Energy Center, Darbytown, Elizabeth River, Gordonsville, Gravel Neck, Greensville County, Ladysmith, Possum Point, Remington, Warren County, Yorktown 3, Low Moor and Northern Neck (which GEM lacks), and the 2025 plan placeholders.
  - Appalachian Power: Clinch River (coal-to-gas conversion of 2016).
  - ODEC: Louisa, Marsh Run, and its share of Clover (coal).
  - Merchant owners: Doswell (LS Power's Lightning Power, then NRG), Tenaska Virginia and Expedition (Tenaska affiliates), Potomac Energy Center (Blackstone), Hopewell cogeneration, Commonwealth Chesapeake (Tyr Energy), Wolf Hills (sold in August 2026), Spruance, Buchanan Generation (which GEM lacks) and NRG's data center plants.
  - Developers with withdrawn or stalled projects: Balico (Pittsylvania, Chickahominy) and C4GT.
  - Projects in the PJM queue or at the SCC that GEM lacks (found 2026-11-24): Excursion Generating I and II (2 x 780 MW at the Bremo substation, Fluvanna County), Tallmadge Power (376.6 MW, Shenandoah County, SCC case PUR-2026-00151, tied to the Takanock Tallmadge data center at Strasburg), Stack Danville Gen Power 4 (520 MW, Henry County), a 449.6 MW Doswell expansion, and the Rappahannock Electric Cooperative and Hyperscale Generation Services case PUR-2026-00091.
  - Out of scope: Dominion's 2.6 GW in Grant County, West Virginia.
- **Data centers.** Northern Virginia is the largest data center market in the world, with well over a hundred DEQ-permitted backup generator fleets. Already in GEM: Cloud HQ MCC Campus, CloudHQ MDC Campus, Remington Data Center, Vantage Ashburn I, II and III, Vantage Fredericksburg, Vantage Sterling VA16, Wise Innovation Hub and NRG Data Center power stations 3 and 4. The main batch covers every site with on-site prime or bridge power (gas turbines, gas engines or fuel cells running full time) plus the GEM sites. The full backup fleet census runs right after as `batches/us-va-dc`, from the same DEQ harvest (Baird 2026-11-24). Gas fuel cells are out of GOGPT scope because they do not burn the gas.

## Recent events 2024 to 2026

- **2024:**
  - Dominion filed its 2024 resource plan in October.
  - DEQ's data center permit table listed 177 permits by November.
- **2025:**
  - Balico's Pittsylvania rezoning was denied on April 15.
  - PJM selected Expedition and Gordonsville for the Reliability Resource Initiative in May; Gordonsville was withdrawn in November.
  - The SCC approved the Chesterfield Energy Reliability Center on November 25.
  - Dominion filed the 2025 plan update in October.
- **2026:**
  - The SCC declined to reconsider the Chesterfield approval in February, and opponents appealed the air permit.
  - Wise Innovation Hub's 600 MW gas plan was reported in February.
  - DEQ received Expedition's air permit application on April 30.
  - Dominion announced the Cumberland Energy Center in May; Cumberland County approved its conditional use permit in October.
  - Remington Technology Park announced 488 gas fuel cells in place of turbines in June.
  - Wolf Hills was sold in August.
  - Dominion filed its 2026 resource plan update on October 15 (PUR-2026-00163). SELC's summary says it adds about 9 GW of gas, and it lists a Possum Point 6 combined cycle uprate for 2030.

## Watch items to raise with the reviewer

- **Commonwealth Chesapeake:** GEM says mothballed for all seven units, while EIA's September 2026 file says operating. A status change needs two independent publishers.
- **Clinch River and Spruance:** the second timepoints carry the conversion years (2016 and 2019), while EIA gives the original years (1958 and 1992). GEM's convention keeps the conversion year.
- **Capacity gaps against EIA:** Bear Garden (559 against 642.8 MW), Louisa 5 (198.9 against 171) and Remington 2 (170 against 190).
- **Remington Data Center:** Amalia's note says the turbines gave way to 488 permanent gas fuel cells. Fuel cells are out of scope, so the question is what is left that burns gas or diesel at 50 MW.
- **Vantage VA2:** DEQ permitted eight Solar SMT-130 turbines in 2023. Check whether this is GEM's Vantage Ashburn II.
- **Tenaska Virginia:** Natalia Fretz's open comment thread on the parent change after JERA Americas sold its share to Tenaska and Tyr.
- **Data centers with on-site generation to check:** Digital Dulles in Loudoun (23 gas turbines proposed), a Charles City County data center with a pending turbine application, VALCO2 in Goochland (conditional use case CU-2026-00014) and the old Loudoun Energy Center peaker site plan.
- **Missing plants:** Low Moor and Northern Neck (Dominion, 82.8 MW of oil turbines each) and Buchanan Generation (88 MW of gas turbines). Bremo 3 and 4 and Possum Point 3 and 4 burned gas after coal; check the years against the tracking rule (only from 2020 on).

## Still open

The plan and its stage status are in `scopes/us-va/plan.md`.
