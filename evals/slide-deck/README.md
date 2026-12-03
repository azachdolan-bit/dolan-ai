# slide-deck: evals and the blind test record

`python3 evals/slide_deck_check.py` runs the graded cases: two golden decks (a garden club spring update with a cropped screenshot and a figure, a neighborhood safety meeting with bars), a broken variant for every gate rule, the red team regressions, false failure regressions that must pass, the HTML layout, the PDF read back, the slide images, and the skill's wiring. The PDF and image checks run when Chrome or Edge is found.

## Blind test against a no skill baseline

Request, both sides: "I'm presenting the book sale report at the Friends of the Library annual meeting next week. My talk is in book-sale-talk.md (that's what I'm going to say). There's also a screenshot of the new volunteer sign up page, volunteer-signup.png. Make me a slide deck to show on the screen behind me while I talk. Give me a PDF." The script and the screenshot were written for this test. The same baseline deck (12 slides) was used in every round. A fresh judge saw two PDFs as A and B (assignment randomized each round), the request, the script, and the screenshot, with criteria written before either product was read: fidelity to the script first, then supports the speaker, shows what the audience needs, readable when projected, finish.

| Round | Date | Verdict | Confidence | What changed after it |
|---|---|---|---|---|
| 1 | 30 Nov 26 | Skill | 65 percent | The judge named underplayed asks and dates, no visuals for numbers, and a plain design. An "asks and dates" rule was added. The skill run also found a builder bug (a relative output folder made no slide images), fixed with a graded case. Then the red team review (below). |
| 2 | 30 Nov 26 | Baseline | 62 percent | After the red team fixes, the skill's titles became the script's own sentences (the evidence review pushed them toward verbatim). A line may now copy at most six words in a row from the script, and the evidence reviewer is told key words are SUBSTANTIVE. A slide may carry one figure (a number printed large) or one set of bars, from the section's own numbers only. |
| 3 | 30 Nov 26 | Skill | 65 percent | The run's visual review caught a bar value ("61 boxes") running off the slide. Bar values are now held to 8 characters, with a graded case. This last fix was not judged blind. |

The round 3 judge's remaining weaknesses for the skill go to the lessons queue: a plain look with empty lower halves on short slides, a screenshot split from the details about it on the next slide, and small trims that lose a word of scope ("31% paid by card at that table" for "31 percent of sales").

## Red team, 30 Nov 26

A blind `red-team` agent reviewed the skill after round 1 against STANDARDS.md and `references/standard.md`. Fixed, each with a graded case: reversed direction and negation words passing the trace (now a direction and truth word check), "a hundred", "a dozen", and "$40k" not read as numbers, days and months not checked, a year heading ("2024 budget") collapsing into another section, stale slide images and an old PDF passing as the new build, colors carrying CSS or transparency, a long word clipped instead of failed, stock and generated image sources passing, the screenshot size rule applied only by keyword (now every image, photos warn), WebP dropped, paragraph text through closing periods and lower case starts, explaining clauses in titles and "since", title case, double hyphen dashes, a working label on a slide, an open gap mark in the section, and false failures on "9:00 a.m.", "Sat.", "No one", and high density screenshots (`density: 2`). Added: the `--trace` output and the evidence reviewer for scope, images saved with the deck, overrides may raise the floors and never lower them, personal data in a screenshot on the blocking list, and the exemplar brought in line with its own rules.

Not changed: there is no 4:3 option, no advance cue marks in the script, and no organization template support. The figure, bars, and copied run rules added after round 2 were not red teamed.

## Wording rules, 3 Dec 26

The plugin's author set four wording rules as defaults, from his corrections to a real deck: titles name the topic (replacing the plain statement title), bullets start with the verb, plain words, and the most important items first with all of what something does. Graded cases, each written and seen failing first: a title with a first or second person word (I, we, you, our, my, us, your, let's), over six words, or with a helping, linking, past tense, or contracted verb after its first word fails, and a bullet that starts with It, This, We, I, You, They, He, She, The tool, or This tool fails. A plain present verb ("Fees rise") is not caught, since it cannot be told from a plural noun without a parser. The spec's `title_style` ("sentence" by default, or "title") sets which case the capitals rule holds. The fixture decks' titles were rewritten as topic names.
