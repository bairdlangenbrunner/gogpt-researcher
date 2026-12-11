# United States, New Hampshire

Scope tag `us-nh`. The scoped export holds 3 unit rows at 3 plants (checked 2026-12-10), all operating: Essential Power Newington station (606 MW combined cycle, Newington), Granite Ridge power station (790 MW combined cycle, Londonderry) and Newington power station (414 MW oil and gas steam unit, Newington, Granite Shore Power). No unit is in development, so the run is mostly a search for projects GEM lacks and for ownership and retirement changes. The baseline file has no edits by Amalia Llano this cycle.

## State context

- **Grid.** All of New Hampshire is in ISO New England. The grid operator keeps one public interconnection queue for the six states, a file on its website with no sign-in. On 2026-12-10 that file listed no New Hampshire request. Older requests are in the IRTT report.
- **Siting.** The Site Evaluation Committee (SEC) licenses energy facilities of 30 MW and more and transmission lines. Since December 2025 its active dockets (prefix SEC, for example SEC 26-005) are in the Public Utilities Commission (PUC) Virtual File Room. Older dockets are on nhsec.nh.gov project pages and in a Box archive.
- **Air permits.** The Department of Environmental Services (NHDES) Air Resources Division issues temporary and state permits (rule Env-A 621) and Title V permits (Env-A 622). It posts a public notice for each draft permit and keeps the application and draft in OneStop, which is searched by facility name or by the interest ID printed in the notice. A small engine fleet needs a permit only above the rule's thresholds, so check the permit guidance for each fleet.
- **Rates and plans.** The PUC regulates the utilities. Electric utilities no longer file electric resource plans. Gas utilities file least cost plans (DG dockets). The Department of Energy writes the 10 Year State Energy Strategy, last revised December 2025.
- **Local records.** Londonderry, Newington, Merrimack, Bow and Hampton use CivicPlus Agenda Center. Portsmouth, Seabrook, Berlin, Manchester and Rochester do not.

## Recent events 2024 to 2026

- Nautilus Generation and Vistra filed SEC 26-005 on 2026-02-09 to take over Essential Power Newington. The docket is still open. Check the owner field and the transfer date.
- Granite Shore Power and a data center developer were reported in talks with Bow, near Merrimack Station, in September 2026. The governor opposed it and Bow considered a moratorium in December 2026. No gas generation has been filed. Merrimack Station is coal and Schiller is retired, so neither is a GOGPT plant now.
- NHDES posted a draft permit notice for Merrimack Station on 2026-10-01 and for NextEra Seabrook (one emergency engine) on 2026-10-02. A Title V draft for Burgess Biopower in Berlin (75 MW biomass) was posted 2026-11-05. Those are not gas or oil plants.
- A Nottingham data center plan was dropped after local opposition. A bill that would have required data centers to buy non-gas power did not advance.

## Where records live

- **Air permit notices.** `harvest_permits.py` reads the NHDES news feed and each power-like notice page, the NHEnviro explorer and EPA ECHO. The OneStop air search is a human wall.
- **Commission and siting dockets.** `harvest_psc.py` reads the PUC docket books and docket pages.
- **Town records.** `harvest_local.py` reads five Agenda Center sites.

## Things that trip people up

- NHDES names a facility by its operator, so match on the town and the facility name. GSP Newington LLC is Granite Shore Power's Newington Station. Newington Energy is Essential Power Newington.
- NHEnviro holds wetlands and Alteration of Terrain files for the power plant sites, not air files, so an empty result there says nothing about an air permit.
- The older PUC address puc.nh.gov/Regulatory/Docketbk answers 404. Use the Virtual File Room. Its document links answer 403 to plain requests and open through `scripts/fetch.py`.
- Batteries are never staged.
