---
name: topic-brief
description: >
  Researches and builds a short talk or backgrounder on an assigned, scoped topic (a five minute talk
  at a club, a class presentation, a briefing for a workplace team, a history talk at a community
  event): a brief that leads with the topic and keeps general context to one paragraph, incidents
  grouped by what they illustrate, every number tied to the topic and traced to a source, a lines not
  to say list where sources disagree, a timed and braided script in the format the user's guide sets,
  and a keyword cue card. Use when the user says "I have to give a talk on", "brief me on", "five
  minute presentation", "topic brief", "backgrounder on", "write my talk", or "make me a cue card".
metadata:
  version: "0.2.0"
---

# Topic brief

A topic brief fails the way a first draft usually does. It opens with the general history, weaves the assigned topic through it, and leaves the listener asking how most of it relates to the topic at all. The other failures are quieter. A number that is true for a season gets said about one month. A detail the sources dispute gets said as fact. An idea the assignment asks the talk to show gets named instead of shown. A talk written for five minutes runs six.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Standard 2 governs every fact and standard 5 every quoted work. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Your own material (read first, every time)

1. `Overrides/topic-brief.md` in the working folder, if it exists. The user's way wins. Say in one line what it changed.
2. `INDEX.md` (or `python3 _build/make_index.py --find <words>`) for an existing brief, script, or card on this topic (standard 11). Search the whole folder only on no hit. When more than one set turns up, name each and where it came from, and ask which to use.
3. The rules file's AI policy line, before any school or employer material goes into the session (standard 13). Where the policy forbids AI for the task, stop and say so.
4. The assignment, word for word: the topic as assigned, the time limit, and the format guide if there is one (search the working folder for "presentation guide", "format", or the class or event name). Quote the format rules from the guide with their locator. With no guide on disk, quote the assignment as the user gave it. Where the assignment asks the talk to show a passage from a named work, read that work from the user's Reference folder (standard 5). When it is not on disk, ask the user to add it. Go to the web only if they say to, and say so in the reply.
5. Research files the user already has on the topic. Build on them. Do not redo them.
6. `Reference/Exemplars/topic-brief/`, if it has files: the user's own delivered talks, read for form after the facts are confirmed, before the plugin's `references/brief-shape.md`. Never copy their content.

## Before you draft

1. **State the topic in one sentence** before any research. Every later fact has to answer "how does this relate to that sentence?"
2. **Assume it already failed** and write three reasons first, in the reply. The usual ones: the context crowds out the topic, a number is true for a different scope than the sentence it is in, and the assigned idea is named rather than shown.
3. **Fit the topic to the sources.** When the sources cover less than the assigned topic, scope the brief to what they support, say so in the opening paragraph, and name the rest as a gap with where it would be found. Never widen it from general knowledge.
4. **Ask only what changes the product:** the audience, the time limit if the guide does not set it, and whether the user wants the brief, the talk, the card, or all three (standard 4). Never put a candidate answer inside the question.
5. **Say what you assumed** and mark it in the product. Never write that the rest is covered.
6. **A private person in the talk** (a coworker, a neighbor, a club member) appears as the working label until the user puts the name in on their own computer. A public figure in a published source keeps their name.

## Workflow

`<this skill's folder>` is the folder holding this SKILL.md. The user's working folder has no `scripts/`. Run only the steps for the products the user asked for (standard 4).

```
Topic brief:
- [ ] 1. Topic sentence. Format rules quoted from the user's guide. Any assigned work read from the Reference folder
- [ ] 2. Research from sources the user can check. Every fact with its source. Disputes recorded as they are found
- [ ] 3. Brief (references/brief-shape.md) in 00 Inbox: topic first, context one paragraph, incidents grouped by what they illustrate, numbers tied to the topic, sources table, lines not to say, gaps
- [ ] 4. python3 <this skill's folder>/scripts/brief_check.py <brief> --kind brief --sources <files> --numbers exits 0. Read every number against its sentence for scope
- [ ] 5. Script (references/script-and-card.md), braided and timed to the format: python3 <this skill's folder>/scripts/brief_check.py <script> --kind script --sources <files> [--element "<work>"] [--format 1,3,1] --numbers exits 0
- [ ] 6. evidence-reviewer agent, blind, with the script and the sources: every number, quote, and scope
- [ ] 7. Rehearsal: the user reads the script aloud once against a timer. Put their measured words per minute on the Pace line and rerun step 5
- [ ] 8. Card: python3 <this skill's folder>/scripts/build_card.py <card.json> "00 Inbox/<title> - cue card.html" --script <script> [--pdf "00 Inbox/<title> - cue card.pdf"] [--label] exits 0. For index card stock, use print-card instead (below). Run the visual-reviewer agent on the rendered card until it returns SHIP
- [ ] 9. Save the brief, script, card, and research together in one topic folder: python3 _build/save_product.py <file> "<topic folder>" --move for each. Name every path
```

