# Testing a personal skill

`new_skill.py skill` refuses until the cases and the baseline are on disk. `skill_check.py` refuses a skill with no verdict per case, one it lost, or none it won.

## The files

- `evals/cases.json`: three cases or more. The query is in the user's words, and each input file a case names sits in `evals/inputs`.
- `evals/baseline.md`: the run with no skill and what it missed, the run with the skill, a verdict per case (skill, baseline, or tie), and whether Dolan AI was off.
- Every line in the skill answers a miss the baseline recorded. A line no case needs comes out, except the template's own security and label lines.
- These files stay in `02 Projects/My skills` for the next change. The install zip leaves them out.

## The baseline run, and what it can prove

In the user's app, the baseline is a new chat in a working folder with no rules file and the plugin turned off, given each case's query and files. Where that cannot be set up, use the same chat with "answer without using any skill" before each case, and write that on the Run line. The second is not blind: that chat has already seen the interview, the rules file, and the plugin's instructions, so it understates the gap. Either way it is one run per case judged by one reader. A win says the skill helped on these three cases, not that it always will. There is no built-in way to run these evals. These steps are the system.

The skill run is where the skill proves it stands alone. Run it with the plugin turned off when the user's setup allows it. Where it cannot be, write "Dolan AI: on" and the reason in `evals/baseline.md`, and tell the user the skill has not been tested without Dolan AI.

## What the skill authoring best practices require

From Anthropic's skill authoring best practices (platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).

- Name: 64 characters at most, lowercase letters, numbers, and hyphens only, no XML tags, no "anthropic" or "claude".
- Description: non-empty, 1024 characters at most, no XML tags, always in the third person, what the skill does and when to use it.
- SKILL.md body under 500 lines. Concise is key. Add only what Claude does not already have.
- References one level deep, each linked directly from SKILL.md. A table of contents in any reference over 100 lines. Forward slashes in every path.
- Evaluations before extensive documentation, at least three, built from gaps found by running Claude without the skill, with that baseline measured.
- Test with every model the user will run it on (Haiku, Sonnet, Opus).

`skill_check.py` enforces each of these but the model test, plus house rules: the name matches its folder, the description opens with the user's words, quotes two trigger phrases, and stays at 330 characters, the body stays at 400 words, no name or phrase is already taken, nothing needs Dolan AI, no TODO, no em or en dash, and a verdict per case with none lost.
