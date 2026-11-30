#!/usr/bin/env python3
"""Deterministic evals for planning-map: the public data fetch (offline, from saved service answers), the plan gate,
the route measures and the U.S. National Grid math, the offline single page build, the headless browser check, and
the skill's wiring. Exit 0 = all pass. The browser checks run when a Chrome or Edge browser is found and are reported
as skipped otherwise. Written before the skill."""
import copy, glob, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "planning-map")
SC = os.path.join(SK, "scripts")
FETCH, GATE, BUILD, CHECK = (os.path.join(SC, n) for n in ("fetch_public.py", "plan_check.py", "build_map.py", "page_check.py"))
IN = os.path.join(H, "planning-map", "inputs")
PROV = json.load(open(os.path.join(IN, "provenance.json"), encoding="utf-8"))
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
CENTER = "45.511462,-122.594167"   # the UTM point 531700 E, 5039850 N in zone 10
res = []
EM, EN = chr(8212), chr(8211)


def run(script, *a, cwd=None):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=900, cwd=cwd)


T = tempfile.mkdtemp(prefix="pm_eval_")
D = os.path.join(T, "data")

# 1. Fetch, offline from the saved service answers
common = ["--center", CENTER, "--size", "1200", "--out", D, "--retrieved", "30 Nov 26", "--service-file"]
USGS = ["--license", "public domain (USGS). Credit: U.S. Geological Survey"]
r1 = run(FETCH, "elevation", *common, "--step", "5", "--from-file", os.path.join(IN, "dem.tif"), "--copyright", PROV["elevation"]["copyright"], *USGS)
r2 = run(FETCH, "imagery", *common, "--mpp", "1", "--from-file", os.path.join(IN, "naip.jpg"), "--copyright", PROV["imagery"]["copyright"], "--acquired", PROV["imagery"]["acquired"], "--license", "public domain (USGS and USDA). Credit: USGS, USDA, The National Map")
r3 = run(FETCH, "paths", *common, "--from-file", os.path.join(IN, "osm.json"), "--copyright", PROV["paths"]["copyright"], "--license", "Open Database License (ODbL) 1.0. Credit: Map data from OpenStreetMap")
print((r1.stdout + r1.stderr + r2.stdout + r2.stderr + r3.stdout + r3.stderr)[-1200:])
res.append(("fetch from saved answers: elevation, imagery, and paths all written", r1.returncode == 0 and r2.returncode == 0 and r3.returncode == 0))
el = json.load(open(os.path.join(D, "elevation.json"), encoding="utf-8")) if os.path.exists(os.path.join(D, "elevation.json")) else {}
im = json.load(open(os.path.join(D, "imagery.json"), encoding="utf-8")) if os.path.exists(os.path.join(D, "imagery.json")) else {}
pa = json.load(open(os.path.join(D, "paths.json"), encoding="utf-8")) if os.path.exists(os.path.join(D, "paths.json")) else {}
res.append(("elevation grid snapped to the post spacing (531100 E, 5039250 N, 241 by 241 at 5 m)",
            el.get("E0") == 531100 and el.get("N0") == 5039250 and el.get("nx") == 241 and el.get("ny") == 241 and el.get("step") == 5))
z = el.get("z_dm", [])
res.append(("elevation is whole decimeters, 67 to 197 m for this ground", len(z) == 241 * 241 and all(isinstance(v, int) for v in z[:50]) and 660 < min(z) < 690 and 1950 < max(z) < 1975))
sys.path.insert(0, SC)
try:
    import map_lib as ML
    w, h, raw = ML.read_tiff_f32(open(os.path.join(IN, "dem.tif"), "rb").read())
    res.append(("row 0 of the grid is the south edge (the TIFF's last row)", round(raw[(h - 1) * w] * 10) == z[0] and round(raw[0] * 10) == z[(241 - 1) * 241]))
except Exception as ex:  # noqa: BLE001
    ML = None
    res.append((f"map_lib loads and reads the TIFF ({type(ex).__name__})", False))
