# print-card: evals and the blind test record

`python3 evals/print_card_check.py` runs the graded cases. The PDF and page image checks run when Chrome or Edge is found.

## Blind test against a no skill baseline

Request, both sides: "I have a test on lightning safety next week. Make me 4x6 flash cards I can print at home on my regular printer, two-sided, question on the front and answer on the back, covering the important stuff in this page. Give me a PDF." Source: NOAA JetStream, Lightning Safety (public domain). A fresh judge saw both PDFs and every page image as A and B, wrote what a student needs first, and judged fidelity, coverage, home printing, readability, and study use.

| Round | Verdict | Notes |
|---|---|---|
| 1, 29 Nov 26 | Skill, about 60 percent. It won on fidelity, coverage, and the alignment test. The baseline was better looking and quicker to study. | The skill run exposed four build defects (an odd page count after the alignment page, a relative output path that made no PDF, the spec saved into print, line breaks that split numbers from units). They were fixed with evals first, and the skill run's own spec was rebuilt with the fixed builder before judging. The content judged is the skill run's. |

Open from the judge, in the lessons queue: no emphasis on key words, weak yes or no fronts, a few source points left out.
