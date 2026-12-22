---
name: build-a-skill
description: >
  Use when the user says "build a skill", "make it a skill", "turn this into a skill", "I do this every
  week", or "automate this prompt". Turns one repeated task into a personal skill the user can install,
  shipped only when it beats Claude without it. Also builds a skill that debrief suggested.
metadata:
  version: "0.4.0"
---

# Build a skill

Interview the user about one repeat task and build a working skill folder for it. No coding. The output is a folder with a `SKILL.md` and its evals that the user installs in their own Claude. Load `references/skill-template.md` for the format and `references/example.md` for a finished one.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Your own material (read first, every time)

1. `Overrides/build-a-skill.md` in the working folder, if it exists. The user's way wins. Say in one line what it changed.
2. `Reference/Exemplars/build-a-skill/` in the working folder, before the plugin's `references/example.md`. A skill the user already shipped beats the example.
3. `INDEX.md` (or `python3 _build/make_index.py --find <words>`) for a skill already built for this task (standard 11). Search the whole folder only on no hit. List the skills already installed, so the new name and trigger words clash with none.
4. The rules file's AI policy line, before an employer's or a school's material goes into a case (standard 13). Where the policy forbids AI for the task, stop and say so.

## Say this once

A skill is a prompt you never have to paste again, with the rules and format already decided. If you have done the same task three times, it should be a skill.

## Fit beside Dolan AI

Decide this before the interview. Compare what the task makes with what each Dolan AI tool makes, by the task and not only by its words.

| The task | What to do |
|---|---|
| Dolan AI already does it | Build no skill. Two skills for one task make Claude guess. Offer the user's way as a preference, one line in `Overrides/<tool>.md`. The Dolan AI tool reads it first, and it does nothing when Dolan AI is off |
| A different task | Build a complete skill that works on its own |
| It only adds to what a Dolan AI tool makes | Never build the addition alone. It is half a skill, and it breaks when Dolan AI is turned off. Offer a preference in `Overrides/<tool>.md`, or a file in `Proposals/` when others would want it too |

When the user wants the second or third row's result without Dolan AI, build the whole task, start to finish, under its own name and its own trigger words.

A finished skill never depends on Dolan AI. It runs none of its tools, reads none of its folders or files, and carries every step itself. Tell the user which row the task fell in and why, in one line. Write a preference line only on the user's yes.

## Interview

One question at a time. Short answers are welcome. One skill, one task. If the user names three tasks, ask which to build first.

1. **What is the task?** One sentence with a verb and an output: "plan the week's dinners and the grocery list," "turn my meeting notes into the Friday update," "sort my plot notes into the garden newsletter."
2. **What goes in?** Where the input comes from: a file in the folder, an email, notes they paste, a calendar. Which folder or connector.
3. **What comes out?** The exact shape. Length, sections, format, file name, where it is saved. Ask for a good one if they have it.
4. **What are the rules?** What it must always do and never do. Seed with the security lines: the working label in place of other people's names, nothing confidential, draft only.
5. **What would you say to trigger it?** Three or four phrases in their words. These go in the description. A phrase that belongs to a Dolan AI tool is swapped for one that names this task.

Then ask for the last three times they did the task: what they started from and what a good result looked like. Other people's names come as `<PERSON>`, or the user strips them on their own computer first. These are the three eval cases.

## Workflow

```
Build a skill:
- [ ] 0. Fit beside Dolan AI: a different task, or stop and offer the preference
- [ ] 1. Interview, five questions, then the last three real instances
- [ ] 2. Evals first: python3 <this skill's folder>/scripts/new_skill.py evals <skill-name> "<what it produces>" --out "00 Inbox". Write the three instances into evals/cases.json, the user's words as the query, and save each input file a case names in evals/inputs
- [ ] 3. Baseline, no skill (below). Record what it missed in evals/baseline.md, and how it was run. Those misses are what the skill is for
- [ ] 4. python3 <this skill's folder>/scripts/new_skill.py skill <skill-name> --out "00 Inbox" (it refuses until steps 2 and 3 are on disk). Write the least instruction that fixes each miss
- [ ] 5. Skill run: a fresh agent or a new chat gets the SKILL.md and the same cases. A third fresh agent or chat sees both outputs as A and B in random order, with each case's expected behavior, and gives a verdict per case: skill, baseline, or tie. Record each under Verdicts, and on the Dolan AI line whether it was off for the skill run
- [ ] 6. A case lost to the baseline, or no case won: revise the instructions and run both again. The skill ships only when it loses no case
- [ ] 7. python3 <this skill's folder>/scripts/skill_check.py "00 Inbox/<skill-name>" exits 0, run from the top of the working folder so it sees the user's other skills. Read every warning
- [ ] 8. Save: python3 <this skill's folder>/scripts/new_skill.py save <skill-name> --to "02 Projects/My skills" (or the folder the user names). It refuses a skill the check fails. It makes the topic folders first, then moves every file through _build/save_product.py --move. Name every path in the reply
- [ ] 9. Install (below)
```

