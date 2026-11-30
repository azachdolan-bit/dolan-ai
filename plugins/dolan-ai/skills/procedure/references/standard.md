# The procedure standard

Chosen 29 Nov 26 under the build rule that each rewritten skill is researched before it is built. The user asked for the build to run on its own, so this standard was chosen while the user was away and is written here for the user's review.

## Contents

- What the research found
- What the research changed
- The standard
- The parts and their order
- How a step is written
- Where the sources disagree, and how the tool settles it
- Still not settled
- Sources

## What the research found

| Finding | Source | What the tool does |
|---|---|---|
| SOPs "detail the regularly recurring work processes that are to be conducted or followed within an organization." | EPA QA/G-6, April 2007, 1.2 (public domain) | The first question is whether the work recurs. Recurring work is a standing procedure. Work that ends on a date or an event is a temporary procedure with an Expires line. The EPA extract ships verbatim in `epa-sop.md`. |
| SOPs are written "in a concise, step-by-step, easy-to-read format", in "the active voice and present verb tense", and "The term "you" should not be used, but implied." | EPA QA/G-6 1.4 | Every step is an imperative sentence. The checker fails a step that opens with a pronoun, an article, or "please", a step that uses "should" or a passive with "will be" or "is to be", and a noun with no verb ("Grinder off."). It warns on any other opening word not on its verb list. |
| An SOP has "sufficient detail so that someone with limited experience with or knowledge of the procedure, but with a basic understanding, can successfully reproduce the procedure when unsupervised." "It is especially helpful if draft SOPs are actually tested by individuals other than the original writer before the SOPs are finalized." | EPA QA/G-6 2.1, 2.2 | The reader is a new person working alone. The reply tells the user to have someone who did not write it follow it once before it is approved. |
| SOPs are reviewed "on a periodic basis, e.g. every 1-2 years". Each page carries a short title and ID number, a revision number, a date, and a page count. The title page carries the title, ID, date, who it applies to, and who prepared and approved it. | EPA QA/G-6 2.3, 2.5, 3.1 | The header block carries ID, revision, date, owner, and approved by. A standing procedure carries a Review by date no more than 24 months after its date. The checker fails either one missing. |
| An administrative SOP covers purpose, applicability and scope, summary, definitions, responsibilities, procedure, criteria or checklists, and records management. A technical SOP adds health and safety warnings and cautions, "listed here and at the critical steps", and equipment and supplies. A referenced SOP that is not followed exactly has its change "specified in the SOP at the section where the other SOP is cited." | EPA QA/G-6 3.3, 4.1, 4.2 | The parts and their order below. A reference listed and not cited, or cited and not listed, fails. |
| "Remember that the checklist is not the SOP, but a part of the SOP." | EPA QA/G-6 2.4 | A tick box sheet is built from the steps, never in place of them. |
| An action step is "an imperative sentence", starts with "a singular present tense action verb", and identifies the item "precisely as it is in the facility". A step done by someone other than the main user names that person above the step. | Sandia SAND2021-0153, Technical Procedures Writer's Guide, 4.1 (cited by name) | One verb, its object, and what the object is called on its label. A role prefix ("Shift lead:") names a different performer. |
| A condition goes first: "IF or WHEN to present the condition", "THEN to present the action", AND and OR for combined conditions, and other words ("except", "unless", "but", "only") are not used for conditions. AND and OR are not mixed in one condition. Three or more conditions go in a list or a table. | SAND2021-0153 4.3, citing DOE-STD-1029-92 Change Notice 1 | The checker fails a condition after its action, "unless" or "except" in a step, an IF with no THEN, and AND mixed with OR. |
| "Multiple actions in the same step" increase the chance the second is missed. Two actions are acceptable only "if they are functionally related and HAVE TO be performed simultaneously to obtain a single result". | SAND2021-0153 Appendix C, reproducing the Procedure Professionals Association writer's manual | One action per step. The checker fails two action verbs joined by "and" or "then" unless they are a known pair (press and hold, sign and date). |
| "Avoid vague terms which are open to interpretation or require judgment on the part of the user": approximately, slowly, often, frequently, gradually, quickly, as or if required, as or if applicable, as or if needed, as or if desired. Avoid semicolons in steps. | SAND2021-0153 3.1.3 | The checker fails those words and a semicolon in a step, and says to state the number, the rate, or the condition. |
| Warnings alert to harm to people, cautions to harm to equipment or product, notes to supplemental information. Each comes before the step it applies to, states the hazard and its consequence, is written as a statement and not a command, and never holds an action. Warnings and cautions come before notes. | SAND2021-0153 4.13 | The checker fails a warning, caution, or note that gives an order, one that ends the steps with no step after it, and a note placed ahead of a warning. |
| A check step says what to do when the condition is not found. Acceptance criteria give the nominal value and the allowable range, and say what to do when they are not met. | SAND2021-0153 4.12, 4.15 | Every check step has an IF line for the failure, or the procedure has an "If something goes wrong" part. A "Done when" part states the end state in values the user can see. |
| Writers and readers interpret the same instructions differently. A reviewer from the intended audience writes down how they read each step so the writer can compare. | SAND2021-0153 chapter 5. Matzen, SAND2009-7522, Recommendations for Reducing Ambiguity in Written Procedures (abstract read) | The method the earlier version carried: read every step for its most inconvenient compliant meaning and close the ones that matter. The blind red-team agent repeats it. |
| "Present the steps chronologically, in the order your user and your agency will follow them." Numbered vertical lists for steps. "Must" for an obligation. No "and/or". The same term for the same thing throughout. | Federal Plain Language Guidelines, March 2011, Rev. 1 May 2011, II.a, III.a.1.iv, III.a.3.iv, III.a.3.vi, III.d.2 (public domain) | Steps in the order done, numbered. The extract ships verbatim in `plain-language.md`. |
| "If an exception or condition is just a few words, and seeing it first will avoid misleading users, put it at the beginning instead of the end." "Usually use the word if for conditions." The "if-then" table is "probably the most useful type of table". | Federal Plain Language Guidelines III.b.4, III.d.3 | The condition in a step is short and goes first. A long or many part condition becomes an if-then table. |

