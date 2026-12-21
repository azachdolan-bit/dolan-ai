#!/usr/bin/env python3
"""Deterministic evals for the risk-assessment skill: the risk checker on a golden sheet, a broken sheet, and a
sheet that passes with warnings, single rules on small sheets, the override matrix, and the skill's wiring (the
standard, the two verbatim extracts, the house steps). Exit 0 = all pass. Written before the skill."""
import glob, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "risk-assessment")
CHECK = os.path.join(SK, "scripts", "risk_check.py")
IN = os.path.join(H, "risk-assessment", "inputs")
res = []


def run(path, *a):
    if not os.path.exists(CHECK):
        return subprocess.CompletedProcess([], 9, "risk_check.py missing", "")
    return subprocess.run([sys.executable, CHECK, path, *a], capture_output=True, text=True, encoding="utf-8")


def tmp(text, suffix=".md"):
    with tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding="utf-8") as f:
        f.write(text)
    return f.name


def body(text, *a):
    p = tmp(text)
    r = run(p, *a)
    os.unlink(p)
    return r


def has(r, *needles):
    out = r.stdout.lower()
    missing = [n for n in needles if n.lower() not in out]
    if missing:
        print("  not found:", missing)
    return not missing


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


# A small sheet on a neighborhood plant swap. Each single rule test changes one thing.
MIN = """# Risk assessment: Neighborhood Plant Swap

Event: Plant swap on the library lawn
Date: May 9, 2026
Location: Library lawn, Oak Avenue branch
People: 6 volunteers, about 60 neighbors
Event lead: Swap organizer
Assessed by: Swap organizer
Review by: April 2027
Matrix: default

This sheet is a planning aid, not professional or legal safety advice. Where a law, the venue, an insurer, or the organization requires a qualified person or a permit, that person or office decides.

## Summary for the approver

The highest residual is Low, set by hazard 1. The event lead signs. The library answers the venue question first.

## Facts

- N1: The swap runs 10 a.m. to 1 p.m. on the lawn.
- N2: Neighbors carry potted plants up the 4 library steps from the street.
- N3: Last year a neighbor dropped a clay pot on the steps.
- N4: The library lends a wheeled cart.

## Sources

- S1: none

## Phases

1. Setup
2. Swap
3. Teardown

## Scales and matrix

Severity: Severe, could cause death or serious physical harm. Serious, an injury that needs treatment beyond first aid on site. Minor, first aid on site at most.
Likelihood: Likely, has happened at this event or one like it, or the conditions make it expected. Possible, could happen here and has happened somewhere like it. Unlikely, could happen, with no history and no condition that invites it.

| Severity | Unlikely | Possible | Likely |
|---|---|---|---|
| Severe | Medium | High | High |
| Serious | Low | Medium | High |
| Minor | Low | Low | Medium |

## Hazards

| # | Phase | Hazard | Who might be harmed and how | Sev | Like | Initial | Controls | Sev | Like | Residual |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Swap | A neighbor carrying a heavy pot misses a step on the library steps [N2] [N3] | Neighbors carrying plants, a fall on the steps | Serious | Possible | Medium | C1 | Serious | Unlikely | Low |

## Ratings

1. Severity serious: a fall on stone steps while carrying a pot [N2]. Likelihood possible: a pot was dropped there last year [N3]. Residual serious unlikely: C1 the cart replaces carrying pots up the steps [N4].

## Controls

| ID | Hazard | Control | Kind | Who | By when | Done | Basis |
|---|---|---|---|---|---|---|---|
| C1 | 1 | Stage the library cart at the curb and roll pots up the side ramp | substitute | Swap organizer | May 9, 10 a.m. | no | N4 |

## Highest residual: Low

## Sign off: the event lead

## Qualified person or authority

- Venue: [CONFIRM: ask the library whether it requires anything for an event on its lawn]

## Emergency plan

- The swap organizer calls 911 and gives the branch street address.
- A volunteer meets responders at the front steps.
- The first aid kit is at the library front desk.
- The organizer tells each table in person.

## Before the event starts

- [ ] C1 Library cart at the curb

The swap organizer confirms every item before the start. IF a control is not in place, THEN the event does not start until it is, or the hazard goes back to its Initial rating and the sign off that rating needs.

## Signed

Signed by: the event lead (not yet signed)

## Review

Review by April 2027. Review sooner after any change to the layout, any near miss or injury, or any control that did not work.
"""
HROW = "| 1 | Swap | A neighbor carrying a heavy pot misses a step on the library steps [N2] [N3] | Neighbors carrying plants, a fall on the steps | Serious | Possible | Medium | C1 | Serious | Unlikely | Low |"
CROW = "| C1 | 1 | Stage the library cart at the curb and roll pots up the side ramp | substitute | Swap organizer | May 9, 10 a.m. | no | N4 |"
STOP = "\n## Stop rule\n\nAnyone can stop the swap by telling the organizer. The organizer closes the tables until the problem is fixed.\n"


def mod(*pairs, extra=""):
    t = MIN
    for a, b in pairs:
        assert a in t, a
        t = t.replace(a, b)
    return t + extra


# 1. The golden sheet passes and names its count and highest residual
r = run(os.path.join(IN, "bakesale_good.md"))
res.append(("bakesale_good passes with 4 hazards and a highest residual of Medium", r.returncode == 0 and has(r, "4 hazards", "highest residual medium")))

# 2. The broken sheet fails for the stated reasons
r = run(os.path.join(IN, "fivek_bad.md"))
res.append(("fivek_bad fails on the header and the disclaimer: no Assessed by, no Review by, no count of people, no advice line",
            r.returncode == 1 and has(r, "assessed by", "review by", "count", "professional or legal safety advice")))
