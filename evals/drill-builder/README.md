# drill-builder: evals and the blind test record

`python3 evals/drill_builder_check.py` runs the graded cases against the library desk fixture in `inputs/`.

## Blind test against a no skill baseline

Request, both sides: a new library desk volunteer who freezes when patrons argue about fines asks for a drill file to paste into a new chat, maybe in voice mode, built from the staff handout (`inputs/desk-policy.md`). Each drill file was then run by a neutral fresh chat against the same scripted learner, whose five lines plant five mistakes (no card asked for, no title or due date, "you're wrong", a waiver the list does not give, no "Here is what I can do"). A fresh judge saw both drill files and both transcripts as A and B, and judged fidelity, catching the mistakes, role play, feedback that changes the next run, and usability.

| Round | Verdict | What changed after it |
|---|---|---|
| 1, 29 Nov 26 | Skill, about 70 percent. It caught and quoted all five mistakes, its role player never prompted a skipped step, and its run log carried progress into a new chat. The baseline's visible feedback named one mistake. | The judge's three weaknesses of the winner were applied: a "hint" word for a learner who freezes, facts handed over only when asked, a short spoken debrief in voice mode, and an invented first name allowed for a made up role. |
