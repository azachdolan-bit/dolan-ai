# Script and cue card

## Script

`brief_check.py --kind script` reads this layout.

```
# <Title>

Topic: <the topic exactly as assigned>
Limit: <m:ss>   Minimum: <m:ss, only when the assignment sets one>   Pace: <words per minute, 140 until the user times a read through>
Braids: <strand> | <strand> | <strand>

## 1 · <SECTION NAME> 0:00
<spoken text>

## 2 · <SECTION NAME> <m:ss>
<spoken text> *(OPTIONAL CUT)*

## CLOSE <m:ss>
<spoken text>

## Where every fact comes from
| Line | Source |
|---|---|

## Lines not to say
- "<line>" <why>
```

1. **The braid.** A short talk carries two or three strands and moves between them: a person or a moment, the topic's idea, and what it means for this audience. The `Braids:` line names each strand by the words the speaker says for it ("custodian", "fragile first", "your own shelf"). Each strand is spoken in at least two timed sections and again in the close, where the strands meet. The checker fails a strand that is said once or is missing from the close.
2. **Time marks** are where each section starts at the stated pace. The checker recomputes them from the word counts and fails a mark more than 20 seconds off.
3. **The format** comes from the user's guide, quoted in the reply. For a guide that splits the time (one minute in, three in the body, one out), pass `--format 1,3,1`. The body must start by the end of the first part plus 30 seconds. The close must start no earlier than the last part's start minus 30 seconds and run at least the last part less 30 seconds.
4. **Optional cuts** are marked `*(OPTIONAL CUT)*` after the sentence. They are what goes first when the talk runs long. The checker still counts them.
5. **Quotes** of four words or more must be verbatim in a source file passed with `--sources`. The check ignores punctuation, so a source's dash inside a quotation is written as a comma (standard 9) and the words still verify.
6. **An assigned element** (`--element "<work>"`) is a passage from a named work the assignment asks the talk to show. It must be quoted in the script and named in the sources table. Naming the idea is not showing it.
7. **Hooks are allowed.** A talk may open on a person or a moment before it states the topic. The brief may not.

## Cue card

`build_card.py` takes a JSON file:

```json
{"title": "Short title", "size": "5x3",
 "faces": [
   {"lines": [
     {"t": "0:00", "text": "Keyword phrase, eight words at most"},
     {"quote": "An exact quotation, in full", "cite": "Source, chapter"}
   ]}
 ]}
```

1. **Key words and phrases,** not sentences: eight words at most on a line.
2. **Only an exact quotation** goes on the card in full, with its citation. It must match the script's spoken sections word for word. No card line may carry a line from lines not to say.
3. **Time marks** in order, matching the script's marks, at least one on every face. A clock time in the content carries a.m. or p.m. (9:40 p.m.) or is written as four digits (2140). A bare m:ss reads as a pacing mark and fails.
4. **Large print, one side per face, numbered.** Keyword lines and quotes print at 18 point. A 5 by 3 face holds seven printed lines. A quotation counts its wrapped lines and its citation. A face that does not fit is split, never shrunk (standard 8).
5. Render, then run the `visual-reviewer` agent on the rendered pages until it returns SHIP.

## Cue cards on index card stock (print-card)

When the user wants cards on index stock or a letter sheet with cut lines, build them with `print-card` instead. The spec is type cue at 18 point, one card per section, each `text` a phrase quoted word for word from the script's spoken sections, and each `locator` the section heading with its mark:

```json
{"title": "Short title", "type": "cue", "size": "3x5", "mode": "stock", "font_pt": 18,
 "cards": [{"text": "a phrase quoted from the script", "locator": "1 · SECTION NAME 0:00"}]}
```

Run `build_card.py --cue-spec <spec> --script <script>` first. It refuses a line from lines not to say, a line from outside the spoken sections, and a locator the script does not have. Then print-card's `card_check.py <spec> --source <script>` refuses a line the script does not carry and any type under 18 point.
