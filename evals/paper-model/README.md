# paper-model: evals and the blind test record

`python3 evals/paper_model_check.py` runs the graded cases: the gate, the scale fit, the fold closure in three dimensions (with a back wall 3 mm short and an end wall 2 mm wide that must fail), the sheet layout, the PDF read back (with a sheet printed at 90 percent that must fail), the page image, and the wiring. The PDF and image checks run when Chrome or Edge is found.

Golden inputs: `inputs/barn.json` (gable, feet, fit) and `inputs/library.json` (flat, meters, stated 1:250). Both are invented everyday buildings.

## Blind test against a no skill baseline

Request, both sides: a printable one piece letter size paper model of a neighborhood branch library, a flat roof box 80 by 50 ft with 18 ft walls, a centered 8 by 10 ft door, two 10 by 6 ft windows 4 ft up and 10 ft in from each front corner, LIBRARY on the roof, no glue tabs, corners taped, as big as fits, a PDF. A fresh judge saw both PDFs and page images as A and B (order randomized each round), with criteria written before either product was seen: fidelity first, then closing when folded, size and true scale, home printing, family use. The judge measured both PDFs with pypdf.

| Round | Date | Verdict | Confidence | What changed after it |
|---|---|---|---|---|
| Dry run | 30 Nov 26 | Not judged | | The first skill run built the library as a strip at 1:250 while the baseline used a cross net at about 1:134. A cross layout for flat roofs was added (fit takes the largest scale either layout allows) before any judging. The step 6 save command gained `--new`. |
| 1 | 30 Nov 26 | Baseline | 60 | Both nets exact and closed. The skill's sheet was exact at 1:144 but about 92 percent of the largest size, and gave no help matching the taped edges. Added: matching seam letters from the closure check's pairs, round scales in steps of 5 beside the named scales, a thinner top band, the folded size in the gate's output, the line key wording. |
| 2 | 30 Nov 26 | Skill | 62 | The skill won on fidelity (exact at its stated 1:140, nothing invented) and clean lines. The baseline's stated scale was 0.4 percent off its drawing and it added panes, knobs, and wall names. Weaknesses named: about 5 percent below the largest size, terse guidance for children, the bar near the printer margin. After it: the scale also prints in plain words (1 in = 11.7 ft). |

## Red team, after round 2

A blind red team ran the scripts on 20 specs of its own. Fixed, each with a graded case: a roof label that overran its roof and the seam letters (the gate now sizes it against the roof), a title that could overlap the bar caption (the caption moved and the gate measures the title), `--label` changing the scale after the gate reported it (the gate takes `--label`), a null label printing None, crashes on malformed input (a 1:0 scale, features that are not a list, units as a list, NaN, a name that is not text, `--out` with no folder), circular advice when the largest scale was too small to fold, a door or window touching a fold, the folded size always in inches, and SKILL.md wording on features, names, pitch, the review loop, and the labeling question. Left as is: the 3D check folds the computed net, and the read back proves the PDF matches that net line for line. Text placement is checked by the gate's size estimates and the visual reviewer, not read back.
