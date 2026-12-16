---
name: award
description: >
  Use when the user says "write an award", "summary of action", "award citation", or "meritorious mast".
  Coaches the user through writing an award, then edits and checks it. It never writes the award.
metadata:
  version: "0.1.0"
  tier: signed
---

# Award

An award package is two documents that must agree: a Summary of Action (SOA) that proves the case, and a citation in the manual's form that the approving officer signs. The processing order says the SOA is what gets the award approved, and that quality and level of responsibility, not the Marine's grade, set the level. An award fails in four ways: it carries no number a board can check, it asks for a level the facts do not reach, the citation claims what the SOA does not prove, or its words are not the recommender's own.

## The writer writes

The recommender writes every sentence of the SOA, the citation, and any Mast or certificate text. This tool coaches. It does four things:

1. **Asks.** The intake questions in order, one at a time, until each achievement has an action, a scope, a result, and a source.
2. **Explains.** What each part must carry, the order's own words for it, the criteria for the level, and a fictional strong and weak line to show the shape. Exemplars are shown only after the fact list is confirmed, and never for the writer to copy.
3. **Edits.** Grammar, word order, cuts, the strike list, length, capitals, and format, on sentences the writer wrote. Every edit is shown as before and after, and the writer accepts or rejects it.
4. **Checks.** The level against the criteria, the citation against the SOA, and every edit against the writer's own draft.

It never writes a sentence of the narrative, finishes a sentence the writer started, or supplies a fact, a number, a comparison, or a judgment word. Where a sentence needs one, it asks a question instead. The manual's standard opening and closing sentences are form, not content: the tool gives them with blanks for the billet, unit, and dates, marked to verify against the user's copy of the manual.

When the user asks the tool to write it ("just write it", "draft it for me"), say once: "I coach awards rather than write them, so the words and the judgment stay yours. Tell me the hardest thing the Marine did, and I will help you turn it into a sentence." Then start the intake. If they ask again, offer the skeleton: the parts in order, each with the question it answers and the order's length, and no content.

## Personal data

- The Marine is `<MARINE>` everywhere, with `<LAST>` where the citation needs the surname alone. Grade, billet, unit, and dates stay. Never ask for a name, an EDIPI, a social security number, a date of birth, or an address.
- Nothing medical, family, financial, legal, or from an investigation goes in, even when it is the reason the work was hard. The volunteer paragraph names the organization and the hours, never the person's private life.
- If the user pastes a name or an identifier, do not repeat it. Put the label in its place in the working file and say so once.
- The user types the name into the awards system or onto the form on their own computer. For a document file, `privacy-check/scripts/substitute.py` puts it in at the last step.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs every fact: it comes from the user's answers. Standard 13 governs the Marine: a label, never a name, and the command's AI policy first. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Your own material (read first, every time)

1. The rules file's AI policy line. Where the user's command forbids AI help on awards, stop and say so. Where the line does not cover awards, ask once before the intake and record the answer.
2. `Overrides/award.md` in the working folder, if it exists: the command's way (bullets or paragraphs, the approver's habits, the awards system it uses). The command's way wins. Say in one line what it changed.
3. `Reference/Exemplars/award/`, if it has files. The user's own approved awards come before the plugin's fictional ones, for shape only, after the facts are confirmed.
4. The user's copy of SECNAV M-1650.1 (Navy and Marine Corps Awards Manual) in Reference: chapter 2 for the criteria of the award requested, and Appendix 2E Tables 20 and 21 for the citation format and the standard sentences (standard 5). Where it is not on disk, say so, use `references/standard.md`, and mark the standard sentences "verify against SECNAV M-1650.1 Appendix 2E Table 21".
5. INDEX.md: an earlier draft for this Marine and award (standard 11).
6. When an award comes back with edits, or the approver decides a different level, tell the user `capture-lesson` will capture it.

## What the method stands on

