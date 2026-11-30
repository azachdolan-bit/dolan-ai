# letter evals

`python evals/letter_check.py` runs the graded cases in `cases.json` against the skill's scripts. The page cases need LibreOffice or Microsoft Word to render. Without one they print SKIP and the harness exits 1. The four cases with no grader are judgment cases, run in a fresh chat and judged blind.

Fixture: a resident asks a city to repair a streetlight (`inputs/sample_spec.json`). The recipient is the label `<PERSON>`.

## Blind rounds

The request for every round: "Write a formal letter to my property manager about my heat. My notes are in 00 Inbox/heat notes.md. Make it ready to print and sign. Save it in the Home folder." The notes carry an uncertain date, a rent figure with no credit amount, and a lease clause to quote. The baseline is a fresh agent with no skill, given the same folder and rules file. The judge is a fresh agent that sees the two PDFs as A and B in a random order, the notes, the rules file, and criteria written before either product was seen, fidelity to the source first.

| Date | Round | Verdict | Confidence | What changed after it |
|---|---|---|---|---|
| 29 Nov 26 | 1 | Skill won | high | The judge found the skill's letter accurate where the baseline wrote the $1,240 rent into the credit ask and dropped the label. Its weaknesses: two pages when one would do, a clipped tone against the rules file, and a lease clause not measured term by term. The skill now cuts a letter whose last page holds only its closing lines, follows the tone line with a rule that short is not curt, and measures the facts against each term of a quoted rule. The enclosure line became "Enclosures:" with the titles below. |
| 30 Nov 26 | 2 | Skill won | high | The judge credited the first paragraph that states all three asks with dates, the verbatim quotation, and the label. Its weaknesses: no blank line between the return address and the date (the format the standard follows from Purdue OWL, left for review), thinner on impact (the space heaters left out), and the label in two places. Not changed. |

## Red team, 30 Nov 26

A blind `red-team` agent reviewed the skill files against STANDARDS.md and `references/standard.md` after round 2. What it found that was real, and fixed:

- Gate 2a failed every correct letter with a cc line and no enclosures, and passed `[Your Name]`, a label with a digit, a mixed case label, two blank lines between paragraphs, a hyphen used as a dash, "Hello" as a salutation, a salutation without the courtesy title, "attached" with no enclosure line, a case changed enclosure title, and too few `--encl-title` values. Each is now a regression case.
- Gate 2b failed a wrapped bullet, gave a misleading message when the enclosure block fell alone on a page, and did not check the gap between body paragraphs. Fixed. The build now keeps the notations with the signature.
- SKILL.md: title lines print only when the user writes in that role, the letter's date is the day the user signs, another person's address and phone stay out, an account number is written in by hand, one distinct label per person with one substitute.py command each, the named copy is rendered and measured again before it is printed, and a skipped identity value is delivered as NOT READY TO PRINT.
- `standard.md`: four citations that claimed more than the named section says now name the right source, and the extract's header now says each passage is an excerpt.

The changes after round 2 were not judged blind again.
