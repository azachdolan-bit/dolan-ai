---
name: slide-deck
description: >
  Builds a slide deck to show behind a speaker (a club update, a neighborhood meeting, a class talk, a team
  briefing at work) from the talk's script, written first as a text file. Each slide is a title that names
  its topic in a few words and up to four short bullets in the script's own words, with a real screenshot or photo
  only where the talk shows something. A checker ties every slide to a script section, every number, date,
  and direction word to that section, and holds a 40 word limit, no paragraph text, and a 24 point type
  floor. The evidence reviewer reads each slide line beside its script sentence for scope. The deck is
  printed to PDF, read back, rendered to slide images, and checked by the visual reviewer until it ships.
  Use when the user says "make slides", "slide deck", "presentation for my talk", "slides to go with my
  script", "PowerPoint for the meeting", or "something to put on the screen while I talk".
metadata:
  version: "0.3.0"
---

# Slide deck

A deck fails in four ways. The slides carry the script, so the room reads instead of listening. A slide says a number or a claim the speaker does not. The type is too small for the back of the room. A picture decorates instead of showing what the talk is about. The method here is script first, one point per slide, and every line checked against what will be said.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way, except that an override can raise the type and contrast floors and never lower them. Say so once when it tries. Standard 2 governs every slide: nothing on a slide that the script does not say. The checker proves the numbers, dates, and direction words. The evidence review proves the rest. Standard 10 gets its tightest read here. Standard 8: a slide that does not fit is split, never shrunk. Standard 12: a removal covers the script, the spec, and the deck. A class or lesson deck is a teaching product (standard 7): the script carries the whole lesson, and the slides carry its main points.

## Your own material (read first, every time)

1. `Overrides/slide-deck.md` in the working folder, if it exists: colors, type sizes, title case (`"title_style": "title"` in the spec, sentence case by default), a title slide wording. Say in one line what it changed. The build has one layout. An organization's own template, logo, or font is not supported. Say so, and offer the deck in this layout with the organization's colors.
2. The rules file's `Format:` line under "How I want drafts written". Where it says how presentations are written (for example "the slide title and the bullet points only"), that rule governs, and this tool already builds that way.
3. `Reference/Exemplars/slide-deck/`, if it has files. The user's own approved decks come before anything here. Read them for form after the script is confirmed. Never copy their content.
4. INDEX.md (or `python3 _build/make_index.py --find <words>`): search for an existing script or deck for this talk before building (standard 11). Underscore folders are not indexed. When more than one set turns up, name each and where it came from, and ask which to use.
5. The rules file's AI policy line, before any school or employer material goes into the session (standard 13). Where the policy forbids AI for the task, stop and say so.
6. The script, or the user's notes for the talk, and any screenshots or photos the user wants shown.

## What the method stands on

`references/standard.md` holds the full standard, what the research changed, and the sources. In short:

| Finding | Source | What the tool does |
|---|---|---|
| Extraneous material hurts learning (18 of 19 tests). Signals of organization help (26 of 28). Narration repeated as on screen text does not help, except short text. | Mayer, 2023 (coherence, signaling, redundancy) | Nothing on a slide the script does not say. A title names the slide's topic. The script stays with the speaker. |
| Working memory holds about four units. No more than four bullets, two lines a bullet. | Kosslyn and others, 2012 | Four bullets at most, eight words each, two lines each, 40 words a slide. |
| A display's form should match its meaning: amounts compare best as lengths, and emphasis should match importance. | Kosslyn and others, 2012 (compatibility, salience) | The number a section turns on prints large. Two to five amounts print as bars. |
| Sentence headlines that state the point were understood and remembered better. Brief bullets do no harm. | Garner, Alley, and others, 2013. Farkas, 2010 | Overridden for this tool by the plugin's author, 3 Dec 26, after real use: the title names the slide's topic in a few words, never a sentence in the presenter's voice. Bullets stay, few and short. |
| Plain language on slides and in speech. Only the main points. No visual you will not speak about. Alt text for every image. | Digital.gov presenter guidelines | Every bullet in its section's words. Images are real, spoken about, with alt text. |
| 24 point minimum, sans serif, 7:1 contrast, a unique title on each slide. | NYC Accessible Slidedecks Guide. Section508.gov. W3C WAI | 24 point floor, 44 and 32 by default. 7:1 text contrast. No repeated title. |

## Before you draft

1. **Assume it already failed** and write three reasons in the reply before building anything, in this talk's terms. The usual three: a slide carries a sentence the speaker reads aloud while the room reads ahead, a number on a slide differs from the one the speaker says, and the type cannot be read from the back of the room or on a shared screen.
2. **Ask only what changes the deck,** one question at a time, never with a candidate answer inside the question. The questions this turns on: where it will be shown (projector, a television, a shared screen online), how long the talk is when the script does not say, and whether there is a screenshot or photo of anything the talk points to.
3. **Say what you assumed** and mark it. A section with no slide is listed in the reply as said, not shown. Never write that the rest is covered.

