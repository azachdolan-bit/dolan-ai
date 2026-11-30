# The source audit standard

Chosen 30 Nov 26 under the build rule that each new skill is researched before it is built. Zach asked for the build to run on its own, so this standard was chosen while he was away and is written here for his review.

## Contents

- What the research found
- What the research changed
- The standard
- The finding, line by line
- The three kinds of audit
- Where the sources disagree, and how the tool settles it
- Still not settled
- Sources

## What the research found

| Finding | Source | What the tool does |
|---|---|---|
| A finding is developed from its criteria (the required or expected state), its condition (the situation that exists), its cause, and its effect, "to the extent that these elements are relevant and necessary to achieve the audit objectives." | GAO Government Auditing Standards, 2024 Revision, 8.116, 8.124 to 8.128 (public domain) | Every finding has two ends: One place is what the source says should be (its count, its contents page, its first statement), The other is what the source shows (its list, its chapter, its second statement). The Consequence line is GAO's effect. Cause is left out unless the source states it. The extract ships verbatim in `gao-findings.md`. |
| "Effect or potential effect" is "the outcome or consequence resulting from the difference between the condition and the criteria." | GAO 8.127 | Every finding carries a Consequence line naming the reader and the use the difference touches. A finding with no consequence says "none" and why it is still reported. The checker fails a finding with no Consequence line. |
| Reports should refrain "from using adjectives or adverbs that characterize evidence in a way that implies criticism or unsupported conclusions." | GAO 9.17 b | No severity labels (critical, major, minor, high, low) and no characterizing words (clearly, obviously, careless, glaring) outside a quotation. The checker fails them. Order carries priority: findings are listed by consequence, the one that misleads a reader first. |
| Findings are placed in perspective: "relate the instances identified to the population or the number of cases examined." The report states "what was and was not done." | GAO 9.17 c, 9.21 | The report header names the audit's scope and every document searched, read as printed or as a capture. A counted claim gives its number and the population it was drawn from ("1 of 12 repair pages"). |
| Referencing: an auditor "independent of the audit checks that statements of facts, figures, and dates are correctly reported" and that findings are supported by the evidence. | GAO 9.17 a | Gate 1 is the `evidence-reviewer` agent, blind, given only the draft and the sources. It rechecks every quote, locator, and count. |
| An erratum report carries the section, the original text, the corrected text, and notes. One erratum per report. A report is checked against the existing errata list before it is filed. | RFC Editor, Handling Errata Reports (draft-rpc-errata-process-05, March 2026, cited by name) | Each finding is one defect at one place, quoted verbatim with its locator. A weekly report checks each finding against earlier reports and lists a repeat under Reported before, not as new. The corrected text field is left out unless the user asks for fixes. |
| Reports are Verified, Held for Document Update (stylistic, or "simply make things read better"), or Rejected. Only items that are "clearly wrong should be considered." A change to the source's intended meaning is not an erratum. | IESG statement, Processing of RFC Errata for the IETF Stream, 7 May 2021 (cited by name). RFC Editor errata definitions (cited by name) | Gate 0 is the `significance-reviewer` agent. KILL removes the finding. DEMOTE moves a true item that misleads no reader to the report's held list, one line with both ends. A finding that only proposes a better wording is not a finding. |
| Publishers' errata lists record the location (page and place on the page), a description, and whether the author or editor confirmed the error. Unconfirmed reports are listed apart from confirmed ones. | O'Reilly Media errata pages (cited by name) | The report is for the source's owner to confirm. The tool never edits the source and never calls a finding confirmed. It reports what the source proves. |
| Fact checkers publish their corrections openly and do not alter a published claim without saying so. | International Fact-Checking Network, Code of Principles, commitment to an open and honest corrections policy (cited by name) | An error found while building another product from the source is flagged to the user, never fixed silently in the product. |

## What the research changed

