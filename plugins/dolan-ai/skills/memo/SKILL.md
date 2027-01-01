---
name: memo
description: >
  Use when the user says "write a memo", "memo to", "decision memo", "point paper", "talking paper",
  "information paper", or "position paper". Writes a work memo or an MCTP 3-30A staff paper, answer first.
  For a memorandum for the record, use naval-letter. For a feedback conversation, use feedback-record.
metadata:
  version: "0.3.0"
  tier: "signed"
---

# Memo

A memo exists so the reader can act without going back to the writer. It fails in three ways: the reader has to dig for what is asked, the memo says something the writer's notes do not, or it is the wrong kind for what the reader does with it. One purpose, one kind, its parts in its order, the bottom line first.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: every fact, number, and date comes from the user's notes or from a document the user names and this session has read. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Your own material (read first, every time)

1. `Overrides/memo.md` in the working folder, if it exists: the reader's habits, the office template, where the recommendation goes. Say in one line what it changed.
2. `Reference/Exemplars/memo/`, if it has files. The user's approved memos come before `references/exemplar.md`. The exemplar is located first and read only after the fact list is confirmed (workflow step 5), so its facts never stand in for the user's.
3. The Reference folder, for the user's own agency correspondence manual. It outranks this tool's standard. Name the difference once.
4. INDEX.md: search for an existing version of this memo before drafting (standard 11). Underscore folders are not indexed. When the user brings a draft, ask whose it is before reviewing it. A memo the reader sent back is revised from the reader's comments, and the old version moves to `_archive`.
5. The rules file's AI policy line, before any employer material goes into the session (standard 13). Where the policy forbids it, stop and say so.
6. Another person is a role ("the Building Services manager") or the working label the rules file records, `<PERSON>` by default. Where several must be told apart: `<SUPERVISOR>`, `<PERSON_1>`. The user's own name, extension, and email go in as the notes give them. A value the notes give is never replaced by a placeholder. `<AUTHOR>`, `<EXT>`, and `<EMAIL>` stand only for a detail the notes leave out, or one the rules file's Identity section keeps out of outputs (then say so in the reply and run the check without `--notes`). Each label goes in last, on the user's computer, with one run of `privacy-check/scripts/substitute.py <file> --label "<LABEL>"` per label.

## What the method stands on

`references/standard.md` holds the full standard, what the research changed, and the sources. `references/plain-language.md` is the verbatim extract of the Federal Plain Language Guidelines this tool writes by. In short:

| Finding | Source | What the tool does |
|---|---|---|
| "Start by stating the document's purpose and its bottom line." Background goes toward the end. | Federal Plain Language Guidelines, section II | The first two sentences carry the ask, the decision and the recommended answer, or the news. Background first fails. |
| Memo heading, FROM with name, title, and office, a subject that states the content, approval and concurrence blocks. Action and information memorandums with fixed parts. | HUD Handbook 2221.1 REV-7, chapters III and IV | The four kinds and their parts, in HUD's order. |
| The memo to file records what is otherwise not documented. The date spells out the month. | State 5 FAH-1 H-312.3 and H-325.1 | The fourth kind. The date as December 3, 2026. |
| Paragraphs under 150 words, never over 250. "must", not "shall". Active voice. | Federal Plain Language Guidelines III | The checker and the precision check enforce them. |
| A high impact version of a memo took 17 to 23 percent less time to read than the bureaucratic version, and was understood better. | Suchan and Colucci, 1989, abstract | Support for the guidelines' order. The study tested a whole style, not answer first alone. |

## Marine staff papers

When a Marine staff or command asks for a point paper, a talking paper, a position/decision paper, or an information paper, the paper follows MCTP 3-30A, *MAGTF Command and Staff Action* (28 Jul 2020), chapter 3 and appendices A, B, C, and E. Read `references/staff-papers.md` first. It quotes the publication word for word, rule by rule, each under an ID, and the checker's flags carry the same IDs.