## Workflow

`<this skill's folder>` is the folder holding this SKILL.md. The user's working folder has no `scripts/`.

```
Slide deck:
- [ ] 1. Override, Format line, exemplars, INDEX.md, AI policy read. One line on what the override changed
- [ ] 2. Script first. With a script: copy it to 00 Inbox and add a ## heading above each part, changing no word or punctuation mark. With notes only: write the script in 00 Inbox from the notes only, one ## heading per section, and mark every gap as [GAP: ...]. The user confirms the full script text, and closes every gap mark, before any slide. The checker refuses a slide whose section still has one
- [ ] 3. Spec in 00 Inbox (references/spec.md): one point per slide, the title names its topic in a few words, up to four bullets in the section's own words, and at most one of: a figure for the number the section turns on, bars for two to five amounts it compares, or an image the section speaks about. Screenshots and photos go in 00 Inbox beside the spec
- [ ] 4. python3 <this skill's folder>/scripts/deck_check.py "00 Inbox/<talk> - deck.json" exits 0. Fix the spec, or change the script first and have the user confirm the change. Never loosen a rule to pass
- [ ] 5. python3 <this skill's folder>/scripts/deck_check.py "00 Inbox/<talk> - deck.json" --trace, then the evidence-reviewer agent, blind, with that output and the script: every slide line against its script sentence for figure, scope, direction, and tense. Tell it the slides carry key words, so a line that keeps the facts in fewer words is SUBSTANTIVE. Fix what it grades WRONG or REACHING, never by copying the script's sentence onto the slide
- [ ] 6. python3 <this skill's folder>/scripts/build_deck.py "00 Inbox/<talk> - deck.json" --out "00 Inbox" --png [--label]. Each build clears 00 Inbox/_slides/ first
- [ ] 7. visual-reviewer agent with this deck's images in 00 Inbox/_slides/. Fix and rebuild until it returns SHIP on the blocking list below
- [ ] 8. Save the PDF, the script, the spec, and every image the spec names together: python3 _build/save_product.py "00 Inbox/<file>" "<topic folder>" --move for each
- [ ] 9. The reply: the paths, which slide goes with which section, the check result, the evidence and visual review verdicts, the sections said and not shown, what each answer to a question changed, and anything assumed
```

