# Simulator standard

Chosen on 30 Nov 26 while the user was away, for their review.

## What the research found

| Finding | Source | What the tool does |
|---|---|---|
| State transition testing measures coverage at three levels: all states visited, all valid transitions exercised, and invalid transitions tried, one invalid event per test. A state table, not the diagram, is the artifact that shows invalid transitions. | ISTQB Foundation syllabus, state transition testing. TMAP, state transition testing | The screen map is the state table. The autopilot visits every screen (all states), presses every documented key on every screen (all valid transitions), and presses every other key on every screen and fails if the screen moves (invalid transitions). |
| A model is only checkable if every state can be reached and left. Unreachable and trapping states are the defects the technique finds. | ISTQB Foundation syllabus | The gate and the autopilot fail on an unreachable screen and on a dead end, a screen from which no documented key leads back to the start. |
| Software simulations for training run in three modes: show me, try me (guided, a prompt and a highlighted target per step), and test me (no hints). | Adobe Captivate help, software simulation modes. Articulate community practice | Guided mode prompts each step with the source's own words and highlights the next key. Free mode lets the user explore. A test mode was not asked for and is not built (standard 4). |
| Guidance should fade as the learner gains skill. Worked steps first, then the learner does the steps alone. | Renkl, Atkinson, and Grosse, 2004. Atkinson, Renkl, and Merrill, 2003 | Guided mode first, then free mode on the same map. A wrong key in guided mode is counted and not applied, so the learner never builds on an error. The score is steps right on the first try. |
| Every function must work from a keyboard, focus must be visible, and pointer targets must be at least 24 by 24 CSS pixels. | W3C WCAG 2.2, success criteria 2.1.1, 2.4.7, and 2.5.8 | Every key is a real button, reachable by Tab, with a visible focus ring and at least 44 by 48 pixels. Digit keys and any `kbd` key in the map answer the keyboard. |
| Headless Chrome runs a page's scripts and returns the resulting DOM from the command line. | Chrome for Developers, Headless Chrome | The autopilot loads the page in headless Chrome or Edge, lets the page drive itself through its own buttons, and reads the result from the DOM. |

## What the research changed

The user's earlier product was checked by an in-page self test that replayed the guided sequence. That proves the path the author wrote and nothing else. The ISTQB coverage levels added two checks the self test lacked: every key on every screen, including the keys that must do nothing, and a comparison of what the page shows against the map file rather than against the page's own copy. A page whose embedded map drifted from the user's file now fails.

## The standard

1. The screen map is the only authority. Every screen, display line, key, event, and step comes from the user's photos, the user's words, or the manual, with a locator. Nothing is filled from general knowledge of the device.
2. A gap is asked about, never filled. An illegible line, a missing way back, or a key whose effect the source does not give goes to the user as a question naming the screen.
3. The user confirms the read back (`map_check.py --readback`) before the build.
4. Every place the map and the source differ is listed in the map's `notes` and shows in the page's fidelity notes.
5. The gate passes before the build: all screens reachable, no dead end, every key on the keypad, every target in the map, every path replays, and every line found in the source.
6. One offline HTML file. No network, no browser storage. Guided and free modes. A key the map does not document does nothing and says so.
7. The autopilot passes before the file is saved: every path, every screen, every key on every screen, headless, judged against the map file. A failure is fixed in the map or the build, never in the report.
8. Keys are keyboard operable with a visible focus ring and targets of at least 24 by 24 CSS pixels.
9. The page says it is a practice aid built from the user's map, not the device.

## Sources

- ISTQB Certified Tester Foundation Level syllabus, 4.2.4 State transition testing. Study notes: https://magdalenaolak.gitbook.io/istqb-foundation-level/4-test-techniques/4.2-black-box-test-techniques/4.2.4-state-transition-testing
- TMAP, State transition testing: https://www.tmap.net/node/645
- Adobe Captivate help, Create a software simulation project: https://helpx.adobe.com/captivate/how-to/create-your-first-software-simulation.html
- Articulate community, Software simulation (Show / Try / Test): https://community.articulate.com/discussions/articulate-storyline/software-simulation-show-try-test-is-there-another-way
- Renkl, A., Atkinson, R. K., and Grosse, C. S. (2004). How fading worked solution steps works: a cognitive load perspective. Instructional Science, 32, 59 to 82.
- Atkinson, R. K., Renkl, A., and Merrill, M. M. (2003). Transitioning from studying examples to solving problems: effects of self explanation prompts and fading worked out steps. Journal of Educational Psychology, 95(4).
- W3C, Web Content Accessibility Guidelines (WCAG) 2.2: https://www.w3.org/TR/WCAG22/
- Chrome for Developers, Headless Chrome: https://developer.chrome.com/docs/chromium/headless
