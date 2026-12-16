---
name: naval-letter
description: >
  Use when the user says "naval letter", "endorse this", "first endorsement", or "SECNAV format". Drafts,
  builds, and checks a naval letter or endorsement, ready to sign. For a business letter, use letter.
metadata:
  version: "0.1.0"
  tier: signed
---

# Naval letter

The product is correspondence the user signs: a naval letter, an endorsement on a letter moving through the chain, or a memorandum for the record, as a `.docx` and a `.pdf` in their folder. It fails in five ways. It says something the sources do not. Its references do not resolve both ways. It invents an identity line. It carries another person's name through the session. Its page looks right as code and wrong on paper. Every step below closes one of those.

Correspondence evaluates no one, so this tool drafts. One exception: a letter whose purpose is to judge a person (a recommendation, an appreciation, a counseling, a statement about conduct) follows the rule the award, fitrep, and counseling tools follow. The writer writes the paragraphs that judge the person, and the tool coaches, edits, and checks them with `award/scripts/edit_check.py`. The tool still builds the heading, routing, and format.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs the body: every fact comes from the user's notes or sources. Standard 8 governs the page: never compress spacing, margins, or the signature space to fit. Cut words. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Your own material (read first, every time)

1. The rules file's AI policy line. Where the user's command forbids AI help on correspondence, stop and say so.
2. `Overrides/naval-letter.md` in the working folder, if it exists: letterhead or plain paper, how the command endorses, who signs by direction. The command's way wins. Say in one line what it changed.
3. `Reference/Exemplars/naval-letter/`, if it has files. The command's own signed letters come before anything here, for form only, after the facts are confirmed.
4. The command's correspondence order or template in Reference, then the user's copy of SECNAV M-5216.5 (standard 5). Where neither is on disk, say so and use `references/standard.md`.
5. The rules file's correspondence identity block: SSIC default, originator code, From line, usual To line, signature form, and point of contact line. Never invent one. A value the user declines to record becomes a placeholder the gate refuses.
6. INDEX.md: an earlier version of this letter, and for an endorsement the basic letter and every earlier endorsement (standard 11).
7. Another person is `<MARINE>` or `<PERSON>`, with grade and billet kept. Never ask for a name, an EDIPI, or a social security number. The name goes in at the last step on the user's computer with `privacy-check/scripts/substitute.py`.
8. When a letter comes back with edits, tell the user `capture-lesson` will capture it.

## What the method stands on

`references/standard.md` is the letter standard: format, identity, substance, references and enclosures, gates, and the measured targets. `references/endorsement.md` quotes SECNAV M-5216.5 chapter 9 with its paragraph numbers. In short:

| Finding | Source | What the tool does |
|---|---|---|
| SSIC block at the right, From, To, Via, Subj in capitals, Ref by letter, Encl by number, paragraphs 1. a. (1) (a), signature on the fourth line below the text, continuation pages repeat the Subj. | SECNAV M-5216.5, chapters 2 and 7 | `build_letter.py` lays it out on a pinned 13.8 point grid. `measure_pdf.py` measures it. |
| An endorsement carries an identification line naming the basic letter, the same Subj, and only the references and enclosures it adds, lettered and numbered by continuing the basic letter's sequence. A significant endorsement carries a copy to block. | SECNAV M-5216.5, chapter 9 (9-2.1 to 9-2.6) | `endorsement_check.py` checks each against the basic letter's own identifiers. |
| Every reference is cited in the body and every citation resolves. Enclosure titles match the documents verbatim. | `references/standard.md` section 4 | `qc_letter.py` checks both directions. |

## Before you draft

1. **Assume it already failed** and write three reasons before you build anything: the addressee could not act on it, a reference did not resolve, the endorsement repeated what the basic letter said and added no reason. Check the draft against each.
2. **Ask only what changes the letter,** one question at a time, and never put a candidate answer inside the question. For an endorsement, use `references/endorsement-intake.md`.
3. **Say what you assumed,** in the reply and in a note to the signer, never in the letter. Never write that the rest is covered.
4. **Before it is signed:** the `red-team` agent, blind, with the letter text, `references/standard.md`, and an exemplar if one exists.

## Workflow

Copy this checklist and track it:

```
Naval letter or endorsement:
- [ ] 1. AI policy, override, exemplars, correspondence order, identity block, INDEX.md read
- [ ] 2. Sources listed from the folder. Each reference is one real document by its actual title
- [ ] 3. Facts listed from the notes and sources, each with where it came from. Uncertain facts asked about
- [ ] 4. Endorsement only: the basic letter's identifiers, Subj, references, enclosures, copy to addressees, and earlier endorsers. The endorser's action and the facts behind it
- [ ] 5. Three failure reasons written. Spec written to "00 Inbox/<name>.json"
- [ ] 6. Endorsement only: python3 <this skill's folder>/scripts/endorsement_check.py "00 Inbox/<name>.json" --basic-subj "..." --basic-refs ... --basic-encls ... --originator "..." --prior-endorsers ... exits 0
- [ ] 7. Built: python3 <this skill's folder>/scripts/build_letter.py "00 Inbox/<name>.json" "00 Inbox/<name>.docx"
- [ ] 8. Gate 2a: python3 <this skill's folder>/scripts/qc_letter.py "00 Inbox/<name>.docx" --encl-title "<title>" ... [--kind endorsement|mfr] [--label] exits 0
- [ ] 9. Rendered: python3 <this skill's folder>/scripts/render_pdf.py "00 Inbox/<name>.docx"
- [ ] 10. Gate 2b: python3 <this skill's folder>/scripts/measure_pdf.py "00 Inbox/<name>.pdf" exits 0. The PDF read as pages
- [ ] 11. Blind reviewers where they apply. Cuts applied, rebuilt, Gates 2a and 2b rerun
- [ ] 12. Saved through _build/save_product.py, the docx and the PDF
```

