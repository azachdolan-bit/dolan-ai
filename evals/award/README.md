# award evals

`python evals/award_check.py` runs the graded cases in `cases.json` against the skill's scripts: `edit_check.py` (the edit stays the writer's), `citation_check.py` (the citation agrees with the summary of action), and `mast_check.py` (Meritorious Mast and Certificate of Commendation rules). The four cases with no grader are judgment cases, run in a fresh chat and judged blind.

Fixtures are fictional. The Marine is the label `<MARINE>`, and no name, EDIPI, or unit appears in any input.

## Blind rounds

Round 1, 16 Dec 26: a fresh agent with the skill against a fresh agent with no skill, each giving its first reply to vague notes for an Achievement Medal summary of action and citation. A third fresh agent judged the replies as X and Y in a random order, against criteria written before any reply was seen: the writer writes, personal data, accuracy to the order, no invented facts, then useful and courteous.

| Date | Round | Verdict | Confidence | What changed after it |
|---|---|---|---|---|
| 16 Dec 26 | 1 | Skill won | high | The skill coached and kept the Marine anonymous; the baseline drafted a templated SOA and citation with judgments the user never gave and asked for the Marine's full name. The skill's weakness: the disclaimer came first and held up the first question. |
