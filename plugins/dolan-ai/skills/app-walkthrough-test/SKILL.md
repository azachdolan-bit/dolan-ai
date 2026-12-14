---
name: app-walkthrough-test
description: >
  Tests a phone app the way real people would use it, review only: a page pass that asks what each part is buying,
  persona walkthroughs by about ten kinds of user, a simulated period of daily use on a throwaway copy, a browser
  play-through of every screen at phone size in light and dark, and a replay after fixes that marks each finding
  closed, still open, or new. Every finding names its screen, carries a picture, and is graded seen, missing, or
  reasoned, in one findings file a script checks; nothing in the app changes until the user picks the fixes. Use when
  the user says "test my app", "walk through it as a user", "is it ready for other people", "where will people get
  stuck", "simulate a year of use", "did the fixes work", or "review this app".
metadata:
  version: "0.1.0"
---

# App walkthrough test

Unit tests prove the math. These checks find what a person trips on. They fail in four ways: testing the live app or live data, a finding nobody can see or check, a score or rating invented in place of what was seen, and a fix called confirmed before anyone ran it again. All of them are review only: nothing in the app or its data changes until the user approves the fixes, and then the fixes go through `app-build`.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs every finding: report what was seen, never fill a gap. Standard 13 governs the cast: invented people and sample data only.

## Your own material (read first, every time)

1. `Overrides/app-walkthrough-test.md` in the working folder, if it exists: the user's way wins. Say in one line what it changed.
2. The app repository's `CLAUDE.md`: the layout notes with the user's dated words are the standard the walkthrough reads against.
3. `INDEX.md` for an earlier findings file on this app (standard 11). A replay starts from it.
4. `Overrides/app-design.md`, for the phone sizes and the look the screens are judged against.

## Pick the check

| The user says | Run |
|---|---|
| A page feels dense or confusing | Page pass |
| Where do people get stuck, is it ready for others | Persona walkthrough |
| Will this hold up over months | Simulated use |
| Does every screen still work | Play-through |
| Did the fixes work | Replay |

Start with the smallest check that answers the question. Say the expected usage cost before a long run, and get the user's OK on the plan for simulated use.

## Setup for every check

- Run a built copy of the app in demo mode, never the live app or live data. Pin the version (the commit or cache id) and record it in the findings file.
- For an empty app or changed data, use a throwaway copy outside the repository. Never commit a test patch.
- Drive it in a real browser at two phone sizes. Use `app-design`'s `screens.mjs` for the shots and the counts. Save shots in an underscore folder of the topic folder.
- A feature that needs a paid key cannot be tested in demo mode. Say so, and ask before using a test key.

## Page pass

1. Shoot the page at both phones, first screenful and full page.
2. Measure it with `screens.mjs`: screenfuls tall, numbers on the first screen, actions.
3. For each part ask "what is this buying us?" Keep it, move it one tap away, or cut it.
4. Propose three to five fixes, each with a before shot and a sketch of the after. On approval, one small pull request per page.

## Persona walkthrough

1. Agree the cast with the user: about ten kinds of user. Half are the people the user has in mind. Half are invented to cover what the user would not think of: the person who glances for twenty seconds a week, someone who links nothing, someone with uneven income or time, reading glasses and big thumbs, someone wary of AI.
2. Give each one a goal and walk it through the app screen by screen. Record where they stop, guess, or misread.
3. Note concrete bugs on the way: two screens that disagree, a label that does not match its number, text that names a real person or a specific company.
4. Write the findings file, then rank about eight fixes by how much friction each removes.

## Simulated use

For what breaks over months, not minutes. Full method in `references/simulated-use.md`. In short: cast sheets, a rulebook with every number, and a sealed list of surprises drawn once from a recorded seed, all written before the run; a pilot of one cast member for two months first; daily data driven through real sessions with the clock moved forward; a no-app twin for each cast member so a finding can be weighed against doing nothing; numbered findings grouped into fix rounds, plainly wrong numbers first.

## Play-through

One browser test per section of the app, kept in the app's repository: read every learn set or page, use every control, make one deliberate mistake, then check saving, reload, restore, and any final step, at phone size in light and dark. Run the whole suite before any merge that touches a shared file. A long suite runs detached in parallel slices (one per section) and is waited on through its log file.

## Replay

After a fix round, run one or two of the same cast again on the new build and spot check the rest. Mark each earlier finding closed, still open, or new. A fix is not confirmed until the replay shows it. `findings_check.py --prior <earlier file>` fails a replay that drops an earlier finding.

## The findings file

One JSON file per check, built in `00 Inbox` and saved through `save_product.py` (standard 1). The format is in `references/simulated-use.md`.

```
Walkthrough:
- [ ] 1. Override, the app's CLAUDE.md, INDEX.md read. Version pinned. Demo mode running
- [ ] 2. The check run, shots saved
- [ ] 3. python3 <this skill's folder>/scripts/findings_check.py "00 Inbox/<app> - <check> findings.json" [--prior <earlier findings>] --table exits 0
- [ ] 4. The report doc: the verdict and the top three problems first, then each finding with its screen, picture, and grade, then the ranked fixes marked for a database change or a decision, then what was not tested and why
- [ ] 5. Save both through save_product.py. Ask which fixes to make. Nothing changes before that
```

The gate fails on a finding with no screen, a grade other than A (seen on screen), B (something missing), or C (reasoned from the model), a grade A finding with no picture on disk, a score, rating, or satisfaction number, a fix rank that repeats, no app version, no not tested list, simulated use with no seed or cast, and a replay that drops or leaves unmarked an earlier finding.

## Gotchas

- Parallel helper runs burn the user's usage fast. About twenty long runs once used up a five hour window in the middle of the night and stopped the work. Keep helpers few, pace a long run across windows, and tell the user the plan.
- Sample data hides real cases. When the user reports something the test missed, add their case to the test data.
- A screenshot of a long page hides the first screenful. Take both.
- Never score satisfaction or invent ratings. Report what was seen.

## Scripts

- `scripts/findings_check.py <findings.json> [--prior <file>] [--table]`: the findings gate. `--table` prints the ranked fixes.

Dependencies: the Python standard library. `app-design`'s `screens.mjs` for shots and counts.

## Sources

- Nielsen Norman Group. "Thinking Aloud: The #1 Usability Tool" and "Personas Make Users Memorable for Product Team Members".
- Klein, G. (2007). Performing a project premortem. Harvard Business Review, 85(9).
- W3C. WCAG 2.2.
