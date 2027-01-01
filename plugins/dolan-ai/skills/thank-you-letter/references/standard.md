# The thank-you letter standard

## Contents

What the research found · What the research changed · The standard (1 The act, 2 The words, 3 Facts and people, 4 Form) · Gates · Sources

Chosen 30 Nov 26 under the build rule that each rewritten skill is researched before it is built. The plugin's author asked for the build to run on its own, so this standard was chosen while the author was away and is written here for the author's review.

The tool serves a thank-you from one person to another for one thing they did: a manager to a team member who covered a busy week, a volunteer lead to a volunteer, a student to a classmate or a mentor. It comes in two forms. A note is text for an email or a card. A letter is printed, signed, and sometimes copied to the person's file, and it is built with the `letter` skill's scripts to that skill's block format.

## What the research found

| Finding | Source | What the tool does |
|---|---|---|
| "There are many ways to acknowledge good performance, from a sincere "Thank You!" for a specific job well done to granting the highest level, agency-specific honors". | U.S. Office of Personnel Management, Performance Management Cycle: Rewarding (public domain) | One specific act per letter. A thank-you for "everything this year" is not this tool's product. |
| Informal recognition in the "I" format: "I saw what you did", "I appreciate it", "It's important", "It makes me feel....". The award should match the achievement and come as soon as possible after it. Praise can also be given about the employee to another manager. | OPM, The Power of Positive Feedback, summarizing Bob Nelson's 1997 workshop (public domain page, Nelson's book cited by name only) | The order of the letter: the act and the thanks, why it mattered, what it meant to the writer. The words stay the size of the act. A copy to the person's manager is offered when the user has not said. |
| In 370 recorded expressions of gratitude, praise of the other person's actions ("other-praising") predicted the person feeling understood, positive, and loved. Talk of the expresser's own benefit did not, once other-praising was controlled. Correlational. | Algoe, Kurtz, and Hilaire, 2016, Social Psychological and Personality Science 7(7) | The act is told with "you" as the subject and a past tense verb. The writer's benefit comes after it, never in place of it. The check fails a body with no "you did" sentence and warns when the writer talks about themselves more than about the person. |
| Praise reads as insincere "when it is overly general, highly effusive, or contradicted by other words or behaviors". Descriptive praise ("I like the way you are sorting by shape") carries information that "Great!" does not. Praise works best when it credits causes the person controls. A review of studies with children, applied here to adults by analogy. | Henderlong and Lepper, 2002, Psychological Bulletin 128(5) | No effusive or generic words. No praise of a trait in place of the act. The check warns on each and counts the thanks. |
| A thank-you roughly doubled the chance that a helper gave more help (25 to 55 percent, and 32 to 66 percent, in two experiments), through the helper feeling socially valued. In the first experiment the thank-you carried a request to help again, and the second measured help to a different person. | Grant and Gino, 2010, Journal of Personality and Social Psychology 98(6), read in summaries of the paper | The letter says what the act made possible for the people it helped. The study does not support the rule that a thank-you asks for nothing. That rule is a tool choice (section 2.4). |
| People who wrote gratitude letters underestimated how positive the recipient would feel and overestimated how awkward it would be. Recipients cared about warmth more than about how well the letter was written. | Kumar and Epley, 2018, Psychological Science 29(9) | Plain and warm beats polished. No apology for writing, no hedging, no throat clearing. The check warns on each. |
| Generic, repeated appreciation loses its effect. Thanks makes people feel appreciated when it is thoughtful and specific, and it fits best when it matches whether the person prefers public or private thanks. | Kong, Sheridan, Belkin, Ambrose, and Becker, 2025, Journal of Management, as reported by the University of Colorado Boulder | No stock phrase that would fit any person. A copy to a file or a manager only when the user wants it. |
| Purpose first, "you" for the reader, one idea per sentence, short paragraphs, no filler. | Federal Plain Language Guidelines (public domain), carried by the `letter` skill | The thanks is in the first paragraph. The letter form is built and checked with the `letter` skill's scripts. |

## What the research changed

**Against the old version.** The old tool wrote a three paragraph letter that went into a person's service record, in a service letter format, signed by a senior. What carries: one event per letter, at least one count, a sentence that names the person's specific role, thanks stated once, a strike list of inflated words, nothing about the person beyond the event, and one line offering a bigger form of recognition when the facts reach it. What changed: the format is a block letter built with the `letter` skill's scripts, or a short note for email or a card. The research added five things the old version did not have. The act is told with "you" as the subject (other-praising). The letter says why the act mattered and then what it meant to the writer, in that order (OPM's "I" format). It asks for nothing. It does not apologize or hedge. Every number, date, month, weekday, and named thing in the body is checked against the user's notes by script. The old version required a date. This one warns without one, because a note to a volunteer may say "Saturday" and be right.

