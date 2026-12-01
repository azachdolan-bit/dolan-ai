---
name: procedure
description: >
  Writes a standard operating procedure a new person can follow alone: opening or closing a shop, checking
  out equipment, running a recurring task at work or in a club. Stands on EPA's Guidance for Preparing
  Standard Operating Procedures (QA/G-6), the federal procedure writing guidance, and the Federal Plain
  Language Guidelines. Picks standing or temporary from whether the work recurs, writes the parts in a fixed
  order, writes each step as one imperative action with its condition first (IF ... THEN), gives every check
  a path for when it fails, reads every step for its most inconvenient compliant meaning, and marks every gap
  in the notes for the user to close. Use when the user says "write an SOP", "standard operating procedure",
  "procedure for", "step by step instructions for staff", "opening checklist", "closing procedure", "turn my
  notes into a procedure", or "how-to for the new hire".
metadata:
  version: "0.2.0"
  tier: "signed"
---

# Procedure

A procedure is read by someone who was not there when it was written, doing the work alone. It fails in three ways: a step can be followed to the letter and the work still not get done, the procedure says something the owner's notes do not, or a decision is left to the reader's judgment. One action per step, the condition first, a number in place of every judgment word, and a gap marked where the notes are silent.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: every step, number, and role comes from the user's notes or a document they name.

## Your own material (read first, every time)

1. The rules file's AI policy line, first, before any override, exemplar, or Reference file and before any employer or school material goes into the session (standard 13). Where the policy forbids it, stop and say so.
2. `Overrides/procedure.md` in the working folder, if it exists: the organization's template, ID scheme, sign off column, who approves. Say in one line what it changed.
3. `Reference/Exemplars/procedure/`, if it has files. The user's approved procedures come before `references/exemplar.md`. The exemplar is located first and read only after the fact list is confirmed (workflow step 5), so its steps never stand in for the owner's.
4. The Reference folder, for the organization's own procedure manual and any rule the work falls under (a code, a policy, the maker's manual). It outranks this tool's standard. Name the difference once.
5. INDEX.md: search for an existing version of this procedure before drafting, and the whole folder only when INDEX.md has no hit (standard 11). Underscore folders are not indexed. When more than one version turns up, name each one and where it came from, and ask which to use. When the user attaches a draft, ask whose it is. A revision of an existing procedure raises its Revision number by one and adds a Revision history line.
6. Another person is a role ("the shift lead") or the working label the rules file records, `<PERSON>` by default. A name the procedure truly needs goes in last, on the user's computer, with `../privacy-check/scripts/substitute.py`. A code, a password, a combination, and a phone number never go in. The step says where the person gets it, such as "the number posted by the register".

## What the method stands on

`references/standard.md` holds the full standard, what the research changed, and the sources. `references/epa-sop.md` and `references/plain-language.md` are the verbatim extracts this tool builds and writes by. In short:

| Finding | Source | What the tool does |
|---|---|---|
| SOPs document "regularly recurring work processes", written concise, step by step, active voice, "you" implied. Detail enough for someone with basic knowledge working unsupervised. | EPA QA/G-6 1.2, 1.4, 2.1 | A standing procedure for recurring work. Every step an imperative. The temporary kind, for work that ends, carries over from the earlier version of this tool. |
| Title, ID, revision, date, approval on the first page. Review every 1 to 2 years. Purpose, scope, responsibilities, procedure, records. Warnings at the critical steps. | EPA QA/G-6 2.3, 2.5, 3.1, 4.1, 4.2 | The header and the parts in their order. Review by inside 24 months. |
| One action per step. The condition first with IF or WHEN and THEN. No "unless" or "except". No vague words. A check says what to do when it fails. Warnings come before their step and give no orders. | Sandia SAND2021-0153 4.1, 4.3, 4.12, 4.13, citing DOE-STD-1029-92 | The checker enforces each one. |
| Writers and readers read the same step differently. A reviewer writes down how they read each step. | SAND2021-0153 chapter 5, Matzen SAND2009-7522 | The most inconvenient reading pass, then a test by someone who did not write it. |
| Steps in the order done, numbered. "Must", not "shall". No "and/or". | Federal Plain Language Guidelines II.a, III | The extract ships in `plain-language.md`. |

## Before you draft

