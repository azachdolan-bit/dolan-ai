---
name: week-ahead
description: >
  Produces a one screen brief of the coming week from the user's rules file, working folder, and
  connected calendar, with every event traced to where it was found, then offers to make it a
  scheduled task. Use when the user says "week ahead", "what's my week look like", "brief me on the
  week", "Sunday brief", "schedule a weekly brief", "set up a recurring brief", or
  wants a standing summary of their calendar, classes, shifts, and deadlines.
metadata:
  version: "0.2.0"
---

# Week ahead

Produce a one screen brief of the coming week, then offer to make it a scheduled task so it shows up without being asked.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Standards check (once per brief)

If the connected folder has a rules file, read its `Dolan AI standards:` line and compare it to the version at the top of `STANDARDS.md`. If the line is missing or older, add one line to the brief naming the new standards. On request, show the block the template now carries as a diff against what the rules file has, skipping any line recorded as `- struck: <number>`, and add it only on the user's yes. Say what changed in one line per standard. Never touch any other section of the rules file.

## Before you start

1. Read `Overrides/week-ahead.md` if it exists and say in one line what it changed.
2. Search `INDEX.md` for last week's `Week Ahead.md` and for the user's schedules, syllabi, shift schedules, and project plans (standard 11). Its folder is where this week's brief is saved. Walk the folder only when the catalog has no hit.
3. Read the rules file's AI policy line before any work or school calendar, mailbox, or document goes in (standard 13). Where the policy forbids AI tools on that source, leave it out and say so in one line. Where the line names a policy rather than a yes or no, read that policy from Reference for its rules on calendars, email, and AI tools, and ask once if it is unclear. Where it is not recorded, ask once before reading the source, and leave it out on a no.

## Sources

Read these, in order. Use only what is there.

- **The rules file.** The `Modules I need` line picks the folders to read: learn reads `03 Study`, write and check read `01 Work or School` and `02 Projects`, run my folder adds the file count in `00 Inbox` to Owed. With no Modules line, or one that reads "not recorded", read all three folders and ask once which modules apply. The `What I handle weekly` lines go under Owed.
- **The folders.** Dated items in the files the catalog found: class times, due dates, shifts, meetings, and deadlines.
- **A connected calendar,** if one is connected. The user's personal calendar by default. A work or school calendar only as the AI policy line allows.
- **A connected mailbox,** optional, for Owed. Use the `inbox-triage` first bucket: messages that need a reply from the user this week.
- **What the user pastes.** With no calendar, no dated file, and nothing pasted, ask the user to paste the week or connect a calendar, and stop.

## The event list

Before writing the brief, write `_build/week-ahead/events.md`, one line per event found:

```
- Mon 30 Nov | 9:00 a.m. to 10:15 a.m. | Chemistry lecture | calendar
- Thu 3 Dec | 11:59 p.m. | Lab report due | Chemistry Syllabus.pdf
- Sat 5 Dec | 10:00 a.m. | Soccer game | you said
```

The source is `calendar`, the file name, or `you said`. Never add an event that has no source. A weekly item with no date gets no day and no time. It goes under Owed as written. A gap is named as a gap, never filled with a likely event.

When two sources give one event different times (the calendar and the syllabus), list both lines and flag the conflict under Conflicts and gaps with both times and both sources (standard 2). Do not pick one.

## The brief

Keep it to one screen, in the rules file's tone. The brief is these five headings, in this order, and nothing else:

```
# Week Ahead, 30 Nov to 6 Dec 26

## Bottom line
The one thing this week that matters most, and the first conflict if there is one.

## By day
- Mon 30 Nov: 9:00 a.m. chemistry lecture. Prep: read the lab procedure.
- Tue 1 Dec: ...
(one line per day, Monday through Sunday, each starting with its day: fixed events with times, and the one prep item that day needs)

## Conflicts and gaps
- Overlaps, back to back events with no travel time, source conflicts, and days with nothing scheduled before a deadline.

## Owed
- Messages that need a reply this week, anything the user said they would deliver, and the weekly items.

## Suggested three
1. Three tasks to do first thing Monday.
```

Each By day item names its event in the event list's words. A day with nothing reads "nothing scheduled". If a day is packed, compress: "9:00 a.m. to 5:00 p.m. lecture, lab, and shift, no gaps." Do not list every block.

Use the rules file's time style. With none, write 12 hour times (9:00 a.m.).

## Check, then save

1. Before the first save in the turn, read the rules file's Folder discipline section from disk (standard 1). If the folder is not connected, the first line of the reply is "NOT SAVED to your computer: Week Ahead.md" with where to put it, and nothing further is built until the folder is connected or the user says to continue without it.
2. Build the brief as `00 Inbox/Week Ahead.md`. When the rules file says `Label assisted work: yes`, the last line is "Drafted with AI assistance (Dolan AI). The author owns the words." When it says "ask me each time", ask once. When the rules file does not say, ask once and record the answer on its `Label assisted work:` line, archiving the rules file first.
3. Run `python3 <this skill's folder>/scripts/event_check.py "00 Inbox/Week Ahead.md" _build/week-ahead/events.md`. It fails a By day item that names no event listed for that day, a time that does not start or end the event it sits beside, a Bottom line or Conflicts sentence that matches no event, a By day line with no readable day, an event with no source, a source conflict with no Conflicts line carrying both times, a missing heading, a count other than three under Suggested three, and a brief longer than one screen. It warns on an event the brief left out. Fix every failure and read each warning before delivery.
4. Save it: `python3 _build/save_product.py "00 Inbox/Week Ahead.md" "<topic folder>" --move`. The topic folder is the one last week's brief is in. The first time, ask which folder holds it and suggest `01 Work or School`. Where the working folder has no `_build/save_product.py`, move last week's brief to that folder's `_archive` as `Week Ahead (<version>, <DD Mon YY>).md`, then save the new one there.
5. Present the brief in chat and name the saved path.

Read `Reference/Exemplars/week-ahead/` for form after the events are confirmed. The plugin ships no example brief. An exemplar's events are never copied.

## Make it recurring

After delivering once, ask: "Want this every Sunday at 7 p.m.?" On a yes, create a scheduled task using the app's scheduled task feature with a standalone prompt that reproduces this brief. Write the prompt so it works with no memory of this conversation: the sources and connectors to read, the AI policy limit, the event list, the five headings, the tone, the one screen limit, the event check, and the save folder.

Suggested defaults: Sunday 7 p.m. local for the week ahead, and optionally weekdays at 6 a.m. for a shorter daily version. The daily version covers today only, under three headings:

```
## Bottom line
## By hour
## Owed
```

It is built as `00 Inbox/Day Ahead.md`, checked with `python3 <this skill's folder>/scripts/event_check.py "00 Inbox/Day Ahead.md" _build/week-ahead/events.md --daily "<today, as Mon 30 Nov>"`, and saved with `python3 _build/save_product.py "00 Inbox/Day Ahead.md" "<topic folder>" --move`. It never overwrites `Week Ahead.md`.

Tell the user how to edit or stop it. Advise one scheduled task to start, not several.

## Rules

- Never move or create a calendar event without a go on the exact change.
- A work or school calendar or mailbox goes in only as the AI policy line allows.
- Another person in an event title is written by role or by the working label, never by name (standard 13).
- No event, time, or deadline that is not in a source.
