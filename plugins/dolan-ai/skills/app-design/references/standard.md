# App design standard

## Contents

- Where the rules came from
- Why each core rule
- Study and game apps
- Tool apps
- Sources

## Where the rules came from

Two apps built by description over December 2026, one a calm shared tool and one a study game, each with dozens of pull requests. Every rule below is a correction the builder made, most of them more than once. The published guidance in Sources backs the sizes and the accessibility rules.

## Why each core rule

| Rule | The failure it stops |
|---|---|
| One question per screen, one number first | A main screen grew card by card until it was too dense to use. Home went from 3.4 screenfuls to 2.0 after cards were replaced, not added |
| A new card replaces one | Each round added a card and none left |
| Every action a large filled button | Important actions shipped as small colored text and were missed |
| Next step right under the result | Finishing a quiz meant going back through every menu to start the next |
| Continue means one obvious thing | Continue and New stopped making sense once the app had several sections |
| Add, change, and delete on the same row | A bill could be added on one screen and deleted on none |
| No folded choice, no silent default | A new option was folded where it could not be found, so the fix read as no fix |
| One home for each thing | The same charges showed under two sections, the biggest friction point named |
| A label means its number | "Kept this month" was only unspent money and read as arbitrary |
| Number next to its control | A summary card at the bottom was unhelpful where the decision was made higher up |
| One button and menu system | Some menu rows had icons and some did not, and the app looked clunky |
| Theme variables, light and dark | Colors were corrected three times in one day; dark mode was asked for after launch |
| Status colors only on status | A gold loading bar clashed and read as a warning |
| Bundled licensed typeface | The app had to look professional and work with no signal |
| Real images, true proportions | Flags redrawn as vectors looked wrong; promo screenshots were stretched |
| Gentle sound, smooth transitions | The tap sound was harsh; screens popped in |
| Every tap registers | A tap during the pause after an answer was dropped |
| Scrolling never turns a card | A thumb that drifted sideways during a scroll skipped a card. The same code sat in three sections |
| Plain full sentences | Short choppy lines read as generated and did not hold attention |

## Study and game apps

- **Learn first, then quiz.** Every quiz area opens with a learn path. Each learn set ends with "Quiz me on this set".
- **Bite size cards with visible progress.** One idea per card, swiped, with story style progress bars and a strip for the set.
- **Hands on in every unit.** Something to touch or decide, not only cards to read: tap a place on a map, sort by swiping, tap a diagram, a scenario, a builder, a recap that fills the gap after every three or four cards, a timed final. Build up to a hard distinction on the cards before any drill tests it.
- **Recall at speed.** Figures and names to know cold get a timed sprint and waves that shorten.
- **A way to just look.** A browse view beside the quiz, with names showing and a few facts on a tap.
- **Positive reinforcement.** Short rounds (three rounds of five), a rematch round for misses, a medal and a celebration on every five in a row, achievements, ranks by share complete. Spaced review at 0, 1, 3, 7, 21, and 60 days.
- **Not too easy.** No labels on a map before the answer. Small targets get an invisible tap zone and zoom. The right answer never gives itself away by length: distractors about as long, at least one longer, checked by script.
- **Show every place.** A card that names a place shows it on a map. Borders follow one named authority across the app.
- **Show every thing learned by sight.** A checked, credited photo of the right type, or "No image available".
- **One sans family.** Text, headings, and numbers share one licensed typeface family, bundled with the app.
- **Facts that stick beat filler.** Key facts the learner can tie to the subject, written as full sentences that name it.
- **Multiplayer when it is a game.** Groups by a short code, a leaderboard in its own tab, challenges, and a head to head mode that only asks what both players have finished. Start, join, and restore are separate panes.
- **Play to what the learner loves.** A puzzle the learner enjoyed as a child is a better drill than a new format.

The method behind these is in `study-app`, `references/learning-design.md`.

## Tool apps

- No badges, streaks, challenges, or praise cards. Wording is short and plain.
- Build it so other people could use it someday: nothing tied to named people, names come from settings.
- No step requires linking an outside account. Typing an entry by hand always works.
- Big numbers stay dark. Status shows in a bar and a soft chip, not by coloring the number.

## Sources

- W3C. Web Content Accessibility Guidelines 2.2. Success criterion 2.5.5 Target Size (Enhanced): "The size of the target for pointer inputs is at least 44 by 44 CSS pixels". Success criterion 2.5.8 Target Size (Minimum). https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced
- Apple. Human Interface Guidelines, Accessibility. https://developer.apple.com/design/human-interface-guidelines/accessibility
- MDN Web Docs. `prefers-color-scheme`, `light-dark()`, `prefers-reduced-motion`. https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/light-dark
- Nielsen Norman Group. Progressive Disclosure. https://www.nngroup.com/articles/progressive-disclosure/
- Haladyna, T. M., Downing, S. M., and Rodriguez, M. C. (2002). A review of multiple choice item writing guidelines for classroom assessment. Applied Measurement in Education, 15(3). (Keep the length of choices about equal.)
- Cepeda, N. J., Pashler, H., Vul, E., Wixted, J. T., and Rohrer, D. (2006). Distributed practice in verbal recall tasks. Psychological Bulletin, 132(3).