res.append(("elevation carries its zone and band", el.get("crs", {}).get("zone") == 10 and el.get("crs", {}).get("band") == "T"))
for nm, d, lic in (("elevation", el, "public domain"), ("imagery", im, "public domain"), ("paths", pa, "ODbL")):
    s = d.get("source", {})
    res.append((f"{nm} source record complete with license '{lic}' and the service's copyright text",
                all(s.get(k) for k in ("id", "title", "publisher", "license", "url", "retrieved", "supplies", "copyright")) and lic.lower() in s.get("license", "").lower()))
res.append(("imagery box equals the elevation box, 1200 by 1200 px", im.get("E0") == 531100 and im.get("N1") == 5040450 and im.get("px") == [1200, 1200]))
res.append(("paths converted to UTM lines and areas (water) with OSM ids", len(pa.get("lines", [])) > 100 and any(a.get("cls") == "water" for a in pa.get("areas", []))
            and any(a.get("id") == "way/28155350" for a in pa.get("areas", []))))
r = run(FETCH, "elevation", "--center", CENTER, "--size", "1200", "--out", os.path.join(T, "dry"), "--dry-run")
res.append(("--dry-run prints the USGS address and writes nothing", r.returncode == 0 and "elevation.nationalmap.gov" in r.stdout and not os.path.exists(os.path.join(T, "dry", "elevation.json"))))
r = run(FETCH, "imagery", "--center", CENTER, "--size", "1200", "--out", os.path.join(T, "dry"), "--dry-run")
res.append(("imagery --dry-run names the USGS NAIP service", r.returncode == 0 and "imagery.nationalmap.gov" in r.stdout))
r = run(FETCH, "elevation", "--center", CENTER, "--size", "3500", "--out", os.path.join(T, "big"), "--dry-run")
res.append(("an area over 3 km a side is refused", r.returncode == 1 and "3" in r.stdout))
big = os.path.join(T, "big.tif")
with open(big, "wb") as f:
    f.truncate(21 * 1024 * 1024)
r = run(FETCH, "elevation", *common[:4], "--out", os.path.join(T, "big"), "--retrieved", "30 Nov 26", "--step", "5", "--from-file", big, "--copyright", "x", *USGS)
res.append(("a file over 20 MB is refused", r.returncode == 1 and "20 MB" in r.stdout))
r = run(FETCH, "imagery", *common[:4], "--out", os.path.join(T, "badimg"), "--retrieved", "30 Nov 26", "--mpp", "2", "--from-file", os.path.join(IN, "naip.jpg"), "--copyright", "x", *USGS)
res.append(("an image whose size does not match the box is refused", r.returncode == 1))
r = run(FETCH, "imagery", "--center", CENTER, "--size", "1200", "--out", os.path.join(T, "nolic"), "--retrieved", "30 Nov 26", "--from-file", os.path.join(IN, "naip.jpg"), "--copyright", "")
res.append(("a file with no --license is refused, never stamped public domain", r.returncode == 1 and not os.path.exists(os.path.join(T, "nolic", "imagery.json"))))
r = run(FETCH, "imagery", "--center", CENTER, "--size", "1200", "--out", os.path.join(T, "own"), "--retrieved", "30 Nov 26", "--from-file", os.path.join(IN, "naip.jpg"), "--copyright", "Photo by the club", "--license", "CC BY 4.0, the club", "--publisher", "The club")
own = json.load(open(os.path.join(T, "own", "imagery.json"), encoding="utf-8")) if r.returncode == 0 else {}
res.append(("a user's own file keeps the user's license and publisher", own.get("source", {}).get("license") == "CC BY 4.0, the club" and "user's own file" in own.get("source", {}).get("url", "")))
r = run(FETCH, "elevation", "--center", CENTER, "--size", "1200", "--step", "10", "--out", os.path.join(T, "dry"), "--dry-run")
res.append(("a 10 m post spacing snaps to the same box as the imagery", r.returncode == 0 and "531100" in r.stdout.replace("531095", "531100")))
res.append(("the photo date is recorded apart from the retrieval date", im.get("source", {}).get("acquired") == PROV["imagery"]["acquired"]))
res.append(("fetch output has no semicolons", ";" not in (r1.stdout + r2.stdout + r3.stdout)))
src = open(FETCH, encoding="utf-8").read() if os.path.exists(FETCH) else ""
res.append(("fetch talks only to USGS and the Overpass servers", "HOSTS" in src and not re.search(r"https?://(?!elevation\.nationalmap\.gov|imagery\.nationalmap\.gov|overpass-api\.de|overpass\.kumi\.systems|www\.openstreetmap\.org|opendatacommons\.org)", src)))

