---
name: thank-you-letter
description: >
  Writes a thank-you note or letter for what a person did at one event or stretch of work, from the
  user's notes: the acts and when, what they made possible with the user's own numbers, and the thanks,
  warm and plain, with no inflated or generic praise. A script fails a number, month, weekday, or name
  that appears nowhere in the notes, and an uncertain or approximate number stated as fact.
  The letter form is built, checked, and measured with the letter skill's scripts. The person stays a
  label until the last step. Use when the user says "thank-you letter", "thank you note", "letter of
  appreciation", "thank my team member", "thank the volunteer", "recognize someone for", or "a note
  for their file".
metadata:
  version: "0.2.0"
  tier: signed
---

# Thank-you letter

The product is a thank-you the person keeps: a note for an email or a card, or a letter the user prints and signs. It fails in six ways. It thanks for "all your hard work" and names no act. It goes out weeks late with an apology. It praises in words that would fit anyone. It states a fact the user did not give. It carries a detail about the person's health or family into their file. It asks for something. It carries the person's name through the session. Every step below closes one of those.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs the body: every fact comes from the user's notes or this request. Standard 13 governs the person: a label in the session, the name at the last step on the user's computer.

## Your own material (read first, every time)

1. `Overrides/thank-you-letter.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/thank-you-letter/`, if it has files. The user's own approved letters come before `references/exemplar.md`. Read them for form after the facts are confirmed, never for content.
3. INDEX.md: search for an existing version of this thank-you (standard 11). Underscore folders are not indexed.
4. The rules file: the Identity section, the working label, the tone line under `How I want drafts written`, the `Label assisted work` line, and the AI policy line. "Ask me each time" means ask before each product, and the answer covers that product only.
5. A letter on an employer's letterhead, or one that goes in a personnel file, is employer material. Check the AI policy line first (standard 13). Where the policy forbids AI for the task, stop and say so. Where the employer has a recognition form or a letter format, in the Reference folder or in the place the rules file's AI policy line names, follow it (standard 5) and say where it differs from this standard.
6. When a letter comes back with edits, or the person or their manager answers differently than expected, tell the user `aar` will capture it.

## What the method stands on

`references/standard.md` is the whole standard, with the research table, the numbered rules, and the sources. Read it before the first draft of a session. `references/recognition-extract.md` carries the public domain OPM passages verbatim. `references/exemplar.md` has one letter and one note, annotated, and the intake. The letter form follows the `letter` skill's own `references/standard.md` for format. In short:

| Finding | Source | What the tool does |
|---|---|---|
| A sincere thank-you is for "a specific job well done". The "I" format: I saw what you did, I appreciate it, it's important, it makes me feel. The award matches the achievement and comes soon after it. | OPM, Rewarding and The Power of Positive Feedback (public domain) | One event per letter, in that order: the act and the thanks, why it mattered, what it meant to the writer. Words the size of the act. |
| Praise of the other person's actions predicted them feeling understood and valued. Talk of the writer's own benefit did not. | Algoe, Kurtz, and Hilaire, 2016 | The act is told with "you" as the subject and a past tense verb. |
| Praise reads as insincere when it is overly general or highly effusive. Descriptive praise informs. | Henderlong and Lepper, 2002, a review of studies with children, applied by analogy | No inflated or generic words, which the check warns on, and no trait praise, which it fails. |
| A thank-you roughly doubled the chance that a helper gave more help, through feeling socially valued. In the first study the thanks carried a request for more help. | Grant and Gino, 2010 | Say what the act made possible for others. "Ask for nothing" is a tool choice, not this study's finding. |
| Writers overestimate the awkwardness of thanks. Recipients weigh warmth over polish. | Kumar and Epley, 2018 | Warm and plain. No apology, no hedge. |
| Generic, repeated appreciation loses its effect. Fit matters, including public or private thanks. | Kong and others, 2025, as reported, the study not read | No stock line. A copy to a file or a manager only where the user wants it. |

