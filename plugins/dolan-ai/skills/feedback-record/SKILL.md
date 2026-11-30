---
name: feedback-record
description: >
  Writes the record of one feedback conversation a manager had with an employee, from the manager's
  notes, in one of four kinds: expectations, recognition, correction, or follow up. Each observation is
  dated, states what was expected, what happened, its effect on the work, and its source. The record
  carries the employee's response and what was agreed (owners, dates, support offered, a check in day, a
  success condition, the next conversation). It carries no trait word, no health, family, or protected
  content, no promise, and no discipline. It stands on OPM's public guidance on supervisory notes and
  cites Situation, Behavior, Impact by name. Not legal or HR advice. Use when the user says "write up my
  feedback conversation", "document this conversation", "record of my talk with", "put this on record
  for the annual review", "note this for her review", "follow up on the plan", or "expectations
  conversation with my new hire".
metadata:
  version: "0.2.0"
  tier: signed
---

# Feedback record

A feedback record is read later by people who were not there: the manager writing the annual review or a promotion recommendation, a new manager, HR. What holds up is a dated fact with its effect on the work and its source, the employee's own response, and a plan with owners, dates, and a condition that closes it. A character judgment does not hold up. Neither does a report nobody can stand behind, a health detail, or a plan with no date.

The tool writes the record of a conversation. It does not write a performance improvement plan, a written warning, a suspension, or a termination. Those go to HR under the employer's policy. Say so and stop.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs every observation: it comes from the user's notes or a record they name. Standard 13 governs the employee: a label, never a name.

This tool is not legal or HR advice (`DISCLAIMER.md` at the root of this plugin, "Not professional advice"). Where the record lives, who sees it, and how long it is kept are the employer's call.

## Your own material (read first, every time)

1. `Overrides/feedback-record.md` in the working folder, if it exists: the employer's form, its sections, where records go. The user's way wins. Say in one line what it changed.
2. `Reference/Exemplars/feedback-record/`, if it has files. The user's own approved records come before `references/exemplar.md`. Read them for form after the facts are confirmed, never for content.
3. The employer's own policy on performance notes, the review form this feeds, or the employee handbook, from the Reference folder (standard 5). It outranks this tool's standard. Name the difference once. Where none is on disk, say so, write `Policy: not on file` with an open question, and go on.
4. INDEX.md (or `python3 _build/make_index.py --find <words>`): the last record for this employee, and the plan a follow up checks (standard 11). Search the whole folder only on no hit. Underscore folders are not indexed.
5. The rules file's AI policy line, before any notes come in (standard 13). Where the policy forbids AI for the task, stop and say so. Where it does not clearly allow AI for records about employees, ask the user before the notes come in.
6. Before the notes come in, ask the user to put the working label in place of every name and to leave out health, family, leave, and complaint details: "she raised a personal matter" is enough. Notes that arrive with them anyway are used without repeating them, and the reply says what was relabeled.
7. The employee is the working label the rules file records, `<PERSON>` by default. Other people are roles ("the closer," "the desk lead") or a second label (`<PERSON_2>`). The name goes in last, on the user's computer, with `privacy-check/scripts/substitute.py`, where the employer's policy allows it.
8. When a record comes back with edits, or HR or a reviewer reads it differently than expected, tell the user `aar` will capture it.

## What the method stands on

`references/standard.md` holds the numbered standard, what the research changed, and the sources. `references/opm-extract.md` is the verbatim OPM text the tool writes by. In short:

| Finding | Source | What the tool does |
|---|---|---|
| Date the notes. Keep specific examples of good and bad performance. Note how the expectations were expressed and how the employee responded. | OPM, Employee Relations FAQ on supervisory notes (public domain) | Every observation is dated. A correction states the expectation and how the employee knew it. The employee's response is its own section. Recognition is its own kind. |
| Observable behaviors and outcomes, not personal traits. Facts and data, not assumptions or hearsay. Document the attempts to assist. Engage HR. | OPM, Addressing and Resolving Poor Performance Quick Guide, 2025 | Trait words fail. Every observation names its source. The plan records the support offered. Discipline and protected matters go to HR. |
| Situation, Behavior, Impact (SBI) is the Center for Creative Leadership's feedback method, and OPM's 2025 guide names it. | ccl.org. OPM, Measuring Employee Performance Quick Guide, 2025 | Cited by name only. The observation fields are the tool's own: Expected, What happened, Effect, Source. The effect is on the work. |
| Medical, genetic, and protected leave information is kept apart from personnel files. Protected characteristics and complaints are not grounds for employment decisions. | 29 CFR 1630.14(c), 1635.9, 825.500(g). EEOC | None of it goes in the record, and a correction that may touch it waits on HR. |
| Feedback that moves attention from the task to the self lowers performance. | Kluger and DeNisi, 1996 | The record is about the task, never the person. |

## Before you draft

