---
name: tracker
description: >
  Builds and keeps a tracker workbook: an observation log scored against the user's own rubric, or an
  attendance sheet, accountability sheet, roster, or packing list with totals verified in code. Rubric
  descriptors are the source's words, each observation is a dated row with the evidence, each criterion is
  read by preponderance (one level holding more than half the evidence) and never averaged, the user writes
  the rating, and other people appear only by working label. Use when the user says "tracker", "track
  observations", "rubric tracker", "log what I see", "where does each one stand", "attendance sheet",
  "accountability sheet", "roster", "packing list", or "keep a running tally".
metadata:
  version: "0.2.0"
---

# Tracker

The product is a workbook the user keeps adding to. It fails in five ways: a descriptor drifts from the rubric's words, a rating rests on one shift or on an average that no level describes, a note about a trait is logged as evidence, a total misses the row added last week, or a real name sits in a cell.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs the rubric: the user's source only. Standard 13 governs the people: working labels only.

## Your own material (read first, every time)

1. `Overrides/tracker.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/tracker/`, if it has files. The user's approved trackers come before anything here, for layout only.
3. INDEX.md: search for an existing tracker on this topic (standard 11). An existing tracker is updated, never rebuilt beside itself.
4. The AI policy line in the rules file, before employer, school, or client material goes in (standard 13). Where the line names a policy document, read its rules on AI tools from Reference first (standard 5). Where the policy forbids it, stop and say so.
5. The rules file's `Working label` line. Give each person a distinct label in that form with a suffix (`<PERSON_A>`, `<LEAD_B>`). Never one label for two people.
6. The rubric, captured to a file in the topic folder's `_source` (capture-source does this). For a count tracker, the user's list or pasted rows.

## What the method stands on

`references/standard.md` holds the full standard and what the research changed. In short:

| Finding | Source | What the tool does |
|---|---|---|
| Preponderance means more likely true than untrue, on the record as a whole. | 5 CFR 1201.4(q) | A level is the reading only when it holds more than half of a criterion's observations. A plurality reads Split. |
| A formula that decides the rating and shuts out judgment is inconsistent with the guidance. | Massachusetts DESE, Rating Educator Performance | The tracker gives a reading. The user writes Your rating, with a reason where it departs. |
| An average turned three Proficient and one Unsatisfactory into Needs Improvement. Rubric levels are ordinal. | Illinois PEAC 15-4. Stevens, 1946 | Levels are counted, never averaged. An AVERAGE formula fails the check. |
| Rate on evidence across the entire period. Recency bias overweights recent events. | OPM Supervisor's Quick Guide, 2026 | Dated rows. The check warns when most evidence sits in the last quarter. |
| One observation cannot carry a rating. | MET Project, 2013 | Under three observations reads Too few. |
| Records are of specific behavior in a stated situation, not traits. | Flanagan, 1954 | Evidence is what was seen or heard. A trait note is not logged. |
| Spreadsheet totals often miss rows added later. | Panko, 1998 | Every total is a formula the check evaluates against a recount. |

## Before you build

Ask only what changes the workbook, in one message:

- For a rubric: the period it covers, and the minimum observations per criterion. Three unless the source or the user sets another, never under two. The user can change it later on the About sheet.
- When the notes carry names: stop, copy no name anywhere, and ask the user to replace each name with a label in their own file on their own computer, then point to it again. A name never goes into the workbook, the spec, or the reply.
- For a list: which numbers are totaled and which are per item.

With no rubric on disk, ask for the organization's published rubric or the user's own written standard. Never write a descriptor from general knowledge. When the user writes the descriptors in chat, capture them to a file first and build from that file.

## Workflow

```
Tracker:
- [ ] 1. Own material read: override, exemplars, INDEX.md, AI policy line, Working label
- [ ] 2. The rubric captured to a file. Spec written in _build/tracker/ (references/spec.md)
- [ ] 3. Each note sorted: logged as one row per criterion, or kept under `not_logged` in the spec
- [ ] 4. python3 <this skill's folder>/scripts/build_tracker.py <spec> --out "00 Inbox/<Title>.xlsx" --source <rubric file> --today <YYYY-MM-DD> [--label]
- [ ] 5. Every FAIL fixed and the build run again. Every WARN read and answered
- [ ] 6. python3 _build/save_product.py "00 Inbox/<Title>.xlsx" "<topic folder>" --move
- [ ] 7. The reply, from the check's READ lines
```

Step 3, for each of the user's notes:

- One row per criterion the note shows. A note that covers two areas is two rows with the same date.
- The level is the highest descriptor whose parts the note shows. A part the note leaves out ("fifteen minutes early") is not met. A lower level is logged only when the note shows that level's own behavior: silence on "before leaving" is not "enters them the next day". Where no level is fully shown, log the closest one the note's words support. List every such row under Calls to confirm, with both levels named.
- Evidence is the user's own words for that criterion, cut to what was seen or heard. Never pad or reword it to pass the check. A note under four words goes under Not logged, for the user to expand.
- Why this level names the descriptor parts the note shows, and any part of the next level up it does not. For a call to confirm it starts "Call to confirm:" and names the other level.
- The criterion id is the source's own numbering where it has one ("Area 1").
- A note no descriptor describes ("great attitude", "seemed tired") is not logged. It goes under `not_logged` in the spec with its date and the reason, and the workbook keeps it on the Not logged sheet.
- The date is the note's date. A note with no date is asked about, never dated by guess.
- No pronoun, role, or detail about a person that the notes do not give.

