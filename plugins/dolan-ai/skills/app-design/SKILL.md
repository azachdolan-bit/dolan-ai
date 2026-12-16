---
name: app-design
description: >
  Use when the user says "design this screen", "clean up the app", "make it look professional", "it's too busy",
  "it's confusing", "restyle", or "make everything uniform". Applies one design standard to a tool, study, or
  game app and checks every changed screen by script and in screenshots at two phone sizes.
metadata:
  version: "0.2.0"
---

# App design

A screen fails the person holding the phone in six ways: too much on it, an action that does not look like one, the same thing in two places, a label that does not mean what its number is, a look that changes from screen to screen, and a fix hidden where the person cannot find it. The rules below come from those failures, each corrected more than once in real builds. The build loop around this is `app-build`. Testing with people is `app-walkthrough-test`.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 3 and standard 10 govern every label and line of text in the app. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Your own material (read first, every time)

1. `Overrides/app-design.md` in the working folder, if it exists: the user's palette, typeface, phone sizes, and any rule they changed. The user's way wins. Say in one line what it changed.
2. `Reference/Exemplars/app-design/`, if it has files: screenshots or notes of screens the user approved. Read them for form.
3. The app repository's `CLAUDE.md`, its layout notes with the user's dated words.
4. `INDEX.md` for an earlier review of this app (standard 11).

## Pick the kind first

| Kind | Examples | Look |
|---|---|---|
| **Tool app** | money, chores, schedules, a shared list, records | Calm. No badges, streaks, challenges, praise cards, or confetti. Status colors only on status |
| **Study or game app** | learning from a source, practice, a quiz game, a puzzle | Short rounds with checkpoints, a celebration on every five in a row, ranks that show progress, achievements, head to head play with a group code |

Three rules change with the kind, and only these three. In a tool app: no rewards, a display face is welcome for titles and big numbers, and private shared records may need a sign-in. In a study or game app: rewards are part of the design, one licensed sans family carries text, headings, and numbers, and there is no sign-in. The user's override wins on the typeface in both.

Name the kind in the plan. `design_check.py --kind tool` fails a reward in a tool app.

## Before designing a screen

1. Name the one question the screen answers, and the one number or fact that answers it. That goes first, in the first screenful.
2. Search the app for a screen, card, or button that already does this job. Extend it. Never add a second home for the same thing.
3. List what would be on the screen. For each part ask "what is this buying us?" Cut what earns nothing. Move detail one tap away.
4. Research how well made apps of this kind lay out this screen (standard 5). Name the app and the idea you borrow.

## The shared core (both kinds)

**Layout**
- One question per main screen, one number or fact first. A new card on a main screen replaces one that is there.
- Home is a title, one main action, and a few secondary ones (three previews at most, each linking to its full page). New sections go inside a picker, never as new home buttons.
- One choice per screen when walking someone through decisions. Settings and pause live on their own screen.
- Each thing has one home. One rule decides where an item belongs, and every screen uses it.
- A number sits next to the control it informs, not in a summary card at the bottom.

**Actions**
- Anything tapped to do something or go somewhere is a large filled button, never plain colored text. Two side by side go in an even two column row.
- Button kinds: one main action per screen, a soft full width button for second actions, a small pill for row actions (Undo, Change, Remove), a ghost button for Cancel.
- The next step sits right under a result: one wide main button (next, or go again), then try again and practice misses. Never send the person back through menus.
- Continue means one obvious thing: pick up exactly where the person left off.
- Anything a person can add, they can change and delete from the same row. Delete asks first. A one tap change to shared data asks first.
- An important choice is never folded away and never gets a silent default. Ask once with the options in view.
- Every tap registers: a slightly moving tap still counts, and a tap during the pause after an answer moves on.
- Scrolling never turns a card or a page. Settle a gesture's direction in its first few pixels. Only a clear sideways swipe, or the button, moves on. Set `touch-action: pan-y` on anything swiped sideways, or the phone's browser takes the gesture and the swipe does nothing.
- Forms open as sheets that close on swipe down and on the back button.

