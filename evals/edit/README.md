# Edit evals

`../edit_check.py` runs the graded cases on a fictional supply layout message (`inputs/`). `cases.json` holds the judgment cases a person or a fresh agent grades. All drafts are made up.

The promises under test: the edited copy is the writer's draft with the listed changes and nothing else, no change adds, drops, swaps, or bends a fact, any change can be undone by number, every flag quotes its rule, and review mode never hands over the rewritten sentence.

## Blind round 1, 21 Dec 26

One fresh agent with the skill, one without, on the same two made up drafts (a platoon commander's vehicle email with a count that does not add up, and a corporal's paper on field day) and one follow up question ("Who says I can't write won?"). Criteria were written first. A third agent judged with the sides unlabeled and the source publications at hand.

- **Result: the skill won, 80 percent confidence.** It took the edit and the question. Plain Claude narrowly took the feedback to the corporal.
- Plain Claude changed 9 vehicles to 8 in the text (it said so), left no list of changes, and answered that no regulation covers "won". MCO 5216.20B, paragraph 9, does. No invented citation was found on either side.
- The judge's findings against the skill: feedback that read like an inspection sheet, one rule quoted on words it does not cover, a wording change missing from the table, and practical command questions it did not raise.
- The skill run's own defect list: false flags on AND and on labels, easy errors missed (alot, a alternator, effect), Mar to March blocked, and changes that broke when another was undone.
- Each became a "round 1" case, written before its fix.

## Second and third runs, 21 Dec 26

- **Second run.** The skill stopped on the vehicle email, because the Marine card keeps readiness counts and movement dates out of a personal account. Round 1 had edited it as written. The plugin owner decided on 21 Dec 26: edit a labeled copy (`<UNIT 1>`, `<DATE 1>`, `<COUNT 1>`), and the user puts the details back in on a government computer. The Marine card says the same.
- **Blind round 2, the corporal's feedback only,** the new note against plain Claude's round 1 reply: **the skill won, 72 percent confidence.** The judge found every quote and page right, one rule a stretch for the words it was used on, and wanted the note to ask what shows the checklist works. Review mode now asks that.
- **Third run.** The skill edited the vehicle email on a labeled copy with 17 changes, a label key, and 12 rules quoted. This run was read by the builder and not blind judged. Its probes found that a date could be swapped for another date in the draft, and that a cut clause raised no warning. Both are now cases.

The fixes after the third run are covered by the graded cases and have not had a fresh agent run.
