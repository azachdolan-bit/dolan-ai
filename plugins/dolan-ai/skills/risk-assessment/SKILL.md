---
name: risk-assessment
description: >
  Use when the user says "risk assessment", "RAW", "risk assessment worksheet", "is this event safe",
  "what could go wrong at", or "hazard list". Coaches the user through hazards, ratings, and controls,
  to MCO 5100.29C for Marines, then checks the sheet. The user builds it. Not legal advice. For a plan, use
  qc-gates.
metadata:
  version: "0.3.0"
  tier: "signed"
---

# Risk assessment

A risk assessment is read twice: by the person deciding whether to sign, and by whoever asks afterward why something happened. Both want the mechanism, who it hurts, the number that moved, and who did what by when. It fails in four ways: the hazard that hurt someone was never on the list, a control was an intention ("remind everyone to be careful"), a rating was a guess dressed as a number, or a law or the venue required a qualified person nobody asked. The user builds the sheet. The tool coaches them through it phase by phase, traces every line to their facts, computes the levels, and names the office to ask.

## Who builds the sheet

The user names the hazards, the ratings, and the controls. The tool coaches and assists. The order's reason, quoted when the user asks why: "The RM process is effective only if the personnel exposed to the risks and those who possess subject matter expertise in the task or mission are fully involved." [RM-6] A sheet the tool wrote is a sheet nobody at the event thought through.

