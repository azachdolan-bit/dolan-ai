# The paper-model standard

Chosen 30 Nov 26 under the build rule that each new skill is researched before it is built. Zach asked for the build to run on its own, so this standard was written here for review rather than waiting for an okay.

## What the research changed

The plan's one line was "paper-model: foldable buildings, one piece per building, taped corners." The research kept that method and added four things: a line convention a folder can read without instructions, a scale named from a published series, a printer safe margin taken from printer makers' own tables, and a scale check printed on the sheet. The first blind round added a fifth: matching seam letters.

| Finding | Source | What the tool does |
|---|---|---|
| Fold diagrams use one notation worldwide: a dashed line for a valley fold, a dash dot line for a mountain fold. A solid line is an edge. | Yoshizawa and Randlett notation, as described by Robert J. Lang, Origami Diagramming Conventions | Cut lines print solid. Every fold is a mountain fold with the print outside, so every fold prints dash dot. The sheet's one line key says so. |
| Recommended reduction scales for technical drawings are 1:2, 1:5, 1:10 and their multiples (1:20, 1:50, 1:100, 1:200). Architect's inch scales give 1:48 (a quarter inch to the foot) and 1:96. | ISO 5455, Technical drawings, Scales. Architect's scale tables | Fit picks the largest round scale that fits: a named scale (ISO 5455 metric, the architect's and model series) or any 1:N in steps of 5, never an odd ratio. A stated scale is kept or refused, never changed silently. |
| Printers cannot print to the paper's edge. Makers' tables give about 3 mm (0.12 in) for inkjets and about 4 mm (0.16 in) for lasers on letter paper. 0.25 in is the common safe value. | Epson and Brother printable area specifications | Every stroke stays 0.25 in (6.35 mm) inside the edge. The read back fails a stroke outside it. |
| Patterns printed at home come out at the wrong size when the print dialog scales to fit. Pattern makers print a test square of known size and tell the user to measure it first. | Pattern maker printing guides (sewing pattern publishers) | Every sheet carries a 2 inch (50.8 mm) bar. The reply says to print at actual size (100 percent) with fit to page off and to measure the bar first. |
| Scoring fold lines before folding gives cleaner, straighter folds, more so on heavier card stock. | Paper craft guides | Not printed on the sheet. The sheet carries one line key (what each line means and how seams pair) and no assembly steps. The reply says to score the dash dot lines on card stock. |

| A blind judge preferred a sheet whose taped edges carried matching letters, for a family folding it. | Blind round 1, 30 Nov 26 | Each taped seam carries the same letter on both edges. The pairs come from the three dimensional fold check, never from a hand count. |

## The standard

1. One letter sheet, one piece. The net is the left end, the front wall, and the right end in a row, the roof hinged to the top of the front wall, and the back wall hinged to the far edge of the roof. A flat roof building folds from a cross instead, the roof in the middle with all four walls hinged to its edges, whenever the cross fits, and fit takes the largest scale either layout allows. No glue tabs, flaps, or slots. The corners are taped.
2. Box shaped buildings only: a rectangle footprint with a gable roof (ridge along the length) or a flat roof. Anything else is named as out of reach, and a box shaped stand in is offered.
3. Dimensions come from the user. A missing number is asked for, never guessed. A door or window is drawn only when the user gave it.
4. Scale: fit means the largest round scale (a named scale or 1:N in steps of 5) at which the net fits inside the printer margin. A stated scale that does not fit is refused with the largest scale that does. The net is never shrunk off scale or split across sheets.
5. A part smaller than 10 mm on paper cannot be folded and taped. The gate refuses it.
6. The folded model is checked in three dimensions before anything prints: every cut edge sits on the ground or meets exactly one other cut edge end to end, and every printed face points outward.
7. Lines: cut solid, fold dash dot. Each fold starts and ends on a dash, so the fold's ends are visible.
8. The roof carries only its label and its seam letters. The sheet carries the name, the real dimensions, the scale as 1:N and in plain words (1 in = N ft), one line key, the 2 inch bar, and one letter on both edges of each taped seam, taken from the matched pairs of the fold check in item 6. No numbered assembly steps, no 3D drawing.
9. The PDF is read back: one letter page, every stroke inside the margin, every cut and fold line at the built size, the bar at 50.8 mm. A sheet printed at any other size fails.
10. The page is rendered to an image and the visual reviewer runs until it returns SHIP.
11. When the rules file says to label, the line prints at the foot of the sheet.

## Sources

- Lang, R. J. Origami Diagramming Conventions: A Historical Perspective. https://www.langorigami.com/article/origami-diagramming-conventions
- Yoshizawa and Randlett system, summary. https://en.wikipedia.org/wiki/Yoshizawa%E2%80%93Randlett_system
- ISO 5455:1979, Technical drawings, Scales. Cited by name. https://www.iso.org/standard/11414.html
- LibreCAD documentation, Common drawing scales (architect's scale table). https://docs.librecad.org/en/latest/appx/scales.html
- Epson printable area specifications (example model). https://files.support.epson.com/docid/cpd4/cpd40876/source/specifications/references/wf2630/spex_printable_area_spc_wf2630.html
- Brother unprintable area table (example model). https://support.brother.com/g/s/id/htmldoc/printer/cv_hll3210cw/use/html/GUID-1BBF837B-7708-4FCB-8F03-EBC668571B9F_26.html
- Minerva Patterns, Scale and calibration: printing patterns at true size. https://minervapatterns.com/blog/scale-and-calibration-printing-patterns-at-true-size
- FaveCrafts, How to fold and score paper. https://www.favecrafts.com/Techniques/How-to-Fold-and-Score-Paper
