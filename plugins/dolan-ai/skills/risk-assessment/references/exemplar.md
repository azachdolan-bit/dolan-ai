# Risk assessment exemplars, fictional, annotated

Read for shape, after the facts are confirmed. Never copy a hazard or a control from here into a sheet. `risk_check.py` fails a hazard lifted from this file.

## Strong: a neighborhood yard sale day on a cul de sac

Facts gave 14 households selling, about 120 shoppers over the morning, shoppers parking along the curb, two households selling furniture, and last year a shopper backed into a table while parking. The sale coordinator walked the street the week before. Phases: setup, sale, teardown. Six hazards found. Three shown, with the parts volunteers write least often.

Summary for the approver, written last:

> The highest residual is Medium, set by hazard 1, a reversing car striking a shopper at a driveway table. The neighborhood association president signs. Before signing, the association confirms the barricades are free on sale day, and the fire department answers whether a closed bulb still lets an engine turn around.

| # | Phase | Hazard | Who might be harmed and how | Sev | Like | Initial | Controls | Sev | Like | Residual |
|---|---|---|---|---|---|---|---|---|---|---|
<!-- lifted -->
| 1 | Sale | A shopper backing out of a curb space strikes a person browsing a driveway table [N3] [N4] | Shoppers and children at driveway tables, struck by a reversing car | Severe | Possible | High | C1, C2 | Severe | Unlikely | Medium |
| 2 | Setup | Two neighbors carrying a dresser down a driveway lose their grip on the slope [N5] | Sellers carrying furniture, crushed fingers or a strained back | Serious | Possible | Medium | C3 | Serious | Unlikely | Low |
| 3 | Sale | A seller sits in full sun at an unshaded table through the late morning [N6] | Older sellers, heat exhaustion | Serious | Possible | Medium | C4, C5 | Serious | Unlikely | Low |

Ratings:

1. Severity severe: a car striking a person on foot [N3]. Likelihood possible: a shopper backed into a table last year [N3]. Residual severe unlikely: C1 takes cars out of the bulb and C2 sets tables back from the curb that remains [N4] [N7].
2. Severity serious: a dresser falling on hands or feet [N5]. Likelihood possible: two households sell furniture down sloped driveways [N5]. Residual serious unlikely: C3 the dolly carries the weight [N5].
3. Severity serious: heat exhaustion in an older seller [N6]. Likelihood possible: the south side tables have no shade after mid morning [N6]. Residual serious unlikely: C4 shades the tables and C5 rotates sellers [N6].

| ID | Hazard | Control | Kind | Who | By when | Done | Basis |
|---|---|---|---|---|---|---|---|
| C1 | 1 | Close the cul de sac bulb to parking with the association's barricades | remove | Sale coordinator | Sale day, 7 a.m. | no | N3, N7 |
| C2 | 1 | Set every table at least one car length back from the curb | separate | Each household | Sale day, 7:30 a.m. | no | N4 |
| C3 | 2 | Use the association's furniture dolly for anything one person cannot lift | substitute | Furniture sellers | Sale day, 7 a.m. | no | N5 |
| C4 | 3 | Put a pop up canopy over every table on the south side | separate | Sale coordinator | Sale day, 7:30 a.m. | no | N6 |
| C5 | 3 | Rotate sellers off the table every hour | procedure | Each household | During the sale | no | N6 |

C1 creates a hazard of its own: a closed bulb can stop a fire engine turning. It went on the list as hazard 6, and the question went to the fire department.

Qualified person or authority:

> - Street: the association's street use permit covers the barricades [N8].
> - Fire access: [CONFIRM: ask the fire department whether a closed bulb still lets an engine turn around]

Emergency plan:

> - The sale coordinator calls 911 and gives the street address and "the cul de sac bulb".
> - A seller at the corner house meets responders at the barricade and moves it.
> - The first aid kit is at the coordinator's table, and the coordinator holds it. [CONFIRM: who on the street is trained in first aid]
> - A lost child waits at the coordinator's table. The coordinator tells each household in person.

Stop rule:

> Anyone can stop the sale by telling the coordinator. IF lightning is seen or a car enters the bulb, THEN the coordinator stops the sale and it restarts when the coordinator says the problem is fixed.

Before the sale starts:

> - [ ] C1 Barricades across the bulb
> - [ ] C2 Tables one car length back
> - [ ] C3 Dolly at the furniture houses
> - [ ] C4 Canopies on the south side
>
> The sale coordinator confirms every item by 7:45 a.m. IF a control is not in place, THEN the sale does not start until it is, or the hazard goes back to its Initial rating and the sign off that rating needs.

Annotation. Each hazard names the mechanism, the place, and the condition, and cites the fact it came from. Each names who is hurt and how, by group. The first control for hazard 1 removes the cars, and the second separates the tables. Severity stayed Severe because a car is still on the street, and the sheet says Medium, not Low. Each residual reason names the control that moved it. Every control has a role, a time, and a fact behind it. The number "one car length" is the households' own rule from N4, not a figure the tool chose. The control that closed the bulb was checked for the hazard it created. The open questions are CONFIRM marks, so the sheet cannot pass the final check until each office answers.

## Weak (annotated)

| # | Phase | Hazard | Who might be harmed and how | Sev | Like | Initial | Controls | Sev | Like | Residual |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 |  | Traffic | Everyone | Severe | Likely | High | C1 | Minor | Unlikely | Low |
| 2 | Sale | Heat | People | Serious | Likely | High | C2 | Serious | Unlikely | Low |

| ID | Hazard | Control | Kind | Who | By when | Done | Basis |
|---|---|---|---|---|---|---|---|
| C1 | 1 | Remind drivers to go slow | procedure | | TBD | no | |
| C2 | 2 | Be careful in the heat, 5% chance of heat illness | procedure | Sellers | | no | |

Qualified person or authority: None needed.

Line 1: no phase. "Traffic" is a category, and "Everyone" names no group and no harm. Severity fell from Severe to Minor on a reminder. Line 2: "be careful" is an intention, and the 5% is a number no fact gave. Neither control has a role, a real date, or a basis. "None needed" decides a legal question the tool never decides. The checker fails all of it.
