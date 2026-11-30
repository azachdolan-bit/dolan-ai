# The site-model standard

Chosen 30 Nov 26 under the build rule that each new skill is researched before it is built. Zach asked for the build to run on its own, so this standard was written here for his review rather than waiting for an okay.

## What the research changed

| Finding | Source | What the tool does |
|---|---|---|
| A dataset's lineage has two parts: source information (citation, what each source contributed, its time period) and process steps (what was done, with which sources, when). | FGDC Content Standard for Digital Geospatial Metadata (FGDC-STD-001-1998), section 2.5 Lineage | The sources inventory is written first and each source names what it supplies (ground, footprints, heights, imagery, photos). Every building cites a source and a locator for its footprint and for its height. |
| Where several sources feed one dataset, a lineage code on each element or a source index is required. | FGDC CSDGM lineage FAQ | Each building carries its own source ids and locators. The page shows them on the building's card. |
| USGS authored or produced data are U.S. public domain and may be used without permission. USGS asks to be credited. Some third party material on USGS pages is not. | USGS, Copyrights and Credits. USGS, Crediting USGS | A fetched source comes from The National Map (USGS 3DEP ground, and USDA NAIP imagery it serves, credited to both). Public domain is claimed only for a U.S. government address. The source record carries its license line and its address, and the page credits it. |
| EPQS returns a 3DEP elevation for one point, interpolated from the dynamic elevation service. Its overall RMSE is about 0.53 m. USGS has moved the service's address before. | USGS, Elevation Point Query Service docs and accuracy FAQ | `fetch_usgs.py ground` samples a small grid point by point (at most 400 points) and records the address, the date, the resolution, and the acquisition dates. A failed call stops the fetch, it never fills a value. |
| A building footprint extruded to one height is level of detail 1. The same "LOD1" can be modeled 26 valid ways, for example at eave or at ridge height. | Biljecki, Ledoux, and Stoter, 2016. OGC CityGML | The model is LOD1 blocks, and the page says so. Each height says what it measures (roof top, eave, or estimated) so two LOD1 readings are not confused. |
| A building outline whose source is not public domain (some federal mirrors, community footprint sets) cannot be relied on as public domain without checking its license. | FEMA USA Structures catalog entries (conflicting license lines). OpenStreetMap is ODbL | Footprints are traced from a public domain orthophoto or come from a file the user supplies with its license. A source without a license line fails the gate. |
| Non-text content needs a text alternative. Color is never the only cue. Everything works from a keyboard. | W3C, WCAG 2.2 (1.1.1, 1.4.1, 2.1.1) | A building list of buttons does everything a click on the model does. Estimated buildings carry stripes and the word "estimated", not only a color. |
| A content security policy can forbid every network load a page makes. | W3C, Content Security Policy Level 3 | The page carries `default-src 'none'`. The orthophoto is embedded. Nothing is fetched at run time. |

What the research changed versus the plan's one line ("site-model" in the Build row, rebuilding an existing product from a public subject): the existing product's method was kept (sources inventoried first, every building placed from a cited source, a corrections ledger, an offline single page 3D view, a check overlay on the orthophoto). Research added the per building lineage (source id and locator for footprint and height), the license gate on every source, the cap on fetched data, the LOD1 statement and the height kind, and the stripes for estimated buildings.

## The standard

1. **Sources first.** The sources inventory is written before any building. Each source has an id, a title, a publisher, a license line, an address (or the user's own file), the date retrieved, and what it supplies. A fetched source is U.S. government public domain data from The National Map. The site box equals the photo's own box, and the export's returned extent is checked against it. Material the user supplies keeps the user's license line. No file over 20 MB is downloaded. Where the data needed is larger, the user supplies a small clip.
2. **Every building is placed from a cited source.** A footprint names its source and a locator (the image and pixel corners it was traced from, or the record in a supplied file). A footprint traced from an image is listed in image pixels so anyone can check it against the same image.
3. **A height is sourced or marked estimated.** A sourced height names its source, a locator, and what it measures (roof top or eave). An estimated height says so on the building, in the ledger with its basis, and on the page with stripes and the word "estimated". Nothing is filled from general knowledge without that mark.
4. **The corrections ledger.** One file holds the estimates table, the corrections table, and the open items table (every doubt, with what would settle it). A correction row names the building, the field, the value before, the value now, the evidence, and a status: PENDING, APPLIED, or REJECTED. Corrections are applied in one pass, then the page is rebuilt. An APPLIED row must match the model. PENDING rows and open items show on the page, and a lineage table lists every building's footprint corners, ground, and height source together.
5. **The model is LOD1.** Each footprint is extruded from the lowest ground under it to its height. Roof shapes, windows, and doors are not modeled, and the page says so. Overlapping footprints fail the gate.
6. **Ground from public elevation.** The ground is a grid of elevations from the cited source, covering every footprint. The vertical scale is true unless the user turns on the exaggeration control, which the page labels on the model. The page states its limits: not a survey, the grid spacing, the photo's pixel size, and that tall buildings lean in a photo.
7. **A check overlay.** The page draws every footprint on the orthophoto it was traced from, numbered, so a wrong trace shows.
8. **One offline file.** One HTML file, inline script and style, a content security policy that blocks the network, the orthophoto embedded, under 2 MB.
9. **Checked by machine and by eye.** `page_check.py` opens the page in a headless Chrome or Edge and runs its self test: every building drawn, clickable, its card carrying its lineage, every estimated building striped, every footprint on the overlay, every pending row shown. It writes screenshots for the visual-reviewer.
10. **Labeled when the rules file says so.** The label line sits in the page footer.

## Sources

- Federal Geographic Data Committee. Content Standard for Digital Geospatial Metadata, FGDC-STD-001-1998, section 2.5 Lineage. https://www.fgdc.gov/csdgmgraphical/dataq/lineage.htm and the lineage FAQ https://www.fgdc.gov/csdgmgraphical/dataq/lineage/faq.htm
- U.S. Geological Survey. Copyrights and Credits. https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits and Crediting USGS https://www.usgs.gov/information-policies-and-instructions/crediting-usgs
- U.S. Geological Survey. Elevation Point Query Service, version 1. https://epqs.nationalmap.gov/v1/docs and How accurate are the elevations generated by the Elevation Point Query Service? https://www.usgs.gov/faqs/how-accurate-are-elevations-generated-elevation-point-query-service-national-map
- U.S. Geological Survey, The National Map. USGS NAIP Imagery image service. https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer
- Biljecki, F., Ledoux, H., and Stoter, J. (2016). An improved LOD specification for 3D building models. Computers, Environment and Urban Systems, 59, 25 to 37. https://3d.bk.tudelft.nl/lod
- Open Geospatial Consortium. CityGML 3.0 Conceptual Model. https://docs.ogc.org/is/20-010/20-010.html
- Data.gov catalog entry, USA Structures. https://catalog.data.gov/dataset/usa-structures (license lines differ between mirrors, so it is not treated as public domain here)
- W3C. Web Content Accessibility Guidelines 2.2. https://www.w3.org/TR/WCAG22/
- W3C. Content Security Policy Level 3. https://www.w3.org/TR/CSP3/