Where the working folder has no `_build/save_product.py`, move any older copy to the topic folder's `_archive` as `<Title> (<version>, <DD Mon YY>).xlsx`, then save there. The spec stays in `_build/tracker/`.

When the rules file says `Label assisted work: yes`, pass `--label`. "Ask me each time" means ask before each product, and the answer covers that product only. When the rules file does not say, ask once at the first workbook and record the answer.

## Updating a tracker

The Summary is live. A row the user types into the Log is counted when the workbook recalculates. Run the check before reporting from a tracker the user has edited, and report readings and totals only from a check that ends PASS.

1. Copy the saved tracker to `00 Inbox`.
2. New notes: write them to `_build/tracker/<Title> add.json`, sorted as in step 3, and run `python3 <this skill's folder>/scripts/update.py "00 Inbox/<Title>.xlsx" --add "_build/tracker/<Title> add.json" --source <rubric file> --today <YYYY-MM-DD>`. With no new notes, run it without `--add`. It adds Summary rows for a new person, restores any overwritten formula, and pulls rows typed below a count tracker's totals inside them. It rewrites the workbook: the Log, the Rubric, the Not logged sheet, the About lines, and Your rating and Reason are kept, sorted by date, words unchanged. Cell comments and formatting are not kept. It refuses a workbook with a sheet or column it would drop and names it.
3. Save it with `save_product.py` as above. The old copy goes to `_archive`.

A new period is a new tracker, whether or not the rubric changes. So is a changed rubric.

## The reply

Take every reading from the check's READ lines and every total from its "Verified totals" line, never from your own arithmetic, and only from a check that ends PASS.

For a rubric tracker, per person: one sentence on what the evidence shows, then a table with one line per criterion: the criterion, the reading, and the evidence so far as level and date ("Proficient 6 Sep, Developing 20 Sep"). Then, in this order:

- **Your rating.** One line: the rating is the user's, in the Summary, and a rating that departs from the reading, or sits on Split or Too few, needs a reason.
- **To watch.** One line per person: the criteria under the minimum, fewest observations first, with how many more each needs and the levels so far. Give the days left in the period. Do not restate the descriptors. One line saying the minimum can be changed on the About sheet.
- **Calls to confirm.** Each note leveled on a judgment call, with the two levels and the words that decided it. It counts in the reading until the user confirms or changes it, and the READ line says how many a reading carries.
- **Not logged.** Each note no descriptor describes, with its date. It stays on the Not logged sheet.
- The saved path.

For a count tracker: the verified totals, who or what is unmarked or not yet packed from the same line, and the saved path.

Leave out the workspace: the rules file, the spec, the catalog, the folder check, the label setting, and the scripts. Never give an overall score unless the source defines one. Never give an average.

## Rules

- The rubric is the user's source, verbatim. A tracker with no rubric source is not built.
- A reading is a level only when that level holds more than half of at least the minimum observations. Otherwise Split or Too few, with the counts. Never an average, a weighted score, or an overall rating the source does not define.
- The user writes the rating. The tracker writes the reading.
- One row is one date, one person, one criterion, one level, and the evidence.
- Other people are working labels in every cell, the spec, and the reply. The tracker stays labeled. For a named copy of a check-in note, the user runs `privacy-check/scripts/substitute.py` on their own computer.
- Every total is a formula, and every total you report comes from the check's output.
- Never change the words of the user's observations. `update.py` sorts the Log by date. A correction is a new build or an update, saved through the save gate.

## Scripts

- `scripts/build_tracker.py`: spec to workbook, then the gate. Writes nothing that fails.
- `scripts/tracker_check.py`: the gate. Prints the READ lines and the verified totals. Run it on any saved tracker before reporting from it.
- `scripts/update.py`: adds rows, rewrites the Summary and the totals, then the gate.
- `scripts/tracker_lib.py`: the layout, the reading, and the formula evaluator.

Dependencies: openpyxl.

## Sources

- 5 CFR 1201.4(q), definition of preponderance of the evidence.
- Massachusetts Department of Elementary and Secondary Education. Rating Educator Performance.
- Illinois State Board of Education. PEAC Guidance Document 15-4, 2015.
- Stevens, S. S. (1946). On the theory of scales of measurement. Science, 103.
- U.S. Office of Personnel Management (OPM). Supervisor's Quick Guide to Rating an Employee's Performance, 2026.
- MET Project (2013). Ensuring Fair and Reliable Measures of Effective Teaching.
- Flanagan, J. C. (1954). The critical incident technique. Psychological Bulletin, 51(4).
- Panko, R. R. (1998, revised 2008). What we know about spreadsheet errors. Journal of End User Computing, 10(2).