**Step 5, spec.** The builder reads this shape:

```json
{
  "ssic": "1500", "originator_code": "<from the rules file>", "date": "2026-12-16",
  "from": "<from the rules file>", "to": "<addressee by billet>", "via": [],
  "subj": "PHRASE IN CAPITALS",
  "refs": ["one document per entry"], "encls": ["exact title"],
  "paragraphs": [{"text": "..."}, {"text": "...", "subs": [{"text": "..."}]}],
  "poc": "My point of contact is ...",
  "signature": "<F. M. LAST from the rules file>",
  "letterhead": [], "label": false
}
```

Leave `via` out when there is no routing, never empty. `label` is true when the rules file says `Label assisted work: yes`, and Gate 2a then runs with `--label`. For an endorsement add `"endorsement": {"ordinal": "FIRST", "on": "<originator by billet> ltr <SSIC> <code> of <d Mon yy>"}` and the fields in `references/endorsement.md`. For a memorandum for the record set `"kind": "mfr"` and leave out From and To.

Write the body to `references/standard.md` section 3: standing in the first sentence; one claim per paragraph; for a request, ask, then the facts, then the remedies, then the point of contact; alternatives joined by a parallel "or" from full relief to a fallback; no hedging; every claim names where it is and its consequence. An endorsement's first sentence is the action ("Forwarded, recommending approval.") and the reason follows with the date and count the addressee can check. One idea per sentence. No em or en dash. Rewrite the sentence, do not swap in a colon.

**Steps 7 to 10, build and mechanical gates.** `qc_letter.py` must exit 0. Read its warnings. A working label warning is expected and stays. `render_pdf.py` uses LibreOffice or Microsoft Word. With neither, tell the user to save the docx as PDF and run `measure_pdf.py` on it, and say Gate 2b did not run. On a failure, fix the spec and rebuild. Never hand edit spacing. The builder prints no copy to block and letters an added Ref block from (a). For an endorsement that needs either, type the block or correct the letters on the page before signature, and say so in the note to the signer.

**Step 11, blind reviewers.** A letter that reports findings or argues from documents gets the `significance-reviewer`, then the `evidence-reviewer`, each with the draft and the source files only. Every letter that gets signed gets the `red-team`. Fix what is real, rebuild, and rerun Gates 2a and 2b.

**Step 12, save and deliver.** The reply names both paths, the Gate 2a and 2b results, the open items, and what was assumed. When a label is in the letter, the reply ends with the `substitute.py` command for each label, then `render_pdf.py` and `measure_pdf.py` on the named copy before it is printed.

## Rules

- Every date, number, and quotation comes from the user's notes or sources.
- Never invent an identity value. Never ship a placeholder. Never guess a value to remove one.
- Any change to the reference list triggers a renumber sweep of every citation.
- An enclosure is the whole document as issued, never an extract.
- Never compress margins, line spacing, heading spacing, or the signature space to fit a page. Cut words.
- A paragraph that judges a person is the writer's own, edited and checked, never drafted by the tool.
- No name, identifier, or medical, family, financial, or investigation detail in a letter that may go in a record.
- Never say a gate ran when it did not.

## Scripts

- `scripts/build_letter.py spec.json out.docx`: the letter, endorsement, or memorandum for the record on the 13.8 point grid. Reports placeholders left.
- `scripts/qc_letter.py out.docx [--encl-title "..."]... [--kind letter|mfr|endorsement] [--label]`: Gate 2a. Exit 0 is clean.
- `scripts/endorsement_check.py spec.json [--basic-subj ...] [--basic-refs ...] [--basic-encls ...] [--originator ...] [--prior-endorsers ...]`: the identification line, the unchanged Subj, the first sentence action, continued lettering, and the copy to block test.
- `scripts/render_pdf.py out.docx`: the PDF beside the docx, through LibreOffice or Microsoft Word.
- `scripts/measure_pdf.py out.pdf`: Gate 2b. Every gap measured against the standard.

Dependencies: python-docx and pypdf. LibreOffice or Microsoft Word to render.

## Sources

- SECNAV M-5216.5, Department of the Navy Correspondence Manual (June 2015, with Change 1), chapters 2, 7, and 9.
- MCO 1900.16 Figures 6-5 and L-10, and NAVMC 4000.5D enclosure (12), for endorsements as published orders reproduce them.
