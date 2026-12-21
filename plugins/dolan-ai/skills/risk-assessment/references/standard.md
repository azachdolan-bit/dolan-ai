# The risk assessment standard

Chosen 30 Nov 26 under the build rule that each rewritten skill is researched before it is built. Zach asked for the build to run on its own, so this standard was chosen while he was away and is written here for his review.

## Contents

- What the research found
- What the research changed
- The choice between HSE and OSHA
- The standard
- The scales and the matrix
- Still not settled
- Sources

## What the research found

| Finding | Source | What the tool does |
|---|---|---|
| Five steps: identify hazards, assess the risks, control the risks, record your findings, review the controls. The leaflet INDG163 named them identify the hazards, decide who might be harmed and how, evaluate the risks and decide on precautions, record your findings and implement them, review your assessment and update if necessary. | HSE web guidance, page 2 (OGL v3.0). INDG163 rev2, 2006, cited by name | The workflow follows the five steps in order. The sheet carries a part for each. |
| INDG163 is withdrawn. Its address now redirects to the web guidance. The 2006 leaflet's own notice allowed reproduction "except for advertising, endorsement or commercial purposes", a narrower grant than the web guidance carries. | hse.gov.uk, checked 30 Nov 26. INDG163 rev2 page 8 | Nothing ships from the leaflet. The extract is from the current web pages only. |
| HSE's Crown material may be reused free of charge in any format or medium under the Open Government License v3.0 (OGL), with HSE's preferred acknowledgment. The OGL allows copying and adapting, requires the attribution statement, grants no right to suggest endorsement, and does not cover logos or third party material. | HSE copyright page. OGL v3.0, The National Archives | `hse-extract.md` ships verbatim with the acknowledgment, no logo, no image, and a line that HSE does not endorse Dolan AI. |
| "For each hazard, think about how employees, contractors, visitors or members of the public might be harmed." Some people have particular requirements: young workers, new or expectant mothers, people with disabilities. | HSE page 2 | Every hazard row names a group of people and how they are hurt. "Everyone" warns. Intake asks about children, older guests, and people with disabilities by group, never by name. |
| Decide what you're already doing, what further action is needed, who carries it out, and when it is needed by. HSE's template adds a Done column, the assessor, the date, and the date of next review. | HSE page 2, page 3, and its 2019 template | The controls table has who, by when, and done. The header has the assessor, the date, and Review by. |
| "can I get rid of the hazard altogether? if not, how can I control the risks so that harm is unlikely?" | HSE page 2 | The first control question for every hazard is whether to remove it. |
| A hierarchy of controls, most effective first: elimination, substitution, engineering controls, administrative controls, PPE. Use a combination when no single method fully protects. Avoid controls that introduce new hazards. | OSHA 3885 page 21, figure from NIOSH (public domain) | Every control carries its kind: remove, substitute, separate, procedure, or gear. A High hazard held only by procedure or gear warns. |
| Evaluate each hazard by "the severity of potential outcomes, the likelihood that an event or exposure will occur, and the number of workers who might be exposed." | OSHA 3885 page 19 | Severity and likelihood are rated per hazard with a stated reason. The header carries the headcount, and the number of people exposed goes into the reason. |
| Investigate "close calls/near misses". Look back at accident records for less obvious hazards. | OSHA 3885 page 15. HSE page 2 | Intake asks what went wrong or nearly went wrong last time. The answer is the best hazard list. |
| "Consider hazards associated with emergency or nonroutine situations." Plans need to cover foreseeable emergencies, assign responsibilities, and procure equipment. Authorities such as local fire and emergency response departments may have additional requirements. | OSHA 3885 pages 15, 19, 22 | Every sheet has an emergency plan. Setup and teardown are phases, because they are the nonroutine work. The sheet tells the user to ask the venue and the local authority what they require. |
| Assign each control to "a specific person or persons with the power or ability to implement the controls", set a target date, and verify that controls work. Review at least annually and when conditions change. | OSHA 3885 page 21 | Every control has a role and a date. The checklist before the event carries every control not yet done. Review by falls inside 12 months, and the review triggers are written down. |
| Risk matrices have poor resolution, can rank a smaller risk above a larger one, and take ambiguous inputs. They should be used with caution and with the judgments in them explained. | Cox, "What's Wrong with Risk Matrices?", Risk Analysis 28(2), 2008 (cited by name) | The matrix sets priority and who signs. It is not a measure of probability. Every rating carries its reason in words. The tool never states a probability or a percentage unless the user's facts or a cited source give it. |
| "Do not just copy an example and put your company name to it." | HSE page 3 | The exemplar is read for shape after the facts are confirmed. The checker fails a hazard lifted from it. |

