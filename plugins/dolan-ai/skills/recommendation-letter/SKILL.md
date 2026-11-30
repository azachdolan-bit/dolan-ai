---
name: recommendation-letter
description: >
  Drafts and checks a recommendation letter the user signs for someone they have observed: an
  employee's internal promotion or a new job, a student's scholarship, program, or school. The letter
  states the writer's standing, recommends in the strength the writer means, ranks against a real
  denominator, answers the reader's own criteria with numbers traced to the user's notes, and tells one
  dated scene. A script checks the content and the bias and doubt raiser language, and the letter
  skill's scripts build and measure the page. The candidate stays a working label until the last step.
  Use when the user says "letter of recommendation", "recommendation letter", "reference letter",
  "recommend my employee for", "promotion letter", "scholarship letter", or
  "write a rec for".
metadata:
  version: "0.2.0"
  tier: signed
---

# Recommendation letter

A reader decides on this letter in a minute. What survives is a recommendation from someone with standing, a ranking with a denominator, two to four numbers that answer what the reader scores, and one scene the writer saw. Adjectives do not survive. The letter fails in six ways: it states a fact the notes do not, it praises with no evidence, it answers criteria the reader did not set, it carries a doubt raiser or a personal detail, it names the candidate in the session, or its page is wrong. Every step below closes one of those.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs the body: every fact comes from the user's notes or sources. Standard 13 governs the candidate: a label in the session, the name at the last step.

## Your own material (read first, every time)

1. `Overrides/recommendation-letter.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/recommendation-letter/`, if it has files. The user's approved letters come before `references/exemplar.md`. Read them for form after the facts are confirmed, never for content.
3. INDEX.md: search for an existing letter for this candidate and this opportunity (standard 11). Underscore folders are not indexed.
4. The rules file: the Identity section, the working label, `How I want drafts written`, the `Label assisted work` line, and the AI policy line.
5. The AI policy line, before any employer or school material goes in (standard 13): a personnel file, a performance review, a student record. Where the policy keeps it out, leave it out and say in the reply what was left out. Where the policy forbids AI for the task, stop and say so. Where the line is not recorded, ask once before the letter is drafted. Where the line names a policy document rather than a rule, read the document from the Reference folder before personnel or student material goes in.
6. The employer's or school's rules on references, from the Reference folder: whether references go through human resources, and whether the writer may sign with a title or on letterhead. A letter on letterhead follows that organization's correspondence manual (the `letter` skill, own material item 5). When nothing is on disk, ask once whether the writer may write this reference in their role, and record the answer.
7. When a letter comes back with edits, or the reader decides differently than expected, tell the user `aar` will capture it.

## What the method stands on

`references/standard.md` is the whole standard with its research and sources. Read it before the first draft of a session. `references/intake.md` holds the questions. `references/exemplar.md` holds a fictional strong letter and a weak one, annotated. The page follows the `letter` skill's block format (`../letter/references/standard.md`). In short:

| Finding | Source | What the tool does |
|---|---|---|
| Full assurance takes the writer's relationship, the candidate's specific record, and a comparison. Letters for women ran shorter, with more doubt raisers and more effort words. | Trix and Psenka 2003 | Standing, specifics, and a ranking in every letter. A short body warns. |
| Negativity, faint praise, hedges, and irrelevant detail lower the reader's rating. | Madera and others 2019 | `rec_check.py` warns on each. Personal detail fails. |
| Warmth words in letters went with lower hiring ratings. Standout words went with ability words. | Madera, Hebl, and Martin 2009. Schmader and others 2007 | Effort, warmth, and standout words warn when no fact stands beside them. |
| Organize around the reader's criteria, rank against peers, back every strength with an example, do not bury the lede. | UNC Writing Center. University of Chicago CCRF | The criteria list in the spec, checked by script. The recommendation in paragraph 1. |
| Promotion requests rest on evaluations or metrics, not a manager's opinion. | Purdue University Human Resources | Every claim carries a number or a dated observation, traced to the notes. |
| Grades need the student's written consent. Personal observation does not. Protected traits never decide a promotion or a reference. | U.S. Department of Education (FERPA). EEOC | Education record items and protected traits fail the check. |

## Before you draft

Assume it already failed: the reader read it and learned nothing they could score, or the panel chose someone else and their notes said why. Write three reasons before you build anything, then check the draft against each.

Ask only the questions whose answers change the letter, and never put a candidate answer inside the question. "Best of how many, over what period?" not "Is she the best of your 11 mechanics?"

Say what you had to assume, in the reply and not in the letter. Never write that the rest is covered.

## Workflow

Copy this checklist and track it:

