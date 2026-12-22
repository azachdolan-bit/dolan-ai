---
name: folder-triage
description: >
  Use when the user says "organize my folder", "clean up this folder", "triage this folder", "sort these
  files", or "what's in here". Sorts a messy working folder without losing or altering originals and
  installs the checks that keep it in order. For what is safe to connect, use privacy-check.
metadata:
  version: "0.1.0"
---

# Folder triage

Turn a messy connected folder into a structure the user can find things in, without losing or altering originals. Leave the machinery that keeps it that way. A written rule alone is not enforcement. The scripts are.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Sequence

Run the `privacy-check` folder scan first if the folder has not been checked this session. Stop if anything is Red.

**1. Inventory.** `python3 <this skill's folder>/scripts/triage_scan.py <folder>` writes `_build/triage/inventory.csv` and `manifest.csv` and moves nothing. Report one table: file count and size by top folder, then the problems with counts and sizes. Look for older versions beside current ones, exact copies (by hash), dead file folders (`_to_delete`, `_old`, `Archive`, `Backups`), junk, a flat print folder, an inbox that holds copies, and code versioned by file name instead of git. Then a two line read: what this folder is, and the habit that made the mess.

**2. Propose.** One structure, not three. If scripts or the rules file hardcode the top level folder names, keep them and say how many files would break. Default shape for a new folder:

```
00 Inbox            (files not yet sorted, emptied every Sunday)
01 Work or School   (the user's job or classes, one folder per course or client)
02 Projects         (one folder per project or event)
03 Study            (notes, study guides, quizzes)
04 Reference        (published standards, policies, and guides, never archived)
05 Personal         (finances, household, life admin)
print               (print ready files in project or topic subfolders)
_build              (folder_check.py and the other scripts)
```

Ask the user only what changes the moves: which copy is the source of truth when two folders drifted, which builds to keep, which of several variants they printed. Save the plan as a file and ask for a go before moving anything.

**3. Execute.** `python3 <this skill's folder>/scripts/apply_moves.py <folder> _build/triage/manifest.csv` is a dry run. Read its count to the user. Then `--go` moves, never overwrites, never deletes, and writes `move_log.csv`. `--undo move_log.csv` reverses it. DECIDE rows are skipped until the user picks a keeper. Leave alone: git repos (commit their uncommitted work instead, as a revision), sources in Reference, sent records, and anything the user did not decide on (it goes to `00 Inbox`). Rename only when a name is useless ("Document (3).docx").

When `_build/path_audit.py` is installed (step 4 installs it on a first triage, so run it then), `--go` runs it and reports every note that still points at an old path. Read the list to the user and run `python3 _build/path_audit.py --fix` on their yes. The audit rewrites a path only when the name resolves to one current file or folder. A name in two places, and words that are not folders, are left alone.

**4. Rule.** Write the Folder discipline block from `<this skill's folder>/../rules-file/references/template.md` into the rules file, add the line "Find a file in INDEX.md. Save with `python _build/save_product.py <file> <topic folder>`, and add `--move` for a file built in the cloud, which goes to 00 Inbox first.", and show the diff. Copy `folder_check.py`, `make_index.py`, `path_audit.py`, and `save_product.py` from `<this skill's folder>/scripts/` to `_build/`. Write `_build/folder_check_allow.txt` with:

- `since: <today>`
- a `root:` line per top level entry
- `skip:` lines for repos and machinery folders
- `copy:` lines for exports and sent records
- an `alias:` line with the folder's path exactly as the user's notes spell it
- `noindex:` lines for research dumps, data, and renders inside product folders
- `closed:` lines for finished projects (no change in 30 days is the test, and the user confirms)
- `noaudit:` lines for records that list old paths on purpose, such as the triage report

A top level `Claude outputs` folder is where the desktop app drops a copy of every file sent to chat. It is not a second inbox. Copies there are not violations. It is emptied with `00 Inbox`.

**5. Catalog.** `python3 _build/make_index.py` writes `INDEX.md` at the root and `_build/index.tsv`, one line per product a person opens: name, path, type, date, open or closed, and the first heading of a .md or first text of a .docx or .pptx. Code, underscore folders, and `noindex:` folders are left out. Titles are cached by modified time, so a rebuild reads only changed files. Report the product count and the time of one `--find` lookup.

**6. Verify.** `python3 _build/folder_check.py` exits 0 on the whole folder. Fix a failure, or list it in the allow file if the user says two files are different products.

**7. Rollup.** Write `README.md` at the folder root: what is here, the structure, the rule in three lines, the find, save, check, and audit commands, and a "last triaged" date. Under 150 words. List every file written and the move log path.

**8. Keep it held.** Offer a weekly scheduled task on the user's computer (Sunday evening). It runs `folder_check.py` on the whole folder (which rebuilds the catalog), runs `path_audit.py` without `--fix`, lists what sits in `00 Inbox` and `Claude outputs`, and reports the violations and stale paths. Create it only on the user's yes.

## Finding and saving, every session after

- **Find:** search `INDEX.md` or run `python3 _build/make_index.py --find <words>`. Every word must match the name, path, or title, and open work is listed first. Walk the folder only when the catalog has no hit, then rebuild it.
- **Save:** `python3 _build/save_product.py <file> <topic folder> [--name "Plain Name.ext"] [--version "draft 3"]`. A file built in the cloud is written to `00 Inbox` first, then saved with `--move`. It refuses a version word in the name, the root, the print root, and an underscore folder, and never replaces a source in Reference.
- **Point by name:** notes, status files, and memory record a file's name and topic folder, not its full path. The catalog resolves where it lives now.
- **After a move:** `python3 _build/path_audit.py`, then `--fix` on the user's yes.
- **Close out:** when a project ends, add `closed: <folder>` to the allow file.

## Naming and history

- The current file takes a plain name for what it is: `Planting Plan.docx`. No draft, rev, v, iter, final, copy, or (1) in a current name.
- A date goes in a name only when it is part of what the file is (an event, a version sent to someone), written (DD Mon YY).
- Before a file is overwritten with a new version, the old one moves to `_archive` in the same folder with its version and date appended: `_archive/Planting Plan (draft 8, 2 Oct 26).docx`.
- One archive name only: `_archive`. Every `_to_delete`, `_superseded`, `_old`, `Archive`, or `Backups` folder is renamed `_archive`.
- Code and apps version in git, not in file names. A builds folder holds only the current build.

## Rules

- Originals are never edited during triage. Moves and renames only.
- Claude never deletes. The user empties an `_archive` when its project closes.
- Exact copies are found by hash, not by name. Where the keeper is a judgment call, the row is DECIDE and the user picks.
- Folder size is not a reason to stop at a proposal. Over 200 files, the manifest, dry run, and move log carry the work. Ask once, move once.
- No connected folder: ask the user to attach or paste a file list, then do steps 1 and 2 and hand them the move plan as a checklist.
