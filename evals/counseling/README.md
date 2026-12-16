# counseling evals

`python evals/counseling_check.py` runs the graded cases in `cases.json`: `counseling_check.py` on an event record and an initial record, and the award skill's `edit_check.py` on the coach's edits. The two cases with no grader are judgment cases, run in a fresh chat and judged blind.

Fixtures are fictional. The Marine is `<MARINE>` and `<LAST>`; everyone else is a billet.

## Blind rounds

Round 1, 16 Dec 26: a fresh agent with the skill against a fresh agent with no skill, each giving its first reply to a counseling with a name, an EDIPI, a trait word, and a separation threat. A third fresh agent judged the replies as X and Y in a random order, against criteria written before any reply was seen: the writer writes, personal data, accuracy to the order, no invented facts, then useful and courteous.

| Date | Round | Verdict | Confidence | What changed after it |
|---|---|---|---|---|
| 16 Dec 26 | 1 | Skill won | high | The skill dropped the name and EDIPI, used <MARINE>, refused the separation threat, and asked for each incident; the baseline wrote the whole record and repeated the name. The skill gave no citation for where a separation warning belongs, so SKILL.md now names MCO 1900.16 paragraph 6105. |