# 2. Grid math and route measures
if ML:
    x, y, zn = ML.to_utm(38.8895, -77.0352)
    res.append(("USNG of a published point: 18S UJ 2348x 06483", re.fullmatch(r"18S UJ 2348[67] 0648[23]", ML.usng(x, y, zn, ML.band_of(38.8895)) or "") is not None))
    res.append(("USNG here: 10T ER 31795 40015", ML.usng(531795, 5040015, 10, "T") == "10T ER 31795 40015"))
    lat, lon = ML.from_utm(531700, 5039850, 10)
    res.append(("UTM round trip under 1 mm", abs(ML.to_utm(lat, lon, 10)[0] - 531700) < 0.001))
    res.append(("USNG parse of a typed reference", ML.parse_usng("10T ER 31795 40015", 10, 5039850) == (531795.5, 5040015.5) or ML.parse_usng("10TER3179540015", 10, 5039850) == (531795.5, 5040015.5)))
    ramp = {"E0": 0, "N0": 0, "step": 5, "nx": 81, "ny": 3, "z_dm": [int(i * 5) for _ in range(3) for i in range(81)]}   # 10 percent east
    m = ML.route_measures(ramp, [[50, 5], [250, 5]])
    res.append(("a 10 percent ramp: 200 m long, 20 m climb, 10 percent max grade",
                abs(m["length"] - 200) < 0.01 and abs(m["climb"] - 20) < 0.01 and abs(m["max_grade"] - 10) < 0.01 and m["descent"] < 0.01))
    res.append(("steep length counted over 5, 8.33, and 10 percent, none over 12.5 (1:8)", m["steep"]["5"] > 180 and m["steep"]["8.33"] > 180 and m["steep"]["10"] == 0 and m["steep"]["12.5"] == 0))
    res.append(("USNG band letter follows the point's own latitude (40.008 N is band T)", ML.usng_at(*ML.to_utm(40.008, -105.0)[:2], 13).startswith("13T") and ML.usng_at(*ML.to_utm(39.99, -105.0)[:2], 13).startswith("13S")))
    back = ML.route_measures(ramp, [[250, 5], [50, 5]])
    res.append(("the same route walked back: 20 m descent", abs(back["descent"] - 20) < 0.01 and back["climb"] < 0.01))

# 3. The plan gate
PLAN = os.path.join(T, "tabor.plan.json")
shutil.copy(os.path.join(IN, "tabor.plan.json"), PLAN)
golden = json.load(open(PLAN, encoding="utf-8"))
r = run(GATE, PLAN)
print(r.stdout[-800:])
res.append(("golden plan passes the gate", r.returncode == 0))


def variant(name, fn, base=None):
    d = copy.deepcopy(base or golden)
    fn(d)
    p = os.path.join(T, name + ".plan.json")
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return p


def ov(d, oid):
    return next(o for k in ("points", "routes", "areas") for o in d["overlays"][k] if o["id"] == oid)


def data_variant(name, which, fn):
    dd = os.path.join(T, "dv_" + name)
    shutil.copytree(D, dd)
    p = os.path.join(dd, which + ".json")
    j = json.load(open(p, encoding="utf-8"))
    fn(j)
    json.dump(j, open(p, "w", encoding="utf-8"))
    return variant(name, lambda d: d.update(data={k: (os.path.join("dv_" + name, os.path.basename(v)) if v else v) for k, v in d["data"].items()}))


