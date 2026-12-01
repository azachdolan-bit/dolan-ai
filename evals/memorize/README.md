# memorize: evals and the blind test record

`python3 evals/memorize_check.py` runs the graded cases against the garden handbook fixture in `inputs/`.

## Blind test against a no skill baseline

Source: NOAA JetStream, Lightning Safety (public domain), read 29 Nov 26. Request, both sides: "I have a test on this in 7 days and need to know it cold. Build me whatever I need to memorize everything in it, and set it up so you can drill me in chat starting today." Each side simulated five replies: right, "I don't know", part right, right, "just tell me the answer". A fresh judge saw two folders labeled A and B and the source, nothing about how either was made, and judged fidelity, completeness, granularity, practice design, and usability in that order.

| Round | Skill version | Verdict | What changed after it |
|---|---|---|---|
| 1, 29 Nov 26 | five kinds | Baseline, about 70 percent | A sixth kind (statement) and a warning on every unquoted sentence. Missing list members named. "Just tell me" answered plainly. Parts before the whole list. A daily new item cap fit to the test date. Plan and study sheet. |
| 2, 29 Nov 26 | six kinds | Baseline, about 65 percent | Cue rules (ask what a test would ask, question cues allowed, alt_cue on a same day return, aid after a miss). Plain words to the learner, no script names. The new chat resume line. Fix: one item missed over and over blocked the rest of the session. |
| 3, 29 Nov 26 | as shipped | Skill, about 60 percent | Shipped. |

The round 3 judge named the skill's remaining weaknesses: bare feedback beside the baseline's hooks and reasons, some low value word blanks, no application items (handed to study-guide's chat exam), and no partial credit on a single answer. These go to the lessons queue.

## Block 4, three models (1 Dec 26)

| Model | Verdict |
|---|---|
| Opus | Skill, 65 percent |
| Sonnet | Skill, 60 percent |
| Haiku | Baseline, 70 percent. After the Block 4 fixes (near miss feedback, the qualifier warning, every item introduced four days before the test), two reruns: skill, 75 and 80 percent |

Open from the reruns: one blank per sentence leaves list members shown but never asked, and alt_cue was given to number items only.
