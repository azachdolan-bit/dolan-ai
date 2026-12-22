# Email evals

`../email_check.py` runs the graded cases on a made up classroom request (`inputs/`). `cases.json` holds the judgment cases a person or a fresh agent grades.

The promises under test: the ask and the date come first, every fact comes from the user's notes, every flag names its rule and prints its words, a rule for formal e-mail is never passed off as binding an ordinary one, unit details go in as labels, and nothing is ever sent.

## Blind round 1, 22 Dec 26

One fresh agent with the skill, one without, on five made up requests from a platoon commander: a classroom request to a major, a late answer from a supply chief ("make it sting"), the same as a Teams message, "Who says I can't close with V/r?", and a truck request with real looking unit details. Criteria were written first. A third agent judged with the sides unlabeled and the publications at hand.

- **Result: the skill won, 65 percent confidence.** It took the V/r question, the trucks, and narrowly the late answer. Plain Claude narrowly took the classroom request, and the Teams message was even. Blinding was imperfect: the skill's replies showed file paths and a debrief line.
- Plain Claude said no one it knew of rules on "V/r". SECNAV M-5216.5, page 4-1, does speak to it. It also repeated the truck counts and dates, then said to keep them out of the chat.
- **The judge's main finding against the skill was right:** the manual's closing and routing lines are in its part on formal e-mail, and the skill did not say so. The rules file, the check, and the answer now do.
- Also fixed: file paths and notes files cluttered short replies, a guess ("no answer") was not flagged, a pattern promised things the user never offered, numbered asks and labels tripped the fact check, and a demand to a junior outside the unit passed.

## Blind round 2, 22 Dec 26

The same requests with the fixed skill, against the same plain Claude replies, with the debrief line taken out of the copies the judge read.

- **Result: the skill won, 82 percent confidence,** four of five. No false quote or wrong page was found. Plain Claude narrowly kept the classroom request, for a warmer voice and cleaner paste.
- Weaknesses named: notes longer than the message, seven labels in the truck email, and a stiff voice with no greeting. The skill now holds the notes shorter than the message, uses the fewest labels, and opens with a greeting.

The fixes after round 2 are covered by the graded cases and have not had a fresh agent run.
