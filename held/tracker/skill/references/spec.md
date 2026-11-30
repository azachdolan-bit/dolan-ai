# Tracker spec fields

A spec is a JSON file in `_build/tracker/`. `build_tracker.py` turns it into the workbook once. After that the workbook is the record, and `update.py` adds to it.

## rubric

```json
{
 "kind": "rubric",
 "title": "Shift Lead Observations",
 "source": "Shift Lead Rubric.md",
 "period": {"start": "2026-09-01", "end": "2026-11-30"},
 "minimum": 3,
 "levels": ["Beginning", "Developing", "Proficient", "Exemplary"],
 "criteria": [
  {"id": "Area 1", "name": "Opening the shift", "locator": "Area 1",
   "descriptors": {"Exemplary": "<the source's words>", "Proficient": "...", "Developing": "...", "Beginning": "..."}}
 ],
 "people": ["<LEAD_A>", "<LEAD_B>"],
 "observations": [
  {"date": "2026-09-06", "person": "<LEAD_A>", "criterion": "Area 1", "level": "Exemplary",
   "evidence": "Arrived 20 minutes early, set up all four stations, and walked each volunteer through their table.",
   "why": "20 minutes early, all stations, briefed each volunteer"}
 ],
 "ratings": [{"person": "<LEAD_A>", "criterion": "Area 1", "rating": "Proficient", "reason": "..."}],
 "not_logged": [{"date": "2026-10-18", "person": "<LEAD_B>", "note": "great attitude all morning", "reason": "No descriptor describes it"}]
}
```

- `levels` run low to high, in the source's names.
- `descriptors` are the source's words, verbatim. The check finds each one in the `--source` file.
- `minimum` is three unless the source or the user sets another, never under two. It sits on the About sheet, and the Summary reads it there.
- `id` is the source's own numbering in full, such as Area 1.
- `people` are working labels. A label is capitals, digits, and underscores inside angle brackets. `label_pattern` changes the pattern when the rules file records a different label form. It still starts with `^<`, and the check refuses one that does not.
- `why` is optional: the note's words that meet the descriptor, or "Call to confirm:" and the other level.
- `ratings` is optional. It holds ratings the user already gave.
- `not_logged` is optional. Notes no descriptor describes, kept on the Not logged sheet.

## attendance

```json
{
 "kind": "attendance",
 "title": "Rehearsal Attendance",
 "marks": {"P": "Present", "A": "Absent", "E": "Excused"},
 "dates": ["2026-10-06", "2026-10-13"],
 "people": {"<SINGER_1>": ["P", "A"], "<SINGER_2>": ["E", "P"]}
}
```

An accountability sheet is the same kind, with check times or roll calls as the dates and the user's own marks.

## list

```json
{
 "kind": "list",
 "title": "Camping Packing List",
 "columns": [
  {"name": "Item", "type": "text"}, {"name": "Carried by", "type": "person"},
  {"name": "Quantity", "type": "number"}, {"name": "Ounces each", "type": "each"}, {"name": "Packed", "type": "check"}
 ],
 "line_total": {"name": "Total ounces", "of": ["Quantity", "Ounces each"]},
 "rows": [["Tent", "<HIKER_1>", 1, 68, "yes"]]
}
```

- `number` columns are totaled. `each` columns are numbers that are not totaled (a weight or price per item).
- `check` columns hold "yes" or nothing, and the total counts the yes cells.
- `person` columns hold working labels. A roster is a list with a person column first.
- `line_total` is optional: one column, the product of two others, totaled at the foot.
