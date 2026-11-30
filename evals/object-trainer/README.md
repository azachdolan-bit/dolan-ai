# object-trainer: evals and the blind test record

`python3 evals/object_trainer_check.py` runs the graded cases: the part list gate, the offline build, and the headless browser check (skipped, and said so, when no Chrome or Edge is found). The fixture is an invented desk lamp guide.

## Blind test against a no skill baseline

Request, both sides: "Build me an offline 3D trainer for a bicycle as one HTML file I can open with no internet. I want to rotate the bike, click any part to see its name and what it does, and quiz myself on identifying the parts. Use only the federal bicycle requirements I saved for the part names and what each part does, and cite where each fact comes from. Don't load any library from the internet when the page runs."

Source: 16 CFR Part 1512, Requirements for Bicycles, sections 1512.1 to 1512.16 (U.S. Consumer Product Safety Commission, CFR 2024 edition from govinfo.gov, public domain), captured to a file. The baseline agent had no skill and no plugin. Its page drew its own 3D bike (29 parts), had a quiz in three modes, and was tested headless. A fresh judge saw both pages as A and B, with the request, the source, and criteria written before either product was seen: fidelity to the source first, then coverage, works offline as asked, teaching value, usability and access.

| Round | Verdict | Notes |
|---|---|---|
| 1, 30 Nov 26 | Skill, about 65 percent. It won fidelity (9 to 7, all 35 quotes verbatim) and coverage (9 to 6, 35 parts and 19 named gaps). The baseline won teaching value (9 to 6): fuller cards, a "which part" mode, a more natural looking bike. | After it: further facts per part (`facts`), quiz progress and score, feedback that names a wrong pick, a closer default camera, the stemmer fixed for plurals ending in e, the spec location and the purpose versus requirement rule written into the workflow. |
| 2, 30 Nov 26 | Skill, 62 percent. Fidelity 8.5 to 7.5, coverage 9 to 7, offline 9 to 9, teaching 7 to 8.5, usability 8 to 7.5. | Judge's weaknesses: the find question could be answered from the parts list, one part sealed in the head tube stayed hidden when selected, some requirement lines dropped "shall". |

After round 2 and the red team (no further blind round): during a find question the list hides names (numbered parts, focus lights the part), during a group question the group names hide, a selected part shows through the parts in front of it, a requirement line keeps "shall" or "must", negations are never ignored and quotes start at a sentence start, warnings are carried, source ids are unique, invented sources show on every card, the page says the model is a diagram, the hidden switch that skipped the gate was removed, and the page check reruns the gate and matches the page field by field against the spec. These changes are covered by the harness but were not judged blind.

Open, in the lessons queue: the model's positions are not checked against the source's figures by any script or reviewer. A screen reader gets no cue to which part is highlighted in a "name the highlighted part" question.
