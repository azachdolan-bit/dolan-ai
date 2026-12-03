# The slide-deck standard

Chosen 30 Nov 26, changed 3 Dec 26 by the author (see "The author's change, 3 Dec 26") under the build rule that each new skill is researched before it is built. The plugin's author asked for the build to run on its own, so this standard was chosen while the author was away and is written here for the author's review.

## Contents

- What the research found
- What the research changed
- The author's change, 3 Dec 26
- The standard
- Where the sources disagree, and how the tool settles it
- Sources

## What the research found

| Finding | Source | What the tool does |
|---|---|---|
| People learn more deeply when extraneous material is excluded. 18 of 19 tests, median effect size 0.86. | Mayer, Research-Based Principles for Designing Multimedia Instruction, 2023 (coherence principle) | Nothing goes on a slide that the script does not say. No decorative picture, no clip art, no background image. An image is a real screenshot or photo the talk speaks about. |
| Cues that highlight the organization of the essential material help. 26 of 28 tests, median effect size 0.70. Headings and outlines are verbal signals. | Mayer, 2023 (signaling principle) | Every slide has a title that names its topic. Each slide is numbered. |
| On screen text added to narration does not help, and the speaker's own words on screen compete with the speaker. The effect shrinks or reverses when the text is short. | Mayer, 2023 (redundancy principle, boundary conditions) | The script stays in the speaker's hands, never on the slide. A slide carries short key words only. |
| Working memory holds about four units. Rules from the same paper: no more than four bulleted items in a list, no more than two lines per bullet, no more on a slide than can be read aloud in about a minute. Limited capacity was violated in every one of 140 slideshows studied. | Kosslyn, Kievit, Russell, and Shephard, 2012, Frontiers in Psychology 3:230 (open access) | Four bullets at most. A bullet fits on two lines at most. A slide holds 40 words at most. |
| A sentence headline that states the slide's main message, supported by visual evidence, was understood and remembered better than topic phrase headlines with bullets (p < .01). | Garner, Alley, Wolfe, and Sawarynski, 2013, International Journal of Engineering Education 29(6). Alley, assertion-evidence approach | Overridden for this tool on 3 Dec 26 (see "The author's change, 3 Dec 26"). The title names the slide's topic in a few words ("Plot fees from March"), never a sentence in the presenter's voice. |
| Make the form of a display compatible with its meaning: a comparison of amounts reads best as lengths. Emphasis should match importance (salience). | Kosslyn and others, 2012 (compatibility and salience principles). Alley, assertion-evidence approach (visual evidence) | The one number a section turns on prints large as a figure. Two to five amounts it compares are bars drawn from zero with their values printed. Both use only the section's own numbers. |
| Sentence style titles focus attention on one idea and are remembered better than a bullet. Brief, well phrased bullets do not harm a talk. Visual evidence on every slide makes many useless visuals. | Farkas, A brief assessment of Michael Alley's ideas regarding the design of PowerPoint slides, 2010 | Bullets are allowed, four at most, as the user's own rules file asks. An image is used only where the talk shows something. |
| "Use plain language in both your slides and speech." "Limit the amount of text to include only your main points." "Avoid extra text that you don't plan to speak to." "Don't include visuals that you won't be speaking about." "Include alt text for every image." | Digital.gov, Guidelines for Digital.gov event presenters (U.S. General Services Administration, public domain) | Every bullet traces to the script's own section. Every image carries alt text and a line on where it came from. |
| "Use a minimum font size of 24 points." Sans serif fonts. "An acceptable contrast ratio is a minimum of 7:1." Eight words per line, eight lines per slide. Each slide has a unique title. | NYC Mayor's Office for People with Disabilities, Accessible Slidedecks Guide | 24 point floor on every slide line. Titles at 44 point, bullets at 32. Sans serif. Text contrast of 7:1 or more. Eight words per bullet. No two slides share a title. |
| Contrast of 4.5:1 for normal text and 3:1 for large text is the federal accessibility floor. | Section508.gov presentation training. WCAG 2.2, success criterion 1.4.3 (cited by name) | The text floor is 7:1, above 4.5:1, because a projector washes contrast out. A color the user sets is checked. |
| Make text big enough to read from the back of the room. Use a consistent design. Avoid flashing. Say all of the information on each slide aloud. | W3C WAI, How to Make Your Presentations Accessible to All, 2022 (cited by name) | One layout for every slide. No animation. Every slide line is in the script, so the speaker says it. |

