# The part spec

One JSON file per trainer, saved beside its sources in the topic folder. `parts_check.py` gates it. `build_trainer.py` turns it into the page.

## Top level

| Field | Required | What it holds |
|---|---|---|
| `title` | yes | The page title and file name, such as "Bicycle Parts Trainer" |
| `object` | no | What the object is, in a few words |
| `units` | no | The unit of every coordinate. Meters are easiest |
| `sources` | yes | List of sources (below) |
| `groups` | yes | List of `{"id", "name", "color"}`. Color is `#rrggbb`. Every group has at least one part |
| `parts` | yes | Four or more parts (below) |
| `gaps` | no | Parts the source names that the model leaves out: `{"name", "locator", "reason"}` |
| `warnings` | no | Every warning the source gives about the object: `{"text", "locator", "evidence"}`, optional `source` |
| `views` | no | Replacement angles for the seven key views (q, front, back, left, right, top, bottom): `{"front": [yaw, pitch]}` in radians |

## A source

```json
{"id": "R", "title": "Requirements for Bicycles, 16 CFR Part 1512", "publisher": "U.S. Consumer Product Safety Commission",
 "date": "2024 edition", "license": "public domain", "url": "https://...", "file": "bicycle requirements capture.md"}
```

`file` is the captured text, relative to the spec or to `--source-dir`. `url` is required unless the source has `"invented": true`, which the page shows on every card. Source ids are unique.

## A part

```json
{"id": "handlebar", "name": "Handlebar", "group": "steering",
 "function": "Allows comfortable and safe control of the bicycle.",
 "source": "R", "locator": "1512.6(c)",
 "evidence": "Handlebars shall allow comfortable and safe control of the bicycle.",
 "shapes": [{"type": "cyl", "from": [0.55, 1.0, -0.25], "to": [0.55, 1.0, 0.25], "r": 0.012}]}
```

- `name`: the source's own term. Its words must appear in `evidence`.
- `function`: a short line whose words all appear in `evidence`. Plurals and verb endings are matched loosely.
- `kind`: `"requirement"` when the source states a rule, not a purpose. The card then says the source does not state what the part does.
- `evidence`: a verbatim quote from the source file, starting at the start of a sentence, clause, or line, with no em or en dash. Where a dash falls inside, end the quote before it only if no condition or exception follows the dash. Otherwise rewrite nothing: put that part under gaps.
- `name_evidence`: optional. A second quote that names the part, when `evidence` is a sentence shared by several parts.
- A requirement line keeps the source's "shall" or "must". Words like not, no, never, and without are checked, never ignored.
- `locator`: section, page, or paragraph.
- `facts`: optional. Further things the source says about the part: `[{"text", "locator", "evidence"}]`, checked like the main line.
- `note`: optional. A conflict between sources, with both locators.
- `color`: optional, overrides the group color.
- `explode`: optional `[x, y, z]` offset at full explode. The default pushes the part away from the center.

## Shapes

Coordinates: y is up. +z faces the viewer in the Front view. +x is to the viewer's right in the Front view.

| Type | Fields |
|---|---|
| `box` | `center` [x,y,z], `size` [w,h,d], optional `rot` [x,y,z] degrees |
| `cyl` | `from`, `to`, `r`, optional `r2` (cone), `seg` (sides, default 20), `open` (no end caps) |
| `sphere` | `center`, `r`, optional `scale` [x,y,z] |
| `ring` | `center`, `axis` (the ring's normal), `R` (ring radius), `r` (tube radius), optional `seg` |

A tube between two points is a `cyl`. A tire or rim is a `ring` with its axis along the axle. A lamp shade or a funnel is a `cyl` with `r2` and `open`. Keep each part to a few shapes. The page draws a few thousand faces without strain.