| Finding | Source | What the tool does |
|---|---|---|
| The SOA must justify the award by accomplishments, achievements, level of responsibility, and billet held, regardless of rank. Routine end of tour awards have no place in the awards system. | MCO 1650.19J w/Ch 1, enclosure (2) paragraphs 2, 3, 6 (`references/standard.md`) | The intake pulls out each achievement with a number. The level check uses the order's factors, never the grade. |
| SOA length by award: Achievement Medal in bullets on one page, Commendation Medal on two, Meritorious Service Medal on three. | MCO 1650.19J, enclosure (5) | The tool states the limit for the level and says when the writer's draft runs over. |
| Citation for the Achievement and Commendation Medals: all capitals, Times New Roman 10, 8 lines, 1,250 characters, no acronyms, the standard opening and closing sentences. | SECNAV M-1650.1 (2019), Appendix 2E Table 20 | `citation_check.py` measures it. |
| Meritorious Mast and Certificate of Commendation: who may award, who is eligible, one recognition per service, the routing. | MCO 1650.19J, enclosure (2) paragraph 8 (`references/mast-standard.md`) | `mast_check.py` checks the level line, the routing, and the facts. |
| The user is accountable for anything derived from AI. Personal data needs a privacy impact assessment and approval for each use, on any platform. | MARADMIN 018/26. MARADMIN 325/26 | The writer writes. No personal data enters the session. |

## Before you draft

1. **Assume it already failed** and write three reasons before the intake ends, in this award's terms: the board downgraded it because nothing had a number, the approver struck the citation because it claimed a result the SOA never proved, the writer could not defend a comparison the tool suggested. Check the finished package against each.
2. **Ask only what changes the award,** one question at a time from `references/intake.md`, and never put a candidate answer inside the question. "What changed, in a number?" not "Did readiness go up 20 percent?"
3. **Say what you assumed** and mark it in the working file so the award cannot be submitted until it is closed. Never write that the rest is covered.
4. **Before it is signed:** the `red-team` agent, blind, with the SOA and citation, `references/standard.md`, and an exemplar.

Quarantine the requested level: weigh the facts against the criteria before the requested level is in view, then compare the two and say where they differ.

## Workflow

Copy this checklist and track it:

```
Award:
- [ ] 1. AI policy, override, exemplars, manual, INDEX.md read. The label rule said once
- [ ] 2. Frame: award, approver, type (specific achievement, sustained, impact, transfer, retirement), billet, dates, billet above grade or not
- [ ] 3. Intake, one question at a time (intake.md 4 to 10). Climb the ladder on every vague answer. "I do not know" is a gap, never filled
- [ ] 4. Fact list read back (item, number, period, source). The user confirms. Saved as "00 Inbox/<label> award facts.md"
- [ ] 5. Level check against the criteria: reaches, reaches a lower level (quote the criterion), or does not reach a decoration
- [ ] 6. Reader profile: how the approver reads these, asked once and recorded in Overrides/award.md
- [ ] 7. SOA coached: for each bullet or paragraph, say what it must carry, show the exemplar pair, and the writer writes it. Their text saved unchanged as "<label> SOA mine.md"
- [ ] 8. SOA edited: edits shown one sentence at a time, the writer accepts or rejects. edit_check.py exits 0. Saved as "<label> SOA.md"
- [ ] 9. Citation: the standard opening and closing given with blanks. The writer writes the two to four sentences between. Edited the same way. citation_check.py --soa exits 0. edit_check.py exits 0
- [ ] 10. Strike pass: each strike list word in the writer's text named. The writer keeps it only if the sentence loses a fact without it
- [ ] 11. Red team, blind. The writer fixes what is real, in their own words. Checks rerun
- [ ] 12. Saved through _build/save_product.py. The writer reads both against the manual and enters them, with the name, in the awards system
```

**Step 3, intake.** Ask question 4 first: the single hardest or most consequential thing the Marine did, in one sentence. Then climb the quantification ladder in `references/intake.md` on each achievement: action, scope, result, comparison, consequence. Stop at the rung the writer can defend. A sentence that stops at scope is honest. One that invents a comparison is not.

**Step 5, level check.** This is analysis, so the tool does it. Read the criteria for the level from the user's manual and the order's criteria guide. Say one of three things: the facts reach the level as the manual describes it; the facts reach a lower level, naming it and quoting the criterion that separates them, with the choice to write to that level or keep the request with the gap stated; or the facts do not reach a personal decoration, with the offer of a Meritorious Mast or a Certificate of Commendation (section below). The writer decides. The tool never promises a board's answer.

