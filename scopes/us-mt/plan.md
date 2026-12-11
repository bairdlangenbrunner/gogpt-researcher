# Montana update plan

Montana is a full-state update for Amalia Llano's review page, Wave 4 of `notes/amalia_states_run_plan_2026-12-09.md` (the seven small states run as seven scopes with one sweep). Scope tag `us-mt`. Every plant in the scoped export gets read and cited or answered, and so does every lead, permit, commission filing, county record and news story. This file records what Stage A built and found (2026-12-10); the run itself follows `docs/workflows.md` and the Update SOP.

## What the export shows (2026-12-08 pull)

The scoped export holds 11 unit rows at 8 plants: Basin Creek Plant (3 engines, 54.9 MW, Milepost Power Holdings 94 percent), Culbertson generation station (108 MW, Basin Electric), Dave Gates generating station (units 1 to 3, 68 MW each, NorthWestern), Glendive GT power station (units 1 and 2, 40.7 and 43 MW, Montana-Dakota Utilities), Yellowstone County Generating Station (207 MW, NorthWestern, Laurel), Yellowstone Energy LP power station (68 MW, petroleum coke and unknown gas, Billings), and two NorthWestern Energy 2026 IRP placeholder plants (50 MW and 200 MW, announced). The unfiltered export also holds the Colstrip coal units and the Rosebud waste coal plant, which are out of scope but share owners.

Baseline: `batches/us-mt/baseline_rows.json`. Amalia Llano edited three units this cycle: the two IRP placeholders (updated 2026-09-22 and 2026-09-28, both announced) and the Yellowstone County Generating Station (2026-09-18, operating). Her values change only when a verified document disagrees, and the card says so.

## State context

- **Grid.** Montana has no ISO. NorthWestern Energy (balancing area NWMT) serves most of the state and runs its own interconnection queue. Eastern Montana is in the Southwest Power Pool (Basin Electric) and the Midcontinent ISO (Montana-Dakota Utilities). Bonneville, PacifiCorp, Avista and WAPA run their own queues for the rest.
- **Regulators.** The Department of Environmental Quality (DEQ) Air Quality Bureau issues Montana Air Quality Permits (MAQP, a four digit number, a dash and a two digit version) and Title V operating permits (OP). A project over 50 MW also needs a Major Facility Siting Act certificate and an environmental assessment under the Montana Environmental Policy Act (MEPA). The Public Service Commission (PSC) reviews NorthWestern's resource plans and acquisitions in the REDDI docket system.
- **Law that matters.** The 2025 legislature's data center and large load rules, and DEQ's data center regulation guide (a data center and its power plant each need their own air permit).

## Leads found while probing (Stage A, 2026-12-10)

- **Quantica Big Sky Campus, Broadview (Yellowstone County).** A data center on about 5,100 acres south of Broadview. DEQ opened a public comment on its water well on 2026-09-29 (closed 2026-11-06). A Billings Gazette story (reposted by Northern Plains Resource Council) says Quantica is seeking an air permit for gas plants, "massive gas power plants north of Billings", with the data center online late 2029. No MAQP is on DEQ's permit page yet. Settle the generation size and permit status.
- **Yellowstone County Generating Station (Laurel Generating Station), MAQP 5261-00.** GEM has it operating, 207 MW. DEQ's final second supplemental environmental assessment came out 2026-10-26 after court challenges (greenhouse gas and lighting). NorthWestern's plan calls it 175 MW. Settle the nameplate, the start date and any court-ordered permit change. The final operating permit OP5261-00 lists eighteen natural gas engines and two emergency diesels and was effective 2026-05-15.
- **Basin Creek Equity Partners Generation Facility, OP3211-05 (Silver Bow County).** Operating permit decision issued 2026-11-16, appeal period ends 2026-12-17. GEM's Basin Creek Plant (54.9 MW, 3 units) is this plant; the permit says 15 and 6 engines in different sections, so read the technical review for the unit count.
- **NYDIG DFM field gas engine data centers, MAQP 5357-00 and 5357-01 (Davidsen Atlas, Richland County), and 5316-02 and 5361-00 (Meldahl).** Eight 2,500 horsepower field gas engines for about 14.9 MW at Davidsen Atlas. Below 50 MW, but the Meldahl and other NYDIG sites may sum higher. Crusoe Energy sites (MAQP 5313, 5316, 5321, 5323 and others) are the same kind of field gas fleet. Sum each company's fleet.
- **MAQP 2035-06 and 2967-05 (the Billings refinery area).** Par Montana's Billings refinery notice (comment ends 2026-12-17) and Yellowstone Energy's petroleum coke plant. Check they match GEM's Yellowstone Energy LP power station.
- **NorthWestern's 2026 plan (docket 2026.04.026).** The commission found the April 2026 plan deficient. A revised version was filed 2026-11-30. The two placeholder plants (50 MW and 200 MW, announced) come from this plan, so read the revised plan's preferred portfolio and every alternative for gas peaking units and replace or keep the placeholders.
- **Data center load dockets (2026.04.023 large load tariff, 2025.10.078 and 2022.09.087 resource adequacy).** The 2022.09.087 docket holds NorthWestern's public "letters of intent with data centers" lists (filings of 2025-12-30 and 2026-07-31). Read them for the Butte, Billings and Missoula sites.
- **Butte, Billings, Missoula and the Columbia River style data center fleets.** No Butte data center permit was found on DEQ's list yet. Open the Butte-Silver Bow agendas (the harvest searches "data center", "Atlas Power" and "backup generator") and the DEQ permit list for a MAQP naming a data center.

