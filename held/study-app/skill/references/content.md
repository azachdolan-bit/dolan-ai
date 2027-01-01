# The study app spec

## Contents

- Shape
- Sources
- Cards
- Teaching a distinction
- Drills
- Pictures
- Speed items
- Rules the gate holds

## Shape

```json
{
  "title": "Home Composting",
  "short_name": "Compost",
  "shared": false,
  "ranks": ["Learner", "Practiced", "Expert"],
  "final": {"per_unit": 2, "minutes": 5},
  "test_date": "2027-03-04",
  "goal": 20,
  "pictures": [ ... ],
  "sources": [ ... ],
  "units": [
    {"id": "build", "title": "Building the Pile", "line": "Browns, greens, and where the pile goes",
     "cards": [ ... ], "drills": [ ... ]}
  ],
  "gaps": ["The guide does not say how to compost in winter."],
  "notes": ["Page rule: printed page = PDF page minus 12."]
}
```

`short_name` names the app on the Home Screen and its saved key (`<short name>.v1`). Never change it after the app is in use. `ranks`, `final`, and `pictures` are optional. `test_date` (YYYY-MM-DD) starts the countdown on the home screen and keeps every review before the test. `goal` is the questions a day, 5 to 60, and 15 when left out. `final.minutes` puts a clock on the final check. Questions left when it runs out count as misses. `final.per_unit` is how many choice and fill questions the final check takes from each unit, 2 when left out.

## Sources

```json
{"key": "guide", "file": "compost-guide.md", "title": "Neighborhood Composting Guide",
 "date": "2023 edition", "rights": "Public domain, U.S. government work", "url": "https://..."}
```

`file` is the capture's file name in the topic folder. `rights` says who owns it and what sharing allows. A shared app needs a rights line that shows sharing is allowed (public domain, a U.S. government work, a Creative Commons license, a reprint permission, or the user's own work). A capture may mark pages with a line `<!-- page 12 -->` or `[page 12]`. A quote may not cross one.

## Cards

```json
{"id": "build.c2", "key": "three parts browns to one part greens",
 "body": "Use about three parts browns to one part greens by volume. A pile with too many greens turns wet and smells sour.",
 "quotes": [{"source": "guide", "text": "Use about three parts browns to one part greens by volume. A pile with too many greens turns wet and smells sour."}],
 "as_of": "2023"}
```

One idea per card, a full sentence that names its subject, at most 330 characters. `key` is a phrase from the body. `as_of` marks a fact that will change and shows an "As of" chip. `picture` names an entry in `pictures`.

## Teaching a distinction

A list card teaches one group. It is the one exception to one short idea per card, and it exists to prepare a sort drill:

```json
{"id": "build.c6", "key": "dry materials", "group": "Browns", "body": "Browns are dry materials.",
 "list": [{"item": "fallen leaves", "why": "Fallen leaves are dry."}, {"item": "straw", "why": "Straw is dry."}],
 "quotes": [...]}
```

Two to eight items. Each item appears word for word in the card's quotes (90 characters or fewer). A `why` (160 or fewer) says only what the quotes carry. Where the source gives no reason, leave it out. `--table` lists the items with none.

A side by side card is for two groups people confuse. The body is the rule of thumb:

```json
{"id": "build.c8", "key": "Browns are dry", "body": "Browns are dry and greens are moist.",
 "compare": {"left": {"name": "Browns", "text": "Dry materials such as straw."},
             "right": {"name": "Greens", "text": "Moist materials such as fruit scraps."}}, "quotes": [...]}
```

## Drills

