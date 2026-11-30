---
name: print-card
description: >
  Turns a source, a memorize inventory, or a talk script into print ready cards: flash cards with the cue on
  the front and the answer and its locator on the back, cue cards for a talk, or a reference card (a step
  table, checklist, or decision table). Every line traces to the source, type never drops under 12 point,
  a card that does not fit is split rather than shrunk, duplex jobs start with an alignment sheet, the PDF is
  read back, and the pages go to the visual reviewer. Use when the user says "print cards", "flash cards to
  print", "index cards", "cue cards", "wallet card", "laminate", "pocket card", or "make this printable".
metadata:
  version: "0.2.0"
---

# Print card

The product is a PDF that prints right the first time. It fails in four ways: a card says something the source does not, the type is shrunk until it cannot be read, the backs land behind the wrong fronts, or a page looks fine as code and wrong on paper.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 8 governs here: never compress spacing or margins to fit. Cut words or split the card.

## Your own material (read first, every time)

1. `Overrides/print-card.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/print-card/`, if it has files. The user's approved cards come before anything here.
3. INDEX.md: search for an existing card set for this source (standard 11).
4. The AI policy line in the rules file, before material from a school or employer goes in (standard 13).
5. The source, captured to a file, or a memorize inventory, or the user's own script.

## What the method stands on

`references/standard.md` holds the full standard and what the research changed. In short:

| Finding | Source | What the tool does |
|---|---|---|
| One large deck spaced across days beats small stacks and beats cramming, and most learners believe the opposite. | Kornell, 2009 | One deck in source order. The reply says to shuffle the whole deck and never split it into small stacks. |
| Practice testing beats rereading. | Dunlosky and others, 2013 | The front is a cue. The answer is on the back only. |
| Clear print is 12 point at least, 14 better. Large print starts at 16 to 18. Sans serif, black on white. | UKAAF clear print guidance. APH large print guidelines | 12 point floor, 18 for cue cards. Split, never shrink. |
| Job aids match the task: a step table, a checklist, or a decision table. | Rossett and Gautier-Downes, 1991 | Reference cards come in those three formats. |

## Card types and sizes

| Type | Faces | Use |
|---|---|---|
| flash | front cue, back answer and locator | facts to recall. From a memorize inventory with `from_inventory.py` |
| cue | one side, numbered, 18 point | a talk, one card per section, quoted from the user's script |
| reference | one side: steps, checklist, or decision (if, then) | a procedure or rule kept in a pocket or on a wall |

Sizes: `3x5`, `4x6`, and `wallet` (3.5 by 2 inches). Mode `sheet` prints on letter paper with cut lines. Mode `stock` prints one card per page for index card stock. `references/spec.md` gives the spec fields.

## Workflow

```
Print card:
- [ ] 1. Source on disk. Override, exemplars, INDEX.md, AI policy read
- [ ] 2. Spec written (references/spec.md), or: python3 <this skill's folder>/scripts/from_inventory.py <inventory> --out "00 Inbox/<set> - card spec.json" --size 4x6
- [ ] 3. python3 <this skill's folder>/scripts/card_check.py <spec> --source <source files> exits 0. A card that does not fit is split or moved to a larger size
- [ ] 4. python3 <this skill's folder>/scripts/build_cards.py <spec> --out "00 Inbox" --source <source files> --png [--label]
- [ ] 5. visual-reviewer agent with the page images in 00 Inbox/_pages/. Fix and rebuild until it returns SHIP on the blocking list below
- [ ] 6. Save the PDF to print: python3 _build/save_product.py "00 Inbox/<set> - cards.pdf" "print/<topic>" --move. Save the spec beside its source: python3 _build/save_product.py "00 Inbox/<set> - card spec.json" "<the study topic folder>" --move. Print holds only the print ready file
```

Where the working folder has no `_build/save_product.py`, save into `print/<topic>/` after moving any older version to its `_archive`. With no Chrome or Edge on the computer, the build writes the HTML and says so. The user prints it from a browser at actual size (100 percent), with fit to page off. Never say the PDF was read back or the visual review ran when it did not.

## Rules

- The source is the only authority. A flash back is the source's words. A reference line is quoted. A cue line comes from the user's own script. Never fill a gap from general knowledge.
- The front never prints its own answer. A pick between named options is marked `"choice": true`.
- Type never drops under 12 point, 18 on cue cards. A card that does not fit is split, or moved to a larger card.
- A duplex sheet job starts with the alignment page and a blank back, so the whole file prints two sided with every front behind its back. Tell the user to test pages 3 and 4 on plain paper first.
- Every face carries its card number (Q 5/38 on the front, A 5/38 on the back) and its locator, so a mismatched pair shows at once.

## What the visual review blocks

Blocking: text cut off or overflowing a card, type under the floor, a front and back that do not pair, a number split from its unit, a word alone on the last line of an answer, a crop mark inside a card, an unreadable page. Everything else is not blocking, such as a preference about where an otherwise clean line breaks. Fix blocking findings and rebuild. Report the rest once and stop.
- In the reply: shuffle the whole deck, keep it one deck, and study it across days.
- When the rules file says `Label assisted work: yes`, pass `--label`. "Ask me each time" means ask before each product, and the answer covers that product only.

## Scripts

- `scripts/card_check.py`: the gate.
- `scripts/build_cards.py`: HTML, PDF, the read back, and page images.
- `scripts/from_inventory.py`: a memorize inventory to a flash card spec.
- `scripts/card_lib.py`: sizes, the fit estimate, finding a browser.

Dependencies: pypdf for the read back. A Chrome or Edge browser for the PDF and the page images.

## Sources

- Kornell, N. (2009). Optimising learning using flashcards: spacing is more effective than cramming. Applied Cognitive Psychology, 23(9).
- Dunlosky, J., and others (2013). Improving students' learning with effective learning techniques. Psychological Science in the Public Interest, 14(1).
- UK Association for Accessible Formats. Creating clear print and large print documents.
- American Printing House for the Blind. Research based guidelines for the development of documents in large print.
- Rossett, A., and Gautier-Downes, J. (1991). A Handbook of Job Aids. Pfeiffer.