## Access (probed 2026-12-10, every attempt in `scopes/us-mt/access_attempts.jsonl`)

- **DEQ.** deq.mt.gov answers curl. Python's requests fails against the host, so `harvest_permits.py` falls back to the curl ladder. The permit page lists 502 permit files. The news feed (`/News/article_source.json`, the page's own data call) lists every notice with tags. The folder cannot be listed; draft files are found only from a notice link.
- **PSC.** REDDI is a Pega application. A full Chrome load of the guest entry plus the encoded deep links on psc.mt.gov opens a docket and lists its filings (`harvest_psc.py` read four of nine featured dockets). The search and the filings' attachments need clicks.
- **Queues.** The Berkeley Lab file covers NorthWestern, BPA, PacifiCorp, Avista, WAPA, MISO and SPP (511 Montana entries; `pull_queues.py --state MT` works). NorthWestern's own OASIS queue is a script shell.
- **Counties.** Butte-Silver Bow, Gallatin and Cascade use CivicPlus AgendaCenter; Laurel and Missoula County use CivicClerk; Yellowstone County posts BOCCDocs PDFs; Rosebud posts monthly minutes PDFs; Lewis and Clark County answers 403 to plain curl but opens through the fetch ladder (yearly minutes pages).

## Human walls

1. NorthWestern OASIS queue (NWMT): a person exports the Generator Interconnection Queue from a browser, or asks NorthWestern Transmission.
2. REDDI docket search and filing attachments: a person (or a supervised Chrome session) searches Dockets and Filings for NorthWestern, Quantica, large load and generating, and saves the filings the research names.
3. DEQ MFSA applications: no list page; a person asks DEQ Energy for the applications since 2023.
4. County records not posted for a script: Billings, Big Horn, Helena, Richland, Golden Valley, Musselshell and Great Falls, and the Lewis and Clark agendas (calendar entries; its minutes are read). `batches/us-mt/harvest/local_records.md` lists each with the clerk to ask.

## Stage status

Stage A built 2026-12-10: `note.md`, `coverage.json` (22 sources, 21 proven by `access_check.py`, 1 behind a person), `queues.json`, `irp_plans.json` (4 planning utilities, 22 non-planners), `harvest_permits.py`, `harvest_psc.py`, `harvest_local.py` with offline tests and fixtures. The full harvest, the sweep and staging have not been run.

## The run (Stage B onward)

1. Fresh pull and scope filter, then `worklist.py`, validation report, no-tracker list, assigned comments, ID match, IRP tab, captive LNG, location candidates and existing links, as in `docs/workflows.md` section 7.
2. `python scopes/us-mt/harvest_permits.py --batch batches/us-mt` (about 25 to 40 minutes: 337 permit pages and one document each for names, then up to three documents for matched and power-like permits), then `data_center_fleets.py --state Montana`.
3. `python scripts/pull_queues.py --state MT`, `python scopes/us-mt/harvest_psc.py` (about 5 minutes, needs the shared Chrome), `python scopes/us-mt/harvest_local.py` (about 20 to 30 minutes; the Butte, Laurel and Missoula bodies are the long ones), then `irp_plans.py --state Montana`.
4. Briefs, sweep, scope-wide search by source family, gate and packet follow the Update SOP. The eight plants are one sweep group with the other small states.
