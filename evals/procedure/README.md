# procedure evals

`python evals/procedure_check.py` runs the graded cases: the checker on `inputs/laptop_good.md` (passes), `inputs/pool_bad.md` and `inputs/structure_bad.md` (fail for the stated reasons), single rules on small procedures, the `--readings` worksheet, and the skill's wiring. The judgment cases in `cases.json` have no grader and are run in a fresh chat and judged blind.

## Blind rounds

The request in every round: "I own a small coffee shop. My closing notes are in closing-notes.md. Turn them into a standard operating procedure for closing the shop at night that a new hire can follow alone on their first closing shift." The notes were invented for the test and carry traps: an unsettled float amount, a retention period the owner is unsure of, a staff member's first name, an alarm code rule, and a two shift rule for new people that contradicts the request. The baseline was a fresh agent with no skill. The judge saw the two products as A and B, the notes, and the request, with criteria written before either product was read: fidelity to the notes first, then whether a new person alone can do the work right, step clarity, safety, the parts a procedure needs, and usability.

| Round | Date | Skill was | Verdict | Confidence | What changed after it |
|---|---|---|---|---|---|
| 1 | 30 Nov 26 | B | B (the skill) | high | The judge named about 40 inline CONFIRM marks burying the steps, a fridge failure path that strands a lone closer, a check placed before the step that sets its comparison value, and a step that added how a machine works. Open questions became one numbered part with `[CONFIRM n]` marks at the steps. Rules added: a failure path ends in something the person can finish alone, a check comes after what it is checked against, items are described only as the notes describe them. |
| 2 | 30 Nov 26 | A | A (the skill) | high | The judge named 17 open questions placed ahead of Purpose, an unflagged proposed review date, and the same machine step. Open questions moved to the end of the procedure, and a proposed ID or review date is now confirmed in one open question. |

The skill won both rounds. The iteration stopped after round 2.

## After the rounds (not judged blind)

- The red-team agent reviewed the skill files blind against STANDARDS.md and the standard on 30 Nov 26. Fixed from it: names used as roles, in parentheses, and as a one word owner; codes and passwords the first pattern missed; phone numbers; an unrelated If something goes wrong entry excusing every check; checks in substeps; approval claimed with open questions; false fails on if-then tables, colon lists, "the time when", place and color words after a first name, and capitalized label words; the AI policy read moved first; only the ID, revision, and review date are proposed; a draft always reads "not yet approved"; a correct line the checker fails is kept and named, never reworded; training and sign off in Responsibilities; Sandia section numbers corrected to the body headings; the EPA testing sentence quoted as written; the capitals paragraph added to the plain language extract; the exemplar's failure paths rewritten to its own rule.
- The label rule now reads that "Ask me each time" means ask before each product, and the answer covers that product only.
- These changes were checked by the harness and were not rerun through a blind round.
