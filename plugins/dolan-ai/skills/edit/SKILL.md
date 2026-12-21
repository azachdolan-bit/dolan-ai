---
name: edit
description: >
  Use when the user says "edit this", "proofread", "tighten this", "fix the grammar", "sent me this draft",
  or "sent me this to review". Edits the user's own draft without changing a fact, or gives a junior's draft
  comments to fix it by. For an award, fitrep, or counseling the user wrote, use those tools.
metadata:
  version: "0.1.0"
---

# Edit

Most of a leader's writing time goes to fixing drafts. An edit fails in four ways: it changes what the writer said, it adds a fact nobody gave, it swaps the writer's voice for the tool's, or it hands back a clean page with no way to see what moved. This tool lists every change by number, names the rule behind it, and builds the edited copy from that list, so nothing changes that the user cannot see and undo.

## Whose draft is it?

The answer picks the mode. Read it from what the user said. Ask only when it is not clear: "Is this yours, or did someone send it to you?"

| The draft is | Mode | What the user gets |
|---|---|---|
| The user's own, or the user signs it | Edit mode | The edited text, then the numbered changes |
| A junior's, a peer's, or anyone else's | Review mode | Comments the writer can act on, never the rewritten sentence |

Three kinds of draft go elsewhere, or change the mode:

- **An award, a fitrep, or a counseling record the user wrote** goes to `award`, `fitrep`, or `counseling`. Those tools hold the edit to the writer's own words.
- **A junior's award, fitrep, or counseling record** stays here in review mode. Read that tool's `references/standard.md` as well (`../award/references/standard.md` and so on), and check the draft against the order's rules before the sentences.
- **School or PME work** follows the school's AI policy first. When the user does not know it, stay in review mode and say why in one line.

## Before you touch it

1. **Marked CUI or classified, or in the never tier of the Marine card:** stop. Hand to `privacy-check`, which quotes its source. Do not repeat the text.
2. **A name or an identifier in the draft:** work on a label (`<MARINE>`, `<LAST>`) and say so once. The name goes back in on the user's computer.
3. **The command's own style:** `Overrides/edit.md`, then the rules file. The command's way wins over every rule here [ED-X7].
4. **Who reads it, and what do they do with it?** Take it from the draft. Ask only when the answer would change what goes first.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 4 governs the depth: the edit asked for and no more. Standard 2 governs the facts: they come from the writer. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## The rules

`references/rules.md` quotes every rule word for word under an ID, from MCO 5216.20B, SECNAV M-5216.5, MCTP 3-30A, and the Federal Plain Language Guidelines. Read it before the first edit in a chat. When the user or the writer asks "who says?", give the quote, the publication, and the page. Never quote from memory. When the rule is the tool's own (an ED-X ID), say so and say why.

## Edit mode

**Depth.** Do only the depth the user asked for. When the request does not say, use Edit.

| The user says | Depth | What changes |
|---|---|---|
| "Proofread", "fix the grammar", "don't change my wording" | Proofread | Spelling, grammar, punctuation, and Marine Corps conventions (2d, Marine, military time, received an award). Nothing moves. Say in one line what a fuller edit would change |
| "Edit this", "clean it up" | Edit | All of that, plus the bottom line first, active voice, shorter sentences, plain words, and acronyms |
| "Tighten this", "cut it down", "too long" | Tighten | All of that, plus cuts to the length the user names. With no length named, cut what the reader does not need and say how much came out |

**What an edit never does.** It never adds a fact, a number, a name, a reason, or a judgment. It never turns may into will or should into must. It never drops a number without saying so. It never touches words inside quotation marks. Where the draft has a gap, write a question to the user.

- **A passive with no one named** [ED-X2]: "The gate was left open" needs a person or a unit. Look for it in the draft. When it is not there, never guess. Ask.
- **"Make it stronger"** means more exact, not louder. Ask for the number the sentence is missing. Never supply an adjective.
- **The writer's voice stays.** Change a sentence because a rule or the reader needs it, not because you would have written it another way. A sentence that works is left alone.
- **A term keeps one name** throughout [ED-X6].
- **Two facts that disagree** (a date in one place and another in the next) are a question, never a silent fix.

**Work in this order:**