**Tool choices, for the author's review.** A thank-you asks for nothing. Thanks is said twice, once in the first paragraph and once in the last. A year of work is not this product. No apology for lateness. None of these four is a finding of a cited study. Each is a choice for a thank-you that goes in a file, and each source named beside them in section 1 and 2 is the nearest support, not proof. A count is still required: a thank-you with no number fails unless the user gave none, and then the check runs with `--no-count` and the reply says so. Health, family, and money detail warns rather than fails, because the check cannot tell whose detail it is or whether it is the act itself. The rule still keeps it out, and the skill always fixes the warning unless the detail is the act. Trait praise fails. A request warns and is always fixed.

## The standard

### 1. The act

1. One event or stretch of work per letter, and the acts the person did in it, at a time the user names. A year of good work is a review or a recommendation, not this product. (OPM Rewarding, "a specific job well done". The exclusion is a tool choice)
2. The first paragraph names the act and says thank you. (OPM "I saw what you did", "I appreciate it". Plain Language Guidelines: purpose first)
3. The act is told with "you" as the subject and a plain past tense verb: what the person did, chose, took on, or gave up. Never a trait in place of the act ("you're amazing"). (Algoe and others 2016. Henderlong and Lepper 2002, controllable causes)
4. The effect comes next, with the user's numbers: what the act made possible, for whom, how many. At least one count. (OPM "It's important". Grant and Gino 2010. The old version)
5. The last paragraph says what the act made possible for the writer or the team, as far as the notes carry it, and thanks again for the specific thing. Two or three sentences, never one bare line. It never replaces the act. What it meant to the user is asked when the notes do not say, and with no answer the paragraph states only what the notes carry. (OPM "It makes me feel". Algoe and others 2016. The rules file's tone line)
6. Where the facts reach a formal award in the user's employer's recognition program, say so once, then write the letter if that is still wanted. (The old version)

### 2. The words

1. Thanks said twice, plainly, for the specific thing: once in the first paragraph, once in the last. (A tool choice. Henderlong and Lepper 2002 on effusive praise is the nearest support)
2. No effusive or generic words. The size of the words matches the size of the act. "You fixed 23 flats" says more than "you went above and beyond". (Henderlong and Lepper 2002. OPM, the award matches the achievement)
3. No stock line that would fit any person ("couldn't have done it without you", "you're a rock star"). (Kong and others 2025)
4. A thank-you asks for nothing: no new request, no "keep it up", no "going forward". (A tool choice. Henderlong and Lepper 2002, praise given to steer behavior may read as contrived, is the nearest support. Grant and Gino 2010 does not support it)
5. Warm and plain. No apology for writing, no hedge ("I just wanted to"), no throat clearing ("I am writing to"). (Kumar and Epley 2018) Send it soon after the act, and with no apology when it is late. (OPM, as soon as possible after the achievement. The no apology rule is a tool choice)
6. Several people from one event each get their own acts and numbers. Never near-identical notes. (Kong and others 2025)
7. More about the person than about the writer. (Algoe and others 2016)
8. No em or en dashes. American spelling. (Dolan AI standard 9)

### 3. Facts and people

1. Every number, date, month, weekday, and named place, group, or event in the body comes from the user's notes or this request. (Dolan AI standard 2)
2. A fact the notes give as uncertain ("I think the line was half as long, not sure") is asked about. When the user cannot confirm it, it is left out and named in the reply. Never rounded, never chosen. A number the notes give as approximate ("about 40 riders") stays approximate. The check fails both.
3. Nothing about the person beyond the act: no health, family, or money detail that is not the act itself, even when the notes give it. Where the act is a gift of money or care for the user's family, the act is named plainly and nothing more. (The old version. Dolan AI standard 13)
4. The person is a working label (`<PERSON>`, or the label the rules file records) until the last step, when the user runs `privacy-check/scripts/substitute.py` on their own computer. Every other person gets a distinct label. When the notes or the request carry the person's real name, the drafter says so, works on the label, and never writes the name into a saved file. The named copy is read before it is printed or sent. (Dolan AI standard 13)
5. A copy to the person's manager or file goes only where the user wants it. When the user has not said and the form is a letter, ask once. (OPM, praise to another manager. Kong and others 2025, public or private)
6. Another person is named by the role the notes give ("our newest volunteer", "the store manager"), in the body and on a copy line. A second label prints only when the user wants that name on the page. A copy is described in the user's words, and never as already sent or filed.

### 4. Form

1. A note: text for an email or a card, a salutation, one to three short paragraphs, a close, the writer's name. About 150 words at most.
2. A letter: printed and signed, in the `letter` skill's block format (its `references/standard.md`), built with its `build_letter.py`, checked with its `qc_letter.py`, rendered with `render_pdf.py`, and measured with `measure_pdf.py`. Two to four body paragraphs, one page, about 250 words at most.
3. A letter greets by first name when the user does: the inside address is `<FIRST> <SURNAME>`, the salutation `Dear <FIRST>:`, and the user runs `substitute.py` once per label. Otherwise the inside address and salutation carry `<PERSON>`. (`<LAST>` is not used here: `substitute.py` reads it as the last word of the name typed, which breaks a two word surname)
4. Ask which form when the request does not say. "Print and sign" or "for the file" is a letter. "Email" or "card" is a note.

## Gates

| Gate | Kind | Who | What it answers |
|---|---|---|---|
| Thinking | judgment | the drafter, before the draft | Three reasons the thank-you already failed, written first (rule 1 in `qc-gates/references/plan.md`). |
| Content | mechanical | `scripts/thanks_check.py` | The act with "you" as the subject, a count, the thanks, every number and date against the notes, inflated, generic, or trait words, requests, hedges, length, dashes. |
| 2a Document, 2b Page | mechanical | the `letter` skill's `qc_letter.py` and `measure_pdf.py` | The letter form only: block format on the rendered page. |
| Red team | judgment, blind | `red-team` agent | A letter that is signed and filed: premortem, the standard, an exemplar if one exists. |

## Sources

- U.S. Office of Personnel Management. Performance Management Cycle: Rewarding. https://www.opm.gov/policy-data-oversight/performance-management/performance-management-cycle/rewarding/ (public domain, read 30 Nov 26)
- U.S. Office of Personnel Management. The Power of Positive Feedback. https://www.opm.gov/policy-data-oversight/performance-management/performance-management-cycle/monitoring/the-power-of-positive-feedback/ (public domain. The live page returned not found on 30 Nov 26. Read from the archived copy of 3 Aug 2025 at https://web.archive.org/web/20250803152758/https://www.opm.gov/policy-data-oversight/performance-management/performance-management-cycle/monitoring/the-power-of-positive-feedback/)
- Nelson, B. 1001 Ways to Reward Employees. Workman Publishing. (copyrighted, cited by name)
- Algoe, S. B., Kurtz, L. E., and Hilaire, N. M. (2016). Putting the "you" in "thank you": Examining other-praising behavior as the active relational ingredient in expressed gratitude. Social Psychological and Personality Science, 7(7), 658 to 666. https://doi.org/10.1177/1948550616651681 and https://pmc.ncbi.nlm.nih.gov/articles/PMC4988174/
- Henderlong, J., and Lepper, M. R. (2002). The effects of praise on children's intrinsic motivation: A review and synthesis. Psychological Bulletin, 128(5), 774 to 795. https://pubmed.ncbi.nlm.nih.gov/12206194/
- Grant, A. M., and Gino, F. (2010). A little thanks goes a long way: Explaining why gratitude expressions motivate prosocial behavior. Journal of Personality and Social Psychology, 98(6), 946 to 955. https://doi.org/10.1037/a0017935
- Kumar, A., and Epley, N. (2018). Undervaluing gratitude: Expressers misunderstand the consequences of showing appreciation. Psychological Science, 29(9), 1423 to 1435. https://pubmed.ncbi.nlm.nih.gov/29949445/
- Kong, D. T., Sheridan, S. B., Belkin, L. Y., Ambrose, M. L., and Becker, W. J. (2025). More than words: A risk regulation model of supervisor gratitude expression, felt appreciation, and subordinate voice. Journal of Management. Reported in "The way you say thanks matters at work", University of Colorado Boulder, 21 Nov 2025. https://www.colorado.edu/today/2025/11/21/way-you-say-thanks-matters-work (the study itself not read, cited from the report)
- Plain Language Action and Information Network. Federal Plain Language Guidelines, March 2011, Rev. 1, May 2011. https://digital.gov/guides/plain-language/principles (public domain, carried by the `letter` skill's `references/plain-language.md`)
