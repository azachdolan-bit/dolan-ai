# Site spec, ground file, and ledger formats

Three files make one site model, kept together in the topic folder: the site spec (`<place>.site.json`), the ground file it names, and the ledger it names. The orthophoto and any supplied footprint file sit beside them.

## Site spec

```json
{
  "title": "Courthouse Square Site Model",
  "place": "Courthouse Square, Example Town",
  "bbox": {"west": -77.2321, "south": 39.8302, "east": -77.2301, "north": 39.8316},
  "sources": [
    {"id": "G", "title": "3DEP elevation by point query", "publisher": "U.S. Geological Survey",
     "license": "public domain (USGS)", "url": "https://epqs.nationalmap.gov/v1/json",
     "retrieved": "30 Nov 26", "supplies": ["ground"], "file": "ground.json"},
    {"id": "N", "title": "NAIP orthophoto", "publisher": "U.S. Geological Survey, The National Map",
     "license": "public domain (USGS)", "url": "https://imagery.nationalmap.gov/...",
     "retrieved": "30 Nov 26", "supplies": ["imagery", "footprints"], "file": "ortho.png"},
    {"id": "U", "title": "My notes from the sidewalk", "publisher": "the user",
     "license": "user's own", "retrieved": "29 Nov 26", "supplies": ["heights"], "file": "notes.md"}
  ],
  "ground": {"source": "G", "file": "ground.json"},
  "ortho": {"source": "N", "file": "ortho.png"},
  "ledger": "ledger.md",
  "buildings": [
    {"id": "B1", "name": "Bank on the northeast corner",
     "footprint": {"source": "N", "locator": "ortho.png, roof outline", "px": [[410, 120], [520, 120], [520, 230], [410, 230]]},
     "height": {"m": 11.5, "source": "U", "locator": "notes.md line 4", "measures": "roof top",
                "evidence": "Bank roof measured at 11.5 m from the curb"}},
    {"id": "B2", "name": "Shop row, south side",
     "footprint": {"source": "N", "locator": "ortho.png, roof outline", "px": [[100, 400], [300, 400], [300, 470], [100, 470]]},
     "height": {"m": 7.0, "estimated": true, "basis": "two stories counted on the orthophoto shadow, 3.5 m each"}}
  ]
}
```

- `bbox` is the orthophoto's extent in degrees (WGS 84), the same box as the `.json` beside the photo. The ground file's own `bbox` must cover every footprint. The page works in meters east and north of the southwest corner.
- `sources[].license` starts with `public domain` or `user's own`. A made up place for practice marks its sources `"invented": true` and every card says so.
- `sources[].supplies` lists any of `ground`, `footprints`, `heights`, `imagery`, `photos`. A building may cite a source only for what it supplies.
- `footprint.px` is the outline in orthophoto pixels (x right, y down), corners in order. `footprint.m` is the outline in meters east and north instead, for a footprint from a supplied file. One of the two.
- `height.measures` is `roof top` or `eave`. `height.evidence` is required on a sourced height: the verbatim line from a text source (checked against the file and the line the locator names), or what a photo or drawing shows and where. It must carry the height, in meters or in feet converted (`m` = feet times 0.3048, to 0.05 m). An estimated height has `"estimated": true` and a `basis`, and the same value in the ledger's estimates table.
- Optional: `views` (named camera angles `[yaw, pitch]` in radians), `note` on a building.

## Ground file

```json
{"bbox": {"west": -77.2321, "south": 39.8302, "east": -77.2301, "north": 39.8316},
 "nx": 9, "ny": 9, "units": "m",
 "z": [[163.1, 163.2, "... nx values, west to east"], "... ny rows, south row first"],
 "source": {"service": "https://epqs.nationalmap.gov/v1/json", "retrieved": "30 Nov 26", "resolution_m": [1], "acquired": ["1/2/2025"]}}
```

`fetch_usgs.py ground` writes this file. A grid the user supplies is converted to the same shape first.

## Ledger

```markdown
# Courthouse Square corrections ledger

## Estimates

| building | field | value | basis |
|---|---|---|---|
| B2 | height | 7.0 | two stories counted on the orthophoto shadow, 3.5 m each |

## Corrections

| # | building | field | was | now | evidence | status |
|---|---|---|---|---|---|---|
| 1 | B1 | height | 10.0 | 11.5 | notes.md line 4, counted courses | APPLIED |
| 2 | B2 | footprint | ends at x 300 | ends at x 312 | user photo 3 shows a side porch | PENDING |

## Open items

| building | item | what would settle it |
|---|---|---|
| B2 | pitched roof drawn flat at its ridge | a photo of the gable end |
| site | ground grid is 25 m apart, so curbs and steps are smoothed | a finer grid or a user clip |
```

- `field` is `height`, `name`, or `footprint`. An APPLIED height or name row must equal the spec. A footprint row is checked by eye on the overlay.
- `status` is PENDING, APPLIED, or REJECTED. Collect rows, apply them in one pass, rebuild, then mark them APPLIED.
- A REJECTED row keeps its evidence and a reason in the evidence cell.
- An open item names a building id or `site`, the doubt, and what would settle it. Every doubt about a trace, a roof drawn flat, a building left out, or the ground gets a row.