| Paper | What the reader does with it | Parts, in the appendix's order |
|---|---|---|
| Position/decision paper, Appendix A | Decides, or sets an official position [SP-PD1] | Classification, code, date, caption, Subj, 1. Purpose (opens with the BLUF), 2. Major Points (each one sentence), 3. Discussion, 4. Recommendation, decision block, Prepared by, Approved by [SP-A1] to [SP-A5] |
| Point paper, Appendix B | Is reminded of a subject they already know, one page [SP-PP1] | Code, date, caption, To, Subj, 1. BACKGROUND, 2. DISCUSSION (references cited), 3. RECOMMENDATION, Prepared by and Approved by [SP-B0] to [SP-B4] |
| Talking paper, Appendix C | Speaks from it at a meeting, with nothing else in hand [SP-TP1] | Classification, code, date, caption, FOR USE BY (a title), SUBJECT, BACKGROUND, DISCUSSION, RECOMMENDATION, APPROVAL, ACTION OFFICER [SP-C1] to [SP-C7] |
| Information paper, Appendix E | Prepares for a meeting or discussion, decides nothing [SP-IP1] | Classification, code and date at the upper right, caption, Subject, 1. Purpose, 2. Key Points in tick and bullet, Prepared by. No address or signature block [SP-IP3] |

- **Which paper** is the reader's call, or the staff's. Ask which paper was asked for when the request does not say. A decision with options and a recommendation is a position/decision paper. A memorandum for the record is not one of these: naval-letter builds and checks it, to SECNAV M-5216.5 and MCTP 3-30A Appendix D, which agree [SP-D1]. A Marine who asks for a memo to file gets the memorandum for the record, through naval-letter.
- **Unclassified only.** The paper is marked UNCLASSIFIED only after the user confirms it is. Material marked anything else, or that privacy-check's Marine card puts in its never tier, stops the work before drafting: hand to privacy-check, which quotes its sources [SP-X1].
- **The command's own staff SOP** outranks the appendix. MCTP 3-30A says so itself [SP-0]. Read it from the Reference folder or `Overrides/memo.md`, and name the difference once.
- **When you tell the user a format rule,** or the checker flags one, name its page or appendix paragraph and quote the words from `references/staff-papers.md`, word for word, inside quotation marks. Never quote from memory. When the rule is the tool's own (an SP-X ID), say so and say why.
- **An unconfirmed fact** goes into the paper as "not confirmed", in the third person, never "I have not confirmed", and never as a reason for the recommendation. The open question names it at the end of the working file.
- **Everything else in this skill still applies:** facts from the notes only, read back before drafting, open questions in one numbered part at the end, another person a billet or a label, no dashes. The draft is plain text in `00 Inbox`, and `scripts/staff_paper_check.py` replaces `memo_check.py` for it.

## Before you draft

1. **Assume it already failed** and write three reasons in the reply before you build anything, in this memo's terms: the supervisor said no because the cost was buried, the team missed the deadline because it was in paragraph four, the record was useless because it argued. Then check the draft against each.
2. **Ask only what changes the memo,** one question at a time, from `references/intake.md`. Never put a candidate answer inside the question. Which kind, what the reader does with it, and whether this reader can approve it are the questions this turns on.
3. **Say what you assumed** and mark it so the memo cannot be sent without it being closed. The memo text states an unconfirmed fact in plain words ("I have not confirmed the current balance."). The open questions go in one numbered part at the end of the working file, under `OPEN QUESTIONS (delete before sending)`, each a numbered `[CONFIRM: ...]` line naming the sentence it governs. Never above the memo: the ask stays the first thing the reader sees. Closing one means correcting that sentence and deleting the line, and the part goes when the last one closes. Never write that the rest is covered. `../qc-gates/scripts/precision_check.py` fails a memo that claims it.
4. **Before it is signed:** the `red-team` agent, blind, with the memo, `references/standard.md`, and an exemplar.

## Workflow

