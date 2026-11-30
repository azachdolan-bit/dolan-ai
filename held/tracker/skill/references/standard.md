# The tracker standard

Chosen 29 Nov 26 under the build rule that each new skill is researched before it is built. The user asked for the build to run on its own, so this standard was chosen while the user was away and is written here for the user's review.

## Contents

- What the research found
- What the research changed
- The standard
- The preponderance rule, worked
- Sources

## What the research found

| Finding | Source | What the tool does |
|---|---|---|
| Preponderance of the evidence is "the degree of relevant evidence that a reasonable person, considering the record as a whole, would accept as sufficient to find that a contested fact is more likely to be true than untrue." | 5 CFR 1201.4(q), Merit Systems Protection Board (public domain) | A level holds the preponderance only when more than half of the rated observations for that criterion sit at it. A plurality is not enough. |
| Formulaic or numerical processes that calculate ratings and preclude professional judgment are inconsistent with the framework. Evaluators look for trends and patterns across evidence gathered over the whole cycle. | Massachusetts Department of Elementary and Secondary Education, Rating Educator Performance (cited by name) | The tracker shows where the evidence falls. It never writes the rating. The user writes the rating in "Your rating", and a reason whenever that rating differs from the evidence reading or the reading is split or thin. |
| One district averaged four domain scores. Three domains at Proficient (3) and one at Unsatisfactory (1) averaged 2.5, which its score bands rated Needs Improvement. | Illinois State Board of Education, PEAC Guidance Document 15-4, 10 Jun 15 | No average anywhere. A workbook with an AVERAGE formula fails the check. With three of four at Proficient, the reading is Proficient. |
| Rubric levels are an ordinal scale. The median and percentiles fit an ordinal scale. The mean assumes equal intervals the scale does not have. | Stevens, 1946, Science | Levels are counted, never added or divided. |
| A rating rests on evidence tied to the documented standards, across the entire appraisal period. Recency bias overweights recent events. Halo and horn effects let one strength or weakness color every rating. | OPM, Supervisor's Quick Guide to Rating an Employee's Performance, Jul 26 (public domain) | Every observation is one criterion, one date, one level, and the evidence. Each criterion is read separately. The check warns when most of a person's observations fall in the last quarter of the period. |
| A single observation cannot support a high stakes rating. Reliability rises with more lessons and more observers. | MET Project, Ensuring Fair and Reliable Measures of Effective Teaching, 2013 | A criterion with fewer than three observations reads "Too few", never a level. The minimum sits on the About sheet. The user can change it, never under two. |
| Useful records are of specific observed behavior in a stated situation, written down near the time, not general traits. | Flanagan, 1954, The critical incident technique, Psychological Bulletin | Evidence is what was seen or heard, in the user's words, at least four words, never padded. The check fails evidence copied from the descriptor and warns on trait words such as "lazy" or "great attitude". |
| Most audited spreadsheets carry errors. Range omission, a SUM that misses rows added later, is a common one. | Panko, What We Know About Spreadsheet Errors, Journal of End User Computing, 1998, revised 2008 | Every total is a formula. The check evaluates each formula in code, confirms its range covers every data row, and recounts the data independently. A row below the totals fails. `update.py` rewrites the ranges. |

## What the research changed

The plan's line was "an observation log scored against a rubric by preponderance, never by average". Two things changed. The legal definition sets the bar at more than half, so a plurality (two of four at one level, one each at two others) reads Split, not a rating. The Massachusetts guidance rules out a formula that decides the rating, so the tracker computes an evidence reading and the user writes the rating. Averaging was not only dropped. It now fails the check, and the MET finding that averaging many observations reduces noise is answered by the minimum count instead: more observations, read by preponderance, not a mean of a few.

## The standard

1. The rubric comes from the user's own source: the organization's published rubric, the coach's handbook, the posted job standards. Every descriptor is that source's words and passes a verbatim check against the captured file. A rubric with no source is not built.
2. Another person is a working label (`<VOLUNTEER_1>`, `<PLAYER_A>`), never a name. The check fails a name in a person cell and warns on a capitalized word in evidence that looks like one. The user keeps the key to the labels off the session.
3. One observation is one row: date, person, criterion, level, evidence. The date is inside the period and not after today. The level is one the rubric names. The evidence is what was seen or heard, in the user's words, never padded or reworded.
4. The evidence reading for a person and a criterion is a live formula on the Log, and the check computes the same reading in code: with fewer observations than the minimum (three by default), "Too few". When one level holds more than half the observations, that level. Otherwise "Split". The count at each level sits beside the reading.
5. No average, no weighted score, no overall rating the source does not define. Levels are counted.
6. The user writes the rating. A rating that differs from the reading, or one written on a Split or Too few reading, carries a reason. The check fails it otherwise.
7. Attendance trackers, accountability sheets, rosters, and packing lists carry their totals as formulas. The check evaluates every formula, confirms each range covers every data row, and compares it with an independent recount. A typed total, a short range, or a row below the totals fails.
8. The tracker is a workbook saved through the save gate. Every update is built in `00 Inbox`, checked, and saved again, with the old copy in `_archive`.
9. When the rules file says to label, the label line sits at the top of the About sheet, in every sheet's footer, and in the file properties.

## The preponderance rule, worked

| Observations for one criterion | Reading | Why |
|---|---|---|
| Proficient, Proficient, Proficient, Not yet | Proficient (3 of 4) | more than half. Scored 3, 3, 3, 1, the mean is 2.5 |
| Exemplary, Exemplary, Proficient, Developing | Split (4) | two of four is half, not more than half |
| Proficient, Developing | Too few (2 of 3) | under the minimum |
| Developing, Developing, Proficient | Developing (2 of 3) | more than half |

## Sources

- 5 CFR 1201.4(q), definition of preponderance of the evidence. https://www.law.cornell.edu/cfr/text/5/1201.4
- Massachusetts Department of Elementary and Secondary Education. Rating Educator Performance: The Summative Performance Rating. https://www.doe.mass.edu/edeval/resources/implementation/ratingedperformance.docx
- Illinois State Board of Education. PEAC Guidance Document 15-4, Evaluating Teacher Practice and Understanding Summative Ratings, 10 Jun 15. https://www.isbe.net/Documents_PEAC/15-4-summative-ratings.pdf
- Stevens, S. S. (1946). On the theory of scales of measurement. Science, 103(2684), 677 to 680. https://doi.org/10.1126/science.103.2684.677
- U.S. Office of Personnel Management. Supervisor's Quick Guide to Rating an Employee's Performance, 24 Jul 26. https://content.govdelivery.com/attachments/USOPM/2026/07/24/file_attachments/3725025/Quick%20Guide%20Rating%20Employee%20Performance%207-24-2026.pdf
- Bill and Melinda Gates Foundation, MET Project (2013). Ensuring Fair and Reliable Measures of Effective Teaching. https://cepr.harvard.edu/resource/metensuringfairandreliablemeasurespractitionerbriefpdf
- Flanagan, J. C. (1954). The critical incident technique. Psychological Bulletin, 51(4), 327 to 358. https://doi.org/10.1037/h0061470
- Panko, R. R. (1998, revised 2008). What we know about spreadsheet errors. Journal of End User Computing, 10(2). https://arxiv.org/abs/0802.3457
