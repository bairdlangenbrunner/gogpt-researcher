# United States — Indiana

Scope tag `us-in`. The scoped export holds 116 unit rows at 57 plants (checked 2026-12-10): 64 operating, 27 announced, 17 pre-construction, 6 construction, 1 shelved and 1 cancelled. Twenty plants have no county in the export. Most of those are placeholder plants that GEM made from utility resource plans, named for the utility and plan year (AES Indiana 2025, Hoosier Energy 2023, IMPA 2023, NIPSCO 2024, WVPA 2023 and one for the Indiana Michigan Power settlement). They have no site. Match them to the plan, never to an air permit.

## State context

- **Grid.** Most of Indiana is in the MISO market (Duke Energy Indiana, NIPSCO, AES Indiana, CenterPoint Energy Indiana South, Hoosier Energy, Wabash Valley Power Association and the municipal power agency). Indiana Michigan Power, which is part of AEP, and the Fort Wayne area are in PJM.
- **Regulator.** The Indiana Utility Regulatory Commission regulates the investor-owned utilities and issues certificates of public need (the portal calls the petition type Certificate of Need, and the older name is certificate of public convenience and necessity). Resource plans are filed as cases of type Integrated Resource Plan every three years. Other petition types worth reading are Clean Energy Project, EGR (a 2025 settlement type), LLC Project, Rate Base Preapproval, Economic Development and Environmental Compliance. Merchant and data center plants usually need only an air permit and local approval.
- **Air permits.** The Office of Air Quality at the Indiana Department of Environmental Management issues construction and operating permits. A source id has the form 165-00001 (three-digit county code and five-digit source number; the federal form is 18-165-00001). A permit number such as 091-50515-00195 is county code, permit number and source number. The county codes are alphabetical by county, odd numbers only (003 Allen, 091 La Porte, 127 Porter, 141 St. Joseph, 165 Vermillion).
- **Data centers.** Large campuses are in St. Joseph County near New Carlisle (Project Rainier, Amazon), La Porte County in Michigan City (Project Maize, Lavender Fields Holdings, 66 diesel generators in a draft permit), Allen County in Fort Wayne (Hatchworks, a Google campus with a gas plant under construction), Tipton County (Amazon and Microsoft), Hendricks County (RadiusDC) and Boone County (Lebanon, which put a data center moratorium in place in June 2026).
- **Coal to gas.** Duke Energy Indiana, NIPSCO, AES Indiana, CenterPoint Energy Indiana South and Indiana Michigan Power all have coal units with gas conversion or replacement plans (Cayuga, Gibson, Edwardsport, Schahfer, Michigan City, Petersburg, Culley, A. B. Brown, Rockport). Indiana Michigan Power asked the commission in July 2026 for a certificate for a 1,520 MW combined cycle plant at Rockport (cause 46443).

## Where records live

- **Air permit applications, drafts and final permits.** The Virtual File Cabinet (vfc.idem.in.gov, served from ecm.idem.in.gov). `harvest_permits.py` searches it by source id for every GEM plant and lead, reads the permits, and sweeps new power-like sources. The record has no facility names, so the harvester joins it to the permitted sources workbook and the public notices page.
- **Commission cases.** The online services portal at iurc.portal.in.gov. `harvest_psc.py` reads every case since 2021 through the portal's open search service and downloads the filings and orders of the key cases.
- **Resource plans.** The commission's integrated resource plan page lists each utility's newest plan. `irp_plans.json` lists them all.
- **County records.** Each county posts its own. `harvest_local.py` reads Porter, Hamilton, Lawrence, Henry, La Porte and Boone. The rest need a person to ask the clerk.

## Things that trip people up

- The air permit record names no facility. Match on the source id and the county, never on a word in a company name. A word such as "Vermillion" or "Hoosier" matches many unrelated sources.
- The permitted sources workbook lists only current permits. A source with only an application pending is not on it. Find it in the Virtual File Cabinet by county and date.
- Rockport is not Cayuga. Cayuga (165-00001) and Vermillion (165-00022) are both in Vermillion County. Rockport is source 147-00020 in Spencer County. Rock Hill is a separate announced project in Spencer County.
- Hoosier Energy filed a 2026 resource plan on 2026-10-30 (cause 46489). The four Hoosier placeholder plants come from the 2023 plan, so read the newer one too.
- Wabash Valley Power Association is "Association" in the commission's records. Some GEM text says "Alliance".
- Project Maize is Lavender Fields Holdings in Michigan City, Project Rainier is Amazon at New Carlisle, and the Fort Wayne Data Center plant is Hatchworks. Names of the data centers in air permits are often the developer's shell company.
- Indiana Michigan Power's "EGR settlement" plant stands for the 1,650 MW in cause 46301. The 1,520 MW Rockport energy center in cause 46443 is a later, separate request; settle how they relate before staging either.
