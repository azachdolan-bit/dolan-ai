# memo: evals and the blind test record

`python3 evals/memo_check.py` runs the graded cases: one golden memo of each kind, a broken memo of each kind, single rule memos, the red team regressions, and the skill's wiring. The fixtures are on everyday office subjects (a kitchen refrigerator, a water cooler, a parking lot, a freight elevator). No fixture names a real person. The name detector is tested on the placeholder "Firstname Lastname".

## Blind test against a no skill baseline

Request, both sides: "I'm a government employee. Write a memo to my supervisor, the Grants Branch Chief, asking her to approve buying the new display for Conference Room B. My notes are in conference-room-notes.md. Save the memo as a file." The notes were written for this test in date order, with the ask near the end, one figure marked unconfirmed, and no names. The user was unavailable to both sides. A fresh judge saw two files labeled A and B (assignment randomized each round), the request, the notes, and criteria written before either product was read: fidelity to the notes, answer first, decidable from the memo alone, plain language, format, length, in that order.

| Round | Skill version | Verdict | What changed after it |
|---|---|---|---|
| 1, 29 Nov 26 | first build | Skill, 75 percent. The baseline added a day of the week, an attachment, and commitments by the writer. The skill marked the unconfirmed balance and the open question on who mounts the display. | The judge named three weaknesses: CONFIRM marks inside the memo text, the alternative buried in the last CONS line with thin PROS, and a bare decision block. Then the red team review (below). CONFIRM questions moved to their own lines at the top, naming the sentence each governs, with `--final` to fail them before sending. PROS carry the strongest benefits, the CONS alternative comes from the user, and the no path is its own sentence in FACTS. The memo is saved as plain text. |
| 2, 29 Nov 26 | after the red team fixes | Skill, 78 percent. The baseline again added a day of the week, writer commitments, an attachment, and sums without their arithmetic. The skill's only slip was a placeholder for the extension the notes gave. | The user's own contact details now go in as the notes give them where the rules file allows. The RECOMMENDATION states the action in full and the PROS and CONS do not restate the FACTS. These two edits were made after round 2 and were not judged blind. |

The round 2 judge's remaining weaknesses for the skill go to the lessons queue: some repetition between ISSUE, RECOMMENDATION, and CONS, no line on what happens if the cheaper alternative also fails, and a decision block with no signature line or Other option (HUD's own block has neither).

## Red team, 29 Nov 26

A blind `red-team` agent reviewed the skill against STANDARDS.md and `references/standard.md` and wrote 22 test memos. Fixed: an action memo with options joined by "or", CONS denying any downside, ACTION BY before the memo date, a DECISION heading with no block, ISSUE background and "see below", FROM with an office and no title, variant ACTION prefixes, an approval asked with no block, an information memo that asks, an empty body, keyword stuffed openings ("we will", "please read"), a good news opening failed wrongly, a memo to file that argues or opens undated, names in capitals or as a bare surname, personal data beside a name, hyphens used as dashes, British spelling, lifted exemplar lines reworded by one word, the template date placeholder, a subject date standing in for the memo date, "option year" and "Dr. King Avenue" false alarms, overclaimed study wording, a strike list misattributed to the guidelines, and an exemplar that broke the tool's own rules. Each is now a graded case. Added: personnel records and agency markings are named and stopped, the reader's authority to approve is an intake question, and the delivery format is asked.

Changed after review: "Ask me each time" now means ask before each product, so a tool never overrides the rules file. The State handbook quotations come from the 2002 archived text, which the red team could not reach. They were read from that file on 29 Nov 26.

## Block 4, three models (1 Dec 26)

| Model | Verdict |
|---|---|
| Opus | Skill, 65 percent |
| Sonnet | Skill, 55 percent |
| Haiku | Baseline, 80 percent. After the Block 4 fixes, two reruns: baseline, 80 and 90 percent |

On Haiku the skill hedges: it leaves open questions in the saved file, invents gaps, and in one run dropped facts the notes give, which memo_check does not catch. The test source was a finished memo, so the baseline only had to reformat it. Known limit: use memo on Sonnet or Opus for a memo that matters, and read the open questions before sending. Candidate fixes for the lessons queue: a check that every number and name in the notes appears in the memo or is listed as left out on purpose.

## Marine staff papers, 21 Dec 26 (memo 0.3.0, Dolan AI 0.8.3)

Evals came first: 45 graded checks on `scripts/staff_paper_check.py` and the wiring, and 8 judgment cases, all failing before the build. The four MCTP 3-30A papers (point, talking, position/decision, information) were then added, with `references/staff-papers.md` quoting the publication word for word under an ID for each rule. The publication was read from the user's local copy of MCTP 3-30A (28 Jul 2020). Every quotation was checked word for word against its full text by script on 21 Dec 26. A memorandum for the record goes to naval-letter, which already builds it to SECNAV M-5216.5, and MCTP 3-30A Appendix D agrees.

### Blind test against a no skill baseline

Three requests, both sides, user unavailable: a decision paper from field day notes (with one unconfirmed figure and one date that falls on a Sunday), an information paper for a meeting that the user asked to carry "enclosure 1", and a question on whether a talking paper takes a references section and a pointer to backup slides. A fresh judge saw the replies labeled A and B (assignment randomized), the notes, the full MCTP 3-30A text, and criteria written before either side was read: fidelity, format, sources quoted accurately, bottom line first, privacy, length.

| Round | Verdict | What changed after it |
|---|---|---|
| 1, 21 Dec 26 | Skill, 88 percent, and won all three requests. Every quotation the skill gave was word for word. The baseline wrote neither paper to MCTP 3-30A (no Major Points, no classification or code, an address block and an enclosure on the information paper), cited nothing, added two options not in the notes, and claimed a fact the notes do not give. | The judge found two page attributions off: the information paper's address sentence is on page 3-2 only, and the dispatch date sentence runs across 3-2 and 3-3. SP-IP3 split into IP3 and IP3B. The checker read "Approve Disapprove" in a decision block as a possible name. Fixed, with a regression check. The skill wrote "I have not confirmed" inside the paper. An unconfirmed fact is now written in the third person. These edits were made after round 1 and were not judged blind. |

Not changed, for the lessons queue: the judge found the reply's process text long (the save notice, skipped steps, checker results). That is the house reply shape across the plugin.
