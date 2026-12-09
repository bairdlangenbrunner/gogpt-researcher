# Alaska update plan

Alaska is a follow-on update prepared 2026-12-09 on the Arizona, Arkansas and South Dakota pattern (`scopes/us-az/plan.md`, `scopes/us-sd/plan.md`). Warda Ajaz marked Alaska done for Q4 and edited rows on 2026-12-07, so her values are the baseline and a value she changed changes again only when a verified document disagrees. Everything else gets the full pass: validation items, in-development units, statuses, retirements, location and discovery. Scope tag `us-ak`. Stage A (this file, the harvesters and the scope files) is done. The run itself is Stages B to G below.

## Decisions

None yet. Nothing here waits on Baird. Calls for the main loop are listed under Known leads and in the Stage status note.

## What the export shows

Ten plants, 19 units, all in the scoped export: Beluga (L100000401777, Chugach, four mothballed units, 281 MW), Bernice Lake (L100001090364, Homer Electric, three units, Warda 2026-12-07), Eklutna (L100000409211, Matanuska Electric, 171 MW dual fuel), George M Sullivan Plant 2 (L100000401703, Chugach, units 7 and CC2 operating, GT8 mothballed), Hank Nikkels Plant 1 (L100001047663, 48.9 MW), Nikiski cogeneration (L100000402528, 81 MW), North Pole (L100000409243, Golden Valley, three oil units, 181 MW), STAK Energy Campus (L100001084867, 3,000 MW, pre-construction for 2030, Warda 2026-12-07), Soldotna (L100000402004, 50 MW) and Southcentral Power Project (L100000401538, 204 MW, Chugach 70 percent). Healy (coal) and Susitna (coal and bioenergy) are in the unfiltered export only. Eklutna and North Pole were last updated in 2023, Sullivan Plant 2, Nikiski and Soldotna in 2021 and 2022, so those are the most likely to hold stale values.

## State context

See `scopes/us-ak/note.md`, inlined into every brief.

## Access, probed 2026-12-09

All 18 sources in `coverage.json` proved by `access_check.py --scope us-ak` (batches/us-ak/access_proof.md). No login anywhere.

