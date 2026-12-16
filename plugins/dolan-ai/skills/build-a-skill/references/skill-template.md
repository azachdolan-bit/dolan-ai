# Skill template

`new_skill.py skill` copies the block below into `<skill-name>/SKILL.md` and fills the name, the title, and the first line. Replace every `TODO:` line. `skill_check.py` fails while one is left.

~~~markdown
---
name: [skill-name]
description: >
  Use when the user says "TODO", "TODO", or "TODO". [What it produces] TODO: in the third person, what
  it makes and from what. 330 characters at most, the quoted phrases included.
metadata:
  version: "0.1.0"
---

# [Skill Title]

[What it produces]

## Security
- No other person's name, ID numbers, account numbers, phone number, address, or health details in the output. Use <PERSON>.
- Stop if the input is marked confidential. Ask before using material that belongs to an employer or a school.
- Draft only. Never send or post.

## Input
- TODO: where the input comes from (a file in the working folder, notes the user pastes, a connector)
- TODO: what to do when it is missing (ask once, or use the newest file)

## Sequence
1. TODO: first step
2. TODO: second step
3. TODO: third step

## Output
- Format: TODO (bullets, a table, sections named ...)
- Length: TODO (a number of words or pages, as the user said it)
- Tone: TODO (match the rules file, brief and plain)
- Save as: TODO (`<Name> (DD Mon YY).md` in the topic folder)
- When the rules file says `Label assisted work: yes`, the product carries "Drafted with AI assistance. The author owns the words." under its title.

## Never
- TODO: the rule the baseline broke
- Never invent a number, a name, or a date the input does not carry.
~~~

## Rules for filling it

- Name: kebab case, two or three words, the same as the folder. No Dolan AI skill and no skill already installed uses it.
- Description: opens with "Use when the user says" and three or four trigger phrases in the user's own words, then one sentence in the third person on what it makes. 330 characters at most. Claude drops descriptions when the list of skills runs long, so the words the user says come first. No phrase belongs to a Dolan AI skill or to another skill the user has.
- It works on its own. Every step is in this file or its references. It names no Dolan AI skill and reads none of its folders or files. A line about the rules file begins with "When the rules file says", so the skill still runs without one.
- Body: instructions to Claude, imperative, 400 words at most. Longer detail goes in a reference. Sequence, output shape, rules. No explanation of why.
- Every line answers a miss the baseline recorded. A line no case needs comes out, except the template's own Security, label, and "Never invent" lines.
- The Security block stays. Remove a line only when the task is purely personal and the user says so.
- An example output from the user goes in `references/example.md`, and the Output section says to match it.
- A written standard the output must meet (an employer's report format, a style guide) goes in `references/standard.md`, verbatim from the user's Reference folder (standard 5), with the file it came from.
- Every reference is linked from SKILL.md, never from another reference.
