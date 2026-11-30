# simulator: evals and the blind test record

`python3 evals/simulator_check.py` runs the graded cases. The autopilot checks run when Chrome or Edge is found.

## The rebuild

The user's earlier product was a device programming simulator built by hand from photos of the real screens and checked by an in-page self test. This skill rebuilds the method on an everyday device. The proof subject is an invented wall thermostat: a four page owner's guide and a twelve screen map with three tasks, written for the test. The eval fixture is an invented countertop microwave.

## Blind test against a no skill baseline

Request, both sides: build a single offline HTML simulator of the thermostat from the user's screen map, with a guided mode and a free mode, and an autopilot that drives every documented key path headless in Chrome and fails on any dead end, unreachable screen, or screen not in the map. A fresh judge saw both products as A and B, ran both autopilots, made broken copies of each, and judged on criteria written before either product was seen: fidelity to the map and guide, autopilot rigor, guided mode, free mode, honesty about gaps, offline and keyboard and phone width.

| Round | Date | Verdict | What changed after it |
|---|---|---|---|
| 1 | 30 Nov 26 | Baseline, about 60 percent. Both faithful, both autopilots caught every planted defect. The baseline drove the page from outside. The skill's autopilot trusted the page's own test code and rejected the user's map once notes were added. | The autopilot now injects its own driver and never runs the page's test code. Notes are left out of the map comparison. A "press" hint per step. Fidelity notes open when the map has notes. Missing files fail with a plain message. |
| 2 | 30 Nov 26 | Skill, 70 percent. It won on guided mode (first try score) and on telling the user where the map and the guide differ (8 to 2). The baseline was a little closer to the map on fidelity (9 to 8). | Fixed what the judge named: a key on the page that is not on the map's keypad now fails, the wrong key test rotates through the keypad before every press, the page shows no builder text, arrow keys answer UP and DOWN, and a note never claims a confirmation the user did not give. |

The fixes after round 2 and after the red team were checked by the harness and not judged blind again.

## Red team, 30 Nov 26

Real and fixed: the source check matched inside words (LOCK in CLOCK) and skipped one character labels, the map could be its own source, the gate's note read as if unused moves were verified, the self test was described as if it were the autopilot, entry hints were unchecked, the keyboard handler ignored a `kbd` key after a click and was never tested, wrong keys were tried only at step starts, entry area text, script network calls, and fidelity notes were never checked, a test hook shipped in every page, and the dash rule deadlocked with verbatim device text. The skill now runs the source-fidelity reviewer on the read back and the visual reviewer on page images.

Open, by standard 4 or for the user to decide: no practice alone mode (a task with no highlight), and transitions are confirmed by the user and the source-fidelity reviewer, not by a script.
