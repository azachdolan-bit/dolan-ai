# The recommendation letter standard

## Contents

What the research changed · Against the old version · The standard (1 Reader and standing, 2 Shape, 3 Evidence, 4 Language, 5 What stays out, 6 Names, 7 Gates) · Sources

Chosen 30 Nov 26 under the build rule that each rewritten skill is researched before it is built. Zach asked for the build to run on its own, so this standard was written here for his review rather than waiting for an okay.

The tool serves a letter the user signs to recommend a person they have observed: a manager for an employee's internal promotion or a job elsewhere, a teacher, coach, or supervisor for a student's scholarship, program, or school. The page itself follows the `letter` skill's block format standard (`../letter/references/standard.md`) and is built and measured by that skill's scripts. This file sets what the letter says.

## What the research changed

| Finding | Source | What the tool does |
|---|---|---|
| A letter gives full assurance only when it carries the writer's commitment and relationship, the specifics of the candidate's record, and an evaluation or comparison. A letter with less is a letter of minimal assurance. Minimal assurance letters were 15% of the letters for women and 6% for men in 312 letters for medical school faculty hires. Letters for women were shorter and carried more doubt raisers (24% against 12%) and more grindstone words (34% against 23%). | Trix and Psenka 2003, Discourse and Society 14(2), as summarized in the University of Connecticut handout "Examples of Bias in Letters of Recommendation" | The letter carries all three: standing, specifics, and a comparison. `rec_check.py` warns on a body under 200 words. |
| Doubt raisers are negativity, faint praise, hedges, and irrelevant information. More than half of letters carry at least one. Letters for women carried more. One negativity, faint praise, or hedge was enough to lower faculty ratings of the candidate. | Madera, Hebl, Dial, Martin, and Valian 2019, Journal of Business and Psychology 34(3), 287 to 303 | `rec_check.py` warns on each hedge, faint praise phrase, and negative turn, and fails on personal life. A real weakness goes in only when the reader asked for one. |
| Letters described women in more communal terms (warm, helpful, caring) and men in more agentic terms. Communal descriptions were negatively related to hiring ratings. | Madera, Hebl, and Martin 2009, Journal of Applied Psychology 94(6), 1591 to 1599 | `rec_check.py` warns on communal and effort words and asks what each one produced. |
| Recommenders used more standout adjectives for men. Letters with more standout words carried more ability words and fewer grindstone words. | Schmader, Whitehead, and Wysocki 2007, Sex Roles 57, 509 to 514 | A standout word is allowed when a fact stands in the same sentence. Praise with no fact warns. |
| Women were about half as likely as men to receive an excellent letter, rather than a good one, across 1,224 letters for postdoctoral fellowships. Writers of both genders did it. | Dutt, Pfaff, Bernstein, Dillard, and Block 2016, Nature Geoscience 9, 805 to 808 | The pronoun swap read (standard 4.6) before every letter, whoever the candidate is. |
| Use formal titles and surnames for every candidate. Keep to the professional record. Emphasize accomplishments, not effort. Raise doubt only when it is necessary. | University of Arizona Commission on the Status of Women, Avoiding Gender Bias in Reference Writing (cited by name) | The same form of address for every candidate. No personal life. Effort words warn. |
| State how long and in what capacity the writer has known the candidate. Rank against peers. Support every strength with a specific example. Explain why the candidate fits this opportunity. Decline when you cannot write a positive, specific letter. Avoid tepid praise such as "adequate". About one to one and a half pages. | The Writing Center, University of North Carolina at Chapel Hill, Letters of Recommendation (CC BY-NC-ND 4.0, cited by name) | The standing sentence, the ranking with a denominator, one example per strength, and the decline rule. |
| Organize the letter around the opportunity's selection criteria. Compare explicitly, or say why comparison is impossible. Use first hand stories. Do not bury the lede. | University of Chicago, College Center for Research and Fellowships, Writing Recommendations for Nationally Competitive Opportunities (cited by name) | The criteria list in the spec. `rec_check.py` fails a criterion the letter never addresses. The recommendation is in the first paragraph. |
| Promotion requests are not considered when based on a manager's subjective opinion unsupported by performance evaluations or metrics, or solely on length of service. | Purdue University Human Resources, Staff Promotion Guidelines (cited by name) | Every claim carries a number or a dated observation, and each number traces to the user's notes. |
| FERPA does not prohibit a school official from sharing what they know from personal observation. Grades, GPA, and other education record data need the student's written consent naming the records, the purpose, and the recipient. | U.S. Department of Education, Student Privacy Policy Office, FAQ on personal knowledge or observations (public domain). University registrar guidance (Yale, Caltech) | `rec_check.py` fails a grade, GPA, class rank, or test score unless the spec records the student's written consent. |
| An employer may not base promotion decisions, or give a negative or false reference, because of race, color, religion, sex (including pregnancy, sexual orientation, and gender identity), national origin, age (40 or older), disability, or genetic information. | U.S. Equal Employment Opportunity Commission, Prohibited Employment Policies/Practices (public domain) | `rec_check.py` fails any mention of a protected trait, health, or family. |
| The writer composes the letter. Signing a letter the candidate drafted breaks the integrity of the process. Do not disclose health or disability information. | University of Michigan Career Center, Best Practices for Letter Writers (cited by name) | The tool drafts only for the person who observed and will sign. |

