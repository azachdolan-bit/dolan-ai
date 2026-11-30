# Dolan AI

Skills, blind reviewers, and a lessons loop for students and working professionals who use Claude: learn from a source, check work before it leaves your hands, write to a standard, and run a working folder that stays in order.

> **Disclaimer.** A personal project. Not a product of Anthropic or of any employer, school, or other organization, and not endorsed by any of them. Provided as is under the Apache License 2.0, without warranty and without liability. Everything it produces is a draft that you verify and are accountable for. No legal, medical, financial, or tax advice. Follow your school's and your employer's policy on AI tools. Read the full [DISCLAIMER](plugins/dolan-ai/DISCLAIMER.md) before you install.

## Status

Under construction. Nothing here is released. The first block holds the foundation:

| Tool | What it does |
|---|---|
| `start` | First run: the disclaimer, a working folder, the rules file, one real task |
| `rules-file` | Writes the rules file Claude reads at the start of every session in your folder |
| `privacy-check` | Green, Yellow, Red before anything goes into a chat or a connected folder |
| `folder-triage` | Sorts a messy folder and installs the folder check, catalog, save command, and path audit |
| `think` | Four tested rules for anything someone signs or submits |
| `qc-gates` | Runs the blind reviewers before a product leaves your hands |

Six reviewer agents ship with it: red team, significance, evidence, source fidelity, visual, and researcher.

## Build and test

`evals/run_all.sh` runs every harness. `scripts/package.sh` builds `dist/dolan-ai.plugin` and refuses when the install check fails.

## License

Apache License 2.0. See [LICENSE](LICENSE).