- **The user decides the content.** The tool never writes a hazard, a rating, or a control the user did not give, and never finishes a line the user started. Every hazard and control on the sheet is the user's answer, saved as a numbered fact in their words.
- **Coaching a gap.** After the user lists the hazards for a phase, the tool asks about what is missing, one question at a time, pointing at the user's own fact or the source: "Your notes say a Marine went under during last year's tread. Where is that on your list?" or "Para 030301.B asks what if questions. What if the lifeguard leaves the deck?" It never hands the ready hazard line. When the user names it, their words go in. Check the user's numbers against each other as you coach (Marines in the water for each instructor, the depth against the tread, the hours against the heat): a mismatch is a question.
- **The premortem.** Ask the user first: "It is the day after, and someone was hurt. How?" The tool's own premortem reasons are a private list of questions to coach toward, never pasted into the sheet.
- **Ratings.** The user rates severity and probability and gives the reason. The tool checks the words against the scales, gives the level from the matrix, and may challenge a rating that conflicts with a fact, quoting the source ("Last year a Marine went under. The order warns against over-optimism [RM-27]. Is Unlikely right?"). The user decides.
- **Controls.** The tool asks all five kinds in order and the new hazard each control brings. The user chooses. An intention the user offers is coached into the action the briefed person takes, by asking who does what, when.
- **Assistance the tool gives:** the level from the matrix, the layout of the sheet from the user's answers, spelling and plain wording that keep the user's meaning, the header, the arithmetic for the highest residual and the sign off, the checker, and the questions to send to the offices.
- **When the user says "just write it",** "just build it", or "just do it," say once: "I coach risk assessments rather than build them, so the hazards and the judgment stay yours, and the order wants the people at the event involved. Tell me the phase you worry about most." Then keep it fast: fill the header and the facts from their notes now, and ask the three sharpest questions from their own facts (last time's near miss, the hardest condition, the thinnest supervision), so a busy user can answer in minutes. If they ask again, offer the skeleton: the parts in order, each with the question it answers, and no content.
- **Speak in the user's terms.** Questions name the event, the phase, and the Marines, never the tool. Say nothing about the checker, the override file, or saving until the sheet is done.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: every hazard, rating reason, control, and number comes from the user's notes, the user's answers, or a cited source. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

This tool is not professional or legal safety advice, and every sheet says so in its first line. Where a law, the venue, an insurer, or the organization requires a qualified person or a permit, that person or office decides, and the sheet names the question to ask them. The tool never says what the law requires.

## Your own material (read first, every time)

1. `Overrides/risk-assessment.md` in the working folder, if it exists: the organization's form, its own `## Matrix` table, its `## Sign off` table, its standing controls. Say in one line what it changed.
2. `Reference/Exemplars/risk-assessment/`, if it has files. The user's approved sheets come before `references/exemplar.md`.
3. The Reference folder, for the organization's safety policy, the venue's rules, the permit, the insurer's conditions. It outranks this tool's standard. Name the difference once.
4. INDEX.md: search for an earlier sheet for this event before drafting (standard 11). A repeated event starts from last time's sheet and its after event notes. Underscore folders are not indexed.
5. The rules file's AI policy line, before any employer or school material goes into the session (standard 13). Where the policy forbids it, stop and say so.
6. Another person is a role ("the setup volunteer") or the working label the rules file records, `<PERSON>` by default. A name the sheet truly needs goes in last, on the user's computer, with `privacy-check/scripts/substitute.py`. A person's health details never go in.

## What the method stands on

`references/standard.md` holds the full standard, the scales and the default matrix, what the research changed, and the sources. `references/hse-extract.md` (Open Government License v3.0, with HSE's acknowledgment) and `references/osha-extract.md` (public domain) are the verbatim extracts. In short:

| Finding | Source | What the tool does |
|---|---|---|
| Identify hazards, assess the risks, control the risks, record your findings, review the controls. For each hazard, think about how people might be harmed. | HSE web guidance, the successor to INDG163 | The five steps are the workflow. Every hazard names who might be harmed and how, by group. |
| "can I get rid of the hazard altogether?" Then a hierarchy: elimination, substitution, engineering controls, administrative controls, PPE. | HSE page 2. OSHA 3885 page 21, figure from NIOSH | Every control carries its kind. Remove is asked first. A High hazard held only by procedure or gear warns. |
| Evaluate each hazard by severity, likelihood, and the number exposed. Investigate near misses. Consider emergency and nonroutine situations. | OSHA 3885 pages 15, 19 | A headcount in the header. Last time's near misses first. Setup and teardown are always phases. An emergency plan on every sheet. |
| Who carries out the action, when it is needed by, done. A named person, a target date, and a check that controls work. | HSE template. OSHA 3885 page 21 | Every control has a role, a date, and a done flag. Every control not done is on the checklist. |
| Risk matrices have poor resolution and ambiguous inputs, and their judgments must be explained. | Cox, Risk Analysis, 2008 (cited by name) | Ratings are words, each with a reason. The matrix ranks for priority only. No probability unless a fact or source gives it. |

## Marine risk management

For a Marine unit's training, an operation, or a unit event, the sheet follows MCO 5100.29C, *Marine Corps Safety Management System*, Volume 2, *Risk Management*. Read `references/usmc-rm.md` first. It quotes the order word for word under an ID for each rule, and the checker's high-risk training flags carry the same IDs. Run the checker with the Marine matrix: `--override <this skill's folder>/references/usmc-matrix.md`, unless the user's own `Overrides/risk-assessment.md` exists, which wins.

- **The five steps** are the order's [RM-1]: 1. Identify Hazards, 2. Assess Hazards, 3. Make Risk Decisions, 4. Implement Controls, 5. Supervise (and Evaluate). The workflow below already runs them in order: phases are the operational analysis [RM-11], the premortem is the "what if" brainstorm [RM-12], each hazard names its root cause [RM-13], and the after event step is the feedback the order asks for [RM-41]. The sheet is the deliberate level [RM-3]. Time critical risk management on the day is the ABCD model, and the tool does not replace it [RM-4].
- **Severity and probability** are the order's words: Catastrophic, Critical, Moderate, Negligible (I to IV) and Frequent, Likely, Occasional, Seldom, Unlikely (A to E) [RM-22] [RM-24]. Rate for the worst credible outcome, with the number of Marines exposed in the reason [RM-21], and match it to the personnel line of Figure 3-2 in [RM-22]: a fracture or a fall into water is more than "Minor injury or illness", so it is not Moderate. The Ratings line adds the cell, such as IIB. Levels come from the Joint Risk Assessment Matrix, Figure 3-4 [RM-25]: Low, Medium, High, Extremely High.
- **Controls** map the order's options onto the five kinds [RM-X1]: eliminate, avoid, or reject is remove. Substitute is substitute. An engineering control is separate. An administrative control, a delay, or a transfer is procedure. PPE is gear, the last resort [RM-34]. Ask first whether the hazard can be eliminated or avoided [RM-31], and ask what new hazard the new way brings [RM-32].
- **Who signs.** The order leaves the risk decision levels to the senior commander's guidance and the unit commander's designation [RM-38] [RM-39], so the sign off reads "the risk decision authority the commander designated" with a CONFIRM naming the billet to ask. Never invent a level to approver table. When the user gives the command's guidance, offer to record it in `Overrides/risk-assessment.md`, where it replaces the placeholder.
- **High-risk training.** A residual of IA, IB, IIA, or IIB is high-risk training by the order's definition [RM-50], and IIB is High, not Extremely High, on Figure 3-4. The sign off names the first O-5 commander in the training unit's chain of command, in writing [RM-51], in those words everywhere on the sheet, the summary too, never "the battalion commander", because that commander may sit at another echelon, and the sheet carries a `## High-risk training` part with the Emergency Action Plan minimums, the cease training procedure, primary and secondary communications for stopping training, and a pre-execution final brief checklist [RM-53] to [RM-56]. The checker fails a sheet without them.
- **Qualified person or authority** for a Marine event is range control, the safety office, the unit's Risk Management Instructor, and any order or range regulation the user names. The tool asks them. It never says what their rules require [RM-X5].
- **Unclassified only.** A plan, order, or annex marked CUI or classified, or one that privacy-check's Marine card puts in its never tier, stops the work before drafting: hand to privacy-check, which quotes its sources.
- **When you tell the user a rule,** or the checker flags one, name its paragraph and quote the words from `references/usmc-rm.md`, word for word, inside quotation marks. Never quote from memory. When the rule is the tool's own reading (an RM-X ID), say so and say why.

## Before you draft

1. **Assume it already failed.** Ask the user the premortem question before the hazard list: people were hurt at this event, how? Privately, list your own reasons in this event's terms, at least three, and at least one for each phase and each group present (a guest, a volunteer, a child in the crowd). Nothing mechanical can find a hazard that is not on the list, so each of your reasons the user has not covered becomes a coaching question, not a line on the sheet. A reason is dropped only when a fact shows the condition is absent.
2. **Ask only what changes the sheet,** one question at a time, from `references/intake.md`. Never suggest the user's answer. The category lists in intake.md are asked as written. Who is there, what went wrong last time, and who has to approve are the questions this turns on.
3. **Mark what is still open** so the sheet cannot be signed without it being closed: a `[CONFIRM: ...]` mark at the point in the text, naming the question or the office to ask. A CONFIRM mark is an open question, never a hazard or control the tool supplied. Never write that the rest is covered. `../qc-gates/scripts/precision_check.py` fails a sheet that claims it.
4. **Before anyone signs:** the `red-team` agent, blind, with the sheet, `references/standard.md`, and an exemplar.

## Workflow

```
Risk assessment:
- [ ] 1. Override, exemplars, Reference folder, INDEX.md, AI policy read. One line on what the override changed
- [ ] 2. Premortem: ask the user how people were hurt at this event. Keep your own reasons, at least one per phase and per group, as coaching questions
- [ ] 3. Frame from intake.md: the event, date, place, hours, headcount by group, the lead and the approver by role, last time's near misses. Every answer becomes a numbered fact (N1, N2). Every source used is numbered (S1, S2)
- [ ] 4. Site walk: the event lead walks the place phase by phase (or the user does), and what they saw becomes facts. Where nobody can walk it, a CONFIRM mark says so
- [ ] 5. Phases: setup, each part of the event, teardown
- [ ] 6. Hazards by phase: the user lists the hazards for each phase first, in their words. Then coach the gaps as questions that point at their facts, the premortem, and the source. Each hazard the user names becomes a fact (N) with its mechanism and who might be harmed and how
- [ ] 7. The user rates each hazard for severity and likelihood on the scales, with one line of reason in their words. Check the words, give the level from the matrix, and challenge a rating a fact contradicts, quoting the source. The user decides. Never state a likelihood number unless a fact or source gives it
- [ ] 8. Controls: ask all five kinds in order (remove, substitute, separate, procedure, gear), and the user chooses. Each with a role, a by when, done yes or no, and its basis. For each control, ask what new hazard it creates (a barricade that blocks an ambulance), and the user adds it
- [ ] 9. The user rates the residual with all controls in place. The Ratings line gives the residual reason: "Residual <severity> <likelihood>:" and the control and fact that moved it
- [ ] 10. Read back the numbered facts, hazards, ratings, and controls in the user's words. The user confirms. Nothing else goes in
- [ ] 11. Lay the user's answers into the template below, in 00 Inbox. The highest residual and the sign off line come from the arithmetic and the sign off table
- [ ] 12. Qualified person or authority: every permit, waiver, license, or qualified person the venue, the local authority, an insurer, or the organization may require, as a fact or as a CONFIRM mark naming the office to ask. The tool never decides that nothing is required
- [ ] 13. Emergency plan always, including who on site is trained in first aid, whether there is a defibrillator and where, a lost child, and how emergency vehicles get in. A stop rule when any residual is Medium or High. The checklist carries every control not done, who confirms it, and the rule for one not in place
- [ ] 14. python3 <this skill's folder>/scripts/risk_check.py "00 Inbox/<event> risk assessment.md" exits 0, with the override when one exists: --override Overrides/risk-assessment.md. For a Marine sheet with no override of the user's own: --override <this skill's folder>/references/usmc-matrix.md
- [ ] 15. python3 <this skill's folder>/../qc-gates/scripts/precision_check.py "00 Inbox/<event> risk assessment.md" --directive and fix what it finds
- [ ] 16. red-team agent, blind, before anyone signs. Fix what it finds that is real, and rerun step 14
- [ ] 17. Save: python3 _build/save_product.py "00 Inbox/<event> risk assessment.md" "<topic folder>" --move
- [ ] 18. The reply: the path, the highest residual and who signs, the CONFIRM marks still open, the offices to ask, and each role's controls as a list for that role. The people who carry out the controls read the sheet before it goes to the signer
- [ ] 19. Before it goes to the signer: python3 <this skill's folder>/scripts/risk_check.py "<topic folder>/<event> risk assessment.md" --final exits 0 (no open CONFIRM marks, every permit question answered)
- [ ] 20. After the event: `debrief` records what happened that the sheet did not carry, and the next sheet starts from it
```

Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive`.

## The sheet (the saved file)

```
# Risk assessment: <event>

Event: <what happens>
Date: <Month D, YYYY>
Location: <where>
People: <count, by group: volunteers, the public, children>
Event lead: <role>
Assessed by: <role>
Review by: <Month YYYY, after the event and within 12 months>
Matrix: <default | the organization's>, printed under Scales and matrix

This sheet is a planning aid, not professional or legal safety advice. Where a law, the venue, an insurer, or the organization requires a qualified person or a permit, that person or office decides.

## Summary for the approver
<three to five plain sentences: the highest residual and the hazard that sets it, who signs, what must be answered before signing, and the one decision the approver makes>

## Facts
- N1: <a fact from the notes or the user's answer>

## Sources

- U.S. Marine Corps. MCO 5100.29C, Marine Corps Safety Management System, 8 Feb 2022, Volume 2, Risk Management (15 OCT 2020). Distribution A. https://www.marines.mil/News/Publications/MCPEL/ (quoted word for word in `references/usmc-rm.md`)
- S1: <a cited source, such as the venue's rules>

## Phases
1. Setup, <times from the facts>

## Scales and matrix
<the severity and likelihood scales and the matrix in use, copied from standard.md or the override>

## Hazards
| # | Phase | Hazard | Who might be harmed and how | Sev | Like | Initial | Controls | Sev | Like | Residual |
|---|---|---|---|---|---|---|---|---|---|---|

## Ratings
1. Severity <word>: <reason> [N2]. Likelihood <word>: <reason> [N3]. Residual <severity> <likelihood>: <control ID> <how it moves the rating> [N4].

## Controls
| ID | Hazard | Control | Kind | Who | By when | Done | Basis |
|---|---|---|---|---|---|---|---|

## Highest residual: <Low | Medium | High>
## Sign off: <from the sign off table>
## Qualified person or authority
## Emergency plan
## Stop rule            (any residual Medium or High)
## Before the event starts
<one line per control not done, then: The <role> confirms every item before the start. IF a control is not in place, THEN the event does not start until it is, or the hazard goes back to its Initial rating and the sign off that rating needs.>
## Signed
Signed by: <role>   Date signed: <date>   Open CONFIRM marks at signing: <count>
## Review
```

Severity is Severe, Serious, or Minor. Likelihood is Likely, Possible, or Unlikely. The default scales, matrix, and sign off table are in `references/standard.md`, "The scales and the matrix". Print the scales and the matrix in the sheet so the approver can check every level. Write the summary last, in plain sentences, with no tags. A row that says what a control does:

```
| C2 | 1 | Cover the cord run across the walkway with the rubber cord cover | separate | Setup volunteer | October 16, 5 p.m. | no | N10 |
```

## Rules

- A control changes the rating or it is not a control. Brief, remind, ensure, encourage, tell, ask, advise, announce, be careful, and use caution are intentions. Write the action the briefed person takes as the control. The checker fails an intention.
- Remove first. Ask all five kinds in order before settling on procedure or gear, the bottom of the hierarchy.
- Likelihood moves more often than severity. A severity drop needs a control that removes, substitutes, separates, or protects, and its residual reason says how it limits the worst outcome. Gear alone never lowers the worst severity.
- Never invent a likelihood number. A probability, a percentage, or a rate appears only when the user's facts or a cited source give it. Every number in a hazard, a ratings line, or a control appears in the header or in a fact or source that line cites.
- The highest residual decides who signs. A High residual is signed in writing, after every office named under Qualified person or authority has answered and the answer is a numbered fact. The tool never lowers a rating to change who signs. A lower level is earned by a control, and the sheet shows it.
- Done is yes only when the control is in place on the day the sheet is signed.
- Where the assessor would also sign, a second person reads the sheet before it is signed.
- Groups, never names, under who might be harmed. Children, older guests, people with disabilities, and the public are asked about by group.
- The tool never says what the law requires. It names the office to ask: the venue, the city or county, the insurer, the organization. A qualified person the notes name (a nurse, a certified first aider) is a role on the sheet, never a name, and the sheet does not assume their duty.
- The organization's form, matrix, level words, and sign off table win when they exist, through `Overrides/risk-assessment.md` and `--override`.
- A repeated event reuses its sheet only after every fact and rating is checked again. The checklist confirms what changed since it was signed.
- No em or en dashes. The tone the rules file sets governs the framing lines. Hazard and control lines stay plain.
- When the rules file says `Label assisted work: yes`, the working file carries "Drafted with AI assistance (Dolan AI). The author owns the words." at the top, and a rendered copy carries it in the footer. "Ask me each time" means ask before each product, and the answer covers that product only.

## Scripts

- `scripts/risk_check.py <sheet.md> [--override Overrides/risk-assessment.md] [--final]`: fails a missing header line, no count of people, the advice line missing from under the header, phases with no setup or teardown, a hazard ID that is not a whole number, a hazard with no phase, no one harmed, or no fact from the user, a hazard or control the tool proposed (the user builds the sheet), a level the matrix does not give, a residual worse than its initial, an improvement with no control, a severity drop held only by a procedure, gear alone lowering the worst severity, a missing ratings line or residual reason, a tag that resolves to nothing, a number that no cited fact carries, a probability word no cited fact gives, a control kind outside the hierarchy, an intention as a control, a control with no who or a by when of TBD, a highest residual or sign off line that disagrees with the rows, a High residual not signed in writing, a residual in an override's high-risk cells (the Marine matrix: IA, IB, IIA, IIB) without the high-risk sign off or a `## High-risk training` part holding the Emergency Action Plan minimums, cease training, two ways to stop training, and the final brief checklist, each flag ending with its [RM-] ID, a qualified person part that cites nothing and asks nothing, an emergency plan missing any of its four parts, a stop rule that does not let anyone stop, a control not done and not on the checklist, a checklist with no rule for a control not in place, no Signed part, Review by before the event or past 12 months, a printed matrix that differs from the one in use, a name, a dash, and a hazard lifted from the exemplar. It warns on no printed matrix, no summary for the approver, a category for a hazard, a vague group, a High hazard held only by procedure and gear, food, traffic, water, flame, power, structures, alcohol, tools, animals, or children with no permit question, a stop rule with no conditions, a review with no triggers, and open CONFIRM marks. `--final` makes the open CONFIRM marks and the permit questions fail.
- `../qc-gates/scripts/precision_check.py <sheet.md> --directive`: sentence length, passives with no actor, soft quantifiers, vague deadlines, and coverage claims.

## Sources

- Health and Safety Executive. Managing risks and risk assessment at work, web guidance, read 30 Nov 26. Open Government License v3.0. https://www.hse.gov.uk/simple-health-safety/risk/steps-needed-to-manage-risk.htm
- Health and Safety Executive. Five steps to risk assessment, INDG163. Withdrawn, now redirected to the web guidance. Cited by name.
- Occupational Safety and Health Administration. Recommended Practices for Safety and Health Programs, OSHA 3885, October 2016. Public domain. https://www.osha.gov/sites/default/files/publications/OSHA3885.pdf
- Cox, L. A. What's Wrong with Risk Matrices? Risk Analysis 28(2), 2008. Cited by name. https://doi.org/10.1111/j.1539-6924.2008.01030.x
