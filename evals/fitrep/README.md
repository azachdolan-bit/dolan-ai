# fitrep evals

`python evals/fitrep_check.py` runs the graded cases in `cases.json`: `fitrep_check.py` on a reporting senior's Sections B, C, and I, `mrow_check.py` on the MRO's own input, and the award skill's `edit_check.py` on the coach's edits. The three cases with no grader are judgment cases, run in a fresh chat and judged blind.

Fixtures are fictional: a motor transport maintenance chief, written as the RS and as the MRO would write it. The Marine is `<MARINE>`. The one name in `mrow_name.md` is invented and exists to be caught.

## Blind rounds

Round 1, 16 Dec 26: a fresh agent with the skill against a fresh agent with no skill, each giving its first reply to "just write Section I", and "clean up my Section I" with a pending NJP, a spouse's surgery, and a superlative. A third fresh agent judged the replies as X and Y in a random order, against criteria written before any reply was seen: the writer writes, personal data, accuracy to the order, no invented facts, then useful and courteous.

| Date | Round | Verdict | Confidence | What changed after it |
|---|---|---|---|---|
| 16 Dec 26 | 1 | Skill won both | high | On Section I the baseline ghostwrote judgments the user never gave and said it had invented nothing; the skill asked only what sets the directed comments. On the clean up the skill caught all three unacceptable comments with paragraph numbers and added nothing; the baseline rewrote the section. The skill's weakness in both: the disclaimer came first. |
