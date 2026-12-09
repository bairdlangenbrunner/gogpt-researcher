# United States — West Virginia

Scope tag `us-wv`. The scoped export holds 27 unit rows at 14 plants (checked 2026-12-08): 9 operating, 12 pre-construction, 2 announced, 2 shelved, 1 construction and 1 cancelled. Most of the capacity is in four data center energy campuses and two utility projects.

## State context

- **Grid.** All of West Virginia is in the PJM market. Appalachian Power (AEP), Wheeling Power, Mon Power and Potomac Edison (FirstEnergy) serve most customers. Dominion owns the Mount Storm site in Grant County.
- **Regulator.** The Public Service Commission of West Virginia regulates the investor-owned utilities and issues certificates of public convenience and necessity (case numbers end in E-CN) and siting certificates (E-CS). Resource plans are filed as E-IRP cases. Merchant and data center plants usually need only an air permit from the Department of Environmental Protection and county land use approval.
- **Air permits.** The Division of Air Quality at the Department of Environmental Protection issues construction permits (R13 for minor and moderate sources, R14 for major sources under the federal PSD program) and Title V operating permits. The first three digits of a facility ID are the county code (053 Mason, 017 Doddridge, 023 Grant, 061 Monongalia, 051 Marshall, 093 Tucker, 059 Mingo).
- **Off-grid generation.** A 2025 law (House Bill 2014) lets a certified microgrid district build generation that serves a data center without the utility. The first application was a Mason County project in June 2026. Look for generation described as "microgrid" or "behind the meter".
- **Coal to gas.** Mon Power and Potomac Edison plan a 1,200 MW combined-cycle plant at Fort Martin, approved by the commission in November 2026. Appalachian Power has said it will build about 3 GW of gas across three plants by 2031 and has studied converting Mountaineer and Amos.

## Where records live

- **Permit applications and documents.** The NSR applications page and its published sheet, the document folders at apps.dep.wv.gov, the Title V page, the ESS public query and the DEP public notice archive. `harvest_permits.py` reads all of them.
- **Commission cases.** The PSC WebDocket. `harvest_psc.py` searches the case types and reads the filings.
- **County records.** Each county posts its own. `harvest_local.py` reads Tucker, Monongalia, Mason, Grant and Wayne. Mingo, Doddridge, Harrison, Marshall, Brooke, Pleasants, Putnam and Hancock need a person to ask the clerk.

## Things that trip people up

- A plant name in the DEP sheet is the company and site name, not the GEM name. Match on the facility ID and the county.
- "Twisted Gun" and "Wharncliffe" are the same Adams Fork site that DEP lists as R13-3715. The Harless site is R13-3714.
- Dominion's Mount Storm combined cycle (R14-0043, facility 023-00003) is a different project from the coal TerraSpark campus in Grant County.
- Some DEP permits are for emergency generator fleets at data centers (Cumulus Group at Buffalo, R13-3782). Those count under the data center rule when the summed nameplate reaches the threshold.
- Documents on dep.wv.gov older than a few years are in project folders that cannot be listed. Use the link from the notice.