## What the research changed

The earlier version of this tool wrote one organization's directives in that organization's prescribed format: two types, numbered paragraphs with fixed titles and statements, an identification block, references cited both ways, a signature block, and an annual review. The method carries over: what the reader must do and for how long picks the kind, the parts go in a fixed order, the facts are confirmed before drafting, every reference listed is cited, the product names roles and never people, a checker runs on the draft, and every directive sentence is read for its most inconvenient compliant meaning.

The prescribed format is gone. A civilian standard operating procedure has no single format (EPA QA/G-6 3.0: "There is no one "correct" format"), so the parts come from EPA's administrative and technical SOP elements, and the step writing comes from the federal procedure writing guidance. Three things are new. The step is now the unit that is checked, not the paragraph: one action, a verb first, the condition first. A check step must say what to do when the check fails. And the review date is no more than two years out, from EPA, in place of an annual review.

The earlier version's two types become two kinds. Its permanent type is the standing procedure. Its brief term type, which canceled itself, is the temporary procedure with an Expires line.

## The standard

1. A procedure documents recurring work. The kind follows from whether it recurs: a standing procedure for work done again and again, reviewed by a date no more than 24 months after its date, or a temporary procedure for work that ends, with an Expires line giving the date or the event.
2. The reader is a person with basic knowledge who has not done this task and is working without a supervisor. The steps carry enough detail for that person.
3. The header carries the title, the procedure ID, the revision, the date in the form "December 3, 2026", the owner by role, and who approved it by role (or "not yet approved").
4. The parts go in the order in the next section. A required part is never left out. An optional part appears only when the notes give it content.
5. Steps go in the order they are done, numbered 1, 2, 3, with lettered substeps. Every step is written as the next section says.
6. A hazard present through the whole procedure goes in Safety. A hazard at one step goes as a WARNING (harm to people) or CAUTION (harm to equipment or product) immediately before that step, and repeats there if it is also in Safety. A NOTE adds information and never gives an order.
7. Every check step says what to do when the check fails, by an IF line under it or by an entry in "If something goes wrong". The path ends in something the person can finish alone. A check comes after the step that sets what it is checked against. "Done when" states the end state in things the user can see or count.
8. Facts come only from the user's notes and sources. A gap or a conflict in the notes is never filled. It is one numbered question in an Open questions part at the end, and the step it touches carries `[CONFIRM n]`. Only what a step cannot be done right without is marked. The user closes every question and deletes the part before the procedure is approved.
9. People are roles ("the shift lead", "the owner"), never names. A code, a password, or a combination never goes in the procedure. The procedure says where the user gets it.
10. A higher rule (a law, a health code, the organization's policy, the maker's manual) is listed under References and cited where it applies. Where the procedure departs from it, the step says how. Every reference listed is cited in the text, and every source cited is listed.
11. Plain language by the extract in `plain-language.md`: "must" for a requirement, no "shall", no "and/or", the same term for the same thing, short sentences.
12. Before approval, every step is read for its most inconvenient compliant meaning, and each reading that would leave the work undone is closed in the step. Someone who did not write the procedure follows it once.
13. The user's organization's own procedure format, read from the Reference folder or recorded in `Overrides/procedure.md`, outranks this standard, and the difference is named once.

## The parts and their order