res.append(("fivek_bad fails on hazard rows: no phase, no one named as harmed, a level the matrix does not give, an improvement with no control, a residual worse than initial",
            has(r, "hazard 1: no phase", "who might be harmed", "hazard 2: initial", "hazard 3: residual improved", "hazard 5: residual")))
res.append(("fivek_bad fails on a severity drop held only by a procedure and on a category for a hazard",
            has(r, "hazard 4: severity", "category")))
res.append(("fivek_bad fails on ratings: a missing ratings line, an invented likelihood number, a reason with no fact",
            has(r, "no ratings line for hazard 4", "10%", "invent", "ratings line 1")))
res.append(("fivek_bad fails on controls: an intention, no who, an unresolved fact, a number no fact carries, a name, a kind not in the hierarchy, a hazard that does not exist",
            has(r, "c1", "intention", "c2: no who", "n12", "50", "alvarez", "common sense", "hazard 9")))
res.append(("fivek_bad fails on the plan: controls missing from the checklist, the highest residual line, the sign off line, no emergency plan, no stop rule, no qualified person part, a dash",
            has(r, "c2 is not done", "highest residual line", "in writing", "emergency plan", "stop rule", "qualified person", "dash")))
res.append(("fivek_bad warns on a street with no permit question and a review with no triggers", has(r, "street", "trigger")))

# 3. A sheet that passes with warnings
r = run(os.path.join(IN, "cleanup_warn.md"))
res.append(("cleanup_warn passes with a highest residual of High", r.returncode == 0 and has(r, "highest residual high")))
res.append(("cleanup_warn warns on Everyone, a High hazard held by gear and procedure, a creek with no permit question, open CONFIRM marks",
            has(r, "everyone", "hierarchy", "creek", "1 confirm mark")))

# 4. Single rules on small sheets
r = body(MIN)
res.append(("a minimal sheet passes clean", r.returncode == 0 and has(r, "1 hazards", "highest residual low")))
r = body(mod((HROW, HROW.replace("| Possible | Medium |", "| Possible | High |"))))
res.append(("an initial level the matrix does not give fails", r.returncode == 1 and has(r, "initial", "matrix")))
r = body(mod((HROW, HROW.replace("| C1 |", "| none |")), (CROW, CROW.replace("| C1 | 1 |", "| C1 | 2 |"))))
res.append(("a residual that improves with no control fails", r.returncode == 1 and has(r, "residual improved")))
r = body(mod(("Likelihood possible: a pot was dropped there last year [N3].", "Likelihood possible: about 1 in 20 carriers stumble [N3].")))
res.append(("a likelihood number that no fact carries fails", r.returncode == 1 and has(r, "20", "invent")))
r = body(mod(("- N4: The library lends a wheeled cart.", "- N4: The library lends a wheeled cart. About 1 in 20 carriers stumbled last year by the organizer's count."),
             ("Likelihood possible: a pot was dropped there last year [N3].", "Likelihood possible: about 1 in 20 carriers stumbled last year [N4].")))
res.append(("a likelihood number the facts carry passes", r.returncode == 0))
r = body(mod((CROW, CROW.replace("roll pots up the side ramp", "roll pots up the side ramp every 15 minutes"))))
res.append(("a number in a control that no fact carries fails", r.returncode == 1 and has(r, "15")))
r = body(mod((CROW, CROW.replace("| N4 |", "| N9 |"))))
res.append(("a basis that names no listed fact fails", r.returncode == 1 and has(r, "n9")))
r = body(mod((HROW, HROW.replace(" [N2] [N3]", ""))))
res.append(("a hazard that cites no fact or source fails", r.returncode == 1 and has(r, "cites no fact")))
r = body(mod((CROW, CROW.replace("| N4 |", "|  |"))))
res.append(("a control with no basis fails", r.returncode == 1 and has(r, "basis")))
r = body(mod((CROW, CROW.replace("| substitute |", "| teamwork |"))))
res.append(("a control kind outside the hierarchy fails", r.returncode == 1 and has(r, "kind")))
r = body(mod((CROW, CROW.replace("Stage the library cart at the curb and roll pots up the side ramp", "Brief neighbors on lifting"))))
res.append(("a control that opens with brief fails as an intention", r.returncode == 1 and has(r, "intention")))
r = body(mod((CROW, CROW.replace("Stage the library cart at the curb and roll pots up the side ramp", "Neighbors be careful on the steps"))))
res.append(("be careful fails as an intention", r.returncode == 1 and has(r, "intention")))
r = body(mod((HROW, HROW.replace("| Serious | Unlikely | Low |", "| Minor | Unlikely | Low |")), (CROW, CROW.replace("| substitute |", "| procedure |")), ("Residual serious unlikely", "Residual minor unlikely")))
res.append(("a severity drop held only by a procedure fails", r.returncode == 1 and has(r, "severity")))
r = body(mod((HROW, HROW.replace("| Serious | Unlikely | Low |", "| Minor | Unlikely | Low |")), ("Residual serious unlikely", "Residual minor unlikely")))
res.append(("a severity drop held by a substitute passes", r.returncode == 0))
r = body(mod((HROW, HROW.replace("| Serious | Possible | Medium |", "| Severe | Likely | High |").replace("| Serious | Unlikely | Low |", "| Severe | Possible | High |")),
             ("Severity serious", "Severity severe"), ("Likelihood possible:", "Likelihood likely:"), ("## Highest residual: Low", "## Highest residual: High"),
             ("## Sign off: the event lead", "## Sign off: the organization's approver"), ("Residual serious unlikely", "Residual severe possible"), extra=STOP))
