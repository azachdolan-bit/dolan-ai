---
name: inspect
description: >
  Reviews the user's LEARNINGS.md queue and turns approved lessons into changes where they belong:
  lines in the tool's Overrides file for the user's own way, a pattern in Reference/Exemplars, or a
  written change proposal in Proposals for a lesson about the plugin itself, one lesson and one
  decision at a time, with the tool's checks run before anything changes. Use when the user says
  "review the lessons", "apply what we learned", "inspect the queue", "update my overrides", or at
  the end of a week with pending lessons.
metadata:
  version: "0.2.0"
---

# Inspect (apply lessons)

`aar` and `debrief` write lessons. This tool applies them, one at a time, with the user's approval on each, to the place the lesson named. Nothing changes without a yes. Nothing in the plugin changes at all from here. A plugin lesson becomes a proposal file the user sends on, because the installed plugin is replaced on update and any edit to it would be lost.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Read first, every time

1. `Overrides/inspect.md` in the working folder, if it exists. The user's way wins. Say in one line what it changed.
2. `Reference/Exemplars/inspect/`, if it has files. The user's own approved proposals come before the example below. Read them for form, never for content.
3. The rules file's `Lessons queue` line for the queue path. The default is `LEARNINGS.md` at the top of the working folder. A missing or empty queue: say in one line that nothing is pending, and stop.
4. Before a proposal is written, search `INDEX.md` (or `python3 _build/make_index.py --find <tool>`) for an existing proposal for the same tool in Proposals/ (standard 11). Name each one found and ask whether to add to it or write a new one.
5. The rules file's AI policy line, before a proposal is written (standard 13). A proposal leaves the folder. It carries no school or employer material the policy does not permit and no other person's name.
6. The rules file's `Label assisted work` line. When it says yes, the proposal carries "Drafted with AI assistance (Dolan AI). The author owns the words." at the top. "Ask me each time" means ask before each product, and the answer covers that product only. With no such line, ask once, show the new `Label assisted work:` line as a diff, and on the user's yes run python3 <this skill's folder>/../rules-file/scripts/archive_rules.py <rules file> and record the answer there.

## Workflow

```
Inspect the queue:
- [ ] 1. python3 <this skill's folder>/../aar/scripts/lesson_check.py <queue path> exits 0. A failure is fixed with the user before anything else.
- [ ] 2. Before any status changes, rejections included: python3 <this skill's folder>/../aar/scripts/archive_queue.py <queue path> (standard 1)
- [ ] 3. Pending lessons listed, newest first, with evidence and destination
- [ ] 4. For each: reject on sight, with the reason, a lesson that softens a check, reduces sourcing, or suppresses a reviewer, a lesson whose evidence is empty or contradicts the lesson, and a lesson scoped to a single task. Status: rejected <date>, <reason>. Otherwise ask approve, defer, or reject
- [ ] 5. Approved overrides lesson: python3 <this skill's folder>/scripts/apply_lesson.py <queue path> <date> <tool> --overrides Overrides --out "00 Inbox/<tool>.md" writes the new file. It stops when the tool matches no skill folder in the plugin: ask the user which tool. Then python3 _build/save_product.py "00 Inbox/<tool>.md" "Overrides" --move. Status: approved <date>
- [ ] 6. Approved exemplar lesson: ask for the approved product if it is not on disk, then run add-exemplar on it. The pattern lands in Reference/Exemplars/<tool>/. Status: approved <date>
- [ ] 7. Approved plugin lesson: build the proposal in 00 Inbox, then python3 _build/save_product.py "00 Inbox/<date> <tool>.md" "Proposals" --move. Status: approved <date>, proposal filed
- [ ] 8. If an override changed, run that tool's checker on the last product in its folder: python3 <that tool's folder>/scripts/<checker>.py <product>. Report anything that now fails
- [ ] 9. Summary: what changed with each path, what was deferred, what was rejected and why
```

**Saving without the save script.** Where the working folder has no `_build/save_product.py`, move the older `Overrides/<tool>.md` or proposal to `_archive` in its folder with its version and date appended, then write the new file under its plain name.

## Rules

- One lesson, one decision, one change. No batch approvals.
- A deferred lesson stays pending.
- The user's overrides are theirs. An approved lesson is written as `- <date>: <lesson>` under `## Lessons`, the heading created when it is absent. A missing Overrides/<tool>.md starts from an empty file. Nothing already there is rewritten.
- When a lesson contradicts an existing override line, show both and ask. Do not pick.
- A rejected lesson stays in the queue with its reason. The queue is a record, not a to do list.
- Never edit a file under the plugin. Proposals only.
- Override lines and the queue are working state and carry no label. The proposal is the one file that leaves the folder.

## The proposal file

`Proposals/<date> <tool>.md`, the date as YYYY-MM-DD. The user sends it on to the address in `FEEDBACK.md` at the root of this plugin (`../../FEEDBACK.md` from this skill's folder). Where that file names no address yet, the proposal stays in Proposals. Nothing more happens to it here.

```
# Proposal: <tool>, <date>
Lesson: <the instruction>
Evidence: <one line, no names>
Change: <the file in the plugin and the exact wording to add or replace>
Eval: <a case that would prove it: the request, and the behavior expected>
From: <the user's working label, never a name unless they choose to sign it>
```

## Example

On a subject outside this tool, for form only:

```
# Proposal: quiz-builder, 2026-11-29
Lesson: Fail the deck when an answer has no match in the body of the section that tests it.
Evidence: the reviewer caught two library hours answers that were not in the handout
Change: skills/quiz-builder/SKILL.md, workflow, add "Every answer is matched against its section body before the deck is built."
Eval: Request: build a quiz from a handout with one answer missing from its section. Expected: the build fails and names that question.
From: <PERSON>
```

## Script

`scripts/apply_lesson.py` lives in this skill's folder, not the working folder. It finds the one pending overrides entry for the date and tool, reads `Overrides/<tool>.md` or starts from an empty file, adds the lesson under `## Lessons`, and writes the result to `--out`. It never writes the Overrides file itself.