1. **Assume it already failed** and write three reasons before you build anything, in this record's terms: the annual review could not use it because nothing had a date, HR set it aside because it called the employee lazy, the plan never closed because no one knew what done looked like. Then check the draft against each.
2. **Ask only what changes the record,** one question at a time, from `references/intake.md`. Never put a candidate answer inside the question. Which kind, the effect of each observation, and what the employee said are the questions this turns on.
3. **Say what you assumed** and mark it so the record cannot be filed without it being closed. A gap in the text carries `[CONFIRM n]`, and the questions go in one numbered list in the `## Open before filing` section at the end, one line each, which the user deletes once each is closed. Mark only what changes the record: a missing date, a missing source, an expectation the employee may not have known. Where the notes say the manager saw it, or name the record, it is the manager's observation and needs no mark. Six marks at most. Where more gaps remain, ask the user before drafting. Never fill a date, a source, or a cause the notes do not give. Never write that the rest is covered. `../think/scripts/precision_check.py` fails a record that claims it.
4. **Before it is signed:** the `red-team` agent, blind, with the record, `references/standard.md`, and an exemplar.

## Workflow

```
Feedback record:
- [ ] 1. Override, exemplars, the employer's policy from Reference, INDEX.md, AI policy read. One line on what the override changed
- [ ] 2. The kind: expectations, recognition, correction, or follow up. A request for a warning, a performance improvement plan, or a termination stops here: say it goes to HR under the employer's policy. Offer the record of the conversation only once the user says HR has been told or the conversation was not disciplinary
- [ ] 3. HR first (correction and follow up): ask, as a yes or no and without the detail, whether in the last year the employee raised a complaint, took or asked for leave, asked for an accommodation, or told the manager of a health matter or a pregnancy. A yes, or notes that show it, puts an open question at the top of the list: "HR consulted on the matter the employee raised, on <date>". The reply opens by telling the user to talk to HR before filing or acting on the record
- [ ] 4. Sort the notes: each observation, the employee's response, what was agreed. Set aside what stays out (standard.md, item 9) and every trait word, unnamed report, threat, and name
- [ ] 5. Ask, one question at a time from intake.md, only what the notes do not answer: a missing date, an effect, a source, an owner, a check in day
- [ ] 6. Read back the numbered observations, the employee's response, the summary, the agreed actions, and the outcome. The user confirms. Nothing else goes in. Then read the exemplar for shape
- [ ] 7. Draft in 00 Inbox in the sections below
- [ ] 8. python3 <this skill's folder>/scripts/feedback_record_check.py "00 Inbox/<record>.md" [--names <file>] [--working-label "<label>"] [--assisted] exits 0. Fix every failure. Fix every warning or name it in the reply
- [ ] 9. python3 <this skill's folder>/../think/scripts/precision_check.py "00 Inbox/<record>.md" --directive and fix what it finds
- [ ] 10. red-team agent, blind, before it is signed
- [ ] 11. Save: python3 _build/save_product.py "00 Inbox/<record>.md" "<topic folder>" --move
- [ ] 12. The reply: the path, what was left out and why, the open questions, and what the user does next. Before filing, the user closes every open question and runs the checker with --final
```

The topic folder is the one the user names. Suggest `01 Work/Feedback records/`. Name the file for the role and kind with the conversation date, such as `Service mechanic correction (15 Sep 26).md`. Never a name or a label in a file name. Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive`, and name the path in the reply.

The names file is the user's: the people in the notes, one per line, on their own computer. It never comes into the session. The checker reads it locally with `--names` and reports a hit by line number only.

## The record (the saved file)

```
# Feedback record: <PERSON>

## A. Record
Employee: <PERSON>, <role>
Manager: <the user's role>
Present: <others in the room, by role, if any>
Conversation: <Month D, YYYY>, <where>, <how long>
Written: <Month D, YYYY>
Kind: <expectations | recognition | correction | follow up>
Period covered: <first date> to <last date>
For: <the review this record feeds, when the user names one, such as the annual review in March 2027. Never a decision about pay, status, or employment>
Policy: <the employer's policy or form, by name, or "not on file [CONFIRM 1]">

## B. Role and expectations          (expectations only)
Role:  Expectations: (a list)  Goals: (numbered, each with a date)  Next conversation: <date>

## C. Observations                   (one line each, in date order, each starting with its date)
- <date>, <where or what task>: Expected: <what, and how the employee knew it>. What happened: <behavior or outcome, in the notes' words, with a number>. Effect: <on the work>. Source: <I saw it, reported by a role, or a record>.
  Good work discussed in a correction conversation: - <date>, <where> (good work): What happened: <...>. Effect: <...>. Source: <...>.
  A follow up line: - <date>, item <n> of the <date> plan: Result: <met, partly met, not met>. <the fact>. Source: <...>.

