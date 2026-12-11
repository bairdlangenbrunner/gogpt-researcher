# United States, Montana

Scope tag `us-mt`. The scoped export holds 11 unit rows at 8 plants (checked 2026-12-08): 6 operating plants and 2 announced placeholders from NorthWestern Energy's 2026 resource plan. Capacity is small and mostly gas peakers and engines. The live questions are the two plan placeholders, the Laurel (Yellowstone County) plant's size and permit, and data center gas projects such as Quantica's Big Sky Campus near Broadview.

## State context

- **Grid.** No ISO. NorthWestern Energy (balancing area NWMT) serves most of the state and runs its own queue. Montana-Dakota Utilities (MISO) serves Glendive and the east, Basin Electric (SPP) owns Culbertson. Colstrip (coal, Talen and others) is out of scope but its owners appear in the export.
- **Regulators.** The Department of Environmental Quality (DEQ) Air Quality Bureau issues Montana Air Quality Permits (MAQP, `####-##`) and Title V operating permits (`OP####-##`). Projects of 50 MW or more also need a Major Facility Siting Act certificate and a MEPA environmental assessment. The Public Service Commission rules on NorthWestern's plan, acquisitions and large load tariff in the REDDI docket system.
- **Plan placeholders.** "NorthWestern Energy 2026 IRP power station 1" and "2" are plan placeholders (50 MW and 200 MW). Read the revised plan filed 2026-11-30 (docket 2026.04.026) before keeping or replacing them.

## Where records live

- **Air permits.** `deq.mt.gov/air/assistance` lists the permit files; `deq.mt.gov/News/article_source.json` lists public notices and decisions; files sit under `deq.mt.gov/files/Air/AirQuality/Documents/ARMpermits/` named by permit number (`5261-00.pdf`, `TRD5261-00.docx`, `OP5261-00.docx`, `5357-00_FNL_EA.docx`). `harvest_permits.py` reads them.
- **Commission dockets.** REDDI (`reddi.mt.gov`) as a guest. `harvest_psc.py` reads the dockets psc.mt.gov features; the search and attachments are a person's step.
- **Local records.** `harvest_local.py` reads Butte-Silver Bow, Gallatin and Cascade (AgendaCenter), Laurel and Missoula County (CivicClerk), Yellowstone County (BOCCDocs PDFs) and Rosebud County (monthly minutes) and Lewis and Clark County (yearly minutes pages, which open only through the fetch ladder). Billings, Big Horn, Helena, Richland, Golden Valley, Musselshell and Great Falls need a person to ask the clerk.

## Things that trip people up

- DEQ names a permit by number, and its cover letter names the company and site, not the GEM plant. "Laurel Generating Station" is GEM's Yellowstone County Generating Station (MAQP 5261). "Basin Creek Equity Partners Generation Facility" is GEM's Basin Creek Plant (MAQP 3211).
- Field gas engine fleets (NYDIG DFM, Crusoe) are data center or bitcoin compute sites; sum the nameplate per company site and apply the data center step.
- NorthWestern's plan calls Yellowstone County Generating Station 175 MW; GEM has 207 MW. Read the permit and the plan before changing it.
- Python requests cannot reach deq.mt.gov (connection error); curl can. Use the fetch ladder.
- Montana Dakota's Glendive units are in MISO, not NWMT.
