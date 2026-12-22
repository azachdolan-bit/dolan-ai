---
name: build-a-skill
description: >
  Use when the user says "build a skill", "make it a skill", "turn this into a skill", "I do this every
  week", or "automate this prompt". Turns one repeated task into a personal skill the user can install,
  shipped only when it beats Claude without it. Also builds a skill that debrief suggested.
metadata:
  version: "0.5.0"
---

# Build a skill

Turn one repeated task into a skill the user can install. It ships only when it does the task better than Claude without it.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Read first

- `Overrides/build-a-skill.md`, if it is there. Say in one line what it changed. A skill the user already shipped, in `Reference/Exemplars/build-a-skill/`, comes before the plugin's `references/example.md`.
- `INDEX.md` and `02 Projects/My skills` for a skill already built for this task (standard 11), and the skills already installed, so the name and the trigger words clash with none.
- The rules file's AI policy line, before an employer's or a school's material goes into a case (standard 13).
- **The user's past examples of the task.** They answer most of the questions below. A format that `debrief` saved is the first draft of the skill.

## Fit beside Dolan AI

Decide this before any question, by what the task makes and not only by its words. Tell the user which row it is, in one line.

| The task | What to do |
|---|---|
| Dolan AI already does it | Build no skill. Two skills for one task make Claude guess. Offer the user's way as one line in `Overrides/<tool>.md` |
| A different task | Build a complete skill that works on its own |
| It only adds to what a Dolan AI tool makes | It is half a skill. Offer a line in `Overrides/<tool>.md`, or the whole task from start to finish under its own name. `Proposals/` when others would want it too |

A finished skill never depends on Dolan AI. It runs none of its tools and reads none of its files. A tool other Dolan AI users would want is a proposal: `references/plugin-proposal.md`.

## One message of questions

Show what the examples already answer, and ask only for the rest, all at once. One skill, one task. When the user names three tasks, ask which comes first.

1. **What goes in,** and from where.
2. **What comes out:** the parts in order, the fixed words, the length, and who reads it.
3. **Always and never.** What it must ask for when it is missing, and never guess.
4. **What starts it:** three or four phrases in the user's words. A phrase that belongs to a Dolan AI tool is swapped.
5. **Three past times,** when the folder does not hold them, with other people's names as `<PERSON>`.

## Write the skill

- **Sort the examples piece by piece.** For each kind of thing in the past input (a time, a place, a thing to bring, a name, news for a later week), write where it goes in the output or that it stays out. A thing with no rule lands in the wrong part.
- **Copy fixed words exactly,** headings and closing lines included. An example the output must match goes in `references/example.md`.
- **Say what to do when the input is missing, unclear, or does not add up:** no time given, "back at 7", a day that does not match its date. Ask, in one message, before drafting, and only for what the user said it must have. Anything else missing is left out of the output and named under it.
- Instructions only, 400 words at most. The description is 330 characters at most, third person, and opens with the user's words. `references/skill-template.md` has the form and the security lines, which stay.

## Test it

Keep this work out of the chat. Say only the result. `references/testing.md` has the detail.

1. Evals first: `python3 <this skill's folder>/scripts/new_skill.py evals <skill-name> "<what it makes>" --out "00 Inbox"`. Write the three past times into `evals/cases.json`, and make one of them a new input with something missing and something that does not belong.
2. Baseline: run the cases with no skill and record what each missed.
3. `python3 <this skill's folder>/scripts/new_skill.py skill <skill-name> --out "00 Inbox"`, then fill it.
4. Run the same cases with the skill, in a fresh agent or chat, and have a third see both as A and B. Record a verdict per case. It ships only when it loses no case and wins one. Otherwise fix the instructions and run again.
5. `python3 <this skill's folder>/scripts/skill_check.py "00 Inbox/<skill-name>"` exits 0, run from the top of the working folder.
6. `python3 <this skill's folder>/scripts/new_skill.py save <skill-name> --to "02 Projects/My skills"`, or the folder the user names. It makes the folders first, and refuses a skill the check fails. Test files stay in that folder for the next change. Say so in one line.

## Install it

1. `python3 <this skill's folder>/scripts/new_skill.py zip <skill-name> --from "02 Projects/My skills"` writes `00 Inbox/<skill-name>.zip` without the test files. Save it with `python3 _build/save_product.py "00 Inbox/<skill-name>.zip" "02 Projects/My skills" --move`. With no `_build/save_product.py`, move it there by hand, and an older zip goes to `_archive`.
2. Tell the user: in the Claude app, open Customize, then Skills (under Settings in some versions), choose to add or upload a skill, and pick the zip. In Claude Code, copy the folder into `~/.claude/skills/`. Then **start a new chat** and say one of the phrases. An open chat does not see it.

**Reply:** one message, under 300 words. What starts it, one sample of its output, what it asks for and what it leaves out, the install steps, and one or two sentences on the test: how many cases, what it won, whether the run without it saw the same past examples, and what the test cannot prove. A choice you made for the user is one line. A gap you saw in the examples is one question at the end.

Privacy is one line, only when the task's own input is unit, employer, or school material: "Labels such as `<DATE 1>` work in the notes, and `privacy-check` says which details need them."

## When debrief hands you a task

- **A new skill.** This chat is the first case, and it still needs its own run with no skill. What the user corrected is its expected behavior. Write other people as `<PERSON>`, with no health or private details. A request for "this one time" is not a rule, and a rule for everything the user writes belongs in the rules file.
- **A format debrief already saved** in `02 Projects/My skills/<skill-name>/SKILL.md` was never tested. Use it for the answers and as the draft. A folder in `00 Inbox` with an `evals/cases.json` came from an older debrief: keep its case.
- **A change to a skill the user already built.** Copy its folder to `00 Inbox` without `_archive`, make the change, add this chat as a case, and run the test again before saving.