## D. Summary                        (correction and follow up, three sentences at most)
## E. Employee's response
## F. What was agreed
1. <action>. Owner: <the employee or a role>. By: <date, or [CONFIRM n]>.
Support: <what the manager offered, by role>
Check ins: <weekly on a named day, through a date>
Success condition: <what is counted, by when, closes the plan>
Outcome: <one sentence, in terms of the work, on what the success condition serves. Never a new goal>
Next conversation: <date>
Check in log (when there are check ins):
| Check in | Result | Notes |
|---|---|---|
| <each date from the notes, or [CONFIRM n]> | | |
## G. Employee comments  (left for the employee)
## H. Acknowledgment     (signature and date lines, signed outside the tool, on the employer's form where it has one)
Employee: ________  Date: ____
Manager: ________  Date: ____
Copy to employee: <date, or not given>
## Open before filing    (only while questions remain)
1. [CONFIRM 1: <one line>]
```

Recognition and expectations need the next conversation, and each action listed needs an owner and a date. Correction and follow up need every line of F.

## Rules

- Observations, not characterizations. "14 of 31 holds on the shelf at 11:30 a.m. on February 9, 2026, against a 10 a.m. posted time" is an observation. "Slow and careless with holds" is not. A trait in the notes becomes a question for the incident behind it, or it stays out.
- What happened is written in the notes' words. "Saw the line on the camera" is not "watched from 7:15."
- Every observation names its source, as the notes give it. A report from someone named by role stays, attributed: "Source: reported by the weekend lead." A report from someone with no role (a customer, a regular, "someone") stays out unless a record or the manager's own observation backs it. Never write a source the notes do not give. Where the notes state a fact without its source, write "Source: not stated in the notes" and, in a correction, add an open question. The reply says what was left out.
- The effect is on the work: customers, time, money, a coworker's work, a deadline. Not how the manager felt.
- Nothing about health, a condition, a treatment, an accommodation, pregnancy, protected leave, family, money trouble, alcohol or drugs, a protected characteristic, a complaint, an investigation, or union activity. This holds even when the notes carry it and even when it is the reason. The most the record says is "Referred to <the resource the employer's policy names> on <date>." on a line of its own, with nothing more. Where the employee's response gave such a matter as the cause, section E says "<PERSON> raised a personal matter, which is kept out of this record." Where the matter may be the reason for the problem, or may call for leave or an accommodation, the reply tells the user, without repeating the detail, to talk to HR before filing or acting on the record.
- An attendance observation waits on HR where any of its dates may be approved or protected leave.
- No promise and no threat: no "will be promoted," no "will be let go," no raise. The plan states what the manager will do.
- No discipline. A performance improvement plan, a written warning, a suspension, or a termination is outside this tool. Name HR and the employer's policy, and stop.
- Good work is recorded with the same discipline as a correction, so the annual review and a promotion recommendation have dated facts on both sides. No puffery.
- The employee's response is recorded as the employee gave it, attributed, or as "declined to comment." The cause the employee gave is their account, not the manager's finding.
- Dates as Month D, YYYY. No observation is dated after the conversation. A date the notes do not give is asked for or marked `[CONFIRM n]`, never filled in.
- The tone the rules file sets governs. Formal is not cold: complete, courteous sentences.
- When the rules file says `Label assisted work: yes`, the working file carries "Drafted with AI assistance (Dolan AI). The author owns the words." at the top, and the check runs with `--assisted`. "Ask me each time" means ask before each product, and the answer covers that product only.

## Scripts

- `scripts/feedback_record_check.py <record.md> [--names <file>] [--working-label "<label>"] [--assisted] [--final]`: reads the kind from the record, then fails a missing section or field, an observation that does not start with its date or is dated after the conversation, a record written before the conversation, an observation with no source, effect, or expectation (for a correction), hearsay, an effect that names a feeling, a follow up item with no result and fact, a goal or action with no date, a plan without its support, check in day and end date, success condition, outcome, or next conversation, a summary over three sentences, a trait word in sections B to F, blocked content, a referral line that carries detail, a promise, a threat, a discipline step, a For line that names an employment decision, an employee line with no label, a name from the names file (by line number), a courtesy title, a dash, and a line lifted from the exemplar. `--final` fails any open CONFIRM mark. It warns on a motive or a guessed cause, puffery, absolutes, pay words, a possible name, an open source, an unmeasured success condition, open CONFIRM marks, more than six of them, and a policy not on file.
- `../think/scripts/precision_check.py <record.md> --directive`: sentence length, passives with no actor, soft quantifiers, vague deadlines, and coverage claims.

## Sources

- U.S. Office of Personnel Management. Employee Relations FAQ on supervisory notes, and the 2025 quick guides Addressing and Resolving Poor Performance and Measuring Employee Performance. Public domain. https://www.opm.gov/policy-data-oversight/performance-management/performance-management-toolkit/
- Center for Creative Leadership. Situation, Behavior, Impact (SBI). Cited by name only. https://www.ccl.org/articles/leading-effectively-articles/closing-the-gap-between-intent-vs-impact-sbii/
- Kluger, A. N., and DeNisi, A. (1996). The effects of feedback interventions on performance. Psychological Bulletin, 119(2).
- 29 CFR 1630.14(c), 1635.9, and 825.500(g). U.S. Equal Employment Opportunity Commission, Prohibited Employment Policies/Practices. https://www.eeoc.gov/prohibited-employment-policiespractices
