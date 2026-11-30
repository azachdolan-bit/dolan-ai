# The game spec

One JSON file per game, named "<procedure> - game spec.json", written in `00 Inbox` and saved beside the game.
`game_check.py` is the authority on every rule below.

## Fields

```json
{
  "title": "Desk Checkout Trainer",
  "procedure": "Checking items out at a lending desk",
  "sources": [
    {"id": "G", "title": "Lending Desk Guide", "publisher": "Example Lending Library", "license": "public domain",
     "url": "https://example.org/guide", "file": "Lending Desk Guide - capture.md", "invented": false}
  ],
  "steps": [
    {"id": "card", "section": "Checking out",
     "situation": "A borrower brings an item to the desk and has no card.",
     "question": "What do you do?",
     "options": ["Look up the borrower by photo ID.", "Send the borrower home.", "Lend the item anyway."],
     "answer": 0,
     "rule": "Without a card, look up the borrower by photo ID.",
     "source": "G", "locator": "Checking out, step 1",
     "evidence": "Without a card, look up the borrower by photo ID.",
     "think": "Which step covers a borrower with no card?"}
  ],
  "scoring": {"correct": 100, "wrong": -50, "time_limit": 120, "time_bonus": 2,
              "levels": [[0, "Getting started"], [400, "Steady"], [800, "Ready"]]},
  "gaps": ["What to do when the scanner is down: the guide does not say."]
}
```

| Field | Rule |
|---|---|
| `sources[].file` | The captured source in the topic folder. `--source-dir` names that folder. |
| `sources[].url` | Required unless `"invented": true`. An invented source marks the page. |
| `steps` | 4 to 60 decisions, in the source's order. One decision per rule the user wants practiced. |
| `section` | The source's own heading, as the source writes it (a heading "Storage (page 1)" accepts "Storage"). |
| `situation` | An everyday moment where the rule applies, in the page's own words. It may add people and objects. It never adds a fact the rule depends on. |
| `question` | One short question. |
| `options` | 2 to 5, all different. The wrong options are plausible mistakes a beginner makes. Never a joke option. |
| `answer` | The index, from 0, of the correct option. No position holds the right answer in more than half the decisions. Its numbers are in the evidence, and its words are in the evidence, the situation, or the question. |
| `rule` | The source's rule, in words the evidence carries. Every number is in the evidence. Every "not", "never", "no", "without", "should", "must", "shall", and "always" in the evidence stays. |
| `locator` | Where the line is: bullet, step, or page. A locator that starts with the section name is shown alone, otherwise the page shows "section, locator". |
| `evidence` | Verbatim from the capture, from the start of a sentence to the end of a sentence. One sentence where one is enough. |
| `think` | Optional. A question that points to where the answer lives. No number the evidence does not carry. No other step field is accepted. |
| `scoring.correct` | Above zero. |
| `scoring.wrong` | Zero or below. |
| `scoring.time_limit` | Seconds on the standard clock for the whole round. Start near 10 seconds a decision. |
| `scoring.time_bonus` | Points a second left on the standard clock, when every decision is answered in time. |
| `scoring.levels` | Rising `[points, name]` pairs from 0. The top level is at or below the best score at 1 second a decision, which `--table` prints. Plain everyday names. |
| `gaps` | Optional. What the user asked about that the source does not carry. `--table` prints them and the page lists them as not covered. |
| `notes` | Optional. Where two sources disagree, which one the game follows and the other's line with both locators. Also any difference the fidelity review found and the user chose to keep. The page shows them. |

## Coached stages

The first third of the decisions (rounded up) is worked, half of the rest (rounded up) offers a hint, and the rest is answered alone. Put the decisions in the source's order and let the fade follow. `--table` prints the stage of each.

## Scoring, exactly

- Right: `correct`. Wrong: `wrong`. Not reached before the clock ran out: 0.
- Time used counts only while a question is open, in tenths of a second.
- Time bonus: `time_bonus` times the whole seconds left on the standard clock, times the share of decisions answered right, rounded down. Only with the clock on, every decision answered, and no time out. A double or ten times clock prevents the time out, never adds bonus.
- The total is never below zero. The level is the highest threshold the total reaches.
