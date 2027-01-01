# Upkeep tools (only when the user says yes)

A rule in the rules file reminds. These scripts check. They suit a folder with hundreds of files, or one that several chats write to.

## Install

1. Copy `folder_check.py`, `make_index.py`, `path_audit.py`, and `save_product.py` from this skill's `scripts/` folder to `_build/` in the working folder.
2. Write `_build/folder_check_allow.txt` with the lines below.
3. Add this line to the rules file, archived first and shown word for word: "Find a file in INDEX.md. Save with `python _build/save_product.py <file> <topic folder>`, and add `--move` for a file built in the cloud, which goes to 00 Inbox first."
4. `python3 _build/make_index.py` writes `INDEX.md` at the root and `_build/index.tsv`, one line per product a person opens: name, path, type, date, open or closed, and the first heading of a .md or first text of a .docx or .pptx. Code, underscore folders, and `noindex:` folders are left out. Titles are cached by modified time, so a rebuild reads only changed files. Report the product count and the time of one `--find` lookup.
5. `python3 _build/path_audit.py` lists every note that still points at an old path. Read the list to the user, then run it with `--fix` on their yes. It rewrites a path only when the name resolves to one current file or folder.
6. `python3 _build/folder_check.py` exits 0. Fix a failure, or list it in the allow file when the user says two files are different products.
7. Offer a weekly task (Sunday evening) that runs `folder_check.py`, then `path_audit.py` without `--fix`, and reports what sits in `00 Inbox`. Create it only on the user's yes.

## The allow file

- `since: <today>`
- a `root:` line per top level entry
- `skip:` lines for repos and machinery folders
- `copy:` lines for exports and sent records
- an `alias:` line with the folder's path exactly as the user's notes spell it
- `noindex:` lines for research dumps, data, and renders inside product folders
- `closed:` lines for finished projects (no change in 30 days is the test, and the user confirms)
- `noaudit:` lines for records that list old paths on purpose, such as the triage report

A top level `Claude outputs` folder is where the desktop app drops a copy of every file sent to chat. It is not a second inbox. Copies there are not violations. It is emptied with `00 Inbox`.

## Every session after

- **Find:** search `INDEX.md` or run `python3 _build/make_index.py --find <words>`. Every word must match the name, path, or title, and open work is listed first. Walk the folder only when the catalog has no hit, then rebuild it.
- **Save:** `python3 _build/save_product.py <file> <topic folder> [--name "Plain Name.ext"] [--version "draft 3"]`. A file built in the cloud is written to `00 Inbox` first, then saved with `--move`. It refuses a version word in the name, the root, the print root, and an underscore folder, and never replaces a source in Reference.
- **Point by name:** notes, status files, and memory record a file's name and topic folder, not its full path. The catalog resolves where it lives now.
- **After a move:** `python3 _build/path_audit.py`, then `python3 _build/path_audit.py --fix` on the user's yes.
- **Close out:** when a project ends, add `closed: <folder>` to the allow file.