res.append(("a High residual signed without in writing fails", r.returncode == 1 and has(r, "in writing")))
r = body(mod((HROW, HROW.replace("| Serious | Possible | Medium |", "| Severe | Likely | High |").replace("| Serious | Unlikely | Low |", "| Severe | Possible | High |")),
             ("Severity serious", "Severity severe"), ("Likelihood possible:", "Likelihood likely:"), ("## Highest residual: Low", "## Highest residual: High"),
             ("## Sign off: the event lead", "## Sign off: the organization's approver, in writing"), ("Residual serious unlikely", "Residual severe possible"), extra=STOP))
res.append(("a High residual signed in writing with a stop rule passes", r.returncode == 0 and has(r, "highest residual high")))
r = body(mod((HROW, HROW.replace("| Serious | Unlikely | Low |", "| Serious | Possible | Medium |")), ("## Highest residual: Low", "## Highest residual: Medium"),
             ("## Sign off: the event lead", "## Sign off: the organization's approver"), ("Residual serious unlikely", "Residual serious possible")))
res.append(("a Medium residual with no stop rule fails", r.returncode == 1 and has(r, "stop rule")))
r = body(mod((HROW, HROW.replace("| Serious | Unlikely | Low |", "| Serious | Possible | Medium |")), ("## Highest residual: Low", "## Highest residual: Medium"), ("Residual serious unlikely", "Residual serious possible"), extra=STOP))
res.append(("a Medium residual signed by the event lead fails", r.returncode == 1 and has(r, "sign off")))
r = body(mod(("- [ ] C1 Library cart at the curb\n", "")))
res.append(("a control not done and not on the checklist fails", r.returncode == 1 and has(r, "c1 is not done")))
r = body(mod(("| no | N4 |", "| yes | N4 |"), ("## Before the event starts\n\n- [ ] C1 Library cart at the curb\n", "")))
res.append(("every control done needs no checklist", r.returncode == 0))
r = body(mod(("Review by: April 2027", "Review by: August 2027")))
res.append(("a Review by date past 12 months fails", r.returncode == 1 and has(r, "12 months")))
r = body(mod(("Review by: April 2027\n", "")))
res.append(("no Review by fails", r.returncode == 1 and has(r, "review by")))
r = body(mod(("This sheet is a planning aid, not professional or legal safety advice. Where a law, the venue, an insurer, or the organization requires a qualified person or a permit, that person or office decides.\n", "")))
res.append(("no advice line fails", r.returncode == 1 and has(r, "professional or legal safety advice")))
r = body(mod(("| Swap organizer | May 9", "| Ms. Okafor | May 9")))
res.append(("a courtesy title and surname fails", r.returncode == 1 and has(r, "okafor")))
r = body(mod(("A volunteer meets responders", "Priya meets responders")))
res.append(("a first name fails", r.returncode == 1 and has(r, "priya")))
r = body(mod(("People: 6 volunteers, about 60 neighbors", "People: volunteers and neighbors")))
res.append(("a People line with no count fails", r.returncode == 1 and has(r, "count")))
r = body(mod(("- N4: The library lends a wheeled cart.", "- N4: The library lends a wheeled cart.\n- N5: The organizer brings a grill for hot dogs.")))
res.append(("a grill with no permit question warns and passes", r.returncode == 0 and has(r, "grill", "permit")))
r = body(mod(("## Emergency plan\n\n- The swap organizer calls 911 and gives the branch street address.\n- A volunteer meets responders at the front steps.\n- The first aid kit is at the library front desk.\n- The organizer tells each table in person.\n", "## Emergency plan\n\nWe will handle it.\n")))
res.append(("an emergency plan with no content fails", r.returncode == 1 and has(r, "emergency plan")))
r = body(mod(("Event: Plant swap on the library lawn", "Event: Plant swap on the library lawn " + chr(0x2014) + " spring")))
res.append(("an em dash fails", r.returncode == 1 and has(r, "dash")))
r = body(mod(("## Highest residual: Low", "## Highest residual: Medium")))
res.append(("a highest residual line that disagrees with the rows fails", r.returncode == 1 and has(r, "highest residual line")))

r = body(mod(("| Serious | Low | Medium | High |", "| Serious | Low | Low | High |")))
res.append(("a printed matrix that differs from the matrix in use fails", r.returncode == 1 and has(r, "matrix printed")))
r = body(mod(("## Scales and matrix\n", "## Scale notes\n")))
res.append(("no printed matrix warns and passes", r.returncode == 0 and has(r, "scales and matrix")))
r = body(mod(("## Summary for the approver\n", "## Approver notes\n")))
res.append(("no summary for the approver warns and passes", r.returncode == 0 and has(r, "summary for the approver")))

