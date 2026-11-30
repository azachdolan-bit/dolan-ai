---
name: object-trainer
description: >
  Builds an offline 3D trainer of one physical object (a bicycle, a stand mixer, a fire extinguisher, a piece
  of equipment) as a single HTML page: rotate it, click any part for its name, what it does, and the quoted
  source line, and quiz yourself on finding and naming the parts. Every part is researched and sourced before it
  is modeled, the page loads nothing from the network, and a headless browser checks that every part can be
  drawn, clicked, and found. Use when the user says "3D trainer", "parts trainer", "teach me the parts of",
  "interactive model of", "label the parts", or "quiz me on the parts of" an object.
metadata:
  version: "0.2.0"
---

# Object trainer

The product is one HTML file that opens with no internet and teaches the parts of one object. It fails in four ways: a part name or function that the source never said, a part the learner cannot find on the model, a page that breaks or reaches for the network when opened, and a quiz that tests something the page did not teach.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: every part name and function comes from a captured source. Standard 7 governs the quiz.

## Your own material (read first, every time)

1. `Overrides/object-trainer.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/object-trainer/`, if it has files. Read the user's approved trainers for form before anything here. Never copy their content.
3. INDEX.md: search for an existing trainer or part list for this object (standard 11). Underscore folders are not indexed.
4. The AI policy line in the rules file, before material from a school or employer goes in (standard 13).
5. The sources, captured to files in the topic folder. With none on disk, stop and ask (below).

## What the method stands on

`references/standard.md` holds the full standard, what the research changed, and the sources. In short:

| Finding | Source | What the tool does |
|---|---|---|
| Knowing the names and characteristics of the parts first helps learning the whole system. | Mayer, pre-training principle | The part list is written, checked, and shown before any shape is drawn. |
| Words next to the thing, and a cue that highlights it, beat words kept apart. | Mayer, spatial contiguity and signaling | The selected part is highlighted and its name floats beside it on the model. |
| Practice testing beats restudying. Feedback with the right answer adds to it. | Roediger and Karpicke, 2006. Butler and Roediger, 2008 | Identify mode: find it, name it, which group. Each answer shows the right part and its source. Missed parts return once. |
| Self directed viewing from several perspectives helps spatial learning. | Garg, Norman, and Sperotable, 2001 | Free rotation plus seven key views. |
| Text alternative, keyboard, color not the only cue, motion that can be turned off. | WCAG 2.2 | A parts list of buttons does everything the canvas does. Reduced motion is respected. |

## Before you draft

