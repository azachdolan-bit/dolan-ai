# The letter standard

## Contents

What the research changed · The standard (1 Format, 2 Identity and names, 3 Content, 4 Enclosures, 5 Gates) · Measured targets · Sources

Chosen 29 Nov 26 under the build rule that each rewritten skill is researched before it is built. Zach asked for the build to run on its own, so this standard was written here for his review rather than waiting for an okay.

The tool serves a business letter or a formal personal letter: a resident to a city office, a student to a registrar, a customer to a company, an applicant to a program. A letter that goes out on an employer's letterhead follows that employer's correspondence manual from the user's Reference folder (standard 5), and the user's `Overrides/letter.md` records where it differs from this one.

## What the research changed

| Finding | Source | What the tool does |
|---|---|---|
| A federal agency guide sets the block letter: one inch margins, Times New Roman 12, single spaced paragraphs with a blank line between, every element flush left, salutation on the second line below the address, body two lines below the salutation, the enclosure line two lines below the signature block, at least two lines carried to a page. It is a work of the federal government. | National Archives and Records Administration, Guide for Preparing NARA Correspondence, a supplement to NARA 201, based on the U.S. Government Correspondence Manual (GSA, 1992) | Format standard. Ships as a verbatim extract in `references/plain-language.md`. `build_letter.py` lays it out and `measure_pdf.py` measures it. |
| A letter with no letterhead opens with the writer's address and no name, then the date written out month, day, year. On letterhead the address is left off and the letter starts with the date. Leave four blank lines for the signature. | Purdue OWL, Basic Business Letters. Writing@CSU, Business Letters: Format | The return address and the four line signature space. Cited by name only. No text ships. |
| The salutation uses the same name and courtesy title as the inside address. When gender is unknown, use the name as given. "To Whom It May Concern" is out of date. Only the first word of the close is capitalized. | NARA guide par. 2.4. Writing@CSU | `qc_letter.py` checks the salutation against the inside address and the close's capitals. |
| A subject line states the topic and saves the clumsy opening that would announce it. | University of Arkansas Walton College, Business Communication Lab, Formatting the Business Letter | An optional `Subject:` line. Cited by name only. |
| Put the purpose and the bottom line first. Address one person. Use "you". Active voice. One idea per sentence. Paragraphs of no more than 150 words in three to eight sentences, never longer than 250. Avoid meaningless formal language. | Federal Plain Language Guidelines, March 2011, Rev. 1 May 2011, the official guidelines for the Plain Writing Act of 2010 and a work of the federal government | Content standard. Ships as a verbatim extract. `qc_letter.py` fails a paragraph past 250 words and warns past 150 and on filler phrases. |
| Secondary pages carry a header with the recipient's name, the page number, and the date. | Writing@CSU | The continuation header. `measure_pdf.py` checks it on every page after the first. |
| NARA asks for two spaces after a period, and double spacing for a one paragraph letter of ten lines or less. | NARA guide pars. 1.11, 2.5a | Neither adopted. One space after a period, and every letter single spaced. Tool choices, for Zach's review. |

**Against the old version.** The old tool built a service letter: a code block at the right, From, To, Subj, and Ref lines, numbered paragraphs, a date like "4 Sep 26", and the signature at page center. All of that is gone. What stays is the method: the letter is built from a spec to a fixed grid, measured on the rendered page by script rather than by eye, the identity block is read from the rules file and never invented, a missing value is a placeholder the gate refuses, another person is a working label until the last step, and spacing is never compressed to fit. The reference block and its two way citation check are gone, because a business letter has none. The enclosure check stays: every enclosure the body mentions is listed, and every listed title matches the document verbatim.

## The standard

### 1. Format