1. **Assume it already failed** and write three reasons before you build anything, in this procedure's terms: the new volunteer followed every step and left the shed unlocked, a tool came back broken and nobody was told, the sign out sheet was missing a name and the step never said what to do. Then check the draft against each.
2. **Ask only what changes the procedure,** one question at a time, from `references/intake.md`. Never put a candidate answer inside the question. Whether the work recurs, who does which steps, and what to do when a check fails are the questions this turns on.
3. **Say what you assumed** and mark it so the procedure cannot be approved without it being closed. Each gap or conflict in the notes is one numbered question in an `## Open questions` part at the end, after the steps, and the step it touches carries `[CONFIRM n]`. Only the ID, the revision, and the review date are proposed, and confirmed in one question. Every other missing value is an open question with no proposed answer. Every required part's content the notes do not give is an open question. A detail outside the required parts that a new person does not need is left out, not marked. `procedure_check.py` counts the marks. Never write that the rest is covered. `../think/scripts/precision_check.py` fails a procedure that claims it.
4. **Before it is approved:** the `red-team` agent, blind, with the procedure, `references/standard.md`, and an exemplar.

## Workflow

```
Procedure:
- [ ] 1. AI policy, then override, exemplars, Reference folder, INDEX.md read. One line on what the override changed
- [ ] 2. Kind: does the work recur (standing, Review by inside 24 months) or end on a date or an event (temporary, Expires)? A higher rule that covers the work is cited, and any departure stated at its step
- [ ] 3. Facts, one question at a time, from intake.md, only what the notes do not answer. Every gap and conflict becomes one numbered open question
- [ ] 4. Read back the numbered fact list: roles, steps in order, every condition with its number, every check with its failure path, hazards, records. The user confirms. Nothing else goes in
- [ ] 5. Read the exemplar for shape, the user's from step 1 first, then references/exemplar.md. Shape only, never its steps or wording
- [ ] 6. Draft in 00 Inbox in the parts and order below, each step written to standard.md, "How a step is written"
- [ ] 7. python3 <this skill's folder>/scripts/procedure_check.py "00 Inbox/<procedure>.md" exits 0. Where it fails a line that is right as the notes give it, keep the line and name the check in the reply. Never reword a fact to pass
- [ ] 8. python3 <this skill's folder>/../think/scripts/precision_check.py "00 Inbox/<procedure>.md" --directive. Fix each failure. Fix a warning only where it changes what the reader does
- [ ] 9. The inconvenient reading pass: python3 <this skill's folder>/scripts/procedure_check.py "00 Inbox/<procedure>.md" --readings, then for every step and the Done when, write the most inconvenient compliant reading and close each one that would leave the work undone, from the notes or with an open question. Rerun step 7
- [ ] 10. Strike pass: every sentence the reader would skip is cut (standard 3 and 10)
- [ ] 11. red-team agent, blind, before it is approved
- [ ] 12. Save: python3 _build/save_product.py "00 Inbox/<procedure>.md" "<topic folder>" --move
- [ ] 13. The reply: the path, the CONFIRM marks still open, and what the user does next: close each mark, have someone who did not write it follow it once and say where they hesitated, then get it approved
```

Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive` with its version and date appended. Name the file for its activity, such as `Closing the shop at night procedure.md`.

## The procedure (the saved file)

```
# <What the procedure does, such as Closing the Shop at Night>

Procedure ID: <ID>
Revision: <n>
Date: <Month D, YYYY>
Kind: <standing | temporary>
Review by: <Month YYYY, inside 24 months>        (standing)
Expires: <Month D, YYYY | the event that ends it>  (temporary)
Owner: <role>
Approved by: <role> (not yet approved)

## Purpose            what it gets done, one to three sentences
## Scope              when it is used, by whom, what it does not cover
## Responsibilities   each role, its steps, and any training or sign off it needs before working alone
## Definitions        (optional) terms a new person may not know
## What you need      items and where each is kept
## Before you start   (optional) what must be true before step 1
## Safety             (optional) hazards that last the whole procedure, with their consequence
## Steps              numbered 1, 2, 3, lettered substeps, WARNING / CAUTION / NOTE lines before their step
## If something goes wrong   (optional) IF ... THEN lines that fit under no one step, and who to tell
## Done when          the end state the person can see or count
## Records            what is kept, where, for how long
## References         (optional) [1], [2], each cited in the text
## Revision history   (optional) revision, date, what changed
## Open questions     (until approval) numbered questions for the owner, each marked [CONFIRM n] at its step
```

A step, as the standard writes it:

```
4. Count the loppers on the wall rack.
5. IF fewer than 6 loppers are on the rack, THEN write the missing count on the Saturday sheet.
6. Shed coordinator: IF a count was written in step 5, THEN text the board chair the count.

WARNING: A pruning saw hung blade out can cut the next person who reaches past it.