- **No source, no part list.** Ask for the source, or offer `capture-source` on a public page the user names (a manufacturer's manual, a government safety page, a regulation). Never write a part from memory. A made up object for practice is allowed only when the user asks for one, and its source carries `"invented": true`, which marks every card and the footer.
- **Ask only what changes the product.** Which object, which model or version, and which sources. Do not ask about colors or layout.
- **Assume it already failed.** Before the list, write three reasons this trainer could fail for this object (a part hidden inside another, two sources naming a part differently, a source that states rules and not purposes). Design the list against them.

## Workflow

```
Object trainer:
- [ ] 1. Override, exemplars, INDEX.md, AI policy read. Sources captured to files in the topic folder (capture-source)
- [ ] 2. Part list written as a spec with no shapes (references/spec.md), in 00 Inbox. Each source's `file` is the capture's file name
- [ ] 3. python3 <this skill's folder>/scripts/parts_check.py <spec> --stage list --table --source-dir "<topic folder>" exits 0. Show the user the table and the gaps
- [ ] 4. Model: add shapes to every part. python3 <this skill's folder>/scripts/parts_check.py <spec> --source-dir "<topic folder>" exits 0
- [ ] 5. python3 <this skill's folder>/scripts/build_trainer.py <spec> --out "00 Inbox" --source-dir "<topic folder>" [--label]
- [ ] 6. python3 <this skill's folder>/scripts/trainer_check.py "00 Inbox/<title>.html" --spec <spec> --source-dir "<topic folder>" --shots "00 Inbox/_shots" [--label] exits 0
- [ ] 7. visual-reviewer agent with the six screenshots and the blocking list below. Tell it the side panels scroll. Fix and rebuild until it returns SHIP
- [ ] 8. source-fidelity-reviewer agent with the spec and the source files. Tell it the product is a parts trainer: coverage means every component the source names is on the list or under gaps, not a whole lesson. Fix every part it flags, then rerun steps 4 to 7
- [ ] 9. Save: python3 _build/save_product.py "00 Inbox/<title>.html" "<topic folder>" --move, and the same for the spec
```

Step 2 in detail: read each source end to end. For every part the source names, write the name in the source's words, the group, one line on what it does, the locator, and a verbatim quote that starts at the start of its sentence and carries the name and every word of that line. The line keeps the quote's meaning, word order of who acts on what, and every negation, condition, and exception. Where the source states a purpose ("to permit", "to prevent", "shall allow", "indicates"), the line is that purpose. A purpose stated once for several parts (one sentence on why all reflectors exist) goes on each part with the shared sentence as `evidence` and a quote naming the part as `name_evidence`. Where it states a rule and no purpose, write the rule as the line, keep its "shall" or "must", and mark `"kind": "requirement"`. Other rules the source gives for the same part go in `facts`, each with its own quote and locator, so the card carries everything the source says about the part. Where a part is named but will not be modeled, or a source says nothing usable, add it to `gaps` with its locator and the reason. Group parts by the source's own section titles where it has them, and by system (frame, drive) only where it does not. Every physical component the source names is on the list or under gaps, and the reply lists the gaps. Every warning the source gives about the object (do not, before you, never) goes in `warnings` with its quote, word for word in meaning. A quote keeps the source's spelling. The page's own words are American.

Step 4 in detail: place simple shapes to show where each part sits and what it touches, following the source's text and figures where they say where a part is. The page says the model is a diagram, not to scale. A part sealed inside another fails step 6. Give it an `explode` offset, open the part around it, or rely on the bottom or top view.

Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive`. Screenshots and the shots folder are working files. Leave them in an underscore folder or delete them, never in the topic folder.

With no Chrome or Edge on the computer, `trainer_check.py` exits 3. Say plainly that the page was not opened, tested, or reviewed by eye. Never claim a check that did not run.

## Rules

- The source is the only authority. A part name is the source's term. A function line uses only words the quote carries. Never fill a gap from general knowledge. List it under gaps.
- When two sources disagree, the user's own organization's document wins, then the newer one (standard 2). Put the other name and both locators in the part's `note`.
- The page loads nothing at run time. Never add a script, style, font, or image from the network. Neither a request nor an override changes this. Say so once if the user asks for a library. The built in renderer stays.
- Every part must be drawn, clickable alone, and findable with all parts shown. `trainer_check.py` enforces it.
- The quiz asks only about parts on the list. Every answer shows the right part, what it does, and the source line. During a find question the parts list shows numbered parts with the names hidden, and focusing a number lights that part on the model. During a group question the group names are hidden.
- Build only the trainer asked for (standard 4). No printed handout, flash cards, or study guide unless asked. Offer `print-card` or `study-guide` in one line.
- Labeling: when the rules file says `Label assisted work: yes`, pass `--label`. "Ask me each time" means ask before each product, and the answer covers that product only.
- In the reply: the file path, the part count, the gaps, and how to open it (double click the file).

## What the visual review blocks

Blocking: the model not visible or cut off in the desktop shot, a part card or quiz question whose text overflows or overlaps, controls that run off the phone width shot, unreadable text, a highlight that cannot be told from the part colors. Not blocking: a preference about colors, shape detail, or camera angle. Fix blocking findings and rebuild. Report the rest once and stop.

## Scripts

- `scripts/parts_check.py`: the part list gate. `--stage list` before modeling, `--table` prints the list for the user.
- `scripts/build_trainer.py`: the spec and `engine.html` to one offline HTML file. Refuses a spec that fails the gate.
- `scripts/trainer_check.py`: static checks, the gate again, a field by field match of the page against the spec (a stale page fails), the page's own self test in a headless browser (real pointer clicks, every part findable, a selected part visible through others, a quiz round), and six screenshots.
- `scripts/engine.html`: the page template and renderer. It carries no content. Never edit it for one product.

Dependencies: the standard library. A Chrome or Edge browser for the check and the screenshots.

## Sources

- Mayer, R. E., Mathias, A., and Wetzell, K. (2002). Fostering understanding of multimedia messages through pre-training. Journal of Experimental Psychology: Applied, 8(3).
- Mayer, R. E. Multimedia Learning. Cambridge University Press.
- Roediger, H. L., and Karpicke, J. D. (2006). Test-enhanced learning. Psychological Science, 17(3).
- Butler, A. C., and Roediger, H. L. (2008). Feedback enhances the positive effects and reduces the negative effects of multiple-choice testing. Memory and Cognition, 36(3).
- Garg, A. X., Norman, G., and Sperotable, L. (2001). How medical students learn spatial anatomy. The Lancet, 357.
- Yammine, K., and Violato, C. (2015). Anatomical Sciences Education, 8(6).
- W3C. WCAG 2.2. W3C. Content Security Policy Level 3.