1. Block format. Every line starts at the left margin. No paragraph indents. (NARA 1.4)
2. Times New Roman 12 point. One inch margins on all four sides. (NARA 1.1, 1.3)
3. Single spaced within a paragraph, one blank line between paragraphs. (NARA 1.2)
4. The line pitch is pinned at 13.8 point, zero space before and after every paragraph, and every blank line is a real empty paragraph. "The second line below" is then a measurable 27.6 point gap. (The tool's method, carried.)
5. No letterhead: the writer's street address and city, state, and ZIP code head the letter, with no name. The date is on the next line. On letterhead the address is left off and the letter starts with the date. (Purdue OWL, Writing@CSU)
6. The date is written out, month, day, year: November 30, 2026. (Purdue OWL)
7. The inside address starts on the second line below the date: the recipient's name with a courtesy title, job title, organization, street, and city, state, ZIP. (Writing@CSU. NARA 1.5b starts the address on the second line below a blank date line, which implies the same.)
8. An attention line, when used, is on the second line below the address. A subject line, when used, is on the second line below the address or attention line, as `Subject:` and a phrase. (NARA 2.3, Walton College)
9. The salutation is on the second line below the address, attention, or subject line. It uses the same name and courtesy title as the inside address and ends in a colon. Gender unknown: the name as given. Person unknown: find the name. "Dear Sir or Madam:" only when that is not possible. Never "To Whom It May Concern". The usual form is "Dear", the courtesy title, and the last name. No "Hello" or "Hi". (NARA 2.4, Writing@CSU)
10. The body starts on the second line below the salutation. (NARA 2.5a)
11. The close is on the second line below the last line of the body. Only its first word is capitalized and a comma follows. "Sincerely," unless the user's rules file says otherwise. Open punctuation, no colon after the salutation and no comma after the close, is allowed only as a pair. (Writing@CSU for the placement and the capitals, Purdue OWL for open punctuation, NARA 2.6 for "Sincerely,")
12. The typed name is on the fifth line below the close, leaving four blank lines for the signature. The title and organization lines follow directly below it. No courtesy title in the signature block. (Purdue OWL, NARA 1.7)
13. The enclosure line is on the second line below the signature block: "Enclosure:" or "Enclosures:", with each title on its own line below it. "Enclosures (n)" is the short form when the titles are not listed. A copy line, `cc:`, is on the second line below that. (NARA 2.8 for the enclosure line, Writing@CSU for the cc line)
14. A page after the first carries a header at the top margin: the recipient's name, the page number, and the date on three lines. The body resumes on the second line below the date. (Writing@CSU)
15. A paragraph starts at the foot of a page only when two of its lines fit. At least two lines carry over. (NARA 1.6) The close, the signature block, and the notations below it never stand alone on a page. (The tool's rule.)
16. Never compress margins, line spacing, or the signature space to make a page count. Cut words. (Dolan AI standard 8)

### 2. Identity and names

1. The return address, the name as it prints, the title lines, and the contact line come from the rules file's Identity section, or from the user in this request or their notes. Never from memory, never from an earlier letter in the chat.
2. Title lines print only when the user writes in that role. A personal letter carries no employer title or organization.
3. The date is the day the user will sign. When it is not known, today's date, named in the reply.
4. A value the rules file does not record is asked for once. When the user declines, it renders as a bracketed placeholder, `[RETURN ADDRESS]`, and the gate refuses to pass the letter until it is filled. Never guess a value to remove one.
5. Another person, the recipient included, is a working label (`<PERSON>` by default, or the label the rules file records) in the inside address, the salutation, and the body. The user runs `privacy-check/scripts/substitute.py` on the finished file on their own computer. A label is capitals, digits, and underscores inside angle brackets, one distinct label per person. The gate warns while a label remains and fails a label in any other form.
6. An organization's address goes in as the user's notes or sources give it. Another person's home address, phone, or email does not enter the session. An account, student, or case number the reader needs is written in by hand on a blank line.

### 3. Content

1. The first paragraph states who is writing, in what capacity, and the purpose. A request states the ask in the first paragraph. (FPLG II)
2. A reply opens with a meaningful synopsis of the letter it answers, not only its date. (NARA 2.5b)
3. Write to one reader as "you". Active voice. Name who does what. (FPLG II.b, III.a)
4. One idea per sentence. Paragraphs of no more than 150 words in three to eight sentences, never longer than 250. One topic per paragraph. (FPLG III.b, III.c)
5. No meaningless formal language: no filler opening, no "do not hesitate to contact me". (FPLG IV.h)
6. A request names the action, who takes it, and a date. Alternatives carry an explicit, parallel "or" in the same grammatical shape, from full relief to a fallback. (The tool's method, carried.)
7. Every claim names its basis: the date, the document, the number. Every fact comes from the user's notes or sources (standard 2). A gap is named to the user, not filled.
8. The last paragraph gives the contact line: how and when to reach the writer.
9. No em dashes or en dashes. Rewrite the sentence, do not swap in a colon. (Dolan AI standard 9)

### 4. Enclosures

1. Every document the body calls enclosed is in the enclosure line. Every enclosure the line lists is mentioned in the body.
2. A listed title matches the document's own title verbatim.
3. "Enclosures (n)" counts documents, not pages, and n equals the documents listed or attached.
4. An enclosure is the whole document as issued, never an extract the letter argues from.
5. A fact that appears in the letter and in an enclosure is checked for equality, or one of the places drops it.

### 5. Gates

| Gate | Kind | Who | What it answers |
|---|---|---|---|
| Thinking | judgment | the drafter, before the draft | Three reasons the letter already failed, written first (rule 1 in `qc-gates/references/plan.md`). |
| 0 Significance and 1 Evidence | judgment, blind | `significance-reviewer`, `evidence-reviewer` | For a letter that makes claims against sources (a complaint, a dispute, an appeal): is each claim worth making, and is each one proven? |
| 2a Document | mechanical | `scripts/qc_letter.py` | Placeholders, labels left, block elements present and in order, blank line counts, salutation against address, close, enclosures, dashes, paragraph length, filler. |
| 2b Page | mechanical | `scripts/measure_pdf.py` | The rendered PDF on the 13.8 point grid: every gap, every left edge, the continuation header, the last page. |
| Red team | judgment, blind | `red-team` agent | The letter gets signed. Premortem, the most inconvenient reading of the ask, the standard, an exemplar if one exists. |

## Measured targets on a correct letter (points, read by `measure_pdf.py` with pypdf)

| Where | Gap |
|---|---|
| Lines of the return address, and its last line to the date | 13.8 each |
| Date to the inside address | 27.6 |
| Lines of the inside address | 13.8 each |
| Inside address (or attention, or subject) to the next element | 27.6 |
| Salutation to the body | 27.6 |
| Between paragraphs | 27.6 |
| Last body line to the close | 27.6 |
| Close to the typed name | 69.0 |
| Typed name to each title line | 13.8 |
| Signature block to the enclosure line | 27.6 |
| Every line's left edge | 72, the one inch margin (a bullet's text hangs at 90) |
| Continuation page: recipient, page, date | 13.8 each, body 27.6 below the date |

Every gap on every page is a whole number of 13.8 point lines.

## Sources

- National Archives and Records Administration. Guide for Preparing NARA Correspondence: A Supplement to NARA 201, NARA Correspondence. https://www.archives.gov/files/about/policies/nara0201-s1.pdf
- Plain Language Action and Information Network. Federal Plain Language Guidelines, March 2011, Revision 1, May 2011. https://plainlanguage.gov/guidelines/ and the guide series at https://digital.gov/guides/plain-language/principles
- Purdue Online Writing Lab. Basic Business Letters. https://owl.purdue.edu/owl/subject_specific_writing/professional_technical_writing/basic_business_letters/index.html (copyrighted, cited by name)
- Connor, P. Business Letters: Format. Writing@CSU, Colorado State University. https://writing.colostate.edu/guides/guide.cfm?guideid=72 (copyrighted, cited by name)
- University of Arkansas Walton College, Business Communication Lab. Formatting the Business Letter. https://walton.uark.edu/business-communication-lab/resources/downloads/business-forms/Formatting_the_Business_Letter.pdf (cited by name)
