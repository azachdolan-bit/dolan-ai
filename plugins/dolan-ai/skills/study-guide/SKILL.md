---
name: study-guide
description: >
  Builds study products from a captured lesson, handout, or publication: a study guide (skeleton,
  complete knowledge sections, practice scenarios and a quiz with answer keys on their own pages),
  an interactive walkthrough that replaces reading the lesson, a condensed handout, a whiteboard
  session plan, or a chat exam that asks one multiple choice question at a time, never shows the
  answer before it is locked, never repeats a question, and reports weak areas. Gates prove the
  product carries the whole source and that every quiz answer is in the body. Use when the user says
  "make a study guide", "study guide for", "walkthrough", "quiz me", "exam me", "test me in chat",
  "flashcards", "condense this handout", "whiteboard session", or attaches lesson material to study.
metadata:
  version: "0.2.0"
---

# Study guide

The product is a way to learn the lesson and then test yourself on it, built only from the user's own source. A study product fails in two ways, and this tool is built against both: it summarizes the lesson and then tests on material the summary left out, or it fills a gap from general knowledge. Practice testing and spaced practice are the study methods with the strongest evidence. Highlighting, summarizing, and rereading are among the weakest (Dunlosky and others, 2013). Every format is built around recall, and a condensed version is a separate product the user asks for by name.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Your own material (read first, every time)

1. `Overrides/study-guide.md` in the working folder, if it exists. The user's way wins. Say in one line what it changed.
2. `Reference/Exemplars/study-guide/`, if it has files. The user's approved products beat the example here.
3. The catalog (standard 11). Search `INDEX.md`, or run `python _build/make_index.py --find <words>`, for an existing guide or spec on this topic. Name each set found and ask which to use. A spec's exam tracker is at `<spec folder>/_progress/`, which the catalog does not index.
4. The AI policy line in the rules file (standard 13), before any school or employer material is used. Where the policy forbids AI for this material, stop and say so.
5. The rules file's `Label assisted work:` line. On yes, pass `--label` to every builder and to `exam.py report`. "Ask me each time" means ask before each product, and the answer covers that product only. With no line, ask once at the first rendered product and record the answer (standard 13).
6. The source. Nothing is built before the source is captured to a file in the working folder (`capture-source`). A capture proves presence, never absence. If the lesson has figures, check the rendered lesson before saying something is not in it.

## Before you draft

1. **Assume it already failed** and write three reasons first. The usual ones are a section that summarizes instead of teaching, a quiz answer the body never gives, and a fact from general knowledge.
2. **Ask only what changes the product:** which format, if the request fits two. Which parts get scenarios, if it is not obvious. The priority order, for a whiteboard session.
3. **Say what you assumed** and mark it. Never write that the guide covers everything. The gate report says what was measured.

## Workflow

