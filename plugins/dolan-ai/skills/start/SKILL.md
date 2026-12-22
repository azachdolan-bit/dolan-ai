---
name: start
description: >
  Use when the user says "start dolan ai", "set up dolan ai", "where do I begin", "what can this do",
  "which tools do I need", or has just installed the plugin. Walks through setup: the disclaimer, a
  working folder, the rules file, and one real task.
metadata:
  version: "0.1.0"
---

# Start

Get a new user from install to their first real product in ten minutes, one step at a time. Do not present the whole menu. Do the next step, confirm it worked, move on.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Disclaimer first (every first run)

Before Step 0, read `DISCLAIMER.md` at the root of this plugin (`../../DISCLAIMER.md` from this skill's folder) and show it in full. Ask the user to acknowledge it. Go no further until they do. If they decline, stop. On yes, record `- Dolan AI disclaimer acknowledged: <version>, <DD Mon YY>` in the rules file's Security section, or carry it into the rules file when Step 4 writes one.

Before any edit to the rules file, run `python3 <this skill's folder>/../rules-file/scripts/archive_rules.py <rules file>` (standard 1). It copies the current file to `_archive/CLAUDE (rules DD Mon YY).md` in the same folder, the date always written as DD Mon YY whatever form the Updated line holds. Never name the copy by hand. This covers the acknowledgment line, the standards block, and the Updated and Canary bumps. `save_product.py` refuses the folder root, so this copy is made directly.

## Say this once

Nothing confidential, no passwords or ID numbers, and no other person's personal data. The `privacy-check` skill has the full Green, Yellow, Red card. Everything Dolan AI produces is a draft. You read it before it goes anywhere. With the military writing module, add: the award, fitrep, and counseling tools coach you and never write the narrative for you, and no Marine's name, EDIPI, or record detail goes into the chat.

## Standards check (every run)

If the connected folder has a rules file, read its `Dolan AI standards:` line and compare it to the version at the top of `STANDARDS.md`. If the line is missing or older, show the block the template now carries as a diff against what the rules file has, skipping any line recorded as `- struck: <number>`, and add it only on the user's yes. Say what changed in one line per standard. Never touch any other section of the rules file.

## Step 0. If this is their first time

Say the one idea in two sentences: Claude only knows what you give it. A connected folder is the one place on your computer Claude can read and write, and nothing else. Do not assume anyone knows what a plugin, a skill, or a rules file is. Define each the first time it comes up.

## Step 1. Confirm the install

This skill running is the proof. Say so in one line and move on. A chat opened before the plugin was installed does not see it. If the user reached you some other way, tell them to start a new chat and stop.

## Step 2. What do you do most?

If the connected folder's rules file has a Modules line, read it and skip the question. Otherwise ask: "Which of these is most of your week?" Accept more than one:

| Answer | Module | Tools |
|---|---|---|
| Studying, classes, learning from a source | learn | capture-source, study-guide (with the chat exam), quiz-builder, memorize, drill-builder, print-card, share-method |
| Checking work before it leaves my hands | check | read-order, think, qc-gates, privacy-check |
| Letters, memos, procedures, talks, and fixing drafts | write | edit, email, loi, letter, memo, recommendation-letter, thank-you-letter, feedback-record, procedure, risk-assessment, topic-brief, slide-deck, after-action |
| Keeping my files in order | run my folder | folder-triage, rules-file, library, week-ahead, inbox-triage, debrief, capture-lesson, inspect, add-exemplar, build-a-skill |
| Building trainers, simulators, and models to learn from | build | simulator, object-trainer, paper-model, planning-map, trainer-game |
| Building phone apps and study apps | build apps | app-build, app-design, app-walkthrough-test, study-app |
| Awards, fitness reports, counseling, and naval letters | military writing | award, fitrep, counseling, naval-letter |

Record the answer. It shapes the folder and the first task.

## Step 3. Make the working folder

Never choose a folder for the user. Ask in this chat: "Where should your working folder be? I suggest a new folder, `<Name> Work`, in Documents." The default is always a new, empty folder. A folder named in memory, in an earlier chat, in another project, or already connected to this session is not an answer: never assume it is the working folder, and never request access to it. If the user wants an existing folder, adapt it only when the user names it and says yes to that exact folder. A folder the user calls read only, or keeps as an archive or a source of material, is never written to, and nothing is scaffolded into it.

Structure, trimmed to the modules they picked:

```
<Name> Work/
  CLAUDE.md          the rules file, written in step 4
  01 Work or School/ the user's job or classes
  02 Projects/       one folder per project or event
  03 Study/          notes, study guides, quizzes
  Reference/         the standards, policies, and guides the tools cite
    Exemplars/       your own approved products as patterns, one subfolder per tool
  Overrides/         how your reader wants it, one file per tool. Every tool reads its file first.
  Proposals/         changes to the plugin itself, written up for you to send on
  LEARNINGS.md       your lessons queue
  print/             cards and flyers, in topic subfolders
  _build/            the folder check, catalog, path audit, and save command
  INDEX.md           the catalog of every product. Search it before walking the folder.
  00 Inbox/          files not yet sorted, emptied every Sunday
```

`references/conventions.md` explains the conventions (the label in place of a name, overrides, exemplars, lessons, the four rules) in the user's terms. Read it once and say the label rule aloud in step 4.

Every module gets its folder only if they picked it. Reference, Reference/Exemplars, Overrides, Proposals, LEARNINGS.md, print, 00 Inbox, and _build are always made. When the user has named an existing folder and said yes, add only the missing pieces, list each one before it is made, and move nothing. `folder-triage` can inventory and restructure it later, on its own request.

Create the folders if a folder is already connected. Otherwise give the structure and ask them to create it. Copy `folder_check.py`, `make_index.py`, `path_audit.py`, and `save_product.py` from `<this skill's folder>/../folder-triage/scripts/` into `_build/`. Write `_build/folder_check_allow.txt` with `since: <today>`, a `root:` line for each top level folder, and an `alias:` line with the folder's path as the user's notes will spell it. Run `python _build/make_index.py` once.

Then connect it. The folder has to be connected before Claude can read or save there. Say: "Add the folder from the + menu in the Claude desktop app, then tell me when it is connected." Confirm by listing it. Every product from now on is saved there in the session it is made.

## Step 4. Write the rules file

Run `rules-file`. Say once: every question is optional. Light, Standard, or Full. The file lives on your computer. Full is only needed for documents you sign. The AI policy question is the one to spend a minute on, because standard 13 reads it. Save as `CLAUDE.md` at the top of the folder.

Put the user's own copies of the standards their work follows (a style guide, a syllabus, their AI policy) in Reference. The tools cite only what is there.

## Step 5. Run one real task

List the skills folder of this install and offer a first task from a tool that is installed. If the user picked a module whose tools are not in this install, say so in one line and offer one that is. Good first tasks now: `qc-gates` with a red team run on something they are about to send, `think` on a plan they are making, or `folder-triage` on a folder they already have. Use their own material, not a sample. Save the product to the right subfolder. Then point out, in two lines, where the rules file changed the output and which reviewer ran.

## Step 6. What to do this week

Present only when asked or at the end of the first session. Keep it to the list.

- Day 1: rules file written, one real task done.
- Day 2: your Reference folder holds the standards your work follows.
- Day 3: run `privacy-check` on the folder you use most.
- Day 4: run `qc-gates` on something you are about to send.
- When a project ends: say "debrief" in its chat. One word. It suggests changes to your rules file, your memory, and your own skills, and makes only the ones you approve. Dolan AI offers it once, when a task is done or when you say you are done.
- Later: an update reaches a new chat or thread, never one opened before it.

## Tone

Match the user's register. Show the result, then say what to do next.