The plan's one line was "the gates exist as agents, no skill runs them end to end," with the user's standing rules: a finding names both ends and its consequence, plain numbering, no severity labels, no fixes unless asked, prove absence against the rendered source, decompose every counted claim into one row per item.

The research kept every one of those rules and gave three of them a published footing. GAO's criteria and condition are the two ends, and GAO's effect is the consequence line. GAO 9.17 b is the ground for no severity labels and no characterizing words. GAO 9.21 is the ground for decomposing a counted claim and naming the population it came from. Three things are new. The errata practice adds one defect per finding and a check against earlier reports, so a weekly report never repeats an old finding as new. The errata hold category gives Gate 0's DEMOTE a published model: a true but cosmetic item is held, not reported. And the report header now states the scope and the search set, so the owner can see what was and was not read.

The first blind test (30 Nov 26) lost to a write up made with no tool. The judge named three causes, and each is now a numbered rule: the report did not show the checks that held (standard 14), it missed a page that broke the book's own front matter rule (standard 15), and its labels (End 1, Governs, Kind, Status, read rendered) meant nothing to a lay editor (standard 16). The second blind test lost on recall: Gate 0 demoted a true name conflict and the report dropped it from view. A demoted finding is now held in the report, the errata practice's hold category (standard 17).

## The standard

1. A source audit reports errors that the source proves against itself, or against a document the user names as governing. It does not report the auditor's opinion of the source, and it does not edit the source.
2. Every finding is one defect at one place. Two defects are two findings.
3. Every finding names both ends, labeled One place and The other. One place is what the source says should be, or its first statement. The other is what the source shows, or its second statement. Each end is a verbatim quotation with its locator in the source's own numbering (page, section, chapter, item, step), or a count with its locator and the item rows that prove it, or an absence with its search set.
4. An end that says something is absent names the search set: every document searched, and whether each was read as printed or as a text capture. A text capture proves presence, never absence. An absence claim checked only against a capture is not reported until the rendered source is read.
5. Every finding has a Consequence line: the reader and the use the difference touches. Cause is stated only when the source states it.
6. A finding that carries a number is decomposed into one row per item, in a table under the finding, with each item's locator. The number in the finding is recomputed from the rows. The finding names the population ("1 of 12 repair pages").
7. Where two documents disagree, the finding names which one governs when the documents say so, and says "not stated" when they do not.
8. Findings are numbered 1, 2, 3 in plain numerals, ordered by consequence, the one that misleads a reader first. No severity label, priority word, or characterizing adjective or adverb outside a quotation.
9. No fix, corrected text, or recommendation unless the user asks for one. When the user asks, each finding carries one Fix line, and the header says fixes were requested.
10. Every drafted finding goes through Gate 0 (`significance-reviewer`) and then Gate 1 (`evidence-reviewer`), each blind, each given only the findings and the sources. KILL and DEMOTE are applied, a SURVIVES IF REWORDED takes the reviewer's rewrite, and anything below SUBSTANTIVE is cut. Candidates from Gate 1's missed list are verified by the drafter and sent through both gates before they are added.
11. The gate record, saved beside the report and named in its header, lists every finding that did not survive, with the gate and the question or grade that removed it, and each gate's counts. The findings file is the data. The report and the gate record are rebuilt from it after every cut, never patched by hand.
12. A recurring report (a weekly discrepancy report) lists a finding that matches an earlier report under Reported before, with the earlier report's date, and does not count it as new.
13. An error found while building any other product from a source is flagged to the user with both ends quoted. It is never fixed silently in that product.
14. The report lists every check that held under Checked with no error, one line each with its place, so the owner sees the population the findings came from (GAO 9.17 c, 9.21). What was assumed goes on one Assumed line in the header, never inside Scope.
15. A rule the source states about itself (its front matter, its notes for readers) is a stated item. It is checked against every page it covers, and it also explains away any candidate it covers.
16. The report is written for an owner who is not an auditor: plain labels, no process words (no "kind", "status", "rendered", or gate names in the findings).
17. A finding Gate 0 demotes is true and is held, not dropped: the report lists it under Also true, held for the next revision, one line with both ends (the errata hold category). Only a KILL or a cut below SUBSTANTIVE leaves the report. A Checked with no error line never covers a finding or a held item by leaving it out of a range.

