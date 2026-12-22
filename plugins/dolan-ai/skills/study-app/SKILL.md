---
name: study-app
description: >
  Use when the user says "make a study app", "quiz app", "turn this book into a game", "study game on my phone",
  "add speed drills", "add photos to my study app", or "add this source to my study app". Builds an installable
  offline study game from a captured source, with every fact quoted and checked by script.
metadata:
  version: "0.3.0"
---

# Study app

Turn a source into a phone game the user will open every day and pass the test with. Every fact comes from the source, is taught on a card, and is checked by script.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Read first

- `Overrides/study-app.md`, if it is there (ranks, theme color, typeface). Say in one line what it changed. A study app the user liked, in `Reference/Exemplars/study-app/`, shows the form.
- `INDEX.md` for an earlier spec or app on this source (standard 11). An earlier spec is the `--prior` below.
- The rules file's AI policy line, before school or employer material goes in (standard 13).
- The source, as a file in the topic folder (`capture-source`). With none, stop and ask.
- **Rights first.** Who owns it, and may it be shared? A U.S. government work or an openly licensed one can go in a shared app. Anything else stays in the user's own copy (standard 6).
- The text layer of a scanned book: page numbers, dropped letters, glued captions. `capture-source` records them.

## Ask once

One message, only what the files do not say: which parts, the test date, what the test looks like (multiple choice, fill in, out loud) and the passing score, whether it will be shared, and whether it joins an app they already have. Say how big the app will be. When "all of it" could mean one chapter or a whole shelf, recommend one.

## Write the spec

Save it in `00 Inbox` as `<title> - study app.json`. `references/content.md` has the format and `references/learning-design.md` has what makes a unit teach.

- **Cards first.** A unit is one section of the source, under the user's section names word for word. One idea a card, a full sentence, at most 330 characters, with the quote that carries it.
- **Then plenty of questions.** The player can skip the cards and learn from the questions, so each one has to teach when missed. At least two for each card. Mostly the form the real test uses. Mix choice, fill, match, order, and sort. Each has one right answer, taught in the unit's cards.
- **Wrong choices that teach.** Each is a real mix-up from the source: the neighboring number, the other condition's sign, the step out of order. About as long as the right one, some shorter and some longer. Fill `not` with why each is wrong ("That is a late sign."). When the source gives no reason for a wrong choice, swap in one it does.
- **Groups people confuse** get a list card each, a side by side card, a match, and only then the sort.
- **Figures and names to know cold:** six or more short items marked `speed`, for the Sprint and Waves games.
- **Things known by sight** get a checked, credited photo, or `none` with the reason. The app then says "No image available".
- **Set `test_date`** when there is one. Home counts down to it, and nothing waits for review past the day before. `goal` is the questions a day, 15 when left out. Set it so every question comes up at least three times before the test. `final.per_unit` sets the length of the practice test. Match the real one when it is known.
- **What the source does not say** goes in `gaps`, never filled from general knowledge. A source that cannot be reached is never replaced from memory. Figures are sourced, dated, and owned: when two sources differ, show both.

A whole book is digested first, then built, in two sessions. Units can be digested in parallel, in waves of four to six helpers, each saving to disk.

## Build and test

Keep this work out of the chat. `references/checks.md` says what each check looks for and what to do when it cannot run.

1. `python3 <this skill's folder>/scripts/digest_check.py "00 Inbox/<title> - study app.json" --source-dir "<topic folder>" [--prior <saved spec>] [--shared] --table` reports 0 problems. The table counts the wrong choices with no reason and the right answers that stand out by length. Bring both down. Fix the spec, never the source or the checker.
2. `python3 <this skill's folder>/scripts/build_app.py "00 Inbox/<title> - study app.json" --source-dir "<topic folder>" --out "00 Inbox" [--prior <saved spec>] [--theme "#rrggbb"] [--font <typeface folder>]`, with `--label` when the rules file says `Label assisted work: yes`.
3. `node <this skill's folder>/scripts/playtest.mjs "00 Inbox/<slug>" --spec "00 Inbox/<title> - study app.json" --shots "<a scratch folder>"` exits 0. When it prints NOT RUN, tell the user the app was not played.
4. Look at the shots yourself. Then `app-design`'s `design_check.py` with `--kind study`, and the visual-reviewer agent until it says SHIP.
5. The source-fidelity-reviewer agent, with the spec and the source: every card and reason traces to its quote, and every question is fair with one right answer.
6. Save the spec and the app folder to the topic folder with `python3 _build/save_product.py`, or by hand with no save script. The user's folder gets those two things and nothing else.

**Changing an app in use:** ids never change, because saved progress hangs on them. New material gets new ids, and `--prior` proves none was lost. Never edit the built page or `engine.html` for one app.

## Reply

Short, in this order:

- What it is and how to play it today: "Play 10 questions" to start with questions, the units to read first, the practice test, and the daily goal to the test date. How many questions it has.
- **Getting it on the phone.** It has to be online first. `app-build` does that with the user. On an iPhone: open the link in Safari, Share, Add to Home Screen, and play from that icon from the start, because progress made in Safari does not move to it.
- The check results in one line, and anything that did not run.
- What the source does not cover, in one line or two, and who may have a copy.

A map, a puzzle, a lab, or head to head play is beyond this engine and goes through `app-build`. Build only the app asked for (standard 4).
