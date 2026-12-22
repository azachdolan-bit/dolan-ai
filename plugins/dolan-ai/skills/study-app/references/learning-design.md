# What makes a study app teach

## Contents

- Order of a unit
- Building up to a hard distinction
- Recall at speed
- Pictures and places
- Flow
- Rewards
- Beyond the engine
- What the engine does for you

## Order of a unit

1. Learn cards, one idea each, in the source's order. Facts the player can tie to the subject beat filler. Each card is a full sentence that names its subject.
2. A quick recap after every fourth card.
3. An easy hands on drill: a match, a fill, or putting steps in order.
4. The harder drill: a sort, or a question that asks the player to decide.
5. The score, with the next step right under it.

The player may skip the cards and go straight to the questions. A wrong guess followed by the reason still teaches, so every question carries its quote and every wrong choice its reason.

A unit that is only cards to read does not hold attention. Every unit has something to touch or decide.

## Building up to a hard distinction

When players keep missing a sort ("which step is this", "which category"), more questions do not help. The cards have not taught the groups yet. Build up in this order:

1. One list card per group: everything that belongs in it, with a why under each item.
2. A side by side card for each pair that gets confused, with a rule of thumb.
3. A match that uses the same items.
4. The sort drill, with the why shown after each item.

Worked example, for a library's volunteer desk. Three groups: check in, shelve, set aside. List cards name what goes in each ("a book with a hold slip" is set aside, because another reader is waiting). The side by side card takes the pair that gets confused, shelve and set aside: "If someone is waiting for it, set it aside." The match comes next, then the sort.

## Recall at speed

A figure or a name that has to come at once gets a speed drill, after its cards are read. Sprint is as many as possible in 90 seconds. Waves starts at 10 seconds a question, loses a second every five questions down to 3, and ends on the third miss. Both can run on one unit or on everything read, and both keep a best.

## Pictures and places

- A shape is remembered better than a name. Everything learned by sight has a checked photo, or the words "No image available". Never a near match, a redrawn version, or a stretched one.
- A card that names a place shows it on a map, in an app that has a map.
- No labels on a quiz map or diagram before the answer. A small target gets a larger invisible tap zone, and zoom.
- Borders follow one named authority in every map of the app. Name it in the app's rules file and in the app's sources. For a user in the United States, suggest the Department of State's published position and confirm.

## Flow

- Scrolling never turns a card. The gesture's direction is settled in its first 12 pixels. Only a sideways swipe of 60 pixels or more, at least twice as wide as it is tall, turns the card. The buttons always work.
- A tap that wobbles still counts. A tap during the pause after an answer moves on.
- Next, then try again and practice misses, directly under the score. Never back through menus between quizzes.
- Continue picks up the first unread card, then the first quiz not taken.
- Offer a way to look things up with no questions. Names are welcome there. They stay hidden in the quiz.

## Rewards

Study and game apps only. A daily goal with a streak and a countdown to the test, rounds of five with checkpoints, a medal on five in a row, practice misses, ranks by share complete, and spaced review. A tool app (money, chores, records) has none of these. `app-design` decides the kind, and its check fails a reward in a tool app.

## Beyond the engine

Built as its own module through `app-build`, with content that still passes `digest_check.py`:

| Module | The rule it keeps |
|---|---|
| Map or atlas | One color per area with no two neighbors alike, a name on each or beside it with a leader line, search, and a tap that opens a few sourced facts. The quiz hides the names |
| Puzzle or builder | A format the player already loves beats a new one. Ask what they enjoyed |
| Scenario or lab | Built up to by the cards. Invented people and places, sourced facts |
| Head to head play | Asks only what every player has finished. Start, join, and restore are separate screens. Leaderboards and recaps sit in tabs |
| Longer reading | A short sourced history behind a button, or a searchable study view |

## What the engine does for you

Learn first or straight to the questions, mixed rounds of ten, misses that come back, recaps, every drill type, speed drills, pictures with credits, Browse, spaced review, medals, ranks, the final check and its clock, light and dark, sound, offline use, saving, and the merge. The spec decides what is taught. Nothing in the engine is edited for one app.