# Rules added after the red team
DEFAULT_TABLE = "| Severity | Unlikely | Possible | Likely |\n|---|---|---|---|\n| Severe | Medium | High | High |\n| Serious | Low | Medium | High |\n| Minor | Low | Low | Medium |"
r = body(mod(("Likelihood possible: a pot was dropped there last year [N3].", "Likelihood possible: a five percent chance a carrier stumbles [N3].")))
res.append(("a spelled out likelihood (five percent) fails", r.returncode == 1 and has(r, "percent", "invent")))
r = body(mod(("Likelihood possible: a pot was dropped there last year [N3].", "Likelihood possible: a pot was dropped on one of 7 steps last year [N3].")))
res.append(("a number no cited fact carries fails", r.returncode == 1 and has(r, "ratings line 1", "'7'")))
r = body(mod(("## Ratings", "| 1a | Swap | A child falls into the library fountain [N2] | Children, a fall into water | Severe | Likely | High | none | Severe | Likely | High |\n\n## Ratings")))
res.append(("a hazard row with an ID that is not a whole number fails", r.returncode == 1 and has(r, "1a")))
r = body(mod(("1. Setup\n", "")))
res.append(("no setup phase fails", r.returncode == 1 and has(r, "setup")))
r = body(mod((CROW, CROW.replace("Stage the library cart at the curb and roll pots up the side ramp", "Ask neighbors to watch their step"))))
res.append(("a control that opens with ask fails as an intention", r.returncode == 1 and has(r, "intention")))
r = body(mod((CROW, CROW.replace("Stage the library cart at the curb and roll pots up the side ramp", "Volunteers remind neighbors to use the ramp"))))
res.append(("remind anywhere in a control fails as an intention", r.returncode == 1 and has(r, "intention")))
r = body(mod((CROW, CROW.replace("Stage the library cart at the curb and roll pots up the side ramp", "Warning cones block the steps and route pots to the side ramp").replace("| substitute |", "| separate |"))))
res.append(("warning cones are not an intention", r.returncode == 0))
r = body(mod((CROW, CROW.replace("| May 9, 10 a.m. |", "| TBD |"))))
res.append(("TBD as a by when fails", r.returncode == 1 and has(r, "tbd")))
r = body(mod((CROW, CROW.replace("| May 9, 10 a.m. |", "| May 8, 5 p.m. [CONFIRM: proposed] |"))))
res.append(("coach: a control the tool proposed fails; the tool asks and the user's answer becomes a fact", r.returncode == 1 and has(r, "proposed", "ask the user")))
r = body(mod((CROW, CROW.replace("| May 9, 10 a.m. |", "| [CONFIRM: the swap organizer has not set the time yet] |"))))
res.append(("coach: an open question the user has not answered yet still passes as a CONFIRM mark", r.returncode == 0))
r = body(mod(("- Venue: [CONFIRM: ask the library whether it requires anything for an event on its lawn]", "- None needed.")))
res.append(("a qualified person part that decides nothing is required fails", r.returncode == 1 and has(r, "never decides")))
r = body(mod(("- A volunteer meets responders at the front steps.\n", "")))
res.append(("an emergency plan with no meeting point fails", r.returncode == 1 and has(r, "where responders are met")))
r = body(mod(("A volunteer meets responders at the front steps.", "A volunteer meets responders at gate 7.")))
res.append(("an emergency plan number no fact carries fails", r.returncode == 1 and has(r, "emergency plan", "'7'")))
r = body(mod((HROW, HROW.replace("| Serious | Unlikely | Low |", "| Serious | Possible | Medium |")), ("## Highest residual: Low", "## Highest residual: Medium"), ("## Sign off: the event lead", "## Sign off: the organization's approver"), ("Residual serious unlikely", "Residual serious possible"),
         extra="\n## Stop rule\n\nOnly the swap organizer decides whether the swap stops, and the tables close until it is fixed.\n"))
res.append(("a stop rule that does not let anyone stop fails", r.returncode == 1 and has(r, "anyone")))
r = body(mod(("This sheet is a planning aid, not professional or legal safety advice. Where a law, the venue, an insurer, or the organization requires a qualified person or a permit, that person or office decides.\n", ""), ("## Review\n", "## Review\n\nThis sheet is not professional or legal safety advice.\n")))
res.append(("an advice line hidden below the header fails", r.returncode == 1 and has(r, "under the header")))
r = body(mod(("Review by: April 2027", "Review by: May 2026")))
res.append(("a Review by in the event's own month passes", r.returncode == 0))
r = body(mod(("Review by: April 2027", "Review by: April 2026")))
res.append(("a Review by before the event fails", r.returncode == 1 and has(r, "after the event")))
r = body(mod(("Location: Library lawn, Oak Avenue branch", "Location: St. Mary's hall lawn, 40 Oak Dr. Springfield"), ("- N1: The swap runs", "- N1: The hall is at 40 Oak Dr. Springfield. The swap runs")))
res.append(("a saint's name and a street are not people's names", r.returncode == 0))
r = body(mod(("Date: May 9, 2026", "Date: May 9 to 10, 2026")))
res.append(("a two day event date is read", r.returncode == 0))
r = body(mod((HROW, HROW.replace(" [N2] [N3]", " [S1]")), ("- S1: none", "- S1: Health and Safety Executive web guidance, page 2")))
res.append(("a hazard that cites only a general source fails", r.returncode == 1 and has(r, "fact from the user")))
r = body(mod((HROW, HROW.replace(" [N2] [N3]", " [CONFIRM: proposed hazard]"))))
res.append(("coach: a hazard the tool proposed fails; only the user's hazards go on the sheet", r.returncode == 1 and has(r, "proposed", "ask the user")))
r = body(mod((HROW, HROW.replace("| Serious | Possible | Medium |", "| Severe | Possible | High |").replace("| Serious | Unlikely | Low |", "| Minor | Unlikely | Low |")), (CROW, CROW.replace("| substitute |", "| gear |")),
             ("Severity serious", "Severity severe"), ("Residual serious unlikely", "Residual minor unlikely")))
