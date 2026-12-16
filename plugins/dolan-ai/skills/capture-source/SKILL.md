---
name: capture-source
description: >
  Use when the user says "capture this", "pull the text out of", "transcribe this", "save this lesson", "here
  are photos of", or attaches material a product will be built from. Turns a lesson, file, book, or photos into
  clean, complete text on disk, with who owns it and what sharing it allows.
metadata:
  version: "0.3.0"
---

# Capture source

Everything built from a source (study guides, quizzes, walkthroughs, letters, briefs) is only as good as the capture. Capture completely, save immediately, verify mechanically, and mark what is uncertain.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Before you capture

1. `Overrides/capture-source.md` in the working folder, if it exists: the user's way wins. Say in one line what it changed.
2. Search `INDEX.md` for an existing capture of this source before writing one (standard 11). Name each one found and its origin and ask which to use.
3. Read the AI policy line in the rules file (standards 6 and 13). Ask whether the user is permitted to put this school, employer, or publisher material into an AI service. Stop if the rules file or the user says it is not permitted.
4. Record the rights in the source facts: who owns it, its date or edition, and what sharing it allows (public domain, a government work, an open license, a reprint permission, or private use only). A product someone will share is built only on a source whose rights allow it. Put a source that needs permission on an ask first list for the user.
5. Ask which topic folder the capture belongs in. Suggest `03 Study/<topic>/` for coursework only.

## Rules that never bend

- **Save it the same session (standard 1).** Write the capture to `00 Inbox`, then move it with `python _build/save_product.py <file> <topic folder> --move`. Never write straight into a topic folder, or beside an original in Reference or `00 Inbox`. Name the saved path in the reply.
- **Never gap fill.** If the source is thin, say so and offer to get the real document. Do not pad from general knowledge.
- **A source that cannot be reached is listed, never remembered.** Give the user one list: each document, why it could not be reached, its link, and the folder to save it in.
- **Expand everything before you copy.** Open every tab, accordion, click to reveal panel, hotspot, and lazy loaded chapter.
- **Verbatim over tidy.** Keep the source's numbering, labels, units, and marginalia. Note where the source is wrong. Do not fix it in the capture.
- **Mark uncertainty.** `[illegible]`, `[cut off]`, `[handwritten: ...]`. Never guess at a number.
- **A capture proves presence, never absence.** Every capture header carries the line `TEXT ONLY: figures are not captured. Any claim that something is absent from this source must be checked against the rendered source.` Anything built later that says "X appears nowhere in this lesson" goes back to the live source first.

The check below is `python3 <this skill's folder>/scripts/capture_check.py "<capture>.md"`.

## Choose the path

| Source | Path |
|---|---|
| Online interactive lesson or guide (chaptered, panels, quizzes inside) | Section A |
| PDF, Word, or slide file | Section B |
| Photos of a card, sheet, form, or page | Section C |

## A. Online interactive lesson or guide

1. Ask for the lesson name. Create `00 Inbox/<lesson name> - Capture.md`.
2. For each chapter, in order: open the chapter, expand every panel and tab, then copy all visible text. An unvisited chapter is empty, not absent.
3. Paste each chapter under its own heading (`## Chapter N: <title>`). Keep list numbering and table structure.
4. Capture embedded knowledge checks and games too, under a `### Knowledge check` heading.
5. **Figure inventory.** For each chapter, record how many images it carries and the text visible on each one (the caption, and any label printed inside the figure, read off the rendered page). Put it under `### Figures` in that chapter. Write `None.` when a chapter has no figures.
6. Record source facts at the top of the file: lesson title, where it lives, date captured, chapter count, the figure count, the TEXT ONLY line, and anything the lesson says about its own objectives.
7. Run the check and read the report: chapter count, words per chapter, empty or thin chapters, missing figure inventories, the TEXT ONLY line, repeated blocks, and headings that follow a list (some platforms print a block's title below its body).
8. Save through `save_product.py --move` to the topic folder.

If the user has a browser connector and directs its use, the same steps apply.

## B. PDF, Word, or slides

1. Leave the original where it is. Write the capture to `00 Inbox/<title> - Capture.md`.
2. Extract text with `pdftotext -layout` for PDFs, or the docx or pptx skill for Office files. For scanned PDFs, OCR and say so in the source facts.
3. Add a `## Chapter N: <title>` or `## Section N: <title>` heading for each of the source's own headings, in order. Add the TEXT ONLY line and a `### Figures` block per chapter.
4. Tables: transcribe every table in full, in order. Do not summarize a table.
5. Figures and flow charts: describe the structure in text (boxes and arrows as steps) and note the figure number.
6. **A book or a scanned file: check its text layer before anything is built on it.** Compare five pages spread through the file against the rendered pages, and record what is found under `Text layer:` in the source facts:
   - the page rule: how far the printed page number sits from the file's page number, where it changes, roman numbered front matter, and missing blank pages
   - dropped letter pairs (fi, fl) and scanning misspellings
   - captions, credit lines, and running headers glued into paragraphs
   Mark each page in the capture with a line `<!-- page 12 -->`, using the printed number. Leave a misspelling as it is and note it.
7. Run the check. A capture with no `## ` headings fails. Pass `--single` only for a one page source.
8. Save through `save_product.py --move` to the topic folder.

## C. Photos of a card, sheet, or page

Photo captures carry a read back gate.

1. Establish scope and order: which photos, in what sequence, front and back.
2. Transcribe verbatim: labels, numbering, units, marginalia, printed and handwritten alike. Separate printed fields from handwritten annotations and ask which is authoritative.
3. Where printed numbering is inconsistent (a typo in the source), keep the source's numbering in the transcription and note the anomaly. Renumber only in a derived product and only after the user confirms.
4. Mark anything illegible and ask for a better photo. Never infer a value from a neighbor.
5. **Read back gate.** Present the full transcription and ask the user to confirm before anything is built from it. Call out specifically: every number, every similar looking abbreviation, the line order, and whether each option set is complete.
6. Warn once: do not normalize toward the widely known textbook version of a standard form or card. The publisher's or organization's own version differs, and a version built from memory looks correct while being wrong.
7. Write `00 Inbox/<name> - Transcription.md` with the source facts and the confirmation date. Ask which topic folder it belongs in, the same way as above, and save through `save_product.py --move`.

## Output

- The capture file, saved, with its path.
- The check report, in the chat.
- A one line source facts summary: what, where, when, how many chapters or pages, how many figures, what was uncertain.

## Utility script

- `<this skill's folder>/scripts/capture_check.py <capture.md> [--min-words 40] [--single]`: chapter inventory, words per chapter, thin and empty chapters (headings and the figure inventory do not count as content), missing `### Figures` blocks, the TEXT ONLY line, consecutive duplicate blocks, headings that follow lists. Headings inside code fences are ignored. Exit 1 on a missing TEXT ONLY line, an empty chapter, a duplicate block, or no `## ` headings without `--single`.
