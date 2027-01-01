---
name: debrief
description: >
  Use when the user's whole message is "debrief", or they say "wrap up this chat", "wrap up this project",
  "what did we learn", "remember that", "lesson learned", or "that came back with edits". Turns corrections and
  repeated work into changes to the rules file, memory, and their own skills. Writes only what they approve.
metadata:
  version: "0.6.0"
---

# Debrief (end of chat or project)

A correction dies with its chat unless it is written where the next chat reads it. Go through this chat once, find what is worth keeping, and suggest the exact words and the place for each. Write only what the user approves.

The user says one word, or says yes to the debrief offer. Start the sweep at once, with no question first.

**One lesson only.** When the user says "remember that", "lesson learned", or "that came back with edits", or tells how one product turned out, read `references/one-lesson.md` and save that lesson. Do not sweep the chat.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Read first

- `Overrides/debrief.md`, if it is there. Say in one line what it changed. A debrief the user approved before, in `Reference/Exemplars/debrief/`, shows the form they like.
- The rules file from disk, with its AI policy line (standard 13) and its `Lessons queue` line. The queue's default is `LEARNINGS.md` at the top of the working folder.
- What is already recorded: memory, the queue, `Overrides/<tool>.md`, and the user's own skills in `02 Projects/My skills`.

## What counts

- A correction, a redo, or an edit the user made to a draft.
- An instruction given a second time. It is the most important signal. When it was already in the rules file or an override and did not fire, a second copy will not help: add a check that would catch it, at high.
- A mistake Claude made and the user caught. It becomes a check inside the format or rule where it would happen again ("match each line to the notes: day, time, place").
- A preference that reaches past this task, a decision, or a lasting fact the user stated.
- A task the user repeats: they said so, or the chat or the folder shows it done twice.
- Something the user said worked, when they mean to use it again.

Not worth keeping: a choice that belongs to this task only, Claude's own ideas, and anything inferred about the user. A lesson that would skip a check or cut sourcing is not suggested. The Security block is never softened.

## Where each one goes

One thing goes to one place.

| What it is | Where |
|---|---|
| How the user wants any task done | The rules file. Change the line already there. Never add a second line that disagrees with it |
| A task the user repeats | A saved format, below |
| One Dolan AI tool, for this user's reader or team | The queue, `-> overrides`. `inspect` applies it |
| A product to copy next time | The queue, `-> exemplar` |
| True for anyone using the tool | The queue, `-> plugin`. Never edit a plugin file. `inspect` writes it up in `Proposals/` |
| A lasting fact or decision, not an instruction | Memory, when this session can write to it. With none, say "NOT SAVED to memory" and give one line to paste that starts "Remember that" |

**Never written anywhere:** a password, an ID number, health, family, money, legal or disciplinary matters, or another person's name or story. People are named by role or the working label. Say in one line that it was left out, without repeating it. When a file from this chat still holds it, say which file.

**A saved format** is the whole task in one file a later chat can follow, written now from this chat, not a stub or a plan. Save it as `02 Projects/My skills/<name>/SKILL.md`:

- Front matter with `name` and a `description` of 330 characters at most that opens with the user's own words for the task. Then 400 words at most.
- What to ask for, each step the user gave with its limits, the exact layout with every column or part, the checks before it goes out, and the reader.
- Everything needed to use it. Every part the user named has a place in the layout. Test it in your head on next week's version: where a column or a fact is missing, fill what the chat shows, mark the rest `[ASK: ...]`, and raise it as a question. No names, no private details, no old dates or counts.
- It works with Dolan AI turned off. When a Dolan AI tool already makes the same thing, write an `-> overrides` line for that tool in its place, and say why.
- Add one line to the rules file that points to it: "For <the request>, follow 02 Projects/My skills/<name>/SKILL.md." It works from this folder at once. To use it in every chat, the user adds the file as a skill in the Claude app's settings.
- A skill the user already built gets a change to that file, old and new shown. Copy the old file to `_archive` beside it first.

## First reply: the suggestions

A numbered list, most useful first, seven at most. Each has:

- **The user's words,** quoted exactly, and what was wrong.
- **The change,** word for word: old line and new line, or the queue entry. For a new format, show its layout and its checks, and say the rest of the file only says when to use it and what to ask for.
- **Where** it goes.

Then, in a line or two each: what was left out, any question a format still needs answered, and any slip still live in something already sent or saved, such as a wrong date. List each file this chat made with its path, from INDEX.md first (standard 11). One that exists only in the chat is "NOT SAVED to your computer" (standard 1).

Nothing is written before the user answers. End with: "Which of these would you like me to make? Reply with the numbers, 'all', or the change you want." No working folder: show the list with the text to keep, marked "NOT SAVED to your computer".

Nothing worth keeping: say so in one line, list the files, and stop.

## After the yes

One yes covers each item exactly as shown. A change the user makes goes in as they said it.

1. **Rules file:** `python3 <this skill's folder>/../start/scripts/archive_rules.py <rules file>` first, then the approved lines, the Updated line, and the Canary line if there is one. With no rules file, offer to build one with `start` and carry the lines into it.
2. **Queue:** `python3 <this skill's folder>/scripts/archive_queue.py <queue>` when it exists, add the entries, then `python3 <this skill's folder>/scripts/lesson_check.py <queue>` until it exits 0. A lesson already pending there gets this chat's evidence added to its Evidence line, not a second entry. The queue carries no `Label assisted work` line.
3. **Formats and memory.** Read each back before calling it saved.

```
## YYYY-MM-DD  <tool, or standards for every tool>  <high | medium | low>  -> <overrides | exemplar | plugin>
Evidence: <the user's words, and what they corrected>
Lesson: <an instruction, one or two lines>
Status: pending
```

A new queue file starts with `# Learnings queue`, a blank line, and "Lessons captured by debrief, waiting for inspect. Nothing here changes a tool until a person approves it."

**Reply:** what was saved and where, one line each, and what to type next time to use a new format. When queue entries were added, say those tools change only after `inspect` runs, and offer to run it now. Say so too when five or more are pending or the oldest is over a week old. An item the user skips is dropped for good.

## Example

One item, for form only:

> **2. Check the oven temperature against the recipe card.** You said "that says 350, the card says 325." I copied it wrong. **Add to** `02 Projects/My skills/bake-sale-label/SKILL.md`, under Checks: "Read each temperature and time back against the recipe card before the label prints."