res.append(("gear alone lowering the worst severity fails", r.returncode == 1 and has(r, "gear alone")))
r = body(mod((" Residual serious unlikely: C1 the cart replaces carrying pots up the steps [N4].", "")))
res.append(("a residual that moved with no residual reason fails", r.returncode == 1 and has(r, "residual reason")))
r = body(mod(("Residual serious unlikely: C1 the cart", "Residual serious unlikely: the cart")))
res.append(("a residual reason that names no control fails", r.returncode == 1 and has(r, "names none")))
r = body(mod(("## Signed\n\nSigned by: the event lead (not yet signed)\n", "")))
res.append(("no Signed part fails", r.returncode == 1 and has(r, "signed by")))
r = body(mod(("IF a control is not in place, THEN", "IF a control is missing, THEN")))
res.append(("a checklist with no rule for a control not in place fails", r.returncode == 1 and has(r, "not in place")))
r = body(MIN, "--final")
res.append(("--final fails on an open CONFIRM mark", r.returncode == 1 and has(r, "confirm mark", "final")))
r = body(mod(("- Venue: [CONFIRM: ask the library whether it requires anything for an event on its lawn]", "- Venue and the street side steps: the library approved the lawn for May 9 and says the street side steps are its own [N5]."), ("- N4: The library lends a wheeled cart.", "- N4: The library lends a wheeled cart.\n- N5: The library approved the lawn for May 9. The library says the street side steps are its own.")), "--final")
res.append(("--final passes with no open marks and every trigger answered", r.returncode == 0))
OVR_FLIP = """## Matrix

| Severity | Likely | Possible | Unlikely |
|---|---|---|---|
| Minor | Moderate | Tolerable | Tolerable |
| Serious | Substantial | Moderate | Tolerable |
| Severe | Intolerable | Substantial | Moderate |

## Levels

- Tolerable
- Moderate
- Substantial
- Intolerable

## Sign off

| Highest residual | Signs |
|---|---|
| Tolerable | the swap organizer |
| Moderate | the friends of the library board |
| Substantial | the friends of the library board, in writing |
| Intolerable | nobody, the event does not run |
"""
op = tmp(OVR_FLIP)
FLIP_TABLE = OVR_FLIP.split("## Matrix\n\n")[1].split("\n\n")[0]
r = body(mod((HROW, HROW.replace("| Medium |", "| Moderate |").replace("| Low |", "| Tolerable |")), ("## Highest residual: Low", "## Highest residual: Tolerable"), ("## Sign off: the event lead", "## Sign off: the swap organizer"), (DEFAULT_TABLE, FLIP_TABLE)), "--override", op)
res.append(("an override with most likely first, severity least first, and its own level words reads a correct sheet", r.returncode == 0))
r = body(mod((HROW, HROW.replace("| Serious | Possible | Medium |", "| Serious | Unlikely | Tolerable |").replace("| Serious | Unlikely | Low |", "| Serious | Possible | Moderate |")), ("Likelihood possible:", "Likelihood unlikely:"), ("Residual serious unlikely", "Residual serious possible"),
             ("## Highest residual: Low", "## Highest residual: Moderate"), ("## Sign off: the event lead", "## Sign off: the friends of the library board"), (DEFAULT_TABLE, FLIP_TABLE)), "--override", op, )
res.append(("the flipped override still catches a residual worse than its initial", r.returncode == 1 and has(r, "worse")))
os.unlink(op)

# The organization's own matrix and sign off table replace the defaults
OVR = """# Overrides: risk-assessment

## Matrix

| Severity | Rare | Unlikely | Possible | Likely |
|---|---|---|---|---|
| Severe | Medium | High | High | High |
| Serious | Low | Medium | Medium | High |
| Minor | Low | Low | Low | Medium |

## Sign off

| Highest residual | Signs |
|---|---|
| Low | the swap organizer |
| Medium | the friends of the library board |
| High | the friends of the library board, in writing |
"""
op = tmp(OVR)
DEFAULT_TABLE = "| Severity | Unlikely | Possible | Likely |\n|---|---|---|---|\n| Severe | Medium | High | High |\n| Serious | Low | Medium | High |\n| Minor | Low | Low | Medium |"
OVR_TABLE = OVR.split("## Matrix\n\n")[1].split("\n\n")[0]
r = body(mod(("| Serious | Unlikely | Low |", "| Serious | Rare | Low |"), ("## Sign off: the event lead", "## Sign off: the swap organizer"), ("Matrix: default", "Matrix: the friends of the library matrix"), (DEFAULT_TABLE, OVR_TABLE), ("Residual serious unlikely", "Residual serious rare")), "--override", op)
res.append(("an override matrix with a fourth column and its own sign off table is read", r.returncode == 0))
r = body(mod(("| Serious | Unlikely | Low |", "| Serious | Rare | Low |"), ("Matrix: default", "Matrix: the friends of the library matrix"), (DEFAULT_TABLE, OVR_TABLE), ("Residual serious unlikely", "Residual serious rare")), "--override", op)
res.append(("the override's sign off table governs the sign off line", r.returncode == 1 and has(r, "the swap organizer")))
os.unlink(op)

ex = read(os.path.join(SK, "references", "exemplar.md"))
lifted = re.search(r"<!-- lifted -->\s*\n\|[^|]*\|[^|]*\|([^|]+)\|", ex)
if lifted:
    hz = lifted.group(1).strip()
    r = body(mod(("A neighbor carrying a heavy pot misses a step on the library steps [N2] [N3]", hz + " [N2]")))
    res.append(("a hazard lifted from the exemplar fails", r.returncode == 1 and has(r, "lifted")))
else:
    res.append(("the exemplar marks a hazard row the checker treats as lifted", False))
lines = []
for f in ("fivek_bad.md", "cleanup_warn.md"):
    lines += [l for l in run(os.path.join(IN, f)).stdout.splitlines() if l.strip()]
res.append(("checker output carries no semicolons", lines and not any(";" in l for l in lines)))

# 5. The skill's wiring
sk = read(os.path.join(SK, "SKILL.md"))
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
meta = (fm or {}).get("metadata", {}) or {}
res.append(("frontmatter: name risk-assessment, signed tier", (fm or {}).get("name") == "risk-assessment" and meta.get("tier") == "signed"))
res.append(("SKILL.md under 500 lines", 0 < len(sk.splitlines()) < 500))
for h in ("## Standards", "## Your own material", "## What the method stands on", "## Before you draft", "## Workflow", "## Rules", "## Scripts", "## Sources"):
    res.append((f"SKILL.md has {h}", h in sk))
