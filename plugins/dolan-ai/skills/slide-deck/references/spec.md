# The script and the deck spec

## The script

A text file, one `## ` heading per section, in the order the talk is given. A `# ` title line at the top is optional. A topic-brief script (`## 1 · SECTION NAME 0:00`) reads as is: the number and the time mark are ignored when a slide names its section.

```
# Spring update for the Maple Street Garden Club

## Welcome
Good evening, everyone. I have three things: plot fees, the new sign up page, and the work day on April 12.

## Plot fees
The board voted last month to raise the plot fee from $35 to $40 a season, starting in March.
```

Where the user's script has no headings, copy it to `00 Inbox`, add a `## ` heading above each part, and change no other word. Show the user the headings.

## The deck spec

```json
{
  "title": "Spring update",
  "script": "Spring update script.md",
  "title_style": "sentence",
  "slides": [
    {"section": "Welcome", "kind": "title", "title": "Spring update", "subtitle": "Maple Street Garden Club"},
    {"section": "Plot fees", "title": "Plot fees from March",
     "figure": {"value": "$40", "label": "a season, was $35"},
     "bullets": ["Water bill up 18 percent last year", "Two plots: $75 for both"]},
    {"section": "The new sign up page", "title": "Online sign up by March 1",
     "bullets": ["Pick your plot on the map", "Paper forms still at the shed"],
     "image": {"file": "signup-map.png",
               "alt": "The plot map on the club's sign up page, with open, taken, and picked plots",
               "source": "Screenshot of the plot map on the club's sign up page, cropped, taken by the speaker"}}
  ]
}
```

| Field | Rule |
|---|---|
| `title` (deck) | Names the files: `<title> - slides.pdf`. |
| `script` | The script's path, relative to the spec. |
| `slides[].section` | A heading in the script, word for word. |
| `slides[].kind` | `title` (title and one subtitle line) or `point` (the default). |
| `slides[].title` | Names the slide's topic in six words at most, never a sentence in the presenter's voice (no I, we, you, our, my, us, your, let's, and no verb after a subject). No closing period. Case follows `title_style`. |
| `slides[].subtitle` | Title slide only. 12 words at most. |
| `slides[].bullets` | Up to four phrases, eight words each at most, in the section's own words, the most important first. Each starts with its verb, never with It, This, We, I, You, They, He, She, "The tool", or "This tool". |
| `slides[].image` | `file` (a PNG, JPEG, or GIF on disk, relative to the spec), `alt` (what it shows), `source` (what it is and who made it), and `density` (optional, 2 for a screenshot from a high density screen). |
| `slides[].figure` | `value` (one number, 8 characters at most, such as `$4,860` or `31%`) and `label` (what it counts, eight words at most). Printed at 96 point beside the bullets. |
| `slides[].bars` | Two to five `{"label": ..., "value": ...}`, label four words at most, value a number the section says. Drawn from zero, each with its value printed. |
| `title_style` | Optional. `"sentence"` (the default) or `"title"` for title case, set from the user's `Overrides/slide-deck.md`. The checker's capitals rule follows it. |
| `title_pt`, `body_pt` | Optional. Default 44 and 32. Never under 24. |
| `colors` | Optional. `text`, `background`, `accent` as hex. Text contrast 7:1 or more, accent 3:1 or more. |

No other field is allowed. Speaker notes are the script.

## What deck_check.py reads

- Every number in a slide's title, subtitle, or bullets, in digits or in words ("$35", "thirty-five dollars", "two plots", "a dozen", "$40k"), must be a number its section says. 9:00 reads as 9.
- Every day and month name on a slide, and every direction or truth word (up, rise, down, cut, not, no, record), must be one its section uses. "Sign up" and other phrasal verbs are not directions.
- A title names a topic: it fails with a first or second person word (I, we, you, our, my, us, your, let's), a helping, linking, or past tense verb after its first word (is, are, was, will, went), a contraction, or more than six words. A plain present verb ("Fees rise") is held by the written rule, since the checker cannot tell it from a plural noun.
- A bullet fails when it starts with its subject: It, This, We, I, You, They, He, She, The tool, This tool.
- A title in title case fails under `"title_style": "sentence"`, and one with a lower case main word fails under `"title"`.
- No line copies seven words in a row from the script. A title slide is exempt.
- One image, figure, or set of bars to a slide. A figure's value and every bar's value are numbers the section says.
- At least half of the content words in each title, subtitle, and bullet must be words its section uses. A title slide may also use the script's `# ` title line.
- Bullets wrap to two lines at most, and the slide's bullets fit the space under the title, at the spec's type size. A slide that does not fit is split.
- A screenshot shows at its size on screen or larger. Crop it to the part the section talks about.
- A section with an open `[GAP: ...]` or `[CONFIRM: ...]` mark cannot have a slide.
- Slides follow the script's order. A section may have no slide. The check lists it as said, not shown.