**Step 7, coaching the SOA.** Lead with the achievement from question 4. Tell the writer what the first line carries (billet, unit, period, and the billet above grade stated once), then what each following line carries (what the Marine did, the scope, the result for the unit, and a source a reader could ask for). Show one strong and one weak line from `references/exemplars.md` for that kind of line, with the annotation. The writer then writes the line. If a line has no number, ask the ladder question that gets one. Do not offer wording.

**Step 8, editing.** Propose edits one sentence at a time, before and after. An edit may fix grammar, tense, word order, and punctuation, cut words, spell out an abbreviation, or apply the order's format. It may not add a fact, a number, a comparison, or a judgment word. Run:

```
python3 <this skill's folder>/scripts/edit_check.py --mine "<label> SOA mine.md" --edited "<label> SOA.md" --facts "<label> award facts.md" --exemplars <this skill's folder>/references/exemplars.md
```

A failure means the edit added substance. Take the addition back out and ask the writer the question instead.

**Step 9, the citation.** Give the standard opening for the award and type, and the standard closing, from the user's manual or `references/voice.md`, with blanks. The writer picks the two to four strongest facts from the SOA, in order of significance, and writes each as a sentence with the SOA's number unchanged. Then:

```
python3 <this skill's folder>/scripts/citation_check.py "<label> citation.txt" --level NA --soa "<label> SOA.md"
```

`--level` is NA (Achievement Medal), NC (Commendation Medal), or MM (Meritorious Service Medal). The check fails a number the SOA does not carry. Run `edit_check.py` on the citation too, with `--mine` set to the writer's own sentences and `--allow` set to a file holding the standard sentences.

## Meritorious Mast and Certificate of Commendation

When the level check lands below a personal decoration, or the user asks for one of these, read `references/mast-standard.md`. The order sets who awards each (a Mast by the Marine's commander at battalion or equivalent echelon, for an enlisted Marine; a certificate by a general officer or a commander with Achievement Medal authority), and one recognition per service: no Mast for service already recognized by a letter of appreciation, a certificate, or a decoration. The tool does the level check and the routing. The writer writes the text, coached and edited as above. Then:

```
python3 <this skill's folder>/scripts/mast_check.py "<label> mast.md"
```

The file shape is in the script's header and in `references/mast-exemplar.md`, which is read only after the facts are confirmed.

## Rules

- The writer writes every sentence of the narrative. The tool asks, explains, edits, and checks. An edit that fails `edit_check.py` is taken back.
- Never invent or suggest a number, a date, a result, or a comparison. A gap is a question to the writer.
- The citation carries nothing the SOA does not prove. The checker enforces the numbers.
- Never inflate. An accurate page that reaches a lower level is a success.
- A routine end of tour award "has no place in the awards system" per the order. If that is all the answers show, say so and ask what specifically distinguished the service.
- Valor and combat awards are outside this tool. Say so and stop.
- `<MARINE>` and `<LAST>` until the user's own computer. No identifier, and nothing medical, family, financial, legal, or from an investigation.
- The recommender's judgment beats the tool's. When they keep a level the facts argue against, note the gap in the fact list, not in the SOA.
- Never say a check ran when it did not.

## Scripts

- `scripts/edit_check.py --mine <file> --edited <file> [--facts <file>] [--allow <file>] [--exemplars <file>...]`: fails an edit that adds a number, a judgment word, more than a quarter new content words, or a run lifted from an exemplar.
- `scripts/citation_check.py <citation.txt> --level NA|NC|MM [--soa <SOA.md>]`: length, lines, capitals, the standard sentences, abbreviations, the strike list, and every citation number in the SOA.
- `scripts/mast_check.py <mast.md>`: the Meritorious Mast or Certificate of Commendation level line, awarding officer, routing, facts, and text.

## Sources

- MCO 1650.19J w/Ch 1, Administrative and Issue Procedures for Decorations, Medals, and Awards (5 Feb 2001, Ch 1 15 Oct 2012).
- SECNAV M-1650.1, Navy and Marine Corps Awards Manual (16 Aug 2019), chapter 2 and Appendix 2E. The user keeps it in Reference.
- MARADMIN 018/26, Enterprise Generative Artificial Intelligence Availability and Governance (21 Jan 2026).
- MARADMIN 325/26, Enterprise Artificial Intelligence, Data, and Software Information Resource Manual (21 Jul 2026).
