---
name: start
description: >
  Use when the user says "start dolan ai", "set up dolan ai", "what can this do", "which tools do I need",
  "remember how I", "build my rules file", "update my rules", or "personalize Claude", or just installed the
  plugin. Sets up the folder and writes CLAUDE.md: how they want drafts, what Claude must never do, their AI
  policy.
metadata:
  version: "0.3.0"
---

# Start

Take a new user from install to one real product in about ten minutes and four messages. The user may never have used Claude. Use plain words, and say what a new word means the first time.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Which job is this

- **New here, or "start" or "set up":** the three messages below.
- **"Build my rules file", "remember how I", "update my rules", or "personalize Claude":** read `references/rules-file.md` and do that alone. No setup, no tour.
- **Setup already done:** the last section.

## Message 1. The disclaimer

Answer what they asked in two sentences: this helps with the writing, checking, and filing in their week, and setup ends with one real thing done. Then show the section "The short version" from `DISCLAIMER.md` at the root of this plugin (`../../DISCLAIMER.md` from this skill's folder), word for word, all six points. Under it, write:

"This is a summary. The full text is at https://github.com/azachdolan-bit/dolan-ai/blob/main/plugins/dolan-ai/DISCLAIMER.md, or say 'show me the full disclaimer'. Do you accept the full disclaimer? Say yes to go on."

Show the full text in the chat when they ask for it. If they decline, stop. Build nothing and write nothing until they say yes. Skip this when the rules file already records the current version.

## Message 2. The few questions

Open with one line: Claude knows only what you type and what is in the folder you connect, and it saves there and nowhere else on your computer.

Then ask these together, numbered, and say any can be skipped:

1. What is your job, and what fills most of your week?
2. How should a draft read, and what words do you hate?
3. What should Claude never do?
4. What has your command, employer, or school said about using AI? Does it cover a commercial tool like this one, or only GenAI.mil?
5. Should work Claude helped with say so: yes, no, or ask each time?
6. Which folder should Claude work in? If one is connected, name it and ask if that is the one. If not, suggest a new folder, `<Name> Work`, in Documents, added from the + menu in the Claude desktop app.
7. What is one real message or document you owe someone this week, and who reads it? Paste your rough notes, with labels in place of names and nothing classified or CUI. Pick one without unit counts or exercise dates, since those go in on a government computer. When the connected folder's file names show unfinished work, offer up to three of them as choices.

**The folder is the user's choice, made in this chat.** Never choose a folder for them. Never assume one from memory, an earlier chat, or another project. An existing folder is used only when the user names it and says yes to it. Never write to a folder the user calls read only or an archive.

## Message 3. The setup and the real task

Do these without more questions, unless an answer is missing that the task cannot go on without.

1. **Folder.** Add nothing but the rules file, and move nothing. `Reference/`, `Overrides/`, `LEARNINGS.md`, `print/`, and the rest are made later, by the first tool that needs one.
2. **Rules file.** Write `CLAUDE.md` as the Write section of `references/rules-file.md` says, from the answers they just gave. The form is `references/rules-template.md`, and `references/rules-example.md` shows one filled. Record all of them: the job and the week go under Who I am and What I handle weekly. Add `- Dolan AI disclaimer acknowledged: <version>, <DD Mon YY>` under Security. Do not run a second interview.
3. **The task.** Do it with the tool that fits (`references/tools.md`), if this install has it. Fit it to where it is read: for a phone, a short message with what they want first, and no subject line, greeting, or sign off. Put the finished product first in the reply.

The reply, in this order: the product, what to check in it, the rules file lines that came from their answers with "tell me what to change" (say in one line that the rest is standard setup), and the next step. When they asked what this can do, name three tools that fit, one line each. Keep everything after the product under 250 words. Leave out script names, checks run, and tools not used.

**The next step is one thing,** drawn from their week, with the words to type. Add a second line only when the AI policy answer left something open: what to ask, and whom.

## When setup is already done

- **"What can this do?" or "which tools do I need?"** Ask what fills their week, or read it from the rules file. Pick from `references/tools.md`, and name the three or four that fit, each with the words that start it. Never list them all.
- **Standards check.** Compare the rules file's `Dolan AI standards:` line with the version at the top of `STANDARDS.md`. If it is missing or older, say in one line what changed and add the new line on the user's yes. Leave a line marked `- struck: <number>` struck, and touch no other section.
- **Before any edit to the rules file,** run `python3 <this skill's folder>/scripts/archive_rules.py <rules file>`, which puts a dated copy in `_archive`.
- `references/conventions.md` explains labels, overrides, exemplars, and lessons. Read it when the user asks how one works.