```
Memo:
- [ ] 1. Override, exemplars, Reference folder, INDEX.md, AI policy read. One line on what the override changed
- [ ] 2. The kind, from what the reader does with it: decide (action memo, or a memo with an approval block), know before a meeting (information memo), act on a change (memo), keep a record (memo to file). For a Marine staff: the staff paper asked for, from "Marine staff papers", or naval-letter for a memorandum for the record
- [ ] 3. Facts, one question at a time, from intake.md, only what the notes do not answer
- [ ] 4. Read back the numbered fact list. The user confirms. Nothing else goes in
- [ ] 5. Read the exemplar for shape, the user's from step 1 first, then references/exemplar.md. Shape only, never its facts or wording
- [ ] 6. Draft in 00 Inbox as plain text, in the kind's parts and order (standard.md, "The four kinds and their parts"), bottom line in the first two sentences
- [ ] 7. python3 <this skill's folder>/scripts/memo_check.py "00 Inbox/<memo>.txt" --notes "<notes file>" exits 0. For a staff paper: python3 <this skill's folder>/scripts/staff_paper_check.py "00 Inbox/<paper>.txt" exits 0, and each flag is explained to the user with its quoted source
- [ ] 8. python3 <this skill's folder>/../qc-gates/scripts/precision_check.py "00 Inbox/<memo>.txt" and fix what it finds. Its acronym warnings on the heading words (MEMORANDUM, FOR, FROM, SUBJECT) and on labels are expected
- [ ] 9. Strike pass: every sentence the reader would skip is cut (standard 3 and 10)
- [ ] 10. red-team agent, blind, before it is signed
- [ ] 11. Save: python3 _build/save_product.py "00 Inbox/<memo>.txt" "<topic folder>" --move
- [ ] 12. The reply: the path, the three failure reasons, each open question, and what the user does before sending (close the CONFIRM lines, fill the date, put names in with substitute.py, then python3 <this skill's folder>/scripts/memo_check.py <file> --final, or staff_paper_check.py <file> --final for a staff paper)
```

Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive` with its version and date appended. Name the file for its subject and kind, such as `Conference Room B display action memo.txt`. Plain text keeps the labels and the decision lines intact in any viewer. Ask how the office sends memos (paper, a template, the body of an email) and fit the same parts to it.

## The memo (the saved file)

```
<Month D, YYYY>, or <DATE> when the date is set at signing

MEMORANDUM FOR: <addressee, title, office>
THROUGH: <if used>
FROM: <writer, title, office>
SUBJECT: <ACTION: or INFORMATION: when that kind> <what it is about, specific enough to file>

<then the kind's parts, in order:>
memo:              body paragraphs, bottom line first, then Attachment(s), cc, and an approval block if approval is asked
action memo:       ACTION BY, ISSUE, FACTS, RECOMMENDATION, PROS, CONS, CONTACT, Attachment(s), cc, DECISION
information memo:  PURPOSE, FACTS, CONTACT, Attachment(s), cc
memo to file:      MEMORANDUM FOR: File, then the record: the date, who by role, what was said or decided, the action underway

