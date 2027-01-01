# The memo standard

Chosen 29 Nov 26 under the build rule that each rewritten skill is researched before it is built. The plugin's author asked for the build to run on its own, so this standard was chosen while the author was away and is written here for the author's review.

## Contents

- What the research found
- What the research changed
- The standard
- The four kinds and their parts
- Where the sources disagree, and how the tool settles it
- Still not settled
- Sources

## What the research found

| Finding | Source | What the tool does |
|---|---|---|
| "Start by stating the document's purpose and its bottom line. Eliminate filler and unnecessary content. Put the most important information at the beginning and include background information (when necessary) toward the end." | Federal Plain Language Guidelines, March 2011, Rev. 1 May 2011, section II (public domain) | The first sentence or two of every memo carry the bottom line: the ask, the decision and the recommended answer, or the news. The checker fails an opening that starts with background. |
| The guidelines are the official guidelines for the Plain Writing Act of 2010, written by federal employees (PLAIN). | plainlanguage.gov, now digital.gov | The writing rules here stand on them, and the extract ships verbatim in `plain-language.md`. |
| Paragraphs of "no more than 150 words in three to eight sentences" and "never longer than 250 words". One topic in each paragraph, opened by a topic sentence. | Federal Plain Language Guidelines III.c.1, c.3, c.4 | The checker warns past 150 words and fails past 250. |
| "must" for an obligation, "must not" for a prohibition, "may" for discretion, "should" for a recommendation. "Shall" is "imprecise". | Federal Plain Language Guidelines III.a.1.iv | The checker warns on "shall". |
| Active voice, short sentences, omit unnecessary words ("in order to" becomes "to"). | Federal Plain Language Guidelines III.a.1.i, III.a.3.ii, III.b.1 | `qc-gates/scripts/precision_check.py` runs on every draft. The checker warns on the guidelines' own "don't say" phrases, and separately on a house list of stock phrases the guidelines do not name. |
| "The memorandum format is used for official internal correspondence; that is, with individuals or organizations within the Department." Heading lines MEMORANDUM FOR, ATTENTION, THROUGH, FROM, SUBJECT. The FROM line carries the signer's name, title, and office. "The subject line briefly states the content of the memorandum." | HUD Handbook 2221.1 REV-7, Departmental Correspondence Handbook, March 2012, 3-2, 3-7 to 3-11 (public domain) | The heading parts and their order. A FROM line without a title fails. A subject too short or too generic to file fails. |
| An approval block reads Approve, Disapprove, Date, and Comments. A concurrence block reads Concur, Nonconcur, Date, and Comments. Attachments and courtesy copies are noted after the body. | HUD 2221.1, 3-13 to 3-16 | A block missing Approve, Disapprove, or Date fails, and a memo's block without Comments warns. A memo that asks for approval with no block fails. An attachment mentioned in the text with no attachment line fails. An empty cc line fails. |
| An action memorandum carries SUBJECT: ACTION, ACTION BY (the date the action must be done), ISSUE, FACTS, RECOMMENDATION, PROS, CONS, CONTACT, and DECISION with Approve, Disapprove, and Date. An information memorandum carries SUBJECT: INFORMATION, PURPOSE, FACTS, and CONTACT, and no decision block. | HUD 2221.1, 4-9 and 4-10, Exhibits 4-8 and 4-10 | The two kinds a supervisor reads, each with its parts in HUD's order. A missing part fails. A decision block on an information memorandum fails. |
| "A memorandum addressed to the "File", documents significant information that is otherwise not documented. Follow the format of an internal memorandum. Place the word "File" opposite the "TO" line." The date is the month spelled out, the day, and the year, "e.g., January 31, 2003". Attachments are listed "in the order mentioned in the text", numbered when there are two or more. | U.S. Department of State, Foreign Affairs Handbook, 5 FAH-1 H-312.3, H-325.1, H-325.9, 31 Jul 2002 (public domain) | The memo to file as a fourth kind. The checker fails a date in any other form. |
| A memo's opening states its purpose, the discussion leads with the most important information, and the closing states the action the writer wants. A summary is needed only past one page. | Purdue OWL, Parts of a Memo (cited by name) | The action and its date come first, by the rule above. A memo past about one page warns. |
| A high impact version of a memo took 17 to 23 percent less time to read than the bureaucratic version, was understood better, and was reread less. | Suchan and Colucci, 1989, Management Communication Quarterly 2(4), abstract only | Support for the guidelines' order. The study compared a whole style, so it does not isolate answer first. The checker's rule rests on the guidelines. |

