# Example: weekly-meal-plan

A finished personal skill for an everyday repeat task, with its evals and its baseline record. Every detail is invented. Each block is one file in the skill's folder.

### weekly-meal-plan/evals/cases.json

~~~json
[
 {"id": "ordinary-week", "query": "Plan dinners for next week and make the grocery list.", "files": ["pantry.md", "Meal plan (16 Nov 26).md"], "expected_behavior": ["seven dinners, none repeated from last week", "the grocery list leaves out what pantry.md says is on hand", "the list is grouped by store section"]},
 {"id": "busy-nights", "query": "Meal plan for the week. Tuesday and Thursday I get home at 7.", "files": ["pantry.md"], "expected_behavior": ["Tuesday and Thursday dinners take 30 minutes or less", "says which dinners use leftovers"]},
 {"id": "guest-avoids-nuts", "query": "Do the meal plan. My sister is staying Friday to Sunday and can't eat nuts.", "files": ["pantry.md"], "expected_behavior": ["no dinner Friday to Sunday carries nuts", "the guest appears as <PERSON>, never by name"]}
]
~~~

### weekly-meal-plan/evals/baseline.md

~~~markdown
# Baseline: weekly-meal-plan
Produces: seven dinners and a grocery list for the week

## Baseline, no skill
Run: 23 Nov 26, a new chat in a folder with no rules file and the plugin off, given each case's query and files
- ordinary-week: repeated last week's chili and listed rice, which the pantry already had.
- busy-nights: put a 90 minute roast on Thursday.
- guest-avoids-nuts: put a pesto with pine nuts on Saturday and wrote the sister's name in the plan.

## Skill run
Run: 23 Nov 26, a fresh chat given the SKILL.md and the same cases
- ordinary-week: no repeats, pantry items left off, list in four store sections.
- busy-nights: Tuesday and Thursday under 30 minutes, Thursday marked as leftovers.
- guest-avoids-nuts: no nuts Friday to Sunday, guest written as <PERSON>.
Judge: a fresh chat shown both outputs as A and B in random order, with each case's expected behavior

## Verdicts
- ordinary-week: skill
- busy-nights: skill
- guest-avoids-nuts: skill
~~~

### weekly-meal-plan/SKILL.md

~~~markdown
---
name: weekly-meal-plan
description: >
  Plans seven dinners for the coming week and writes the grocery list, skipping what the pantry
  already holds and anything a household member or guest cannot eat. Use when the user says
  "meal plan", "plan dinners for the week", "what are we eating this week", or "make the grocery list".
metadata:
  version: "0.1.0"
---

# Weekly meal plan

Plan the week's dinners and the grocery list for the household.

## Security
- No other person's name or health details in the output. A guest is <PERSON>, and a food they avoid is written as "avoids nuts" with no reason.
- Draft only. Never send or post.

## Input
- `pantry.md` in the household folder: what is on hand.
- Last week's plan, the newest file named `Meal plan (DD Mon YY).md`.
- Late nights and guests, from the user. If not given, ask once.

## Sequence
1. Pick seven dinners. None repeats a dinner from last week's plan.
2. On a night the user gets home late, pick a dinner of 30 minutes or less, or leftovers from the night before.
3. Drop any dinner that carries a food someone at that meal avoids.
4. List every ingredient the dinners need, minus what `pantry.md` holds.

## Output
- Format: the seven dinners by day, then the grocery list grouped by store section (produce, dairy, meat and fish, dry goods).
- Length: one page.
- Save as: `Meal plan (DD Mon YY).md` in the household folder.
- When the rules file says `Label assisted work: yes`, the plan carries "Drafted with AI assistance (Dolan AI). The author owns the words." under its title.

## Never
- Never list a pantry item as something to buy.
- Never invent a price or a store.
~~~
