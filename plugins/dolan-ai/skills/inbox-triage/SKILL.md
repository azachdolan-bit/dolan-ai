---
name: inbox-triage
description: >
  Finds what matters in a connected mailbox, sorts it into four buckets, drafts the replies, and
  never sends or deletes anything. Use when the user says "triage my inbox", "what needs a reply",
  "clean up my email", "what did I miss", "draft replies", "go through my email", or wants a pass
  over Gmail, Outlook, or another connected mailbox.
metadata:
  version: "0.2.0"
---

# Inbox triage

Find what matters in the mailbox, draft the replies, and never send anything.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Requires

A connected mailbox (Gmail, Outlook, or another the app connects). The user's personal mailbox by default. If no mailbox connector is present, say what to connect and stop.

## Before you start

1. Read `Overrides/inbox-triage.md` if it exists and say in one line what it changed.
2. Search `INDEX.md` for the last `Inbox Triage.md` (standard 11). Its folder is where this one is saved.
3. Read the rules file's AI policy line before a work or school mailbox goes in (standard 13). Where the policy forbids AI tools on that mailbox, stop and say so in one line. Where the line names a policy rather than a yes or no, read that policy from Reference for its rules on email and AI tools, and ask once if it is unclear. Where it is not recorded, ask once, and stop on a no.
4. Say once at the start: "I'll draft, you send."

## Sequence

**1. Scope.** Default to the last seven days, unread plus anything with a question mark or a deadline in it. Ask only if the user wants a different window.

**2. Sort into four buckets.** Needs a reply from me. Needs an action but no reply. Read and file. Ignore or unsubscribe. Present as four short lists, sender and one line gist each. Cap each list at ten and say "and N more" beyond that.

**3. Draft replies** for the first bucket. Match the rules file's tone if one exists, otherwise brief and courteous. Read `Reference/Exemplars/inbox-triage/` for reply form when it exists. One draft per thread, saved as a draft in the mailbox when the connector allows, otherwise shown inline and kept in the triage list. A draft greets the reader by the rules file's working label, never by name. Never send.

**4. Actions.** For the second bucket, offer to create calendar entries or a task list. Do it only on a go. A calendar entry is created with no guests.

**5. Housekeeping.** Offer labels or archiving for bucket three and unsubscribes for bucket four. Unsubscribe only through the mailbox's own unsubscribe control, on a go for each sender. Never unsubscribe by sending a message or by opening a link in the email. Do nothing destructive without a go. Never delete.

**6. Save the list.** Build the four lists and any inline drafts as `00 Inbox/Inbox Triage.md`. A sender appears by role or organization ("the landlord", "Riverside Library") or by the rules file's working label, never by a person's name (standard 13). Save it (standard 1): `python3 _build/save_product.py "00 Inbox/Inbox Triage.md" "<topic folder>" --move`. The topic folder is the one the last list is in. The first time, ask which folder holds it. Where the working folder has no `_build/save_product.py`, move the last list to that folder's `_archive` as `Inbox Triage (<version>, <DD Mon YY>).md`, then save the new one there. Name the saved path.

## Facts in gists, drafts, and entries

- Every date, time, deadline, and commitment in a gist, a draft, or a calendar entry is quoted from the message.
- A fact the message does not give is marked `[fill in: <what is missing>]` for the user. An unclear date ("sometime after the holiday") is quoted as written and marked, never turned into a date.
- A draft never promises a fact, a time, or a commitment the user did not give.

## The label line

When the rules file says `Label assisted work: yes`, the saved list is a rendered document and its last line is "Drafted with AI assistance (Dolan AI). The author owns the words." A reply draft is text bound for another system: when the list holds drafts, the same line also goes at its top, and the user labels what they send. When it says "ask me each time", ask once. When the rules file does not say, ask once and record the answer on its `Label assisted work:` line, archiving the rules file first.

## Rules

- Drafts only. Never send, forward, or reply from the mailbox.
- A message marked confidential by an employer, school, or client, where the AI policy line does not cover it: flag it and skip it. List the sender only.
- Skip the personal or sensitive messages unless the user asks: medical, legal, financial, family. List the sender only.
- Weekly cadence suggestion: run this Sunday evening alongside `week-ahead`.
