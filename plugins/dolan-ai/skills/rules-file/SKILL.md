---
name: rules-file
description: >
  Use when the user says "remember how I", "build my rules file", "set up my rules", "update my rules", or
  "personalize Claude". Interviews the user and writes CLAUDE.md at the top of the working folder: how
  they want drafts, what Claude must never do, and their AI policy.
metadata:
  version: "0.3.0"
---

# Rules file

Ask ten short questions in two messages, then write a one page `CLAUDE.md` that a new chat can follow. The file is the user's answers, in instructions. A long rules file gets ignored.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Ask

Two messages, up to five questions each, numbered so the user can answer in one reply. Say once that any question can be skipped. Leave out what the user already told you.

**First message**
1. What is your job, and what does a normal week look like? What is due each week, to whom, and by when?
2. Who reads your work, and how does each one like it?
3. How should a draft read? Length, what comes first, words you hate, how you write dates and times.
4. What should Claude never do? When a fact is missing, should it ask you, or leave a blank and list it?
5. Is there something you wrote that went over well? Paste a few lines with names out.

**Second message**
6. What is your command's, employer's, or school's policy on AI tools, and is a copy in this folder? Does it cover awards, fitness reports, and counseling?
7. Should work Claude helped with carry a line that says so: yes, no, or ask each time?
8. What label should stand in for other people's names? `<PERSON>` unless you want another.
9. Do you sign letters or memos? If so, the lines as they print: name, title, signature block, contact line.
10. Only for someone who builds apps: do you want a plan before any code, and what never happens without your word?

If something they handle every week could be CUI or name real people (readiness numbers, rosters, movement dates), say so in the second message and add the rule: build it with blanks, and the numbers go in on a government computer.

## Write

Fill `references/template.md`. `references/example.md` shows the form. Never copy its content.

- About 45 lines. Every line is something the user said or a line from the template, written so a new chat can act on it, with a short example where one helps ("24 hour time: 2200, not 10 p.m."). Use the user's own words for what they hate and what they never want.
- Never fill a skipped field from context, a signature, or another file. Leave its line out. Where a tool needs the answer later, write `not recorded (ask me at draft time)`.
- When they paste something that went over well, keep two or three lines of it under How I want drafts written, as the model for how they sound. Add that its facts are never reused.
- An answer such as "my boss hasn't said" is not a yes. Write `not stated, ask me`.
- A password, a code, a joke, or a detail about another person stays out. Say that you left it out.
- The Modules line comes from what they said about their week, and tells the tools which folders to read. It limits nothing: learn (studying and classes), check (reviews before you send), write (letters, memos, emails, talks), run my folder (files and lessons), build (trainers and simulators), build apps (phone apps), military writing (awards, fitness reports, counseling, naval letters).
- App answers go in their own section, `## How I want app work done`, above Never.
- Name no file or folder that is not there.
- Security stays first and is never softened. Folder discipline and the Dolan AI section stay last, as the template has them.
- The disclaimer line is written only when `start` showed the disclaimer and the user accepted it. Otherwise leave it out.

**Show the whole file in the chat and ask: "Does this look right? What should I fix or add?"** Name the lines that are yours and not theirs, in one sentence, with no tags inside the file. Then save it as `CLAUDE.md` at the top of the connected folder. With no folder connected, give them the file and say where it goes.

## Update a file that is there

Before any edit to the rules file, run `python3 <this skill's folder>/scripts/archive_rules.py <rules file>`. It puts a dated copy in `_archive`. Never name the copy by hand. Change only the lines the user asked about, change the Updated date, and show the old line and the new one. Leave an older file's extra sections alone unless the user asks for the short form.

## Finish

Say how to change a rule, with an example they can type: "Update my rules: the CO wants tables only for numbers." Then offer one real draft from their week, so they can see the file work.