res.append(("standards paragraph points to STANDARDS.md and thirteen standards", "../../STANDARDS.md" in sk and "thirteen standards" in sk))
res.append(("reads Overrides/risk-assessment.md first and says what it changed", "Overrides/risk-assessment.md" in sk and "one line" in sk))
res.append(("reads Reference/Exemplars/risk-assessment/ before the plugin's exemplar", "Reference/Exemplars/risk-assessment/" in sk))
res.append(("searches INDEX.md first", "INDEX.md" in sk))
res.append(("checks the AI policy line", "AI policy" in sk))
res.append(("save gate: 00 Inbox and save_product.py --move", "00 Inbox" in sk and "save_product.py" in sk and "--move" in sk and "_archive" in sk))
res.append(("labeling line", "Drafted with AI assistance (Dolan AI). The author owns the words." in sk and '"Ask me each time" means ask before each product, and the answer covers that product only.' in sk and "ask once" not in sk.lower()))
res.append(("script calls are paths from the skill folder with python3", "python3 <this skill's folder>/scripts/risk_check.py" in sk and not re.search(r"(?<![\w/])python (?!3)", sk)))
res.append(("runs the precision check from think with --directive", "../think/scripts/precision_check.py" in sk and "--directive" in sk))
res.append(("premortem before the hazard list, and the red team before anyone signs", "Assume it already failed" in sk and "red-team" in sk and re.search(r"before the hazard list", sk, re.I) is not None))
res.append(("never invents a likelihood number", re.search(r"never (?:invent|state) a (?:likelihood|probability)", sk, re.I) is not None))
res.append(("not professional or legal safety advice, and a qualified person decides where one is required", "not professional or legal safety advice" in sk and "qualified person" in sk))
res.append(("another person is a role or the working label", "<PERSON>" in sk and "substitute.py" in sk))
res.append(("after the event, capture-lesson records what the sheet did not carry", re.search(r"`capture-lesson`", sk) is not None))

std = read(os.path.join(SK, "references", "standard.md"))
res.append(("standard has the finding table", "| Finding | Source | What the tool does |" in std))
res.append(("standard says what the research changed", "## What the research changed" in std))
res.append(("standard is numbered and sourced with URLs", re.search(r"^1\. ", std, re.M) is not None and len(re.findall(r"https?://", std)) >= 5))
res.append(("standard was chosen while the user was away, for review", "while" in std and "away" in std and "review" in std))
res.append(("standard stands on HSE and OSHA 3885 and records the reuse terms", "HSE" in std and "OSHA 3885" in std and "OGL" in std and "Public domain" in std))
res.append(("a reference over 100 lines carries contents", all(("## Contents" in read(p)) for p in glob.glob(os.path.join(SK, "references", "*.md")) if len(read(p).splitlines()) > 100)))
hse = read(os.path.join(SK, "references", "hse-extract.md"))
res.append(("HSE extract ships verbatim with HSE's acknowledgment", "can I get rid of the hazard altogether?" in hse and "Contains public sector information published by the Health and Safety Executive and licensed under the Open Government Licence." in hse))
osha = read(os.path.join(SK, "references", "osha-extract.md"))
res.append(("OSHA extract ships verbatim with its public domain basis", "Select controls according to a hierarchy that emphasizes engineering solutions (including elimination or substitution) first, followed by safe work practices, administrative controls, and finally PPE." in osha and "17 U.S.C. 105" in osha))
# Coach, not author (Zach, 21 Dec 26: "it needs to be more the user making it, but coaching and assistance is fine"). Written before the change.
INTAKE = read(os.path.join(SK, "references", "intake.md"))
STD = read(os.path.join(SK, "references", "standard.md"))
res.append(("coach: no file tells the tool to mark its own proposals into the sheet", all("[CONFIRM: proposed" not in t for t in (sk, INTAKE, STD))))
res.append(("coach: the description says it coaches and that the user builds the sheet", re.search(r"(?i)coach", (fm or {}).get("description", "")) is not None and re.search(r"(?i)never builds|user builds|you build", (fm or {}).get("description", "")) is not None))
who = sk.split("## Who builds the sheet", 1)[-1].split("\n## ", 1)[0] if "## Who builds the sheet" in sk else ""
res.append(("coach: SKILL.md has a Who builds the sheet section", len(who) > 300))
res.append(("coach: the user names the hazards, the ratings, and the controls", all(w in who.lower() for w in ("hazards", "ratings", "controls")) and re.search(r"(?i)the user (names|builds|decides)", who) is not None))
res.append(("coach: the tool never writes a hazard, a rating, or a control the user did not give", re.search(r"(?i)never (writes|adds) a hazard, a rating, or a control", who) is not None))
res.append(("coach: a gap is coached as a question that points at the user's own fact or the source, never a ready hazard", re.search(r"(?i)question", who) is not None and re.search(r"(?i)never (hands|gives|offers) (the|a) (ready|finished)", who) is not None))
res.append(("coach: the tool challenges a rating against the order's words and the user decides", re.search(r"(?i)challenge", who) is not None and re.search(r"(?i)the user decides", who) is not None))
res.append(("coach: assistance the tool gives: the level from the matrix, the layout, spelling, and the checker", all(w in who.lower() for w in ("matrix", "layout", "checker"))))
res.append(("coach: says once what to do when asked to just write it, then starts the questions", re.search(r"(?i)just (write|build|do) it", who) is not None and "I coach risk assessments" in who))
res.append(("coach: the reason is quoted from the order: personnel exposed to the risks are fully involved [RM-6]", "[RM-6]" in who))
res.append(("coach: the premortem is asked of the user, the tool's own reasons stay a list of questions", re.search(r"(?i)premortem", who) is not None and re.search(r"(?i)never (pasted|copied|put) (into|on) the sheet", who) is not None))
res.append(("coach: the workflow has the user list hazards for each phase before the tool coaches", re.search(r"(?i)the user lists the hazards", sk) is not None))
res.append(("coach: intake says the tool's idea is a question until the user says it in their own words", re.search(r"(?i)own words", INTAKE) is not None and "A tool proposal the user has not confirmed is a question, not a control. Once confirmed, it is a fact." not in INTAKE and re.search(r"(?i)a question until the user", INTAKE) is not None))

