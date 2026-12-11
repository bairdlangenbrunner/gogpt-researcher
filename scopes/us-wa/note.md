# United States - Washington

Scope tag `us-wa`. The scoped export holds 20 unit rows at 15 plants (checked 2026-12-10): 19 operating and 1 announced. The announced row is the Centralia Unit 2 gas conversion (700 MW). Nothing else is in development in the database yet, so every new project is an add.

## State context

- **Grid.** Washington has no regional market. The Bonneville Power Administration (BPA) runs most transmission and its own interconnection queue. Puget Sound Energy, Avista, PacifiCorp (Pacific Power), Grant PUD, Chelan PUD, Tacoma Power and Seattle City Light each run another. A public utility district is a county-wide public power utility, and Grant, Douglas and Chelan serve the Columbia River data center towns.
- **Siting.** The Energy Facility Site Evaluation Council (EFSEC) sites thermal power plants of 350 MW or more and takes smaller projects that opt in. Everything else goes through the city or county (zoning, conditional use permit, State Environmental Policy Act determination, building permit) and then an air permit.
- **Air permits.** The Department of Ecology permits eastern Washington, every Quincy and Wenatchee area data center, and TransAlta Centralia. Local clean air agencies permit the rest: Puget Sound (King, Kitsap, Pierce, Snohomish), Northwest (Whatcom, Skagit, Island), Southwest (Clark, Cowlitz, Lewis, Skamania, Wahkiakum), Olympic Region, Spokane, Benton and Yakima. A construction permit is called a notice of construction, and an approval order or "AQ" number such as 22AQ-E035 is Ecology's permit number.
- **Commission.** The Utilities and Transportation Commission (UTC) regulates only the investor-owned utilities: Puget Sound Energy, Avista and PacifiCorp. Dockets for electric cases start with UE. Public utility districts and city utilities adopt resource plans by board vote and send a cover sheet to the Department of Commerce.
- **Data centers.** The Quincy and Wenatchee campuses (Microsoft, Sabey, CyrusOne, Vantage, H5, NTT, Oath, and in Wenatchee and East Wenatchee Actapio, Blackrock, Charter, T-Mobile and VMware) run diesel generator fleets under Ecology permits. Moses Lake, Pasco, Tukwila, Seattle, Cle Elum and Olympia have more. In 2026 VoltaGrid proposed a gas prime power plant for the Vantage Quincy campus and withdrew the Ecology application after public comment. Check what replaced it.
- **Coal to gas.** TransAlta Centralia Unit 2 is planned to become a 700 MW gas unit. Puget Sound Energy advisory papers for its 2027 plan name a 700 MW peaker in the conversion agreement.
- **Change from Amalia Llano.** Her September 2026 edits are in `batches/us-wa/baseline_rows.json` (Centralia Unit 2, Chehalis CC1, Fredonia 1 to 4, Northeast 1). A value she set changes only when a verified document disagrees.

## Where records live

- **Air permits.** The Ecology Facility/Site register (a search form, paged results, one report page per facility), the Ecology data center page, the Southwest agency's permit search (a form that posts a plant id) and the notice pages of the other agencies. `harvest_permits.py` reads all of them.
- **Commission and Council.** The UTC docket list and each docket's filing list, and the EFSEC facility and document pages. `harvest_psc.py` reads both.
- **City and county records.** Quincy and Pasco use CivicWeb folders. Grant, Yakima, Klickitat, Chelan, Benton, Centralia, Richland and Wenatchee post agenda pages. `harvest_local.py` reads them. Moses Lake, East Wenatchee, Franklin and Douglas counties and several others need a person.
- **Queues.** `harvest_bpa_queue.py` reads BPA's public workbook. Puget, Avista and PacifiCorp post their queues on OASIS pages that only open in a browser.

## Things that trip people up

- Chehalis generating facility now shows Portland General Electric as owner. It files its resource plan in Oregon.
- "Frederickson" is two plants in the export, a 2001 combined cycle of Puget Sound Energy and Tacoma Power and a smaller Atlantic Power plant. Match on the permit and the owner, not the name.
- The Ecology Facility/Site paging only works with the extra fields described in `harvest_permits.py`. A plain page 2 address returns page 1 again.
- Southwest agency plant ids are not the same as facility ids in the Ecology register. The two are matched by hand in `PLANTS` in `harvest_permits.py`.
- A utility district's data center load shows in BPA's queue as a line and load request, not a generator.
- `quincywa.gov` does not exist. The city site is `quincywashington.us`, and its records are on `quincy.civicweb.net`.
