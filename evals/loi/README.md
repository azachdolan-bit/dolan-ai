# loi evals

`python3 evals/loi_check.py` builds the fixtures (all fictional), checks them, and checks the skill's own promises. It needs `python-docx`.

## Sources

- MCO 5215.1K w/Admin CH-3, enclosure (1), chapters 1 to 3: orders, bulletins, the five paragraphs, what a company may not issue. Paragraph 4.i of chapter 1 exempts letters of instruction, so no order sets their format.
- MCRP 3-10A.4, page 2-2 and appendix C, and MCRP 3-10A.3, page 3-13: warning orders.
- MCO 5100.29C, Volume 2, paragraph 040304: the worksheet, and O-5 approval for high-risk training.
- MCO 3550.10, enclosure (1), chapter 5: range OIC and RSO certification, and the medical person for live fire.

Not read: the range safety order (MCO 3570.1 series), which the library lists but does not hold, and any base's range control checklist. The cease fire, range control, and ammunition items are marked in the script as common range items and not from an order.

## Function test, 21 Dec 26 (evening)

A fresh agent used the skill on four asks. The session that wrote the skill read the results. **It was not a comparison with plain Claude.** It ran about 172,000 subagent tokens.

- Company field meet: a five paragraph draft, with gaps for the worksheet, medical, weather, and the field, and the user's 1130 finish and 1200 awards questioned.
- Machine gun range: real unit, range, date, and counts replaced by labels, and the names replaced by billets. It asked for range control's checklist, and flagged who approves the worksheet and whether a sergeant may be the RSO.
- Inspection warning order: right dates worked out from "the Thursday before" and "next Monday".
- Company liberty order: refused as a company order with the paragraph quoted, and drafted for the battalion to sign.

Found and fixed: "400m" and a billet at the end of a paragraph were flagged by mistake, "Lt" and "Pfc" with a name were missed, worked out dates had to be bracketed, and the Word drafts had about 20 blanks each. The script now warns over 12. The fixes are covered by the graded cases and have not had a fresh run.

## Blind test, 22 Dec 26

A separate session compared the skill with plain Claude, with two judges. It was even: 84 to 83 and 80 to 80. The skill's order was fuller, with an owner and a deadline for the risk assessment. Plain Claude's looked closer to ready to sign: a letterhead, a schedule table, and highlighted blanks. Added after it: the letterhead, open blanks highlighted yellow by `build_letter.py`, and a schedule in time order in Coordinating Instructions. These have not had a fresh run.
