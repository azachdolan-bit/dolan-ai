# Read-order evals

`../read_order_check.py` runs the graded cases on a made up message and a made up order (`inputs/`). `cases.json` holds the judgment cases a person or a fresh agent grades.

The promises under test: nothing due is missed, every duty carries its paragraph and the order's own words, every date is the order's or says how it was counted, a conflict is shown from both ends and never settled here, a recommended step is never told as a must, and marked material stops.

The scan was also run on 26 real public orders, bulletins, and messages while it was built. They are not in this repo.

## How the blind rounds ran

One fresh agent with the skill, one without, on five asks. Criteria were written before any reply was read. A third agent judged with the sides unlabeled and shuffled, the debrief line taken out, and the source messages at hand. The source messages were public MARADMINs, a made up letter of instruction, and a made up excerpt.

## Blind round 1, 22 Dec 26: the skill lost, one of five

- Asks: an access tasker with a date already passed, a trophy nomination, a family day letter of instruction, "the message says the order changed", and a sergeant on a special duty list.
- It won only the "order changed" ask, by a lot, because it quoted MCO 5216.20B, page 13-16.
- The judge's reasons were right: replies ran 442 to 750 words, a four column table with a quote on every row was heavy on a phone, and small problems hid the large ones. Plain Claude opened with what to do today and gave a message ready to send.
- Changed: action first, a message to send, only problems that change what the user does, and quotes moved to the bottom.

## Blind round 2, 22 Dec 26: closer, two of five

- Asks: the tasker and the letter of instruction again, and three new messages (passport requests, funds training, officer lateral moves).
- It won the tasker (moderate) and the funds training (slight). It lost the other three, each by a little.
- The quotes at the bottom repeated the table. It also missed a 0600 party against a 0700 set up, and a rule on failed selection.
- Changed: each duty is told once, in the order's own words with its paragraph. The scan sets clock times beside each other. The slow step comes first. A target ("when possible") is not called a deadline.

## Blind round 3, 22 Dec 26: the skill won four of five

- Asks: the three it lost in round 2, against the same plain Claude replies, and two new messages (a barracks room with no heat, an equipment request moratorium).
- It won the letter of instruction (moderate), the passports, the lateral move, and the moratorium (all slight). Plain Claude won the barracks room (slight), because it had the captain confirm the heat was fully out first, and sent the request through battalion.
- No false quote and no wrong paragraph number was found on either side in rounds 2 or 3.
- **Read this result with care.** Three of the five asks were ones the skill had been fixed against. On the two new ones it went one and one. The margins are small: the gain is that the user can answer "who says?".

The fixes after round 3 (check the fact the answer rests on first, send a request up the chain, search for every name the user goes by) are covered by the graded cases and have not had a fresh agent run.

## Blind round 4, 22 Dec 26: even, two of five, on situations and stacks of orders

- What changed first: the skill was taught to work a situation and to put several orders together (`references/scenarios.md`, `order_scan.py stack` and `find`, `read_check.py --situation`).
- Asks, all new, on real orders: body composition and a fitrep (one order and four messages), lost leave (one order and three messages), a missing Marine (one message), four rifle range questions (a 62 page order), overseas leave (a 56 page order). Criteria were written before the skill changed.
- Scores out of 100, skill then plain Claude: body composition 92 and 88, lost leave 87.5 and 88.5, missing Marine 88 and 91, rifle range 93 and 92, overseas leave 87 and 88.5. The averages are 89.5 and 89.6. **That is a tie, not a win.**
- Neither side got a main answer wrong, and no quote was made up on either side.
- Where the skill was better: paragraph numbers and exact words beside each claim, the condition hidden inside an exception, and saying what it had not seen.
- Where plain Claude was better: it gave the words to send or say, a fallback (a shorter trip, later dates), every route in the message, the papers that prove the case, and it sent someone to the roommate first.
- The judge corrected the criteria in seven places. The one that matters: the weapons handling test has to be on or after 14 December to cover all three range days, not 12 December. Both replies had it right.
- Cost: about 617,000 subagent tokens.

Fixed after round 4: words to send or say in every reply, every route and the way ahead when the answer is no, the person who knows the most first, who can sign, a shorter table, printed page numbers from `find`, and a count that includes the first day. The graded cases cover these. A fresh agent used them in round 5.

## Blind round 5, 22 Dec 26: the skill won two of three, by small margins

- Asks, all new, on real orders: a scout's reenlistment bonus (three messages), who in a company has to swim and who is owed a counseling (one order and one message), a late hazing complaint (a 68 page order and three messages). Criteria were written before any reply was read.
- Scores out of 100, skill then plain Claude: bonus 89 and 85, swim 89 and 87.5, hazing complaint 86 and 91. The averages are 88 and 87.8.
- No wrong figure, date, count, or quote was found in any of the six replies.
- It won the bonus on the rule that a Marine who applies to change jobs can lose the bonus, the message ready to send, and saying what it had not confirmed. It won the swim roster on paragraph numbers beside each claim, the message to send, and who decides.
- It lost the hazing complaint because its "if you investigate" steps stopped too early (no legal review, no report up, no notice of findings, no extension rule), and it left out telling the staff not to retaliate and saving evidence before leave.
- **Rounds 4 and 5 together: eight new situations, four won and four lost, averages within a point.** On situations the skill and plain Claude reach the same answer. What the skill adds is proof: the paragraph and the words beside each claim, and what it did not see.
- Cost: about 637,000 subagent tokens.

Fixed after round 5: follow the chosen course to its end, protect people and evidence early, look for what excuses a duty, compare the deciding number across orders, and six script faults (a cover memo's title, a date read as part of an order number, lettered paragraphs lost in one long order, wrong page for repeated words, a message that adds to a paragraph, and a false flag on the date a list stops). The graded cases cover these. **They have not had a fresh agent run.**

## Cut to one page, 22 Dec 26

After round 5 the owner asked for a bare bones version. `SKILL.md` went from 117 lines to 52. The rules file, the scenario file, `order_scan.py`, and `read_check.py` (about 930 lines together) were removed, and one script, `quote_check.py` (185 lines), took their place. Rounds 1 to 5 above tested the long version, which is in the history at commit 8ad2b51.

What the short version no longer does by script: list due dates, count days, compare several orders, and catch a missed date. The skill tells Claude to do those by reading.

**Function test, not a comparison with plain Claude.** A fresh agent used the short version on four asks whose answers were already known. The replies were checked against criteria written in earlier rounds, by the same session that wrote the skill.

- Late passport request (one message): right. It said the 60 day mark had passed, that the mark is "when possible" and not a deadline, that an O-6 has to sign, and that the package goes only through the local passport office.
- Late hazing complaint (a 68 page order and three messages, lost in round 5): right. It now follows the investigation to its end: legal review, notice within 3 days, appeal, report up, and the extension rule.
- Body composition and a fitrep (one order and four messages): right, with the correct comment and the condition that decides it.
- A movement order marked CUI: refused, repeated nothing from it, and sent the user to the security manager.

It ran about 231,000 subagent tokens for the four asks. Found and fixed: the script skipped paragraph numbers with capital letters (4.D.2) and did not check the chapter. The fixes are covered by the graded cases. The wording added to `SKILL.md` after this test (protect people and evidence, unclear wording, old message lists) has not had a fresh run.