## What the research changed

The earlier version of this tool built one organization's worksheet to that organization's order: a four by five matrix from the order, a list of residual levels that made an event a special category, a fixed approver for that category, and four required sections for it. The method carries over: the event is split into phases so hazards are found where they happen, each hazard names its mechanism, each is rated before and after controls, a control must change the rating or it is not a control, the checker computes the levels so nobody argues with a matrix, the level decides who signs, the tool never lowers a rating to dodge a signature, the premortem runs before the hazard list, and the red team runs before anyone signs.

Four things are new. Each hazard now says who might be harmed and how, from HSE step 2, which the earlier version never asked. Each control now carries its kind from the hierarchy of controls, and the first question is whether the hazard can be removed. Every hazard and every control now traces to a numbered fact from the user or a numbered source, and the checker fails any number in a rating or a control that the facts and sources do not carry. And the review is a step of its own, with a date and its triggers.

The order's matrix, its special category, and its fixed approver are gone. No civilian standard publishes a required matrix or a required approver. The default three by three matrix below is this tool's convention, labeled as one, and the organization's own matrix and sign off rule replace it through the override file.

## The choice between HSE and OSHA

Both ship. HSE gives the five steps, the "who might be harmed and how" column, and the record. Its steps are written for a small, low risk group, which is what a bake sale or a park cleanup is. OSHA gives what HSE leaves short: the hierarchy of controls by name, the number of people exposed as a factor, near misses as a source of hazards, emergency and nonroutine work, and the control plan with a person and a date. OSHA is public domain and needs no attribution. HSE is under the OGL v3.0 and carries its acknowledgment. HSE spells in British English, so its extract stays in block quotes and the tool's own text stays American. The law each describes is its own country's. The tool reads both as method and never tells a user which law applies to them.

## The standard