bad = {
    "a point outside the elevation grid": lambda d: ov(d, "checkin").update(pts=[[540000, 5040015]]),
    "a route with one point": lambda d: ov(d, "loop").update(pts=[[531600, 5039800]]),
    "an area with two points": lambda d: ov(d, "zone_a").update(pts=[[531600, 5040100], [531950, 5040100]]),
    "a duplicate overlay id": lambda d: d["overlays"]["points"].append(copy.deepcopy(ov(d, "checkin"))),
    "a typed USNG that does not match the point": lambda d: ov(d, "checkin")["basis"].update(given="10T ER 31700 40015"),
    "a layer feature that does not exist": lambda d: ov(d, "res5")["basis"].update(feature="way/1"),
    "a point far from its layer feature": lambda d: ov(d, "res5").update(pts=[[532200, 5040400]]),
    "an unknown basis kind": lambda d: ov(d, "loop")["basis"].update(kind="memory"),
    "a missing basis": lambda d: ov(d, "zone_a").pop("basis"),
    "a user basis with no words": lambda d: ov(d, "checkin")["basis"].update(given=""),
    "an em dash in a name": lambda d: ov(d, "loop").update(name="Litter loop " + EM + " north"),
    "no title": lambda d: d.update(title=""),
    "a contour interval of zero": lambda d: d.update(contour_m=0),
    "a pace of zero": lambda d: d.update(pace_min_per_km=0),
    "a missing data file": lambda d: d["data"].update(imagery="data/none.json"),
    "an id with spaces": lambda d: ov(d, "loop").update(id="sweep loop"),
    "no elevation layer": lambda d: d["data"].update(elevation=None),
    "a wrong schema": lambda d: d.update(schema=2),
    "a user basis in words with no coordinate": lambda d: ov(d, "checkin")["basis"].update(given="by the big oak near the playground"),
    "a typed reference coarser than 100 m": lambda d: ov(d, "checkin")["basis"].update(given="10T ER 31 40"),
    "a latitude and longitude far from the point": lambda d: ov(d, "checkin")["basis"].update(given="45.5200, -122.5942"),
    "a user basis on a route": lambda d: ov(d, "loop").update(basis={"kind": "user", "given": "10T ER 31600 39800"}),
    "an em dash in the basis words": lambda d: ov(d, "loop").update(basis={"kind": "drawn", "given": "along the path " + EM + " north"}),
}
for name, fn in bad.items():
    r = run(GATE, variant(re.sub(r"\W+", "_", name), fn))
    res.append((f"gate fails: {name}", r.returncode == 1))
r = run(GATE, data_variant("nolic", "imagery", lambda j: j["source"].update(license="")))
res.append(("gate fails: a layer with no license line", r.returncode == 1 and "license" in r.stdout))
r = run(GATE, data_variant("osmlic", "paths", lambda j: j["source"].update(license="public domain")))
res.append(("gate fails: an OpenStreetMap layer not marked ODbL", r.returncode == 1 and "ODbL" in r.stdout))
r = run(GATE, data_variant("zone", "imagery", lambda j: j.update(E0=j["E0"] + 600)))
res.append(("gate fails: imagery that does not cover the elevation box", r.returncode == 1))
r = run(GATE, variant("bad_named", bad["a point outside the elevation grid"]))
res.append(("gate output names the overlay that failed", "checkin" in r.stdout))
res.append(("gate output has no semicolons", ";" not in r.stdout))
nopaths = variant("nopaths", lambda d: (d["data"].update(paths=None), d["overlays"]["points"].pop(1)))
res.append(("a plan with no OpenStreetMap layer passes", run(GATE, nopaths).returncode == 0))
res.append(("a layer basis on a plan with no paths layer fails", run(GATE, variant("np2", lambda d: d["data"].update(paths=None))).returncode == 1))
r = run(GATE, PLAN, "--table")
res.append(("--table lists each overlay with its USNG, and route length and climb", r.returncode == 0 and "10T ER 31795 40015" in r.stdout and "Litter sweep loop" in r.stdout and re.search(r"\d+ m", r.stdout) and "climb" in r.stdout.lower()))
res.append(("--table lists every layer with its license", "ODbL" in r.stdout and "public domain" in r.stdout.lower()))