Scripts run from this skill's folder, written `python3 <this skill's folder>/scripts/...`. The user's working folder has no `scripts/`.

```
Study product:
- [ ] 1. Source captured to a file. Figure inventory noted
- [ ] 2. Format chosen (references/formats.md)
- [ ] 3. Spec written from the source (references/spec.md): skeleton, sections in source order, verbatim where testable, quiz per references/quiz-rules.md
- [ ] 4. python3 <this skill's folder>/scripts/gates.py <spec> <source files> --report "<set> - gates.md" exits 0. Read every missing sentence and every flag, fix the spec, rerun
- [ ] 5. Build in 00 Inbox: python3 <this skill's folder>/scripts/build_guide.py (guide, handout, whiteboard) or build_walkthrough.py (walkthrough), with `--label` when step 5 above says so
- [ ] 6. source-fidelity-reviewer agent, blind, with the product and the source
- [ ] 7. Walkthrough: open it, answer one question per section, confirm the map recall modes work
- [ ] 8. Ask which topic folder (suggest 03 Study/<topic>/). Save the product, the spec, and the gate report with python _build/save_product.py <file> <topic folder> --move. Name the gate report in the reply
```

Without `_build/save_product.py`, move any older version to the topic folder's `_archive` with its version and date appended, then move the new file in under its plain name (standard 1).

## Chat exam

For "quiz me", "exam me", or "test me in chat". It runs on a saved spec that passes the gates. With no spec, build one first (workflow steps 1 to 4). `exam.py` holds the key, so the chat never does.

1. **Ask.** `python3 <this skill's folder>/scripts/exam.py ask <spec> --source <captured source>`. Add `--section "<words>"` for one chapter or section ("chapter 2" matches its eyebrow, id, title, or branch). Whole words match, so "chapter 1" never draws chapter 10, and a final check question counts under the section that teaches it. Paste the output as printed: "Question n of N", the question, and its four lettered options. Never add a hint, the answer, or the explanation.
2. **Lock.** Wait for one letter. Then `python3 <this skill's folder>/scripts/exam.py answer <spec> <letter>`. Paste the result: right or wrong, the correct answer, why, the section, and the source line.
3. **Hold the line.** A user who asks for the answer gets none until a letter is locked or the question is skipped. Offer a guess, which is graded as given, or `python3 <this skill's folder>/scripts/exam.py skip <spec>`, which records a miss and then shows the answer, its section, and its source line. A locked answer never changes. `exam.py` refuses a second answer, and the tracker is never edited by hand.
4. **No repeats.** The tracker, `_progress/<set> - exam tracker.json` in the spec's folder, is working state created on first use. It records every question asked across rounds and sessions. When `ask` exits 3, the bank or the section is exhausted. Say so, and offer `python3 <this skill's folder>/scripts/exam.py reset <spec>`, which starts a new cycle with the missed questions first and the options reshuffled.
5. **Weak areas.** At the end of a round (ten questions, or when the user stops) and on request, run `python3 <this skill's folder>/scripts/exam.py report <spec> --end`. It writes `00 Inbox/<set> - weak areas.md` in the working folder and prints accuracy by section, every missed question with its section, and the sections to restudy first. Show it in chat, then run the save line it prints: `python _build/save_product.py "<report>" "<spec's topic folder>" --move`, which archives the old one, or the plain move when the folder has no `save_product.py`. Name its path. The working folder is `--root`, else the nearest folder above the spec that holds `_build`, else the highest that holds a `00 Inbox`, else the parent of the `03 Study` folder the spec sits under, else the parent of the spec's folder.

Option order comes from the same seeded balance the builders use. Each cycle after a reset reshuffles with its own seed under the same rules. Every question comes from the spec's quiz, and `exam.py` refuses a spec that fails the quiz gates.

## Rules

- The source is the only authority: the user's notes, the captured lesson, and references actually read. When two sources conflict, the document from the user's school, employer, or the source's publisher outranks the general publication, the newer outranks the older, and the conflict goes in the product as a SOURCE CONFLICT callout.
- Complete means complete. A section body carries its chapter's teaching text, verbatim where the source is verbatim. The walkthrough also carries the full chapter behind "Read it as issued". Gate 1 must pass.
- Inventing a scenario is expected. Inventing a fact inside it is not. Verify every number in a scenario in code.
- Organizing labels you add (table headers, category names, mnemonic labels) are fine. What a cell or a skeleton line claims comes from the source. Never fill an empty cell by inference. Write "not stated". A table sits directly under the sentence that introduces it, with a `Table:` caption.
- Open every guide and walkthrough with the skeleton: the whole lesson as a memorization outline.
- A teaching brief carries one worked example run top to bottom on the user's own material (their own map, plan, or document), not a generic one. An example from someone else's material stays with its owner (standard 6).
- A task with several actions (open a tab, press a tool, click the screen three times) spotlights each action in turn and advances on the user's own action: one highlight per action, never one per task.
- A product built from material the user does not own (from their school, employer, or the source's publisher) stays with the people who may use it (standard 6). To help a peer, share this tool, not the product.

## Scripts

- `scripts/gates.py`: coverage, traceability, and quiz rules on the spec. Writes the gate report.
- `scripts/build_walkthrough.py`, `scripts/build_guide.py`: balance the answers, check, and build.
- `scripts/exam.py`: the chat exam. Asks, grades a locked letter, skips, tracks, reports.
- `scripts/study_lib.py`: shared code. `scripts/engine_head.html`, `engine_tail.html`: the walkthrough engine, content free.

Dependencies: python-docx for the guide.