# Coach blind round 1 (21 Dec 26) findings. Written before the fix.
res.append(("coach round 1: a busy user who says just build it gets the header and facts filled from their notes and the three sharpest questions from their own facts, so they can answer in minutes", re.search(r"(?i)three sharpest questions", who) is not None and re.search(r"(?i)header and the facts", who) is not None))
res.append(("coach round 1: the reply speaks in the user's terms, never the tool's (no checker, override, or file talk until the sheet is done)", re.search(r"(?i)user's terms", who) is not None and re.search(r"(?i)checker", who) is not None))
res.append(("coach round 1: coaching checks the user's numbers against each other (Marines in the water for each instructor)", re.search(r"(?i)numbers against each other", who) is not None))

# Marine risk management (MCO 5100.29C Volume 2). Written before the build.
USMC = os.path.join(SK, "references", "usmc-matrix.md")
RMREF = read(os.path.join(SK, "references", "usmc-rm.md"))
RM_IDS = set(re.findall(r"^- \*\*\[(RM-[A-Z0-9]+)\]\*\*", RMREF, re.M))
RAW = read(os.path.join(IN, "raw_good.md"))
r = run(os.path.join(IN, "raw_good.md"), "--override", USMC)
res.append(("Marine sheet: raw_good passes with the Marine matrix (naval dates, Figure 3-4 levels)", r.returncode == 0))
r = run(os.path.join(IN, "raw_good.md"))
res.append(("Marine sheet without the Marine matrix fails on level words the default matrix does not give", r.returncode == 1))
mx = read(USMC)
FIG = {"catastrophic": ["extremely high", "extremely high", "high", "high", "medium"],
       "critical": ["extremely high", "high", "high", "medium", "low"],
       "moderate": ["high", "medium", "medium", "low", "low"],
       "negligible": ["medium", "low", "low", "low", "low"]}
rows = {}
for ln in mx.split("## Matrix", 1)[-1].split("\n## ", 1)[0].splitlines():
    c = [x.strip().lower() for x in ln.strip().strip("|").split("|")]
    if c and c[0] in FIG:
        rows[c[0]] = c[1:]
res.append(("usmc-matrix.md matches Figure 3-4 cell for cell, columns Frequent to Unlikely", rows == FIG and "| severity | frequent | likely | occasional | seldom | unlikely |" in mx.lower()))
res.append(("usmc-matrix.md levels least first: low, medium, high, extremely high", re.search(r"1\. low\s+2\. medium\s+3\. high\s+4\. extremely high", mx.lower()) is not None))
res.append(("usmc-matrix.md lists the high-risk training cells IA, IB, IIA, IIB", all(x in mx.lower() for x in ("catastrophic frequent", "catastrophic likely", "critical frequent", "critical likely")) and "## High risk cells" in mx))
res.append(("usmc-matrix.md: the high-risk sign off is the first O-5 commander, in writing", re.search(r"(?i)first O-5 commander.*in writing", mx) is not None))

HRT = (RAW.replace("| 1 | Hike | A Marine overheats under a pack as the day warms after 0800 [N1] [N3] | Marines in the formation, heat exhaustion or heat stroke | Critical | Occasional | High | C1, C2 | Critical | Seldom | Medium |",
                   "| 1 | Hike | A Marine overheats under a pack as the day warms after 0800 [N1] [N3] | Marines in the formation, heat exhaustion or heat stroke | Critical | Likely | High | C1, C2 | Critical | Likely | High |")
       .replace("Likelihood occasional (C): 3 Marines", "Likelihood likely (B): 3 Marines")
       .replace("Residual critical seldom (IID): C1 finishes the hike before 0900, and C2 adjusts the pace and stops the hike when the flag condition rises [N1] [N5].", "Residual critical likely (IIB): C1 and C2 do not move the rating [N1] [N5].")
       .replace("## Highest residual: Medium", "## Highest residual: High"))
