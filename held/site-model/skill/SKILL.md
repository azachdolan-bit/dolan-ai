---
name: site-model
description: >
  Builds an offline 3D model of a real everyday place (a town square, a park, a school grounds, a block) as a
  single HTML page, from public domain data (USGS elevation and orthophoto) and the user's own material. The
  sources are inventoried first, every building footprint and height is traced to a cited source or marked
  estimated in a corrections ledger, the footprints are checked on the photo they came from, and a headless
  browser checks the page. Use when the user says "3D model of", "site model", "model this place", "model the
  square", "terrain model", "show the buildings on the ground", or brings corrections to a site model ("the
  library is taller than that").
metadata:
  version: "0.2.0"
---

# Site model

The product is one HTML file that opens with no internet and shows one place in 3D: the ground from public elevation data, and each building as a block on it, with where every footprint and height came from. It fails in four ways: a building placed or sized from nothing, a guess that looks like a fact, an outline that does not sit on its roof in the photo, and a page that breaks or reaches for the network.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 2 governs here: every footprint and every height comes from a cited source, or carries the word estimated and a ledger row.

## Your own material (read first, every time)

1. `Overrides/site-model.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/site-model/`, if it has files. Read the user's approved site models for form before anything here. Never copy their content.
3. INDEX.md: search for an existing model, ledger, or saved data for this place (standard 11). Underscore folders are not indexed, so also look in the topic folder's `_site/`.
4. The AI policy line in the rules file, before material from a school or employer goes in (standard 13).
5. The user's own material for the place: photos, notes, drawings, a heights list, a footprint file. Each becomes a source.

## What the method stands on

`references/standard.md` holds the full standard, what the research changed, and the sources. In short:

| Finding | Source | What the tool does |
|---|---|---|
| Lineage is source information (what each source contributed) plus process steps. With several sources, each element carries its own lineage. | FGDC CSDGM, section 2.5 Lineage, and its FAQ | The sources inventory is written first, each source names what it supplies, and each building cites a source and a locator for its footprint and its height. |
| USGS authored data are U.S. public domain. Credit the USGS. | USGS, Copyrights and Credits | Fetched data come only from The National Map (USGS 3DEP elevation, and USDA NAIP imagery that it serves, credited to both). Public domain is claimed only for a U.S. government address. |
| EPQS returns one 3DEP elevation per call, overall RMSE about 0.53 m. | USGS, EPQS docs and accuracy FAQ | `fetch_usgs.py ground` samples a small grid, at most 400 points, and stops on any failed call. |
| A footprint extruded to one height is LOD1, and LOD1 can be read at eave or roof top. | Biljecki, Ledoux, and Stoter, 2016. OGC CityGML | Blocks only, and the page says so. Each sourced height says whether it is roof top or eave. |
| Text alternative, keyboard, color never the only cue. | WCAG 2.2 | A building list does everything a click does. Estimated heights are striped and labeled. |
| A content security policy can forbid every network load. | W3C, CSP Level 3 | `default-src 'none'`. The photo is embedded. Nothing is fetched at run time. |

## Before you draft

- **Public domain or the user's own, nothing else.** Fetch only from The National Map with `fetch_usgs.py`, and tell the user which service and its terms (U.S. government data, public domain, credit the USGS and, for NAIP, the USDA). Never use OpenStreetMap (ODbL), Google or Bing imagery or 3D, or a footprint set whose license is unclear. A file the user supplies keeps the user's license line.
- **No file over 20 MB is downloaded.** Where the data needed is large (a county lidar tile, a statewide footprint set), ask the user for a small clip of the site, and build from it. Say so in the reply. Until a height source arrives, the height stays estimated.
- **Read a loose set inclusively.** Where the user names buildings loosely ("the buildings on the corners", "the ones facing the park"), model every building that fronts the place, and list in the reply which you counted and which you left out. A building left out is an open item.
- **Ask only what changes the product.** Which place, the four corners of the box (or a name to look up with the user), which buildings to model, and whether the user has heights, photos, or drawings. Do not ask about colors or layout.
- **Assume it already failed.** Before tracing, write three reasons this model could fail for this place (row houses with shared walls that merge on the photo, trees hiding a roof edge, tall buildings leaning in the photo so the roof sits off the base). Trace against them: trace the roof outline, split a row where the roofs change, and note any lean on the building.

## Workflow