## What the research changed

The plan's line was "Slides: the script first as a text file, the main point only on the slide, plain titles, real screenshots", and the user's rules file says a presentation states the slide title and the bullet points, with no explanation. The research kept all of it and gave it numbers. "The main point only" became a title that states the point, four bullets at most, eight words a bullet, 40 words a slide. "Script first" became a check: every slide names the script section it comes from, every bullet is in that section's words, and every number on a slide is a number said in that section. "Real screenshots" became an image rule: a file on disk with alt text and a source line, never a web address or a decorative picture. The type floor and the contrast floor are new. They come from the accessibility guides.

## The author's change, 3 Dec 26

The plugin's author, Zach, set four wording rules on 3 Dec 26 as defaults for every user, from the corrections he made to a real deck built with this tool:

1. A title names the slide's topic in a few words, such as "Output types" or "Lessons loop", and never reads as a sentence in the presenter's voice. This replaces the earlier rule that a title states the point as a plain statement. Garner and Alley (2013) found sentence headlines understood and remembered better. The author's decision after real use, from his corrections to a real deck, overrides that finding for this tool. The checker fails a title with a first or second person word (I, we, you, our, my, us, your, let's), a helping, linking, or past tense verb after its first word, or more than six words.
2. A bullet or description starts with the verb and drops the subject: "Writes letters", not "It writes letters". The checker fails a bullet that starts with It, This, We, I, You, They, He, She, "The tool", or "This tool".
3. Plain words a new user knows, no product jargon. A written rule, read in review.
4. The most important items first, and when a slide lists what something does, all of it, each item concrete. A written rule, read in review.

Sentence case stays the default for titles. An override may set `"title_style": "title"` in the spec for title case, and the checker's capitals rule follows it.

Two blind tests changed it further. In the second, the slides lost to a plain deck because their titles were the script's own sentences, read by the room while the speaker said them. A line may now copy at most six words in a row from the script. The same judges preferred a large number or a short bar chart to a list of figures, so a slide may carry one figure or one set of bars, drawn only from the section's own numbers.

## The standard

1. **The script comes first.** It is a text file with one `## ` heading per section, saved before any slide is made. The user confirms it. A slide adds nothing the script does not say. To put something on a slide, add it to the script first.
2. **Every slide traces to one section.** The slide names its section by heading. At least half of each bullet's content words, and of the title's, are words that section uses. Every number on a slide is a number said in that section, in digits or in words, and every day, month, and direction word (up, down, not, record) is one that section uses. The evidence reviewer reads each slide line beside its script sentence for scope. A section may have no slide (it is said, not shown). The checker lists those.
3. **One point per slide.** The title names the slide's topic in a few words, six at most, never a sentence in the presenter's voice: no first or second person word, no verb after a subject. Sentence case by default, title case when the spec sets `"title_style": "title"`. No closing period, no second sentence, two lines at most at 44 point. No two slides share a title. Bullets start with the verb, in plain words a new user knows, the most important first.
4. **Title and bullets only.** A slide carries its title, up to four bullets, and at most one image. A title slide carries its title and one subtitle line. Nothing else goes on a slide: no paragraph, no speaker notes, no explanation. A bullet is a phrase of eight words at most, one line or two. A bullet never holds two sentences or a clause that explains ("because", "which means", "so that").
5. **Word limit.** 40 words at most on a slide, title and bullets together.
6. **Type.** Sans serif. Titles 44 point, bullets 32 point, never under 24 point on any slide line. The slide number and the label line in the footer print at 16 point. A slide that does not fit is split into two, never shrunk (standard 8).
7. **Contrast.** Text on its background at 7:1 or more. Dark text on a plain light background by default. No background image, no pattern, no animation.
8. **Real images only.** An image is a screenshot or photo the user took or was given, saved as a file in the working folder. It carries alt text that says what it shows, and a source line (what it is and who made it). The script's section speaks about it. A screenshot is cropped to the part the section talks about and shows at its size on screen or larger. Never an image from the web, a stock picture, clip art, or a generated picture.
9. **The deck is a PDF.** One slide per page at 13.333 by 7.5 inches (16:9). The PDF is read back: page count, page size, and every slide's text on its own page. Each page is rendered to an image and the `visual-reviewer` agent runs until it returns SHIP on the blocking list.
10. **Key words, and numbers shown.** No line copies seven words in a row from the script. The one number a section turns on may print as a figure, and two to five amounts it compares as bars, one figure, set of bars, or image to a slide.
11. **The user's way wins, above the floors.** A club's colors or an override changes the colors and raises the type sizes. The checker still holds the type floor, the contrast floor, and the trace to the script. An organization's own template is not supported, and the tool says so.