r = body(HRT, "--override", USMC)
res.append(("a residual in IIB (High, not Extremely High) is high-risk training and fails without the O-5 sign off", r.returncode == 1 and has(r, "high-risk training", "o-5")))
res.append(("high-risk training fails without its part: the EAP minimums, cease training, two ways to stop, the final brief checklist", has(r, "emergency action plan", "cease training", "secondary", "final brief")))
res.append(("the high-risk training flags cite the order's paragraph IDs", all(re.search(r"\[RM-5\d\]", l) for l in r.stdout.splitlines() if "high-risk" in l.lower() and ("FAIL" in l or "WARN" in l)) and re.search(r"\[RM-5\d\]", r.stdout) is not None))
HRT_OK = HRT.replace("## Sign off: the risk decision authority the commander designated [CONFIRM: the billet the battalion's risk decision guidance names for a Medium residual]",
                     "## Sign off: the risk decision authority the commander designated, and the first O-5 commander in the training unit's chain of command, in writing") + """
## High-risk training

- Emergency Action Plan: primary communications by radio on the company net, alternate by cell phone. Telephone numbers for the base emergency line and the battalion duty officer. Radio channel and call signs from the company comm card. The corpsmen ride in the safety vehicle at the rear with the emergency equipment. Equipment shutdown: not applicable, no running equipment. Muster site at the trailhead gate, where the first sergeant holds the Marines not affected. Immediate emergency procedures: halt, shade, cool, call.
- Cease training: any Marine calls cease training. Training time out holds the formation in place, and training will not reconvene until the identified issue is resolved.
- Stopping training: primary by voice down the formation, secondary by radio from the safety vehicle.
- Final brief checklist before step off confirms any changes since the sheet was signed.
"""
r = body(HRT_OK, "--override", USMC)
res.append(("high-risk training with the O-5 sign off and its part passes", r.returncode == 0))
r = body(HRT_OK.replace("## Highest residual: High", "## Highest residual: High\n\nThe battalion commander signs this one in writing."), "--override", USMC)
res.append(("blind round 1: 'battalion commander' on a high-risk sheet warns with the order's words [RM-51]", any("battalion commander" in l and "[RM-51]" in l for l in r.stdout.splitlines() if "WARN" in l)))
res.append(("blind round 1: SKILL.md says the order's words for the high-risk signer, never 'the battalion commander'", 'never "the battalion commander"' in sk))
res.append(("blind round 1: SKILL.md matches severity to the Figure 3-2 personnel line (a fracture is not Moderate)", "a fracture" in sk and "[RM-22]" in sk))
r = body(RAW.replace("| 1 | Hike | A Marine overheats under a pack as the day warms after 0800 [N1] [N3] | Marines in the formation, heat exhaustion or heat stroke | Critical | Occasional | High |",
                     "| 1 | Hike | A Marine overheats under a pack as the day warms after 0800 [N1] [N3] | Marines in the formation, heat exhaustion or heat stroke | Critical | Occasional | Medium |"), "--override", USMC)
res.append(("a level Figure 3-4 does not give (Critical Occasional is High) fails", r.returncode == 1))
r = body(RAW.replace("Review by: Dec 2027", "Review by: Mar 2028"), "--override", USMC)
res.append(("naval dates: a review past 12 months fails", r.returncode == 1 and has(r, "review by")))
r = body(RAW.replace("14 Jan 27", "14 January 2027"), "--override", USMC)
res.append(("naval dates: 14 January 2027 is read", r.returncode == 0))

# Wiring
res.append(("description owns a Marine phrase: RAW or risk assessment worksheet", re.search(r'"(?:RAW|risk assessment worksheet)"', (fm or {}).get("description", "")) is not None))
res.append(("SKILL.md has a Marine risk management section that loads usmc-rm.md and runs --override with usmc-matrix.md", "## Marine risk management" in sk and "references/usmc-rm.md" in sk and "references/usmc-matrix.md" in sk))
mar = sk.split("## Marine risk management", 1)[-1].split("\n## ", 1)[0]
res.append(("the section names MCO 5100.29C Volume 2 and the five steps", "MCO 5100.29C" in mar and all(w in mar for w in ("Identify Hazards", "Assess Hazards", "Make Risk Decisions", "Implement Controls", "Supervise"))))
res.append(("the section: the commander designates the risk decision authority, and the user's guidance replaces the placeholder", re.search(r"(?i)designat", mar) is not None and "Overrides/risk-assessment.md" in mar))
res.append(("the section: high-risk training is a residual IA, IB, IIA, or IIB and needs the first O-5 commander in writing", all(x in mar for x in ("IA", "IB", "IIA", "IIB")) and "O-5" in mar))
res.append(("the section: a rule told to the user names its paragraph and quotes it", re.search(r"(?i)quote", mar) is not None and re.search(r"(?i)paragraph", mar) is not None))
res.append(("the section maps the order's control options onto the five kinds", all(w in mar.lower() for w in ("engineering", "administrative", "ppe"))))
res.append(("the section: unclassified only, a classified or CUI plan goes to privacy-check", "privacy-check" in mar))
res.append(("frontmatter version 0.3.0", str(meta.get("version")) == "0.3.0"))
res.append(("usmc-rm.md cites MCO 5100.29C Volume 2 and was checked word for word", "MCO 5100.29C" in RMREF and "15 OCT 2020" in RMREF and re.search(r"(?i)checked word for word", RMREF) is not None))
for q in ("Risk analysis prepares for the worst credible outcome.",
          "High-Risk Training is further defined as any training event that maintains a residual Risk Assessment Level of IA, IB, IIA or IIB even after safety controls have been implemented.",
          "All High-Risk Training events should be approved in writing by the first O-5 Commander in the training unit's chain of command.",
          "Designation of Risk Management Authority is determined by the Unit Commander.",
          "if a hazard is not identified, it cannot be assessed or controlled."):
    res.append((f"usmc-rm.md quotes: {q[:50]}...", q in RMREF))
res.append(("usmc-rm.md: at least 30 IDs, each sourced ID with a quotation, each RM-X rule says why",
            len(RM_IDS) >= 30 and all(re.search(r"\*\*\[" + re.escape(i) + r"\]\*\*[^\n]*\"", RMREF) for i in RM_IDS if not i.startswith("RM-X"))
            and all(re.search(r"\*\*\[" + re.escape(i) + r"\]\*\*[^\n]*\bbecause\b", RMREF) for i in RM_IDS if i.startswith("RM-X"))))
res.append(("usmc-rm.md prints Figure 3-4 the same as usmc-matrix.md", all(("| " + k.capitalize() + " | " + " | ".join(w.title() for w in v) + " |") in RMREF for k, v in FIG.items())))
for p in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    t = read(p)
    rel = os.path.relpath(p, SK)
    if chr(0x2014) in t or chr(0x2013) in t:
        res.append((f"no em or en dash in {rel}", False))
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
