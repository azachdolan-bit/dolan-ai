---
name: letter
description: >
  Drafts, builds, and checks a business letter or a formal personal letter in block format: return
  address, written out date, inside address, salutation, body, close, four lines for the signature,
  enclosures. The letter is built from a spec to a fixed line grid and measured on the rendered page by
  script. Identity comes from the rules file, and another person stays a label until the last step. Use
  when the user says "write a letter", "formal letter", "business letter", "letter to my landlord",
  "letter to the city", "complaint letter", "request letter", "reply to this letter", or "make it ready
  to print and sign".
metadata:
  version: "0.2.0"
  tier: signed
---

# Letter

The product is a letter the user signs and mails: a `.docx` and a `.pdf` in their folder. It fails in five ways. It says something the notes do not. It asks for nothing a reader can act on. It invents an identity line. It carries another person's name through the session. Its page looks right as code and wrong on paper. Every step below closes one of those.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs the body: every fact comes from the user's notes or sources. Standard 8 governs the page: never compress spacing, margins, or the signature space to fit. Cut words.

## Your own material (read first, every time)

1. `Overrides/letter.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/letter/`, if it has files. The user's approved letters come before anything here. Read them for form after the facts are confirmed, never for content.
3. INDEX.md: search for an existing version of this letter (standard 11). Underscore folders are not indexed.
4. The rules file: the Identity section, the working label, `How I want drafts written`, the `Label assisted work` line, and the AI policy line.
5. A letter on an employer's or school's letterhead follows that organization's correspondence manual from the Reference folder (standard 5). Check the AI policy line before any employer or school material goes in (standard 13). Where the policy forbids AI for the task, stop and say so. Where no manual is on disk, say so and use this standard. Where the AI policy line is not recorded, ask once before a letter that will leave the folder, and record the answer.
6. When a letter comes back with edits, or the reader answers differently than expected, tell the user `aar` will capture it.

## What the method stands on

`references/standard.md` is the whole standard: format, identity, content, enclosures, gates, and the measured targets. Read it before the first draft of a session. `references/plain-language.md` carries the public domain passages verbatim. In short:

| Finding | Source | What the tool does |
|---|---|---|
| Block format: one inch margins, Times New Roman 12, everything flush left, a blank line between paragraphs, the salutation and the body each on the second line below the element before, the enclosure line two lines below the signature block, at least two lines carried to a page. | Guide for Preparing NARA Correspondence (public domain) | `build_letter.py` lays it out. `measure_pdf.py` measures it. |
| No letterhead: the writer's address with no name, then the date written out. Four blank lines for the signature. | Purdue OWL. Writing@CSU (cited by name) | The return address and the signature space. |
| Purpose and bottom line first. One reader, "you", active voice. One idea per sentence. Paragraphs of no more than 150 words, never past 250. No meaningless formal language. | Federal Plain Language Guidelines (public domain) | `qc_letter.py` fails a paragraph past 250 words and warns past 150 and on filler. |

## Before you draft

Assume it already failed: the reader filed it, said no, or answered a question it did not ask. Write three reasons before you build anything, then check the draft against each.

Ask only the questions whose answers change the letter, and never put a candidate answer inside the question. "What return address should print?" not "Should I use 210 Birch Street?"

Say what you had to assume, in the reply and not in the letter. Never write that the rest is covered.

## Workflow

Copy this checklist and track it:

```
Letter progress:
- [ ] 1. Own material read (override, exemplars, INDEX.md, rules file, AI policy)
- [ ] 2. Facts listed from the notes and sources, each with where it came from. Uncertain facts marked
- [ ] 3. Identity read from the rules file. Missing values asked for once
- [ ] 4. Three failure reasons written. Spec written to 00 Inbox/<name>.json
- [ ] 5. Built: python3 <this skill's folder>/scripts/build_letter.py "00 Inbox/<name>.json" "00 Inbox/<name>.docx"
- [ ] 6. Gate 2a: python3 <this skill's folder>/scripts/qc_letter.py "00 Inbox/<name>.docx" --encl-title "<title>" ... [--label] exits 0
- [ ] 7. Rendered: python3 <this skill's folder>/scripts/render_pdf.py "00 Inbox/<name>.docx"
- [ ] 8. Gate 2b: python3 <this skill's folder>/scripts/measure_pdf.py "00 Inbox/<name>.pdf" exits 0
- [ ] 9. The PDF read as pages. The body run through think's precision_check.py
- [ ] 10. Blind reviewers run where they apply. Cuts applied, rebuilt, Gates 2a and 2b rerun
- [ ] 11. Saved: python3 _build/save_product.py "00 Inbox/<name>.docx" "<topic folder>" --move, then the PDF
```

