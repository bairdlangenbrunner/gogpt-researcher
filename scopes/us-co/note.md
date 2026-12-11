# United States — Colorado

Scope tag `us-co`. The scoped export holds 58 unit rows at 31 plants (checked 2026-12-10): 42 operating, 5 pre-construction, 3 construction, 2 shelved-inferred, 2 mothballed, 2 retired, 1 cancelled and 1 announced. Nine units are in development. Amalia Llano edited 18 units in October 2026; those values are the baseline (`batches/us-co/baseline_rows.json`) and change only when a verified document disagrees. The unfiltered export also holds the coal plants (Comanche, Craig, Hayden, Nucla, Cameo, Ray Nixon, Eagle Valley biomass) and the Pawnee gas conversion unit, so coal-to-gas and shared-plant questions can be answered from it.

## State context

- **Grid.** Colorado has no market of its own. Xcel Energy's Public Service Company of Colorado, Black Hills Colorado Electric, Colorado Springs Utilities, Platte River Power Authority and Tri-State Generation and Transmission run their own systems, and each keeps its own interconnection queue. Tri-State, Basin Electric and Western Area Power Administration Rocky Mountain are moving into the Southwest Power Pool RTO West expansion.
- **Regulator.** The Colorado Public Utilities Commission regulates Xcel and Black Hills and takes certificate of public convenience and necessity cases (docket numbers like 25A-0321E; the A is an application, the E is electric). Resource plans and Clean Energy Plans are also commission dockets. The 2024 Just Transition Solicitation (24A-0442E) picks the resources that replace Xcel's retiring coal units. Municipal utilities and Platte River file no plan with the commission.
- **Air permits.** The Air Pollution Control Division at the Department of Public Health and Environment issues construction and operating permits. A facility ID is the county's federal code, a dash, then four characters (031 Denver, 123 Weld, 001 Adams, 005 Arapahoe, 041 El Paso, 101 Pueblo). Permit numbers start with the two-digit year, then a type such as OP (operating), WE (Weld), AR (Arapahoe) or DE (Denver).
- **Data centers.** Front Range campuses with on-site generation or large backup engine fleets are leads to verify. Weld, Adams and Arapahoe counties and Aurora, Brighton and Commerce City are where they show up first. QTS Aurora Denver 1 is already in GEM as a diesel plant.
- **Coal retirements.** Xcel's Comanche, Craig and Hayden units and Tri-State's Craig and Nucla units retire on dates set in the commission dockets (22A-0515E, 22A-0408E, 22I-0086E). Read those dockets for the date before changing any coal-to-gas status.

## Where records live

- **Air permits.** The permit record system is CDPHERM Public Access (a Hyland OnBase site at oitco.hylandcloud.com/CDPHERMPublicAccess, query 298). `harvest_permits.py` lists it by month window and saves the permit, technical review and application PDFs. The public notice page lists notices as Google Drive folders. `harvest_permits.py` reads both.
- **Commission cases.** The E-Filings system at dora.state.co.us/pls/efi. `harvest_psc.py` lists every electric proceeding by month, reads each generation docket and saves its application, testimony and bid reports.
- **County and city records.** `harvest_local.py` reads Adams, Arapahoe, Douglas, Pueblo and Mesa counties, Denver and Colorado Springs (Legistar), Longmont (PrimeGov), Brighton and Pueblo (Agenda Center) and the Weld, Larimer, El Paso, Morgan, Jefferson, Boulder and Routt county pages. Weld and Larimer answer Access Denied to scripts, so a person saves those packets from a browser.

## Things that trip people up

- A facility name in the permit system is the owner and site name, not the GEM name. Xcel names the permit "PUBLIC SERVICE CO - FORT SAINT VRAIN PLT" with Saint spelled out, and "DENVER STEAM PLT" is the Zuni site. Match on the facility ID and the county.
- GEM's "Xcel IRP 2024 power stations" row is a placeholder for the resources the Just Transition Solicitation will pick (1,375 MW from 2031). Settle it with the solicitation's selected bids and replace it with named projects.
- Fort St. Vrain 7 and 8 in GEM are two units of 182 MW. The commission certificate case (25A-0321E) names 400 MW for the project. Read the filing before changing a capacity.
- The Colorado Springs Utilities and Platte River queues are on OASIS pages that do not answer a script. A person exports them, or the Berkeley Lab file covers requests through 2025.
- Black Hills docket 25A-0255E is a 50 MW battery. Batteries are never staged.
- The commission's date list of proceedings misses some dockets (the 2021 Xcel resource plan, 21A-0141E, never appeared). `harvest_psc.py --scan` asks for numbers one at a time.
