---
name: rules-file
description: >
  Use when the user says "remember how I", "build my rules file", "set up my rules", "update my rules", or
  "personalize Claude". Interviews the user and writes CLAUDE.md at the top of the working folder: how
  they want drafts, what Claude must never do, and their AI policy.
metadata:
  version: "0.2.0"
---

# Rules file builder

Interview the user and produce a rules file they save at the top of their working folder. Load `references/template.md` for the file shape. Read `references/example.md` only after the interview is done, for form. Its content belongs to someone else and is never copied.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Say this once

A rules file takes ten minutes and pays back on every task after it. Claude reads it at the start of every session in that folder, so you never explain your work, your tone, or your never list twice. Every question is optional. Skip anything you would rather not record. The file lives on your computer. A thin file still works, and anything you leave out is asked for when a task needs it.

## Pick a depth first

Offer three, and accept the answer without argument:

| Depth | Records | Good for |
|---|---|---|
| **Light** | how you want drafts written, what Claude must never do, your AI policy | anyone who wants the behavior without the biography |
| **Standard** | Light, plus your role, your weekly work, how your reader likes things | most users |
| **Full** | Standard, plus the identity block (the exact lines that print on a document you sign) | anyone who will draft letters with the plugin |

A user can move up later by running this skill again. It updates the file in place.

## Interview

One question at a time. Keep each to a line. Accept short answers and do not ask for more than they give. If they say "skip," write the field as `not recorded` and move on. Never fill a skipped field from context, an email signature, or an earlier document. A value they did not give is a value they did not give.

Light asks 4, 5, 6, and 8. Standard and Full ask 1 to 8. Full adds 9. Any depth asks 10 when the Modules line includes build apps.

1. **Who are you?** Role (student, job title, or both), field or subject, and organization or school. Any part may be left out.
2. **Your work, in your words.** Two lines: what you are responsible for, and what a normal week looks like. Written by the user, never guessed from a title.
3. **What do you handle every week?** Three to six items, verbs first: "study for two lab quizzes, draft the shelving rota."
4. **Which of these do you need?** Read the list and take every yes: learn (study guides, quizzes, captures), check (reviews before you send), write (letters, memos, procedures, talks), run my folder (save, find, lessons), build (trainers, simulators, paper models, maps, and training games), build apps (phone apps and study apps), military writing (awards, fitness reports, counseling, naval letters). Record the yes list as the Modules line. `start` and `week-ahead` read it.
5. **How do you want drafts written?** Offer: direct and brief, formal, conversational. Ask about length and words to avoid.
6. **What should Claude never do?** Seed with: never send anything without showing the draft. Never invent a source or a number. Never put other people's names or personal details in anything that leaves the folder. Never write a graded assignment for me.
7. **Who reads your work and how do they like it?** A manager, teacher, or client. A name is optional. The format is what matters: answer first, bullets, one page.
8. **AI policy.** Say once: "Your school, employer, or command may have a policy on AI tools. Dolan AI follows it but cannot know it." Then ask, one at a time:
   - Which policy applies, and is a copy in your Reference folder? Record the name and the path, or `not recorded, ask me before a product that leaves this folder`.
   - With the military writing module: does that policy allow AI help on awards, fitness reports, and counseling records? Record yes, no, or not stated on the same line. The award, fitrep, and counseling tools stop on no.
   - Label assisted work: yes, no, or ask me each time? Record it on the `Label assisted work:` line. Standard 13 reads it.
9. **Identity** (Full only). Say once: "These are the lines that print on a document you sign. Copy them from one you have already signed if you have one. Skip any you would rather give at draft time." Then ask, one at a time: name as it prints, title and organization, signature block, contact line (phone, email, both, or neither), and the return address for a letter without letterhead.
10. **App work** (build apps only). Ask, one at a time, and write the answers in the "How I want app work done" section: do you want a written plan and your OK before any code; which model plans and which builds, if you have a preference; which two phone sizes for before and after screenshots; and what never happens without your word (offer: a merge, a change to the live database, AI over personal data, calling something live without checking). Write it as its own section, `## How I want app work done`, just above Never, one line each for Plan, Models, Screenshots, and Never without my word. With no build apps module, leave the section out.

Also record the working label for other people. Say once: other people never appear by name in this folder or in a session. The tools use a label, `<PERSON>` unless you prefer another, and the name goes in at the last step on your own computer.

## Write the file

Fill the template with their answers. Rules for the output:

- Keep it under 150 lines. Long rules files get ignored.
- Every line is a fact or an instruction, not a paragraph.
- The Security block is mandatory and comes first. Never remove or soften it. It protects other people's data and confidential material. It does not forbid the user's own name on their own documents.
- The Dolan AI standards block comes second, copied from the template with its `Dolan AI standards:` version line, which must match `STANDARDS.md`. The user may strike any numbered line. Write a struck line as `- struck: <number>` so a later update never adds it back.
- The Folder discipline block comes third, copied from the template at every depth, Light included. The user may strike any line. If `_build/folder_check.py` is not in the folder, copy it, `make_index.py`, `path_audit.py`, and `save_product.py` from `<this skill's folder>/../folder-triage/scripts/`.
- Skipped fields are written as `not recorded (ask me at draft time)` so a later session asks instead of guessing.
- End with the Canary section, filled with today's date, the plugin version from `.claude-plugin/plugin.json` at the root of this plugin, and the file's path. Every edit to the file, by this skill or any other tool, bumps the Updated line and the Canary line.
- Save as `CLAUDE.md` in the root of the connected folder. With no folder connected, deliver the file and say where to put it: the top of the folder they will work from.
- If the folder already has a CLAUDE.md, update only the sections the interview touched and leave the rest as it was. Show the diff. Before any edit to the rules file, run `python3 <this skill's folder>/scripts/archive_rules.py <rules file>` (standard 1). It copies the current file to `_archive/CLAUDE (rules DD Mon YY).md` in the same folder, the date always written as DD Mon YY whatever form the Updated line holds. Never name the copy by hand. This covers the acknowledgment line, the standards block, and the Updated and Canary bumps. `save_product.py` refuses the folder root, so this copy is made directly.

## After writing

Run one real task with the file active so they see the difference. Suggest: "Draft a one paragraph update to my manager on [topic]." Point out where the rules file changed the output.

Remind them: update it when the role changes, not before. The identity block can be added at any time by running this skill again and saying "add my signature block."

## Privacy rules

- Depth is the user's call. Do not sell Full. Say what it unlocks and stop.
- Never record a field the user skipped, even if the value is visible elsewhere in the session.
- The rules file is the only place personal identity lives. Skills copy from it. They never store it.
- Never write anything marked confidential, or anything about another person, into the file.
