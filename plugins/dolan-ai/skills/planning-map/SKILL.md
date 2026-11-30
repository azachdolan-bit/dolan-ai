---
name: planning-map
description: >
  Builds an offline planning map of one small public place (a park, a neighborhood, a trail, a school campus)
  as a single HTML page: shaded terrain and contours from USGS elevation, a USDA aerial photo, an optional
  OpenStreetMap paths layer, a U.S. National Grid people can read aloud, and points, routes, and areas the planner
  draws, with each route's length, climb, steep stretches, and profile, a 3D sand table view, a print layout, and
  every layer's source and license on the page. Use when the user says "planning map", "map for our event",
  "plan a route", "5K course map", "cleanup map", "sand table", "terrain map", or "map I can draw on".
metadata:
  version: "0.2.0"
---

# Planning map

The product is one HTML file that opens with no internet and lets a group plan on real ground: where to meet, which way to walk, who covers which zone. It fails in five ways: a layer whose license does not allow sharing or whose credit is missing, an overlay placed from a guess, a distance or grade presented as more exact than the data, a page that breaks or reaches for the network when opened, and a print that drops the credits.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: every layer is public data with a cited source, and every overlay comes from the user's words, a feature in a cited layer, or the planner's own drawing.

## Your own material (read first, every time)

1. `Overrides/planning-map.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/planning-map/`, if it has files. Read the user's approved maps for form before anything here. Never copy their content.
3. INDEX.md: search for an existing map or plan file for this place (standard 11). Underscore folders are not indexed.
4. The AI policy line in the rules file, before material from a school or employer goes in (standard 13). A map of public ground from public data needs no employer material.

## What the method stands on

`references/standard.md` holds the full standard, what the research changed, and the sources. In short:

| Finding | Source | What the tool does |
|---|---|---|
| USGS authored data are U.S. public domain. Credit the USGS. | USGS, Copyrights and Credits | Elevation (3DEP) and the aerial photo (NAIP, served by The National Map) come only from USGS services, credited on the map, in the sources panel, and in print. |
| OpenStreetMap data is under the ODbL. Credit OpenStreetMap in a map corner and name the ODbL. A shared extract stays under the ODbL. | OpenStreetMap Copyright. OSMF Attribution Guidelines | The paths layer is fetched only when the user wants it. The map corner shows the credit, and the reply states the share alike term. |
| The U.S. National Grid is the FGDC civilian grid standard (FGDC-STD-011-2001) used in emergency plans. | FGDC | 100 m grid lines, labeled, and a full reference on every point and under the cursor. A point can be added by typing a reference. |
| Title, legend, scale bar, north arrow, sources, and data dates are the core map elements. | Oregon Cartography Best Practice. ICSM | All on screen and in print. |
| Race courses are measured on the shortest possible route with a calibrated bicycle. GPS runs long. | USATF | Lengths are labeled map estimates. A certified distance needs a course measurer. |
| Trail running slope limits: 5, 8.33, 10, and 12.5 percent (1:20, 1:12, 1:10, 1:8), with segment lengths. | U.S. Access Board, ABA Chapter 10, 1017.7.1 | Steep stretches over each limit are measured and flagged on the profile, labeled estimates. |
| Text alternative, keyboard, color not the only cue. | WCAG 2.2 | An overlay list does everything the map does. Steep stretches carry hatching and words. |

## Before you draft

- **No place, no map.** Ask where: a center the user gives (latitude and longitude, or a USNG reference), or a place name. For a place name, look up its coordinates in a named public gazetteer (the USGS Geographic Names Information System, or a feature in the OpenStreetMap layer) and show the coordinates with their source to the user for a yes before fetching. Never give coordinates from memory or guess a location.
- **Ask only what changes the map.** The place, the size of the area (default 1200 m, at most 3 km a side), what the map is for and the date, and whether OpenStreetMap paths are wanted (with the ODbL term in one line). Do not ask about colors or layout.
- **Assume it already failed.** Before fetching, write three reasons this map could fail for this use (the route crosses a road the photo does not show as closed, the photo is out of date, the grade over a short stair is missed by a 5 m grid). Say which ones the map can show and which need a walk of the ground.

## Workflow

```
Planning map:
- [ ] 1. Override, exemplars, INDEX.md, AI policy read. The place confirmed by the user
- [ ] 2. python3 <this skill's folder>/scripts/fetch_public.py elevation --center LAT,LON --size 1200 --out "<topic folder>/_map data" --dry-run, and the same for imagery (and paths if wanted). Show the plan, then run each without --dry-run
- [ ] 3. Plan file written in 00 Inbox (references/spec.md): title, purpose, data paths (absolute, to the _map data folder), contour_m, pace, notes, and the overlays the user gave
- [ ] 4. python3 <this skill's folder>/scripts/plan_check.py "00 Inbox/<title>.plan.json" --table exits 0. Show the user the table: layers and licenses, each overlay with its USNG reference, each route's length, climb, and steep stretches
- [ ] 5. python3 <this skill's folder>/scripts/build_map.py "00 Inbox/<title>.plan.json" --out "00 Inbox" [--label]
- [ ] 6. python3 <this skill's folder>/scripts/page_check.py "00 Inbox/<title>.html" --plan "00 Inbox/<title>.plan.json" --shots "00 Inbox/_shots" [--label] exits 0
- [ ] 7. visual-reviewer agent with the five screenshots (map, route: the first overlay selected, 3d, sources, phone) and print.pdf, and the blocking list below. Tell it the side panels scroll. A blocking defect in the page template is fixed in the skill, never in one product: stop, report it to the user, and do not save until it is fixed
- [ ] 8. Save: python3 _build/save_product.py "00 Inbox/<title>.html" "<topic folder>" --move, and the same for the plan file
```

