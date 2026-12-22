# The checks

## Contents

- The content gate
- The play-through
- What no script catches
- Fixed parts of the engine
- Scripts
- Sources

## The content gate

`digest_check.py` fails on a quote not word for word in the source, under 12 letters and digits, or across a page break; a card over 330 characters, a key phrase not in its card, a number or claim on a card its quotes do not carry; a unit under three cards, under three choice or fill items, or with nothing hands on; a right answer its quote does not carry, that the cards do not teach, or that is the longest option; a slot pattern; match pairs or order steps not in their quotes or not taught in the unit's cards; a sort drill whose group has no list card, whose item that card does not list, or that opens the unit; a list item, a why, or a side by side panel its quotes do not carry; fewer than six speed items, or one too long to read at speed; a picture with no file, author, open license, or checked line; a card that names a pictured thing and shows no picture; a source with no rights line or date; a shared app on a source whose rights do not allow sharing; a reason a choice is wrong that the quotes do not carry; a repeated id; and with `--prior`, an id that disappeared or moved. Each failure names the item. Fix the spec. Never edit the source, the checker, or the built page.

## The play-through

- `playtest.mjs` reads every card, plays every drill with one deliberate miss, and checks the score, the next step under the score, the medal on five in a row, practice misses, a miss that comes back until it is right, a round from the home screen, leaving a quiz and picking it up again, the final check open from the first day, saving across a reload, the merge of two saved copies, the recaps between cards, the final check and the top rank, Browse, that closing the app in the middle of a quiz keeps the place, that every answer counts toward the day, that nothing waits past the test, the pictures (loaded, credited, in proportion), and the app opening with no network. It sends real touch scrolls that drift sideways and proves the card stays, then proves a clear sideways swipe turns it. With speed items it plays Waves to three misses and Sprint to the end of its clock. A failure means the spec, the build, or the engine differ. Rebuild from the spec. Never edit the HTML by hand.
- With no playwright package or no Chrome or Edge it prints NOT RUN and exits 3. Say plainly the app was not played. Never claim a check that did not run. Install with `npm i -D playwright-core` in any folder and run from there.

## What no script catches

- a photo of the wrong type or variant, a distractor the source also supports, a card whose meaning drifts while its words match, a unit with no idea worth drilling. The source-fidelity-reviewer agent checks these. Ask it for each one, and tell it to write nothing outside `00 Inbox`.

## Fixed parts of the engine

A mixed round of ten from the home screen (what is due, then what is new, then what is weakest), a way past the cards to the questions, a way out of every quiz, a miss that comes back at the end of the same quiz until it is right (the score counts first tries), a final check open from the first day with new questions each time, rounds of five, a medal on five in a row, a recap after every fourth card, the daily goal and streak, answers shuffled every time, review after 0, 1, 3, 7, 21, and 60 days (never past the day before a test date), ranks at 20, 60, and 100 percent with the final check, and the merge of two saved copies. Rank names and the theme change through the override.

Cards added to a unit the player already finished show as new cards to read. Tell the user they are there.

## Scripts

- `digest_check.py`: the content gate. `--table` prints units, drill counts, every card's locator, sources and rights, and gaps.
- `build_app.py`: the spec and `engine.html` to an installable offline folder. Refuses a spec that fails the gate. Prints the cache id for `live_check.py`.
- `playtest.mjs`: the play-through and the shots in light and dark.
- `study_lib.py`: the gate's rules, reading sources and locators.
- `engine.html`: the app template. It carries no content.

They need the Python standard library, and Node with the playwright-core package and a Chrome or Edge browser for the play-through.

## Sources

- Roediger, H. L., and Karpicke, J. D. (2006). Test-enhanced learning. Psychological Science, 17(3).
- Cepeda, N. J., Pashler, H., Vul, E., Wixted, J. T., and Rohrer, D. (2006). Distributed practice in verbal recall tasks. Psychological Bulletin, 132(3).
- Shute, V. J. (2008). Focus on formative feedback. Review of Educational Research, 78(1).
- Haladyna, T. M., Downing, S. M., and Rodriguez, M. C. (2002). A review of multiple choice item writing guidelines for classroom assessment. Applied Measurement in Education, 15(3).
- Sailer, M., and Homner, L. (2020). The gamification of learning: a meta-analysis. Educational Psychology Review, 32(1).
- U.S. Copyright Office. Circular 1, Copyright Basics (works of the U.S. government are not protected by copyright).