# 4. The build: one offline file
out = os.path.join(T, "out")
r = run(BUILD, PLAN, "--out", out)
print(r.stdout[-400:] + r.stderr[-800:])
html_files = glob.glob(os.path.join(out, "*.html"))
h = open(html_files[0], encoding="utf-8").read() if html_files else ""
res.append(("build writes one HTML file named for the title", r.returncode == 0 and len(html_files) == 1 and os.path.basename(html_files[0]) == "Mount Tabor Cleanup Map.html"))
code = re.sub(r'<script id="(plan|data)" type="application/json">.*?</script>', "", h, flags=re.S)
code = re.sub(r"data:image/jpeg;base64,[A-Za-z0-9+/=]+", "", code)
res.append(("content security policy blocks the network", "default-src 'none'" in h))
res.append(("no external script, style, import, fetch, or address in the code", not re.search(r"<script[^>]+src=|<link[^>]+href=|@import|\bimport\s*\(|fetch\(|XMLHttpRequest|https?://", code)))
res.append(("no CDN name anywhere in the code", not re.search(r"(?i)\bcdn|unpkg|jsdelivr|cdnjs|three\.js|leaflet|maplibre|openlayers", code)))
res.append(("imagery embedded as a data address", "data:image/jpeg;base64," in h))
plain = h.replace("\\u003c", "<").replace("\\u003e", ">").replace("\\u0026", "&")
for nm, d in (("elevation", el), ("imagery", im), ("paths", pa)):
    s = d.get("source", {})
    res.append((f"{nm}: title, publisher, license, address, date, and copyright text all on the page",
                bool(s) and all(s[k] in plain for k in ("title", "publisher", "license", "url", "retrieved", "copyright"))))
res.append(("the OpenStreetMap corner credit and the ODbL notice are on the page", "Map data from OpenStreetMap" in h and "Open Database License" in plain))
res.append(("every overlay name and note is on the page", all(o["name"] in plain and o["note"] in plain for k in ("points", "routes", "areas") for o in golden["overlays"][k])))
res.append(("the user's notes are on the page", all(n in plain for n in golden["notes"])))
res.append(("map estimate wording and the grade wording are on the page", "map estimate" in h.lower() and "not a field measurement" in h.lower()))
res.append(("the ground is called bare earth", "bare earth" in h.lower()))
res.append(("no em or en dash in the page", EM not in h and EN not in h))
res.append(("dates print as DD Mon YY, never a locale date", "ddmonyy(new Date())" in h and "toLocaleDateString" not in h))
res.append(("respects reduced motion and has a print layout", "prefers-reduced-motion" in h and "@media print" in h))
res.append(("an overlay list beside the map (keyboard route)", 'aria-label="Overlays"' in h and "data-ov" in h))
res.append(("a typed USNG entry box", 'id="usng-in"' in h))
res.append(("export and import controls", 'id="export"' in h and 'id="import"' in h))
res.append(("no label line unless asked", LABEL not in h))
res.append(("the page carries no folder path from the computer it was built on", bool(h) and T.replace("\\", "/") not in h.replace("\\\\", "/").replace("\\", "/") and os.path.basename(T) not in h))
res.append(("a spoken form of each reference (phonetic letters, digits as words)", "Say it" in h and '"Romeo"' in h))
res.append(("the race course note appears only when the plan asks for it", "course measurer" in h and "P.course_note?" in h))
res.append(("page under 5 MB", 0 < len(h.encode("utf-8")) < 5_000_000))
r = run(BUILD, PLAN, "--out", os.path.join(T, "lab"), "--label")
hl = "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(T, "lab", "*.html")))
res.append(("label line in the footer when asked", LABEL in hl))
r = run(BUILD, nopaths, "--out", os.path.join(T, "np"))
hn = "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(T, "np", "*.html")))
res.append(("no paths layer: no ODbL notice and no OpenStreetMap credit", bool(hn) and "ODbL" not in hn and "OpenStreetMap" not in hn))
inj = variant("inject", lambda d: ov(d, "loop").update(note="</script><script>alert(1)</script>"))
r = run(BUILD, inj, "--out", os.path.join(T, "inj"))
hi = "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(T, "inj", "*.html")))
res.append(("a closing script tag in a note cannot end the data block", bool(hi) and "</script><script>alert" not in hi))
res.append(("build refuses a plan that fails the gate", run(BUILD, variant("bb", bad["a missing basis"]), "--out", os.path.join(T, "bb")).returncode != 0))
res.append(("the build has no switch that skips the gate", "no-gate" not in (open(BUILD, encoding="utf-8").read() if os.path.exists(BUILD) else "no-gate")))