## Before you draft

Assume it already failed: the person read it and felt nothing, or felt it could have been written about anyone, or found a fact that was not true, or found something private about themselves in their file. Write three reasons before you draft, then check the draft against each.

Ask only the questions whose answers change the thank-you, and never put a candidate answer inside the question. "What did the tire station handle that day, in numbers?" not "Was it about 20 flats?"

Say what you had to assume, in the reply and not in the letter. Never write that the rest is covered.

## Workflow

Copy this checklist and track it:

```
Thank-you progress:
- [ ] 1. Own material read (override, exemplars, INDEX.md, rules file, AI policy)
- [ ] 2. Facts listed from the notes, each with where it came from. Uncertain facts and personal details marked
- [ ] 3. Form chosen: note or letter. For a letter, the copy question answered or asked once
- [ ] 4. Three failure reasons written
- [ ] 5. Drafted in 00 Inbox: the note as <name>.md, the letter as the letter skill's spec <name>.json
- [ ] 6. Content gate: python3 <this skill's folder>/scripts/thanks_check.py "00 Inbox/<name>.md" (or .json) --source "<notes file>" --source CLAUDE.md exits 0
- [ ] 7. Letter only: python3 <this skill's folder>/../letter/scripts/build_letter.py "00 Inbox/<name>.json" "00 Inbox/<name>.docx"
- [ ] 8. Letter only: python3 <this skill's folder>/../letter/scripts/qc_letter.py "00 Inbox/<name>.docx" [--label] exits 0
- [ ] 9. Letter only: python3 <this skill's folder>/../letter/scripts/render_pdf.py "00 Inbox/<name>.docx", then python3 <this skill's folder>/../letter/scripts/measure_pdf.py "00 Inbox/<name>.pdf" exits 0
- [ ] 10. Read as the person will: the PDF as a page, or the note as text. Each number checked against the noun it counts. Letter for a file: the red-team agent run
- [ ] 11. Saved: python3 _build/save_product.py "00 Inbox/<name>.<ext>" "<topic folder>" --move, each file
```

**Step 2, facts.** Read every note the user named. When the notes or the request carry the person's real name, say so in one line, work on the label from then on, and never write the name into a draft, a spec, or a saved file. Suggest the user replace it with the label in the notes, or run `privacy-check`. List each act, date, weekday, number, and named place, group, or event the thank-you will use, with the line it came from. A number the notes mark as uncertain ("I think the line was half as long, not sure") is asked about. When the user cannot answer, leave it out and name it in the reply. Never round it, never soften it into "about", never choose. When the user confirms it, add the answer to the notes before step 6. A number the notes give as approximate ("about 40 riders") stays approximate. A detail about the person's health, family, or money that is not the act itself stays out even when the notes give it, and the reply says it was left out. Where the act is a gift of money or care for the user's family, name the act plainly and nothing more. Another person the notes name by label (a coworker, a manager) is named in the thank-you only when it needs them, and then by the role the notes give ("our newest volunteer", "the store manager"), in the body and on the copy line. A second label prints only when the user wants that name on the page.

**Step 3, form.** "Print and sign", "for her file", or "mail" is a letter. "Email", "card", "text", or "quick note" is a note. When the request does not say, ask. For a letter that the notes or the request do not settle, ask once whether a copy goes to the person's file or their manager. Never add a copy the user did not ask for. Say the copy in the user's words: "her file" is "your file", never upgraded to a personnel file. Never write that a copy was already sent, filed, or requested. When the user cannot answer, leave the copy line off and say so.

**Step 5, draft.** Write the body to the standard (`references/standard.md` section 1 and 2):