```
Recommendation letter progress:
- [ ] 1. Own material read (override, exemplars, INDEX.md, rules file, AI policy)
- [ ] 2. The reader: opportunity, decision maker, criteria, deadline, form, limits
- [ ] 3. Intake: only the questions the notes do not answer (references/intake.md)
- [ ] 4. Fact list with sources. Uncertain facts, gaps, and what stays out marked. Read back
- [ ] 5. Three failure reasons written. Spec written to 00 Inbox/<name>.json
- [ ] 6. Content gate: python3 <this skill's folder>/scripts/rec_check.py "00 Inbox/<name>.json" --notes "<notes>" ... exits 0
- [ ] 7. Language: every warning read and fixed, pronoun swap read, precision check run
- [ ] 8. Built: python3 <this skill's folder>/../letter/scripts/build_letter.py "00 Inbox/<name>.json" "00 Inbox/<name>.docx"
- [ ] 9. Gate 2a: python3 <this skill's folder>/../letter/scripts/qc_letter.py "00 Inbox/<name>.docx" [--label] exits 0
- [ ] 10. Rendered and Gate 2b: render_pdf.py, then measure_pdf.py exits 0. One page. The PDF read as pages
- [ ] 11. Blind evidence-reviewer and red-team run. Fixes applied, steps 6 to 10 rerun
- [ ] 12. Saved: python3 _build/save_product.py "00 Inbox/<name>.docx" "<topic folder>" --move, then the PDF
```

**Step 2, the reader.** Name the opportunity exactly as the posting or award gives it. Read what the reader scores from the user's files: the posting, the award's criteria, the promotion guide (standard 5). With none on disk, ask what the reader decides on and record it. A page or word limit set by the reader governs.

**Step 3, intake.** Read every note and source the user named first. Then ask only what `references/intake.md` needs and the notes do not answer. Ask intake question 7, the strength in the writer's own words, every time unless the notes record it in the writer's words, and record it as `rec.strength`. When the writer cannot recommend this candidate for this opportunity, say so before drafting and let the writer decide. A lukewarm letter is never written silently. The letter is drafted for the person who observed the candidate and signs it. When the user is the candidate drafting their own letter, do not draft it. Offer a fact list the recommender can use, and build it only when asked. When the user brings a draft, ask whose it is (standard 11). A draft the candidate wrote for the writer to sign is not the writer's letter: build from the writer's own facts and read the draft for nothing but leads to ask about. When a notes file names the candidate, do not copy the name anywhere. Ask the user to replace it with the working label in the notes file, and work from the label. When the reader wants a form field or an email rather than a letter, write the body to the same shape, run the content gate on the spec, save the text as a `.txt` file through the save gate, and say the page gates do not apply.

**Step 4, facts.** List each fact the letter will use with the file it came from: the standing and period, the ranking and its denominator, each number with its period, the scene and its date, the candidate's next step. A quotation is copied character for character. Then mark:

- A fact the notes give two ways ("23, or maybe 25"). Ask. When the user cannot answer, write around it with no number ("every rider who came in before the start") and name the open item in the reply. Never pick one, never invent a range.
- A claim with no number ("complaints went way down"). Ask for the figure. Without one, keep the claim in the notes' own terms with no figure and no added intensifier ("complaints went down after she began taking them"), and name the missing figure in the reply. Cut it only when the notes do not say it.
- A relative date ("this year", "so far", "last spring"). Resolve it from the notes' own dates, never from today's date. When the notes do not settle the year, ask, or write the period without it.
- A criterion the candidate has not met. The letter never claims it. When the reader will see the gap (an internal posting, a stated requirement), the letter names it in one plain sentence with what the candidate has done toward it, as facts from the notes. A named gap is not faint praise.
- A fact whose period the notes leave open ("38 Saturdays so far this year"). Keep the fact with the period the notes state ("Since January 2025 she has run our Saturday shift, 38 Saturdays so far") rather than cutting it, and ask about the year in the reply. Never add a year or a hedge the notes do not carry. When the letter's date and the notes' periods may differ by a year, the reply's first open item says so.
- A gap the reader would not see. Do not volunteer it. Record the criterion with `"skip": "gap the reader will not see"` and name it in the reply.
- What stays out (standard section 5): health, family, protected traits, age, appearance, a family member's circumstances, hardship the candidate did not ask for, a student's grades without written consent, anything the AI policy keeps out. List each item left out for the reply.

Read the fact list back to the user and wait for a yes. When the user has said to go ahead without questions, proceed and carry every open item into the reply. Going ahead without questions never sets the strength, the consent, or the circumstances flags: `rec.strength` is `""`, the letter says "I recommend" with no strength phrase, and the reply's first open item asks for the strength.

**Step 5, spec.** Write the `letter` skill's spec (`../letter/SKILL.md`, step 4) with a `rec` block, in `00 Inbox`:

