---
name: debrief
description: >
  Use when the user's whole message is "debrief", or the user says "wrap up this chat", "wrap up this
  project", "that's a wrap", or "what did we learn". Sweeps the chat for corrections and repeated work,
  then suggests changes to the rules file, memory, and the user's own skill library. Writes only what the
  user approves.
metadata:
  version: "0.4.1"
---

# Debrief (end of chat or project)

A correction made in a chat dies in that chat unless it is written where the next session reads it. `capture-lesson` writes one lesson when the user asks for it. `debrief` sweeps the whole chat once, at the end, while the evidence is still on the screen, and suggests where each thing learned should live: the rules file, memory, a personal skill, or a lesson for a Dolan AI tool. It follows the four questions of an after action review: what was supposed to happen, what happened, why, and what to keep or change. It never edits a tool.

The user says one word, or says yes to the offer every tool makes at the finish (the debrief offer in `STANDARDS.md`). Start the sweep at once. Ask nothing before the suggestions are on the screen. The suggestions are not a product. Where the rules file has no current disclaimer acknowledgment, show the disclaimer after the user approves rows and before anything is written.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Read first, every time

1. `Overrides/debrief.md` in the working folder, if it exists. The user's way wins. Say in one line what it changed.
2. `Reference/Exemplars/debrief/`, if it has files. The user's own approved debriefs come before the example below. Read them for form, never for content.
3. The rules file (CLAUDE.md), from disk. Take the queue path from its `Lessons queue` line. The default is `LEARNINGS.md` at the top of the working folder. If the file does not exist, create it with the header below when the first queue row is approved.
4. The rules file's AI policy line, before any school or employer material from the chat goes into the queue, a memory, or a skill (standard 13). Evidence quotes the user's words. Where the policy forbids putting that material into an AI service, describe the correction in general terms and quote none of the material.
5. The memory this session can read, and the user's own skills: the skills this session lists and the `02 Projects/My skills` folder.

A practice chat run from a `drill-builder` file ends with that drill's own scoring, not this tool. A write up of an event goes to `after-action`.

With no working folder connected, run the sweep anyway and show the suggestions. The rules file, queue, and skill rows then carry "NOT SAVED to your computer" with the text to keep (standard 1).

## Workflow

```
Debrief:
- [ ] 1. Sweep the chat from the first message to the last for the signals below. Quote the user's words. Never paraphrase them. When the project ran over more than one chat, say in one line that this sweep sees only this chat, and read the project's pending entries in the queue.
- [ ] 2. For each signal, work out what was supposed to happen, what happened, and why. This is working thought, not part of the reply.
- [ ] 3. Check whether it is already recorded: the rules file, memory, the queue, Overrides/<tool>.md, the tool's own SKILL.md, and the user's own skills. Recorded and broken again is a Repeat (see Repeats).
- [ ] 4. Sort each one to a bin and a destination (table below).
- [ ] 5. Show the suggestions: the table, then the exact wording of every change, in one reply. The user approves by number, edits, or strikes each row. Nothing is written before that reply.
- [ ] 6. Queue rows: python3 <this skill's folder>/../capture-lesson/scripts/archive_queue.py <queue path> (standard 1), then append the approved entries in the fixed format.
- [ ] 7. Rules file rows: python3 <this skill's folder>/../rules-file/scripts/archive_rules.py <rules file>, then write exactly the approved diff, and change the Updated line (and the Canary line, if the file has one).
- [ ] 8. Memory rows, then skill rows, as their sections below say.
- [ ] 9. python3 <this skill's folder>/../capture-lesson/scripts/lesson_check.py <queue path> exits 0, when a queue file exists.
- [ ] 10. Report: one line per approved row with where it was saved, then the files and the queue status below.
```

**Files.** In the suggestions reply, list every file this chat created or changed with its path on disk. Search INDEX.md first for each one (standard 11), and the folder only on no hit. Anything that exists only in the chat is listed as "NOT SAVED to your computer: <file>" (standard 1).