```
Edit:
- [ ] 1. Mode, depth, and reader settled. The original saved as it came. It is never changed
- [ ] 2. python3 <this skill's folder>/scripts/style_scan.py "<draft>" for candidates. The scan does not read for sense, so read the draft yourself too
- [ ] 3. Order first: the reason for writing, the recommendation, or the conclusion in the first or second sentence [ED-1]
- [ ] 4. Then sentences and words, then errors, then conventions, at the depth asked for
- [ ] 5. Each change written to "<name> edits.md" in the form the script's header shows, with its rule ID. The gaps go under ## Questions
- [ ] 6. python3 <this skill's folder>/scripts/apply_edits.py --original "<draft>" --edits "<name> edits.md" --out "<name> edited.md" exits 0. A failure means the change touched a fact: fix the change, or make it a question. Read every warning
- [ ] 7. Read the edited copy once from top to bottom. A changed sentence must still join the ones beside it [ED-7]
- [ ] 8. style_scan.py on the edited copy. What is left is left on purpose
```

**The reply.** The edited copy first, whole, ready to paste. Then the questions, if any, numbered. Then the changes as a table: number, before, after, and why in plain words with the source ("active voice, MCTP 3-30A page 2-7"). Rule IDs stay in the file. Group small fixes of one kind on one row. Close with one line: any change can be undone by number. When the user names one, rerun step 6 with `--reject 3,7` and send the copy again.

For a Word file, work on its text, and give the changes by number for the user to make in Word. Say that the file itself was not changed.

Where there is no place to run a script, make the same change list by hand, check each change against the "never does" list, and say the scripts did not run.

## Review mode

The writer learns from fixing it, and the words stay theirs [ED-X3]. The tool never rewrites the draft and never hands over the new sentence. It shows the writer where the reader stumbles and which rule covers it.

- **Read as the reader first.** What does this ask for, by when, and would the reader know what to do? Those comments outrank every comma.
- **What works, first,** in the writer's own words, and true. When little works, name the fact the draft gets right.
- **Fix first:** the one comment that matters most.
- **Ten comments at most.** A mistake that repeats is one comment that names the pattern, with one example. Leave out what is only your preference.
- **Must fix** is an error of fact, a missing ask, a broken rule in the order that governs the document, or a sentence the reader could take two ways. **Should fix** is the rest. Every must fix comes first.
- **Each comment** quotes the writer, says what the reader runs into, gives the rule in its own words or the reader's question, and ends with a direction or a question the writer can act on. One word may be named (a capital, "2d"). A sentence may not.
- **About the words, never the person.** "This sentence hides who found it," not "you are vague."

Write the comments to "<name> comments.md" in the form the script's header shows, then run:

```
python3 <this skill's folder>/scripts/review_check.py --draft "<draft>" --comments "<name> comments.md"
```

**The reply.** Two lines for the user: whether the draft is ready to send up, and the one thing to fix first. Then the comments, written to the writer and ready to forward, with the source and page in place of the rule ID.

**When the user says "just fix it":** say once, "Comments teach your Marine to fix the next one, and a rewrite only fixes this one. Want the comments, or the edit?" If the user wants the edit, do it in edit mode without another word about it, and give the change list so the writer can see what moved and why.

## Rules

- The original is never changed. The edited copy is a new file.
- Every change is on the list, and the list is what the script applies.
- Never say a draft is accurate. The tool checked the words, not the facts.
- Never say a check ran when it did not.
- When an edited draft comes back from the signer with changes, `capture-lesson` records what they changed, for `Overrides/edit.md`.

## Scripts

- `scripts/style_scan.py <draft>`: finds candidates (long words, redundant expressions, passives, long sentences, acronyms, unit and award wording, time) and prints each rule in its own words. FIX breaks a rule. LOOK needs a reader.
- `scripts/apply_edits.py --original <draft> --edits <edits.md> --out <edited.md> [--reject 3,7]`: builds the edited copy from the list, and stops a change that adds, drops, or bends a fact.
- `scripts/review_check.py --draft <draft> --comments <comments.md>`: stops a misquote of the writer or the rule, a handed over sentence, a comment about the person, and comments out of order.

## Sources

- MCO 5216.20B w/Admin CH-4, Marine Corps Supplement to the Department of the Navy Correspondence Manual, 29 Sep 2025.
- SECNAV M-5216.5 CH-1, Department of the Navy Correspondence Manual, June 2015, change dated 16 May 2018.
- MCTP 3-30A, MAGTF Command and Staff Action, 28 July 2020, pages 2-6 to 2-8.
- Plain Language Action and Information Network. Federal Plain Language Guidelines, March 2011, Revision 1, May 2011. Public domain.
