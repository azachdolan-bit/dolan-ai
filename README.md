# Dolan AI

Skills, blind reviewers, and a lessons loop for Marines, students, and working professionals who use Claude: learn from a source, check work before it leaves your hands, write to a standard, coach yourself through awards, fitness reports, and counseling, and run a working folder that stays in order.

> **Disclaimer.** A personal project. Not a product of Anthropic, the Department of War, any military service, or any employer, school, or other organization, and not endorsed by any of them. Provided as is under the Apache License 2.0, without warranty and without liability. Everything it produces is a draft that you verify and are accountable for. No legal, medical, financial, or tax advice. Follow your school's, employer's, or command's policy on AI tools. Read the full [DISCLAIMER](plugins/dolan-ai/DISCLAIMER.md) before you install.

## Tools

Ask for what you need in your own words and Claude picks the tool. Start with `start`.

### Set up and run your folder

| Tool | What it does |
|---|---|
| `start` | First run: the disclaimer, a working folder, the rules file, one real task |
| `rules-file` | Writes the rules file Claude reads at the start of every session in your folder |
| `folder-triage` | Sorts a messy folder and installs the folder check, catalog, save command, and path audit |
| `library` | Keeps your standards, policies, and guides, and answers from the latest edition with the page |
| `week-ahead` | A one screen brief of the coming week from your calendar and folder |
| `inbox-triage` | Sorts a connected mailbox and drafts replies. It never sends or deletes |
| `debrief` | One word at the end of a project: suggests changes to your rules, memory, and own skills |
| `capture-lesson` | Saves one lesson about a tool to your queue, with the evidence. Named `aar` before 0.7.1 |
| `inspect` | Goes through the saved lessons and applies the ones you approve |
| `add-exemplar` | Turns a product your reader approved into a pattern the tools follow |
| `build-a-skill` | Turns a task you repeat into a skill of your own |

### Learn from a source

| Tool | What it does |
|---|---|
| `capture-source` | Turns a lesson, PDF, deck, or photos into complete text on disk |
| `study-guide` | A study guide, walkthrough, condensed handout, or a chat exam that quizzes you |
| `quiz-builder` | Kahoot decks and multiple choice quizzes for a group, with a host key |
| `memorize` | Drills you on what a source expects word for word |
| `drill-builder` | Turns a fresh chat into a role player and coach for something you say out loud |
| `print-card` | Flash cards, cue cards, and reference cards, ready to print |
| `share-method` | Lets a friend build the same study product from their own material, with none of yours in it |

### Check before it leaves your hands

| Tool | What it does |
|---|---|
| `read-order` | Reads an order, a MARADMIN, or a tasker: whether it applies, what you owe and by when, and what conflicts, each with its paragraph quoted. Also works a situation through one order or several and gives the steps |
| `think` | Tests a plan or decision before it is drafted |
| `qc-gates` | Runs the blind reviewers on a finished draft |
| `privacy-check` | Green, Yellow, Red before anything goes into a chat or a connected folder, with a Marine card for CUI, OPSEC, classification, and GenAI.mil |

Six reviewer agents ship with it: red team, significance, evidence, source fidelity, visual, and researcher.

### Write

| Tool | What it does |
|---|---|
| `edit` | Edits your own draft with every change numbered and sourced, or gives a junior's draft comments to fix it by |
| `email` | A short email or Teams message with the ask and the date first, checked against your notes. It drafts, you send |
| `letter` | Business and formal personal letters in block format |
| `memo` | Internal work memos and MCTP 3-30A staff papers: point, talking, position/decision, and information papers |
| `recommendation-letter` | A letter for someone you have observed, every number traced to your notes |
| `thank-you-letter` | Plain, warm thanks for what a person did |
| `feedback-record` | A manager's record of one feedback conversation |
| `procedure` | A procedure a new person can follow alone |
| `risk-assessment` | Hazards, controls, and owners for an event, and the Marine RAW to MCO 5100.29C Volume 2 |
| `after-action` | A report on an event or project: planned, happened, worked, fix |
| `topic-brief` | Researches a topic and writes the brief and a timed script |
| `slide-deck` | Slides to show behind a speaker, built from the script |

### Military writing

The award, fitrep, and counseling tools coach: they ask the questions, explain what the order expects, and edit and check what you wrote. They never write the narrative for you, and no Marine's name, EDIPI, or record detail goes into the chat.

| Tool | What it does |
|---|---|
| `award` | Walks you through a personal award, a Meritorious Mast, or a Certificate of Commendation: intake, level check against the criteria, then edits and checks your Summary of Action and citation |
| `fitrep` | Walks a reporting senior through Sections B, C, and I, or a Marine through their own MROW input, then checks it against MCO 1610.7B |
| `counseling` | Walks a leader through a counseling record to MCO 1500.61: dated incidents, the cost to the unit, and a plan with a mentor and a date |
| `naval-letter` | Drafts, builds, and checks a naval letter, an endorsement, or a memorandum for the record to SECNAV M-5216.5 |
| `loi` | Drafts a letter of instruction, a warning order, a unit order, or a bulletin from your facts, with every gap marked and range safety items folded in |

### Build trainers and models

| Tool | What it does |
|---|---|
| `simulator` | A practice copy of a device with a screen and keypad |
| `object-trainer` | A 3D trainer that names the parts of one object |
| `trainer-game` | A coached, then timed, game for a procedure |
| `paper-model` | A foldable paper model of a simple building |
| `planning-map` | An offline map of a small public place with routes and terrain |

### Build phone apps

For people who build phone apps by describing them to Claude:

| Tool | What it does |
|---|---|
| `app-build` | The plan, approve, build, check, and ship loop: one default setup by need, a merge only at your word, and a check that the live site actually changed |
| `app-design` | One question per screen, large filled buttons, one home for each thing, light and dark, checked by script and in phone screenshots |
| `app-walkthrough-test` | Page pass, persona walkthrough, simulated use, play-through, and replay, review only, with a findings file a script checks |
| `study-app` | An installable offline study game from a captured source: learn cards, hands on and speed drills, credited photos, and review, with every card and answer quoted word for word and verified before the build |

`screens.mjs` and `playtest.mjs` need Node, the `playwright-core` package, and a Chrome or Edge browser.

### One word at the end of a project

Say "debrief" when you finish a chat or a project. Dolan AI sweeps the conversation and suggests what to carry forward, with the exact wording of each change:

| Suggestion | Where it goes |
|---|---|
| How you want Claude to work | Your rules file |
| A fact that stays true, or one that is out of date | Memory |
| A task you repeat | A skill of your own, built and tested with `build-a-skill`, kept beside the plugin. It works on its own and never competes with a Dolan AI tool |
| A lesson about a Dolan AI tool | Your lessons queue, applied by `inspect` |

Reply with the numbers you want. Nothing is written until you approve it.

You do not have to remember it. When a tool delivers its finished product, or when you say you are done, Dolan AI offers the debrief once in that chat. It runs only if you say yes.

## Keeping it up to date

On the Plugins page in Claude, open Add, then Manage marketplaces. The menu beside `dolan-ai` holds Check for updates, which gets the newest version now, and Sync automatically, which is meant to keep it current. Automatic updates do not always arrive. When yours looks old, choose Check for updates, then Update on the Dolan AI plugin page if it is offered.

## Build and test

`evals/run_all.sh` runs every harness. `scripts/package.sh` builds `dist/dolan-ai.plugin` and refuses when the install check fails.

## License

Apache License 2.0. See [LICENSE](LICENSE).