**Step 2, facts.** Read every note and source the user named. List each date, number, quotation, and name the letter will use, with the file it came from. A quotation is copied character for character. A fact the notes give two ways ("the 23rd, or maybe the 24th") is not settled by choosing one. Ask the user. When the user cannot answer, write only what is certain ("again the following week") and name the open item in the reply. A number the notes do not give (an amount, a fee, a count) never appears. Ask for it, or leave the reader to supply it ("I ask that you propose the amount").

The letter's date is the day the user will sign it. Ask when that is not known. When the user cannot answer, use today's date and say so in the reply.

Another person's home address, phone number, or email is their personal data (standard 13). Use the organization's address as the user's notes or sources give it. Where there is none, the inside address carries the label and the user writes the address on the envelope. An account, student, or case number the reader needs stays out of the session: the letter carries a line such as `Account number: ____________` and the user writes it in by hand.

**Step 3, identity.** Copy the rules file's Identity lines into the spec exactly: `Name as it prints` is the typed name, then the contact line and the return address. Title lines print only when the user writes in that role. A personal letter (to a landlord, a city office, a company, a school) carries no employer title or organization. A value the user gave in this request or in their notes counts as given. A value recorded as "not recorded (ask me at draft time)" is asked for once: "Your rules file does not record a return address. Give me the lines as they should print, or say skip and I will leave a placeholder." On skip, leave the field out of the spec. The build prints a placeholder and Gate 2a refuses to pass it. Deliver that draft with the first line of the reply reading "NOT READY TO PRINT: <field> is a placeholder." Set `letterhead` to true only when the user says the letter prints on a named organization's letterhead. Never reconstruct a value from memory or from an earlier letter.

**Step 4, spec.** Write the spec in `00 Inbox`:

```json
{
  "letterhead": false,
  "return_address": ["Street", "City, ST 00000"],
  "date": "2026-11-30",
  "recipient": ["<PERSON>", "Job title", "Organization", "Street", "City, ST 00000"],
  "subject": "Phrase naming the topic",
  "salutation": "Dear <PERSON>:",
  "paragraphs": ["...", {"text": "optional lead in", "bullets": ["...", "..."]}, "..."],
  "close": "Sincerely,",
  "name": "Name as it prints",
  "title_lines": [],
  "enclosures": ["Exact title one", "Exact title two"],
  "cc": [],
  "label": false
}
```

`attention` is optional. `label` is true when the rules file says `Label assisted work: yes`, and Gate 2a then runs with `--label`. "Ask me each time" means ask before each product, and the answer covers that product only.

Another person is the working label, `<PERSON>` or the label the rules file records, everywhere: inside address, salutation, body, cc. A label is capitals, digits, and underscores inside angle brackets. A recorded label in any other form is replaced by `<PERSON>`, and the reply says so. Each person gets a distinct label (`<PERSON>`, `<PERSON_B>`). Use `<LAST>` for the recipient's surname alone ("Dear Ms. <LAST>:") when the user gives the courtesy title, and for no one else. Keep each label whole inside one line of text.

Write the body to the content standard (`references/standard.md` section 3):

- Paragraph 1: who is writing, in what capacity, and the ask with a date. A reply opens with the date and a meaningful synopsis of the letter it answers.
- The middle: the facts in time order, each with its basis (the date, the request number, the document). When the source holds a rule or promise (a lease clause, a posted standard, a written reply), measure the facts against each of its terms in turn and say which were met and which were not.
- The ask: the action, who takes it, and by when. Alternatives joined by an explicit, parallel "or", from full relief to a fallback. Ask only for what the user wants. Never add a demand.
- The last paragraph: how and when to reach the writer.
- One idea per sentence. "You" for the reader, "I" for the writer, active voice. No filler opening or closing line. No em or en dash. Rewrite the sentence, do not swap in a colon.
- Tone follows the rules file's tone line, formal and courteous by default. Short is not curt: a sentence keeps the connective that relates two facts (after, because, so), and the letter thanks the reader once, for a specific thing, where the facts allow it.

