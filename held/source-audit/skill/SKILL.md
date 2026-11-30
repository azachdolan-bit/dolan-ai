---
name: source-audit
description: >
  Audits a source document against itself and reports its errors to the owner as numbered findings: a stated
  list against its content (a count against its list, a contents page against its chapters, objectives against
  lessons), a contradiction (a handbook that says two things on one point), or a recurring discrepancy report
  checked against earlier ones. Stands on GAO's elements of a finding and published errata practice. Each finding
  quotes both ends with locators and states its consequence, plain numbering, no severity labels, no fixes unless
  asked. Proves absence against the rendered source, decomposes every counted claim into one row per item, and
  runs the significance-reviewer (Gate 0) then the evidence-reviewer (Gate 1) before saving. Use when the user
  says "audit this against itself", "find the errors in", "where does this contradict itself", "check the
  counts", "discrepancy report", "errata list", "write up the errors for the editor", or "does the content match
  the objectives".
metadata:
  version: "0.2.0"
---

# Source audit

A source audit tells the owner of a document where the document disagrees with itself. It fails in three ways: a finding is true and does not matter, a finding matters and is not true as written, or the owner cannot check it without redoing the audit. Both ends quoted with their places, the consequence stated, every count shown item by item, and two blind gates before anything is saved.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: a finding is proven by the source, never by general knowledge. A recipe that "usually" has salt is not a finding.

## Your own material (read first, every time)