The research changed the old strike list. The old tool struck standout praise words ("outstanding", "exceptional") on sight. The research finds standout words in the stronger letters and effort and warmth words in the weaker ones. So a standout word stays when a fact stands beside it, and the words that warn are the effort words, the warmth words, the hedges, and faint praise.

No source above ships text. The federal pages are public domain but short, so each is cited, not extracted. The plain language passages the letter follows ship in `../letter/references/plain-language.md`.

## Against the old version

The old tool wrote a recommendation in a service letter format with numbered paragraphs, for a selection board. All of that is gone. What stays is the method: the writer's standing first, a ranking with a denominator or no ranking at all, two to four numbers that bear on the decision, one dated scene the writer saw, a close with no new claim, a contact line, nothing personal even when favorable, the fact list read back before drafting, and a mechanical check. New: the letter is built and measured by the `letter` skill's scripts, the evidence is organized by the opportunity's own criteria, every number is traced to the notes by script, the bias and doubt raiser checks replace the strike list, and the FERPA and protected trait rules replace the old blocked list.

## The standard

### 1. Reader and standing

1. Name the opportunity exactly: the role or award, the organization, the decision maker, the deadline, and the form (letter, form field, email).
2. List what the reader scores: the posting, the award's criteria, or the promotion guide. Read it from the user's files first (Dolan AI standard 5). When there is none, ask the user what the reader decides on.
3. The writer observed the candidate. State the relationship, the capacity, the period with month and year, and whether the observation was direct.
4. The writer signs. When the user is drafting for another signer, the letter carries only what that signer saw. When the user is the candidate, the tool does not draft the letter.
5. When the writer cannot recommend, or can recommend only faintly, say so to the user before drafting. Declining is the writer's choice. A lukewarm letter is never written silently.

### 2. Shape

1. Paragraph 1: the recommendation, in the strength the writer chose in their own words (never a default), naming the opportunity, then the writer's standing.
2. The ranking: best of how many, in what respect, over what period, in paragraph 1 or 2. The denominator is a number from the notes. When the writer will not rank, the letter recommends without a ranking. "Among the best" with no denominator is never written.
3. The middle: one paragraph per criterion, in the reader's order, each opening on what the reader looks for and carrying its own evidence. A criterion the writer has no knowledge of is left out and named to the user.
4. One scene: a thing the writer saw, dated, told in plain past tense, in one paragraph.
5. The close: what the evidence says about the role, what the writer expects of the candidate in it, and no new claim.
6. The last paragraph: an offer to answer questions and the contact line.
7. One page when the evidence fits, up to a page and a half when the reader sets no limit and a criterion's strongest evidence would otherwise be cut (UNC Writing Center: about one to one and a half pages). The reader's own limit governs. Never compress to fit (Dolan AI standard 8).

### 3. Evidence

1. Every number, date, count, and quotation comes from the user's notes or sources, as given. `rec_check.py` fails a numeral or a number word that is not in the notes. It cannot tell which noun a number belongs to, so the `evidence-reviewer` checks each pairing.
2. A fact the notes give two ways is asked about or written around, never decided.
3. A claim the notes give with no number stays in the notes' terms, without a figure or an added intensifier, and the missing figure is named to the user. Never supply the number.
4. A strength the notes say the candidate lacks is not claimed. A gap the reader will see is named in one plain sentence with what the candidate has done toward it. A named gap is not faint praise. (UNC Writing Center: mention a weakness the committee likely knows of.)
5. Material the rules file's AI policy keeps out (a personnel file, a student record) stays out, and the reply says what was left out.
6. A fact whose period the notes leave open keeps the period as the notes state it. Never add a year or a hedge the notes do not carry. When the letter's date and the notes' periods may differ by a year, the reply's first open item says so.

### 4. Language

1. Accomplishment over effort. An effort word (hardworking, diligent, dedicated, reliable, conscientious) stands only beside what the effort produced.
2. Ability over warmth. A warmth word (caring, kind, cheerful, pleasant, helpful) stands only beside what it produced.
3. A standout word (excellent, exceptional, outstanding) stands only beside a fact in the same sentence.
4. No hedge (seems, appears, might, somewhat, fairly), no faint praise (adequate, satisfactory, gets along), no unrequested negative.
5. The same form of address for every candidate: the full label first, then the courtesy title and surname or the full label again, never a first name for one candidate and a surname for another.
6. Pronoun swap read: read the letter with the candidate's pronouns swapped. Change any sentence that reads differently.
7. The `letter` skill's content standard applies: one idea per sentence, active voice, no filler, no em or en dash.

