# United States — Missouri

Scope tag `us-mo`. The scoped export holds 95 unit rows at 42 plants (checked 2026-12-10): 58 operating, 11 announced, 10 construction, 9 pre-construction and 7 retired. Most of the new capacity is in Ameren Missouri and Evergy projects, one Associated Electric plant and two data center campuses.

## State context

- **Grid.** Missouri is split between two markets. Ameren Missouri sits in MISO. Evergy Missouri Metro and West, Liberty (formerly Empire District), Associated Electric Cooperative, City Utilities of Springfield, Independence Power and Light and the Kansas City Board of Public Utilities sit in SPP. A project's queue is therefore MISO for Ameren and SPP for everyone else.
- **Regulator.** The Missouri Public Service Commission regulates Ameren, Evergy and Liberty and files everything in EFIS, its electronic filing system. A new plant needs a certificate of convenience and necessity (case numbers start EA-). Resource plans are EO- cases. Cooperatives and city utilities file no plans there.
- **Air permits.** The Department of Natural Resources Air Pollution Control Program issues every air permit. A site ID such as 189-0010 starts with the county number (189 is St. Louis County). Its issued and pending lists are the complete record. Public notices list only drafts that went to comment.
- **Kansas side.** The Kansas City Board of Public Utilities, Evergy Kansas Central and the Kansas agencies are in the Kansas scope (`us-ks`). Buchanan Bluffs unit 1 is owned by Evergy Kansas Central and unit 2 by Evergy Metro and Missouri West, so both scopes touch it.
- **Data centers.** Kansas City area campuses (Google Project Mica in the Northland, Google Kansas City East, Meta, Airworld in Platte County), the Amazon and Project Spade sites at New Florence, and the Warrenton site all show up in air permits before the power plans are public.

## Where records live

- **Commission cases.** EFIS. It sits behind a bot check that `fetch.py` clears through real Chrome. `harvest_psc.py` runs the case search and reads every filing it keeps.
- **Air permits.** `harvest_permits.py` reads the issued and pending lists, the PDF behind each row, the public notices and an EPA ECHO cross-check.
- **Local records.** `harvest_local.py` reads Legistar (Kansas City, Lee's Summit, Jackson County), CivicClerk (Springfield), Agenda Center (St. Charles, Jefferson, St. Joseph, Cass and Cole counties) and the index pages of other counties.
- **Resource plans.** `scopes/us-mo/irp_plans.json`. Ameren's 2026 plan is public on ameren.com. Evergy and Liberty plans are public attachments in EFIS.

## Things that trip people up

- The Castle Bluff and Meramec plants share one air permit site (189-0010). Match on the site ID and the plant name together.
- Evergy's plants are listed in the permit lists as "Evergy Inc." and sometimes "Evergy Metro", "KCP&L" or "Westar". The Northeast, Hawthorn and Greenwood plants are Evergy Metro.
- White Cloud Generating, Mullin Creek (Evergy West) and Nodaway (AECI) are all in Nodaway County near Barnard. They are three different projects.
- A "Notice of Intended Case Filing" in EFIS comes before the real case. Ameren's fuel cell certificate request was announced that way on 2026-10-14.
- EFIS shows Confidential and Highly Confidential attachments. Only the Public ones open.
- The Legistar web API answers 403 to a wrong client name, which looks like a block. A browser User-Agent and the right client name (`kansascity`, `lsmo`, `jacksonco`) work.
- mjmeuc.com does not resolve. The Missouri Public Utility Alliance pages carry the same municipal projects.
