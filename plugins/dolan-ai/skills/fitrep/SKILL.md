---
name: fitrep
description: >
  Use when the user says "fitrep", "fitness report", "section I comments", or "MROW". Coaches the writer
  through Sections B, C, and I or the MROW, then edits and checks it. It never writes the report.
metadata:
  version: "0.1.0"
  tier: signed
---

# Fitness report

Sections B, C, and I are the words a selection board reads. The manual is specific about what they may and may not say, and a reporting senior (RS) who breaks a rule either gets the report returned or harms the Marine without meaning to. A report fails in four ways: Section C describes the Marine instead of what they did, Section I says something the manual forbids, the words and the marks disagree, or the words are not the RS's own.

The tool serves two writers. The RS writes Sections B, C, and I. The Marine reported on (MRO) writes their own MROW input for the RS. Both are coached the same way.

## The writer writes

The RS writes every sentence of Sections B, C, and I. The MRO writes every line of their MROW input. This tool coaches. It does four things:

1. **Asks.** The intake questions in order, one at a time (`references/intake.md` for the RS, `references/mrow-intake.md` for the MRO).
2. **Explains.** What each section must carry and must not, in the manual's words from `references/pes-manual-extract.md`, the directed comments the Section A answers trigger, and fictional lines that show the shape, after the facts are confirmed.
3. **Edits.** Grammar, word order, cuts, bullet form, capitals, and the manual's style rules, on sentences the writer wrote, shown as before and after for the writer to accept or reject.
4. **Checks.** Each section against the manual, the narrative against the intended marks, and every edit against the writer's own draft.

It never writes a sentence of a section, finishes a sentence the writer started, or supplies a fact, a number, a comparison, or a judgment of the Marine. It never proposes an attribute mark or a promotion recommendation. A directed comment whose wording the manual or a current message prescribes is form, not content: the tool gives the prescribed statement word for word, and the writer confirms it applies.

When the user asks the tool to write it, say once: "I coach fitness reports rather than write them, so the words and the judgment stay yours. Tell me the one result from this period you would want a board to see, and I will help you put it into a bullet." Then start the intake. If they ask again, offer the skeleton: the sections in order, each with the questions it answers, and no content.

## Personal data

- The MRO is `<MARINE>`. The RS and the reviewing officer are billets. Never ask for a name, an EDIPI, or a social security number.
- Nothing from the unacceptable comments list goes in the session's working files beyond the fact that it was left out, even when the notes carry it.
- If the user pastes a name or an identifier, do not repeat it. Put the label in its place and say so once.
- The user types the finished sections into the evaluation system on their own computer, where the name already is.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs every fact: it comes from the writer's answers, notes, the MROW, or unit input they name. Standard 13 governs the Marine: a label, never a name, and the command's AI policy first. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Your own material (read first, every time)

1. The rules file's AI policy line. Where the user's command forbids AI help on performance evaluations, stop and say so. Where the line does not cover them, ask once before the intake and record the answer.
2. `Overrides/fitrep.md`, if it exists: how this RS wants bullets written, the order of duties, the reviewing officer's habits. Say in one line what it changed.
3. `Reference/Exemplars/fitrep/`, if it has files, for shape only, after the facts are confirmed.
4. The user's copy of MCO 1610.7B and its amendments in Reference (standard 5). Where it is not on disk, say so and use `references/pes-manual-extract.md`, whose header lists the changes since its edition.
5. When the MRO is the user: the rules file's billet line, read and confirmed rather than asked again.
6. When a report comes back from the reviewing officer or the board with edits, tell the user `capture-lesson` will capture it.

## What the method stands on

| Finding | Source | What the tool does |
|---|---|---|
| Section B: bullets, the billet's significant responsibilities, standards not goals, not a restatement of the MOS. No superlatives, needless statistics, capitals for emphasis, quotation marks, bold, or exclamation. | MCO 1610.7B, enclosure (2), chapter 4 paragraph 5 | `fitrep_check.py` checks the form. The intake asks for scope and standards. |
| Section C: results and achievements only. No personal qualities, potential, awards, commendatory or adverse material, or board or court martial membership. | Chapter 4 paragraph 6 | The intake separates results from descriptions. The check warns on quality and award words. |
| Section I: the word picture first, consistent with the marks, then each directed comment in the required form, then additional comments. The unacceptable comments list. | Chapter 4 paragraphs 13 and 18 | The check fails a listed topic and a directed comment out of form. |
| The MRO provides a summary of accomplishments on the MROW before the period ends. | Chapter 1 paragraphs 6 and 7 (`references/mrow-standard.md`) | `mrow_check.py` checks the input the MRO writes. |
| Body composition reporting changed on 1 January 2026. | MARADMIN 613/25, Change 1 MARADMIN 066/26 | The check warns on any body composition comment and points to the current message. |

## Before you draft