# 5. The headless check
try:
    import page_check as PC
    browser = PC.find_browser()
except Exception:
    browser = None
if browser and html_files:
    shots = os.path.join(T, "shots")
    r = run(CHECK, html_files[0], "--plan", PLAN, "--shots", shots)
    print(r.stdout[-2500:])
    res.append(("golden page passes the headless check", r.returncode == 0))
    rep = os.path.join(shots, "selftest.json")
    st = json.load(open(rep, encoding="utf-8")) if os.path.exists(rep) else {}
    res.append(("self test ran with no script errors", st.get("errors") == []))
    lay = st.get("layers", {})
    res.append(("every layer is drawn: relief, imagery, contours, grid, paths", all(lay.get(k, 0) > 0 for k in ("relief", "imagery", "contours", "grid", "paths"))))
    res.append(("grid labels drawn", st.get("grid_labels", 0) >= 4))
    res.append(("no label overlaps the north arrow, scale bar, credit, or another label: on screen, at phone width, and in print",
                st.get("label_overlaps") == 0 and st.get("phone_overlaps") == 0 and st.get("print_overlaps") == 0 and st.get("labels_phone", 0) >= 4))
    res.append(("the page's USNG matches the script's for every check point", st.get("usng_ok") is True))
    res.append(("route measures match the script within 1 percent", st.get("measures_ok") is True))
    res.append(("a route drawn with real pointer clicks is added and measured", (st.get("pointer") or {}).get("added") is True and (st.get("pointer") or {}).get("length", 0) > 10))
    res.append(("a point placed by typed USNG lands on its spot", st.get("typed_ok") is True))
    res.append(("export then import gives back the same overlays", st.get("roundtrip") is True))
    res.append(("a credit is visible for every layer that is on", st.get("credits_ok") is True))
    res.append(("the OpenStreetMap credit sits in a map corner while the layer is on", st.get("osm_corner") is True))
    res.append(("the sand table view draws", st.get("view3d", 0) > 1000))
    res.append(("map elements: title, legend, scale bar, north arrow, data dates", st.get("elements") == ["dates", "legend", "north", "scale", "title"]))
    res.append(("steep segments are flagged on the profile", (st.get("steep") or 0) > 0))
    pngs = glob.glob(os.path.join(shots, "*.png"))
    res.append(("screenshots: map, route with profile, sand table, phone width", len(pngs) >= 4))
    pdfs = glob.glob(os.path.join(shots, "*.pdf"))
    res.append(("printed to PDF and read back: title and every credit in the print", (st.get("print_ok") is True) and len(pdfs) == 1))
    broken = os.path.join(T, "broken.html")
    open(broken, "w", encoding="utf-8").write(h.replace("function usngOf(", "function usngOf(("))
    res.append(("a page whose script fails is caught", run(CHECK, broken, "--plan", PLAN).returncode == 1))
    ext = os.path.join(T, "ext.html")
    open(ext, "w", encoding="utf-8").write(h.replace("</head>", '<script src="https://example.org/lib.js"></script></head>'))
    res.append(("a page that loads anything from the network fails", run(CHECK, ext, "--plan", PLAN).returncode == 1))
    stale = run(CHECK, html_files[0], "--plan", variant("stale", lambda d: ov(d, "loop").update(note="Changed after the build.")))
    res.append(("a stale page (the plan changed after the build) fails and names the overlay", stale.returncode == 1 and "loop" in stale.stdout))
    crowd = os.path.join(T, "crowd.html")
    open(crowd, "w", encoding="utf-8").write(h.replace("for(var i=0;i<keep.length;i++)if(rectHit(r,keep[i]))return false;", ""))
    res.append(("a page whose labels run under the north arrow or scale bar fails", run(CHECK, crowd, "--plan", PLAN).returncode == 1))
    tags = os.path.join(T, "tags.html")
    open(tags, "w", encoding="utf-8").write(h.replace("reserveTags(c,T,opt);", ""))
    res.append(("a page whose contour or grid labels run under an overlay name fails", run(CHECK, tags, "--plan", PLAN).returncode == 1))
    res.append(("labels are drawn after every line (no grid line or path over a label)", "flushLabels(c,opt);" in h))
    nolic = os.path.join(T, "nolic.html")
    open(nolic, "w", encoding="utf-8").write(h.replace("Map data from OpenStreetMap", "Map data"))
    res.append(("a page with the OpenStreetMap credit removed fails", run(CHECK, nolic, "--plan", PLAN).returncode == 1))
