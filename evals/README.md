# Evals

The evaluations for a skill are written before the skill. A change that fails its evals does not ship.

Run everything with `evals/run_all.sh`. Each harness exits 0 when it passes.

| Harness | What it checks |
|---|---|
| `install_check.py` | What the installer and the skill authoring guidance check, then `claude plugin validate --strict` when the CLI is present |
| `standards_check.py` | The thirteen standards, the disclaimer, and the rules file template stay wired together. American spelling. |
| `leak_check.py` | No term from `private/leak_terms.txt` (gitignored, never committed) anywhere in the repo. With `--source <folder>`, every word run the repo shares with that folder, for judgment. |
| `military_check.py` | The military writing module: the leak check's military scope, the coach rule across award, fitrep, and counseling, and where the module is named (disclaimer, start, README, version) |
| `<skill>_check.py` | That skill's deterministic cases |

Layout for a skill's cases:

```
evals/
  <skill-name>/
    cases.json     one object per case: skills, id, query, files, expected_behavior, grader
    inputs/        golden inputs on an everyday subject, never in the skill's own domain (the military
                   writing tools are the exception: their inputs are fictional military records, with
                   labels for the Marine, billets for everyone else, and no real name or identifier)
    private/       gitignored: real inputs for a personal run
```

A case with a `grader` is checked by that script. A case without one is a judgment case, run in a fresh chat
and judged blind. `claude plugin eval` cases can be added under `plugins/dolan-ai/evals/` later. The package
script leaves that folder out.
