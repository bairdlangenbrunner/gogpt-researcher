# United States, Rhode Island

Scope tag `us-ri`. The scoped export holds 8 unit rows at 7 plants (checked 2026-12-10). Seven are operating and one is retired (Pawtucket Power Associates power station). No unit is in development. Amalia Llano's edits this cycle are in `batches/us-ri/baseline_rows.json` (Rhode Island State energy center CC1, last updated 2026-09-17).

## State context

- **Grid.** All of Rhode Island is in ISO New England. Rhode Island Energy (owned by PPL since May 2022, legal name The Narragansett Electric Company) owns the wires and the gas network. It owns no power plants. Generation is merchant.
- **Plants.** Rhode Island State Energy Center (Johnston, 596 MW, Constellation), Ocean State Power I and II (Harrisville in Burrillville, 254 MW each), Manchester Street (Providence, three units of about 171 to 173 MW), Tiverton Power (273 MW) and the retired Pawtucket plant (69 MW, Maxim Power).
- **Siting.** The Energy Facility Siting Board (EFSB) licenses every major energy facility (a generating plant of 40 MW or more, transmission of 69 kV or more). Its dockets are SB-YYYY-NN. The Public Utilities Commission (PUC) staffs it and has its own dockets (YY-NN-XX).
- **Air permits.** The Department of Environmental Management (DEM) Office of Air Resources issues operating permits (Title V and State, RI-NN-YY numbers), major source approvals (RI-PSD-N) and minor source approvals (numbers like 2331, and GPEG-NNN for emergency generators).
- **Clear River Energy Center.** Invenergy's 900 MW gas plant in Burrillville (EFSB SB-2015-06, ISO-NE queue position 489 and 705, both withdrawn in November 2019). The EFSB denied the license in 2019. It is not in GEM's scoped export.
- **Recent activity.** Ocean State Power added 73.2 MW at its combined cycle units (ISO-NE queue position 758, in service 2026-05-27; DEM draft operating permit renewal with comments to 2026-09-28). The Rhode Island State Energy Center operating permit was up for renewal in June 2025. Smithfield has a proposed data center under a town ban (2026); three 2026 bills (H7331, H7270, S2776) define a data center at 20 or 50 MW.

## Where records live

- **DEM operating permits and major source approvals.** `dem.ri.gov` pages read by `harvest_permits.py`: the Operating Permits table, the Major Source Permit Listing PDF and minor source approvals by year (2002 to 2016 only). The site is behind Cloudflare and needs the fetch ladder.
- **After 2016.** Minor source approvals are not posted. ePlover (`eplover.dem.ri.gov`) lists project numbers and status. A person asks DEM for a file review for the document.
- **Notices.** The "Public Notices" block on the Office of Air Resources page lists only current drafts. Older notices are found by web search.
- **Commission and Siting Board.** `ripuc.ri.gov`. `harvest_psc.py` reads the docket menu and the EFSB list and the filed PDFs.
- **ISO New England queue.** `isone_queue.py --state RI` reads the IRTT public report (the cluster file has no Rhode Island row).
- **Town records.** `harvest_local.py` reads Burrillville and Woonsocket Agenda Center and the Providence City Council Legistar API. Johnston, Tiverton, Smithfield, Quonset and the other towns need a person or Chrome.

## Things that trip people up

- DEM lists Ocean State Power as one facility with one operating permit (RI-15-12) but GEM has two plants (Ocean State power station and Ocean State power station II). Both match the same records.
- DEM calls Manchester Street "Dominion Energy Manchester Street, Inc." (permit RI-22-13, renewed 2013). The current owner in GEM is Manchester Street LLC.
- Tiverton Power appears in the Major Source Listing (RI-PSD-5) but not by that name in the Operating Permits table.
- Pawtucket Power is retired in GEM and still has operating permit RI-18-12 listed.
- The ISO-NE queue lists a 208 MW battery at Quonset (EFSB SB-2026-02) and many other batteries. Batteries are never staged.
- Landfill gas engines at Johnston (RI LFG Genco, RI-PSD-7 and RI-PSD-8, queue positions 106, 233 and 262) belong to the bioenergy tracker, not GOGPT.
- Algonquin's Burrillville compressor station uses mechanical-drive gas turbines. Not in scope.
