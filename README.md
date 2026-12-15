# Dolan AI

Skills, blind reviewers, and a lessons loop for students and working professionals who use Claude: learn from a source, check work before it leaves your hands, write to a standard, and run a working folder that stays in order.

> **Disclaimer.** A personal project. Not a product of Anthropic or of any employer, school, or other organization, and not endorsed by any of them. Provided as is under the Apache License 2.0, without warranty and without liability. Everything it produces is a draft that you verify and are accountable for. No legal, medical, financial, or tax advice. Follow your school's and your employer's policy on AI tools. Read the full [DISCLAIMER](plugins/dolan-ai/DISCLAIMER.md) before you install.

## Tools

Start with the foundation:

| Tool | What it does |
|---|---|
| `start` | First run: the disclaimer, a working folder, the rules file, one real task |
| `rules-file` | Writes the rules file Claude reads at the start of every session in your folder |
| `privacy-check` | Green, Yellow, Red before anything goes into a chat or a connected folder |
| `folder-triage` | Sorts a messy folder and installs the folder check, catalog, save command, and path audit |
| `think` | Four tested rules for anything someone signs or submits |
| `qc-gates` | Runs the blind reviewers before a product leaves your hands |

Six reviewer agents ship with it: red team, significance, evidence, source fidelity, visual, and researcher.

### App tools (0.5.0)

For people who build phone apps by describing them to Claude:

| Tool | What it does |
|---|---|
| `app-build` | The plan, approve, build, check, and ship loop: one default setup by need, a merge only at your word, and a check that the live site actually changed |
| `app-design` | One question per screen, large filled buttons, one home for each thing, light and dark, checked by script and in phone screenshots |
| `app-walkthrough-test` | Page pass, persona walkthrough, simulated use, play-through, and replay, review only, with a findings file a script checks |
| `study-app` | An installable offline study game from a captured source: learn cards, hands on and speed drills, credited photos, and review, with every card and answer quoted word for word and verified before the build |

`screens.mjs` and `playtest.mjs` need Node, the `playwright-core` package, and a Chrome or Edge browser.

### One word at the end of a project (0.6.0)

Say "debrief" when you finish a chat or a project. Dolan AI sweeps the conversation and suggests what to carry forward, with the exact wording of each change:

| Suggestion | Where it goes |
|---|---|
| How you want Claude to work | Your rules file |
| A fact that stays true, or one that is out of date | Memory |
| A task you repeat | A skill of your own, built and tested with `build-a-skill`, kept beside the plugin |
| A lesson about a Dolan AI tool | Your lessons queue, applied by `inspect` |

Reply with the numbers you want. Nothing is written until you approve it.

## Build and test

`evals/run_all.sh` runs every harness. `scripts/package.sh` builds `dist/dolan-ai.plugin` and refuses when the install check fails.

## License

Apache License 2.0. See [LICENSE](LICENSE).
