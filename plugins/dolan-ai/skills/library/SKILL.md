---
name: library
description: >
  Keeps and searches the user's Reference folder of standards, policies, rules, and guides: what is on disk,
  each document's edition and date, what supersedes what, which amendments go with which edition, and where a
  quoted rule sits (section, rule number, and page). Answers from the latest edition with its amendments unless
  a date is named, says plainly when a document is not on disk, and reads a large folder of publications that
  keeps its own index in place without copying it. Use when the user says "what's in my reference folder",
  "check my library", "what does the handbook say about", "which version is this", "is this current", "a new
  edition came out", "add this to my reference", "find the policy on", or a tool reports a source missing.
metadata:
  version: "0.2.0"
---

# Library

Every Dolan AI tool cites only what is on disk. This skill keeps that shelf in order and reads from it. It fails in four ways: it quotes an edition that was replaced, it misses an amendment, it fills a gap from memory, or it calls a copy current that nobody checked against the publisher.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standards 2 and 5 govern here: sources only, and the Reference folder first.

## Your own material (read first, every time)

1. `Overrides/library.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/library/`, if it has files: the user's approved notes or registers, read for form only.
3. INDEX.md: search for an existing note that already answers the question (standard 11). Underscore folders are not indexed.
4. The rules file: the `Reference folder:` line, any `Library path:` line, and the AI policy line. Every folder they name is a library root.
5. The AI policy line, before any employer or school material goes into the session (standard 13). Where that policy forbids AI for the task, stop and say so.
6. `Reference/_library/register.csv`, if it exists. What the user wrote there outranks what the script infers.

## What the method stands on

`references/standard.md` holds the full standard, the twelve numbered rules, and what the research changed. In short:

| Finding | Source | What the tool does |
|---|---|---|
| Library material kept for reference and convenience copies are not the record. The issuer holds the record. | 44 U.S.C. 3301 | States the date of the copy on disk. Never calls it the publisher's current edition unless the publisher's page was checked. |
| Revision status is identifiable, the current version is at hand, obsolete versions are kept from unintended use. | ISO 9001:2015, 7.5.3 (by name) | Every hit carries its edition and status. A superseded edition is never cited as current. |
| A record is authentic, reliable, complete, and usable, and metadata describes it over time. | ISO 15489-1:2016 (by name) | A register keeps identifier, title, issued date, status, source, and date checked. |
| Supersession runs both ways: replaces and isReplacedBy. | DCMI Metadata Terms | The register records both directions. |
| The edition is recorded as the item states it. "Supersedes" differs from "supersedes in part". | MARC 21 fields 250, 780, 785 | An amendment amends its base. It never replaces it. The two are read together. |
| A dated reference means that edition. An undated one means the latest with its amendments. | ISO/IEC Directives, Part 2 (by name) | A year or date in the request picks that edition. No date picks the latest on disk with its amendments. |
| A note cites the exact place. | The Chicago Manual of Style, 18th ed., ch. 13 (by name) | Every citation: title, edition or date, rule or section number, and page. |

## Before you draft

Run the four rules from `../start/references/conventions.md` on any answer someone will act on. Write three reasons it already failed before reading the source. The usual three: it quoted the replaced edition, it missed an amendment, it filled a gap the folder does not cover. Ask only the questions whose answers change the answer. Mark every assumption in the product.

## Workflow

```
Library:
- [ ] 1. Own material read (list above). Roots named: Reference, Library path, the AI policy folder
- [ ] 2. Find: python3 <this skill's folder>/scripts/find_source.py "<identifier or title words>" [--roots <the folders the user allowed>] [--on <date>], then once with --all
- [ ] 3. Read: --grep "<words>" for every rule the answer rests on, each amendment whole by its own path with --text, --page N --png <out> for a page with no text layer
- [ ] 4. Answer or note: quoted rules with locators, the edition, its amendments, what is not on disk
- [ ] 5. Save a note through save_product.py, or show the inventory and offer the register
```

**Inventory.** `python3 <this skill's folder>/scripts/library_check.py` with no folder reads the roots from the rules file. It lists every document with its edition and status, and flags superseded editions, amendments, duplicate copies, undated files, two editions with the same date, and PDFs with no text layer. Show the table. `--register` writes or updates `Reference/_library/register.csv`, only in the Reference folder inside the working folder. The previous register goes to `_library/_archive` first. A rerun keeps what the user wrote. A status marked "inferred" waits for the user to confirm it.

**Which folders.** When the user limits the sources ("only my Reference folder"), pass `--roots` with those folders only, and name only those in the answer. Answer from the run without `--all`. Run it once more with `--all` only to list older editions kept in an underscore folder under "Not used".

**Find and read.** `find_source.py` prints FOUND with the edition, the status, the document's own words on what it replaces or amends, every amendment, the other editions on disk, and the reference copy line. Exit 0 is found and current. Exit 1 is NOT ON DISK, or NO EXACT MATCH with near matches listed: read those names and search again with the right words before calling anything missing. Exit 2 is found but superseded, canceled, withdrawn, undated, of the same date as another edition, or not the edition asked for. Exit 3 is an error or no folder to search, and is never reported as not on disk. Exit 4 is more than one document matching a read: name one, or pass its path. `--grep` prints each matching rule once, joined into one quotable line, with its locator (the printed page where the page shows one, the line, the nearest heading, the rule number), in the edition found and in each of its amendments. Quote that line verbatim. A line marked as continuing is read whole with `--text` before it is quoted. Read each file listed under "amended by" whole, by its own path: `find_source.py "<its path>" --text`. An added sentence may not match the words searched. Confirm each status from the document's own words where the script prints them, and cite those words. Only a status no document states is called inferred. A PDF with no text layer is rendered with `--page N --png <out>` and read as an image before anything is quoted from it.

