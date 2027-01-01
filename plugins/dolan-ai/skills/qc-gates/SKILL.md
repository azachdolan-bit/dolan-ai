---
name: qc-gates
description: >
  Use when the user says "red team this", "QC this", "is this ready", "check this before I send it", "what
  could go wrong with", "think this through", or "check my thinking". Runs the checks and blind reviewers that
  fit a finished draft, or tests a plan before it is drafted. For an event, use risk-assessment.
metadata:
  version: "0.2.0"
---

# QC gates

Verification is a separate job from drafting, done by someone who did not draft. Each reviewer agent is blind. It gets the product and the sources, never the reasoning that produced them. Accuracy is not significance, a clean document is not a true one, and a true finding can still be laid out wrong. The gates catch different things and none substitutes for another.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Draft or plan

A plan or a decision that is not drafted yet, or anything that could hurt someone or cannot be undone: read `references/plan.md` and do that. A finished draft: pick the gates below.

## Pick the gates

| Product | Gates, in order |
|---|---|
| Findings based report (an audit, an error report, a review request, a list of contradictions) | 0 Significance, then 1 Evidence, then 2 Mechanical, then 3 Visual if anything rendered ships with it |
| Letter, memo, or application that makes claims against sources | 1 Evidence, then 2 Mechanical |
| Talk, brief, or cue card | 1 Evidence for the numbers, then 3 Visual for the card |
| Study guide, walkthrough, quiz, drill, condensed handout | Source fidelity mode 1, then 3 Visual if printed |
| Phone app | 2 Mechanical (the app tool's own checks and play-through), then 3 Visual on the screens |
| Trainer, simulator, or game built from a source | Source fidelity mode 1, then 2 Mechanical (the tool's own browser check), then 3 Visual |
| Paper model or map | 2 Mechanical, then 3 Visual |
| Method file or builder that must carry no source content | Source fidelity mode 2, zero content |
| Plan, procedure, budget, or anything someone signs | Red team, then 2 Mechanical |
| Deck, flyer, card, anything rendered | 3 Visual, repeated until SHIP |

The full stack runs only on things the user signs or hands to someone who acts on them. Study products get fidelity only. Scratch gets nothing. Do not spend reviewer runs on a draft the user has not asked to check.

## Run

Copy this checklist and track it:

```
Gate run:
- [ ] Product type named, gates chosen from the table
- [ ] Findings written to a findings file on disk before any gate runs
- [ ] Sources collected as file paths (the reviewer reads them itself)
- [ ] Absence claims listed separately: each names the document that owes the content and whether the source was read rendered or as a capture
- [ ] Gate 0 significance-reviewer: verdicts recorded, KILL and DEMOTE applied
- [ ] Gate 1 evidence-reviewer: grades recorded, THIN, REACHING, and WRONG cut, the missed list triaged
- [ ] Red team (signed products): findings recorded and answered
- [ ] Product rebuilt after cuts
- [ ] Gate 2: the product tool's own checker exits 0
- [ ] Source fidelity reviewer PASS (teaching products)
- [ ] Gate 3 visual-reviewer SHIP (rendered products), rerun after every fix
- [ ] Gate report written: what each gate cut and why
- [ ] Gate report SAVED beside the findings file, and the delivered product names it
```

**Brief a reviewer like this.** Give the agent the product (path or text), the source file paths, and the output shape it must return. Each agent's definition carries its shape. Give it nothing else. Leave out the draft's justification, the conversation, and your own view of which findings are strong. If a reviewer asks why something was written, the answer is "not your concern. Grade it."

**Apply the verdicts mechanically.** Gate 0: KILL removes the finding. DEMOTE moves it to an appendix or drops it. SURVIVES IF REWORDED takes the reviewer's rewrite. Gate 1: anything below SUBSTANTIVE is cut, not softened. Triage the missed list: verify each candidate against the source yourself before adding it, then send the additions back through Gate 0 and Gate 1.

**Rebuild, then rerun.** Any cut changes numbering, references, and counts. Rebuild from the corrected data and run Gate 2 again from the start. Never patch the rendered file.

**Gate 3 is a loop.** Render every page or slide to an image, send the set to `visual-reviewer`, fix everything on the list, render again, send again. Stop only at SHIP.

## The gate report

End with a short report the user can read in a minute:

```
Gates run: 0, 1, 2, 3
Gate 0: N drafted, K survive. Killed: <finding, the one question that killed it>
Gate 1: N claims, K SUBSTANTIVE. Cut: <claim, grade, reason>. Added from the missed list: <n>
Gate 2: <checker> exit 0
Gate 3: SHIP after <n> passes. Last pass fixed <defect>
```

## Rules

- Reviewers are blind. Never pass them the drafting reasoning.
- Never argue a reviewer out of a KILL or a WRONG in the same session. If the user disagrees, the user overrides, and the report says so.
- Never run a judgment gate on a product with a placeholder or a known mechanical defect. Fix the mechanics first.
- **A gate that leaves no artifact did not run.** The findings file and the gate report are saved next to each other before the deliverable is built.
- **Never let a counted claim take one verdict.** Before Gate 0, expand any finding carrying a number into one row per item. The reviewers grade rows, and the headline number is recomputed from the survivors.
- Record what each gate caught. That record feeds `LEARNINGS.md`. A defect the drafting tool should have prevented is a lesson for that tool.

## Where the pieces live

- Agents in this plugin's `agents/` folder: `significance-reviewer`, `evidence-reviewer`, `red-team`, `source-fidelity-reviewer`, `visual-reviewer`, and `researcher` for wide reading.
- Mechanical checks: each product tool's own `scripts/` folder, and `scripts/precision_check.py` in this skill's folder for prose.
- Rendering: `soffice --headless --convert-to pdf`, then `pdftoppm -png -r 110` for page images.
