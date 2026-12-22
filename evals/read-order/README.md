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
