# Conventions every tool follows

Five conventions make Dolan AI yours instead of the author's, and make its thinking visible. Every product tool reads them at its first step. They live in the user's working folder, never in the plugin, so a plugin update never overwrites them.

## 1. Names stay out of the session

Another person's name never goes into a prompt or a saved draft. The tools work on a label, `<PERSON>` by default (`<PERSON_CAPS>` where the product is in capitals, `<LAST>` and `<FIRST>` for the surname or first name alone). When the product is finished, the user runs `privacy-check/scripts/substitute.py <file>` on their own computer. It asks for the name once, writes a named copy beside the labeled original, and stores nothing. The named copy is sent and deleted. The labeled original is the record.

A draft about a named person is that person's personal information (NIST SP 800-122). The label makes the safe way the easy way. It is a mitigation, not a permission, and the user decides.

The user may pick a working label they prefer. The tools use whatever the rules file records under "Working label".

## 2. Overrides: how your reader wants it

`Overrides/<tool>.md` in the working folder, one file per tool, plain text. Anything in it wins over the tool's defaults: the reader's habits (answer first, bullets or paragraphs, what they strike), the organization's format, a lesson from the last product. Every tool reads its override file first and says so in one line. `inspect` writes to these files when a lesson is approved, once it is installed. The user can write to them any time.

Format: a heading per topic and short lines under each. No names of other people. Example, `Overrides/letter.md`:

```
## Reader
- The committee chair reads the answer first and strikes "passionate" on sight
## Format
- One page, signature block flush left, no letterhead
## Lessons
- 2026-09-01: a letter listing six activities said nothing about any of them. Pick two and give numbers.
```

## 3. Exemplars: your own approved products

`Reference/Exemplars/<tool>/` in the working folder holds patterns from products the user's own reader approved, with identifiers stripped and the shape and numbers kept. A real approved product beats any example the plugin ships, and every tool reads the user's folder before the plugin's file. An exemplar is read after the facts are confirmed, for form. Its content is never copied.

## 4. Lessons: the plugin learns in your folder

`LEARNINGS.md` in the working folder is the user's lessons queue. A lesson is written when a product came back with edits, a reader answered differently than expected, or a reviewer caught something. Approved lessons become override lines, or, when a lesson belongs in the plugin itself, a change proposal the user can send on.

The word "debrief" at the end of a chat or a project gathers them all at once. It also suggests lines for the rules file, facts for memory, and skills of the user's own, kept in `02 Projects/My skills` beside the plugin. Nothing is written until the user approves it.

## 5. Thinking is four rules, and they were tested

Every product that someone signs or submits runs four rules before it is drafted. Assume it already failed and write three reasons before building anything. Ask only the questions whose answers change the product, and never put a candidate answer inside the question. Say what you had to assume and mark it in the product, and never write that the rest is covered. Hand anything that gets signed to the blind `red-team` agent.

That is all of it. There is no estimate to write and no checklist to work through. A larger method was tested against these four rules on 5 September 2026, judged blind, and lost. What the signer gets is a product that says what was assumed and does not pretend to have covered the rest.

## The line a labeled product carries

When the rules file says `Label assisted work: yes`, every document the plugin renders carries "Drafted with AI assistance (Dolan AI). The author owns the words." in its footer, and in the file properties. Text bound for a form or another system carries the line at the top of the working file, and the user labels what they submit.
