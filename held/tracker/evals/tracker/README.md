# tracker evals

`python evals/tracker_check.py` runs the graded cases in `cases.json`. The judgment cases run in a fresh chat and are judged blind.

## Blind rounds

One request for every round: a food pantry volunteer coordinator with the pantry's published shift lead rubric and 22 dated fall notes on three shift leads (A, B, C), asking for a tracker to keep adding to and where each lead stands for a year-end check-in. The baseline was a fresh agent with no skill, run once. The judge saw both products as A and B, the order drawn at random each round, with the source files, and judged on criteria written before the judging: fidelity to the source first, then soundness of each standing against the rubric's "pattern across the season, not one shift", correct counts, use as a running tracker, use of the reply, and privacy. The criteria were written after the baseline's own report had been read.

| Round | Date | Skill was | Verdict | Confidence | What changed after it |
|---|---|---|---|---|---|
| 1 | 29 Nov 26 | B | Baseline won | Medium | The Summary became live formulas on the Log (it was values written by a script). A "Why this level" column and a Person dropdown were added. The evidence minimum dropped from six words to four, and padding evidence is forbidden. "Never" and "always" left the trait word list. The reply lost the workspace talk and gained an "evidence so far" column. |
| 2 | 29 Nov 26 | A | Skill won | Low | Criterion ids follow the source's numbering. The check's settings moved to a hidden Settings sheet. A Last observed column was added. The Summary reads the minimum from the About sheet, so the user can change it. Step 3 gained a rule for descriptor parts a note does not show. The To watch list names how many more observations each criterion needs. |
| 3 | 29 Nov 26 | B | Baseline won | Medium | The judge found the new strict rule logged a Developing that the note did not show ("silence on before leaving is not enters them the next day"). The rule now says a lower level needs its own behavior shown. The About line on dates now names the check that enforces it. |

Three rounds were run, the most the build allows. The skill won one round with low confidence and lost two with medium confidence, including the last. It has not clearly beaten the baseline. What every judge credited the skill with: the preponderance rule never rates on one shift or a one to one split, more calls to confirm are surfaced, and no detail is invented. What every judge credited the baseline with: a reply with more to say at the check-in, because it gives a suggested level on thin evidence, and a friendlier workbook.

## Found along the way

- Excel reads a COUNTIFS criterion that starts with `<` as "less than". `<VOLUNTEER_1>` matched every label. Every Summary criterion is now `"="&cell`, and a harness case holds it. Confirmed by recalculating the golden workbook in Excel read only, 29 Nov 26, and again after the minimum moved to the About sheet.

## Red team, 30 Nov 26

A blind `red-team` agent read the skill against STANDARDS.md and `references/standard.md` and broke the scripts with workbook edits. Fixed, each with a harness case: a stray or doubled space Excel would not match, swapped or cut or misplaced descriptors, a minimum typed as a word, two attendance rows with one label, a date column headed with text, an attendance update that overwrote a person's marks, an update that silently dropped a sheet or column the user added, a renamed sheet that crashed the check, READ lines printed from a failing workbook, notes not logged kept only in chat (now a Not logged sheet), per date attendance counts with the unmarked count, and a packing list that did not name what is not yet packed. Text fixes: names in notes stop the build, labels are distinct, an AI policy line that names a document is read from Reference, readings come only from a passing check, a new period is a new tracker, and the user's first name left the standard.

Not changed: "Ask me each time" means ask once, which is the house rule for every Dolan AI tool. The red team read it as overriding the user's rules file. Flagged for the lead.
