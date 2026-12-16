---
name: study-app
description: >
  Use when the user says "make a study app", "quiz app", "turn this book into a game", "study game on my phone",
  "add speed drills", "add photos to my study app", or "add this source to my study app". Builds an installable
  offline study game from a captured source, with every fact quoted and checked by script.
metadata:
  version: "0.2.0"
---

# Study app

A study app fails in six ways: a fact the source never said, a quiz that tests what the cards never taught, a right answer a player can spot by its length or its slot, units that are only cards to read, a card that turns when the player meant to scroll, and progress lost on an update. The gate, the engine, and the play-through below are each aimed at one of them. The build and ship loop around it is `app-build`; how it looks is `app-design` (a study or game app); a deeper test with people is `app-walkthrough-test`.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs every card: the source is the only authority. Standard 6 governs sharing: an app built on material the user does not own is shared only as the owner allows. Standard 7 governs completeness: every answer is taught in the unit's own cards. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Your own material (read first, every time)

1. `Overrides/study-app.md` in the working folder, if it exists: ranks, theme color, typeface folder, and any rule the user changed. `Overrides/app-design.md` may name the typeface and colors for study apps. Say in one line what it changed.
2. `Reference/Exemplars/study-app/`, if it has files. Read for form, never copy content.
3. `INDEX.md` for an existing spec, capture, or app on this source (standard 11). An existing spec is the `--prior` for the gate.
4. The AI policy line in the rules file, before material from a school or employer goes in (standard 13).
5. The source, captured to a file in the topic folder (`capture-source`). With none on disk, stop and ask.

## Before you draft

- **Rights first.** Before digesting, record who owns the source and what sharing it allows. A U.S. government work or a source whose publisher allows reprinting can go in an app the user shares. Anything else stays in the user's own copy, and the gate's `--shared` refuses it. Quote only the work's own text: never its photos, captions, maps, figures, epigraphs, or the quotations of others inside it.
- **Check the text layer.** `capture-source` checks a book's page rule, dropped letter pairs, glued captions, and scanning misspellings, and records them in the capture's source facts. Copy them into the spec's `notes`. With no such record, do that check first. The gate folds fi and fl.
- **Say how much "all of it" means.** When the request could mean very different amounts of work (one chapter or the whole shelf), put the scope to the user as one question with a recommendation.
- **Use the user's section names word for word,** and group the units under the user's headings. Moving a unit in the list never changes its id.
- **Ask only what changes the product:** which source, which parts, whether it will be shared, and whether it joins an existing app (then it is a new section with its own branch of the saved state).
- **Assume it already failed.** Before the spec, write three reasons this app could fail for this source (a chapter that is all narrative with nothing to drill, numbers that differ between two editions, a right answer that needs two paragraphs).
- **A large source is digested first, then built.** For a whole book, one session reads it end to end and writes the spec unit by unit with every quote, then a separate session builds and tests. Units can be digested in parallel and merged into one spec, in waves of four to six helpers, each saving to disk, so a pause at a usage limit loses nothing. Write large specs with a small generator script and patch them with exact text replacements that report a miss. Never hand edit a generated file.

## Workflow

```
Study app:
- [ ] 1. Override, exemplars, INDEX.md, AI policy read. Source captured to the topic folder, rights recorded, text layer checked
- [ ] 2. Spec written in 00 Inbox as "<title> - study app.json" (references/content.md for the format, references/learning-design.md for what makes a unit teach)
- [ ] 3. python3 <this skill's folder>/scripts/digest_check.py "00 Inbox/<title> - study app.json" --source-dir "<topic folder>" [--prior <saved spec>] [--shared] --table reports 0 problems. Show the user the units, the drill counts, the sources and their rights, and the gaps
- [ ] 4. python3 <this skill's folder>/scripts/build_app.py "00 Inbox/<title> - study app.json" --source-dir "<topic folder>" --out "00 Inbox" [--prior ...] [--label] [--theme ...] [--font <typeface folder>]
- [ ] 5. node <this skill's folder>/scripts/playtest.mjs "00 Inbox/<slug>" --spec "00 Inbox/<title> - study app.json" --shots "00 Inbox/_shots" exits 0
- [ ] 6. app-design: design_check.py on the built folder with --kind study, then screens.mjs on it. visual-reviewer agent with the shots, until SHIP
- [ ] 7. source-fidelity-reviewer agent with the spec and the source files, told to write nothing outside 00 Inbox: every card traces to its quote, every answer is taught in its unit, every question is fair and has one right answer, nothing added. Fix the spec and rerun steps 3 to 6
- [ ] 8. Save the spec and the app folder through save_product.py into the topic folder. To put it on the user's phone, hand the folder to app-build (a repository that deploys on every merge), and give the install text
```

Step 2 in detail: read the source in order. A unit is one section of the source. For each idea worth knowing, write one card: one idea, a full sentence that names its subject, at most 330 characters, in the source's register, with a key phrase from the card and the quote that carries it. Then the drills: at least three choice or fill items and at least one hands on drill (match, order, sort, or fill) per unit. A right answer uses only words its quote carries and is taught in the unit's cards. Distractors are about as long as the answer, at least one longer, each a plausible slip (the neighboring number, the step out of order, the shortcut the source warns against). Vary the right answer's slot. Mark a fact that will change with `as_of`. Where the user asks about something the source does not say, add it to `gaps`.

Then the parts the source calls for:

- **A distinction the player has to sort** (which step, which category): one list card per group, naming what belongs in it with a why under each item where the source gives one, and a side by side card for each pair that gets confused. Then a match or fill, and only then the sort drill.
- **Figures and names to know cold:** mark at least six short items `speed`. They run as Sprint (90 seconds) and Waves (the clock shortens, three misses end it) once the unit's cards are read.
- **Things known by sight** (a tool, a bird, a building, a flag): list each one under `pictures` with a checked, credited photo, or with `none` and the reason. The app then shows "No image available". Add a "which one is this" question for the ones that have a photo.
- **Both sides of a comparison** get the same depth: if the app covers the visiting club's rules, it covers the home club's in the same drill style.

Step 3 in detail: the gate fails on a quote not word for word in the source, under 12 letters and digits, or across a page break; a card over 330 characters, a key phrase not in its card, a number or claim on a card its quotes do not carry; a unit under three cards, under three choice or fill items, or with nothing hands on; a right answer its quote does not carry, that the cards do not teach, or that is the longest option; a slot pattern; match pairs or order steps not in their quotes or not taught in the unit's cards; a sort drill whose group has no list card, whose item that card does not list, or that opens the unit; a list item, a why, or a side by side panel its quotes do not carry; fewer than six speed items, or one too long to read at speed; a picture with no file, author, open license, or checked line; a card that names a pictured thing and shows no picture; a source with no rights line or date; a shared app on a source whose rights do not allow sharing; a repeated id; and with `--prior`, an id that disappeared or moved. Each failure names the item. Fix the spec. Never edit the source, the checker, or the built page.

### When the play-through fails or cannot run

- `playtest.mjs` reads every card, plays every drill with one deliberate miss, and checks the score, the next step under the score, the medal on five in a row, practice misses, saving across a reload, the merge of two saved copies, the recaps between cards, the final check and the top rank, Browse, the pictures (loaded, credited, in proportion), and the app opening with no network. It sends real touch scrolls that drift sideways and proves the card stays, then proves a clear sideways swipe turns it. With speed items it plays Waves to three misses and Sprint to the end of its clock. A failure means the spec, the build, or the engine differ. Rebuild from the spec. Never edit the HTML by hand.
- With no playwright package or no Chrome or Edge it prints NOT RUN and exits 3. Say plainly the app was not played. Never claim a check that did not run. Install with `npm i -D playwright-core` in any folder and run from there.
- What no script catches: a photo of the wrong type or variant, a distractor the source also supports, a card whose meaning drifts while its words match, a unit with no idea worth drilling. Step 7 is the check for these. Ask the reviewer for each explicitly.

## Rules

- The source is the only authority. Never fill a gap from general knowledge. List it under gaps; the app shows the gaps in Settings.
- Saved progress keys are permanent. An id never changes once the app has been used. A new unit gets new ids. Run the gate with `--prior` against the saved spec on every update.
- **Precise means sourced, dated, and owned.** Every figure names whose number it is and its date. When two sources disagree, the card shows both with owner and date. A baseline and a later change go on separate cards. Never average them or pick one silently.
- **A source that cannot be reached is never replaced from memory.** Leave the fact out, and list in the reply what is missing, why, and the exact document the user can save to fill it.
- The app loads nothing from the network at run time. Never add a script, font, sound, or image from the network.
- The engine's rounds, medals, recaps (after every fourth card), speed clocks, review days (0, 1, 3, 7, 21, 60), ranks (20, 60, and 100 percent with the final check), and the merge are fixed. Change ranks' names or the theme through the override, never by editing `engine.html` for one app.
- Cards added to a unit the player already finished show as new cards to read, and Continue opens them. Tell the user they are there.
- A map, a puzzle, a lab, a scenario, or head to head play is beyond this engine. Build it through `app-build` as its own module, to the rules in `references/learning-design.md`, with its content still passing `digest_check.py`.
- Build only the app asked for (standard 4). Offer `print-card`, `quiz-builder`, or `study-guide` in one line.
- Labeling: when the rules file says `Label assisted work: yes`, pass `--label` (standard 13).
- In the reply: the folder path, the unit, card, and drill counts, the sources and their rights, the gaps, the play-through result line, and how to put it on the phone (through `app-build`). Lead with the counts and the number of problems, which is 0.

## Scripts

- `scripts/digest_check.py`: the content gate. `--table` prints units, drill counts, every card's locator, sources and rights, and gaps.
- `scripts/build_app.py`: the spec and `engine.html` to an installable offline folder. Refuses a spec that fails the gate. Prints the cache id for `live_check.py`.
- `scripts/playtest.mjs`: the play-through and the shots in light and dark.
- `scripts/study_lib.py`: the gate's rules, reading sources and locators.
- `scripts/engine.html`: the app template. It carries no content. Never edit it for one app.

Dependencies: the Python standard library. Node with the playwright-core package and a Chrome or Edge browser for the play-through.

## Sources

- Roediger, H. L., and Karpicke, J. D. (2006). Test-enhanced learning. Psychological Science, 17(3).
- Cepeda, N. J., Pashler, H., Vul, E., Wixted, J. T., and Rohrer, D. (2006). Distributed practice in verbal recall tasks. Psychological Bulletin, 132(3).
- Shute, V. J. (2008). Focus on formative feedback. Review of Educational Research, 78(1).
- Haladyna, T. M., Downing, S. M., and Rodriguez, M. C. (2002). A review of multiple choice item writing guidelines for classroom assessment. Applied Measurement in Education, 15(3).
- Sailer, M., and Homner, L. (2020). The gamification of learning: a meta-analysis. Educational Psychology Review, 32(1).
- U.S. Copyright Office. Circular 1, Copyright Basics (works of the U.S. government are not protected by copyright).
