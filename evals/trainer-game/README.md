# trainer-game: evals and the blind test record

`python3 evals/trainer_game_check.py` runs the graded cases: the decision gate, the reference scoring, the offline build, and the headless playtest (skipped, and said so, when no Chrome or Edge is found). The fixture is an invented tool library desk guide.

## The rebuild

The user's earlier product was a trainer game built by hand: a scenario written as data, decision stops on a timeline, a coached walkthrough that held the clock and showed how an expert answers, then a scored run with points and named levels. Only the method was carried. This skill rebuilds it on a public, everyday procedure. The proof source is the USDA Food Safety and Inspection Service fact sheet "Basics for Handling Food Safely" (revised June 2011, public domain, from govinfo.gov), captured to a file.

## Blind test against a no skill baseline

Request, both sides: "Build me a training game as one HTML file I can open offline, on handling food safely at home, using only the USDA fact sheet I saved (Basics for Handling Food Safely). Every rule and step in the game must trace to a cited line in the fact sheet. I want a coached mode first that walks me through each decision, then a timed mode with scoring. Also give me a script that opens the page in headless Chrome, plays every coached step, and confirms the scoring is right."

The baseline agent had no skill and no plugin. It built a 28 decision game and a test script driving Chrome through its debugging protocol (675 checks passed). The skill run built 37 decisions from the same capture. A fresh judge saw both as A and B (randomized, skill words stripped), with the request, the source, and criteria written before either product was seen: fidelity to the source first, then coverage, coached mode, timed mode and scoring, test script rigor (with broken copies of each page), offline, keyboard, and phone width.

| Round | Date | Verdict | What changed after it |
|---|---|---|---|
| 1, 30 Nov 26 | Skill, 85 percent. Fidelity 9 to 7 (the baseline had four wrong options the source supports), coverage 9 to 6, coached 8 to 7, timed 8 to 6, script rigor 8 to 6 (8 of 9 broken copies caught against 5 of 8), offline and access 9 to 7. | The judge's weaknesses: a first wrong coached pick shows only the locator, a wrong answer key carried into both spec and page passes the playtest, the gaps never reach the learner, the time bonus paid in full whatever the accuracy. Fixed: a second wrong coached pick shows the rule and the quote, the page lists the gaps and source notes, the bonus scales with the share answered right. A wrong key in both spec and page stays with the source-fidelity reviewer, and SKILL.md says so. |

The skill run's page was rebuilt from its own spec with the engine fixes the run had reported (right and wrong shown in words as well as color, a review that marks the learner's wrong answer, a hint that does not repeat the section) before the judge saw it. The spec, the decisions, and the gate result are the run's own. The fixes after round 1 and after the red team were checked by the harness and not judged blind again.

## Red team, 30 Nov 26

Real and fixed: a right option that does what the quote says not to passed the gate, a negation moved to another verb and numbers swapped between clauses passed, a quote cut before its exception passed, a `hint` field passed the gate and never showed, the right answer could sit in one position for most decisions, a partial heading counted as a section, the top level could need a time no learner reaches, the written scoring rule did not mention the scaled bonus, the playtest's NOT RUN exit hid static failures, source conflicts had no place on the page, and a silent rules file had no labeling path. The red team also judged the coached first rule and the skip to timed button as contradictory. The documents now say coached is the default and the skip is deliberate.

Open, for the user to decide or for the reviewer: no script checks meaning. A wrong option the source also supports, a right option whose meaning differs while its words match, and a locator pointing at the wrong bullet are left to the source-fidelity reviewer, and SKILL.md says so. Screen reader announcement of the situation when focus moves to the first option was not tested.
