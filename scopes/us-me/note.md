# United States — Maine

Scope `us-me`. The scoped export holds 11 unit rows at 6 plants (checked 2026-12-10): 8 operating units and 3 retired units. There is no gas or oil plant in development in the export.

## State context

- **Grid.** All of Maine is in the ISO New England market. Central Maine Power and Versant Power (which includes the former Bangor Hydro and Maine Public Service districts) are wires companies. Maine law bars them from owning generation, so every plant is a merchant or mill-owned plant.
- **Regulators.** The Department of Environmental Protection (DEP) Bureau of Air Quality issues air emission licenses (Title V for major sources, Chapter 115 for minor sources) and the Bureau of Land Resources issues site location permits. The Public Utilities Commission has no siting certificate for generation. The Land Use Planning Commission handles the unorganized townships. Towns handle zoning and planning board approvals.
- **Data center activity.** JGT2 Redevelopment, LLC proposes a data center at the former Androscoggin paper mill in Jay. Its November 2026 air license application lists two 3.25 MW diesel standby generators. The mill has three gas turbines (GEM lists them as the retired Androscoggin energy center, 3 x 55 MW). A state data center advisory council and a Commission inquiry (case 2026-00142) are open, and a data center ban bill was vetoed or changed in 2026, so check its status before citing it.
- **Retirement watch.** Wyman station in Yarmouth (heavy fuel oil, 632 MW unit 4) is on the list of units to check for a retirement or an operating change.

## Where records live

- **Air licenses.** The "What's New" lists at www.maine.gov/tools/whatsnew/index.php (topics DEP Title V and DEP Minor Source) hold every finalized license with a PDF link. Drafts go to the comment page. Large application files sit in www.maine.gov/dep/ftp/projects/. `harvest_permits.py` reads all of them.
- **Commission cases.** The CQM site at mpuc-cms.maine.gov. `harvest_psc.py` walks the case list and reads the filings tables. Documents open only through a browser popup (see the human wall in `coverage.json`).
- **Queue.** ISO New England's public queue workbook, read by `read_isone_queue.py`. On 2026-12-10 it held 16 Maine requests, all solar, wind or battery.
- **Town records.** `harvest_local.py` reads Westbrook, Veazie, Wiscasset and Lewiston (Agenda Center) and Jay, Rumford, Bucksport and Yarmouth (document pages). Orrington, Baileyville, Portland, South Portland and Auburn need a person or the Chrome step.

## Things that trip people up

- A DEP list row is the company and site name, not the GEM name. The list shows renames in the same row ("formerly Verso Bucksport LLC"). Match on the town and the license number prefix (A-1177 is Jay, A-718 is Wyman).
- Licenses appear once per amendment and renewal, so one plant has many rows. The newest effective date is the current license.
- The Commission's search form does not filter. Walk the list and filter locally.
- Biomass and waste-to-energy plants (West Enfield, Jonesboro, Livermore Falls, Stratton) are on the same lists. They are not in the GOGPT export unless they burn gas or oil.
