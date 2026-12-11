# United States — Hawaii

Scope tag `us-hi`. The scoped export holds 23 unit rows at 9 plants (checked 2026-12-10): 20 operating, 2 retired (Waiau W3 and W4) and 1 announced (Oʻahu power station, 500 MW, JERA Energy America). Every plant burns oil; nothing in Hawaii burns pipeline gas.

## State context

- **Grids.** Each island is its own grid with no transmission organization and no interconnection queue file. Hawaiian Electric serves Oahu, and its subsidiaries Maui Electric and Hawaii Electric Light serve Maui County and Hawaii Island. The Kauai Island Utility Cooperative (KIUC) serves Kauai. The Public Utilities Commission regulates all of them.
- **Siting and approval.** There is no state power plant siting board. The commission approves a utility's generation project in the docket opened for it (competitive bidding docket 2017-0352 for Stage 3, integrated grid planning docket 2018-0165, the IGP RFP docket 2024-0258, the Waiau Repower application 2025-0211). Counties decide land use (special management area and special use permits). A project on state or county land, near the shoreline or in a conservation district also files an environmental assessment under chapter 343, announced in The Environmental Notice.
- **Air permits.** The Department of Health Clean Air Branch issues covered source (Title V) and noncovered source permits. It posts no permit search. Public notices carry an Administrative Record PDF (draft permit, permit review, notice) for each draft covered source permit, and the older ones are listed through the Wayback Machine. The online ePermit system was down on 2026-12-10.
- **Competitive bidding.** Hawaiian Electric runs RFPs and posts them with a renewable project status board. The August 2026 IGP RFP asks for about 111 MW of firm generation on Oahu and Hawaii Island.
- **Firm generation on Oahu.** The commission approved the Waiau Repower Project on 2026-03-23: six simple-cycle combustion turbines totaling 253 MW that replace six oil steam units, burning at least 51 percent renewable fuel when the first four start or by 2032. JERA Americas filed a notice of intent on 2026-07-17 for a roughly 500 MW LNG plant at Kalaeloa or Kapolei (GEM: Oʻahu power station, announced). On 2026-08-06 the commission declined Hawaiian Electric's request for a separate 500 MW firm generation docket.

## Where records live

- **Air permit notices and records.** `scopes/us-hi/harvest_permits.py` reads the Clean Air Branch public notices page, every Administrative Record the Wayback list shows, The Environmental Notice issues and EPA ECHO.
- **Commission dockets.** The commission's CDMS system (hpuc.my.site.com/cdms). `harvest_psc.py` reads case pages through Chrome. Documents behind the filings list need a person (see `coverage.json`).
- **County and state land use records.** `harvest_local.py` reads Maui County, Hawaii County, Kauai County, Honolulu, the Land Use Commission and KIUC board pages.

## Things that trip people up

- The CDMS case address needs the Salesforce record id: use the link on the commission's own pages. The old DMS (`dms.puc.hawaii.gov`) no longer answers.
- The Waiau Repower Project replaces steam units W3 to W8. GEM already has W3 and W4 retired; the new turbines are not yet a GEM unit.
- Hamakua Energy and Kalaeloa Cogen sell to Hawaiian Electric and Hawaii Electric Light under contracts; their owners are independent producers (Harbert, Kalaeloa Partners).
- Oʻahu power station is JERA's proposal, not Hawaiian Electric's. Do not tie it to the Waiau project.
- Hawaiian names carry the okina (Oʻahu, Kauaʻi). Search both spellings.
- Hawaii has no known data center campus. Cleanview listed none on 2026-11-11. Search the Clean Air Branch records and The Environmental Notice for engine fleets anyway.