Step 3 in detail: an overlay is placed only from one of three bases. `user`: one point the user gave as a USNG reference of 6 digits or more, or a latitude and longitude, with the user's words in `given` (converted with the script's math, never estimated by eye). The gate refuses a user basis with no coordinate in it. `layer`: a feature in the paths layer, named by its id, with every point within 25 m of it. `drawn`: a shape the user sketched or described by grid squares or by features on the map, drawn by you, with the user's description in `given`. Its card and the print say "Drawn by the planner from:" and the words. A place the user names but gives no location for is left for the planner to draw on the page, and the reply says so. Ids are lower case with underscores. The purpose line carries the event and its date, and says only what the map holds (no "zones and route" before any are drawn). The pace is the user's. Without one, use 12 min per km and say in the reply that it is a default.

The `_map data` folder is working state. It stays in the topic folder's underscore folder and is not indexed. Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive`. Screenshots and the shots folder are working files. Leave them in an underscore folder or delete them, never in the topic folder.

With no Chrome or Edge on the computer, `page_check.py` exits 3. Say plainly that the page was not opened, printed, tested, or reviewed by eye. Never claim a check that did not run. With no network, `fetch_public.py` fails and writes nothing. Say so, and offer to build from files the user downloads (`--from-file` with `--license`, `--copyright`, and `--retrieved`, and `--service-file` only when the file came from the service the layer names). A file is never called public domain unless its license says so.

## Rules

- Public data only. Elevation and imagery come from the USGS services in `fetch_public.py` (public domain). OpenStreetMap is optional and carries the ODbL. A layer the user supplies keeps the user's license line. A commercial map or satellite service (one that does not allow redistribution) never goes in, whatever the request. Say so once and name the terms the tool uses.
- Every layer on the page carries its source, publisher, license, address, retrieval date, and the service's own credit text. The OpenStreetMap credit sits in a map corner whenever the layer is on. `page_check.py` enforces it.
- When the page carries the paths layer, the reply says: the path data is from OpenStreetMap under the ODbL, and a shared copy of the page stays under the ODbL for that data.
- Small and bounded: at most 3 km a side, no download over 20 MB, a page under 5 MB.
- Distances, areas, and grades are map estimates. A course sold as a certified distance needs a course measurer, and the page says so. Grades are not a field measurement, and the trail slope limits bind federal trails only.
- The page loads nothing at run time. Never add a script, style, font, tile, or image from the network. Neither a request nor an override changes this.
- Build only the map asked for (standard 4). No route card, flyer, or schedule unless asked. Offer `print-card` in one line for a pocket card of the route.
- Labeling: when the rules file says `Label assisted work: yes`, pass `--label`. "Ask me each time" means ask before each product, and the answer covers that product only.
- In the reply: the file path, the layers and their licenses, the overlays and each route's length and climb as map estimates, what was not tested, and how to open it (double click the file).

## What the visual review blocks

Blocking: the map not visible or cut off in the desktop shot, a credit missing or unreadable in the map corner or in print, grid labels unreadable, an overlay card or table whose text overflows or overlaps, controls that run off the phone width shot, the scale bar or north arrow hidden. Not blocking: a preference about colors, contour density, or camera angle. Fix blocking findings and rebuild. Report the rest once and stop.

## Scripts

- `scripts/fetch_public.py`: elevation, imagery (with the date the photo was taken), and paths on one UTM grid, with each source record. `--dry-run` shows the call. `--from-file` reads a saved answer or the user's own file with its license.
- `scripts/plan_check.py`: the plan gate. `--table` prints the layers, the overlays, and the route measures for the user.
- `scripts/build_map.py`: the plan, its data, and `map_engine.html` to one offline HTML file. Refuses a plan that fails the gate.
- `scripts/page_check.py`: static checks, the gate again, a match of the page against the plan and data (a stale page fails), the page's own self test in a headless browser (layers drawn, grid and route numbers against `map_lib.py`, pointer drawing, typed points, export and import, credits, map elements, the sand table), five screenshots, and a print to PDF read back.
- `scripts/map_lib.py`: UTM, the U.S. National Grid, the float TIFF reader, route measures, and the gate.
- `scripts/map_engine.html`: the page template and renderer. It carries no map data. Never edit it for one product.

Dependencies: the standard library and pypdf. A Chrome or Edge browser for the check, the screenshots, and the print.

## Sources

- U.S. Geological Survey. Copyrights and Credits. 3DEPElevation and USGS NAIP Imagery image services, The National Map.
- OpenStreetMap. Copyright and License. OpenStreetMap Foundation attribution guidelines. Open Data Commons. Open Database License 1.0.
- Federal Geographic Data Committee. United States National Grid, FGDC-STD-011-2001.
- State of Oregon. Cartography Best Practice. ICSM. Information about a Map.
- Esri. How Hillshade works.
- USA Track and Field. Rules relevant to course certification, and Position on GPS.
- U.S. Access Board. Guide to the ABA Accessibility Standards, Chapter 10, Outdoor Developed Areas.
- W3C. WCAG 2.2. W3C. Content Security Policy Level 3.
