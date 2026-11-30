---
name: after-action
description: >
  Turns notes from an event, a project, or a product into an after action report the user's group can
  act on (a club's fundraiser, a class project, a workplace team's offsite, a community cleanup): what
  was planned, what happened, what worked and why, what to fix with an owner and a date, in the group's
  own format, with every fix tied to an observation. Use when the user says "AAR for", "after action
  report", "turn these notes into an after action", "lessons from the event", "write up what happened",
  or "capture what we learned". When the report is about a Dolan AI product, it also feeds the user's
  LEARNINGS.md through aar.
metadata:
  version: "0.2.0"
---

# After action report

No single format governs every group. The group's own format does, and most follow the same shape: what was supposed to happen, what happened, why the difference, and what to do about it with a role and a date. A report fails when a fix has no owner, a fix traces to nothing that happened, or an observation carries no fact.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Your own material (read first, every time)

1. `Overrides/after-action.md` in the working folder, if it exists: the group's report format and where reports go (a board, a team lead, a shared folder). The user's way wins. Say in one line what it changed.
2. `Reference/Exemplars/after-action/`, if it has files: the group's own accepted reports, read for form after the facts are confirmed. They come before the plugin's `references/exemplar.md`. Never copy their content.
3. `INDEX.md` (or `python3 _build/make_index.py --find <words>`) for an existing report on this event, or a larger report this one rolls into (standard 11). Search the whole folder only on no hit. When more than one turns up, name each and where it came from, and ask which to use. For a recurring event, find the last report too, and record in What happened whether each of its Improve rows was done.
4. The rules file's AI policy line, before any school or employer material goes into the session (standard 13). Where the policy forbids AI for the task, stop and say so.
5. No other person's name. Roles only ("the sale coordinator," "the second shift lead"), or the working label. Notes that carry names are relabeled by the user before they come into the session (the working label, conventions 1).

## Read next

1. `references/standard.md`: the common shape and what a sustain or improve item must contain.
2. `references/intake.md`: the questions by phase, and the difference between an observation and a complaint.
3. `references/exemplar.md`: a fictional report done right, and a weak one annotated.
4. `references/voice.md`: how observations and fixes are worded.

## Before you draft

1. **Assume it already failed** and write three reasons before you build anything, then check each against the draft.
2. **Ask what a good report of this event would contain that this one does not,** not "what is missing from the outline."
3. **Ask only what changes the product:** where the report goes, whether it rolls into a larger one, and the times, numbers, owners, and dates the notes do not give. Never put a candidate answer inside the question.
4. **Say what you assumed** and mark it in the report. Never write that the rest is covered.

## Workflow

`<this skill's folder>` is the folder holding this SKILL.md. The user's working folder has no `scripts/`.

```
After action:
- [ ] 1. Ask where this report goes and whether it rolls into a larger one. Read an approved exemplar on disk (Reference/Exemplars/after-action/, or the larger report when it rolls up) and take its format. The shape below is a fallback only
- [ ] 2. Frame: the event, dates, group, who reads this report and what they will do with it
- [ ] 3. Build one sample topic in that format and show it: one observation from What happened with the Sustain or Improve row it leads to. Build the rest only after the user accepts it
- [ ] 4. What was planned: the purpose, the timeline, the numbers (people, supplies, hours, budget)
- [ ] 5. What happened, by phase, as dated facts with numbers. The difference from the plan stated as a fact
- [ ] 6. For each difference: why (the cause the group can act on, not the weather), written into the observation ("because one volunteer covered two stations"), and whether the result was better or worse
- [ ] 7. Sustain items: what worked, why, and what would keep it working next time
- [ ] 8. Improve items: what to fix, the specific change, who owns it (role), by when
- [ ] 9. Build the report in 00 Inbox. python3 <this skill's folder>/scripts/after_action_check.py "00 Inbox/<event> after action report.md" [--names <file>] [--allow <kinds>] [--label] exits 0. Fix every warning or name it in the reply. On an exemplar's format, pass its headings: --sections "<planned>,<what happened>,<sustain>,<improve>"
- [ ] 10. A report that goes to a board, a manager, or a teacher goes to the red-team agent, blind, with the report, the notes, and an exemplar if one exists
- [ ] 11. Save: python3 _build/save_product.py "00 Inbox/<event> after action report.md" "<the event's topic folder>" --move. Route it as the override file says
- [ ] 12. Close out: offer to add `closed: <the event's folder>` to `_build/folder_check_allow.txt`. The catalog then lists the event under Closed. Add it on the user's yes
- [ ] 13. When the report is about a Dolan AI product, run `aar` once for each Improve row about that product
```

The event's topic folder is the one the user names. Suggest `02 Projects/<event> (DD Mon YY)/` for an event and `03 Study/<topic>/` for a class project. Never write directly into a topic folder. Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to that folder's `_archive`, and name the path in the reply.

The user writes the names file on their own computer: the people in this event, one per line. It never comes into the session and never goes in the report. The checker reads it locally.

`--allow` releases a blocked kind the event itself is about, such as `--allow substance` for a wine tasting fundraiser or `--allow "money trouble"` for a club paying down its debt. It never releases ID, card, or account numbers or contact details. Health is always allowed for event counts ("no injuries").

## The shape (the fallback when no exemplar exists)

```
# After action report: <event>
Group: <group>   Dates: <dates>   Location: <location>   Prepared by: <role>   Date: <date>

