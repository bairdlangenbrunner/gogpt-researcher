# Virginia: what only a person can do

Batch of 2026-12-01, follow-on of 2026-12-02. Packet `gogpt_batch_20261202_1034_ET_us-va_update` (replaces `gogpt_batch_20261201_1129_ET_us-va_update`). Review page: Amalia's page, Virginia section.

## Most important

1. Look at the data center adds first. The batch adds 109 plants, most of them backup diesel engine fleets at data centers, taken from Virginia Department of Environmental Quality air permits. Amalia has been adding Virginia data centers by hand since November 24. The duplicate check ran against the database as it stood on December 1, but anything she added after that could now be in twice. Check her newest rows before accepting the data center cards.
2. Digital Dulles is staged as announced, not pre-construction. The Loudoun County special exception and plan records (SPEX-2025-0145, PCOR-2025-0083) could not be read by any script, so the add rests on a Piedmont Environmental Council article of June 22, 2026. If you can open the Loudoun land use portal in a browser and the special exception was filed, the status can move to pre-construction.
3. Remington Data Center: the question card asks to replace 503.1 MW with 534 MW, the sum of the 178 main generators in the air permit. Confirm the permit page before accepting.

## Added on 2026-12-02

- Three data center totals were corrected from a hand count of the permits: Gainesville Crossing now covers the whole campus (Buildings 1, 2, 4 and 5, 229 sets, 567.05 MW, permit file 74241), NTT Gigabit Plaza is 306.2 MW at nameplate, and Equinix Culpeper CU1 to CU4 is 26 sets and 59.5 MW. The QTS Richmond V question now recommends 627.5 MW, adding eight house generators.
- Two new plants from Greensville County records: Otterdam Technology Group (special use permit SP-3-2025, approved December 1, 2025) and MAMaC Tech Campus One (SP-4-2025, approved January 5, 2026), each a data center campus with an on-site natural gas plant and no megawatts given. They sit side by side on Otterdam Road and may be one developer; merge them if the county or the developer says so. Ask the Greensville County planning office for the power and gas studies the papers say were still under way.
- Takanock Strasburg: ask the Department of Environmental Quality for the draft permit of application 81958-1, which should give the diesel generator count.
- Amazon Warrenton (Blackwell Road) is a watch item: about 24 generators with no rating, and its approvals are under a court stay.

## Searches only a person can run

- State Corporation Commission company lookup (cis.scc.virginia.gov). It needs a reCAPTCHA. Search Buchanan Generation, LLC and Doswell, LLC and note the registered agent and any name change.
- Prince William County land use portal (egcss.pwcgov.org/SelfService). Every search answers a server error and the county's eService site blocks automated browsers. Search Digital Gateway, CloudHQ and data center in a browser.
- EPA Clean Air Markets data. The demo key is rate limited. A free key from https://www.epa.gov/power-sector/cam-api-portal would let the next run pull every year. Store it outside the repo.

## Clerks to email for meeting records

These bodies post no 2024 or later agendas or minutes online, or their archive could not be read. Ask each clerk for records that name a gas plant, a generator fleet or a data center power supply.

- Prince William County Planning Office, www.pwcva.gov.
- Pittsylvania County Administration, 434-432-7700. The archive is a Laserfiche site that asks for a sign-in.
- Spotsylvania County Board of Supervisors office, www.spotsylvania.va.us.
- Buchanan County Board of Supervisors. No county website answered. Try the Buchanan County Circuit Court clerk's office.
- Danville City Clerk, www.danvilleva.gov. The page offers only a request form.
- Surry County Administration, www.surrycountyva.gov. Ask for records on the Dominion Gravel Neck and Surry sites.
- Orange County Administration, www.orangecountyva.gov.
- Loudoun County Clerk to the Board of Supervisors, www.loudoun.gov. The older archive asks for a sign-in.

## Typing into the web form

- Other IDs: three confident Oil and Gas Watch facility codes for Dominion IRP power station 7, Cumberland Energy Center and Remington Data Center. The list is in `work/ids_us-virginia.md` under "IDs to add in the web UI".
- IRP checkboxes and the Notes line per utility: the `irp_box` and `irp_notes_draft` sheets of the actions workbook.

## Close calls to look at

- Five data center air permit applications are watch items, not adds: Amazon IAD-175 Stafford, Amazon IAD-310 to 312, Amazon IAD-319, Skyward Holdings and Twin Creeks. Their public pages name no generators or capacity. If the permit files show an engine count, each becomes an add.
- Three resource plan options from Dominion and two from Appalachian Power are watch items because no site or developer is named.
- 18 values on new plants rest only on Cleanview or interconnection.fyi. They show as needing a second source. Microsoft Boydton (three campuses), Stack Danville and Excursion are the plants affected.
- The county records harvest with the repaired readers for Strasburg, Warrenton, Greensville, Chesapeake and Hanover was still running when the packet was built. Anything it finds goes into a follow-on batch.
- Six data center adds have engine totals the repaired permit reader does not reproduce: CyrusOne Kincora, Gainesville Crossing, Amazon IAD-55, Digital Realty Digital L, Equinix McLean and QTS Richmond V. Equinix McLean may fall under 50 MW. The list with both figures is in `scopes/us-va/plan.md` under Engine totals to recheck.