```json
{"id": "build.q1", "type": "choice", "prompt": "About how many parts browns go with one part greens?",
 "options": ["Two parts", "Three parts", "Five or six parts"], "answer": 1,
 "quote": {"source": "guide", "text": "Use about three parts browns to one part greens by volume."}}

{"id": "build.f1", "type": "fill", "text": "Water the pile until it feels like a wrung out ___.",
 "options": ["sponge", "towel", "dish cloth"], "answer": 0, "quote": {...}}

{"id": "keep.m1", "type": "match", "prompt": "Match each sign to what to do.",
 "pairs": [["smells like ammonia", "add browns"], ["dry and cool", "add water and greens"], ...], "quotes": [...]}

{"id": "build.o1", "type": "order", "prompt": "Put the steps for starting a pile in order.",
 "steps": ["lay four inches of coarse browns on the ground", "add a layer of greens", ...], "quote": {...}}

{"id": "build.s1", "type": "sort", "prompt": "Is each one a brown or a green?", "bins": ["Browns", "Greens"],
 "items": [["fallen leaves", 0], ["fruit scraps", 1], ["straw", 0], ["fresh grass clippings", 1]], "quotes": [...]}
```

- `choice` and `fill`: three or four options, `answer` is the index of the right one. A fill's text with the blank filled by the answer appears in its quote.
- `match`: four or more pairs, both sides of each pair appear in the drill's quotes.
- `order`: three or more steps, each appears in the quote after the one before it.
- `sort`: two to four groups and four to twelve items. Each item carries the number of its group, counted from 0. Every group has a list card in the same unit that lists the item. The sort is never the unit's first drill.
- `quote` for one quote, `quotes` for several.
- `why` on any drill: one line shown with the answer, carried by the quotes.
- `not` on a `choice` or `fill`: one line per option, in the same order, saying why a wrong one is wrong. Leave the right answer's line empty, and any the source does not explain. 160 characters or fewer, carried by the drill's quotes, so add the quote that says it. The player sees the line for the choice they picked: `"not": ["", "Bones draw pests.", "Dairy draws pests."]`.
- The app shuffles the options every time. Never write "all of the above" or "the first one".

## Pictures

```json
"pictures": [
  {"id": "garden-fork", "name": "Garden fork", "file": "garden-fork.jpg", "author": "J. Example",
   "license": "CC BY 4.0", "url": "https://...", "checked": "15 Dec 26, by eye"},
  {"id": "compost-crank", "name": "Compost crank", "none": "no freely licensed photo of this type was found"}
]
```

- One entry per thing the player learns by sight. `file` sits in the topic folder: PNG, JPEG, WebP, or SVG, 500 KB or less, its proportions unchanged.
- The photo comes from a library that licenses it openly, never from the source's own pages. Record `author`, `license`, and `url`. The app shows the credit under the picture.
- `checked` says who looked and when. Look at each photo beside its name on one contact sheet. It shows the right type and variant. A near match is a wrong picture: use `none`.
- A card that names a listed thing carries its `picture`, so a new card about it never goes out bare.
- A picture question is a `choice` with `picture`. Its prompt never names the thing.
- Where a photo library asks a script for a contact, ask the user which detail to give before sending one, the least personal first.

## Speed items

`"speed": true` on a `choice` or `fill`. At least six in the app, the question 110 characters or fewer and the answer 40 or fewer. Use it for numbers, names, and classes that have to be recalled at once, not for reasoning.

## Rules the gate holds

| Rule | Limit |
|---|---|
| Quote found word for word in its source | whitespace, curly quotes, and fi or fl folded |
| Quote length | 12 or more letters and digits |
| Card body | 330 characters or fewer, key phrase inside |
| Card claims | every number on the card is in its quotes; most content words are |
| Per unit | 3 or more cards, 3 or more choice or fill items, 1 or more match, order, sort, or fill |
| Right answer | carried by its quote, taught in the unit's cards, not the longest option |
| Match, order, and sort | in the quotes and taught in the unit's cards |
| Sort groups | 2 to 4, each with a list card in the unit |
| Speed items | none, or 6 or more |
| Pictures | 500 KB, open license, author, checked line |
| Slots | not always the same slot in a unit; one slot under half of all items |
| Ids | unique; with `--prior`, none gone and none moved to another unit |