```
Site model:
- [ ] 1. Override, exemplars, INDEX.md, AI policy read. The working set goes in "<topic folder>/_site/"
- [ ] 2. Data: the user's files copied into _site, and USGS data fetched into _site with fetch_usgs.py: the image first, then the ground over the same box. Never over 20 MB
- [ ] 3. Sources inventory first: _site/<place>.site.json with title, place, bbox, sources, ground, ortho, ledger, and no buildings. The ledger file with its three empty tables (estimates, corrections, open items)
- [ ] 4. python3 <this skill's folder>/scripts/site_check.py "_site/<place>.site.json" --stage sources exits 0
- [ ] 5. Trace: python3 <this skill's folder>/scripts/trace_sheet.py <ortho> --out "_site/_sheets/<n>.png" --crop x0,y0,x1,y1, one crop per corner or block. Read each sheet and write each footprint in orthophoto pixels
- [ ] 6. Heights: a sourced height cites its source, locator, measures, and a verbatim evidence line. Every other height is estimated, with its basis, and the same value goes in the ledger's estimates table
- [ ] 7. Open items: one row in the ledger for every doubt (each failure reason from "Assume it already failed" that touches a building, a roof edge hidden or unclear, a pitched roof drawn flat, a building left out, coarse ground), each with what would settle it
- [ ] 8. python3 <this skill's folder>/scripts/site_check.py "_site/<place>.site.json" --table exits 0. Show the user the table: every building, where its footprint and height came from, every estimate, every open item
- [ ] 9. python3 <this skill's folder>/scripts/trace_sheet.py <ortho> --site "_site/<place>.site.json" --out "_site/_sheets/check.png". Read it. Fix every outline that is off its roof, then rerun step 8
- [ ] 10. python3 <this skill's folder>/scripts/build_site.py "_site/<place>.site.json" --out "00 Inbox" [--label]
- [ ] 11. python3 <this skill's folder>/scripts/page_check.py "00 Inbox/<title>.html" --spec "_site/<place>.site.json" --shots "_site/_shots" [--label] exits 0
- [ ] 12. visual-reviewer agent with the seven screenshots and the blocking list below. Fix and rebuild until it returns SHIP
- [ ] 13. Save: python3 _build/save_product.py "00 Inbox/<title>.html" "<topic folder>" --move
```

Step 3 in detail: one source per thing that supplies data. A source has `id`, `title`, `publisher`, `license` (starting `public domain` or `user's own`), `url` (https, for public domain), `retrieved`, `supplies` (any of ground, footprints, heights, imagery, photos), and `file` when it is on disk. The orthophoto supplies imagery and footprints. The ground file supplies ground. A user's photo supplies photos, and heights only where it shows a count or a measure the user confirms. The bbox is the orthophoto's box from the `.json` that `fetch_usgs.py image` writes beside it, and the gate fails a site box that differs from it. The ground grid covers the same box. The image export reports no flight date, so the source says so rather than guess one. Formats: `references/spec.md`.

Step 5 in detail: trace the roof outline, corners in order around the building, in the orthophoto's own pixels from the sheet's labels. Split a block into separate buildings where the roof color, height, or ridge line changes. Two outlines never overlap. Where a wall is shared, both outlines use the same corner pixels. The locator names the image and what was traced ("square-naip.png, roof outline"), never a working sheet the user does not have. The page prints every corner beside it, so anyone can check it on the photo. Where a wall shows beside a roof (a tall building leaning in the photo), trace the roof, say so in the note, and add an open item. Where the edge was unclear (a tree, a shadow, a shared wall), say so in the building's `note` and add an open item. A footprint from a supplied file goes in meters (`m`) with the record as its locator.

