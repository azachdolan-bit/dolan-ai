# Card spec

One JSON file per card set.

```
{
  "title": "<the set's name>",
  "type": "flash | cue | reference",
  "format": "steps | checklist | decision",      (reference only)
  "size": "3x5 | 4x6 | wallet",
  "mode": "sheet | stock",
  "duplex": true,                                  (flash only)
  "font_pt": 12,                                   (18 or more for cue)
  "cards": [ <card>, ... ]
}
```

## Card fields by type

| Type | Fields |
|---|---|
| flash | `front` (the cue), `back` (the source's words, one member per line for a list), `locator`, optional `choice: true` for a pick between named options |
| cue | `text` (a line from the user's script), `locator` (its section) |
| reference | `heading`, `lines` (steps or checklist items as strings, decision rows as `["the condition", "the action"]`), `locator` |

## Example

A reference card from a community garden handbook, for form only:

```
{"title": "Opening a new bed", "type": "reference", "format": "steps", "size": "4x6", "mode": "sheet",
 "duplex": false, "font_pt": 14,
 "cards": [{"heading": "Open a new bed, in this order",
            "lines": ["clear the sod", "loosen the soil to 8 inches", "mix in 2 inches of compost",
                      "rake the surface level", "water deeply"],
            "locator": "Section 2"}]}
```
