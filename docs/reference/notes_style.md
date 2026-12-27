# How to write notes people can read (GOGPT additions)

**The rules are in the shared guide, `../gem-review-app/docs/notes_style.md`** (the sibling checkout, `$GEM_REVIEW_APP` if set). Read it first: the layout with a short first paragraph and labeled sections, naming sources with their full URLs, saying where to find each value, plain words, and the before and after examples. Change a general rule there, not here (Baird 2026-12-23). This page holds only what is special to the power plant tracker.

It applies to `researcher_notes` and `action` in staged records, the evidence markdown, calibration memos, country notes, QC memos, and the text a subagent puts in its shard.

## Words to leave out or spell out here

- Never in a note: lane, shard, tier, staged, stage, ref, orphan, blue/green, qa record, url_verifier, colmap, merge-never-replace.
- Spell out on first use: COD (commercial operation date), EPC (engineering, procurement and construction), PPA (power purchase agreement), IRP (integrated resource plan), CT (combustion turbine).

## Where to find a value: the worked example

From the Seminole Oklahoma units 4 and 5 cards (Baird 2026-11-06): "Open the study at https://... and go to page 5, in the Executive Summary. The paragraph that starts 'The proposed configuration consists of' says one GE gas-fired unit at 249 MW. Table ES-2 on page 6 repeats it. The queue row reads 238 MW because the study caps what can be sent to the grid. The 249 MW is the equipment size, which is what we record."

## Queue lists that only come as a download

Find the web page for the one entry if the site has one. PJM has a page per queue request at `https://www.pjm.com/m/ProjectTransition/SISReportDetails?queueNumber=<queue number>`. Otherwise cite a queue tracker page such as `https://www.interconnection.fyi/project/pjm-<queue number>`, which is a lead site, so the values stay yellow. Never cite a saved file name like `pjm_cycle_queue_2026-10-21.xlsx`. `state_gate.py` flags a local path in any note (Baird 2026-10-27).

## Questions

A question record has four parts. The question is one sentence that ends with a question mark, stays under about 120 characters, and is specific to the record. The finding is one to three sentences on what the sources say. The recommendation is one or two sentences the reviewer can act on: leave as is, change X to Y, merge with Z, ask the PM, or cancel. Never write "the reviewer should decide". The note holds everything else, including what could not be reached and why. (Baird, 2026-10-27.) Name the filer of comments or testimony (the Environmental Law and Policy Center, the Iowa Environmental Council and Sierra Club), never "intervenors" or "the intervenor comments" on their own. When the database already carries a note from the reviewer on the unit, the question answers that note first: say whether the sources agree with it and why. (Baird, 2026-10-29.)

question: Is the 430 MW combined cycle unit from the 2024 study still planned?

finding: The study, dated February 13, 2025, adds a 430 MW combined cycle unit in 2029. No later filing names it. Alliant's quarterly report for June 30, 2026 lists only simple-cycle projects, Morgan Valley at 720 MW and Riverhawk at about 1,200 MW. Morgan Valley's April 2026 application says the site could later be converted to combined cycle, and nothing more.

recommendation: Leave the unit as announced. Check again when Alliant files a combined cycle plan.

note: everything else, including what could not be reached and why.

## Numbers added to the Notes box go one to a line

When a staged Notes entry adds identifiers, such as a Texas regulated entity number, a permit number or an ERCOT request number, each goes on its own line: "RN100209451" on one line and "permit 175017" on the next, never "RN100209451 permit 175017" (Baird 2026-12-23). `build_review_package.note_id_lines` does this when a batch is assembled, and `repair_staged.py` rule 6 does it for older batches, leaving alone any entry already accepted. A new plant from a MISO queue request gets "MISO queue number J4110", with a sentence above it saying the plant was added from a queue request when nothing else backs it (Baird 2026-12-24, `miso_queue.py`, Discovery SOP §3.1).

## Where the machine words still live

Field names in `fields`, `refs`, `tier`, `independent` and the rest of the staged JSON stay exactly as the contract defines them. The scripts need them. This rule is about the free text a person reads, not the keys a script reads.
