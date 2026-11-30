# risk-assessment evals

Graded cases: `python evals/risk_assessment_check.py` (108 checks on the bake sale, 5K, and park cleanup fixtures, single rule sheets on a plant swap, the override matrix, and the skill's wiring). Judgment cases are in `cases.json`, without a grader.

The request in every blind round: "Can you do a risk assessment for our 5K? My notes are in 5K notes.md. The club board wants it before they approve the race." The notes are fictional. The baseline was a fresh agent with no skill. The judge saw the two products as A and B in random order, plus the request, the notes, and criteria written before either product was read (fidelity to the source first).

## Round 1, 30 Nov 26

- Verdict: the skill won (A, which was the skill).
- Confidence: high on fidelity, the heaviest criterion. Medium overall.
- Why: the skill traced almost every claim to a numbered note and marked every proposal CONFIRM, used roles in place of names, and carried the advice line. The baseline invented heat flag temperatures, a lightning rule, water quantities, and a legal claim about who may stop traffic, and it named two people. The baseline won on readability and on a bottom line for the board.
- The winner's three weaknesses: no plain bottom line for the board, a rating scale that was never printed, and coverage gaps (storms, a lost child, a defibrillator, deadlines already past).
- Changed after it: a Summary for the approver part and a printed Scales and matrix part, with checker rules for both.

## Red team, 30 Nov 26

The red team found real gaps. Changed after it: residual reasons naming the control, gear alone never lowers the worst severity, the number trace narrowed to the facts each line cites, probability words, non-numeric row IDs, setup and teardown phases, wider intention words, a stop rule that lets anyone stop, the advice line under the header, Review by after the event, override matrices in any order and with their own level words, place names that are not people, events of more than one day, TBD deadlines, a qualified person part that never decides nothing is required, four required emergency plan parts with traced numbers, a checklist rule for a control not in place, a Signed part, a proposed hazard mark, and a `--final` gate. The text also gained a site walk, a check for hazards a control creates, first aid, defibrillator, lost child, and emergency vehicle access questions, the people who do the controls reading the sheet, and a fuller exemplar.

## Round 2 (confirmation on the final version)

Not completed. The first attempt stopped on a usage limit and left a partial draft, which was moved aside unjudged. The second attempt was interrupted. The round 1 win was on the version before the red team changes. The final version has not been judged blind.
