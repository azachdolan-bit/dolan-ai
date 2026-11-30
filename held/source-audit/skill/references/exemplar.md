# Exemplar: a finished source audit

A fictional report on a fictional manual, in a domain other than any the user is likely to audit. Read it for form after the facts are confirmed. Copy nothing from it.

## The report

```
# Source audit: Riverbend Bike Clinic Volunteer Manual

Source: Riverbend Bike Clinic Volunteer Manual, revision 3, August 2026
Audited: 14 Sep 26
Scope: every repair page's tool count against its tool list, and the contents page against every repair title
Searched:
- Bike Clinic Manual.pdf, pages 1 to 24, read as printed
Fixes: not requested
Gate record: Bike Clinic Manual audit gate record.md

## Findings

1. Repair 4's tool count does not match its tool list.
   One place: "Tools (6)" (page 9, repair 4, header)
   The other: the list under the header (page 9, repair 4, tool list)
   Count: 5 tools found against 6 stated. Items below.
   Consequence: a volunteer setting out tools from the list looks for a sixth tool that is not named.

   Items, finding 1:

   | No. | Item | Where |
   |---|---|---|
   | 1 | "15 mm pedal wrench" | page 9, list line 1 |
   | 2 | "Tire levers" | page 9, list line 2 |
   | 3 | "Floor pump with gauge" | page 9, list line 3 |
   | 4 | "5 mm hex key" | page 9, list line 4 |
   | 5 | "Rag" | page 9, list line 5 |

2. The contents page and repair 7's page give two page numbers for the brake adjustment.
   One place: "7. Adjusting rim brakes, page 15" (page 2, contents, line 7)
   The other: "Repair 7. Adjusting rim brakes" (page 16, header)
   Which is right: not stated
   Consequence: a volunteer opening page 15 for the brake repair finds the end of repair 6.
```

## The gate record beside it

```
# Gate record: Riverbend Bike Clinic Volunteer Manual

Report: Bike Clinic Manual audit.md
Findings file: Bike Clinic Manual findings.json

Gate 0: 4 drafted, 3 survive. Killed: repair 2 has no photo (obligation, page 1 promises photos for featured repairs only).
Gate 1: 3 claims, 2 SUBSTANTIVE. Cut: repair 9 never names the chain tool (THIN, the tool is labeled in the figure on page 21).

## Not reported

- Repair 2 has no photo. Gate 0, KILL: obligation, page 1 promises photos for featured repairs only, and repair 2 is not one.
- Repair 9 never names the chain tool. Gate 1, CUT: THIN, the figure on page 21 labels it.
```

## What made it work

- Each finding is one defect at one place, and each end is quoted with the page and the line.
- The count is proven by its rows. The owner can check it without opening the manual.
- The consequence names who is misled and how.
- Order carries priority. No label says which finding matters more.
- The cut absence claim shows why the rendered pages are read: the tool was named only inside a figure.
