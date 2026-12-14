# The study app spec

## Contents

- Shape
- Sources
- Cards
- Drills
- Rules the gate holds

## Shape

```json
{
  "title": "Home Composting",
  "short_name": "Compost",
  "shared": false,
  "ranks": ["Learner", "Practiced", "Expert"],
  "final": {"per_unit": 2},
  "sources": [ ... ],
  "units": [
    {"id": "build", "title": "Building the Pile", "line": "Browns, greens, and where the pile goes",
     "cards": [ ... ], "drills": [ ... ]}
  ],
  "gaps": ["The guide does not say how to compost in winter."],
  "notes": ["Page rule: printed page = PDF page minus 12."]
}
```

`short_name` names the app on the Home Screen and its saved key (`<short name>.v1`). Never change it after the app is in use. `ranks` and `final` are optional.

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

One idea per card, a full sentence that names its subject, at most 330 characters. `key` is a phrase from the body. `as_of` marks a fact that will change and shows an "As of" chip.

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
```

- `choice` and `fill`: three or four options, `answer` is the index of the right one. A fill's text with the blank filled by the answer appears in its quote.
- `match`: four or more pairs, both sides of each pair appear in the drill's quotes.
- `order`: three or more steps, each appears in the quote after the one before it.
- `quote` for one quote, `quotes` for several.

## Rules the gate holds

| Rule | Limit |
|---|---|
| Quote found word for word in its source | whitespace, curly quotes, and fi or fl folded |
| Quote length | 12 or more letters and digits |
| Card body | 330 characters or fewer, key phrase inside |
| Card claims | every number on the card is in its quotes; most content words are |
| Per unit | 3 or more cards, 3 or more choice or fill items, 1 or more match, order, or fill |
| Right answer | carried by its quote, taught in the unit's cards, not the longest option |
| Slots | not always the same slot in a unit; one slot under half of all items |
| Ids | unique; with `--prior`, none gone and none moved to another unit |
