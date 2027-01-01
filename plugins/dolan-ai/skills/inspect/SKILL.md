---
name: inspect
description: >
  Use when the user says "review the lessons", "apply what we learned", "inspect the queue", or "update my
  overrides". Goes through the lessons waiting in LEARNINGS.md one at a time and applies only the ones the
  user approves.
metadata:
  version: "0.4.0"
---

# Inspect (apply lessons)

Go through the lessons waiting in the queue with the user, and put each one they approve where a later chat will read it. Nothing changes without a yes. Never edit a file under the plugin, because an update replaces it.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Read first

- `Overrides/inspect.md`, if it is there. Say in one line what it changed. A proposal the user approved before, in `Reference/Exemplars/inspect/`, shows the form they like.
- The queue: the path on the rules file's `Lessons queue` line, or `LEARNINGS.md` at the top of the working folder. Nothing pending: say so in one line and stop.
- The rules file and `Overrides/<tool>.md` for each tool named, so a lesson that repeats or contradicts a rule is caught now.

## First reply: every lesson with a recommendation

Run `python3 <this skill's folder>/../debrief/scripts/lesson_check.py <queue>` and fix a broken entry with the user first. Then show one numbered list, newest first. Each item has the lesson, its evidence in a few words, your recommendation, and **the exact line that would be written and where**.

- **Approve** when the evidence supports it as written.
- **Approve with a change** when the evidence is narrower or wider than the lesson. Show both wordings. Say when a number or a limit came from the lesson and not from the reader.
- **Reject on sight,** with the reason: a lesson that softens a check, cuts sourcing, or skips a reviewer, one whose evidence is empty or contradicts the lesson, and one scoped to a single task. Offer what would fix the real complaint, when there is one.
- **Wait** when one more example would settle it.
- **A lesson that contradicts a rule already there:** show both and ask, and recommend one merged line that keeps who said what and any exception. Never leave two rules that disagree.

Say only what the files show. Claim nothing about how a tool behaves unless you read it.

End with: "Reply 'go with yours', or give me the numbers to change." No batch approvals beyond what this list shows: one yes covers only the lines on the screen.

## After the answer

1. Before any status changes, rejections included: `python3 <this skill's folder>/../debrief/scripts/archive_queue.py <queue>` (standard 1).
2. **Overrides lesson:** `python3 <this skill's folder>/scripts/apply_lesson.py <queue> <date> <tool> --overrides Overrides --out "00 Inbox/<tool>.md"` adds the line under `## Lessons`, the heading created when it is absent. A missing override file starts from an empty file. It stops when the tool matches no skill folder, or was retired: ask the user which tool. For a merged line, replace the old line with the one the user approved, in place. Save with `python3 _build/save_product.py "00 Inbox/<tool>.md" "Overrides" --move`. With no `_build/save_product.py`, move the older file to `_archive` beside it, dated, and write the new one under its plain name.
3. **Exemplar lesson:** read the approved product and write a one page pattern to `Reference/Exemplars/<tool>/<short name>.md`. Names, contact details, and the old numbers and dates become blanks. It has four parts: why it worked, in the reader's words, the order of the parts with their lengths, the lines worth reusing with blanks in them, and what to check before the next one goes out. Show it before saving. The original does not change.
4. **Plugin lesson:** write a proposal, as below.
5. **Status** in the queue: `approved <date>`, or `rejected <date>, <reason>`. A lesson that waits stays pending. A rejected one stays as the record.

**Reply:** what changed, with the new lines word for word and the file each went to, then what was rejected or left waiting. Offer to run that tool's checker on the last product of that kind.

## The proposal file

For a lesson that is true for anyone. Search `INDEX.md` for one already filed for the same tool (standard 11). It leaves the folder, so read the AI policy line first (standard 13) and keep out names and local details. Build it in `00 Inbox` and save it with `python3 _build/save_product.py "00 Inbox/<date> <tool>.md" "Proposals" --move`, or as `Proposals/<date> <tool>.md` by hand with no save script. The user sends it on to the address in `FEEDBACK.md` at the root of this plugin. When the rules file says `Label assisted work: yes`, its first line is "Drafted with AI assistance (Dolan AI). The author owns the words." With no such line, or "ask me each time", ask once.

```
# Proposal: <tool>, <date>
Lesson: <the instruction>
Evidence: <one line, no names>
Change: <the file in the plugin and the exact wording to add or replace>
Eval: <a request that would prove it, and what should happen>
From: <the user's working label, never a name unless they choose to sign it>
```

## Example

One item of the first reply, for form only:

> **2. study-guide: "Never use a table."** Your teacher said the vocabulary table was hard to read. That is one table, so I would narrow it. **Approve with a change.** Writes to `Overrides/study-guide.md`: "No table for vocabulary. Use a list."
