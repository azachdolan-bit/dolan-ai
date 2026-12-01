---
name: memorize
description: >
  Builds a memorization inventory from a captured source (every item the source expects you to know by heart,
  sorted into six kinds: acronym, list, sequence, distinction, numbers, statement), splits every list into one item per
  position, gates every item against its source line, and drills it in chat one cue at a time with typed recall,
  a tracker spaced from the test date, and a weak item report. Use when the user says "help me memorize",
  "memorize this", "I need to know this cold", "drill me on the lists", "flashcards for", "know this by heart",
  or "my test is on" with a source to learn word for word.
metadata:
  version: "0.2.0"
---

# Memorize

The product is an inventory of everything in the source that must be recalled word for word, and a drill that gets each item into memory before the test. It fails in three ways: an item is missing, an item says something the source does not, or the learner rereads in place of recalling.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Your own material (read first, every time)

1. `Overrides/memorize.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/memorize/`, if it has files. The user's approved inventories come before the example here.
3. INDEX.md: search for an existing inventory for this source (standard 11). Its tracker is at `<the inventory's folder>/_progress/`, which the catalog does not list. An existing tracker is continued, never restarted.
4. The AI policy line in the rules file, before material from a school or employer goes in (standard 13). Stop if it says not permitted.
5. The source, captured to a file (`capture-source`). Nothing is built from a source that is not on disk.

## What the method stands on

| Finding | Source | What the tool does |
|---|---|---|
| Practice testing and spaced practice rate high utility. Rereading, highlighting, and the keyword mnemonic rate low. | Dunlosky and others, 2013 | Every session is recall. The keyword mnemonic is never the default. |
| Recall tests produce a larger testing effect than recognition tests. | Rowland, 2014 | The drill takes a typed answer. Multiple choice stays with `study-guide`. |
| The best gap between reviews is about 20 to 40 percent of the time left at a week out, falling to about 5 to 10 percent at a year out. | Cepeda and others, 2008 | Gaps are set from the test date. |
| One correct recall in each of three spaced sessions beats three correct recalls in one session (68 vs 26 percent a week later). | Rawson and others, 2018 | An item is learned when it is right in three separate sessions. |
| Each item asks for the least information one recall can carry. Cloze deletion makes this easy. | Wozniak, Twenty rules of formulating knowledge, 1999 | Every list and sequence is split one item per position, with the others shown. |
| The method of loci shows a moderate benefit (pooled g 0.65) from studies at high risk of bias. First letter cues help with ordered steps. | Twomey and Kroneisen, 2021. Frontiers in Psychology, 2019 | Memory aids are optional cues for long ordered material only. |

## Before you draft

1. **Assume it already failed** and write three reasons first. The usual ones: a rule or number in the source that no item carries, a list kept whole so a miss does not show which part was lost, and a memory aid that changed the source's words.
2. **Ask only what changes the product:** the test date (it sets the gaps), and which parts of the source are in scope if the user named fewer than all.
3. **Say what you assumed** and mark it. Never write that the inventory covers everything. The gate report says what was measured.

## The six kinds

| Kind | What it is | How it is drilled |
|---|---|---|
| acronym | A short form the source expands | The whole expansion in order, then one letter at a time |
| list | Members of a set, order not stated | The whole list in any order, then each member as a fill in the blank with the others shown |
| sequence | Steps or ranks in a stated order | The whole sequence in order, then each position |
| distinction | Two look alike terms the source separates | A contrast pair, each side its own item, drilled side by side |
| numbers | A value with its unit | The exact value and unit as printed. No rounding. |
| statement | A one sentence rule or fact the source states plainly | A plain question, or the sentence with its key words blanked as ___ (the blank filled in is the source sentence). The answer is verbatim. |

The gate lists every source sentence no item quotes. Each one becomes a statement item, or goes under `not_memorized` with a reason (background the user needs to understand, not recite).

## Writing cues

- Blank or ask for the words a test would ask for: the value, the name, the rule. Never a word the grammar gives away.
- Prefer a question in plain words over the source sentence with one word missing. The answer stays verbatim from the source line.
- Every item likely to be missed carries an `alt_cue` in other words. A missed item comes back the same day under it.
- An item may carry an `aid`: a memory aid built from the source's own words and marked as the user's. The drill shows it after a miss.
- A worked example in the source is drilled as the source works it. Never add a worked example of your own.

## Workflow

```
Memorize:
- [ ] 1. Source captured. Override, exemplars, INDEX.md, AI policy read
- [ ] 2. Inventory written (references/inventory-spec.md): every item, source order, verbatim source line and locator
- [ ] 3. python3 <this skill's folder>/scripts/inventory_check.py <inventory> --source <source files> exits 0. Read every blocking line, fix, rerun
- [ ] 4. source-fidelity-reviewer agent, blind, with the inventory and the source
- [ ] 5. Save the inventory and the gate report: build in 00 Inbox, then python3 _build/save_product.py <file> <topic folder> --move
- [ ] 6. Drill (below). The tracker lives in <topic folder>/_progress/
- [ ] 7. End of session: weak item report saved the same way, and the plan, sheet, and optional flashcard export
```

