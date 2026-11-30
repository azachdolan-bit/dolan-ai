# Model spec

One JSON file per building. Every number is a real size in the stated units, taken from the user.

```
{
  "name": "<the building's name, prints in the top band>",
  "units": "ft | m | in",
  "length": 36,             the front wall, left to right
  "width": 24,              the end walls, front to back
  "wall_height": 12,        ground to the eaves
  "roof": "gable | flat",
  "ridge_height": 22,       gable only, ground to the ridge, above wall_height
  "scale": "fit | 1:N",     fit picks the largest standard scale that fits one letter sheet
  "roof_label": "BARN",     optional, 12 characters at most, the only word on the roof. It must fit its roof clear of the seam letters
  "seam_letters": true,     optional, false leaves the seam letters off
  "features": [ <feature>, ... ]   optional
}
```

The ridge of a gable roof runs along the length. A gable building folds from a strip. A flat roof building folds from a cross whenever the cross fits, else from a strip. Left and right are as seen standing in front of the front wall.

## Feature fields

| Field | Meaning |
|---|---|
| `face` | `front`, `back`, `left`, or `right` |
| `kind` | `door` or `window` |
| `from_left` | from the face's left corner, standing outside facing that face |
| `width`, `height` | its size |
| `sill` | its bottom above the ground, 0 if left out (a door) |

A feature on an end wall of a gable building may rise into the gable. Every feature must sit inside its face, clear of both corners and the eaves, or the gate refuses it. It may stand on the ground.

## Scales

Fit picks the largest of these that fits, and any round 1:N in steps of 5 between them:

1:12, 1:16, 1:20, 1:24, 1:32, 1:48, 1:50, 1:64, 1:72, 1:87, 1:96, 1:100, 1:120, 1:144, 1:150, 1:160, 1:200, 1:250, 1:300, 1:400, 1:500, 1:1000.

## Example

A flat roof library, for form only:

```
{"name": "Elm Street Library", "units": "m", "length": 24, "width": 15, "wall_height": 6,
 "roof": "flat", "scale": "fit", "roof_label": "LIBRARY",
 "features": [{"face": "front", "kind": "door", "from_left": 10.5, "width": 3, "height": 3}]}
```
