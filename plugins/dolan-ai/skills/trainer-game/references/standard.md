# The trainer-game standard

Chosen 30 Nov 26 under the build rule that each new skill is researched before it is built. Zach asked for the build to run on its own, so this standard was written here for his review rather than waiting for an okay.

## What the research changed

| Finding | Source | What the tool does |
|---|---|---|
| Worked examples help novices most at the start. Fading the worked steps out one by one, toward solving alone, beats switching all at once. | Renkl and Atkinson, 2003. Renkl, Atkinson, and Grosse, 2004 | Coached mode fades in three stages: the first third of the decisions is worked (the coach shows the answer and why before the learner picks), the middle third offers a hint on request, the last third is answered alone. |
| Practice testing beats restudying. | Roediger and Karpicke, 2006 | Every decision in both modes is a question the learner answers, never a page to read. |
| Elaborated feedback (what is right, and why, from the source) beats right or wrong alone. Feedback comes in small pieces. | Shute, 2008 | Every answer shows the source's rule, its verbatim line, and its locator, in one short card. In coached mode a wrong pick is refused and the learner tries again. |
| Novices perform better when told to be accurate than when told to be fast. Experts show the reverse. | Beilock, Bertenthal, McCoy, and Carr, 2004 | Timed mode unlocks after one full coached run. Coached is the default. The first screen also offers a deliberate skip to timed for a learner who already knows the procedure. |
| Gamification has a positive, medium effect on learning. Points and levels are among its common elements. | Sailer and Homner, 2020 | Timed mode scores each decision, adds a time bonus, and names a level. The score is never shown in coached mode. |
| A time limit set by the content must be possible to turn off, or to adjust before it starts over a range of at least ten times the default. | W3C, WCAG 2.2, success criterion 2.2.1 | Before a timed round the learner picks the clock: standard, double, ten times, or off. A longer clock removes the time out, never adds bonus points. Every option is a button, number keys answer, and feedback is announced. |
| A content security policy can forbid every network load a page makes. | W3C, Content Security Policy Level 3 | The page carries `default-src 'none'`. Nothing is fetched at run time. |

What the research changed versus the plan's one line (a trainer game with coached walkthroughs and scoring, rebuilt from a public subject): the user's earlier method was kept. That method is a scenario written as data, decision stops on a timeline, a coached walkthrough that holds the clock and shows how an expert answers, then a scored run with points, a running total, and named levels. Research added the three stage fade inside coached mode, the rule that coached mode comes first and carries no score, the verbatim source line on every answer, the adjustable clock, and a playtest that judges the page's scoring against its own reference arithmetic instead of trusting the page.

## The standard

1. **Source first.** The procedure is captured to a file before any decision is written. A source has a title, a publisher, a license, and an address, or is marked invented for a made up procedure.
2. **Every decision traces to a line.** A decision has a situation, a question, two to five options, one correct option, the rule, a source, a locator, and a verbatim evidence quote that starts at the start of a sentence. The quote runs from a sentence start to a sentence end. The rule's words and numbers are in the quote, numbers in the quote's order. The correct option's numbers are in the quote. Every negation and "should", "must", or "never" in the quote is kept in the rule, on the same word, and a correct option never does what the quote says not to.
3. **Procedure order.** Decisions follow the source's order. The section name is the source's heading.
4. **Coached first, faded.** Coached mode has no clock and no score. It fades from worked to hint to alone across the decisions. A wrong pick is refused with the rule's locator, and the learner tries again.
5. **Timed second, scored by a fixed rule.** One try per decision. Points for a correct answer, a penalty (zero or less) for a wrong one, nothing for a decision the clock ran out on. A time bonus per second left on the standard clock, times the share answered right, only when every decision is answered before the clock ends and the clock is on. The total never goes below zero. The level is the highest threshold the total reaches.
6. **The clock can be changed.** Standard, double, ten times, or off, chosen before the round.
7. **Feedback carries the source.** Every answer, right or wrong, shows the rule, the quote, and the locator. The results list every missed decision the same way.
8. **One offline file.** One HTML file, inline script and style, a content security policy that blocks the network, under 2 MB, no test hook in the page.
9. **Checked by a script that does not trust the page.** `playtest.py` opens the page in a headless Chrome or Edge with its own driver, plays every coached step, plays scored rounds on a virtual clock, and compares the page's score, level, and counts with its own arithmetic from the spec. It also matches the page against the spec field by field. The source-fidelity-reviewer checks the decisions against the source, and the visual-reviewer reads the screenshots.
10. **Labeled when the rules file says so.** The label line sits in the page footer.

## Sources

- Renkl, A., and Atkinson, R. K. (2003). Structuring the transition from example study to problem solving in cognitive skill acquisition: a cognitive load perspective. Educational Psychologist, 38(1), 15 to 22. https://doi.org/10.1207/S15326985EP3801_3
- Renkl, A., Atkinson, R. K., and Grosse, C. S. (2004). How fading worked solution steps works: a cognitive load perspective. Instructional Science, 32, 59 to 82. https://doi.org/10.1023/B:TRUC.0000021815.74806.f6
- Roediger, H. L., and Karpicke, J. D. (2006). Test-enhanced learning. Psychological Science, 17(3), 249 to 255. https://doi.org/10.1111/j.1467-9280.2006.01693.x
- Shute, V. J. (2008). Focus on formative feedback. Review of Educational Research, 78(1), 153 to 189. https://doi.org/10.3102/0034654307313795
- Beilock, S. L., Bertenthal, B. I., McCoy, A. M., and Carr, T. H. (2004). Haste does not always make waste: expertise, direction of attention, and speed versus accuracy in performing sensorimotor skills. Psychonomic Bulletin and Review, 11(2), 373 to 379. https://doi.org/10.3758/BF03196585
- Sailer, M., and Homner, L. (2020). The gamification of learning: a meta-analysis. Educational Psychology Review, 32(1), 77 to 112. https://doi.org/10.1007/s10648-019-09498-w
- W3C. Understanding Success Criterion 2.2.1: Timing Adjustable. https://www.w3.org/WAI/WCAG22/Understanding/timing-adjustable.html
- W3C. Content Security Policy Level 3. https://www.w3.org/TR/CSP3/