## Planned
<purpose, the timeline, the numbers>

## What happened
### <phase>
- <date or time>: <fact with a number>, <difference from plan, if any>

## Sustain
| Observation | Why it worked | Keep it by |
|---|---|---|

## Improve
| Observation | Fix | Owner (role) | By |
|---|---|---|---|

## Numbers
<the event's counts: people, volunteers, hours, money if known, injuries (none), equipment lost or broken>
```

## Rules

- Observations are facts with a time and a number. "The sign up was a mess" is a complaint. "At 0915 the single cash table had a line of 25, and 7 people left before paying" is an observation.
- Every improve item has a fix, an owner by role, and a date. The checker fails a row without them, an owner such as "TBD" or "everyone," a By with no date, and a fix that is a topic.
- Every Sustain and Improve row traces to an observation in What happened. The checker warns on a row that shares no number and word, or two words, with What happened.
- Nothing about a person's performance, named or by role. Praise goes in a thank you letter and a concern goes to the person privately. The checker warns on common judgments ("was careless," "was great").
- Weather, the venue's rules, and decisions made above the group are causes the group cannot act on. The report names the thing the group can change.
- A finding about a group above the user's (the organizers, the head office, the venue) states the gap, its effect, and the fix in neutral terms ("did not fully address," "it was unclear whether"), never blame, and credits what worked before what did not.
- When the rules file says `Label assisted work: yes`, the report ends with the line "Drafted with AI assistance (Dolan AI). The author owns the words." and the check runs with `--label`. When it says to ask, ask once and use the answer for the whole report.

## Feeding the lessons queue

When the report concerns a Dolan AI product (a guide that came back with corrections, a card that printed wrong, a tool that missed something), run `aar` after the report is saved, once for each Improve row about that product. The row's observation is the Evidence line and its fix the Lesson line. The tool is the skill that built the product. aar asks for the confidence and the destination. Each entry names the product by its label and date. The report itself does not go in the queue.

## Scripts

Both live in `<this skill's folder>/scripts/`.

- `scripts/after_action_check.py <report> [--sections "<planned>,<what happened>,<sustain>,<improve>"] [--names <file>] [--allow <kinds>] [--label]`: the four sections present, observations with a time (2140, 9:40 p.m., March 6) and a number, a number in Planned, Improve rows complete with a fix, an owner by role, and a date, Sustain rows complete, every row traced to an observation, names, judgments, blocked content, dashes, and the label line when asked. With `--sections` it maps an exemplar's own headings, at any heading level, and runs every test on them. Bullet lines are the observations, or paragraphs when the section has no bullets. Exit 1 on a missing section, an incomplete Improve row, a name, blocked content, a dash, or a missing label.
- `scripts/common_checks.py`: the strike list, blocked content, and name checks, shared with `aar`.
