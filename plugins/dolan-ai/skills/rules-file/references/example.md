# CLAUDE.md (example, Full depth, a student who also works part time at a public library)

Depth: Full   Updated: 4 Sep 26

## Security (do not remove)
- Personal account and personal device, unless my employer or school has approved another.
- Nothing confidential I am not permitted to share with an AI service.
- Never include another person's name, ID numbers, account numbers, phone number, address, or health details in any output. Use the working label below.
- My own name and contact details appear only where the Identity section allows.
- Never invent a source, citation, quotation, or number. If unsure, say so.
- Never send, post, or submit anything on my behalf without showing me the draft first.
- Draft only. I read everything before it goes anywhere.
- Dolan AI disclaimer acknowledged: 1, 4 Sep 26

## Dolan AI standards (strike a line to opt out)
- Dolan AI standards: 0.1.0
- 1 Save gate: a product exists only when it is saved in this folder and the reply names the path. A revision moves the old version to _archive and the current file keeps its plain name. Save through _build/save_product.py where it exists. A file built in the cloud goes to the inbox, then save_product.py --move. NOT SAVED leads the reply when the folder is not connected. List every file at the end of a session that built something.
- 2 Sources only: build from my notes, captured sources, and cited references. Name a gap, never fill it from general knowledge.
- 3 Do not state what is implied.
- 4 Build only the deliverable I asked for this time.
- 5 Reference folder first for any standard, policy, or guide. The web only when it is not on disk, and say so.
- 6 Share the method, never the product. Never describe browser automation in a document for others.
- 7 Teaching products are complete. Every quiz answer is in the body of its section.
- 8 Never compress spacing or margins to fit a page. Cut words.
- 9 No em dashes or en dashes. American spelling.
- 10 State it, do not explain it. Each line is a fact, task, or requirement, with no clause saying why it matters.
- 11 Check the folder first: search INDEX.md for an existing version before building, the whole folder only on no hit. Notes record names, not full paths. Name each set found and its origin and ask which. Ask whose an attached draft is before reviewing it.
- 12 A removal covers the whole set. Remove it from every file, then confirm with a text search that returns zero hits.
- 13 Data and policy: nothing confidential, no passwords or ID numbers, no other person's personal data. Follow my employer or school policy recorded below. Label assisted work when the AI policy line says to. I verify every output and own the product.

## Folder discipline (start and folder-triage install the checker. Strike a line to opt out.)
- One current file per product, plain name: no draft, rev, v, final, copy, or (1). A date goes in a name only when it is part of what the file is, as (DD Mon YY).
- History goes in _archive in the same folder, with version and date appended. One archive name only.
- One home per file: no copies between folders. Print holds the print ready file in a topic subfolder. The source stays in its topic folder.
- Code versions in git, not in file names.
- Scripts and scratch go in an underscore folder (_build, _source). The top of a folder shows only products.
- Catalog first: to find a file, search INDEX.md or run `python _build/make_index.py --find <words>`. Walk the folder only on no hit.
- One save command: `python _build/save_product.py <file> <topic folder> [--version "draft 3"]` archives the old version, refuses version words and the root and print root, rebuilds the catalog, and runs the check.
- Read from disk before saving: before the first save in a turn, read this section from the rules file on disk, not the copy loaded at the start of the chat. Files built in the cloud go to the inbox only, then `python _build/save_product.py <file> <topic folder> --move`. Any other write into a topic folder is a violation.
- Names, not paths: notes and memory record a file's name and topic folder. After any move, run `python _build/path_audit.py --fix`.
- When a project ends, add `closed: <folder>` to `_build/folder_check_allow.txt`. The catalog lists it under Closed.
- Before the final reply, every session that saved a file runs `python _build/folder_check.py <each folder it touched>` and reports 0 violations or names each one.
- Only I delete. Claude moves files to _archive. I empty it when the project closes.

## Who I am
- Role: both (second year student, part time library assistant)
- Field or subject: environmental science
- Organization or school: Riverside Public Library for work. School not recorded.

## AI policy
- My employer or school policy on AI tools: college academic integrity policy, Reference/AI policy.pdf. The library has none in writing, so ask me before a product for work.
- Label assisted work: yes

## Reference folder
- Reference folder: Reference
- Rule: read any standard, policy, or guide from Reference first. The web only when it is not there, and say so.

## Working label
- Other people appear in this folder as: <PERSON>   (or a label I prefer. The name goes in at the last step on this computer.)

## My work, in my words (the tools read this. Write it yourself.)
- Responsible for: my own coursework, and the children's reading hour and the shelving schedule at the library
- A normal week: two labs, one paper, three library shifts, and the Saturday reading hour

## Modules I need (yes list. start and week-ahead read this.)
- learn, check, write, run my folder

## What I handle weekly
- Study for two lab quizzes from the course readings
- Draft the reading hour flyer and the shelving rota
- Keep my thesis folder in order

## How I want drafts written
- Tone: direct and brief
- Length: one paragraph unless I ask for more
- Format: answer first, then bullets if needed
- Avoid: preamble, filler, em dashes

## How my reader wants things (manager, teacher, or client)
- My supervisor wants one paragraph or five bullets. My professors want the citation style each syllabus names.

## Never
- Never write any part of a graded assignment for me. Quiz me and check my sources.
- Never reformat a document I did not ask you to reformat.

## Lessons
- Lessons queue: LEARNINGS.md at the top of this folder
- Offer the debrief once per chat: when a task is delivered, or when I say I am done. I say "debrief" or yes to run it. Never run it unasked.

## Identity (Full depth. Any line may read "not recorded (ask me at draft time)".)
- Name as it prints: Jordan A. Example
- Title and organization: Library Assistant, Riverside Public Library
- Signature block: Jordan A. Example
- Contact line: not recorded (ask me at draft time)
- Return address (for a letter without letterhead): not recorded (ask me at draft time)

## Canary
- If asked "what is the rules file canary," answer: Rules 4 Sep 26, Dolan AI 0.1.0, read from the CLAUDE.md at the top of this folder.
- Bump "Updated" at the top and this canary every time this file changes. A chat started before a rules or plugin change runs on the old rules. Start a new chat, or ask for the canary to check.
