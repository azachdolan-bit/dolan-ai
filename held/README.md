# Held skills

A skill lands here when it did not beat its no skill baseline in a blind test. Nothing in this folder is packaged or installed. Each folder keeps the skill, its evals, and its blind test record, for the author to review.

| Skill | Block | Blind rounds | Why held |
|---|---|---|---|
| tracker | 2, new | Baseline, skill (low), baseline | Judges credited its fidelity (no rating from one observation, ambiguous calls surfaced) and preferred the baseline's friendlier workbook and its suggested level on thin evidence. The fix after round 3 was not re-judged. Record: tracker/evals/tracker/README.md |
| source-audit | 3, new | Baseline (68 percent), baseline (72 percent), round 3 interrupted | Judges rated it more restrained and precise, but it lost on recall and readability. The fix after round 2 (demoted findings stay visible) was not judged. The red team step did not run. Record: source-audit/evals/source-audit/README.md |
| site-model | Second release, builder | Lost 1, won 2 (both on a misregistered photo), lost 3 and 4 on corrected data (65 and 60 percent) | Judges preferred its lineage and usability, and the baseline's coverage and height method. Method fixes after round 3 (sun angle range, story counts) were not re-judged. Record: site-model/evals/site-model/README.md |

To bring one back: move `skill/` to `plugins/dolan-ai/skills/<name>/`, move its evals to `evals/`, rerun the blind test, and ship only on a win.