## The finding, line by line

```
1. Repair 4's tool count does not match its tool list.
   One place: "Tools (6)" (page 9, repair 4, header)
   The other: the list under the header has 5 lines (page 9, repair 4, tool list)
   Count: 5 of the 6 stated tools are listed. Items below.
   Consequence: a rider gathering tools from the list looks for a sixth tool that is not named.
```

A count end is written as what was counted, with its locator. The rows that prove it follow the finding:

```
   Items, finding 1:
   | No. | Item | Where |
   |---|---|---|
   | 1 | "15 mm pedal wrench" | page 9, list line 1 |
   ...
```

An absence end:

```
   The other: not found. Searched: Bike Clinic Manual.pdf, all pages, read as printed.
```

## The three kinds of audit

| Kind | One place | The other | Typical source |
|---|---|---|---|
| Two way | A stated list (a count, a contents page, a list of learning objectives, an index) | The content it describes. Run both directions: every stated item to its content, then every content item back to the list. | A manual's tool counts, a course's objectives against its lessons, a manual's contents page |
| Contradiction | The first statement | The second statement on the same point | A club handbook that gives two dues amounts |
| Discrepancy report | Either of the above, run on a schedule | The same, plus a check against every earlier report | A weekly report to a course owner or an editor |

## Where the sources disagree, and how the tool settles it

- GAO 9.18 and 9.23 tell auditors to recommend corrective action. The errata form has a corrected text field. The user's standing rule is no fixes unless asked. The user's rule governs (Dolan AI standard 4, build only what was asked). The source's owner decides the fix. When the user asks, each finding carries one Fix line.
- The Institute of Internal Auditors' Global Internal Audit Standards (2024, cited by name) ask auditors to prioritize findings by significance, and many audit shops rate findings. The user's rule is no severity labels. GAO 9.17 b supports the user's rule. Significance is decided by Gate 0, which removes what does not matter, and by order, not by a label.
- The errata process sorts reports into technical and editorial. The tool does not label findings by type. Gate 0 demotes the editorial ones that change no reader's use.

## Still not settled

- How many reviewer runs a weekly report gets when only one or two findings are new. The tool runs both gates on every new finding. A repeat under Reported before is not rerun.
- A source the user does not own (a course, an employer's manual) may not allow quotation outside the organization. The report is for the owner and stays in the user's folder (standard 6).

## Sources

- U.S. Government Accountability Office. Government Auditing Standards, 2024 Revision, GAO-24-106786, February 2024. Paragraphs 8.116, 8.124 to 8.128, 9.17, 9.18, 9.20 to 9.23. Public domain. https://www.gao.gov/products/GAO-24-106786
- RFC Production Center. Handling Errata Reports, draft-rpc-errata-process-05, March 2026. Cited by name. https://www.ietf.org/archive/id/draft-rpc-errata-process-05.html
- Internet Engineering Steering Group. IESG Processing of RFC Errata for the IETF Stream, 7 May 2021. Cited by name. https://datatracker.ietf.org/doc/statement-iesg-iesg-processing-of-rfc-errata-for-the-ietf-stream-20210507/
- RFC Editor. Errata in RFCs, types and statuses. Cited by name. https://www.rfc-editor.org/errata-definitions
- O'Reilly Media. Book errata pages, confirmed and unconfirmed errata. Cited by name. https://www.oreilly.com/catalog/errata.csp?isbn=9781491950357
- International Fact-Checking Network, Poynter Institute. Code of Principles. Cited by name. https://ifcncodeofprinciples.poynter.org/
- The Institute of Internal Auditors. Global Internal Audit Standards, 2024. Cited by name only, for the point where it differs. https://www.theiia.org/en/standards/2024-standards/global-internal-audit-standards/