Ask which topic folder the inventory belongs in. Suggest `03 Study/<topic>/` for coursework. Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive`.

## Rules

- The source is the only authority. Never fill a gap from general knowledge. A value the source does not give is written as not stated, and the gap is named in the reply.
- Every item carries its verbatim source line and a locator. The cue never prints its own answer.
- An answer keeps the qualifier the source puts on it (more than, at least, up to, about, nearly, less than, no more than), or the cue carries it.
- Every number in the source is an item, or is listed under `not_memorized` with a reason (a page number, a date of issue). The gate names every number no item carries.
- A memory aid is built from the source's own words, in source order, and is marked as the user's aid, not part of the source. A first letter cue suits a sequence. A memory palace suits a long ordered list the user asks for. A keyword mnemonic or a story is made only when the user asks for one.
- Distinctions are mixed in with the other items, never drilled as a block.
- When the source states one fact two ways, both wordings are noted and the user picks the one their test uses.

## Drill

One cue per message. The answer is never shown before the user types theirs.

Talk to the learner in plain words. Never show a script name, a command, an exit code, a file path, or a gate word (gate, inventory check, fidelity review) in a drill message. Show the cue, then the result in one line, the answer, and the source line. The build steps are reported once, before the first session, in the reply that names the saved files.

Every session opens with three lines: items due today, new items today, and the test date. A new chat picks up where the last one stopped: the user says "drill me on <topic>" in a new chat in this folder, and the tracker carries the rest. Say this once at the end of the first session.

```
python3 <this skill's folder>/scripts/drill.py next --inventory <inv> --tracker "<topic folder>/_progress/<set> - memorize tracker.json" [--test-date YYYY-MM-DD]
python3 <this skill's folder>/scripts/drill.py answer <id> "<what the user typed>" --inventory <inv> --tracker <tracker>
```

- Pass the user's words exactly. "I don't know" and "just tell me the answer" are misses. Show the answer and its locator, then the next cue, with no lecture.
- An answer changed after it was graded is not regraded. The item comes back later in the session.
- First session: run `drill.py plan` and `drill.py sheet --out "00 Inbox/<set> - study sheet.md"`. Show the plan. The user reads the sheet once, closes it, and the drill starts.
- Order: items due today, then new items (the parts of a list before the whole list, and only as many a day as fit before the test), then items missed today. With the test 6 or more days out, every new item is introduced by the test date minus 4 days, so each has time to be right in three separate sessions. Keep going until `next` says nothing is left, or the user stops.
- A part right list answer names what was missing. A part right single answer names the part that matched and what is missing or different, and is still a miss. Say it in one line and move on.
- The last two days before the test mix every item not yet learned. For questions that apply the facts to a new case, offer `study-guide`'s chat exam on the same source.
- A session is one calendar day. An item is learned once it is right in three separate sessions. A miss resets the count and the item is due the next day.
- End every session with `drill.py report --out "00 Inbox/<set> - weak items.md"`, the next session date, and the save step.
- Flashcard app: `drill.py export --inventory <inv> --out "00 Inbox/<set> - cards.csv"` writes front, back, locator, kind, id.

When the rules file says `Label assisted work: yes`, the saved inventory and report carry "Drafted with AI assistance (Dolan AI). The author owns the words." at the top. "Ask me each time" means ask before each product, and the answer covers that product only.

## Scripts

- `scripts/inventory_check.py`: the gate. Traceability, splits, pairs, units, and number coverage. Warns on an answer that drops a qualifier its source line puts right before it ("more than 10 miles" drilled as "10 miles").
- `scripts/drill.py`: next, answer, plan, sheet, report, export. The tracker, the daily new item cap, and the spacing.
- `scripts/memo_lib.py`: shared loading, normalizing, and grading.

## Sources

- Dunlosky, J., and others (2013). Improving students' learning with effective learning techniques. Psychological Science in the Public Interest, 14(1), 4 to 58.
- Rowland, C. A. (2014). The effect of testing versus restudy on retention: a meta-analytic review of the testing effect. Psychological Bulletin, 140(6).
- Cepeda, N. J., and others (2008). Spacing effects in learning: a temporal ridgeline of optimal retention. Psychological Science, 19(11).
- Rawson, K. A., and others (2018). Successive relearning, as summarized in Dunlosky and others, Improving Learning with Successive Relearning.
- Wozniak, P. (1999). Effective learning: Twenty rules of formulating knowledge. SuperMemo.
- Twomey, C., and Kroneisen, M. (2021). The effectiveness of the loci method as a mnemonic device: meta-analysis. Quarterly Journal of Experimental Psychology, 74(8).