### 5. What stays out

1. Health, disability, pregnancy, age, religion, national origin, race, sexual orientation, marital or family status, appearance. Even favorable, even as something overcome.
2. A family member's circumstances.
3. A student's grades, GPA, class rank, or test scores, unless the spec records the student's written consent.
4. Personal hardship, unless the candidate asked for it in writing for this letter and the reader asks for context.
5. Identifiers beyond the name and the role.

### 6. Names

1. The candidate is the working label, `<PERSON>` or the label the rules file records, from intake to the last step. The user runs `privacy-check/scripts/substitute.py` on the finished file on their own computer.
2. `<LAST>` is the candidate's surname alone, used only for a one word surname with no suffix. Every other person gets a distinct label (`<PERSON_B>`), and a named reader is greeted with the full label. The candidate's substitute.py runs first.
4. The subject line names the opportunity, never the label. The build writes the subject into the file's title, which substitute.py does not rewrite.
3. The recipient is a committee or office where the notes name one.

### 7. Gates

| Gate | Kind | Who | What it answers |
|---|---|---|---|
| Thinking | judgment | the drafter | Three reasons the letter already failed, written first. |
| Content | mechanical | `scripts/rec_check.py` | Shape, ranking denominator, criteria, numbers traced to the notes, pronouns, bias and doubt raiser words, blocked content, dashes. |
| 2a Document and 2b Page | mechanical | `../letter/scripts/qc_letter.py`, `../letter/scripts/measure_pdf.py` | The block format letter and its rendered page. |
| Evidence | judgment, blind | `evidence-reviewer` | Every claim graded against the notes. |
| Red team | judgment, blind | `red-team` | The letter is signed. Premortem, this standard, an exemplar. |

## Sources

- Trix, F., and Psenka, C. (2003). Exploring the color of glass: Letters of recommendation for female and male medical faculty. Discourse and Society, 14(2), 191 to 220. Summarized in University of Connecticut, Examples of Bias in Letters of Recommendation (2018). https://diversity.uconn.edu/wp-content/uploads/sites/2962/2021/10/Examples-of-Bias-in-Letters-of-Recommendation-15OCT2018.pdf
- Madera, J. M., Hebl, M. R., Dial, H., Martin, R., and Valian, V. (2019). Raising doubt in letters of recommendation for academia: Gender differences and their impact. Journal of Business and Psychology, 34(3), 287 to 303. https://link.springer.com/article/10.1007/s10869-018-9541-1
- Madera, J. M., Hebl, M. R., and Martin, R. C. (2009). Gender and letters of recommendation for academia: Agentic and communal differences. Journal of Applied Psychology, 94(6), 1591 to 1599. https://pubmed.ncbi.nlm.nih.gov/19916666/
- Schmader, T., Whitehead, J., and Wysocki, V. H. (2007). A linguistic comparison of letters of recommendation for male and female chemistry and biochemistry job applicants. Sex Roles, 57, 509 to 514. https://pmc.ncbi.nlm.nih.gov/articles/PMC2572075
- Dutt, K., Pfaff, D. L., Bernstein, A. F., Dillard, J. S., and Block, C. J. (2016). Gender differences in recommendation letters for postdoctoral fellowships in geoscience. Nature Geoscience, 9, 805 to 808. https://www.nature.com/articles/ngeo2819
- University of Arizona Commission on the Status of Women. Avoiding Gender Bias in Reference Writing. As posted by the University of Tennessee at Chattanooga: https://www.utc.edu/national-scholarships/identify-and-refer-students/avoiding-gender-bias (cited by name)
- The Writing Center, University of North Carolina at Chapel Hill. Letters of Recommendation. https://writingcenter.unc.edu/tips-and-tools/letters-of-recommendation (CC BY-NC-ND 4.0, cited by name)
- University of Chicago, College Center for Research and Fellowships. Writing Recommendations for Nationally Competitive Opportunities. https://ccrf.uchicago.edu/national-fellowships/writing-recommendations-nationally-competitive-opportunities (cited by name)
- Purdue University Human Resources. Staff Promotion Guidelines. https://www.purdue.edu/hr/lod/mngcareer/compguidelines/stproinc.php (cited by name)
- University of Michigan Career Center. Best Practices for Letter Writers. https://careercenter.umich.edu/article/best-practices-letter-writers (cited by name)
- U.S. Department of Education, Student Privacy Policy Office. Are there any limitations to sharing information based on personal knowledge or observations? https://studentprivacy.ed.gov/faq/are-there-any-limitations-sharing-information-based-personal-knowledge-or-observations
- U.S. Equal Employment Opportunity Commission. Prohibited Employment Policies/Practices. https://www.eeoc.gov/prohibited-employment-policiespractices
