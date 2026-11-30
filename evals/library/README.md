# library evals

`python3 evals/library_check.py` builds the fixture fresh with `library/build_fixture.py` and runs the graded cases. The fixture is a mock working folder whose Reference folder holds a homeowners association's rules in two editions with an amendment, a school district's policy and regulation that share a number, a school family handbook, a recipe collection with a duplicate copy, pool rules with one undated copy, and a scanned map with no text layer. Beside it sits a county policy library of 243 files that keeps its own index (a manifest CSV and a full text SQLite index), named on the rules file's AI policy line. Every text is invented. The harness also builds a second folder for the regressions the red team found.

## Blind rounds

Request, both sides: "I want to ask the HOA architecture committee to approve a 6 foot fence in my backyard. Using only what's in my Reference folder, tell me what the rules say about fence height and approval, which version of the rules that is, and anything I'd need that my folder doesn't have. Save it as a note in my Home folder." The baseline was a fresh agent with no skill on the same mock folder. The with-skill run was a fresh agent following SKILL.md by path. A fresh judge saw the two notes as A and B in a random order, with the Reference folder, and judged against criteria written before either note was read: fidelity to the source first, then edition handling, locators, gaps, and usefulness with concision.

| Round | Date | Verdict | Confidence | What changed after it |
|---|---|---|---|---|
| 1 | 29 Nov 26 | Skill won (A) | Medium | The judge credited verbatim quotes and page locators and faulted the skill's note for reporting a folder the user had excluded, calling statuses inferred that the documents state, leaving the underscore archive unread, and noise. SKILL.md now passes `--roots` when the user limits the sources, runs `--all` once for the Not used list, confirms statuses from the documents' own words, reads amendments whole, and keeps questions to those that change the answer. The fixture's rules file gained the disclaimer line so the run did not stop on it. |
| 2 | 29 Nov 26 | Skill won (B) | Medium to high | No factual errors found in the skill's note. The baseline added a rule of its own reading and carried no page locators. Named weaknesses: a "Read with" section that repeated the edition section, less guidance on the submission itself, and no plain question about a newer amendment. The answer template now puts the edition and its amendments in one section. |

The baseline note had correct numbers and caught the amendment. It lost on fidelity (an added interpretation of the front yard rule, general advice not in the rules) and on locators (no pages).

## Red team

Run 29 Nov 26 by the `red-team` agent against STANDARDS.md and `references/standard.md`. It reproduced defects in edition ordering (a register that locked a lone edition as the user's word, months dropped from "Dec 2024", a date read from a "replaces" line, underscore file names, unbracketed month names), amendments ("First Amendment to", year only errata, `--text` that could not reach an amendment), a crash on characters outside the console's code page that exited with the not on disk code, false not on disk results, index statuses such as withdrawn and draft reported as current, silent truncation of long rules, picture pages inside a text PDF, the register written into an outside folder and wiped when saved as Windows text, an unranked and uncounted full text search, no point in time question, Exemplars read as sources, ambiguous reads, same date editions, and the British spelling of canceled. Each is fixed and has a check in section 5 of the harness.

Not fixed: no other skill calls `find_source.py` yet, and the scripts do not check the AI policy line themselves. The SKILL text carries both rules.