Step 6 in detail: a height is sourced only when a source states it or a measure it (a drawing, a permit, the user's own count of stories with a measured story height, a heights list). Quote the line as `evidence` and name the line in `locator`. For a photo or a drawing, `evidence` says what it shows and where. Heights are in meters. A source in feet keeps its words in `evidence`, and `m` is the converted value (feet times 0.3048). Everything else is estimated: write the number and its basis ("three stories counted on the photo's facade, 3.5 m each, not measured"). Shadow length is a basis for an estimate, never a source. A shadow needs a sun elevation: ask the user for the photo's date and time, and with none, state the assumed range (for example 40 to 60 degrees) and give the height as the middle of the range with the range in the basis. Where a building casts no shadow on open ground, count what the photo shows of its stories (window rows on a facade seen through lean, a roof stair or setback) and write the story height used once as a site open item. Each estimate's basis is something on this building that the user can check (its own facade, its own shadow on open ground, a story count), with the pixels it was read from. An estimate scaled from another estimate says so and names that building, and the chain gets an open item. Every estimate goes in the ledger's estimates table with the same value.

Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive`. Screenshots, sheets, and the `_site` working set stay in underscore folders.

A tracing or check sheet that fails is fixed and made again, never skipped. With no Chrome or Edge on the computer, `page_check.py` and `trace_sheet.py` exit 3. Say plainly that the page was not opened, tested, or reviewed by eye. Never claim a check that did not run.

## Corrections

The ledger is how the model gets better. When the user brings a correction (a photo, a measure, "the library has a third floor"):

1. Add a row to the corrections table: building, field (height, name, or footprint), was, now, evidence, PENDING. Add the photo or note as a source if it is new.
2. Ask whether more are coming. Apply all PENDING rows in one pass when the user says so.
3. Apply: change the site file. A height that now has a source loses its estimates row and gains its source, locator, measures, and evidence. Mark each row APPLIED, or REJECTED with the reason in the evidence cell.
4. Rerun steps 8 to 13. The old page moves to `_archive` through the save gate. Archive the old site file and ledger in `_site/_archive` before you change them.

## Rules

- A footprint or height comes from a cited source or is marked estimated. Never place, size, or move a building from general knowledge without that mark (standard 2).
- When two sources disagree, a measured value wins over an unmeasured one, the user's own measure wins over another measure, then the newer source. A user's statement is a height source only when it gives a measured value (a tape, a drawing, a counted course with a measured size). Otherwise it is the basis of an estimate. Put the other value and both locators in the building's `note`.
- The page loads nothing at run time. Never add a script, style, font, map tile, or image from the network. Neither a request nor an override changes this. Say so once if the user asks for a library or a live map.
- Every building must be drawn, clickable, and on the overlay. `page_check.py` enforces it.
- Build only the model asked for (standard 4). No printed map, line of sight tool, or tour unless asked. Offer `print-card` in one line for a printed key.
- Labeling: when the rules file says `Label assisted work: yes`, pass `--label`. "Ask me each time" means ask before each product, and the answer covers that product only.
- In the reply: the file path, the building count, which buildings were counted and which left out, the estimated buildings by name, the sources with their terms, any PENDING rows and open items, and how to open it (double click the file).

## What the visual review blocks

Blocking: the model not visible or cut off in the desktop shots, an outline on the overlay clearly off its roof, a building floating above or sunk into the ground, a card whose text overflows or overlaps, controls that run off the phone width shot, unreadable text, stripes that cannot be seen on an estimated building. Not blocking: a preference about colors or camera angle. Fix blocking findings and rebuild. Report the rest once and stop.

## Scripts

- `scripts/fetch_usgs.py`: USGS only. `ground` (EPQS grid, at most 400 points) and `image` (NAIP orthophoto, at most 1400 px a side). Every download capped at 20 MB. `--dry-run` shows the calls.
- `scripts/site_check.py`: the gate. `--stage sources` before any building, `--table` for the user.
- `scripts/trace_sheet.py`: an enlarged crop of the orthophoto with a labeled pixel grid, and with `--site`, the traced outlines on it.
- `scripts/build_site.py`: the site to one offline HTML file. Refuses a site that fails the gate. Reuses the object-trainer renderer by relative path (`../object-trainer/scripts/engine.html`).
- `scripts/page_check.py`: static checks, the gate again, a match of the page against the site file (a stale page fails), the page's self test in a headless browser, and seven screenshots.
- `scripts/site_engine.html`: the page template. It carries no content. Never edit it for one product.

Dependencies: the standard library. A Chrome or Edge browser for the check, the sheets, and the screenshots. Each browser runs with its own temporary profile and is ended only through its own process handle.

## Sources

- FGDC. Content Standard for Digital Geospatial Metadata, FGDC-STD-001-1998, section 2.5 Lineage.
- USGS. Copyrights and Credits. Elevation Point Query Service docs and accuracy FAQ. USGSNAIPImagery image service.
- Biljecki, F., Ledoux, H., and Stoter, J. (2016). An improved LOD specification for 3D building models. Computers, Environment and Urban Systems, 59.
- OGC. CityGML 3.0 Conceptual Model.
- W3C. WCAG 2.2. W3C. Content Security Policy Level 3.