**Queue status.** In the report, or under the files when there is nothing to suggest. With no queue file, leave it out. One line: the pending count and the oldest pending date from lesson_check. If five or more are pending or the oldest is more than seven days old, say: run inspect. When an `-> overrides` row was just approved, offer to run `inspect` now, because the tool does not change until it runs.

## Signals

Count as a signal:

- A direct correction: "no," "that is wrong," "not what I asked," a fact the user fixed.
- A product or section the user rejected, struck, or asked to redo.
- An instruction the user had to give a second time. This is the most important signal: the rule existed and did not fire.
- An edit the user made to a draft. Compare what they changed.
- A reviewer or gate catch that would otherwise have shipped.
- A question that exposed a gap ("where did that number come from?").
- A stated preference about format or process that applies beyond this task.
- A lasting fact the user stated or a decision they made that a later chat will need.
- A rule or a memory the user said is out of date.
- A task the user said they repeat, or explained from the beginning as they have before.

Not a signal: a requirement that belongs to this task only, or the user choosing between options they were offered.

Keeps: at most three things the user said worked, one row each. A keep goes in the Pattern bin, `-> exemplar`, naming the product that worked. A bare "good" or "great" that closes a correction is not a keep. It is written only when the user approves the row.

## Bins and destinations

| Bin | Test | Destination |
|---|---|---|
| Personal | How this user wants Claude to work on any task | The rules file, under "How I want drafts written" or "Never", shown as a diff |
| Memory | A fact about the user's work that stays true after this chat, not an instruction | The memory this session can write to |
| Skill | A task the user repeats, or a fix to a skill the user built | The user's own skill library, through `build-a-skill` |
| Yours | True for this user's reader, team, school, or employer, in one Dolan AI tool | Queue entry `-> overrides`, which `inspect` applies to Overrides/<tool>.md |
| Pattern | An approved product to copy, or a keep | Queue entry `-> exemplar` |
| Plugin | True for anyone using this tool | Queue entry `-> plugin`, which `inspect` turns into a file in Proposals/ for the user to send on |
| This task only | Will not recur | Nothing written. Say so under the table |

An instruction goes to the rules file. A fact goes to memory. A sequence of steps goes to a skill. One thing learned goes to one place.

The tool name in a queue heading is the skill folder name of the Dolan AI tool the lesson would change. A rule for every tool uses the tool name `standards`. A lesson for a tool this install does not carry goes under `standards`, `-> plugin`, and its Lesson line names the tool that should exist.

## Rules file rows

- The row carries the exact diff, the old line when there is one and the new line. One yes covers the row exactly as shown. An edit by the user is shown again before it is written.
- A rule the chat proved out of date is changed in place. Never add a second line that contradicts the first.
- The Security block is never softened. The file stays under 150 lines.
- With no rules file in the folder, offer `rules-file` and carry the approved lines into it.

## Memory rows

- At most three. Only a fact the user stated or a decision the user made, never one inferred about the user.
- Never a password, an account or ID number, health, money, or legal details, any other person's name or details, or material the AI policy line keeps out. Never a fact the rules file or a saved product already carries.
- A fact memory already holds gets no row. When the chat proved a memory wrong, the row shows the old line and the new line, and the old one is replaced.
- Write it where this session keeps memory: the memory folder this session's instructions name, in the format they give, or the memory tool this session carries. Confirm it was written before calling it saved.
- With neither, say "NOT SAVED to memory" and give one line for the user to paste into a new message, starting with "Remember that".

## Skill rows