## Where the sources disagree, and how the tool settles it

- **Bullets or visual evidence.** Alley's approach replaces bullets with visual evidence. Farkas argues brief bullets are fine and a visual on every slide makes useless visuals. The user's rules file asks for title and bullets. The tool keeps bullets, short and few, and uses an image only where the talk shows something.
- **Sentence titles or topic titles.** Alley asks for a full sentence headline (Garner and Alley, 2013). The plan asks for plain titles. Until 3 Dec 26 the tool asked for a plain statement of the point, 12 words at most. The author's decision after real use settles it the other way for this tool: a title names the topic in six words at most, and the speaker says the point.
- **Type floor.** Guides range from 18 to 24 point. The tool takes 24, the strictest, because the room and the screen are unknown when the deck is built.
- **Contrast floor.** Section 508 and WCAG set 4.5:1. The New York City guide sets 7:1. The tool takes 7:1 for a projected or shared screen.
- **Redundancy.** Mayer's redundancy effect is the weakest of his principles (median effect 0.10) and reverses for short text. The tool reads it as "keep the script off the slide", not "no text on slides".

## Sources

- Mayer, R. E. (2023). Research-based principles for designing multimedia instruction. In C. E. Overson, C. M. Hakala, L. L. Kordonowy, and V. A. Benassi (Eds.), In Their Own Words. Society for the Teaching of Psychology, Division 2, American Psychological Association. https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf
- Kosslyn, S. M., Kievit, R. A., Russell, A. G., and Shephard, J. M. (2012). PowerPoint presentation flaws and failures: a psychological analysis. Frontiers in Psychology, 3, 230. Open access. https://pmc.ncbi.nlm.nih.gov/articles/PMC3398435
- Garner, J. K., Alley, M., Wolfe, K. L., and Sawarynski, L. (2013). Assertion-evidence slides appear to lead to better comprehension and recall of more complex concepts. International Journal of Engineering Education, 29(6). Summarized at https://writing.engr.psu.edu/research.html
- Farkas, D. K. (2010). A brief assessment of Michael Alley's ideas regarding the design of PowerPoint slides. University of Washington. Cited by name. https://faculty.washington.edu/farkas/dfpubs/Farkas-Assessment%20Of%20Alleys%20Slide%20Design.pdf
- U.S. General Services Administration, Digital.gov. Guidelines for Digital.gov event presenters. Public domain. https://digital.gov/resources/guidelines-for-digital-gov-event-presenters
- NYC Mayor's Office for People with Disabilities. Accessible Slidedecks Guide. Cited by name. https://www.nyc.gov/site/mopd/publications/guides/accessible-slidedecks-guide.page
- Section508.gov. Presentations training. https://www.section508.gov/create/presentations
- W3C Web Accessibility Initiative (2022). How to Make Your Presentations Accessible to All. Cited by name. https://www.w3.org/WAI/teach-advocate/accessible-presentations/
- W3C (2023). Web Content Accessibility Guidelines 2.2, success criterion 1.4.3, Contrast (Minimum). Cited by name. https://www.w3.org/TR/WCAG22/
