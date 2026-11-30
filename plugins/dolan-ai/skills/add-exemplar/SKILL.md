---
name: add-exemplar
description: >
  Turns a real product the user's own reader approved (a letter, an application, a proposal, a
  report, a study product, a plan) into a pattern file in the user's Reference/Exemplars folder:
  names replaced by the working label, identifiers and blocked details stripped, shape and numbers kept, and
  an annotation of what made it work, so every tool reads the user's own approved way before the
  plugin's fictional examples. Use when the user says "add this as an exemplar", "this one got
  approved", "use this as the model", "learn from this one", "file this so you do it this way next
  time", or drops an approved or returned product into the folder.
metadata:
  version: "0.2.0"
---

# Add exemplar

The plugin ships fictional examples so every tool works on day one. A product the user's own reader approved is worth more than any of them, because it carries that reader's rubric, voice, and format. This tool takes such a product, strips what must not be stored, keeps what teaches, and files it where the matching tool reads it first.

The original stays where the user keeps it. What this tool writes is a pattern: the structure, the numbers with their context, the sentences that carried the argument, and an annotation. Names, identifiers, and blocked details never enter the pattern file.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Your own material (read first, every time)

1. `Overrides/add-exemplar.md` in the working folder, if it exists. The user's way wins. Say in one line what it changed.
2. `Reference/Exemplars/<tool>/` for the tool this product feeds, before the plugin's `references/example.md`. Match the shape of the patterns already filed there.
3. `INDEX.md` (or `python3 _build/make_index.py --find <words>`) for a pattern already filed from this original (standard 11). Search the whole folder only on no hit.
   On a hit, show the filed pattern and ask whether to stop or to file a new dated one beside it. A filed pattern is never replaced.
4. The rules file's AI policy line, before an employer's or a school's product goes into the session (standard 13). Where the policy forbids AI for the task, stop and say so.
5. The rules file's Working label. `<PERSON>` is the default when the rules file names none.
6. The labeled original. Under the label convention (`privacy-check`, and `../start/references/conventions.md` from this skill's folder) the copy carrying the working label is the record. Work from it. If the user has only a named copy, ask them to swap each name for the label on their own computer first, and read nothing until they have.

## Workflow

```
Add exemplar:
- [ ] 1. Which tool does this feed? One product, one tool. Use the skill's folder name (study-guide, quiz-builder, memorize). For a product no installed tool makes, use a plain kebab name for its kind (event-proposal, reference-letter)
- [ ] 2. Outcome: approved as submitted, approved after edits (which edits), returned, turned down, or unknown. The outcome is what makes it an exemplar
- [ ] 3. Read the labeled original. Build the pattern in 00 Inbox: the shape (sections, paragraph order, length), every number with what it measured, the sentences that carried the argument, the standard sentences used
- [ ] 4. python3 <this skill's folder>/scripts/scrub_check.py "00 Inbox/<YYYY-MM-DD> <label>.md" exits 0. Fix every line it names and run it again. After it exits 0, read the Source line and every capitalized word in the file for a name the check missed
- [ ] 5. Annotate: what made it work in the reader's terms, what the user would change, the override lines it implies
- [ ] 6. Save: python3 _build/save_product.py <file> "Reference/Exemplars/<tool>" --move (add --new the first time a tool's folder is made). Name the path in the reply
- [ ] 7. Offer the override lines for Overrides/<tool>.md. Write them only on the user's yes. A lesson that does not fit an override goes to LEARNINGS.md
```

**Saving without the save script.** Where the working folder has no `_build/save_product.py`, save the pattern into `Reference/Exemplars/<tool>/` under a new dated name. A filed pattern is never replaced or moved, the same rule `save_product.py` keeps for every file in Reference. A second pattern on the same day takes a different label.

**Labeling.** When the rules file says `Label assisted work: yes`, the pattern file carries "Drafted with AI assistance (Dolan AI). The author owns the words." as its last line, the footer of a Markdown file. "Ask me each time" means ask before each product, and the answer covers that product only. With no line in the rules file, ask once and record the answer there (standard 13).

## The pattern file

```
# Exemplar: <tool>, <label>, <outcome>
Source: <where the user keeps the original, never copied here>
Approved by: <the role, not the name>   Setting: <a school, a small nonprofit, a city office>   Year: <YYYY>

## Shape
<sections in order, with lengths, bullets or paragraphs, anything the format required>

## Numbers and what they measured
- <number>: <what it measured, over what period, compared to what>

## Sentences that carried it
- "<the sentence, with the working label in place of each name>"  <why it worked>

## Standard sentences used
<openings, closings, and required phrases exactly as they appeared>

## What the reader did
<approved as is, struck X, asked for Y, turned down because Z (if known)>

## Dropped
- Dropped: <one line per removed passage, naming its kind, never its content>

## Override lines this implies
- <one line per habit worth recording in Overrides/<tool>.md>
```

## Rules

- Strip, do not summarize. The value is the exact sentence shape and the exact numbers. Only the identifiers change.
- The working label stays in place of the subject's name everywhere, including possessives (`<PERSON>'s`). With one person in the pattern, the label is `<PERSON>`. With more, the subject is `<PERSON 1>` and the others `<PERSON 2>`, `<PERSON 3>`, the same number for the same person throughout. A person the original names only by role keeps the role ("the committee chair"). No ID numbers, phone numbers, addresses, or email addresses.
- Blocked details about a person (health, family, money trouble, legal or disciplinary matters) are dropped even if the original carried them. Each drop gets a `Dropped:` line naming its kind, so the shape stays honest. The scrub check skips those lines.
- A product that was returned or turned down is as valuable as one approved. File it with the outcome and what the reader said.
- File only a product the user wrote or received in their own role. If the provenance is unclear, ask, and file nothing until it is clear.
- A pattern is read for form after the facts are confirmed. No tool copies its content into a new product.

## Utility script

- `scripts/scrub_check.py <pattern.md>`: fails on a capitalized word after an honorific, after "Dear", or under a closing, an Approved by line that names a person, an email address, a phone number, a street address, an ID number of eight digits or more, and blocked details. Placeholders and generic salutations ("Dear Selection Committee") pass. Exit 1 on any hit. It lives in this skill's folder, not the working folder.
