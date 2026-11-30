---
name: paper-model
description: >
  Builds a printable foldable paper model of a simple building (a house, a barn, a library, a cottage) from the
  user's own dimensions: one piece on one letter sheet, no glue tabs, corners taped. The scale is the largest
  standard scale that fits, cut and fold lines are drawn by script, the folded model is checked in three
  dimensions to close with every edge matched, and the PDF is read back to prove every panel prints at the
  stated scale inside the printer margin. Use when the user says "paper model", "foldable", "fold up building",
  "papercraft house", "cut out and fold", "model for a map or table", or gives building dimensions to print.
metadata:
  version: "0.2.0"
---

# Paper model

The product is one PDF page that folds into the building. It fails in four ways: a number on the sheet is not the user's, the box does not close when folded, the printer scales the page so the model is off scale, or the sheet looks fine as code and wrong on paper.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 8 governs the scale: never shrink the net off scale or the margins to fit. Use the largest scale that fits, or larger paper.

## Your own material (read first, every time)

1. `Overrides/paper-model.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/paper-model/`, if it has files. The user's approved models come before anything here.
3. INDEX.md: search for an existing model of this building (standard 11).
4. The AI policy line in the rules file, before material from a school or employer goes in (standard 13).
5. The user's dimensions: their message, a plan, a survey, or a listing saved in the folder.

## What the method stands on

`references/standard.md` holds the full standard and what the research changed. In short:

| Finding | Source | What the tool does |
|---|---|---|
| A dashed line is a valley fold, a dash dot line a mountain fold, a solid line an edge. | Yoshizawa and Randlett notation (Lang) | Cut solid. Every fold is a mountain fold, print outside, drawn dash dot. |
| Standard reduction scales: 1:20, 1:50, 1:100, 1:200. Architect's scales: 1:48, 1:96. | ISO 5455. Architect's scale tables | Fit picks the largest round scale that fits (a named scale or any 1:N in steps of 5). A stated scale is kept or refused, never changed. |
| Printers cannot print the last 3 to 4 mm of a letter sheet. | Epson and Brother printable area tables | Every stroke stays 0.25 in inside the edge. |
| Home prints come out off size when the dialog scales to fit. A test square catches it. | Pattern maker printing guides | A 2 inch bar on every sheet. Print at actual size and measure it first. |

## Before you draft

- The method builds box shaped buildings: a rectangle footprint with a gable or a flat roof. For a round tower, a dome, an L shaped plan, or a hip roof, say so and offer a box shaped stand in. Build nothing until the user picks.
- Every dimension is the user's. Ask for a missing length, width, wall height, or ridge height. A roof pitch the user gives (rise per run) converts to a ridge height: wall height plus half the width times rise over run. Show the conversion in the reply.
- Ask for each door and window's face, distance from the left corner, width, height, and sill. Draw only those the user gives. Never add panes, knobs, trim, or wall names.
- One building per sheet. A set of buildings is one spec and one sheet each.

## Workflow

```
Paper model:
- [ ] 1. Override, exemplars, INDEX.md, AI policy read. Every dimension from the user, nothing guessed
- [ ] 2. Spec written to 00 Inbox/<building> - model spec.json (references/spec.md). Scale "fit" unless the user named one. Ask the building's name if the request gives none. With no answer, use the words the request calls it by, such as "Branch Library"
- [ ] 3. python3 <this skill's folder>/scripts/model_check.py "00 Inbox/<building> - model spec.json" [--label] exits 0. Pass --label here whenever step 4 will. A scale that does not fit: offer the largest that does, or larger paper
- [ ] 4. python3 <this skill's folder>/scripts/build_model.py "00 Inbox/<building> - model spec.json" --out "00 Inbox" --png [--label]. The HTML and the page image stay in 00 Inbox as working files and are not saved
- [ ] 5. visual-reviewer agent with the page image in 00 Inbox/_pages/. Fix and rebuild until it returns SHIP on the blocking list below. A fix that changes the user's name or label goes to the user first. After two rebuilds with the same finding, report it and stop
- [ ] 6. Save the PDF to print: python3 _build/save_product.py "00 Inbox/<building> - paper model.pdf" "print/<topic>" --move (add --new the first time that print folder is made). Save the spec beside the project's material: python3 _build/save_product.py "00 Inbox/<building> - model spec.json" "<the project's topic folder>" --move. Print holds only the print ready file
```

The check in step 3 folds the net in three dimensions: every cut edge sits on the ground or meets exactly one other edge end to end, and every printed face points outward. The build in step 4 refuses a spec that fails it, prints the HTML to PDF, and reads the PDF back: one letter page, every stroke inside the 0.25 in margin, every cut and fold line at the built size, the bar at 50.8 mm.

Where the working folder has no `_build/save_product.py`, save into `print/<topic>/` after moving any older version to its `_archive`. With no Chrome or Edge on the computer, the build writes the HTML and says so. The user prints it from a browser at actual size (100 percent), with fit to page off. Never say the PDF was read back or the visual review ran when it did not.

## Rules

- The user's numbers are the only authority. The sheet prints them as given, with the units and the scale.
- One piece, one letter sheet, no tabs, flaps, or slots. The corners are taped. A gable building folds from a strip (the ends hinged to the front wall). A flat roof building folds from a cross (all four walls hinged to the roof) whenever the cross fits at the chosen scale, and fit takes the largest scale either layout allows. The script picks.
- The roof carries its label and nothing else but seam letters. The sheet carries the name, the dimensions, the scale, one line key, the 2 inch bar, and a seam letter on both edges of each taped seam, taken from the fold check's matched pairs. No numbered assembly steps and no 3D drawing on the sheet. `"seam_letters": false` in the spec leaves the letters off.
- Never shrink off scale, never lower the margins, never split the net. Offer the largest scale that fits, or larger paper.
- When the rules file says `Label assisted work: yes`, pass `--label`. "Ask me each time" means ask before each product, and the answer covers that product only. When the rules file does not say, ask once at the first rendered product and record the answer (standard 13).
- In the reply: the scale and the folded size from build_model.py's last lines, print at actual size (100 percent) with fit to page off, measure the 2 inch bar before cutting, card stock folds cleaner when the dash dot lines are scored first.

## What the visual review blocks

Blocking: a line cut off at the page edge, a label or text running off its panel or over a line, two lines of text overlapping, a door or window crossing a fold or cut line, text under 6 point, a roof label upside down for its slope, an unreadable page. Everything else is not blocking, such as a preference about fill shades. Fix blocking findings and rebuild. Report the rest once and stop.

## Scripts

- `scripts/model_check.py`: the gate, with the three dimensional fold check.
- `scripts/build_model.py`: HTML, PDF, the read back, and the page image.
- `scripts/model_lib.py`: units, standard scales, the net, the fold, the sheet layout, the PDF reader, finding a browser.

Dependencies: pypdf for the read back. A Chrome or Edge browser for the PDF and the page image.

## Sources

- Lang, R. J. Origami Diagramming Conventions: A Historical Perspective (the Yoshizawa and Randlett notation).
- ISO 5455, Technical drawings, Scales.
- Epson and Brother printable area specifications.
- Minerva Patterns, Scale and calibration: printing patterns at true size.
