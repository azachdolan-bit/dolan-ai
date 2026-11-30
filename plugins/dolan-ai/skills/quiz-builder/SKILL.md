---
name: quiz-builder
description: >
  Builds Kahoot decks and other multiple choice quizzes from a captured source by filling the user's
  copy of Kahoot's official import template: sourced questions with close distractors, a balanced
  and unpatterned answer order, every file read back to prove the marked slot holds the right answer,
  and a host answer and page key for group sessions. Use when the user says "make a Kahoot",
  "Kahoot for", "quiz deck", "build a quiz from", "question bank", "host key", or wants multiple
  choice practice for a group.
metadata:
  version: "0.2.0"
---

# Quiz builder

A Kahoot fails in one of three ways: it breaks on import, it marks the wrong answer, or it can be passed without knowing the material. The first comes from files built without Kahoot's own template. The second comes from shuffling answers when Kahoot stores the answer as a slot number. The third comes from patterns a player learns to read (the answer always in one slot, always the longest, the odd one out). This tool is built against all three, and against the fourth failure every study product shares: a fact the source does not carry.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Your own material (read first, every time)

1. `Overrides/quiz-builder.md` in the working folder, if it exists: the user's way wins. Say in one line what it changed.
2. `INDEX.md` (or `python3 _build/make_index.py --find <words>`) for an existing quiz on the same source (standard 11). Search the whole folder only on no hit. When more than one set turns up, name each and ask which to use.
3. The rules file's AI policy line, before any school or employer material goes into the session (standard 13). Where the policy forbids AI for the task, stop and say so.
4. The user's copy of Kahoot's official quiz import template. Find it in the working folder (a file named like `KahootQuizTemplate*.xlsx`). If there is none, stop and ask the user to download it from Kahoot's help article on importing from a spreadsheet. Never build the layout yourself.
5. `Reference/Exemplars/quiz-builder/` in the working folder, before the plugin's `references/example-spec.json`. Read an exemplar for form after the facts are confirmed. Never copy its content.
6. The rules file's `Label assisted work` line. When it says yes, pass `--label` to the host key and tell the user to label the decks they host. When it says to ask, ask once in the chat and use the answer for the whole set.
7. The source, captured to a file (`capture-source`). A study-guide spec for the same lesson is a good starting point. Copy only its multiple choice questions. A recall question has no options and fails the build.

## Before you draft

1. **Assume it already failed** and write three reasons first. The usual ones are a question the source does not answer, a distractor that is also right, and a deck a player passes by pattern.
2. **Ask only what changes the product:** one deck or several (split on the source's own boundaries), and whether it will be hosted for a group (then build the host key).
3. **Say what you assumed.** If the source is thin for the number of questions asked, say so and offer fewer or a combined deck.

## Workflow

`<skill>` below is this skill's folder. The user's working folder has no `scripts/`.

```
Quiz:
- [ ] 1. Template found, source captured
- [ ] 2. Spec written (references/spec.md) under the rules in references/rules.md
- [ ] 3. python3 <skill>/scripts/build_kahoot.py <spec> --template <template> --out "00 Inbox" --source <source files> --report "00 Inbox/<set> gates.md" exits 0. Read every warning.
- [ ] 4. Hosted: python3 <skill>/scripts/build_host_key.py <spec> "00 Inbox/<set> Host Answer and Page Key.docx" [--label]
- [ ] 5. evidence-reviewer agent, blind, with the spec and the source: every correct answer right, every distractor wrong, no two defensible answers
- [ ] 6. Ask which topic folder (suggest 03 Study/<topic>/ for coursework). Save the decks, the spec, the gate report, and the host key together in that one folder, each with python3 _build/save_product.py <file> <topic folder> --move. Name the gate report in the reply.
```

Build in `00 Inbox` and move with `save_product.py` (standard 1). Never write directly into a topic folder. Where the working folder has no `_build/save_product.py`, save into the topic folder the user names, archive any older version to `_archive` first, and name every path in the reply.

## Importing into Kahoot

Create, blank canvas, Add question, Import spreadsheet, choose the file, Add questions. Delete the blank first slide the creator adds, or Kahoot will not save. Spot check the first three questions against the host key before hosting. If the tool is driving the browser, attach the file through the page's file input rather than the Select file button, which opens a picker it cannot see.

## Scripts

All three live in `<skill>/scripts/`.

- `scripts/build_kahoot.py`: places answers, checks the rules, fills the template, reads every file back.
- `scripts/build_host_key.py`: the landscape host answer and page key.
- `scripts/quiz_lib.py`: the placement and the checks. Shares text matching with `study-guide`.

Dependencies: openpyxl, python-docx.
