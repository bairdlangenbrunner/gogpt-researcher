# United States — Ohio

Scope tag `us-oh`. The scoped export holds 138 unit rows at 49 plants (checked 2026-12-10): 75 operating, 36 pre-construction, 17 construction, 6 announced, 2 cancelled, 1 shelved and 1 retired. About 59 units are in development. Most of the new capacity is behind-the-meter gas plants for data centers in central Ohio (Licking, Pickaway, Fairfield and Franklin counties), plus merchant combined-cycle projects (CPV Oregon, CPV Walker, Chestnut Run, Bluegrass) and a 9,200 MW Portsmouth Powered Land project in Pike County.

## State context

- **Grid.** All of Ohio is in the PJM market. The wires companies are AEP Ohio (Ohio Power), AES Ohio (Dayton Power and Light), Duke Energy Ohio and FirstEnergy's Ohio Edison, Toledo Edison and Cleveland Electric Illuminating. They sold their generation, so no Ohio utility files a resource plan. The cooperatives buy from Buckeye Power and municipal systems from American Municipal Power.
- **Siting.** The Ohio Power Siting Board certifies any generating plant of 50 MW or more (case numbers end in EL-BGN, amendments EL-BGA) and takes a letter of notification for smaller projects of 5 MW or more (EL-BLN). Its cases are on the same docketing system as the Public Utilities Commission of Ohio. Behind-the-meter plants that serve a data center go through the Board like any other plant of that size, so many data center plants appear there before an air permit.
- **Air permits.** Ohio EPA's Division of Air Pollution Control and its district offices and local air agencies (Cleveland, Toledo, Dayton, Akron, Canton, Portage County and Hamilton County) issue permits to install. Facility IDs are ten digits and the third and fourth digits are the county (0145 is Licking). Permit numbers start with P followed by seven digits.
- **Large load tariff.** AEP Ohio's data center tariff (approved by the commission in 2025) limits new central Ohio load, which is why data centers build their own generation.
- **Data center sites.** New Albany and Jersey Township in Licking County hold seven gas plant projects for Meta, EdgeConneX, Amazon and others. Amazon campuses are filed as CMH02, CMH18, CMH47 and similar names in the air permit system.

## Where records live

- **Siting and commission cases.** The Docketing Information System at dis.puc.state.oh.us, which sits behind a bot check. `harvest_psc.py` reads every siting case and the large load cases through a real Chrome that earns a clearance cookie. The Board's own case pages at opsb.ohio.gov are a second copy.
- **Air permits.** The Ohio EPA eDocument Search (a Hyland portal at h14221.hylandcloudgov.com). `harvest_permits.py` lists every air permit document since 2024 and reads the drafts, proposed and issued permits of the plants, leads and power-like facilities. The old public notice search needs an OHID sign-in; eDocument carries the same drafts.
- **Queues.** PJM, read by `scripts/pull_queues.py --state OH`.
- **Local records.** `harvest_local.py` reads New Albany, Jerome Township, Pickaway, Fayette and Fairfield counties and the Village of Piketon. Licking County commissioners, Jersey Township, Union, Pike, Wood and Carroll counties, Hilliard, Oregon, Columbus and Franklin County post nothing a script can list and need a person to ask the clerk.

## Things that trip people up

- A Power Siting Board case title names the developer, not the project: 26-0361-EL-BGN is "PowerConneX, Inc." and is New Albany 3; Neo Power is "Will-Power OH LLC"; Portsmouth Powered Land is "Portsmouth Gas DevCo". Match on the site address and the county, not the title alone.
- Case numbers appear unpadded in some places (26-196 is 26-0196). The harvester pads them to four digits.
- Letters of notification (EL-BLN) for the same developer can describe the gas line or the substation rather than the plant. Read the application.
- Many Ohio EPA facility names are the data center campus name (CMH47 CAMPUS), not the owner. A campus with several diesel or gas engines can reach the 50 MW backup fleet threshold with no Power Siting Board case.
- A draft permit is not an issued permit. The category on the eDocument row says which it is.
- The Power Siting Board's bulletin dates and the case date differ by weeks; cite the filing, not the bulletin.
