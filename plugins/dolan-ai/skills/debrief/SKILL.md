---
name: debrief
description: >
  Runs the end of chat debrief: sweeps the whole conversation for every correction, rejected or
  redone product, and instruction the user had to repeat, turns each into a lesson with the user's
  own words as evidence, sorts it to where it belongs (the plugin, the user's overrides, or the
  user's rules file), writes only what the user approves, and lists every file the chat produced
  with its saved path. Use when the user says "debrief", "wrap up this chat", "what did we learn",
  "lessons from this chat", or is closing a chat in which they corrected Claude.
metadata:
  version: "0.2.0"
---

# Debrief (end of chat)

A correction made in a chat dies in that chat unless it is written where the next session reads it. `aar` writes one lesson when the user asks for it. `debrief` sweeps the whole chat once, at the end, while the evidence is still on the screen. It follows the four questions of an after action review: what was supposed to happen, what happened, why, and what to keep or change. It never edits a tool.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Read first, every time

1. `Overrides/debrief.md` in the working folder, if it exists. The user's way wins. Say in one line what it changed.
2. `Reference/Exemplars/debrief/`, if it has files. The user's own approved debriefs come before the example below. Read them for form, never for content.
3. The rules file (CLAUDE.md). Take the queue path from its `Lessons queue` line. The default is `LEARNINGS.md` at the top of the working folder. If the file does not exist, create it with the header below.
4. The rules file's AI policy line, before any school or employer material from the chat goes into the queue (standard 13). Evidence quotes the user's words. Where the policy forbids putting that material into an AI service, describe the correction in general terms and quote none of the material.

## Workflow

```
Debrief:
- [ ] 1. Sweep the chat from the first message to the last for the signals below. Quote the user's words. Never paraphrase them.
- [ ] 2. For each signal, one line each: what was supposed to happen, what happened, why.
- [ ] 3. Check whether it is already recorded: the rules file, the queue, Overrides/<tool>.md, and the tool's own SKILL.md. Recorded and broken again is a Repeat (see Repeats).
- [ ] 4. Sort each lesson to a bin and a destination (table below).
- [ ] 5. Show the debrief table. The user approves, edits, or strikes each row in one reply. Nothing is written before that reply.
- [ ] 6. Queue rows: python3 <this skill's folder>/../aar/scripts/archive_queue.py <queue path> (standard 1), then append the approved entries in the fixed format.
- [ ] 7. Rules file rows: show the exact diff and stop. Write nothing until the user says yes to that diff. On yes, run python3 <this skill's folder>/../rules-file/scripts/archive_rules.py <rules file>, write exactly the approved diff, and bump the Updated and Canary lines.
- [ ] 8. python3 <this skill's folder>/../aar/scripts/lesson_check.py <queue path> exits 0.
- [ ] 9. Files: list every file this chat created or changed with its path on disk. Search INDEX.md first for each one (standard 11), and the folder only on no hit. Anything that exists only in the chat is listed as "NOT SAVED to your computer: <file>" (standard 1).
- [ ] 10. Queue status in one line: the pending count and the oldest pending date from lesson_check. If five or more are pending or the oldest is more than seven days old, say: run inspect.
```

## Signals

Count as a signal:

- A direct correction: "no," "that is wrong," "not what I asked," a fact the user fixed.
- A product or section the user rejected, struck, or asked to redo.
- An instruction the user had to give a second time. This is the most important signal: the rule existed and did not fire.
- An edit the user made to a draft. Compare what they changed.
- A reviewer or gate catch that would otherwise have shipped.
- A question that exposed a gap ("where did that number come from?").
- A stated preference about format or process that applies beyond this task.

Not a signal: a requirement that belongs to this task only, or the user choosing between options they were offered.

Keeps: at most three things the user said worked, one row each. A keep goes in the Pattern bin, `-> exemplar`, naming the product that worked. It is written only when the user approves the row.

## Bins and destinations

| Bin | Test | Destination |
|---|---|---|
| Plugin | True for anyone using this tool | Queue entry `-> plugin`, which `inspect` turns into a file in Proposals/ for the user to send on |
| Yours | True for this user's reader, team, school, or employer | Queue entry `-> overrides`, which `inspect` applies to Overrides/<tool>.md |
| Pattern | An approved product to copy, or a keep | Queue entry `-> exemplar` |
| Personal | How this user wants Claude to work on any task | The rules file, under "How I want drafts written" or "Never", shown as a diff |
| This task only | Will not recur | Nothing written. Say so in the table |

The tool name in a queue heading is the skill folder name of the Dolan AI tool the lesson would change. A rule for every tool uses the tool name `standards`. A lesson for a tool this install does not carry goes under `standards`, `-> plugin`, and its Lesson line names the tool that should exist.

## Repeats

A lesson already in Overrides/<tool>.md, the rules file, or the queue that the chat broke again is a Repeat, not a new lesson. A Repeat goes in the Plugin bin, `-> plugin`, at confidence high. Its Lesson line names the mechanism that would make it fire (a checker line, a gate, a reviewer question, or a line in the tool's Before you draft block). The table's Already recorded column names where it was recorded.

## The debrief table

| # | Your words | Lesson | Bin and destination | Already recorded? | Confidence |
|---|---|---|---|---|---|

Confidence: high for a never or always from a direct correction and for every Repeat, medium for a pattern that worked, low for an observation to watch.

## Example

One row, on a subject outside this tool, for form only:

| # | Your words | Lesson | Bin and destination | Already recorded? | Confidence |
|---|---|---|---|---|---|
| 1 | "And again, nothing that is not in my notes." | Fail any card step with no match in the source notes | Plugin, `-> plugin` for print-card (a Repeat) | Yes, Overrides/print-card.md | high |

## Queue entry format

```
## YYYY-MM-DD  <tool>  <high | medium | low>  -> <plugin | overrides | exemplar>
Evidence: <the user's words, short, and what they corrected>
Lesson: <imperative, one or two lines>
Status: pending
```

Header for a new queue file:

```
# Learnings queue

Lessons captured by aar and debrief, waiting for inspect. Nothing here changes a tool until a person approves it.
```

## Rules

- Only the user's corrections and confirmations become lessons. Claude's own improvement ideas are not lessons unless the user adopts them in the chat.
- Evidence quotes the user. No other person's name or identifier. Refer to people by role or by the working label. The checker scans.
- One lesson per row and per entry.
- A lesson that would soften a gate, reduce sourcing, or suppress a reviewer is recorded at confidence low. `inspect` rejects it on sight.
- Never edit a plugin file. Plugin lessons wait in the queue. `inspect` turns approved ones into a file in Proposals/ that the user sends on.
- Claude's automatic memory is not a destination. It does not reach the plugin, the rules file, or anyone else.
- The queue is working state. It carries no assisted work label, whatever the `Label assisted work` line says.
- A chat with no signals: say so in one line, list the files, give the queue status, done.