**Saving without the save script.** `new_skill.py save` makes the folders and moves each file itself where the working folder has no `_build/save_product.py`, and an older file of the same name goes to `_archive` in its folder with "(previous, DD Mon YY)" appended.

**Labeling.** The skill file is instructions, not a document, and carries no label. The template puts the rule in the skill's Output section: when the rules file says `Label assisted work: yes`, every product the skill renders carries the label line.

## When debrief hands you a task

`debrief` suggests a skill when a chat shows a task repeats, and runs this tool on the user's yes.

- **A new skill.** The row already answers some of the five questions. Show those answers filled in, ask only for the rest, and ask for the other two times the task was done. This chat is the first case. What the user corrected goes in its expected behavior, and the case still needs its own run with no skill. Write every other person as `<PERSON>` in the case, with no health or private details, because the evals folder goes into the zip.
- **What stays out of it.** A request for "this one time" is not a rule. A rule for everything the user writes belongs in the rules file, and the skill repeats it only when its output needs it to come out right. A fact that can change, such as a meeting place, goes under Input as a default the user's notes can override.
- **A format debrief already saved** in `02 Projects/My skills/<skill-name>/SKILL.md`. It is the first draft of the skill, and it was never tested. Use it for the interview answers and for step 4. A folder already in `00 Inbox` with an `evals/cases.json` came from an older debrief: keep its case and go on from step 2 without running the evals stage again.
- **A change to a skill the user already built.** Copy its folder from `02 Projects/My skills` to `00 Inbox`, leaving out `_archive`. Make the approved change. Add this chat as a new case, with what went wrong as its baseline line. Run steps 5 to 8, then install it again over the older one.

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

## Write the skill

- Every line answers a miss the baseline recorded. A line no case needs comes out.
- Body is instructions to Claude, imperative, 400 words at most. Sequence, output shape, rules. No explanation of why.
- The security block stays. Remove a line only when the task is purely personal and the user says so.
- An example output from the user goes in `references/example.md`, and the skill says to match it.

## Install it

1. Package: python3 <this skill's folder>/scripts/new_skill.py zip <skill-name> --from "02 Projects/My skills". It writes `00 Inbox/<skill-name>.zip` with the skill's folder at the root of the zip.
2. Save it: python3 _build/save_product.py "00 Inbox/<skill-name>.zip" "02 Projects/My skills" --move.
3. The Claude app: upload the zip in the app's skills settings. Claude Code: copy the `<skill-name>` folder into `~/.claude/skills/`.
4. Start a new chat and say one of the trigger phrases. A chat opened before the install does not see it.

## A tool for the plugin itself

When the task is a product with a standard behind it that other Dolan AI users would want (a report an employer prescribes, a form a public agency publishes), do not build it into the plugin. Write `Proposals/<YYYY-MM-DD> <tool>.md` for the user to send on:

- The seven part shape: the standard, exemplars, an intake, the quantification ladder (action, scope, result, comparison, consequence), a voice file, a mechanical check, and a learning hook through `LEARNINGS.md`.
- The standard it would cite, by title, edition, and where the user's copy sits in Reference. A public domain standard can ship as a verbatim extract. A copyrighted one is cited by name only.
- Its evals: three cases or more on an everyday subject outside the tool's own domain, and the baseline record from step 3.

Build it in `00 Inbox` and save it with `python3 _build/save_product.py "00 Inbox/<YYYY-MM-DD> <tool>.md" "Proposals" --move`.

## Common first skills

Offer these if the user is stuck: the week's dinners and grocery list, a household chore chart, a packing list for a trip, a club's monthly newsletter, the watering list for a garden. Dolan AI does none of them.
