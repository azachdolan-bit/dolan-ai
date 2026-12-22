---
name: folder-triage
description: >
  Use when the user says "organize my folder", "clean up this folder", "triage this folder", "sort these
  files", or "what's in here". Sorts a messy working folder without losing or altering originals and
  can add checks that keep it in order. For what is safe to connect, use privacy-check.
metadata:
  version: "0.2.0"
---

# Folder triage

Sort a messy folder so the user can find things, with nothing lost or altered and a way back. Leave behind a clean folder and one move list, nothing else, unless the user wants the upkeep tools.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

Read `Overrides/folder-triage.md`, if it is there, and say in one line what it changed. The rules file's folder names and rules win over the ones below.

## 1. Look

- Run the `privacy-check` folder scan when the folder has not been checked this session. Stop only when it finds something that must stay out. Anything else it flags is one line in the plan, what the file is and "say 'check this folder' for the full answer". With no flag, no caution.
- `python3 <this skill's folder>/scripts/triage_scan.py <folder> --out <a scratch folder outside it>` lists every file and suggests moves for old versions, exact copies, and junk. It moves nothing, and it only knows names, sizes, and copies.
- **Then read the files that matter.** Open each set of near copies and compare what is inside. Say the exact difference ("bus 1 in the signed one, bus 2 in the edited one", "this tracker has one more name"). The newest or the best named is not always the right one.
- Look for what a move could break: a script that reads a file by its path, a list of links, a git repo with unsaved work.

## 2. One plan, one set of questions

One message, before anything moves, about a screen long. Leave out what will not change:

- **The new layout.** Folders named for the user's own work, in plain words, no more than two deep. When the rules file or a script already names the top folders, keep them. Default for a user with no preference: `00 Inbox`, `01 Work`, `02 Projects`, `03 Study`, `04 Reference`, `05 Personal`.
- **What goes where,** by group. Old and new names for the current files only. Older copies are one line: "the other four go to `_archive`, with what they are in the name".
- **The right copy** of each thing that has several, with the difference in one line and your pick.
- **At most three questions,** only where the answer changes a move. The user can say "go with yours".
- "Nothing gets deleted. Nothing moves until you say go."

## 3. Move

Write the approved moves as `manifest.csv` (`action,from,to,reason`, with MOVE, RENAME, or ARCHIVE) in `_archive/Cleanup <DD Mon YY>/` at the top of the folder. Then:

1. `python3 <this skill's folder>/scripts/apply_moves.py <folder> <manifest>` is a dry run. Fix anything MISSING.
2. The same command with `--go` moves the files and writes `move_log.csv` beside the manifest. It never overwrites and never deletes. `--undo <move_log.csv>` puts everything back.

- **The right copy** gets the plain name for what it is (`Field Op LOI.txt`) and the easy place. Older versions and exact copies go to `_archive`, with what they are in the name: `Field Op LOI (draft 2, 14 Oct 26).txt`, `Field Op LOI (edited after signing, do not use).txt`. A canceled order goes there too, never beside the current one.
- **Left as they are:** anything sent or signed, the inside of a git repo, and published sources. Junk goes to `_archive`. Files the user did not decide on go to `00 Inbox`, named in the reply.
- **Personal files** get their own folder, away from work.
- Unsaved work in a git repo: tell the user, and commit it only on their yes.

## 4. Check

- Count the files before and after. The numbers match, and every original is still there by its hash.
- Run each script that lived in the folder and see it work, on the right copy of its data. When a move broke its path, put the file where the script looks, or ask before changing the script.
- Fix a list of links that points at old places, or say which lines are out of date. Keep the old copy in `_archive`.

## 5. Reply

Under 250 words, with one table of where things are now. Then:

- Which copy to use from now on, for each thing that had several, and what may have been wrong until now ("the count read the old list, so check any number you took from it").
- What needs the user: two files that disagree, a call to return, unsaved work, a file nobody could place.
- "Nothing was deleted. The move list is in `_archive`. Say 'undo the cleanup' and I put it all back."

Then one line of offers, done only on a yes. Ask nothing about them before the reply:

- **A rule to keep it clean,** two lines in the rules file: the Folder discipline block in `<this skill's folder>/../rules-file/references/template.md`.
- **The upkeep tools,** offered only for a folder with hundreds of files: a searchable list of everything, a save command that archives the old version, and a weekly check. `references/upkeep.md` has the steps.

## Rules

- Originals are never edited. Claude never deletes. The user empties an `_archive` when they are done with it.
- One archive name only: `_archive`. A folder under about 100 files gets a single one at the top. A larger one gets it beside each group. A date goes in a current file's name only when it is part of what the file is.
- A large folder is not a reason to stop at a proposal. Ask once, move once.
- No connected folder: ask for a file list, do steps 1 and 2 from it, and hand over the move plan as a checklist.
