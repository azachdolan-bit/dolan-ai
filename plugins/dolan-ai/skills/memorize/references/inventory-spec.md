# Inventory spec

One JSON file per source set. Read `example-inventory.json` (a community garden handbook) after the items are drafted, for form only. Its content is never copied.

```
{
  "title": "<the source's title>",
  "sources": ["<capture file name>"],
  "items": [ <item>, ... ],
  "not_memorized": [ {"value": "<a number in the source>", "reason": "<page number, date of issue>"}, {"text": "<a sentence>", "reason": "<background, understood not recited>"} ]
}
```

## Item fields

| Field | Required | Rule |
|---|---|---|
| id | yes | Unique. A split child is its parent's id, a dot, and its position (L1.3) |
| kind | yes | acronym, list, sequence, distinction, numbers, or statement |
| cue | yes | The prompt the drill shows. Never contains its own answer. A statement cue is its source sentence with the answer replaced by ___ |
| answer | yes | A string, or a list of strings for a whole acronym, list, or sequence. Words as printed in the source line |
| accept | no | Other forms graded right (140 F for 140 degrees Fahrenheit). Each one means the same value |
| alt_cue | no | A second cue in other words, used when a missed item comes back the same day |
| aid | no | A memory aid from the source's own words, marked as the user's. Shown after a miss |
| ordered | lists only | true for a sequence or acronym, false for a list |
| parent, position | split children | The whole item's id and the 1 based position |
| pair | distinction | The id of the other side. The two point at each other |
| source_line | yes | The source sentence, verbatim, that carries the answer |
| locator | yes | Section, heading, page, or paragraph, as the source labels it |

## Splitting

- A whole acronym, list, or sequence is one item with a list answer.
- Each member is also its own item: a cloze cue that shows the other members and blanks this one, or a position cue (step 3?).
- Positions run 1 to n with no gap. Each child's answer is exactly its parent's member at that position.

## Numbers

- The value and its unit, exactly as printed: "14 days", "$35", "10 feet by 12 feet".
- Every number in the source body is carried by an item or listed in `not_memorized` with a reason.