OPEN QUESTIONS (delete before sending)     (only while one is open, always last)
1. [CONFIRM: <open question>, governs the sentence "<sentence>">
```

The decision block on an action memo, as HUD Exhibit 4-8 prints it. A memo's approval block adds a Comments line under it (HUD Figure 3-3).

```
____________________  ____________________  ____________
Approve               Disapprove            Date
```

## Rules

- The bottom line is in the first two sentences. In an action memo the ISSUE asks the question, gives the recommended answer, and gives the reason for the ACTION BY date. Background goes after it, or is cut.
- One kind per memo. An information memo asks for nothing. A memo to file records and does not argue. A decision goes in an action memo or a memo with an approval block. When the reader asked for options and no recommendation, send an information memo with the options in the FACTS.
- An action memo recommends one action the reader can approve or disapprove. Its PROS carry the strongest benefits the notes give. Its CONS carry the arguments against and the alternative the user named. Where the user named none, ask, and mark the gap. What happens on a no is its own sentence in the FACTS. The RECOMMENDATION states the action in full. The PROS and CONS argue from the FACTS without restating them in full.
- Facts from the notes only. An unconfirmed figure says so in the memo. A total or a difference the notes do not give appears only with its arithmetic. No day of the week or commitment by the writer that the notes do not give. No attachment the user has not named.
- A memo about one person's health, conduct, performance, or leave is a personnel record. Stop and say the agency's own process governs it. The tool does not draft it.
- Agency markings for sensitive or predecisional content follow the agency's own rules. Ask whether one applies. Never add or drop one.
- Plain language by `references/plain-language.md`: short sentences, active voice, "must" and never "shall", one topic per paragraph, lists for steps. American spelling.
- The tone the rules file sets governs. Plain is not curt: complete, courteous sentences.
- Attachments mentioned in the text are listed after the body, numbered when there are two or more.
- No em or en dashes, and no hyphen used as a dash. HUD prints a double hyphen after ACTION and INFORMATION in the subject. This tool writes a colon.
- When the rules file says `Label assisted work: yes`, the working file carries "Drafted with AI assistance (Dolan AI). The author owns the words." at the top, and a rendered copy carries it in the footer. "Ask me each time" means ask before each product, and the answer covers that product only.

## Scripts

- `scripts/memo_check.py <memo.txt> [--notes <notes file>] [--final]`: reads the kind from the memo, then fails background first, a missing part, a FROM line without a title, a vague subject, a date not in month day, year form, a missing, incomplete, or misplaced decision block, an ask with no decision block, a recommendation that offers options, CONS that deny any downside, an ACTION BY date before the memo, a contact with no way to reach anyone, an attachment mentioned and not listed, a paragraph over 250 words, a memo to file that argues or opens without a date, a name in the heading, a courtesy title with a surname, personal data beside a possible name, a dash, and wording lifted from the exemplar. It warns on "shall", filler, British spelling, a possible name in the text, open CONFIRM lines, and length. It fails a CONFIRM line above the memo and an open question that is not numbered. With `--notes`, a placeholder (`<EXT>`, `<PHONE>`, `<EMAIL>`) whose value the notes give fails. With `--final`, an open CONFIRM line or a placeholder date fails.
- `scripts/staff_paper_check.py <paper.txt> [--final]`: reads the staff paper from its caption, then fails a marking other than UNCLASSIFIED, a missing code, date, or subject, a part the MCTP 3-30A appendix prints and the paper lacks, a Purpose with no BLUF, a major point of more than one sentence, a missing or incomplete decision block, a talking paper that points to backup material, an information paper that refers to an enclosure, a paper past two pages where the appendix sets two as the limit, and a dash. It warns past one page, on long point paper sentences, on an acronym never spelled out, and on a possible name. A memorandum for the record fails with a pointer to naval-letter. Every flag ends with its ID in `references/staff-papers.md`. With `--final`, a placeholder date or an open question fails.
- `../qc-gates/scripts/precision_check.py <memo.txt> --directive`: sentence length, passives with no actor, soft quantifiers, vague deadlines, and coverage claims. The flag goes after the file, for a memo that tells the team what to do.

## Sources

- U.S. Marine Corps. MCTP 3-30A, MAGTF Command and Staff Action, 28 Jul 2020, chapter 3 and appendices A to E. Distribution Statement A. https://www.marines.mil/News/Publications/MCPEL/ (quoted word for word in `references/staff-papers.md`)

- Plain Language Action and Information Network. Federal Plain Language Guidelines, March 2011, Revision 1, May 2011. Public domain. https://digital.gov/guides/plain-language
- U.S. Department of Housing and Urban Development. Handbook 2221.1 REV-7, Departmental Correspondence Handbook, March 2012. https://www.hud.gov/sites/documents/22211chch.pdf
- U.S. Department of State. Foreign Affairs Handbook, 5 FAH-1 H-310 and H-320, 31 Jul 2002, archived. https://webharvest.gov/peth04/20041017091724/http://foia.state.gov/masterdocs/05fah01/CH0320.pdf
- Purdue Online Writing Lab. Parts of a Memo. Cited by name.
- Suchan, J., and Colucci, R. (1989). An analysis of communication efficiency between high-impact and bureaucratic written communication. Management Communication Quarterly, 2(4). https://doi.org/10.1177/0893318989002004002