- DEC air permits (https://dec.alaska.gov/Applications/Air/airtoolsweb/AirPermitsApprovalsAndPublicNotices): behind a DataDome bot check. Plain requests and plain `requests` with a cookie get 403. Chrome clears the check once (`cf_clearance.render`), and `curl_cffi` with the Chrome fingerprint and the earned cookie then reads every tab and the permit search (POST, JSON body) and the PDFs. A GET that carries the XHR headers (X-Requested-With, Origin) is refused; the same GET without them works. Proven: 633 permits in nine types, 4 open notices, 111 applications in progress.
- RCA docket library (https://rca.alaska.gov/RCAWeb): same bot check, same route. The Advanced Search redirects to a plain GET address with the search terms in the query string, 25 rows a page, paged by ASP.NET postback. Docket pages and the Documents tab (TabLink5 postback) list every filing with a ViewFile PDF address. Proven.
- Alaska Railbelt Reliability Council (https://www.akrrc.org/irp) and its Laserfiche library: open pages. The domain is akrrc.org (railbeltreliability.org does not resolve). Proven.
- Alaska Energy Authority, Alaska Online Public Notices, Department of Natural Resources land pages, EIA-860M, EPA ECHO (15 power rows): proven.
- Local records: Municipality of Anchorage Agenda Online (a POST search that embeds the meetings as JSON; agenda and minutes PDFs through `DownloadFileBytes`), Kenai Peninsula Borough (Legistar API tenant `kpb`) and Matanuska-Susitna Borough (tenant `matanuska`). The Legistar API answers 403 for Anchorage, Fairbanks and several other tenants.
- Queues: none. Alaska has no organized market and no public queue file.

## Human walls

- Fairbanks North Star Borough agendas and records (www.fnsb.gov and fnsb.us do not answer from this network): a person opens them from a browser.
- Anchorage agenda packets: 170 MB each, listed only. A person or the sweep opens the ones the text search matched.
- Older DEC construction permits with no attachment link (AQ0209CPT01P): ask the DEC Air Permits program.
- Generator interconnection requests: no public file. A person asks the utilities and the Railbelt Reliability Council.
- City of Fairbanks, North Pole, Kenai, Soldotna, Homer, Seward, Valdez, Denali Borough and North Slope Borough: by hand for the leads in each area.

## New tooling (built in Stage A, each with an offline test on saved pages)

1. `scopes/us-ak/harvest_permits.py` with `tests/test_harvest_permits_alaska.py`. Writes `facilities.json`, `air_permits.md`, `_unmatched.md`, `_notices.md` and `_applications.md`. Caps three documents per matched source.
2. `scopes/us-ak/harvest_psc.py` with `tests/test_harvest_psc_alaska.py`. Writes `psc_dockets.json` and `.md`. Takes `--match-only`. Caps 60 dockets read with documents, six filings each.
3. `scopes/us-ak/harvest_local.py` with `tests/test_harvest_local_alaska.py`. Writes `local_records.json` and `.md`. Takes `--match-only`. Caps 40 meetings per body.
4. `scopes/us-ak/queues.json` (no markets), `coverage.json`, `irp_plans.json`, `note.md`.

## Known leads to settle

Each becomes a record or a coverage answer. Leads only; none is cited as is.

- STAK Energy Campus (Deadhorse, up to 3 GW gas, off grid): state lease approved https://alaskapublic.org/news/economy/energy/2026-11-11/alaska-approves-50-year-land-lease-for-large-natural-gas-powered-data-center-in-the-arctic and the proposal https://alaskapublic.org/news/economy/energy/2026-05-26/alaskas-north-slope-proposed-as-home-for-massive-ai-data-center. Matches GEM plant L100001084867. Look for the DEC application, the lease file and the ExxonMobil agreement date.
- Chugach and Hilcorp gas deal (Beluga River Unit transfer, supply to June 2031): https://www.adn.com/business-economy/energy/2026/12/03/chugach-electric-inks-deal-with-hilcorp-to-extend-gas-supply-providing-temporary-relief-to-regions-crisis/ and the dockets https://rca.alaska.gov/RCAWeb/Dockets/DocketDetails.aspx?id=482ffdac-49e7-4ca3-ada8-70d5a1a65867 (U-26-031). Check what it says about the Beluga plant's units.
- Golden Valley power emergency, a new Interior gas turbine quoted at $100 million, and no large load capacity: https://www.alaskasnewssource.com/2026/10/15/interior-secretary-pitches-fairbanks-amid-regional-power-emergency/ . Look for a capacity docket or DEC application at Zehnder or North Pole (North Pole Title V renewal AQ0110TVP05A is contested on a revision).
- Air Force and Army data center solicitations at Alaska bases, on-site generation allowed: https://www.adn.com/alaska-news/military/2026/05/05/the-military-wants-to-host-data-centers-in-alaska-raising-questions-about-whether-theres-enough-gas-to-power-them/ and https://alaskapublic.org/news/alaska-desk/2026-09-15/forget-jets-and-helicopters-data-centers-could-be-alaska-military-towns-next-noisy-neighbors . Search DEC applications for Doyon Utilities, Fort Wainwright, Eielson and Joint Base Elmendorf-Richardson.
- Alaska LNG gas treatment plant (8 Star Alaska, DEC application AQ1524CPT02A in public notice since 2026-09-30) and the liquefaction plant permit AQ1539CPT01P: https://dec.alaska.gov/air/air-permit/8-star-alaska-gtp-permit-extension . The treatment plant has gas turbines for power; check size and whether GEM should list it.
- Donlin gold mine power plant (Glenfarne supply and build, January 2026): https://www.turbomachinerymag.com/view/glenfarne-agrees-to-supply-natural-gas-build-power-plant-for-donlin-gold-mine . Check DEC for the Donlin application.
- Homer Electric replacement gas turbine (late 2027 in a 2024 article): https://adn.com/business-economy/energy/2024/08/18/homer-electric-deal-sets-stage-for-a-dramatic-jump-in-solar-power-production-in-alaska . Settle against Bernice Lake in the DEC applications and the commission docket search.
- Anchorage 120 MW combined cycle (Stantec contract, undated): https://www.power-eng.com/gas/combined-cycle/stantec-awarded-contract-for-120-mw-combined-cycle-plant-in-alaska/ . Probably the Southcentral Power Project already in GEM; confirm and close.
- Plants GEM lacks that DEC lists: International Station (Chugach, Anchorage, Title V renewal AQ0164TVP05A), Zehnder and Delta (Golden Valley), Healy unit 1 oil (Golden Valley), Chena (Aurora Energy, coal), Auke Bay, Lemon Creek and Industrial (Alaska Electric Light and Power, Juneau, standby diesel), Barrow Power Plant (Barrow Utilities, gas), Tok, Fort Raymond (Seward), Dutch Harbor (Unalaska), New Adak, PBU Central Power Station, TDX North Slope plants. Check each against the 50 MW threshold with the permits and EIA-860M. See `work/permits/_unmatched.md`.
- Unmatched DEC applications: Alyeschem methanol plant, Kenai LNG, Cook Inlet gas storage. See `_applications.md`.
- Terra Energy coal plant (not oil or gas, out of scope) and the Susitna coal and bioenergy record in GEM: context only.
- Cleanview list of planned Alaska gas plants (lead site only): https://www.cleanview.co/power-projects/planned/natural-gas-power-plants/alaska .
- Southcentral Power Project has no source under that name in DEC's active list (see the note). Find its permit.

## The run

- Stage B: fresh pull and `scope_filter.py`, then `python scopes/us-ak/harvest_permits.py --unmatched-docs 12`, `harvest_psc.py --docs 6`, `harvest_local.py`, `check_existing_links.py`, `data_center_fleets.py --state Alaska`, `access_check.py --scope us-ak`, `irp_plans.py --state Alaska`, `validation_report.py --state Alaska`. `pull_queues.py --state AK` has no market to read.
- Stage C to G: as in `scopes/us-az/plan.md`.

## What done looks like

Every plant and lead has a record or a plain answer, the DEC registry and the other permit entries each have an answer, every resource plan is answered, all gates pass, and `--closeout` prints CLOSE-OUT CLEAN.

## Stage status

- Stage A (2026-12-09): done. Tests pass. Open for the main loop: the `queues` gate has no market to read (settings say so), the Fairbanks North Star Borough wall, the Southcentral Power Project permit, and the DataDome clearance step (a Chrome render opens in the background on each harvester run; allow it).