| Part | Required | What it holds | Source |
|---|---|---|---|
| Header | yes | Title, Procedure ID, Revision, Date, Kind, Review by or Expires, Owner, Approved by | EPA G-6 2.5, 3.1 |
| Purpose | yes | What the procedure gets done, in one to three sentences | G-6 4.2 a |
| Scope | yes | When it is used, who uses it, and what it does not cover | G-6 4.2 b |
| Responsibilities | yes | Each role, the steps it does, and any training or sign off it needs before working alone | G-6 2.1, 4.2 e |
| Definitions | no | Terms the new person may not know | G-6 4.2 d |
| What you need | yes | Equipment, supplies, forms, and where they are | G-6 4.1 h |
| Before you start | no | What must be true before step 1 | SAND2021-0153 3.5 |
| Safety | no | Hazards present throughout, with their consequence | G-6 4.1 d and e |
| Steps | yes | The numbered steps | G-6 4.2 f |
| If something goes wrong | no | IF and THEN lines for failures that do not fit under one step, and who to tell | SAND2021-0153 4.12, 4.15 |
| Done when | yes | The end state the user can see or count | SAND2021-0153 4.15 |
| Records | yes | What is kept, where, and for how long | G-6 4.2 h |
| References | no | Every document cited, labeled [1], [2] | G-6 4.2, section 5 |
| Revision history | no | Revision, date, what changed | G-6 2.3 |
| Open questions | until approval | Numbered questions for the owner, one per gap or conflict in the notes, including a proposed ID or review date | standard 8 |

## How a step is written

- An imperative: a present tense action verb first, then its object, called what its label calls it. "Lock the front door."
- One action. Two verbs only for a known pair done together for one result (press and hold, sign and date).
- A condition first, in capitals for the logic words: "IF the hose reel leaks, THEN text the shed coordinator." (Invented, as every example here is.) WHEN for an event that will happen. AND or OR, never both in one condition. Three conditions or more go in an if-then table.
- No "unless", "except", or "but" for a condition. A positive condition where one exists ("IF the valve is open", not "IF the valve is NOT closed").
- Numbers, not judgment words: the count, the temperature, the time, the amount.
- A step done by another role opens with that role and a colon: "Shift lead: Count the drawer."
- No semicolon. No "should". No passive. No "and/or".
- A cross reference names the step: "GO TO step 9." It never sends the user past a warning or a step that must come first.

## Where the sources disagree, and how the tool settles it

- The plain language guidelines put a long condition after the main clause ("complete form 9-123 if you own more than 50 acres"). The procedure guides put every condition first. The guidelines also say a short condition goes first when "seeing it first will avoid misleading users". A step is acted on as it is read, so the condition goes first, and a long one becomes a list or an if-then table.
- The plain language guidelines speak to the reader as "you". EPA says "you" is implied, not written. Steps are imperatives with "you" implied. Purpose, Scope, and notes may use "you".
- The guidelines warn against all capitals and underlining for emphasis (III.d.5, in the extract). The procedure guides capitalize and underline the logic words. The tool capitalizes only IF, WHEN, THEN, AND, OR, NOT, and GO TO, and underlines nothing.
- EPA puts health and safety warnings in a section near the front and at the critical steps. The procedure guides put a warning in the precautions only when the hazard lasts the whole procedure. The tool does both: Safety for a hazard that lasts, and the warning again at the step.

## Still not settled

- Page layout, fonts, and tick box style are the organization's choice (EPA G-6 1.4). The tool writes the text and parts. A tick box sheet can be built from the steps on request.
- EPA QA/G-6 3.1 also puts the organization's name, who prepared the procedure, and signatures with dates on the title page, and 2.5 adds a page count. Those belong to the user's template and the signing, so the tool leaves them out and the user's override can add them.
- The temporary kind is not from EPA, which covers recurring work only. It carries over from the earlier version of this tool, whose brief term type canceled itself.
- SAND2021-0153 section numbers here are the body headings. Its table of contents numbers some sections differently.
- DOE-STD-1029-92 is listed by DOE as replaced by voluntary consensus standards, which are copyrighted. Its rules are read here as the Sandia guide reports them, not from the DOE text.
- The Procedure Professionals Association writer's manual is copyrighted and was not read. Its error traps are known here only as the Sandia guide reproduces them.

## Sources

- U.S. Environmental Protection Agency. Guidance for Preparing Standard Operating Procedures (SOPs), EPA QA/G-6, EPA/600/B-07/001, April 2007. A work of the U.S. government, public domain. Read in full 29 Nov 26. https://www.epa.gov/sites/default/files/2015-06/documents/g6-final.pdf
- Plain Language Action and Information Network. Federal Plain Language Guidelines, March 2011, Revision 1, May 2011. Public domain. Current home: https://digital.gov/guides/plain-language. Copy read 29 Nov 26: https://www.fai.gov/sites/fai/files/2016-12-22-Federal-Rulemaking-VAAR-FederalPLGuidelines.pdf
- Greenwald-Yarnell, M. L., Gilmore, W., and Schutte, P. Technical Procedures Writer's Guide, SAND2021-0153, Sandia National Laboratories, January 2021. Written under a federal contract, so cited by name and paraphrased, with short quotations. https://www.osti.gov/servlets/purl/1761029
- U.S. Department of Energy. DOE-STD-1029-92 Change Notice 1, Writer's Guide for Technical Procedures, December 1998. Cited by name, through SAND2021-0153. https://standards.doe.gov/
- Matzen, L. E. Recommendations for Reducing Ambiguity in Written Procedures, SAND2009-7522, Sandia National Laboratories, November 2009. Abstract read, full text not read. https://www.osti.gov/biblio/976943