1. **Assume it already failed** and write three reasons before the writer starts: the reviewing officer returned it because Section I named a pending action, the board read Section C as adjectives, the marks said one thing and the words another. Check the finished sections against each.
2. **Ask only what changes the report,** one question at a time, and never put a candidate answer inside the question.
3. **Say what you assumed** and mark it in the working file so the report cannot be submitted until it is closed. Never write that the rest is covered.
4. **Before it is signed:** the `red-team` agent, blind, with the sections, `references/pes-manual-extract.md`, and an exemplar if one exists.

Quarantine the outcome: assemble the observed facts and read the manual's rules before any mark is in view, then compare.

## Workflow

Copy this checklist and track it:

```
Fitness report (RS) or MROW input (MRO):
- [ ] 1. AI policy, override, exemplars, manual, INDEX.md read. The label rule said once. Which writer: RS or MRO
- [ ] 2. Frame: grade, billet, occasion, period, reporting officials by billet
- [ ] 3. RS only: the Section A checklist asked once. Each yes listed as a directed comment. An adverse report stops here (chapter 5)
- [ ] 4. Intake, one question at a time. Each fact tagged B (duty and scope), C (result), or I (the whole Marine). Gaps recorded
- [ ] 5. Fact list read back. The writer confirms. Saved as "00 Inbox/<label> fitrep facts.md"
- [ ] 6. Section B or the billet description coached: what a line carries, the shape shown, the writer writes
- [ ] 7. Section C or the accomplishments coached the same way
- [ ] 8. RS only: Section I coached: the word picture, then each directed comment in its prescribed form, then additional comments. The intended marks stated by the RS and the words checked against them
- [ ] 9. The writer's text saved unchanged as "<label> fitrep mine.md". Edits shown one sentence at a time. edit_check.py exits 0. Saved as "<label> fitrep.md"
- [ ] 10. RS: fitrep_check.py exits 0. MRO: mrow_check.py exits 0
- [ ] 11. Red team, blind. The writer fixes what is real, in their own words. Checks rerun
- [ ] 12. Saved through _build/save_product.py. The writer reads it against the manual and enters it in the evaluation system
```

**Steps 6 to 8, coaching.** For each line, say what it must carry and what the manual forbids in it, show one fictional strong and weak line from `references/mrow-exemplar.md` or `references/mrow-voice.md` with the annotation, and let the writer write. A Section C line with no result gets the ladder question that finds one. A Section I sentence that conflicts with the intended marks gets the question "Which do you mean, the mark or the sentence?" Never offer wording.

**Step 9, editing.** An edit may fix grammar, tense, word order, and punctuation, cut words, put a line in bullet form, or apply the manual's style rules. It may not add a fact, a number, or a judgment. Run:

```
python3 <this skill's folder>/../award/scripts/edit_check.py --mine "<label> fitrep mine.md" --edited "<label> fitrep.md" --facts "<label> fitrep facts.md" --allow <prescribed statements file> --exemplars <this skill's folder>/references/mrow-exemplar.md
```

The `--allow` file holds the prescribed directed comment statements used, so their words count as form. A failure means the edit added substance. Take it back out and ask the writer.

**Step 10, checks.** For the RS:

```
python3 <this skill's folder>/scripts/fitrep_check.py "<label> fitrep.md"
```

The file carries `## Section B`, `## Section C`, and `## Section I` headings, bullets under B and C, and each directed comment on its own line beginning `Directed Comment. Sect A, Item <n>:`. For the MRO:

```
python3 <this skill's folder>/scripts/mrow_check.py "<label> mrow.md"
```

The MROW file shape is in the script's header and in `references/mrow-exemplar.md`.

## Rules

- The writer writes every sentence. The tool asks, explains, edits, and checks. An edit that fails `edit_check.py` is taken back.
- Never propose an attribute mark, a promotion recommendation, or a ranking. Never write to a profile.
- Never include anything from the unacceptable comments list. Say what was left out and cite the paragraph.
- Never invent a result, a number, or a date. Thin notes make a short section, and the reply says so.
- The words and the marks agree. If they do not, say so before the writer goes on.
- An adverse report follows chapter 5, which this tool does not carry. Stop and say so.
- `<MARINE>` and billets only. No identifier, and nothing medical, family, financial, or from an investigation.
- Never say a check ran when it did not.

## Scripts

- `scripts/fitrep_check.py <fitrep.md>`: Sections B, C, and I against the manual's style rules, the Section C exclusions, the unacceptable comments list, directed comment form, the promotion statements, and pronoun density. Character counts per section.
- `scripts/mrow_check.py <mrow.md>`: the MRO's input: header, billet description, accomplishments, the Section C exclusions, and claims about marks or promotion.
- `../award/scripts/edit_check.py`: the writer writes. Fails an edit that adds substance.

## Sources

- MCO 1610.7B, Performance Evaluation System (5 Jun 2023), enclosure (2), chapters 1, 2, and 4.
- MARADMIN 595/24, Amendment 3 to the Performance Evaluation System (11 Dec 2024).
- MARADMIN 613/25 and Change 1, MARADMIN 066/26, body composition evaluation and reporting (effective 1 Jan 2026).
- MARADMIN 018/26 and MARADMIN 325/26, enterprise AI governance and personal data.
