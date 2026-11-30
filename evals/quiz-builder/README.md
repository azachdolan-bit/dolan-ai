# quiz-builder evals

Run `python3 evals/quiz_builder_check.py`. It needs openpyxl, python-docx, and PyYAML. It builds a stand in for Kahoot's import template, because Kahoot's own file is not redistributed.

**Inputs.**
- `inputs/tire-care.txt` is a fictional handout on home bicycle tire care. The example spec in `references/example-spec.json` is built from it and traced against it.
- `inputs/test-deck-composting.txt` is a twelve question deck on home composting, written with the defects a blind red team found in an earlier test of this tool: an answer order that steps through the tiles (Q5 to Q8 run 1, 2, 3, 4), a stem whose key word only the correct option repeats (Q3), and an answer already shown on screen in an earlier question's options (Q8 after Q5). The harness parses it and requires each defect to be caught.

**What the earlier test changed.** Placement samples an order that passes every pattern check (no repeats, no stepping run, no A B A B swing, no repeating cycle). The checker warns on a stem word only the correct option repeats and on an answer that already appeared on screen. A question longer than 200 characters with its options gets at least 30 seconds. Rules 8 and 8a cover cues from grammar, the lone intangible option, stems that answer themselves, distractors outside the source's frame, false premises, and revised sayings.

Author judgment still carries what a checker cannot: whether a distractor is close. The judgment cases in `cases.json` and the blind reviewers carry it.
