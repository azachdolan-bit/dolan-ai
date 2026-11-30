# Plan file and data files

A map is one plan file (`<title>.plan.json`) and a `data` folder beside it that `fetch_public.py` writes. All coordinates are UTM meters in the zone the elevation names (WGS84 / NAD83, the difference is under 2 m here). Row 0 of every grid is the south edge.

## Data files (written by fetch_public.py, never by hand)

`elevation.json`

```json
{"kind": "elevation", "crs": {"zone": 10, "band": "T", "south": false},
 "E0": 531100, "N0": 5039250, "step": 5, "nx": 241, "ny": 241,
 "z_dm": [955, 957, "... nx * ny whole decimeters, row 0 south, west to east"],
 "source": {"id": "usgs-3dep", "title": "...", "publisher": "...", "license": "public domain (USGS)",
            "url": "...", "retrieved": "30 Nov 26", "copyright": "the service's own copyright text", "supplies": "elevation"}}
```

`imagery.json` and `imagery.jpg`: `{"kind": "imagery", "file": "imagery.jpg", "E0", "N0", "E1", "N1", "px": [w, h], "source": {...}}`

`paths.json` (optional, OpenStreetMap): `{"kind": "paths", "lines": [{"id": "way/123", "cls": "footway", "name": "...", "pts": [[E, N], ...]}], "areas": [{"id": "way/456", "cls": "water", "name": "...", "pts": [...]}], "source": {... "license": "ODbL 1.0 ..."}}`

Every source record has `id`, `title`, `publisher`, `license`, `url`, `retrieved`, and `supplies`. `copyright` holds the service's own text where it gives one.

## Plan file

```json
{
 "schema": 1,
 "title": "Mount Tabor cleanup map",
 "purpose": "One line: what the map is for and the date of the event",
 "data": {"elevation": "data/elevation.json", "imagery": "data/imagery.json", "paths": "data/paths.json"},
 "contour_m": 5,
 "pace_min_per_km": 12,
 "course_note": false,
 "notes": ["Lines the user asked for on the map, each from the user's words"],
 "overlays": {
  "points": [{"id": "checkin", "name": "Volunteer check in", "note": "", "pts": [[531795, 5040015]],
              "basis": {"kind": "user", "given": "10T ER 31795 40015"}}],
  "routes": [{"id": "loop", "name": "Sweep loop", "note": "", "pts": [[531600, 5039800], [531900, 5039750]],
              "basis": {"kind": "drawn"}}],
  "areas":  [{"id": "zone_a", "name": "Zone A", "note": "", "pts": [[...], [...], [...]],
              "basis": {"kind": "layer", "source": "osm", "feature": "way/28155350"}}]
 }
}
```

- Data paths may be absolute. The page keeps only the file names, never the folders.
- `course_note` true adds the line that a certified race distance needs a course measurer. Use it for a race or fun run course only.
- `paths` may be null. Then the page has no OpenStreetMap layer and carries no ODbL notice.
- `basis.kind`:
  - `user`: one point the user gave. `given` holds the user's words with a USNG reference of 6 digits or more (the point lies inside the square it names, plus 10 m) or a latitude and longitude (within 10 m). Words with no coordinate fail. Routes and areas are never `user`.
  - `layer`: a feature in a cited layer. `source` is that layer's source id, `feature` its id. Every point lies within 25 m of the feature.
  - `drawn`: drawn by the planner on the page, or by the assistant from the user's description. `given` holds that description. The card and the print say "Drawn by the planner from:" and the words.
- Points have one coordinate, routes two or more, areas three or more (closed by the page).
- Every coordinate lies inside the elevation grid.
- Ids are lower case letters, digits, and underscores, unique across all overlays.
- No em or en dash in any text.

The page exports the same file (Plan, Export) and imports it (Plan, Import). An import replaces the overlays and keeps the embedded layers.

## Route measures

The whole route is resampled every half post along its length (2.5 m for a 5 m grid), corners included, with bilinear elevation. Length is the horizontal length. Climb and descent sum the rises and drops between samples. Grade is the rise or drop over each window of two posts (10 m on a 5 m grid), slid one sample at a time. The steep length at 5, 8.33, 10, and 12.5 percent is the number of windows over that grade times the sample spacing. `map_lib.route_measures` and the page use the same method, and `page_check.py` holds them to 1 percent.