1. A risk assessment covers one event or activity, on stated dates, at a stated place, for a stated number of people. The header carries the event, the date in the form "June 6, 2026" (a range for an event of more than one day), the location, the people and their count, the event lead by role, the assessor by role, the Review by date, and the matrix in use.
2. The first line under the header says the sheet is a planning aid, not professional or legal safety advice, and that where a law, the venue, an insurer, or the organization requires a qualified person or a permit, that person or office decides.
3. Every fact comes from the user's notes, the user's answers, what the site walk saw, or a cited source, listed and numbered under Facts (N1, N2) and Sources (S1, S2). Every hazard cites a fact from the user (N). Every control cites the user's fact or a source. The user builds the sheet: a hazard or control the tool thought of goes on it only after the user names it in their own words, as a fact. A gap is a `[CONFIRM: ...]` mark, never a fill.
4. The event is split into phases, setup and teardown always among them, and each hazard sits in the phase where it happens. The event lead walks the site phase by phase before the ratings, or the sheet says nobody could.
5. A hazard line names the mechanism and the condition ("a volunteer slips on the wet bank below the footbridge"), never a category ("slips").
6. Each hazard names who might be harmed and how, by group (volunteers, runners, shoppers, children), never by name.
7. Each hazard is rated for severity and likelihood on the scales below, before controls (Initial) and with all its controls (Residual). The level comes from the matrix. The Ratings part gives one line per hazard: a reason for the initial severity, a reason for the initial likelihood, and, where the residual moved, a residual reason naming the control and the fact that moved it.
8. No probability, percentage, or rate appears unless the user's facts or a cited source give it. Every number in a hazard, a ratings line, or a control appears in the header or in a fact or source that line cites.
9. Every control has an ID, the hazard it serves, what is done, its kind (remove, substitute, separate, procedure, gear), the role who does it, by when, and whether it is done. All five kinds are asked in order, remove first. A control is an action someone takes at a time. Brief, remind, ensure, tell, ask, and be careful are intentions, and the control is the action the briefed person takes. Done is yes only when the control is in place on the day the sheet is signed. Each control is checked for a new hazard it creates (OSHA 3885 page 21).
10. A residual rating better than the initial needs a control. A severity drop needs a control of the kind remove, substitute, separate, or gear, and its residual reason says how it limits the worst outcome. Gear alone never lowers the worst severity. A residual never rates worse than its initial.
11. The highest residual level decides who signs, from the sign off table. A High residual is signed in writing, after every office named under Qualified person or authority has answered and the answer is a numbered fact. The tool never lowers a rating to change who signs. A lower level is earned by a control. Where the assessor would also sign, a second person reads the sheet first. The sheet carries a Signed part: who signed by role, the date, and the open CONFIRM marks at signing.
12. The sheet names every requirement that a law, the venue, an insurer, or the organization may set for a qualified person or a permit, as a fact the user gave or a question for that office. The tool never decides that nothing is required.
13. Every sheet has an emergency plan: who calls emergency services and how, where responders are met, where the first aid kit is and who holds it, and how people are told. It asks who on site is trained in first aid, whether there is a defibrillator and where, what happens for a lost child, and how emergency vehicles get in past any barrier the controls add. Any residual at Medium or High adds a stop rule: anyone present can stop the event, the signal, the conditions that require a stop, and what happens before it restarts.
14. Every control not yet done is on the checklist for the day of the event. The checklist names who confirms it before the start. A control not in place stops the start, or its hazard goes back to its Initial rating and the sign off that rating needs.
15. The sheet carries a Review by date after the event and within 12 months of it, and the triggers for an earlier review: a change to the plan, a near miss, an injury, or a control that did not work. After the event, what happened that the sheet did not carry is recorded.
16. The people who carry out the controls read the sheet before it goes to the signer, and each role gets its own controls as a list (HSE: involve your employees. OSHA 3885: solicit workers' input).
17. The organization's own form, matrix, level words, and sign off rule, from `Overrides/risk-assessment.md` or the Reference folder, outrank this standard, and the difference is named once.

## The scales and the matrix

The words come from HSE ("how likely it is that someone could be harmed and how serious it could be") and OSHA ("the severity of potential outcomes, the likelihood"). The three steps on each scale are this tool's convention, labeled as one.

Severity, the worst credible outcome for this hazard:
- Severe: could cause death or serious physical harm (OSHA's words for serious hazards)
- Serious: an injury that needs treatment beyond first aid on site
- Minor: first aid on site at most, or none

Likelihood, for this event, these people, and this place, from the user's history and the conditions:
- Likely: has happened at this event or one like it, or the conditions make it expected
- Possible: could happen at this event and has happened somewhere like it
- Unlikely: could happen, with no history and no condition that invites it

| Severity | Unlikely | Possible | Likely |
|---|---|---|---|
| Severe | Medium | High | High |
| Serious | Low | Medium | High |
| Minor | Low | Low | Medium |

The default sign off table. The organization's own replaces it.

| Highest residual | Signs |
|---|---|
| Low | the event lead |
| Medium | the organization's approver |
| High | the organization's approver, in writing |

## Still not settled

- Whether the three by three default is right for every group. A group with its own matrix uses it through the override file. The checker reads a `## Matrix` table of any size and either order, and level words from a `## Levels` list, least first.
- Whether a High residual should ever run. OSHA 3885 says to eliminate or control serious hazards immediately. The default lets a High residual run with written sign off, and the signer accepts that choice in writing.
- Whether gear may lower severity at all. The default lets it lower a Serious or Minor rating with a reason, never the worst.
- Who "the organization's approver" is for a group with no elected leaders. The intake asks. Where nobody is named, the sign off line is a CONFIRM mark.

## Sources

- Health and Safety Executive. Managing risks and risk assessment at work, web guidance, pages 1 to 3, read 30 Nov 26. OGL v3.0. https://www.hse.gov.uk/simple-health-safety/risk/steps-needed-to-manage-risk.htm
- Health and Safety Executive. Risk assessment template, 2019. https://www.hse.gov.uk/simple-health-safety/risk/risk-assessment-template-and-examples.htm
- Health and Safety Executive. Copyright. https://www.hse.gov.uk/help/copyright.htm
- The National Archives. Open Government License v3.0, at the address below.

> https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/

- Health and Safety Executive. Five steps to risk assessment, INDG163 rev2, June 2006. Withdrawn. Cited by name. The copy the build plan named: https://richmond.gov.uk/media/3045/5_steps_to_risk__8230_essment_hse.pdf
- Occupational Safety and Health Administration. Recommended Practices for Safety and Health Programs, OSHA 3885, October 2016. Public domain. https://www.osha.gov/sites/default/files/publications/OSHA3885.pdf
- U.S. Department of Labor. Copyright and reuse. https://www.dol.gov/general/aboutdol/copyright
- Cox, L. A. What's Wrong with Risk Matrices? Risk Analysis 28(2), 497 to 512, 2008. Cited by name. https://doi.org/10.1111/j.1539-6924.2008.01030.x