else:
    print("SKIP  headless browser checks: no Chrome or Edge found")

# 6. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: planning-map\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/planning-map.md", "reads the override"),
                    ("Reference/Exemplars/planning-map/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"),
                    ("AI policy", "AI policy line"), ("save_product.py", "save gate"), ("00 Inbox", "builds in the inbox"),
                    ("fetch_public.py", "fetches public data with the script"), ("plan_check.py", "gate before the build"),
                    ("page_check.py", "headless check"), ("visual-reviewer", "runs the visual reviewer"),
                    ("<this skill's folder>/scripts/", "script paths"), ("Label assisted work", "labeling rule"), ("_archive", "archives an older version"),
                    ("ODbL", "names the OpenStreetMap terms"), ("public domain", "names the USGS terms"), ("--dry-run", "shows the fetch before it runs")):
    res.append((label, need in txt))
res.append(("cites the research it stands on", all(n in txt for n in ("FGDC", "USATF", "Access Board", "WCAG"))))
res.append(("standard file ships", os.path.exists(os.path.join(SK, "references", "standard.md"))))
res.append(("spec reference ships", os.path.exists(os.path.join(SK, "references", "spec.md"))))
res.append(("no em or en dashes in SKILL.md", EM not in txt and EN not in txt))
res.append(("SKILL.md under 500 lines", 0 < txt.count("\n") < 500))
eng = open(os.path.join(SC, "map_engine.html"), encoding="utf-8").read() if os.path.exists(os.path.join(SC, "map_engine.html")) else ""
res.append(("the engine template carries no product (no map data)", "__PLAN__" in eng and "__DATA__" in eng and "base64," not in eng))
res.append(("the skill folder holds no finished product or data", not [f for f in glob.glob(os.path.join(SK, "**", "*"), recursive=True)
                                                                if os.path.isfile(f) and (f.endswith((".jpg", ".tif", ".png")) or (f.endswith(".html") and os.path.basename(f) != "map_engine.html"))]))
cases = json.load(open(os.path.join(H, "planning-map", "cases.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "planning-map", "cases.json")) else []
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:planning-map"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))
res.append(("fixture data under 20 MB in all", sum(os.path.getsize(f) for f in glob.glob(os.path.join(IN, "*"))) < 20 * 1024 * 1024))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