- Paragraph 1: the act and when, and thank you. "Thank you for running the tire station at the fall repair clinic on Saturday, October 24." The thanks is in this paragraph.
- Paragraph 2: what the person did, with "you" as the subject and a plain past tense verb, and what it made possible, with the notes' numbers. "You fixed 23 flats and trued 6 wheels." "You showed four kids how to patch a tube themselves."
- Last: two or three sentences, never one bare line. What the acts made possible for the writer or the team, as far as the notes carry it ("I was away that week, and the front desk ran without me"), then a second thanks for the specific thing. The second thanks is one plain sentence about the whole, never a list that repeats the body. Ask the user what it meant to them when the notes do not say. With no answer, state only what the notes carry. For a letter with a copy line, a plain sentence that says where the copies go, in the user's words.
- Thanks twice: once in the first paragraph, once in the last. No word or line the check names as inflated, stock, or trait praise. Nothing asked for: no "keep it up", no "going forward". No apology, no hedge, no "I am writing to".
- A note runs one to three short paragraphs, about 150 words at most. A letter runs two to four body paragraphs, about 250 words at most, one page.
- Tone follows the rules file's tone line. Warm and courteous by default. Short is not curt: a sentence keeps the connective that ties the act to its effect (so, because, which).
- One idea per sentence. No em or en dash. Rewrite the sentence, do not swap in a colon.
- Several people from one event: each thank-you names that person's own acts and numbers. Never send near-identical notes.
- Send it soon after the act. When the act was weeks ago, write it anyway, with no apology for the delay.

The person is the working label, `<PERSON>` or the one the rules file records, everywhere. A label is capitals, digits, and underscores inside angle brackets, one distinct label per person.

- A note: `Dear <PERSON>,` or `<PERSON>,`, the body, a close ("Warmly," "With thanks,"), and the writer's name as the rules file prints it. Save it as `00 Inbox/<name>.md`. The user types the name as they greet the person when `substitute.py` asks.
- A letter: the `letter` skill's spec, with its identity rules (that skill's step 3): the return address, the name as it prints, and title lines from the rules file. Title lines print when the user writes in that role, as a manager does. Writing in a work role, the return address opens with the organization's name as the rules file gives it, and the inside address is the label, then the organization when it is the user's own workplace. A job title prints under the label only when the notes give it. The person's home address never enters the session, and the user writes it on the envelope. Greeting by first name: the inside address is `<FIRST> <SURNAME>` and the salutation `Dear <FIRST>:`. Otherwise `<PERSON>` in both. A copy goes on the spec's `cc` line, one entry for each copy the user asked for: the person's role and organization (the role the notes give and the organization's name), or the words the user used for a place. A copy for the person's own file needs no cc entry: the body sentence says it, and the cc line lists only the other copies. `label` is true when the rules file says `Label assisted work: yes`, and step 8 then runs with `--label`.

**Step 6, content gate.** `thanks_check.py` reads the note, or the spec's paragraphs, recipient, salutation, and cc. Pass `--source` with the notes file, again with the rules file (it holds the organization's name), and once more with the request saved as text when the request itself carries a fact. It must exit 0. It fails a number, month, weekday, or mid-sentence capitalized name the sources do not hold, a number the notes give only as uncertain, an approximate number stated exactly, and trait praise: cut it, or ask the user. It fails a body with no "you" act, no count, or no thanks, and a recipient or salutation with no label. A date, a time, or a year is not a count. When the user gave no number at all, run it with `--no-count` and say so in the reply. It cannot see whether a number counts the right noun, or a name that opens a sentence: read for both. Read every warning. A request, or a health, family, or money detail that is not the act, is always fixed. Fix each other warning, or keep it and say why in the reply.

**Steps 7 to 9, the letter form.** The letter skill's scripts are called in place, from its folder. Never copy them. `qc_letter.py` must exit 0. A working label warning is expected and stays. `render_pdf.py` uses LibreOffice or Microsoft Word. With neither, tell the user to open the docx, save it as PDF beside it, and run `measure_pdf.py` on that file, and say Gate 2b did not run. `measure_pdf.py` must exit 0 on one page. On a failure, fix the spec and rebuild. Never hand edit spacing (standard 8). Cut words.

