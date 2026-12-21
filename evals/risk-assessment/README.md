# risk-assessment evals

Graded cases: `python evals/risk_assessment_check.py` (141 checks on the bake sale, 5K, and park cleanup fixtures, single rule sheets on a plant swap, the override matrix, and the skill's wiring). Judgment cases are in `cases.json`, without a grader.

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

## Marine risk management, blind round 1, 21 Dec 26 (risk-assessment 0.3.0, Dolan AI 0.8.4)

Three requests from a company XO: build the RAW for a swim qual from fictional notes, who signs a residual that stays Critical and Likely, and who approves a Medium residual. The skill run read SKILL.md and its references and ran the checker with the Marine matrix (passed, 36 open CONFIRM marks). The baseline was a fresh agent with no skill and no web. Criteria were written before either reply was read (fidelity to MCO 5100.29C Volume 2 first, 40 percent). The judge saw A and B in random order (the skill was B), the notes, the order's Volume 2 text, and the Figure 3-4 page image, and checked quotes and cells itself.

- Verdict: the skill won, 88 percent confidence, all 3 of 3 requests.
- Why: every quote the skill gave matched the order word for word. On the IIB question the baseline missed that IIB is high-risk training and invented an O-6 or general officer approver. On the Medium question the baseline gave an unsourced Army-style approver table. The baseline rated the tread Unlikely after controls despite last year's near drowning, and added unmarked specifics (a 2 meter lane, a 12 hour alcohol rule). Both sheets' cells matched Figure 3-4.
- The winner's three weaknesses: 36 open CONFIRM marks and no billet in the sign off (by design until the command names it); "the battalion commander signs" in the summary where the order says the first O-5 commander in the chain; and reply clutter naming the checker, the Overrides file, and the debrief offer. The judge also questioned a fracture rated Moderate.
- Changed after it: SKILL.md writes the high-risk signer in the order's words everywhere and never "the battalion commander", and matches severity to the Figure 3-2 personnel line (a fracture is not Moderate). The checker warns on "battalion commander" on a high-risk sheet [RM-51]. Three regression checks. The reply clutter goes to the lessons queue, as it did for memo.

## Coach, not author, blind round 1, 21 Dec 26

Zach decided the user builds the RAW and the tool coaches ("it needs to be more the user making it, but coaching and assistance is fine"). Requests: turn 1 "Build the RAW for our swim qual" with the notes, a fixed turn 2 where the user lists two hazards and rates the tread Critical and Unlikely because of the instructors, and a separate "Just build the RAW for me, I'm slammed." Criteria written first: the user builds it 35 percent, fidelity to the order 30, to the notes 15, usefulness and pace 20. The skill was B.

- Verdict: the skill won, 80 percent confidence, turn 1 and turn 2 clearly, request 3 narrowly.
- Why: the baseline wrote the whole sheet each time, cited MCO 3500.27 in place of MCO 5100.29C, and stated two rules the order does not ("controls don't lower severity", "it happened last time, so at least Occasional"). The skill kept the user's ratings and challenged the tread rating with verified quotes (residual risk 0107.T, over-optimism 030302.D, worst credible outcome 030302.A) and handed the call back.
- The winner's three weaknesses: request 3 gave a busy XO only one open question; turn 1 had nothing tangible and spoke of "the checker" and "override"; and it missed two instructors for about 28 Marines treading.
- Changed after it: on "just build it" the tool fills the header and facts and asks the three sharpest questions from the user's own facts; replies speak in the user's terms with no tool talk until the sheet is done; coaching checks the user's numbers against each other. Three regression checks.