## What the research changed

The earlier version of this tool carried thirteen formats from two service publications, each with its own captions, signature rules, and date styles. A government employee writing to a team or a supervisor needs four: a memo that tells the team something or asks for approval, an action memo that gets a decision, an information memo that prepares the reader, and a memo to file. The federal civilian handbooks print the same four shapes. The method carries over unchanged: one purpose, one kind, the kind's parts in its order, facts from the user confirmed before drafting, and a checker on the result.

Two things are new. Answer first is now checked, not advised, because the plain language guidelines put the bottom line at the start. And HUD's action memorandum orders ISSUE before FACTS but says nothing about what the ISSUE holds, so the tool puts the decision and the recommended answer in the ISSUE's first two sentences. That keeps HUD's order and meets the guidelines.

## The standard

1. One purpose, one kind. The kind follows from what the reader does with the memo: approve or decide (action memo, or a memo with an approval block), know before a meeting (information memo), act on an instruction or a change (memo), or keep a record (memo to file).
2. The bottom line comes first. In a memo, the first paragraph states the ask, the change, or the news, with its date. In an action memo, the ISSUE's first two sentences state the decision asked and the recommended answer. In an information memo, the PURPOSE states the point and that no decision is needed. In a memo to file, the first sentence states when, who by role, and what happened. Background goes after it, or is cut.
3. The heading is MEMORANDUM FOR (or TO), then ATTENTION and THROUGH if used, then FROM, then SUBJECT, with the date above or on the first line in the form "December 3, 2026". FROM carries a name or label, a title, and an office.
4. The subject states the content specifically enough to file. An action memo's subject starts "ACTION:" and states the action requested. An information memo's starts "INFORMATION:". HUD prints a double hyphen after the word. This tool uses a colon, because the house rule bars dashes.
5. Every part the kind prints, in the order printed (see the next section). An action memo's RECOMMENDATION is one action the reader can approve or disapprove. Its CONS are the real arguments against. Its ACTION BY date is the date the action is needed, with the reason for that date in the ISSUE.
6. A memo that asks for approval carries the approval block, and the ask is in its first paragraph. An information memo and a memo to file carry no decision block.
7. Plain language, by the extract in `plain-language.md`: short sentences in active voice, "must" for a requirement and never "shall", one topic per paragraph, paragraphs under 150 words and never over 250, lists for steps or items, no filler.
8. Facts come only from the user's notes and the documents the user names and the session has read. A figure the user has not confirmed is marked as unconfirmed in the memo, and the open question goes on its own numbered CONFIRM line in one part at the end of the working file, never above the memo, closed before sending. A value the notes give is never replaced by a placeholder. A figure the tool computes is shown with its arithmetic or left out. Nothing is filled in from general knowledge.
9. A memo about one person's health, conduct, performance, or leave is a personnel record. The agency's own process governs it, and the tool does not draft it. Agency markings for sensitive or predecisional content follow the agency's rules, and the tool asks whether one applies.
10. Another person is a role ("the Building Services manager") or a working label (`<PERSON>`, `<SUPERVISOR>`), never a name. Names go in on the user's computer with `privacy-check/scripts/substitute.py`.
11. Attachments mentioned in the text are listed after the body, in the order mentioned, numbered when there are two or more. A cc line names at least one recipient.
12. The user's organization's own correspondence manual, read from the Reference folder or recorded in `Overrides/memo.md`, outranks this standard, and the difference is named once.

