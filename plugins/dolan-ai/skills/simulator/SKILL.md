---
name: simulator
description: >
  Builds a single offline HTML practice simulator of an everyday device with a screen and keypad (a
  thermostat, a microwave, a kiosk, a copier) from a screen map the user supplies or confirms: screens,
  keys, and transitions from their own photos or the device manual. Guided mode walks each documented task
  in the source's words with the next key highlighted. Free mode lets the user explore. A headless autopilot
  drives every path and every key on every screen and fails on a dead end, an unreachable screen, or a
  screen not in the map. Never invents a screen or menu. Use when the user says "simulator", "practice
  programming my", "make a pretend version of the screen", "walk me through the menus", or "screen map".
metadata:
  version: "0.2.0"
---

# Simulator

The product is one HTML file that behaves like the device's screen and keypad for the tasks the user documented, and nothing more. It fails in four ways: a screen or menu that the source never showed, a key that goes somewhere the device does not, a screen the user can reach and never leave, or a page that passed its own self test while it differs from the user's map.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: the map and its source are the only authority.

## Your own material (read first, every time)

1. `Overrides/simulator.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/simulator/`, if it has files. The user's approved simulators and maps come before anything here, for form only.
3. INDEX.md: search for an existing simulator or screen map for this device (standard 11).
4. The AI policy line in the rules file, before material from a school or employer goes in (standard 13). A manual the user's employer issued counts.
5. The source: the user's screen photos, the manual captured to a file, or the user's own screen map.

## What the method stands on

`references/standard.md` holds the full standard and what the research changed. In short:

| Finding | Source | What the tool does |
|---|---|---|
| Coverage is all states, all valid transitions, and invalid transitions tried one at a time. The state table shows them. | ISTQB, state transition testing | The map is the state table. The autopilot visits every screen, presses every documented key, and presses every other key to prove it does nothing. |
| Simulations teach in modes: guided practice with a prompt and a highlighted target, then practice alone. | Adobe Captivate, software simulation modes | Guided mode and free mode. |
| Guidance fades as skill grows. | Renkl, Atkinson, and Grosse, 2004 | Guided first, then free on the same map. A wrong key in guided mode is counted and not applied. |
| Keyboard operable, visible focus, targets of 24 by 24 CSS pixels or more. | WCAG 2.2, 2.1.1, 2.4.7, 2.5.8 | Every key is a real button, at least 44 pixels. |

## Before you draft

- No map and no source: ask for one. Photos: one straight on shot per screen, no glare, nothing cropped, and a photo of the keypad. Or the manual's pages for the tasks the user wants. Never build from memory of how such devices usually work, not even a draft.
- Ask which tasks the user wants to practice. Those are the guided paths. Build only those (standard 4).
- `references/screen-map.md` gives the fields and a template.

## Workflow

```
Simulator:
- [ ] 1. Override, exemplars, INDEX.md, AI policy read. Source on disk in the topic folder
- [ ] 2. Write the map in 00 Inbox as "<device> - screen map.json". A map the user supplied is copied there unchanged and stays in its own place: every display line verbatim with its locator, every key as printed, only documented moves
- [ ] 3. python3 <this skill's folder>/scripts/map_check.py "00 Inbox/<device> - screen map.json" --source <source file> --readback
- [ ] 4. Read back to the user: every screen, where each key leads in that screen's words, and each task's steps. Name every line you were unsure of and every move the gate lists as unused. Wait for yes
- [ ] 5. source-fidelity-reviewer agent with the read back output and the source only: every line and every move traces to the source. Write every difference and every gap the user chose to leave into the "notes" of the inbox copy. They show in the page's fidelity notes, opened
- [ ] 6. python3 <this skill's folder>/scripts/build_sim.py "00 Inbox/<device> - screen map.json" --out "00 Inbox" --source <source file> [--label]
- [ ] 7. python3 <this skill's folder>/scripts/autopilot.py "00 Inbox/<device> - simulator.html" --map "00 Inbox/<device> - screen map.json" --source <source file> --png "00 Inbox/_pages" exits 0
- [ ] 8. visual-reviewer agent with the page images in 00 Inbox/_pages. Blocking: screen text cut off or overflowing the display, a key label cut off, sideways scroll at phone width, an unreadable page. Fix in the template's layout, rebuild, and rerun step 7 until SHIP
- [ ] 9. Save both: python3 _build/save_product.py "00 Inbox/<device> - simulator.html" "03 Study/<topic>" --move, and the same for the screen map
- [ ] 10. Copy autopilot.py, sim_lib.py, and map_check.py from <this skill's folder>/scripts/ into the working folder's _build/simulator/. Rerun the autopilot on the saved files from there and give the user that command. These are tools, not products: an update overwrites them
```