- At most two. The chat has to show the task repeats: the user said so, the chat did it twice, INDEX.md lists earlier ones, or the user pasted standing instructions for it. One time through is not a skill, however many steps it took.
- Check what exists first. Compare the task with each Dolan AI tool and each of the user's own skills by what it makes, not only by its words. Then sort it, and say which it is in the row:
  - **Dolan AI already does the task.** No skill. Two skills for one task make Claude guess. The user's way becomes an `-> overrides` row for that tool.
  - **A skill the user already built does it.** A change to that skill, with the old line and the new line of its SKILL.md.
  - **Only adds to a Dolan AI tool.** Never a skill of its own. It would be half a skill, and it would break when Dolan AI is turned off. It becomes an `-> overrides` row, or a `-> plugin` row when others would want it. Add one line: the user can ask for a complete skill instead, one that does the whole task without Dolan AI.
  - **A different task.** A new skill, complete on its own. It carries every step and works with Dolan AI turned off.
- When one of the user's own skills and a Dolan AI tool both answered the same request in this chat, say so in a row. Offer new trigger words for the user's skill, or retiring it. The user decides.
- A new skill's row says: its name, what it makes, the words that start it (the user's own phrases from the chat), the steps the user gave with their limits and numbers, and the evidence that it repeats. Plan it to fit: a description of 330 characters that opens with those words, and instructions of 400 words.
- On yes, run `build-a-skill` with the row as its hand over. It asks only what the chat did not answer, tests the skill, and saves it.
- On "later", run python3 <this skill's folder>/../build-a-skill/scripts/new_skill.py evals <skill-name> "<what it makes>" --out "00 Inbox", write this chat in as the first case, and tell the user to say "build the <skill-name> skill" in a new chat.
- The skill is the user's. It lives in `02 Projects/My skills` and in their own Claude, beside the plugin. A plugin update never touches it.

## Repeats

A lesson already in Overrides/<tool>.md, the rules file, or the queue that the chat broke again is a Repeat, not a new lesson. A Repeat goes in the Plugin bin, `-> plugin`, at confidence high. Its Lesson line names the mechanism that would make it fire (a checker line, a gate, a reviewer question, or a line in the tool's Before you draft block). The table's Already recorded column names where it was recorded.

An instruction the user gave twice that was never recorded is not a Repeat. It goes to its own bin at confidence high, and the column says it was never saved.

## The suggestions

| # | Your words | Suggested change | Bin and destination | Already recorded? | Confidence |
|---|---|---|---|---|---|

Order the rows: rules file, memory, skills, then queue rows. Number them once, across the whole table.

Confidence: high for a direct correction and for every Repeat, medium for a pattern that worked, a skill to build, or a step the user asked to make permanent, low for an observation to watch.

Under the table, in this order:

1. **Exact wording**, by row number: the rules file diff, the memory as it will read, the skill as described above, the queue entry. For a skill idea that became a preference, add one line on why it is not a skill, and one saying the tool starts doing it after `inspect` runs.
2. **This task only**, one line naming what was left out. Leave out any mention of a private matter or another person, and any guess of Claude's own.
3. **Files**, with paths.
4. The ask, last: "Which of these would you like me to make? Reply with the numbers, 'all', or the change you want to a row."

## Example

One row, on a subject outside this tool, for form only:

| # | Your words | Suggested change | Bin and destination | Already recorded? | Confidence |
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

Lessons captured by capture-lesson and debrief, waiting for inspect. Nothing here changes a tool until a person approves it.
```

## Rules

- Only the user's corrections, confirmations, and stated facts become rows. Claude's own improvement ideas are not lessons unless the user adopts them in the chat. A skill row is the one suggestion Claude may raise, and only on the evidence above.
- Evidence quotes the user. No other person's name or identifier. Refer to people by role or by the working label. The checker scans.
- One lesson per row and per entry.
- A lesson that would soften a gate, reduce sourcing, or suppress a reviewer is recorded at confidence low. `inspect` rejects it on sight.
- Never edit a plugin file. Plugin lessons wait in the queue. `inspect` turns approved ones into a file in Proposals/ that the user sends on.
- The queue is working state. It carries no assisted work label, whatever the `Label assisted work` line says.
- A row the user skips is dropped. Do not raise it again in this chat.
- A chat with no signals: say so in one line, list the files, give the queue status, done.