7. Hang each pruning saw with its blade toward the wall.
```

## Rules

- One action per step, its verb first. Two verbs only for a pair that is functionally related and done at the same time for one result (press and hold, sign and date).
- The condition first, logic words in capitals: IF, WHEN, THEN, AND, OR. Never "unless", "except", or "but" for a condition. Never AND and OR in one condition. Three conditions or more go in an if-then table.
- A number, a reading, or a thing the person can see in place of every judgment word ("as needed", "approximately", "properly", "enough"). Where the notes give no number, an open question, never a number from general knowledge.
- Every check step has its failure path under it, or in "If something goes wrong": what to do and whom to tell. The path ends in something the person can finish alone: what to do while waiting, and when to stop waiting. Where the notes give no fallback, that is an open question.
- A check comes after the step that sets what it is checked against.
- An item is described only as the notes describe it. The procedure never adds how a machine or a tool works.
- WARNING for harm to people, CAUTION for harm to equipment or product, NOTE for information. Each is a statement, never an order, and comes before its step. A hazard that lasts goes in Safety and again at its step.
- Steps in the order done. A cross reference names the step ("GO TO step 9") and never skips a warning or a step that must come first. A reference names a step that exists, never the step itself. The step numbers in Responsibilities match the role prefixes on the steps. Nothing comes after the step that ends the procedure, and an ending step on a condition carries STOP or GO TO.
- The notes outrank the request. Where the request asks for something the notes contradict, the procedure follows the notes and the conflict is an open question.
- Plain language by `references/plain-language.md`: "must", never "shall", no "and/or", the same term for the same thing, no semicolons in steps.
- A draft this tool writes reads "(not yet approved)". The user changes it after the approver signs.
- The tone the rules file sets governs the Purpose and Scope. Steps stay imperatives.
- No em or en dashes.
- When the rules file says `Label assisted work: yes`, the working file carries "Drafted with AI assistance (Dolan AI). The author owns the words." at the top, and a rendered copy carries it in the footer. "Ask me each time" means ask before each product, and the answer covers that product only.

## Scripts

- `scripts/procedure_check.py <procedure.md>`: reads the kind from the header, then fails a missing header line, a standing procedure with no Review by or one past 24 months, a temporary one with no Expires, a required part missing or out of order, steps out of sequence, a step that is not an imperative, two actions in a step, a condition after its action, "unless" or "except", an IF with no THEN, AND mixed with OR, a judgment word in a step or in Done when, a semicolon or "and/or" or "should" in a step, a role not in Responsibilities, a reference anywhere to a step that does not exist or a step that refers to itself, a check with no failure path, a callout that gives an order or has no step after it, a NOTE ahead of a WARNING, references not cited both ways, a name, a code or password, a phone number, an SSN shaped number, approval claimed while questions are open, a dash, and a step lifted from the exemplar. It warns on a role prefix on a step Responsibilities gives that role by another number, a step after the one that ends the procedure (close up, lock up and leave, end the shift), an ending step on a condition with steps after it and no STOP or GO TO, "make sure", a step with no stated standard, lowercase logic words, a negative condition, Records with no retention, open CONFIRM marks, and more than five inline marks. It fails a `[CONFIRM n]` with no question n.
- `scripts/procedure_check.py <procedure.md> --readings`: prints every step and the Done when as a worksheet for the most inconvenient compliant reading pass.
- `../think/scripts/precision_check.py <procedure.md> --directive`: sentence length, passives with no actor, soft quantifiers, vague deadlines, and coverage claims.

## Sources

- U.S. Environmental Protection Agency. Guidance for Preparing Standard Operating Procedures (SOPs), EPA QA/G-6, EPA/600/B-07/001, April 2007. Public domain. https://www.epa.gov/sites/default/files/2015-06/documents/g6-final.pdf
- Plain Language Action and Information Network. Federal Plain Language Guidelines, March 2011, Revision 1, May 2011. Public domain. https://digital.gov/guides/plain-language
- Greenwald-Yarnell, M. L., Gilmore, W., and Schutte, P. Technical Procedures Writer's Guide, SAND2021-0153, Sandia National Laboratories, 2021. Cited by name. https://www.osti.gov/servlets/purl/1761029
- U.S. Department of Energy. DOE-STD-1029-92 Change Notice 1, Writer's Guide for Technical Procedures, 1998. Cited by name, through SAND2021-0153.
- Matzen, L. E. Recommendations for Reducing Ambiguity in Written Procedures, SAND2009-7522, Sandia National Laboratories, 2009. Abstract read. https://www.osti.gov/biblio/976943
