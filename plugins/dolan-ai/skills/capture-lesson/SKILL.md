---
name: capture-lesson
description: >
  Use when the user says "remember that", "capture that", "lesson learned", "that came back with edits",
  or tells how a Dolan AI product turned out. Saves one lesson, evidence first, to the user's LEARNINGS.md
  queue. For a report on an event, use after-action. For a whole chat, use debrief.
metadata:
  version: "0.3.0"
---

# Capture a lesson

A tool improves only when the outcome of a product is written where a later session reads it. This tool writes one lesson at a time, in a fixed shape, to the lessons queue in the user's working folder. It never edits a tool, an override, or an exemplar. That is `inspect`, and it happens only with the user's approval.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Read first, every time

1. `Overrides/capture-lesson.md` in the working folder, if it exists. This tool was named `aar` before 0.7.1. With no file under the new name, read `Overrides/aar.md`. The user's way wins. Say in one line what it changed.
2. `Reference/Exemplars/capture-lesson/`, or `Reference/Exemplars/aar/` when only the old name is there, if it has files. The user's own approved lessons come before the example below. Read them for form, never for content.
3. The rules file's `Lessons queue` line for the queue path. The default is `LEARNINGS.md` at the top of the working folder. If the file does not exist, create it with the header below.
4. Check the folder first (standard 11). Search `INDEX.md` for the product the lesson is about, to name it by its label and date. Then search the queue and `Overrides/<tool>.md` for the same lesson. A lesson already recorded that fired again is written as enforcement: the Lesson line names the mechanism that would make it fire (a checker line, a gate, a reviewer question, a rules file line), at confidence high.
5. The rules file's AI policy line, before any school or employer material goes into the evidence (standard 13). The evidence quotes the user's own words and edits. Where the policy forbids putting that material into an AI service, describe the edit in general terms and quote none of it.

## Workflow

```
Capture a lesson:
- [ ] 1. Which tool, and which product (label and date, never a person's name)
- [ ] 2. What happened, in one line of evidence: the edit the reader made, the answer that came back, the reviewer's catch, the thing that was wrong at delivery
- [ ] 3. The lesson as an instruction: imperative, one or two lines, the way it should read in an override or a tool
- [ ] 4. Where it belongs: overrides (your reader's or your organization's way), exemplar (an approved product to copy), or plugin (true for anyone using this tool)
- [ ] 5. Confidence: high (a never or always from a direct correction), medium (a pattern that worked), low (an observation to watch)
- [ ] 6. python3 <this skill's folder>/scripts/archive_queue.py <queue path> copies the queue to _archive (standard 1)
- [ ] 7. Append the entry with status pending
- [ ] 8. python3 <this skill's folder>/scripts/lesson_check.py <queue path> [--names <file>] exits 0. The names file lists the people in this product, one per line, and stays on the user's computer
- [ ] 9. Reply: the entry as written, the queue's path, and the pending count with the oldest pending date
```

## The lesson format

```
## YYYY-MM-DD  <tool>  <high | medium | low>  -> <overrides | exemplar | plugin>
Evidence: <one line>
Lesson: <imperative, one or two lines>
Status: pending
```

The tool is the skill folder name of the Dolan AI tool the lesson would change. An older entry filed under `aar` is read as `capture-lesson`. A rule for every tool uses the tool name `standards`. A lesson for a tool this install does not carry goes under `standards`, `-> plugin`, and its Lesson line names the tool that should exist. Status is `pending`, `approved YYYY-MM-DD`, or `rejected YYYY-MM-DD, <reason>`, written by `inspect`.

Header for a new queue file:

```
# Learnings queue

Lessons captured by capture-lesson and debrief, waiting for inspect. Nothing here changes a tool until a person approves it.
```

## Example

On a subject outside this tool, for form only:

```
## 2026-11-02  study-guide  high  -> overrides
Evidence: the user said "my bread book gives oven heat in Fahrenheit, you changed it to Celsius" and put every temperature back
Lesson: Keep the source's units. Never convert a measurement the source states.
Status: pending
```

## Rules

- Evidence first. A lesson with no account of what happened is an opinion, and `inspect` rejects it. When the user gives no evidence, ask for it.
- No other person's name, contact details, or account or ID numbers in the evidence line. Refer to people by role ("the reader," "the teacher," "the editor") or by the working label. The checker catches common forms only: ID and account numbers, contact details, a titled name, a two word name beside a role word, and every name in the `--names` file. The user reads the rest.
- One lesson per entry. Two things learned are two entries.
- A lesson that would soften, skip, or remove a check, a gate, or a reviewer, or reduce sourcing, is recorded at confidence low, with one line saying `inspect` rejects such lessons on sight. The user may still want the record.
- The queue is working state. It carries no assisted work label, whatever the `Label assisted work` line says.
- The tool never edits anything but the queue and its `_archive` copy.

## Scripts

Both live in this skill's folder, not the working folder. Call them by that path.

- `scripts/lesson_check.py <queue> [--names <file>]`: every entry has the heading and the three fields once each in order, a tool name that matches a skill folder or `standards`, a confidence, a destination, a dated status, nonempty evidence, and no blocked content. Prints the pending count and the oldest pending date. Exit 1 on a malformed entry.
- `scripts/archive_queue.py <queue>`: copies the queue to `_archive/LEARNINGS (DD Mon YY).md` before an edit. The queue sits at the top of the folder, where `_build/save_product.py` saves nothing, so this is its save gate.