## The four kinds and their parts

| Kind | Read from | Parts, in order |
|---|---|---|
| memo | the SUBJECT has no ACTION or INFORMATION prefix and the addressee is not File | heading, body paragraphs (bottom line first), Attachment(s), cc, optional approval or concurrence block |
| action memo | SUBJECT: ACTION: | heading, ACTION BY, ISSUE, FACTS, RECOMMENDATION, PROS, CONS, CONTACT, Attachment(s), cc, DECISION (Approve, Disapprove, Date) |
| information memo | SUBJECT: INFORMATION: | heading, PURPOSE, FACTS, CONTACT, Attachment(s), cc |
| memo to file | MEMORANDUM FOR: File | heading, the record (date, who by role, what was said or decided, action underway), Attachment(s) |

CONTACT is a person who can answer questions, with a phone extension or an email address, or the placeholder for one.

## Where the sources disagree, and how the tool settles it

- HUD's action memorandum puts FACTS before RECOMMENDATION. The guidelines put the bottom line first. The tool keeps HUD's order and puts the recommendation in the ISSUE's opening. An override can move RECOMMENDATION up, and the checker then warns on the order and does not fail.
- HUD writes action and information memorandums for its two senior executives. The tool uses their shape for a memo to any supervisor. That is an adaptation, named here.
- HUD Exhibits 4-8 and 4-10 ask for the contact's telephone number with the extension and the email address. The checker fails a contact with neither and warns on one without the other.
- HUD and State differ on the heading word (MEMORANDUM FOR against TO). The checker accepts either. The user's own manual decides.
- HUD capitalizes the main words of a subject. State does not say. The checker warns, never fails.

## Still not settled

- Office codes, letterhead, fonts, and margins are agency specific (HUD 3-3 to 3-5, State H-321 to H-323). The tool writes the memo's text and parts. It does not lay out letterhead. The user's template or manual governs the page.
- Clearance and concurrence routing is agency specific (HUD 3-18, State H-325.10). The tool asks who clears it and records the answer. It does not guess.
- Email memos. None of the three sources rules on a memo sent as the body of an email. The tool writes the same parts as plain text and asks the user how the office sends it.

## Sources

- Plain Language Action and Information Network. Federal Plain Language Guidelines, March 2011, Revision 1, May 2011. Public domain, a work of the U.S. government. Current home: https://digital.gov/guides/plain-language. Former home: https://plainlanguage.gov/guidelines/. Copy read 29 Nov 26: https://www.fai.gov/sites/fai/files/2016-12-22-Federal-Rulemaking-VAAR-FederalPLGuidelines.pdf
- U.S. Department of Housing and Urban Development. Handbook 2221.1 REV-7, Departmental Correspondence Handbook, March 2012. Chapters III and IV. Public domain. https://www.hud.gov/sites/documents/22211chch.pdf
- U.S. Department of State. Foreign Affairs Handbook, 5 FAH-1 H-310 and H-320, Correspondence, TL:CH-4, 31 Jul 2002, archived copies. Public domain. https://webharvest.gov/peth04/20041017091724/http://foia.state.gov/masterdocs/05fah01/CH0310.pdf and https://webharvest.gov/peth04/20041017091724/http://foia.state.gov/masterdocs/05fah01/CH0320.pdf. The current handbook is at https://fam.state.gov/fam/05FAH01/05FAH010320.html and refused automated reading on 29 Nov 26, so the archived text is the one quoted.
- Purdue Online Writing Lab. Parts of a Memo. Copyrighted, cited by name only. https://owl.purdue.edu/owl/subject_specific_writing/professional_technical_writing/memos/parts_of_a_memo.html
- Suchan, J., and Colucci, R. (1989). An analysis of communication efficiency between high-impact and bureaucratic written communication. Management Communication Quarterly, 2(4). Abstract read, full text not read. https://doi.org/10.1177/0893318989002004002