```json
{
  "return_address": ["Street", "City, ST 00000"],
  "date": "2026-12-01",
  "recipient": ["Promotion Committee", "Organization", "Street", "City, ST 00000"],
  "subject": "Recommendation for <opportunity>",
  "salutation": "Dear Promotion Committee:",
  "paragraphs": ["...", "..."],
  "close": "Sincerely,",
  "name": "Name as it prints",
  "title_lines": ["Title", "Organization"],
  "label": false,
  "rec": {
    "candidate": "<PERSON>",
    "pronouns": "she",
    "opportunity": "exact name of the role or award",
    "strength": "the writer's own words, or empty",
    "criteria": [{"name": "what the reader scores", "terms": ["words in the letter that show it"]}],
    "education_record_consent": false,
    "circumstances_from_candidate": false
  }
}
```

Identity values come from the rules file exactly, as the `letter` skill's step 3 says. The letter's date is the day the user will sign. When that is not known, use today's date and say so. The recipient is the committee or office the notes name. A person the notes name as the reader is `<PERSON_B>`, greeted as `Dear <PERSON_B>:`. `<LAST>` is the candidate's surname only, and only when the surname is one word with no suffix. Otherwise use the full label. The subject line names the opportunity, never the label: the build writes the subject into the file's title, which substitute.py does not rewrite. The candidate is the working label, `<PERSON>` or the label the rules file records, everywhere. After the first mention use the label again, or the courtesy title and `<LAST>` the user chose, and the same form for every candidate the user writes for. Every criterion the reader scores is in `criteria`. A criterion the writer has no knowledge of carries `"skip": "<reason>"` and is named in the reply. A criterion the candidate has not met and the reader will see is not skipped: its terms appear in the gap sentence. A term of the opportunity that the check blocks (a "Health Sciences Award", an "injury prevention" duty) goes in `allow` with a reason the user gave. `education_record_consent` is true only when the user says the student gave written consent naming these records, the purpose, and this recipient, and `circumstances_from_candidate` only when the candidate asked in writing for that context for this letter and the reader asks for context.

Write the body to the shape (`references/standard.md` section 2):

1. The recommendation in the strength the writer means, naming the opportunity, then the standing: relationship, capacity, period with month and year, direct observation.
2. The ranking: best of how many, in what respect, over what period, with the denominator from the notes. No ranking when the writer will not give one. Never "among the best".
3. One paragraph per criterion, two to five, in the reader's order. Each names what the reader looks for in its first sentence, in the writer's own words, and no two paragraphs open with the same formula. Each carries that criterion's numbers and nothing from another criterion. A gap gets its own short paragraph or the last sentence of the nearest one.
4. One scene: dated, what happened, what the candidate did, what came of it, in plain past tense.
5. The close: what the evidence says about the role ("She already runs this floor two days a week"), what the writer expects of the candidate in it, and the candidate's next step when the notes give it and it bears on the role. No new claim.
6. An offer to answer questions and the contact line from the rules file.

One idea per sentence, active voice, numbers as numerals, no filler, no em or en dash. Tone follows the rules file's tone line. Short is not curt: a sentence keeps the connective that relates two facts (after, because, so), and the letter reads as the writer's case for the candidate, not a list of entries.

**Step 6, content gate.** Run `python3 <this skill's folder>/scripts/rec_check.py "00 Inbox/<name>.json" --notes "<each notes file>" --notes "<the posting or criteria file>"`. It must exit 0. Every number it reports as not in the notes is a fact the user did not give: cut it or use the notes' figure as written.

