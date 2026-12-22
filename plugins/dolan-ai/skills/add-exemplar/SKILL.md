---
name: add-exemplar
description: >
  Use when the user says "this one got approved", "add this as an exemplar", "use this as the model", or
  "learn from this one". Turns a real approved product into a pattern file with names and private details
  removed, so later drafts follow the user's own approved way.
metadata:
  version: "0.3.0"
---

# Add exemplar

Turn a product the user's reader approved into a one page model that a later chat will find and follow. The model keeps the shape, the reasons it worked, and the reader's own words. It keeps no names, no private details, and no old facts that could slip into the next product. The original is never changed.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Read first

- `Overrides/add-exemplar.md`, if it is there. Say in one line what it changed.
- The rules file: the AI policy line, before an employer's or a school's product goes in (standard 13), and the Working label. `<PERSON>` is the default.
- `INDEX.md` and `Reference/Exemplars/<tool>/` for a model already made from this original (standard 11). On a hit, show it and ask whether to stop or file a new dated one beside it. A filed model is never replaced.
- The original, with labels in place of names. If the user has only a named copy, ask them to swap the names first (`privacy-check` and `../start/references/conventions.md` say how).

Ask only what the files do not say: what the reader said about it, and what they corrected. A product that came back or was turned down is worth keeping too, with what the reader said. File only the user's own products, never something a friend wrote.

## The model

`references/example.md` is a filled one.

One product feeds one tool. Use the skill's folder name, or a plain name for its kind when no tool makes it (`event-proposal`).

```
# Exemplar: <tool>, <label>, <outcome>
Use for: <the requests this fits, in the words the user would type>
Source: <where the user keeps the original, and "holds private details, do not copy from it" when it does>
Approved by: <the role>   Year: <YYYY>

## Why it worked
- "<the reader's own words>"  <what that means for the next one>

## Shape
<each part in order, with its length and its job. A correction the reader made has its own place here.>

## Skeleton
<the whole product, ready to fill: approved wording that will be true again, with a blank such as [HOURS NEEDED] for every number, date, place, and name>

## Ask the user for
- <each fact the blanks need>

## Check before it goes
- <the reader's correction, as a check>
- <dates against the calendar and federal holidays, and that each number adds up>

## Dropped
- Dropped: <the kind of thing removed, never its content>
```

- **The skeleton fits the next one, not only this one.** A sentence that states what happened last time ("everyone went home") becomes a blank. Parts of the same kind, such as three problem paragraphs, become one general paragraph to repeat. Keep the model to about a page.
- **Every old number becomes a blank.** Name what it measured in the blank. When the old math was wrong, fix the sentence and tell the user.
- **Private details go:** health, family, money, legal or disciplinary matters, phone numbers, addresses, ID numbers. Keep the paragraph's job ("one line on risk") without the story.
- People are `<PERSON>`, or `<PERSON 1>` and `<PERSON 2>` when there are several. A role stays a role.
- When the rules file says `Label assisted work: yes`, the last line is "Drafted with AI assistance (Dolan AI). The author owns the words." "Ask me each time" means ask before each product.

Build it in `00 Inbox`, then run `python3 <this skill's folder>/scripts/scrub_check.py "00 Inbox/<YYYY-MM-DD> <label>.md"` until it exits 0, and then read the Source line and every capitalized word for a name it missed. Save with `python3 _build/save_product.py <file> "Reference/Exemplars/<tool>" --move` (add `--new` the first time). With no `_build/save_product.py`, save it there under a dated name.

## Make sure it gets found

Offer one line in the rules file, word for word, so any chat finds the model however the request is worded: "For a request to the CO, follow Reference/Exemplars/<tool>/<file>." Write it on the user's yes. Archive the rules file first with `python3 <this skill's folder>/../rules-file/scripts/archive_rules.py <rules file>`.

The reader's correction already sits in the model. When it applies to more than this kind of product, offer it as a lesson for `LEARNINGS.md` too.

**Reply:** where the model is, what was dropped, anything wrong in the original, the rules file line, and what to type next time.
