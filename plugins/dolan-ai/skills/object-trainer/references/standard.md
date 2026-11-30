# The object-trainer standard

Chosen 30 Nov 26 under the build rule that each new skill is researched before it is built. Zach asked for the build to run on its own, so this standard was written here for his review rather than waiting for an okay.

## What the research changed

| Finding | Source | What the tool does |
|---|---|---|
| People learn a system better when they already know the names and characteristics of its key components. Pre-training on the parts comes first. | Mayer, Mathias, and Wetzell, 2002. Mayer, Multimedia Learning, pre-training principle | The part list (name, what it does, source) is written and checked before any shape is drawn. Identify mode drills the names. |
| Words placed next to the thing they describe, and cues that highlight it, beat words kept apart. | Mayer, Multimedia Learning, spatial contiguity and signaling principles | The selected part is drawn in one highlight color and its name floats on the model beside it. |
| Practice testing produces better long term retention than restudying. | Roediger and Karpicke, 2006 | Identify mode is a test, three question types: find it on the model, name the highlighted part, which group it is in. |
| Feedback after a test answer, with the correct answer, adds to the testing benefit and corrects errors. | Butler and Roediger, 2008 | Every answer shows the correct part on the model with what it does and its source. A missed part comes back once at the end of the round. |
| Self directed viewing of an object from several perspectives improves spatial learning, and learners with lower spatial ability are helped by a few key views. | Garg, Norman, and Sperotable, 2001 | Free rotation, pan, and zoom, plus seven fixed key views (3/4, front, back, left, right, top, bottom). |
| 3D visualization is associated with better factual and spatial knowledge than conventional teaching. | Yammine and Violato, 2015, meta-analysis | A 3D view, not a labeled photo. The facts still come only from the source. |
| Non-text content needs a text alternative. Everything works from a keyboard. Color is never the only cue. Motion from interaction can be turned off. | W3C, WCAG 2.2, success criteria 1.1.1, 2.1.1, 1.4.1, 2.3.3 | A parts list of buttons beside the canvas does everything a click on the model does. Arrow keys rotate. Groups are named as well as colored. Camera moves are instant under reduced motion. |
| A content security policy can forbid every network load a page makes. | W3C, Content Security Policy Level 3 | The page carries `default-src 'none'`. Nothing is fetched at run time, and the checker fails any external reference. |

What the research changed versus the plan's one line ("object-trainer" in the Build row, rebuilding an existing product from a public subject): the existing product's method was kept (part list researched first, an offline single page 3D view, identification, a quiz). Research added the verbatim evidence quote behind every part, the rule that a function the source does not state is marked as a requirement or listed as a gap, feedback that shows the right answer, missed parts returning once, key views, the text alternative list, and a content security policy. The third party 3D library is replaced by the tool's own small z-buffer renderer, so the page needs no download and carries no license.

## The standard

1. **Sources first.** Every source is captured to a file before the part list is written. A source has a title, a publisher, a license, and an address (or is marked invented, for a made up object).
2. **The part list comes before the model.** Each part has a name the source uses, a group, what it does, a source, a locator, and a verbatim evidence quote. `parts_check.py --stage list` passes before any shape is drawn, and the user sees the list.
3. **Nothing beyond the quote.** The quote starts at a sentence start. The name's words appear in the quote. The function's words appear in the quote, with every negation kept, and a requirement keeps its "shall" or "must". Every warning the source gives about the object is carried. Where the source states a requirement but not a purpose, the part is marked `"kind": "requirement"` and the page says so. A part the source names but the model leaves out is listed under gaps with its locator.
4. **Conflicts are flagged.** When two sources disagree, the user's own organization's document wins, then the newer one (standard 2), and the other name goes in the part's note with both locators.
5. **The model is a diagram.** Simple shapes (box, cylinder or cone, sphere, ring) placed where the source's text and figures put each part. The page says it is a diagram, not to scale. A selected part shows through the parts in front of it.
6. **One offline file.** One HTML file, inline script and style, the tool's own renderer, a content security policy that blocks the network, under 2 MB.
7. **Every part is reachable.** Each part is drawn, can be clicked when shown alone, and can be found with all parts shown in some key view or explode setting. A parts list does the same by keyboard.
8. **The quiz tests what the page teaches.** Questions are drawn only from the part list. Every answer shows the right part, what it does, and its source. Missed parts return once.
9. **Checked by machine and by eye.** `trainer_check.py` opens the page in a headless Chrome or Edge and runs the page's self test, then writes six screenshots for the visual-reviewer. The source-fidelity-reviewer checks the part list against the sources.
10. **Labeled when the rules file says so.** The label line sits in the page footer.

## Sources

- Mayer, R. E., Mathias, A., and Wetzell, K. (2002). Fostering understanding of multimedia messages through pre-training. Journal of Experimental Psychology: Applied, 8(3), 147 to 154. https://doi.org/10.1037/1076-898X.8.3.147
- Mayer, R. E. Multimedia Learning, Cambridge University Press. Pre-training, spatial contiguity, and signaling principles. https://www.cambridge.org/core/books/abs/multimedia-learning/pretraining-principle/01791D57F5D4164251269E6DF56A8BF1
- Roediger, H. L., and Karpicke, J. D. (2006). Test-enhanced learning. Psychological Science, 17(3), 249 to 255. https://doi.org/10.1111/j.1467-9280.2006.01693.x
- Butler, A. C., and Roediger, H. L. (2008). Feedback enhances the positive effects and reduces the negative effects of multiple-choice testing. Memory and Cognition, 36(3), 604 to 616. https://doi.org/10.3758/MC.36.3.604
- Garg, A. X., Norman, G., and Sperotable, L. (2001). How medical students learn spatial anatomy. The Lancet, 357, 363 to 364. https://doi.org/10.1016/S0140-6736(00)03649-7
- Yammine, K., and Violato, C. (2015). A meta-analysis of the educational effectiveness of three-dimensional visualization technologies in teaching anatomy. Anatomical Sciences Education, 8(6), 525 to 538. https://doi.org/10.1002/ase.1510
- W3C. Web Content Accessibility Guidelines (WCAG) 2.2. https://www.w3.org/TR/WCAG22/
- W3C. Content Security Policy Level 3. https://www.w3.org/TR/CSP3/