**Steps 5 to 8, build and mechanical gates.** Build in `00 Inbox`. `qc_letter.py` must exit 0. Read its warnings. A working label warning is expected and stays. `render_pdf.py` uses LibreOffice or Microsoft Word. With neither, tell the user to open the docx, save it as PDF beside it, and run `measure_pdf.py` on that file, and say Gate 2b did not run. `measure_pdf.py` must exit 0. On a failure, fix the spec and rebuild. Never hand edit spacing.

**Step 9, read the page.** Read the PDF itself: page count, nothing stranded on a last page, the signature space open, the enclosure line present. A letter whose last page holds only its final paragraph and closing lines is cut to one page: remove words, never space (standard 8), then rebuild and rerun both gates. Run `python3 <this skill's folder>/../think/scripts/precision_check.py` on a text file of the body paragraphs only, never the heading block. Fix what changes the reader's action. When Gate 2b reports a blank line carried to the top of a page, or the enclosure block alone on a page, change words so the page breaks elsewhere.

**Step 10, blind reviewers.** For a letter that makes claims against the user's notes or documents (a complaint, a dispute, an appeal, a request for money), give the `evidence-reviewer` agent the letter text and the source files only, and cut or fix every claim it does not grade SUBSTANTIVE. The letter gets signed: give the `red-team` agent the letter text and `references/standard.md`, plus an exemplar if one exists, and nothing about how it was made. Fix what is real. Rebuild and rerun Gates 2a and 2b.

**Step 11, save and deliver.** Save the docx and the PDF through `_build/save_product.py` into the topic folder the rules file names. Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive` with its version and date appended. The reply names both paths and the spec file, the Gate 2a and 2b results, the open items, and what was assumed. When a label is in the letter, the reply ends: "Before you print, run `python3 <this skill's folder>/../privacy-check/scripts/substitute.py "<file>.docx" --label "<PERSON>"` on your own computer. It asks for the name once. Type the full name with no courtesy title or suffix. It writes a named copy beside this one. Then run `render_pdf.py` and `measure_pdf.py` on the named copy. Print and mail it only when the measure exits 0 with the same page count, then delete it." Give one substitute.py command per label in the letter. Enclosures are the user's own documents, attached whole, never an extract. Each `--encl-title` is the title as it reads on the document itself, one per listed enclosure.

## Rules

- Every date, number, and quotation comes from the user's notes or sources. An uncertain fact is asked about or written around, never decided.
- Never compress margins, line spacing, or the signature space to fit a page. Cut words.
- Never invent an identity value. Never ship a placeholder. Never guess a value to remove one.
- Another person's name never enters the session. The label goes in, and the name goes in at the last step on the user's computer.
- Every enclosure the body mentions is listed, and every listed title matches the document verbatim.
- Build only the letter that was asked for. A cover email or a second letter is offered, not built.
- When the rules file says to label assisted work, the footer carries "Drafted with AI assistance (Dolan AI). The author owns the words."
- Never say a gate ran when it did not.

## Scripts

- `scripts/build_letter.py spec.json out.docx`: the letter on the 13.8 point grid. Reports placeholders and labels left.
- `scripts/qc_letter.py out.docx [--encl-title "..."]... [--label]`: Gate 2a. Exit 0 is clean.
- `scripts/render_pdf.py out.docx`: the PDF beside the docx, through LibreOffice or Microsoft Word.
- `scripts/measure_pdf.py out.pdf`: Gate 2b. Every gap and left edge measured against the standard.

Dependencies: python-docx and pypdf. LibreOffice or Microsoft Word to render.

## Sources

- National Archives and Records Administration. Guide for Preparing NARA Correspondence: A Supplement to NARA 201.
- Plain Language Action and Information Network. Federal Plain Language Guidelines, March 2011, Rev. 1, May 2011.
- Purdue Online Writing Lab. Basic Business Letters.
- Connor, P. Business Letters: Format. Writing@CSU, Colorado State University.
- University of Arkansas Walton College, Business Communication Lab. Formatting the Business Letter.