**Step 10, read it.** Read the PDF itself or the note as text, as the person will. Does it name what they did, in numbers they will recognize, with nothing about them they did not share? A letter that goes in a file is signed: give the `red-team` agent the letter text, `references/standard.md`, and `references/exemplar.md`, and nothing about how it was made. Fix what is real. Rerun step 6, and steps 7 to 9 for a letter.

**Step 11, save and deliver.** Save through `_build/save_product.py` into the topic folder the rules file names: the note, or the docx and the PDF. Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive` with its version and date appended. The reply names every path, the gate results, each fact left out and why, what was assumed, and the open items. Then the names: "Before you print or send, run `python3 <this skill's folder>/../privacy-check/scripts/substitute.py` on your own computer, once per label. Each run reads the file the run before wrote and writes a new one with `--out`. It asks for the name once and stores nothing." Give each command in full, in order. For a first name greeting, one run with `<SURNAME>`, where the user types the surname, and one with `<FIRST>`, where the user types the first name. Open the last named copy and read the name in every place it prints before printing or sending. For a letter, then run `render_pdf.py` and `measure_pdf.py` on the last named copy, and print it only when the measure exits 0 with the same page count. Delete the in-between copies, and the named copy once it is sent.

## Rules

- One event or stretch of work per thank-you, and the acts the person did in it. A year of good work is a review or a recommendation. Say so once and ask which event to name.
- Every number, date, weekday, and name comes from the user's notes or this request. An uncertain figure is asked about or left out, never chosen.
- The act is told with "you" as the subject. The writer's feelings come after it, never in place of it.
- No inflated, stock, or trait praise. The size of the words matches the size of the act.
- A thank-you asks for nothing.
- Nothing about the person beyond the act: no health, family, or money detail that is not the act itself, even when the notes give it.
- The person's name never enters the session. The label goes in, and the name goes in at the last step on the user's computer.
- A copy to a file or a manager only where the user asked for it.
- Where the facts reach a formal award in the user's employer's recognition program, say so once, then write the thank-you if that is still wanted.
- Build only the thank-you that was asked for. A card version or a message to the manager is offered, not built.
- When the rules file says to label assisted work, the letter's footer carries "Drafted with AI assistance (Dolan AI). The author owns the words." and a note carries it at the top of the working file.
- Never say a gate ran when it did not.

## Scripts

- `scripts/thanks_check.py <note.md|spec.json> --source <notes> [--source <file>]... [--no-count]`: the content gate. Exit 0 is no failures. It skips a first line that is the assisted work label.
- The letter form uses the `letter` skill's scripts in place: `../letter/scripts/build_letter.py`, `../letter/scripts/qc_letter.py`, `../letter/scripts/render_pdf.py`, `../letter/scripts/measure_pdf.py`.
- Names at the last step: `../privacy-check/scripts/substitute.py`.

Dependencies: python-docx and pypdf for the letter form. LibreOffice or Microsoft Word to render.

## Sources

- U.S. Office of Personnel Management. Performance Management Cycle: Rewarding, and The Power of Positive Feedback.
- Algoe, S. B., Kurtz, L. E., and Hilaire, N. M. (2016). Putting the "you" in "thank you". Social Psychological and Personality Science, 7(7).
- Henderlong, J., and Lepper, M. R. (2002). The effects of praise on children's intrinsic motivation. Psychological Bulletin, 128(5).
- Grant, A. M., and Gino, F. (2010). A little thanks goes a long way. Journal of Personality and Social Psychology, 98(6).
- Kumar, A., and Epley, N. (2018). Undervaluing gratitude. Psychological Science, 29(9).
- Kong, D. T., and others (2025). More than words. Journal of Management, as reported by the University of Colorado Boulder.
- Plain Language Action and Information Network. Federal Plain Language Guidelines, carried by the `letter` skill.