**Dated and undated.** A request with no date ("what do the HOA rules say") is answered from the latest edition on disk read with its amendments. Where an amendment changes a rule, quote the amended wording and cite the amendment. A request that names an edition ("the 2024 rules") is a dated reference. Answer from that edition only, and when it is superseded say so and name the newer edition. A question about a date ("what did the rules say on 1 Sep 2025") is not an edition name. Use `--on "1 Sep 2025"`, which picks the edition and the amendments in force that day. Where a document states an effective date apart from its adoption date, use the effective date and say so.

**Not on disk.** Say "This is not in your Reference folder", name every folder searched, and ask for a copy. Read the web only after that, and mark everything from it with its address and the date read. A rule that points to another document that is not on disk ("the county ordinance governs where stricter") is named as a gap that can change the answer. Its content is never supplied from memory.

**Is it current?** State the edition on disk as the document gives it. The copy on disk cannot show whether the publisher has issued a newer one. Offer to check the publisher's own page. After a check, write its address and date in the register's `source` and `checked` columns.

**Adding a document or a new edition.** Read the issue or adoption date from the document itself, not from the email or the file's date. Save it from `00 Inbox` into Reference under its issued title with that date or edition: `python3 _build/save_product.py "00 Inbox/<file>" "Reference" --name "<Title> (adopted 12 Mar 26).pdf" --move`. The name carries a date or an edition ("2nd edition"), never a version word. The older edition stays exactly where it is. Run `library_check.py --register`, then show the user the supersession rows to confirm. Ask whether the new edition carries the old amendments forward. Never assume it. Record the answer in the register's `amends` and `notes` columns. Where the working folder has no `_build/save_product.py`, move the file into Reference under that name and say so.

**A large folder of publications.** A folder the AI policy line or a `Library path:` line names may hold thousands of PDFs and keep its own index (a manifest CSV or a full text database). Both scripts read that index in place. `library_check.py <folder>` summarizes it: status counts, index rows whose file is missing, files the index does not list, and an index older than its newest file. `find_source.py --search "<words>"` searches its full text index and returns how many passages matched, then the best 25 with the file, the page or paragraph, and the passage cut at 400 characters. Say how many matched when only some are shown. Never copy a document out of that folder into the working folder, a product, a fixture, or another tool's files. Quote only the lines the answer needs, with their locators. Never rebuild or write into another folder's index. Tell the user when it is stale.

**The answer.** Lead with the answer in a sentence. Then the edition used and the amendments it is read with, in one section, citing the words that establish them. Then each rule it rests on, quoted, with (title, edition, rule number, page). Then "Not in your Reference folder": every document the rules point to that is not on disk, and anything the request needs that the folder does not answer, such as where to submit or whether there is a fee. Then "Not used": superseded editions on disk. End with the reference copy line: the date of each copy used and whether it was checked against the publisher. Questions go in the note only when their answer changes it. Nothing beyond what the sources say. No advice from general knowledge. A note the user asked to keep is built in `00 Inbox` and saved with `python3 _build/save_product.py "00 Inbox/<note>.md" "<topic folder>" --move`. Name the saved path. When the rules file says `Label assisted work: yes`, the note carries "Drafted with AI assistance (Dolan AI). The author owns the words." at its foot. "Ask me each time" means ask before each product, and the answer covers that product only.

## Rules

- The Reference folder first, every time. Any tool that needs a standard runs `find_source.py` before it reads anything else.
- Every citation carries a locator: title, edition or date, and the rule, section, or clause number with the page. A quotation is verbatim.
- Never cite a superseded or canceled edition as current. Never quote a base rule that an amendment on disk changed without the amendment.
- Never delete, move, rename, or archive an issued source. A superseded edition stays and the register marks it.
- Never call a copy current without checking the date on the file, and never call it the publisher's current edition without checking the publisher's page.
- Never fill a gap from general knowledge. Name it.
- Never copy material from a folder outside the working folder, and never name its documents in anything that leaves the session beyond the quoted lines.
- No version word in a Reference file name. A date or an edition goes in parentheses.

## Scripts

- `scripts/find_source.py "<query or path>" [--roots <dir> ...] [--all] [--on <date>] [--text | --grep <regex> | --page N --png <out>]` and `find_source.py --search "<words>"`: find, read, locate, and full text search. Underscore folders and `Reference/Exemplars` are skipped unless `--all`. Exit codes 0 to 4 as above.
- `scripts/library_check.py [<folder> ...] [--register] [--max-list 200]`: the inventory, the large folder summary, and the register. Exit 0 always.
- `scripts/lib_common.py`: roots from the rules file, editions and dates, families of editions, a folder's own index, the register.

Dependencies: pdftotext and pdftoppm (poppler) for PDF text and page images, with pypdf as the fallback for text. python-docx for Word files. Nothing is written except the register and its archived copy. With no pdftoppm, a page render exits 3. Say so and ask the user to open that page.

## Sources

- 44 U.S.C. 3301, Definition of records.
- ISO 9001:2015, clause 7.5.3, Control of documented information. Cited by name.
- ISO 15489-1:2016, Records management, Part 1: Concepts and principles. Cited by name.
- DCMI Metadata Terms, Dublin Core Metadata Initiative (CC BY 4.0): replaces, isReplacedBy, issued.
- MARC 21 Format for Bibliographic Data, fields 250, 780, and 785, Library of Congress.
- ISO/IEC Directives, Part 2, on dated and undated references. Cited by name.
- The Chicago Manual of Style, 18th edition, chapter 13. Cited by name.

Addresses for each are in `references/standard.md`.
