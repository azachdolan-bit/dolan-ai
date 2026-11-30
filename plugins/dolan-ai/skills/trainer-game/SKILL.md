---
name: trainer-game
description: >
  Builds an offline training game for an everyday procedure (sorting recycling by a city's rules, a lending
  desk's checkout steps, handling food safely at home) as a single HTML page: a coached mode first that works
  the early decisions, hints the middle ones, and leaves the last ones to the learner, then a timed mode with
  points, a time bonus, levels, and a clock the learner can extend or turn off. Every rule and correct answer
  traces to a verbatim line in a captured source, and a headless browser plays every coached step and checks
  the page's scoring against its own arithmetic. Use when the user says "training game", "trainer game",
  "coached then timed", "game with scoring", "practice game for a procedure", or "drill me on the steps".
metadata:
  version: "0.2.0"
---

# Trainer game

The product is one HTML file that opens with no internet and trains one procedure as a run of decisions. It fails in four ways: a rule or right answer the source never said, a coached mode that tests before it teaches, a score the page adds up wrong, and a page that breaks or reaches for the network when opened.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: every rule comes from a captured source. Standard 7 governs the feedback: every answer shows the line it tests.

## Your own material (read first, every time)

1. `Overrides/trainer-game.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/trainer-game/`, if it has files. Read the user's approved games for form before anything here. Never copy their content.
3. INDEX.md: search for an existing game, spec, or capture for this procedure (standard 11). Underscore folders are not indexed.
4. The AI policy line in the rules file, before material from a school or employer goes in (standard 13).
5. The source, captured to a file in the topic folder (`03 Study/<topic>/`). With none on disk, stop and ask (below).

## What the method stands on

`references/standard.md` holds the full standard, what the research changed, and the sources. In short:

| Finding | Source | What the tool does |
|---|---|---|
| Worked examples first, faded step by step toward solving alone. | Renkl and Atkinson, 2003. Renkl, Atkinson, and Grosse, 2004 | Coached mode: the first third worked, the middle third a hint on request, the last third alone. |
| Practice testing beats restudying. | Roediger and Karpicke, 2006 | Every decision is a question in both modes. |
| Elaborated feedback beats right or wrong alone. | Shute, 2008 | Every answer shows the rule, the verbatim line, and the locator. A wrong coached pick is refused, and the learner tries again. |
| Novices do better without time pressure. | Beilock, Bertenthal, McCoy, and Carr, 2004 | Timed mode opens after one coached run. Coached mode shows no clock and no score. |
| Points and levels have a positive effect on learning. | Sailer and Homner, 2020 | Points, a time bonus, a running score, and named levels in timed mode. |
| A time limit can be turned off or extended ten times. | WCAG 2.2, 2.2.1 | Standard, double, ten times, or off, chosen before each round. Number keys answer. Feedback is announced. |

## Before you draft

- **No source, no game.** Ask which published rules to use (the city's or hauler's recycling page, the library's desk procedure, a government fact sheet), or offer `capture-source` on a public page the user names. Never write a rule from memory. A made up procedure for practice is allowed only when the user asks for one, and its source carries `"invented": true`, which marks the page.
- **Ask only what changes the product.** Which procedure, which source, and which parts of it the user wants practiced. Do not ask about colors or layout.
- **Assume it already failed.** Before the spec, write three reasons this game could fail for this source (a rule with an exception the option drops, two rules that share a number, a section that states advice and not a step). Write the decisions against them.

## Workflow

```
Trainer game:
- [ ] 1. Override, exemplars, INDEX.md, AI policy read. Source captured to a file in the topic folder (capture-source)
- [ ] 2. Spec written in 00 Inbox as "<procedure> - game spec.json" (references/spec.md). Each source's `file` is the capture's file name
- [ ] 3. python3 <this skill's folder>/scripts/game_check.py "00 Inbox/<procedure> - game spec.json" --source-dir "<topic folder>" --table exits 0. Show the user the decision list, the stages, the scoring, and the gaps
- [ ] 4. python3 <this skill's folder>/scripts/build_game.py "00 Inbox/<procedure> - game spec.json" --out "00 Inbox" --source-dir "<topic folder>" [--label]
- [ ] 5. python3 <this skill's folder>/scripts/playtest.py "00 Inbox/<title>.html" --spec "00 Inbox/<procedure> - game spec.json" --source-dir "<topic folder>" --shots "00 Inbox/_shots" [--label] exits 0
- [ ] 6. visual-reviewer agent with the eight screenshots and the blocking list below. Tell it the phone shots are a 390 pixel page inside a wider gray frame, and to write nothing outside 00 Inbox/_shots. A blocking defect in the spec's text: fix the spec, rebuild, rerun step 5, until it returns SHIP. A blocking defect in the page template: tell the user it is a plugin defect, name it, and deliver with that note. Never edit engine.html for one product
- [ ] 7. source-fidelity-reviewer agent with the spec and the source files, told to write nothing outside 00 Inbox. Tell it the product is a decision game: coverage means every rule in the parts the user chose is a decision or a listed gap, and every right answer is the source's rule, not a whole lesson. Fix every decision it flags, then rerun steps 3 to 6
- [ ] 8. Save: python3 _build/save_product.py "00 Inbox/<title>.html" "<topic folder>" --move, and the same for the spec
- [ ] 9. Copy playtest.py and game_lib.py from <this skill's folder>/scripts/ into the working folder's _build/trainer-game/. Rerun the playtest on the saved files from there and give the user that command. These are tools, not products: an update overwrites them
```

Step 2 in detail: read the source end to end, in its order. For each rule the user wants practiced, write one decision: an everyday situation where the rule applies, a short question, the right option in the rule's own words, and two to four wrong options that a beginner would plausibly choose (the wrong number from a neighboring rule, the step done in the wrong order, the shortcut the source warns against). Vary the right option's position across decisions. Coached mode keeps the spec's order, and the gate fails a spec where it never moves. The evidence is the sentence that carries the rule, copied word for word from its start. The rule keeps every number, condition, exception, and negation of the evidence. Where a rule has a condition ("1 hour when the temperature is above 90 F"), write a decision for the condition too. Where a decision needs a fact from two sentences, quote both in one evidence that starts at the first. Where the user asks about something the source does not say, add it to `gaps` and tell the user. A quote keeps the source's spelling. The page's own words are American.

Step 3 in detail: the gate fails on a quote not in the source or starting mid sentence, a rule or right option with a word or number the evidence lacks, a dropped "not", "never", "should", or "must", a section that is not a source heading, decisions out of the source's order, and scoring that cannot work. Each failure names the decision. Fix the spec. Never edit the source or the checker.

Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive`. Screenshots and the shots folder are working files. Leave them in an underscore folder or delete them, never in the topic folder.

### When the playtest fails or cannot run

- `playtest.py` drives the page with its own driver, never code in the page, and judges what the page did against the spec file and its own arithmetic. A failure means the page, the spec, or the engine differ. Rebuild from the spec. Never edit the HTML by hand and never edit the report.
- With no Chrome or Edge on the computer it prints NOT RUN and exits 3. Say plainly that the page was not played and the scoring is unverified. Never claim a check that did not run. It exits 1 instead when a static check also failed.
- What no script catches: a wrong option that the source also supports, a right option whose meaning differs while its words match, and a locator that points to the wrong bullet. The gate checks words, numbers, number order, and negations, not meaning. The source-fidelity-reviewer in step 7 is the check for these. Ask it for each explicitly.

## Rules

- The source is the only authority. A rule uses only words the quote carries. Never fill a gap from general knowledge. List it under gaps.
- When two sources disagree, the user's own organization's document wins, then the newer one (standard 2). Name the conflict to the user and record it in `notes` with both locators. The page shows the notes.
- Coached mode is the default, comes first on screen, and carries no clock and no score. The first screen also offers a deliberate skip to timed for a learner who already knows the procedure. The timed round's clock choice always includes off. Neither a request nor an override removes the off choice. A user who wants no clock picks off before the round, which scores without the time bonus.
- The page loads nothing at run time and reads nothing from its address. Never add a script, style, font, sound, or image from the network. Say so once if the user asks for a library.
- Scoring follows `references/spec.md` exactly. The playtest checks it. Never change the engine's arithmetic for one product.
- Build only the game asked for (standard 4). No printed handout, flash cards, or study guide unless asked. Offer `print-card`, `quiz-builder`, or `study-guide` in one line.
- Labeling: when the rules file says `Label assisted work: yes`, pass `--label`. "Ask me each time" means ask before each product, and the answer covers that product only. When the rules file does not say, ask once at this first rendered product and record the answer (standard 13).
- Sharing (standard 6): a game built from material the user does not own is shared only as the owner allows. A public domain source can be shared with the game.
- In the reply: the file path, the decision count and stages, the scoring and levels, the gaps, the playtest result line, and how to open it (double click the file).

## What the visual review blocks

Blocking: a question, option, or feedback card whose text overflows or overlaps, controls that run off the phone width shot, the clock or score missing in the timed shot, unreadable text, a right or wrong state shown by color alone. Not blocking: a preference about colors or wording. Fix blocking findings and rebuild. Report the rest once and stop.

## Scripts

- `scripts/game_check.py`: the decision gate. `--table` prints the decision list, the stages, the best possible score, and the gaps.
- `scripts/build_game.py`: the spec and `engine.html` to one offline HTML file. Refuses a spec that fails the gate.
- `scripts/playtest.py`: static checks, the gate again, a field by field match of the page against the spec, then headless Chrome or Edge: every coached step played (stages, refusals, feedback), six timed rounds on a virtual clock checked against the reference arithmetic, and eight screenshots.
- `scripts/game_lib.py`: the gate's rules, the reference scoring, the stages, finding a browser.
- `scripts/engine.html`: the page template. It carries no content. Never edit it for one product.

Dependencies: the Python standard library. A Chrome or Edge browser for the playtest and the screenshots.

## Sources

- Renkl, A., and Atkinson, R. K. (2003). Structuring the transition from example study to problem solving in cognitive skill acquisition. Educational Psychologist, 38(1).
- Renkl, A., Atkinson, R. K., and Grosse, C. S. (2004). How fading worked solution steps works. Instructional Science, 32.
- Roediger, H. L., and Karpicke, J. D. (2006). Test-enhanced learning. Psychological Science, 17(3).
- Shute, V. J. (2008). Focus on formative feedback. Review of Educational Research, 78(1).
- Beilock, S. L., Bertenthal, B. I., McCoy, A. M., and Carr, T. H. (2004). Haste does not always make waste. Psychonomic Bulletin and Review, 11(2).
- Sailer, M., and Homner, L. (2020). The gamification of learning: a meta-analysis. Educational Psychology Review, 32(1).
- W3C. WCAG 2.2, success criterion 2.2.1 Timing Adjustable. W3C. Content Security Policy Level 3.
