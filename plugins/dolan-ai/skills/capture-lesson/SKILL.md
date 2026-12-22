---
name: capture-lesson
description: >
  Use when the user says "remember that", "capture that", "lesson learned", "that came back with edits",
  or tells how a Dolan AI product turned out. Saves one lesson, evidence first, to the user's LEARNINGS.md
  queue. For a report on an event, use after-action. For a whole chat, use debrief.
metadata:
  version: "0.4.0"
---

# Capture a lesson

Write what the user learned into the lessons queue, so a later session can use it. This tool never edits anything but the queue. `inspect` applies a lesson, and only on the user's yes.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Read first

- `Overrides/capture-lesson.md`, if it is there. Say in one line what it changed. (This tool was `aar` before 0.7.1: read `Overrides/aar.md` when only that one exists.) A lesson the user approved before, in `Reference/Exemplars/capture-lesson/` or `Reference/Exemplars/aar/`, shows the form they like.
- The rules file: its `Lessons queue` line, if it has one, for the path. The default is `LEARNINGS.md` at the top of the working folder. Its AI policy line too, before school or employer material is quoted (standard 13).
- `INDEX.md`, the queue, `Overrides/<tool>.md`, and the rules file, for the same lesson (standard 11).

## Write it

1. **Only what should change later work.** Leave out a request for this one product, a joke, and a passing opinion or idea the user does not say they agree with. Name what you left out in one line, so the user can put it back. When in doubt, leave it out.
2. **One entry per lesson.** Three corrections are three entries. With no account of what happened, ask for it. A lesson without evidence gets rejected later.
3. **The same lesson again is not a new entry.**
   - Still pending in the queue: keep that one entry. Add `Again YYYY-MM-DD: <what happened>` to the end of its Evidence line, raise it to high, and leave its words as they were unless the user changes them.
   - Already in the rules file or an override, and it happened anyway: write one entry at high whose Lesson line is a check that would catch it ("Before a memo goes out, confirm the ask is in the first paragraph").
4. **Quote the user's words** as evidence. Refer to people by role or by the working label, with no name, contact detail, or ID number.
5. **The lesson is an instruction** in one or two lines, the way a rule would read. Keep it as wide or as narrow as what the user said.

```
## YYYY-MM-DD  <tool>  <high | medium | low>  -> <overrides | exemplar | plugin>
Evidence: <one line>
Lesson: <one or two lines>
Status: pending
```

- **Tool:** the skill folder name the lesson would change. A rule for every tool goes under `standards`. A lesson for a tool this install does not carry goes under `standards`, `-> plugin`, and names the tool that should exist.
- **Confidence:** high for a direct correction, medium for a pattern that worked, low for something to watch. A lesson that would skip a check or cut sourcing is low, and say that `inspect` will reject it.
- **Destination:** overrides for how this user's reader or team wants it, exemplar for an approved product to copy, plugin for something true for anyone.
- The queue carries no `Label assisted work` line.

A new queue file starts with:

```
# Learnings queue

Lessons captured by capture-lesson and debrief, waiting for inspect. Nothing here changes a tool until a person approves it.
```

Before the edit, run `python3 <this skill's folder>/scripts/archive_queue.py <queue>` when the queue already exists (standard 1). After it, run `python3 <this skill's folder>/scripts/lesson_check.py <queue> [--names <file>]` and fix what it names. The name check catches common forms only, so the user reads the rest.

## Example

```
## 2026-11-02  study-guide  high  -> overrides
Evidence: the user said "you changed my oven heat to Celsius" and put it back. Again 2026-11-09: two more temperatures converted
Lesson: Keep the source's units. Never convert a measurement the source states.
Status: pending
```

## Reply

Short: each lesson word for word, which one was a repeat, what you left out, and any older lesson still waiting, by date. Then: "Nothing changes until you approve these. Say 'review the lessons' to go through them."
