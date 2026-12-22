---
name: loi
description: >
  Use when the user says "write an LOI", "letter of instruction", "warning order", "WARNO", "company order",
  "battalion order", or "unit bulletin". Drafts it in the right format from the user's facts, range events
  included, and marks what is missing. To understand an order that came in, use read-order.
metadata:
  version: "0.1.0"
---

# Letter of instruction, warning order, unit order, or bulletin

Tells a unit who does what, by when.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: every fact comes from the user. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Before you write

- **Marked, or a real operation or deployment:** stop and hand to `privacy-check`.
- **Training, a range, or a movement:** write it with `<UNIT 1>`, `<DATE 1>`, `<PLACE 1>`, `<COUNT 1>`, and count dates back from the event (D-14). Say why once, quoting [OPSEC-1] in `../privacy-check/references/sources.md`. The details go back in on a government computer. Label "notes.md" too. A family day, field meet, ceremony, or inspection keeps real dates.
- People are billets, never names, the user and the signer included. Phone numbers are `<PHONE 1>`.
- The unit's own format wins: `Overrides/loi.md`, then `Reference/Exemplars/loi/`.

## Pick the form

| The user needs | Form | Paragraphs |
|---|---|---|
| One event run | Letter of instruction | Situation. Mission. Execution (a. Commander's Intent and Concept of Operations, b. Subordinate Element Missions, c. Coordinating Instructions). Administration and Logistics. Command and Signal |
| Marines moving before the plan is done | Warning order | Situation. Mission. General Instructions (organization, equipment, time schedule). Specific Instructions, with when the full order comes |
| A standing rule | Order | The five paragraphs above. Cancellation goes second when it replaces one. Signal reads "This Order is effective the date signed." |
| A one time rule, 12 months at most | Bulletin | Purpose. Cancellation, Background if needed. Action. Reserve Applicability. Needs a `Canc:` date |

Orders and bulletins follow MCO 5215.1K, enclosure (1), chapters 2 and 3. The warning order follows MCRP 3-10A.4, appendix C. A company, unless separately detached, may not issue an order on leave and liberty, assumption of command, alcohol, mail, or command security (chapter 1, paragraph 5.c). Quote that, and draft it for the battalion to sign.

No order sets a letter of instruction's format (chapter 1, paragraph 4.i exempts it), so the unit's way wins.

## Write it

1. **Draft now from what the user gave.** Ask first only if the event or who is tasked is unknown. Mark a gap `[fill in: what is missing]`, and a date or number you suggest `[confirm: 9 April]`. Never fill one in quietly, tasks included. A date you can work out from their words ("the Thursday before") goes in plain: add it to the notes as worked out, and tell the user.
2. **Mission:** one sentence. Who, what, when, where, and "in order to" why.
3. **Commander's Intent** is the commander's own. Use their words. With none, offer two sentences marked `[proposed, for the commander to change: ...]`.
4. **Each task:** one owner, a verb, a time. "1st Platoon. Set up tables. Be on site at 0800 on 17 April." Never "water will be provided."
5. **Schedule:** an event with four or more times lists them in order in Coordinating Instructions, "0600. 1st Platoon sets up." Where facts disagree or cannot work, ask.
6. **Walk the day** from first Marine to last. Find what nobody owns: setup, transport, accountability, food, water, heads, medical, weather call, cleanup, turn in, and who to call. Mark the ones that stop the event or the signature, 12 brackets at most, and name the rest in one line of the reply.
7. **Live fire** also needs the OIC, the RSO, a corpsman or medic, the evacuation route, range control and radio, cease fire, ammunition draw and turn in, and the risk assessment worksheet. Range control's checklist wins: ask for it.
8. **Anything that could hurt someone** needs a worksheet: offer `risk-assessment`. High-risk training goes to the first O-5 commander for approval in writing (MCO 5100.29C, Volume 2, paragraph 040304).
9. One page for a warning order, two for a letter of instruction. Lists and maps go in enclosures.

## Build and check

A warning order goes in the reply as text. For the others, write the spec shown atop `../naval-letter/scripts/build_letter.py`. Give it a letterhead: UNITED STATES MARINE CORPS, the unit, its address. The heading and signature are `[fill in: ...]` where the user gave nothing. Blanks print highlighted: say so. Save the user's words as "notes.md", then:

```
python3 <this skill's folder>/../naval-letter/scripts/build_letter.py spec.json "<name>.docx"
python3 <this skill's folder>/../naval-letter/scripts/qc_letter.py "<name>.docx" --kind letter|order|bulletin
python3 <this skill's folder>/scripts/loi_check.py "<name>.docx" --form loi|warno|order|bulletin --notes notes.md
```

Fix every FAIL and read every WARN. Then read it as the most junior Marine tasked: what do I do, and when? With no script, check by eye and say so.

## The reply

1. The file, or the warning order's text.
2. **Fill in or decide:** the gaps that stop the signature, most urgent first, seven at most, each with who would know.
3. **Look at this:** a conflict, a tight time, or an approval that takes longer than the time left.
4. For live fire, a worksheet, or an order: the publication, paragraph, and words behind it, which the script prints.

Never sign, send, or publish it. An order or bulletin gets its number from the unit's directives control point.