Ask which topic folder. Suggest `02 Projects/<topic>/` for a club, team, or event and `03 Study/<topic>/` for a class. Build in `00 Inbox` and move with `save_product.py` (standard 1). Never write into a topic folder directly. Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive`, and name every path. The page images in `00 Inbox/_slides/` are working files. Leave them out of the topic folder.

With no Chrome or Edge on the computer, the build writes the HTML and says so. The user opens it in a browser to present, or prints it to PDF with margins set to none. Never say the PDF was read back or the visual review ran when it did not.

## Rules

- **Script first.** The script is a text file the user confirmed before any slide was made. A slide adds nothing the script does not say. When the user wants a new line or number on a slide, add it to the script first and have them confirm it.
- **One point per slide.** The title names the slide's topic in a few words, six at most ("Output types", "Lessons loop", "Plot fees from March"). It never reads as a sentence in the presenter's voice: no I, we, you, our, my, us, your, or let's, and no verb after a subject ("We raised plot fees", "Fees went up"). Sentence case by default, title case when the override sets `"title_style": "title"`. No closing period. No two slides share a title.
- **Title and bullets only.** Up to four bullets, each a phrase of eight words at most, in the section's own words. No paragraph, no explanation, no speaker notes on a slide. 40 words at most on a slide.
- **Bullets start with the verb.** A bullet or description drops its subject and starts with the verb: "Writes letters", not "It writes letters". Never It, This, We, I, You, They, He, She, "The tool", or "This tool" first.
- **Plain words.** Words a new user already knows. No product jargon, internal names, or abbreviations the room has not heard.
- **Most important first.** Put the most important items first, in bullets and in slides. When a slide lists what something does, cover all of it, each item concrete ("Writes letters, memos, and awards"), never a sample with "and more".
- **Key words, not the script.** The room hears the sentence. The slide shows its key words. A line copies at most six words in a row from the script. The checker fails seven.
- **Show the number.** The one number a section turns on is a figure: the number large, with a label of what it counts ("$40", "a season, was $35"). Two to five amounts the section compares are bars, each with its value printed. Both come only from the section's own numbers. One figure, set of bars, or image to a slide.
- **Asks and dates.** What the talk asks the audience to do, and the date it is due, gets its own slide. The title names it ("Online sign up by March 1"), and the first bullet is the ask in the script's own words, verb first ("Talk to me after the meeting"). A line keeps the script's tense: "making it easier" is not "now easier".
- **Numbers, dates, direction.** Every number, day, and month on a slide is one the speaker says in that slide's section, the same figure and the same scope. A direction or truth word (up, down, not, record) is one the section uses. The checker holds the words. The evidence review holds the scope.
- **Real images only.** A screenshot or photo the user took or was given, with alt text that says what it shows and a source line. A file saved from a website, a stock picture, clip art, or a generated picture is never used, even when it sits in the working folder. Never decoration. The section must speak about it. A screenshot is cropped to the part the section talks about, so it shows at its size on screen or larger. Set `"density": 2` for a screenshot from a high density laptop or phone screen. The checker fails a screenshot shown smaller, and the visual review blocks one too small to read.
- **Type and color.** 44 point titles, 32 point bullets, never under 24. Sans serif, dark text on a plain light background, text contrast 7:1 or more, colors as plain hex values. No background image, no animation. An override may set the colors and raise the sizes. The checker still holds the floors.
- **Fit.** A slide that does not fit at its type size is split into two slides, never shrunk (standard 8).
- **Order.** Slides follow the script's order. A title slide may open the deck. A section that needs nothing shown has no slide.
- Another person in the script is a role or the working label the rules file records, `<PERSON>` by default. A slide never shows a private person's name or the label. The speaker says the name aloud. The checker refuses a label on a slide. A screenshot that shows another person's name, email, phone number, or address is cropped or not used (standard 13).
- No em or en dashes, no semicolons, American spelling.
- **Labeling.** When the rules file says `Label assisted work: yes`, pass `--label`, and the line "Drafted with AI assistance (Dolan AI). The author owns the words." prints on every slide. "Ask me each time" means ask before each product, and the answer covers that product only. When it does not say, ask once at the first rendered deck and record the answer in the rules file's AI policy section (standard 13).

## What the visual review blocks

Blocking: text cut off or running off a slide, text over an image or the footer, type that reads smaller than the rest of its kind, an image too small to read where the talk points to its detail, a slide that looks unfinished or broken, numbering out of sequence, a title or bullet whose words split one number from its unit, another person's name, email, phone number, or address visible in an image, an unreadable slide. Everything else is not blocking, such as a preference about where a clean line breaks or how much white space a short slide has. Fix blocking findings and rebuild. Report the rest once and stop.

## Scripts

- `scripts/deck_check.py <deck.json> [--script <script.md>] [--json] [--trace]`: the gate. Fails a slide with no section or one the script lacks, a section with an open gap mark, slides out of order, a missing, repeated, two sentence, or capitals title, a title in the wrong case for the spec's `title_style`, a title that reads as a sentence in the presenter's voice (a first or second person word, a helping, linking, or past tense verb after its first word, or over six words), a closing period, more than four bullets, a bullet over eight words, a bullet that starts with its subject, a slide over 40 words, paragraph text, an explaining clause ("because", "so that"), a placeholder or label, any field beyond title, subtitle, bullets, and image, type under 24 point, a slide or a word that does not fit, a number, day, month, or direction word its section does not say, a line mostly in words its section does not use, an image that is not a file on disk, has no alt text or no source, or comes from the web, stock, or a generator, a screenshot shown smaller than on screen, a dash, a semicolon, a color that is not plain hex, and contrast under 7:1. Lists the sections with no slide. `--trace` prints every slide line beside the script sentence it comes from.
- `scripts/build_deck.py <deck.json> --out <folder> [--label] [--no-pdf] [--png]`: the HTML, the PDF at 16:9, the read back (page count, page size, every slide's text on its own page), and one image per slide in `_slides/`, cleared first.
- `scripts/deck_lib.py`: geometry, the fit estimate, the script reader, numbers in digits and words, contrast, finding a browser.

Dependencies: pypdf for the read back. A Chrome or Edge browser for the PDF and the slide images.

## Sources

- Mayer, R. E. (2023). Research-based principles for designing multimedia instruction. In Overson, Hakala, Kordonowy, and Benassi (Eds.), In Their Own Words. Society for the Teaching of Psychology.
- Kosslyn, S. M., Kievit, R. A., Russell, A. G., and Shephard, J. M. (2012). PowerPoint presentation flaws and failures: a psychological analysis. Frontiers in Psychology, 3, 230.
- Garner, J. K., Alley, M., Wolfe, K. L., and Sawarynski, L. (2013). Assertion-evidence slides appear to lead to better comprehension and recall of more complex concepts. International Journal of Engineering Education, 29(6).
- Farkas, D. K. (2010). A brief assessment of Michael Alley's ideas regarding the design of PowerPoint slides. University of Washington.
- Digital.gov (U.S. General Services Administration). Guidelines for Digital.gov event presenters.
- NYC Mayor's Office for People with Disabilities. Accessible Slidedecks Guide.
- Section508.gov. Presentations. W3C WAI (2022). How to Make Your Presentations Accessible to All. W3C, WCAG 2.2, 1.4.3.