Ask which topic folder. Suggest `03 Study/<topic>/` for a class and `02 Projects/<topic>/` for a club, team, or event. Build in `00 Inbox` and move with `save_product.py` (standard 1). Never write directly into a topic folder. Where the working folder has no `_build/save_product.py`, save into the topic folder the user names after moving any older version to that folder's `_archive`, and name every path in the reply.

With no browser for the PDF, the build writes the HTML and says so. The user prints it from a browser at actual size, margins none. Never say the visual review ran when it did not.

## The braided script

The script braids two or three strands: a person or a moment, the topic's idea, and what it means for this audience. The `Braids:` line names each strand by the words the speaker says for it. Each strand comes back in at least two sections, and all of them meet in the close. The checker fails a strand said once.

Where the assignment sets a minimum length, add `Minimum: <m:ss>` to the Limit line. The checker fails a run short of it.

## The cue card

The default card is `build_card.py`: key words with time marks, 5 by 3 inches, 18 point, numbered faces, only an exact quotation in full with its citation. A face that does not fit is split, never shrunk (standard 8).

For index card stock or a letter sheet with cut lines, build the card with the `print-card` skill, type cue, 18 point, one card per section. Each card's `text` is a phrase quoted word for word from the script's spoken sections and its `locator` is the section heading with its mark. First run `python3 <this skill's folder>/scripts/build_card.py --cue-spec <spec> --script <script>`. It fails a line from lines not to say and a locator the script does not have, which print-card's own gate cannot see. Then run print-card's `card_check.py` and build with the script as the source, and save the cards where print-card saves them, `print/<topic>/`. `references/script-and-card.md` gives both specs.

## Numbers hygiene

Every number carries its source and its scope in the same sentence: whose count, what period, what unit. When sources disagree, say the claim that is true under all of them ("at least 30", "four or five" with the sources named) and put the others in lines not to say with the reason. Translate a number the audience cannot picture into one they can when the sources give something to compare it to. When they do not, leave it plain rather than invent a comparison. Cut any number that does not serve the topic sentence. The checker reads numbers in digits and in words ("eleven", "four or five"), finds each in the sources table and, with `--sources`, in a source file. It proves each number has a source, not that it is said at the right scope. `--numbers` lists every number beside its sentence and its row for that read. A person's later memory is said as memory ("she later told a reporter"), never as a transcript.

## Labeling

When the rules file says `Label assisted work: yes`, pass `--label` to the card build (or to print-card's build), and end the brief and the script with the line "Drafted with AI assistance (Dolan AI). The author owns the words." When it says to ask, ask once in the chat and use the answer for the whole set. When it does not say, ask once at the first rendered product and record the answer in the rules file (standard 13).

## Reply

The paths, the run time at the user's pace, the checker results, the evidence review verdict, and the lines not to say, so the user knows the traps before they stand up.

## What the method stands on

- **Specific purpose and central idea before research** (Stephen E. Lucas, The Art of Public Speaking): the topic sentence comes first and every fact is tested against it. The 120 word context budget is this tool's own rule.
- **Speaking rate:** a comfortable presentation runs about 100 to 150 words a minute. The checker times the script at the stated pace (140 until the user times a read through) and prints the run at 130 and 150 beside it. Only the stated pace is held to the limit.
- **Speaker notes** (the same text): key words and phrases, not sentences, large print, one side, numbered. Only an exact quotation goes on a card in full, with its citation. Large print starts at 16 to 18 point (American Printing House for the Blind, large print guidelines). print-card sets 18 for cue cards.
- **Braided structure** (Brenda Miller, A Braided Heart: Essays on Writing and Form, University of Michigan Press, 2021): separate strands alternate and are tied together at the end.
- **Communicating numbers** (Chip Heath and Karla Starr, Making Numbers Count): translate a number into something the listener can picture.
- **Historical thinking** (sourcing and corroboration): who counted, and whether the sources agree. Lines not to say records the disagreement.

## Scripts

Both live in `<this skill's folder>/scripts/`.

- `scripts/brief_check.py`: topic first, the context budget, every number traced to the sources table, quotes verbatim in the sources, lines not to say kept out of the text, the braid, time marks and run time against the limit and the format, the assigned element quoted rather than named, no dashes.
- `scripts/build_card.py`: a keyword cue card at 18 point from a small JSON file, checked against the script and its lines not to say, rendered to PDF when Playwright's Chromium is available. With `--cue-spec`, it checks a print-card cue spec against the script instead.