1. `Overrides/source-audit.md` in the working folder, if it exists: the owner's report format, who receives it, what the owner has said they do not want reported. Say in one line what it changed.
2. `Reference/Exemplars/source-audit/`, if it has files. The user's own accepted reports come before `references/exemplar.md`.
3. The Reference folder, for any document the user names as governing the source (a style sheet, a syllabus, the publisher's errata page). Name it as the authority in each finding it settles.
4. INDEX.md: search for an earlier audit of this source and for its findings files (standard 11). Underscore folders are not indexed, so also list `_source-audit/<source>/` directly.
5. The rules file's AI policy line, before any school or employer material goes into the session (standard 13). Where the policy forbids it, stop and say so.
6. Another person named in the source is quoted as the source prints it only when the finding needs the words. Anywhere else in the report a person is a role ("the editor") or the working label the rules file records, `<PERSON>` by default.

## What the method stands on

`references/standard.md` holds the full standard, what the research changed, and the sources. `references/gao-findings.md` is the verbatim extract this tool builds by. In short:

| Finding | Source | What the tool does |
|---|---|---|
| A finding has criteria (what should be), condition (what is), cause, and effect, each developed as far as the objective needs. | GAO Government Auditing Standards 2024, 8.116, 8.124 to 8.128 | "One place" is what the source says should be or its first statement. "The other" is what it shows or its second statement. Consequence is the effect. Cause only when the source states it. |
| Refrain "from using adjectives or adverbs that characterize evidence in a way that implies criticism or unsupported conclusions." | GAO 9.17 b | No severity labels and no characterizing words. Order carries priority. |
| Relate instances "to the population or the number of cases examined." State what was and was not done. | GAO 9.17 c, 9.21 | A counted claim gives its rows. The report lists every check that held under Checked with no error, and the header names the scope, the search set, and what was assumed. |
| An independent reviewer checks facts, figures, and quotations against the evidence. | GAO 9.17 a (referencing) | Gate 1, the evidence-reviewer, blind. |
| One erratum per report, with the section and the original text, checked against the errata already filed. Stylistic items are held, not verified. | RFC errata process and the IESG statement on errata (cited by name) | One defect per finding. Repeats go under Reported before. Gate 0 demotes the cosmetic. |
| Corrections are made openly. | IFCN Code of Principles (cited by name) | Flag an error in the source, never fix it silently. |

## Before you draft

1. **Assume it already failed** and write three reasons before you build anything, in this audit's terms: the owner checked finding 2 and the source explains it on another page, a count was off by one because a line was read twice, the absence was in a figure the text capture did not carry. Then check the draft against each.
2. **Ask only what changes the audit,** one question at a time: which source and which edition, whether a document governs it, who reads the report, and whether fixes are wanted. Never put a candidate answer inside the question.
3. **Say what you assumed** on the header's Assumed line, one line, and name what was read on the Searched line. Never write that the rest of the source is error free. `../think/scripts/precision_check.py` fails a coverage claim.
4. **Before it is delivered:** Gate 0 and Gate 1 below, each blind. They are this tool's red team.

## Workflow

```
Source audit:
- [ ] 1. Override, exemplars, Reference folder, INDEX.md, _source-audit/<source>/, AI policy read. One line on what the override changed
- [ ] 2. Source, edition, kind (two way, contradiction, or discrepancy report), scope, reader, fixes asked or not. Ask only what is missing
- [ ] 3. The rendered source in hand. A PDF: pdftoppm -png -r 110 <file.pdf> <prefix>, then read every page image, figures and tables included. A text capture is for search only
- [ ] 4. Inventory, by kind (below). Every item is a row with its locator before any finding is written. Every row that holds goes in the findings file's clean list, one line each with its place
- [ ] 5. Findings file: python3 <this skill's folder>/scripts/finding_scaffold.py template > "_source-audit/<source>/<Source> findings.json", then one entry per defect, status draft
- [ ] 6. Draft build: python3 <this skill's folder>/scripts/finding_scaffold.py build "_source-audit/<source>/<Source> findings.json" --out "_source-audit/<source>/<Source> gate draft.md" --draft
- [ ] 7. python3 <this skill's folder>/scripts/audit_check.py "_source-audit/<source>/<Source> gate draft.md" --draft --source <source file> exits 0
- [ ] 8. Gate 0: the significance-reviewer agent, blind, given the draft and the sources only. Record each verdict in the findings file as the status (survives, kill, demote), with gate and reason, and take every rewrite. Write the gates.gate0 line
- [ ] 9. Rebuild the draft from the findings file (step 6). Gate 1: the evidence-reviewer agent, blind, given the rebuilt draft and the sources only. Anything below SUBSTANTIVE gets status cut, with the grade as the reason. Write the gates.gate1 line
- [ ] 10. Gate 1's missed list: verify each candidate against the rendered source yourself. Reject one only with a quoted line from the source that explains it. Each that holds goes in as a new draft entry and through Gate 0 and Gate 1 before it counts
- [ ] 11. Final build: python3 <this skill's folder>/scripts/finding_scaffold.py build "_source-audit/<source>/<Source> findings.json" --out "00 Inbox/<Source> audit.md" [--previous <each earlier findings file>]
- [ ] 12. python3 <this skill's folder>/scripts/audit_check.py "00 Inbox/<Source> audit.md" --source <source file> exits 0. Add --label when the rules file says to label
- [ ] 13. python3 <this skill's folder>/../think/scripts/precision_check.py "00 Inbox/<Source> audit.md" and fix what it finds in the findings file, then rebuild
- [ ] 14. Save both files: python3 _build/save_product.py "00 Inbox/<Source> audit.md" "<topic folder>" --move, then the same for "00 Inbox/<Source> audit gate record.md"
- [ ] 15. The reply: the report's path, the number of findings, what each gate cut, the gate record's path, and that nothing was sent to the owner
```

Where the working folder has no `_build/save_product.py`, save both files into the topic folder after moving any older version to its `_archive`. The findings file and the gate draft are working state and stay in `_source-audit/<source>/`.

**Brief a reviewer like this.** The draft's path, the source file paths, and "return your verdicts in the shape your definition gives." Nothing else: not the reasoning, not the conversation, not which findings you think are strong. Never argue a reviewer out of a KILL or a WRONG. If the user disagrees, the user overrides and the gate record says so.

## The inventory, by kind

- **Two way.** Forward: every stated item (each count, each contents line, each learning objective) is a row, with where its content is or "not found". Backward: every content item (each list line, each chapter, each lesson section) is a row, with the stated item it answers to or "none". A count is a row per counted item.
- **Contradiction.** Every statement on a point that can disagree (an amount, a date, a name, a time, a rule, a temperature) is a row with its locator, grouped by point. A point with two different values is a candidate. A difference the source itself explains (a separate class, a different edition, a stated exception) is not.
- **Discrepancy report.** The kind above that fits, then every earlier findings file in `_source-audit/<source>/` passed to the final build with `--previous`. Only new findings go through the gates.

The source's own rules (front matter, notes for readers, house conventions) work both ways. Each rule is a stated item, checked against every page it covers, and a page that breaks it is a candidate with the rule as One place. Each rule also strikes every candidate it explains before that candidate is written. That is Gate 0's baseline question asked first.

## The report the owner reads

The owner is often not an auditor. The report uses plain labels and no process words.

```
# Source audit: <title>

Source: <title, edition, date>
Audited: <DD Mon YY>
Scope: <what was compared against what, one line>
Assumed: <what could not be asked, one line> (only when something was assumed)
Searched:
- <file>, <pages>, read as printed
Fixes: not requested
Gate record: <report name> gate record.md

## Findings

1. <one line: what disagrees with what>
   One place: "<verbatim>" (<locator>)
   The other: "<verbatim>" (<locator>)
   Which is right: <the end the source makes authoritative, or not stated>
   Consequence: <the reader and the use it touches>

## Checked with no error

- <each check that held, with its place>

## Also true, held for the next revision    (only when Gate 0 demoted something)

- <headline> "<one end>" (<locator>) Against "<the other>" (<locator>).

## Reported before    (discrepancy reports only)
```

A count end reads `The other: the list under the header (page 5, list)` with a Count line and the Items table under the finding, one row per item. An absence end reads `The other: not found (<where it was looked for>)` when the header's Searched list was all read as printed, and names its own search set otherwise.

A Gate 0 DEMOTE is true and stays in front of the owner: the build puts it under Also true, held, one line with both ends. Only a KILL or a Gate 1 cut leaves the report, and the gate record keeps it. A line under Checked with no error never covers an item that is a finding or a held item by leaving it out of a range: write the range in full, or name the exception and its finding number.

## Rules

- One defect per finding. Two defects are two findings.
- Both ends, labeled One place and The other, each a verbatim quotation with its locator in the source's own numbering, or a count with its item rows, or an absence with its search set.
- Prove absence against the rendered source. A text capture proves presence, never absence. An absence end names every document searched and whether each was read rendered or as a capture.
- Decompose every counted claim into one row per item, each row with its locator. The number in the finding is the number of rows.
- A Consequence line in every finding: the reader and the use the difference touches.
- A Which is right line where two quoted ends disagree: the end the source or a named document makes authoritative, or "not stated". Never pick one yourself, and never put your reasoning on that line.
- Plain numbering 1, 2, 3, ordered by consequence, the one that misleads a reader first. No severity labels, priority words, or characterizing words.
- No fixes unless the user asks. When asked, one Fix line per finding and `fixes_requested` true.
- Flag an error in the source, never fix it silently. While building any other product from a source, an error found is reported to the user with both ends quoted, and the product keeps the source's words or marks the conflict.
- Never edit the source.
- The findings file is the data. Every cut, rewrite, and addition goes into it, and the report and gate record are rebuilt. Never patch the built report.
- No em or en dashes. No semicolons outside a quotation.
- When the rules file says `Label assisted work: yes`, the report carries "Drafted with AI assistance (Dolan AI). The author owns the words." at the top. "Ask me each time" means ask once, before this report.

## Scripts

- `scripts/finding_scaffold.py template`: prints an empty findings file.
- `scripts/finding_scaffold.py build <findings.json> --out <report.md> [--draft] [--previous <old.json> ...]`: renders the report. `--draft` renders every finding not yet killed or cut, for the reviewers. The final build refuses a finding with no gate status, a fix nobody asked for, and a count whose rows do not match, renumbers the survivors 1, 2, 3, writes `<report> gate record.md` beside the report with every kill, demote, and cut and its reason, renders the clean list under Checked with no error, the assumed line, and every DEMOTE under Also true, held, and moves a repeat of an earlier report under Reported before.
- `scripts/audit_check.py <report.md> [--source <file> ...] [--draft] [--label]`: fails a missing header line, an Audited date not in DD Mon YY, numbering that is not plain or not in sequence, a missing end, a quote with no locator, an absence with no rendered search set, a missing Consequence, a severity or characterizing word, a fix not requested, a counted claim with no Count line or rows that do not match it, a row with no Where, a quote not verbatim in a `--source` file, a dash, a semicolon, and a final report with no gate record beside it. It fails the labels End 1 and End 2. It warns on a Consequence of none, two quoted ends with no Which is right line, a final report with no Checked with no error part, and a Scope line that carries an assumption.
- `../think/scripts/precision_check.py <report.md>`: coverage claims, soft quantifiers, and long sentences.

## Sources

- U.S. Government Accountability Office. Government Auditing Standards, 2024 Revision, GAO-24-106786, February 2024. Public domain. https://www.gao.gov/products/GAO-24-106786
- RFC Production Center. Handling Errata Reports, draft-rpc-errata-process-05, March 2026. Cited by name. https://www.ietf.org/archive/id/draft-rpc-errata-process-05.html
- Internet Engineering Steering Group. IESG Processing of RFC Errata for the IETF Stream, 7 May 2021. Cited by name. https://datatracker.ietf.org/doc/statement-iesg-iesg-processing-of-rfc-errata-for-the-ietf-stream-20210507/
- O'Reilly Media. Book errata pages. Cited by name. https://www.oreilly.com/catalog/errata.csp?isbn=9781491950357
- International Fact-Checking Network. Code of Principles. Cited by name. https://ifcncodeofprinciples.poynter.org/
