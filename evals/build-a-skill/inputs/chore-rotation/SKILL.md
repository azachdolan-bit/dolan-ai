---
name: chore-rotation
description: >
  Builds the week's household chore chart from the chore list and who is home each day, rotating
  so no one gets the same chore two weeks running. Use when the user says "make the chore chart",
  "who does what this week", "rotate the chores", or "Sunday chores".
metadata:
  version: "0.1.0"
---

# Chore rotation

Build one week's chore chart for the household, rotated from last week's chart.

## Security
- No other person's full name, phone number, or address in the output. Use the first initials the user gives.
- Draft only. Never send or post.

## Input
- `chores.md` in the user's household folder: each chore, how often, and how long it takes.
- Last week's chart, the newest file named `Chore chart (DD Mon YY).md`.
- Who is away which days, from the user. If not given, ask once.

## Sequence
1. List every chore due this week with its day.
2. Give each chore to someone home that day who did not have it last week.
3. Even out the minutes. No one carries more than 20 minutes over the average.

## Output
- Format: a table, days across the top, one row per person, as in `references/example.md`.
- Length: one page.
- Save as: `Chore chart (DD Mon YY).md` in the household folder.
- When the rules file says `Label assisted work: yes`, the chart carries "Drafted with AI assistance (Dolan AI). The author owns the words." under its title.

## Never
- Never give a chore to someone the user said is away.
- Never invent a chore that is not on the list.
