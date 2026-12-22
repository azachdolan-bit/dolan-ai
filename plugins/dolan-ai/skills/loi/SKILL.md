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

Tells a unit who does what, by when. It fails when a task has no owner or time, when a date was made up, or when the thing nobody planned for shows up on the day.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: every fact comes from the user. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Before you write

- **Marked, or a real operation or deployment:** stop and hand to `privacy-check`.
- **Training, a range, or a movement:** write it with `<UNIT 1>`, `<DATE 1>`, `<PLACE 1>`, `<COUNT 1>`, and count dates back from the event (D-14). Say once why, quoting [OPSEC-1] from `../privacy-check/references/sources.md`, and that the details go back in on a government computer. A family day, ceremony, class, or inspection keeps its real dates.
- People are billets, never names. Phone numbers are `<PHONE 1>`.
- The unit's own format wins: `Overrides/loi.md`, then `Reference/Exemplars/loi/`.

## Pick the form

| The user needs | Form | Paragraphs |
|---|---|---|
| One event run | Letter of instruction | Situation. Mission. Execution (a. Commander's Intent and Concept of Operations, b. Subordinate Element Missions, c. Coordinating Instructions). Administration and Logistics. Command and Signal |
| Marines moving before the plan is done | Warning order | Situation. Mission. General Instructions (organization, uniform and equipment, time schedule). Specific Instructions, with when the full order comes |
| A standing rule | Order | The five paragraphs above. Cancellation goes second when it replaces one. Signal reads "This Order is effective the date signed." |
| A one time rule, 12 months at most | Bulletin | Purpose. Cancellation, Background if needed. Action. Reserve Applicability. Needs a `Canc:` date |

Orders and bulletins follow MCO 5215.1K, enclosure (1), chapters 2 and 3. The warning order follows MCRP 3-10A.4, appendix C. No order sets a format for a letter of instruction: MCO 5215.1K lists it as exempt (chapter 1, paragraph 4.i), so the five paragraphs are custom and the unit's way wins.

## Write it

1. **Draft now from what the user gave.** Ask first only if you do not know the event or who is tasked. Mark a gap `[fill in: what is missing]`, and a date or number you suggest `[confirm: 9 April]`. Never fill one in quietly.
2. **Mission:** one sentence. Who, what, when, where, and "in order to" why.
3. **Commander's Intent** is the commander's own. Use their words. If you have none, offer two sentences marked `[proposed, for the commander to change: ...]`.
4. **Each task:** one owner, a verb, a time. "1st Platoon. Set up tables. Be on site at 0800 on 17 April." Never "water will be provided."
5. **Where the user's facts disagree,** or a time cannot work, say so and ask. Do not pick quietly.
6. **Walk the day** from first Marine to last, and look for what nobody owns: setup, transport, accountability, food, water, heads, medical, weather call, cleanup, turn in, and who to call. Mark the ones that matter and leave out the rest.
7. **Live fire** also needs the OIC, the RSO, a corpsman or medic, the evacuation route, range control and radio, cease fire, ammunition draw and turn in, and the risk assessment worksheet. The base's range control checklist wins, so ask for it.
8. **Anything that could hurt someone** needs a worksheet: offer `risk-assessment`. High-risk training goes to the first O-5 commander for approval in writing (MCO 5100.29C, Volume 2, paragraph 040304).
9. One page for a warning order, two for a letter of instruction. Lists and maps go in enclosures.

## Build and check

A warning order goes in the reply as text. For the others, write the spec described at the top of `../naval-letter/scripts/build_letter.py` and build the Word file. Leave the SSIC as `[fill in: SSIC]` unless the user gave it. Save what the user said as "notes.md", then:

```
python3 <this skill's folder>/../naval-letter/scripts/build_letter.py spec.json "<name>.docx"
python3 <this skill's folder>/../naval-letter/scripts/qc_letter.py "<name>.docx" --kind letter|order|bulletin
python3 <this skill's folder>/scripts/loi_check.py "<name>.docx" --form loi|warno|order|bulletin --notes notes.md
```

Fix every FAIL and read every WARN. Then read it as the most junior Marine tasked: do I know what to do, and when? Where no script can run, check by eye and say so.

## The reply

1. The file, or the warning order's text.
2. **Fill in or decide:** the gaps that stop it from being signed, most urgent first, seven at most, each with who would know.
3. **Look at this:** a conflict, a time that is too tight, or an approval that takes longer than the time left.
4. For live fire, a worksheet, or an order: the publication, paragraph, and words behind it.

Never sign, send, or publish it. An order or bulletin gets its number from the unit's directives control point.