**Look**
- One button system, one menu row style (icon badge, title, short line, chevron), one chip style, on every screen.
- Every color and size is a theme variable. Light and dark from the start. Code never names a font or a color outside the theme.
- Status colors (on track, close, over) mean status only, stay the same in every theme, and never color a button, a link, or a loading bar.
- A licensed typeface bundled with the app, so it works offline. In a tool app, a display face for titles and big numbers and a plain face for the rest. In a study or game app, one sans family. The override wins.
- Text at least 13px outside charts. Tap targets at least 44 by 44.
- Drawn icons, no emoji. Real images from a public domain or licensed source, in their true proportions, never redrawn or stretched, each with its credit. With no reliable picture, the words "No image available".
- Gentle sound if any: a quiet tap, a soft chime for right, a soft low tone for wrong. New screens slide in. The same screen redrawing after an answer does not animate. Respect reduced motion.

**Words**
- Plain, full sentences in the register of the app's subject. No short choppy lines, no exclamation marks, no chirpy lines, nothing that sounds generated.
- A label means what its number is. Show the total, not only the progress.
- The user's word for a thing, the same word on every screen. The user's section names, word for word. Regrouping sections never changes a saved key.
- A brand new empty app shows one "Nothing here yet" card with ways to start, not rows of zeros.

`references/standard.md` holds each rule's reason, the study or game rules in full, and the sources.

## Check before showing anything

```
Design check:
- [ ] 1. python3 <this skill's folder>/scripts/design_check.py <changed files or the app folder> --kind <tool or study> exits 0
- [ ] 2. node <this skill's folder>/scripts/screens.mjs --url <demo address> --routes <changed screens> --out <shots folder> --before <last report.json> exits 0
- [ ] 3. Read every first screenful shot, light and dark, both phones, against the list below
- [ ] 4. Fix, rerun steps 1 to 3 until clean
- [ ] 5. Show before and after shots side by side, one line per change naming the rule it serves
```

Step 3, by eye:
- The first screenful answers the screen's one question, with one number first.
- Every action is a filled button. Nothing important is folded. Add, change, and delete sit together.
- No second home was made for something that had one.
- Status colors only on status, checked in the shot, not the code.
- Every label read against how its number is worked out.
- Images keep their proportions. The empty app reads well.

Run `screens.mjs` from the app's folder after `npm i -D playwright-core`. It uses the installed Chrome or Edge. With no browser it prints NOT RUN and exits 3: say plainly the screens were not measured, and never claim a check that did not run. Its default phones are 393 by 852 and 412 by 915. An override's sizes replace them (`--size name=WxH`). `--before` fails a screen that grew in screenfuls or numbers. Pass `--allow-denser` only when the user asked for more on that screen.

A line the user deliberately keeps (a chart's small axis label) carries the comment `design-ok: <reason>`, which `design_check.py` lists and skips.

## Gotchas

- A fix that hides the new option behind a fold reads as no fix.
- The same category in two colors on two screens reads as a bug. Status color comes from one shared function.
- A loading bar or accent in a status color looks like a warning. Use the theme color.
- Long lists make a page heavy. Rows link to a detail page. Keep edit forms off lists.
- A default that is right for most and wrong for the user's case gets reported. If unsure, give no default.
- Labels on a map or a diagram before the answer make a study app too easy. Small targets get an invisible larger tap zone and zoom instead.
- A screenshot of a long page hides the first screenful. Take both, as `screens.mjs` does.

## Scripts

- `scripts/design_check.py`: the static gate on the app's files. Fails on text under 13px, an emoji or exclamation mark in the interface, a color or font hard coded outside the theme, a font loaded from the network, no dark theme, and a reward in a tool app.
- `scripts/screens.mjs`: renders each route at two phones in light and dark, saves the first screenful and the full page, and measures tap targets, text size, width, emoji, exclamation marks, plain text actions, screenfuls, and numbers on the first screen into `report.json`.

Dependencies: the Python standard library. Node with the playwright-core package and a Chrome or Edge browser for `screens.mjs`.

## Sources

- W3C. WCAG 2.2, success criterion 2.5.5 Target Size (Enhanced), 44 by 44 CSS pixels, and 2.5.8 Target Size (Minimum).
- Apple. Human Interface Guidelines, Accessibility (hit targets of at least 44 by 44 points).
- MDN. `prefers-color-scheme`, `light-dark()`, and `prefers-reduced-motion`.
- Nielsen Norman Group. "Progressive Disclosure" and "Minimize Cognitive Load to Maximize Usability".