Where the working folder has no `_build/save_product.py`, save into `03 Study/<topic>/` after moving any older version to its `_archive`.

### Writing the map (step 2)

- One screen per distinct display. A screen that shows the same words in two places of the menu is two screens only when its keys go to different places.
- Display lines are copied exactly, with the source's capitals, punctuation, and abbreviations. An illegible or glared line is asked about, never guessed.
- A key goes in a screen's `keys` only when the source says what it does there. A key the source is silent on is left out. It does nothing in the page, and the page says so.
- Something that happens without a key (a timer ends, a card is read) is an `events` entry in the source's words.
- Each guided step's `say` is the source's step text verbatim. One source line that takes several presses is one step with several `keys`.
- A screen with no documented way back fails the gate as a dead end. Ask the user how the device leaves it. Never invent a back key or a timeout.
- An entry `hint` appears only when the source prints it. The gate checks it like a display line.
- An interaction the map cannot express (press and hold, two keys at once, a moving cursor, an icon or a blinking segment, a clear key inside an entry) is a question to the user and a line in `notes`. Never invent a key id or a screen to stand in for it.
- A dash the device itself shows is quoted in the map. The build refuses it (standard 9). Ask the user: keep it verbatim, record that in `Overrides/simulator.md`, and build with `--keep-dashes`, or write it as a hyphen. The source check treats them alike.

### When the gate or the autopilot fails

- `map_check.py` names the screen, key, or path. Take each to the user as a question. Fix the map. Never edit the checker or the source file, and never write a source file from the map.
- The source for `--source` is the manual captured to text, or a transcription the user wrote or confirmed line by line. With photos and no such transcription, run without `--source`, say the text check did not run, and have the user confirm every line in the read back.
- `autopilot.py` drives the page with its own driver, never the page's self test, and judges what the page did against the map file. The map's `notes` are left out of the comparison, so the user's own map file passes too. A failure means the page and the map differ. Rebuild from the map. Never edit the HTML by hand and never edit the report.
- No Chrome or Edge: the autopilot exits 2 and says NOT RUN. Tell the user plainly it did not run and the page is unverified. The page's "Run self test" checks only the tasks, the screens reached, and dead ends. It cannot catch a wrong move, a key that should do nothing, or changed text. Never say the autopilot passed.

## Rules

- Never invent a screen, a menu item, a display line, a key, or a move the user's map or source does not give. A gap is a question to the user.
- The page carries only the documented tasks as guided paths. No test mode, quiz, or extra device unless the user asks. A guided step may end on an event: its key is `event:<the event's words>`.
- Values the user types are shown on the entry screen and not carried forward. The fidelity notes say so.
- A note states the difference or the gap and what the map does. It never claims the user confirmed something they did not say in this chat.
- The reply states the device, the screen, transition, and task counts from the gate, the autopilot result line, and the map's notes.
- Label assisted work: when the rules file says `Label assisted work: yes`, pass `--label`. "Ask me each time" means ask before each product, and the answer covers that product only.
- Sharing (standard 6): a simulator built from a manual or photos the user does not own is shared only as the owner allows. What can always be shared is this method and an empty map template.

## Scripts

- `scripts/map_check.py`: the gate, and `--readback` for the user's confirmation.
- `scripts/build_sim.py`: the map to one offline HTML page. Refuses a map that fails the gate.
- `scripts/autopilot.py`: headless Chrome or Edge. Its own driver walks every task, checks the highlighted key before each press, checks a wrong key is refused before every press, then presses every key and its computer keyboard key on every screen, and every key after one entry key, and checks it all against the map file. `--png` writes page images for the visual reviewer.
- `scripts/engine.html`: the page template. `scripts/sim_lib.py`: shared code and finding a browser.

Dependencies: the Python standard library. A Chrome or Edge browser for the autopilot.

## Sources

- ISTQB Certified Tester Foundation Level syllabus, state transition testing.
- Adobe Captivate help, software simulation modes.
- Renkl, A., Atkinson, R. K., and Grosse, C. S. (2004). How fading worked solution steps works: a cognitive load perspective. Instructional Science, 32.
- W3C, Web Content Accessibility Guidelines (WCAG) 2.2.
- Chrome for Developers, Headless Chrome.