**Step 7, language.** Read every warning. An effort word (hardworking, reliable, dedicated) or a warmth word (cheerful, helpful, kind) becomes what it produced, with the number, or is cut. A standout word stays only beside its fact. A hedge, faint praise, a negative turn, or a cliche is cut unless the reader asked for it. Then the pronoun swap read: read the body with the candidate's pronouns swapped, and change any sentence that reads differently. Then run `python3 <this skill's folder>/../think/scripts/precision_check.py` on a text file of the body paragraphs only. Rerun step 6 after any change.

**Steps 8 to 10, build and page.** Build with `python3 <this skill's folder>/../letter/scripts/build_letter.py`. Run Gate 2a with `python3 <this skill's folder>/../letter/scripts/qc_letter.py`. It must exit 0, and the working label warning is expected. Render with `python3 <this skill's folder>/../letter/scripts/render_pdf.py` and run Gate 2b with `python3 <this skill's folder>/../letter/scripts/measure_pdf.py`. It must exit 0. One page when the evidence fits. When the reader sets no limit, the letter may run onto a second page before a criterion loses its strongest number, and never past a page and a half. When the reader sets a limit, the limit governs. With no renderer, tell the user to save the docx as PDF beside it and run `measure_pdf.py` on that file, and say Gate 2b did not run. Read the PDF itself. A letter over its limit is cut in words, never in spacing (standard 8): filler and repeated facts go first, a criterion's strongest number last. Rebuild and rerun both gates.

**Step 11, blind reviewers.** Give the `evidence-reviewer` agent the letter text and the notes and sources only. Cut or fix every claim it does not grade SUBSTANTIVE. The letter is signed: give the `red-team` agent the letter text, `references/standard.md`, and `references/exemplar.md` or the user's own exemplar, and nothing about how it was made. Fix what is real. A finding that would cut what this standard requires (a named gap, the ranking, a criterion's evidence) is answered in the reply, not applied. Rerun steps 6 to 10.

**Step 12, save and deliver.** Save the docx and the PDF through `_build/save_product.py` into the topic folder the rules file names. Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive` with its version and date appended. The spec stays in `00 Inbox` or an underscore folder. The reply names both paths, the content gate and Gates 2a and 2b results, what was left out and why, the open items, and what was assumed. It ends: "Before you print, run `python3 <this skill's folder>/../privacy-check/scripts/substitute.py "<file>.docx" --label "<PERSON>"` on your own computer. It asks for the name once. Type the full name with no courtesy title or suffix. It writes a named copy beside this one. Then run `render_pdf.py` and `measure_pdf.py` on the named copy, and print it only when the measure exits 0 with the same page count." Give one substitute.py command per label, the candidate's first, so `<LAST>` takes the candidate's surname.

## Rules

- Every number, date, count, ranking denominator, and quotation comes from the user's notes or sources, as written. An uncertain fact is asked about or written around, never decided.
- Never claim a strength the notes say the candidate lacks.
- Never rank when the writer will not. "Among the best" is never written.
- The writer observed the candidate and signs. The tool never drafts a candidate's own letter.
- Nothing about health, family, protected traits, age, or appearance, even favorable. A student's grades only with written consent. Hardship only when the candidate asked for it and the reader asks for context.
- The candidate's name never enters the session. The label goes in, and the name goes in at the last step on the user's computer.
- Build only the letter that was asked for. A second letter for another opportunity is offered, not built.
- With no `Label assisted work` line, or one marked not recorded, ask once at the first rendered product and record the answer (standard 13).
- When the rules file says `Label assisted work: yes`, the spec sets `"label": true`, Gate 2a runs with `--label`, and the footer carries "Drafted with AI assistance (Dolan AI). The author owns the words." "Ask me each time" means ask before each product, and the answer covers that product only.
- Never say a gate ran when it did not.

## Scripts

- `scripts/rec_check.py spec.json --notes notes.md [--notes more.md]...`: the content gate. Strength, shape, ranking, criteria, numbers and number words traced to the notes (notes in .md, .txt, .docx, or .pdf), contact line, blocked content, the subject line, and the language warnings. It cannot tell which noun a number belongs to: that is the evidence reviewer's job. Exit 0 is clean.
- The page uses the `letter` skill's scripts, called from this skill's folder as `../letter/scripts/`: `build_letter.py`, `qc_letter.py` (Gate 2a), `render_pdf.py`, and `measure_pdf.py` (Gate 2b).
- `../privacy-check/scripts/substitute.py`: the name, on the user's computer, at the last step.

Dependencies: python-docx and pypdf. LibreOffice or Microsoft Word to render.

## Sources

- Trix, F., and Psenka, C. Exploring the color of glass: Letters of recommendation for female and male medical faculty. Discourse and Society, 2003.
- Madera, J. M., Hebl, M. R., Dial, H., Martin, R., and Valian, V. Raising doubt in letters of recommendation for academia. Journal of Business and Psychology, 2019.
- Madera, J. M., Hebl, M. R., and Martin, R. C. Gender and letters of recommendation for academia: Agentic and communal differences. Journal of Applied Psychology, 2009.
- Schmader, T., Whitehead, J., and Wysocki, V. H. A linguistic comparison of letters of recommendation for male and female chemistry and biochemistry job applicants. Sex Roles, 2007.
- Dutt, K., and others. Gender differences in recommendation letters for postdoctoral fellowships in geoscience. Nature Geoscience, 2016.
- University of Arizona Commission on the Status of Women. Avoiding Gender Bias in Reference Writing.
- The Writing Center, University of North Carolina at Chapel Hill. Letters of Recommendation.
- University of Chicago, College Center for Research and Fellowships. Writing Recommendations for Nationally Competitive Opportunities.
- Purdue University Human Resources. Staff Promotion Guidelines.
- University of Michigan Career Center. Best Practices for Letter Writers.
- U.S. Department of Education, Student Privacy Policy Office. FAQ on personal knowledge or observations.
- U.S. Equal Employment Opportunity Commission. Prohibited Employment Policies/Practices.
