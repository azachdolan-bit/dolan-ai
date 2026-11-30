#!/usr/bin/env python3
"""Deterministic evals for site-model: the sources and lineage gate (site_check.py), the offline single page build
(build_site.py), the headless browser check (page_check.py), the USGS fetch guard (fetch_usgs.py, offline cases
only), and the skill's wiring. Exit 0 = all pass. The browser checks run when a Chrome or Edge browser is found
and are reported as skipped otherwise. Written before the skill."""
import copy, glob, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "site-model")
SC = os.path.join(SK, "scripts")
GATE, BUILD, CHECK, FETCH = (os.path.join(SC, n) for n in ("site_check.py", "build_site.py", "page_check.py", "fetch_usgs.py"))
IN = os.path.join(H, "site-model", "inputs")
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
res = []


def run(script, *a, env=None):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    e = dict(os.environ, **(env or {}))
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=600, env=e)


T = tempfile.mkdtemp()
for f in os.listdir(IN):
    shutil.copy(os.path.join(IN, f), T)
SPEC = os.path.join(T, "park.site.json")
LEDGER = os.path.join(T, "park-ledger.md")
golden = json.load(open(SPEC, encoding="utf-8"))
ledger_txt = open(LEDGER, encoding="utf-8").read()


def variant(name, fn, ledger=None):
    d = copy.deepcopy(golden)
    fn(d)
    if ledger is not None:
        lp = os.path.join(T, name + "-ledger.md")
        open(lp, "w", encoding="utf-8").write(ledger)
        d["ledger"] = os.path.basename(lp)
    p = os.path.join(T, name + ".site.json")
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return p


def b(d, bid):
    return next(x for x in d["buildings"] if x["id"] == bid)


def src(d, sid):
    return next(x for x in d["sources"] if x["id"] == sid)


# 1. The gate: sources first, every building traced to a source or marked estimated
r = run(GATE, SPEC)
res.append(("golden site passes the gate", r.returncode == 0))
nob = variant("no_buildings", lambda d: d.update(buildings=[]))
res.append(("a sources inventory with no buildings passes --stage sources", run(GATE, nob, "--stage", "sources").returncode == 0))
res.append(("the same file fails the full gate (no buildings)", run(GATE, nob).returncode == 1))
bad = {
    "a source with no license": lambda d: src(d, "N").update(license=""),
    "a source licensed ODbL (not public domain, not the user's own)": lambda d: src(d, "N").update(license="ODbL 1.0", invented=False, url="https://example.org/x"),
    "a public domain source with no address": lambda d: src(d, "G").update(license="public domain (USGS)", invented=False, url=""),
    "a source with no title": lambda d: src(d, "U").update(title=""),
    "a duplicate source id": lambda d: d["sources"].append(copy.deepcopy(src(d, "U"))),
    "a source that supplies nothing": lambda d: src(d, "U").update(supplies=[]),
    "a source that supplies an unknown kind": lambda d: src(d, "U").update(supplies=["rumors"]),
    "a missing source file": lambda d: src(d, "U").update(file="nowhere.md"),
    "a footprint citing an unknown source": lambda d: b(d, "B1")["footprint"].update(source="Z"),
    "a footprint citing a source that does not supply footprints": lambda d: b(d, "B1")["footprint"].update(source="G"),
    "a footprint with no locator": lambda d: b(d, "B1")["footprint"].update(locator=""),
    "a footprint with two corners": lambda d: b(d, "B1")["footprint"].update(px=[[20, 20], [90, 20]]),
    "a footprint that crosses itself": lambda d: b(d, "B1")["footprint"].update(px=[[20, 20], [90, 70], [90, 20], [20, 70]]),
    "a footprint off the image": lambda d: b(d, "B2")["footprint"].update(px=[[150, 30], [270, 30], [270, 45], [150, 45]]),
    "a footprint with both px and m": lambda d: b(d, "B2")["footprint"].update(m=[[1, 1], [5, 1], [5, 5]]),
    "two overlapping footprints": lambda d: b(d, "B2")["footprint"].update(px=[[80, 30], [110, 30], [110, 45], [80, 45]]),
    "a building with no height": lambda d: b(d, "B1").pop("height"),
    "a height neither sourced nor estimated": lambda d: b(d, "B1").update(height={"m": 9.0}),
    "an estimated height with no basis": lambda d: b(d, "B2")["height"].update(basis=""),
    "an estimated height missing from the ledger": lambda d: b(d, "B2").update(id="B9"),
    "an estimated height that differs from the ledger": lambda d: b(d, "B4")["height"].update(m=4.0),
    "a height of zero": lambda d: b(d, "B1")["height"].update(m=0),
    "a height of 500 m": lambda d: b(d, "B1")["height"].update(m=500),
    "a sourced height citing a source that does not supply heights": lambda d: b(d, "B1")["height"].update(source="G"),
    "a sourced height with no locator": lambda d: b(d, "B1")["height"].update(locator=""),
    "a sourced height with no measures (roof top or eave)": lambda d: b(d, "B1")["height"].pop("measures"),
    "a sourced height whose evidence is not in the source file": lambda d: b(d, "B1")["height"].update(evidence="The library branch roof is 12.0 m above the sidewalk"),
    "evidence that does not carry the height number": lambda d: b(d, "B1")["height"].update(m=9.5),
    "evidence on a different line than the locator": lambda d: b(d, "B1")["height"].update(locator="park-notes.md line 6"),
    "a duplicate building id": lambda d: d["buildings"].append(copy.deepcopy(b(d, "B2")) | {"name": "Second shed"}),
    "an em dash in a building name": lambda d: b(d, "B1").update(name="Library — branch"),
    "a missing ground file": lambda d: d["ground"].update(file="nowhere.json"),
    "a ground source that does not supply ground": lambda d: d["ground"].update(source="U"),
    "an ortho source that does not supply imagery": lambda d: d["ortho"].update(source="U"),
    "a missing ledger file": lambda d: d.update(ledger="nowhere.md"),
    "a bbox with west east of east": lambda d: d["bbox"].update(west=-74.99),
}
bad.update({
    "a public domain claim on a non government address": lambda d: src(d, "G").update(license="public domain", invented=False, url="https://example.org/data"),
    "no orthophoto": lambda d: d.pop("ortho"),
    "a sourced height with no evidence": lambda d: b(d, "B1")["height"].pop("evidence"),
    "a height in feet taken as meters": lambda d: b(d, "B1")["height"].update(m=30.0, evidence="The library branch roof is 30 ft above the sidewalk"),
    "a footprint outside the ground grid": lambda d: d["ground"].update(file="small-ground.json"),
})
json.dump({"bbox": {"west": -75.0, "south": 40.0, "east": -74.9993, "north": 40.0004}, "nx": 2, "ny": 2, "units": "m", "z": [[100, 100], [100, 100]]},
          open(os.path.join(T, "small-ground.json"), "w"))
for name, fn in bad.items():
    r = run(GATE, variant(re.sub(r"\W+", "_", name)[:40], fn))
    res.append((f"gate fails: {name}", r.returncode == 1))
r = run(GATE, variant("named", bad["a footprint with no locator"]))
res.append(("gate output names the building that failed", "B1" in r.stdout))
res.append(("gate output has no semicolons", ";" not in r.stdout))
ledger_bad = {
    "an APPLIED height row that does not match the model": ledger_txt.replace("| 8.0 | 9.0 |", "| 8.0 | 9.5 |"),
    "a ledger row for an unknown building": ledger_txt.replace("| 2 | B3 |", "| 2 | B7 |"),
    "a ledger row with an unknown status": ledger_txt.replace("| PENDING |", "| MAYBE |"),
    "a ledger with no estimates table": ledger_txt.replace("## Estimates", "## Guesses"),
    "a ledger with no open items table": ledger_txt.replace("## Open items", "## Later"),
    "an open item that does not say what would settle it": ledger_txt.replace("| a tape measure along the shed |", "| |"),
    "an estimate row for a building whose height is sourced": ledger_txt.replace("| B4 | height | 3.5 | one story block building, about 3.5 m |", "| B4 | height | 3.5 | one story block building, about 3.5 m |\n| B1 | height | 9.0 | guess |"),
}
for name, lt in ledger_bad.items():
    r = run(GATE, variant(re.sub(r"\W+", "_", name)[:40], lambda d: None, ledger=lt))
    res.append((f"gate fails: {name}", r.returncode == 1))
open(os.path.join(T, "park-notes-ft.md"), "w", encoding="utf-8").write(open(os.path.join(T, "park-notes.md"), encoding="utf-8").read().replace("9.0 m above", "29.5 ft above"))
ft_ok = variant("feet", lambda d: (src(d, "U").update(file="park-notes-ft.md"), b(d, "B1")["height"].update(m=8.99, evidence="The library branch roof is 29.5 ft above the sidewalk"),
                                  b(d, "B1")["footprint"]), ledger=ledger_txt.replace("| 8.0 | 9.0 |", "| 8.0 | 8.99 |"))
res.append(("a height given in feet and converted to meters passes", run(GATE, ft_ok).returncode == 0))
json.dump({"bbox": {"west": -75.0, "south": 40.0, "east": -74.9985928, "north": 40.0009}, "px": [240, 180]}, open(os.path.join(T, "park-aerial.json"), "w"))
res.append(("a site box that differs from the photo's own box fails", run(GATE, SPEC).returncode == 1))
os.remove(os.path.join(T, "park-aerial.json"))
m_ok = variant("meters", lambda d: b(d, "B2")["footprint"].pop("px") and b(d, "B2")["footprint"].update(m=[[75, 66], [85, 66], [85, 73], [75, 73]]))
res.append(("a footprint in meters (from a supplied file) passes", run(GATE, m_ok).returncode == 0))
pd_ok = variant("pd_ok", lambda d: src(d, "G").update(license="public domain (USGS)", invented=False, url="https://epqs.nationalmap.gov/v1/json"))
res.append(("a USGS public domain source with an address passes", run(GATE, pd_ok).returncode == 0))
r = run(GATE, SPEC, "--table")
res.append(("--table prints the lineage table (building, footprint source, height, estimated)", r.returncode == 0 and "Library branch" in r.stdout and "estimated" in r.stdout and "park-notes.md line 5" in r.stdout))
res.append(("--table lists the pending ledger rows and the open items", "PENDING" in r.stdout and "Open items: 2" in r.stdout))

# 2. The build: one offline file
out = os.path.join(T, "out")
r = run(BUILD, SPEC, "--out", out)
print(r.stdout[-600:], r.stderr[-600:])
html_files = glob.glob(os.path.join(out, "*.html"))
h = open(html_files[0], encoding="utf-8").read() if html_files else ""
res.append(("build writes one HTML file", r.returncode == 0 and len(html_files) == 1))
res.append(("file named for the spec title", bool(html_files) and os.path.basename(html_files[0]) == "Elm Street Pocket Park Site Model.html"))
code = re.sub(r'<script id="site" type="application/json">.*?</script>', "", h, flags=re.S)
code = re.sub(r"data:image/png;base64,[A-Za-z0-9+/=]+", "", code)
res.append(("a content security policy blocks the network", "default-src 'none'" in h))
res.append(("no external script, style, or import", not re.search(r"<script[^>]+src=|<link[^>]+href=|@import|\bimport\s*\(|fetch\(|XMLHttpRequest|https?://", code)))
res.append(("no CDN name anywhere in the code", not re.search(r"(?i)\bcdn|unpkg|jsdelivr|cdnjs|three\.js|three\.min", code)))
res.append(("the orthophoto is embedded", "data:image/png;base64," in h))
plain = h.replace("\\u0027", "'")
res.append(("every building name and footprint locator is in the page", all(x["name"] in plain and x["footprint"]["locator"] in plain for x in golden["buildings"])))
res.append(("every source title is in the page", all(s["title"] in plain for s in golden["sources"])))
res.append(("estimate bases are in the page", all(x["height"].get("basis", "") in plain for x in golden["buildings"])))
res.append(("the pending ledger row is in the page", "add the patio cover to x 228" in plain))
res.append(("the page says the model is LOD1 blocks with no roofs or openings", "LOD1" in h and re.search(r"(?i)roof shapes", h) is not None))
res.append(("the page reuses the object-trainer renderer (marker)", "renderer from object-trainer" in h))
res.append(("no em or en dash in the page", "—" not in h and "–" not in h))
res.append(("respects reduced motion", "prefers-reduced-motion" in h))
res.append(("a building list beside the canvas (keyboard route)", "data-bldg" in h and 'aria-label="Buildings"' in h))
res.append(("five modes: model, overlay, lineage, ledger, sources", all(f'data-m="{m}"' in h for m in ("model", "overlay", "lineage", "ledger", "sources"))))
res.append(("the open items are in the page", "a tape measure along the shed" in plain))
res.append(("an invented source is marked on the page", "Invented example" in h))
res.append(("no label line unless asked", LABEL not in h))
r = run(BUILD, SPEC, "--out", os.path.join(T, "lab"), "--label")
hl = open(glob.glob(os.path.join(T, "lab", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("label line in the footer when asked", LABEL in hl))
inj = variant("inject", lambda d: b(d, "B1").update(note="</script><script>alert(1)</script>"))
r = run(BUILD, inj, "--out", os.path.join(T, "inj"))
hi = open(glob.glob(os.path.join(T, "inj", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("a closing script tag in the data cannot end the data block", bool(hi) and "</script><script>alert" not in hi))
res.append(("build refuses a site that fails the gate", run(BUILD, variant("b_bad", bad["an estimated height missing from the ledger"]), "--out", os.path.join(T, "bb")).returncode != 0))
r = run(BUILD, SPEC, "--out", os.path.join(T, "noeng"), env={"SITE_MODEL_RENDERER": os.path.join(T, "missing.html")})
res.append(("build stops and says so when the shared renderer is missing", r.returncode != 0 and "renderer" in r.stdout.lower()))
res.append(("the build has no switch that skips the gate", "no-gate" not in (open(BUILD, encoding="utf-8").read() if os.path.exists(BUILD) else "no-gate")))
res.append(("page under 2 MB", 0 < len(h.encode("utf-8")) < 2_000_000))

# 3. The headless check
sys.path.insert(0, SC)
try:
    import page_check as PC
    browser = PC.find_browser()
except Exception:
    browser = None
if browser and html_files:
    shots = os.path.join(T, "shots")
    r = run(CHECK, html_files[0], "--spec", SPEC, "--shots", shots)
    print(r.stdout[-1500:])
    res.append(("golden page passes the headless check", r.returncode == 0))
    rep = os.path.join(shots, "selftest.json")
    st = json.load(open(rep, encoding="utf-8")) if os.path.exists(rep) else {}
    ids = [x["id"] for x in golden["buildings"]]
    res.append(("self test ran with no script errors", st.get("errors") == [] and st.get("buildings") == len(ids)))
    res.append(("every building is drawn", bool(st) and all(st["drawn"].get(i, 0) > 0 for i in ids)))
    res.append(("a real pointer click on every building selects it", bool(st) and all(st["pointer"].get(i) for i in ids)))
    res.append(("every building card carries its footprint and height lineage", bool(st) and all(st["card"].get(i) for i in ids)))
    res.append(("every estimated building is striped, no sourced one is", bool(st) and st.get("stripes") == {i: bool(b(golden, i)["height"].get("estimated")) for i in ids}))
    res.append(("every footprint is on the overlay", st.get("overlay") == len(ids) and st.get("ortho_loaded") is True))
    res.append(("the pending ledger rows show", st.get("pending") == 1))
    res.append(("the ground is drawn", st.get("ground", 0) > 0))
    res.append(("one list button per building", st.get("list_buttons") == len(ids)))
    res.append(("the lineage table shows every building", st.get("lineage_rows") == len(ids)))
    pngs = glob.glob(os.path.join(shots, "*.png"))
    res.append(("screenshots for the visual reviewer: model, overlay, selected card, phone width, ledger", len(pngs) >= 5))
    broken = os.path.join(T, "broken.html")
    open(broken, "w", encoding="utf-8").write(h.replace("function pick(", "function pick((", 1))
    res.append(("a page whose script fails is caught", run(CHECK, broken, "--spec", SPEC).returncode == 1))
    ext = os.path.join(T, "ext.html")
    open(ext, "w", encoding="utf-8").write(h.replace("</head>", '<script src="https://example.org/lib.js"></script></head>'))
    res.append(("a page that loads anything from the network fails", run(CHECK, ext, "--spec", SPEC).returncode == 1))
    stale = run(CHECK, html_files[0], "--spec", variant("stale", lambda d: b(d, "B3").update(name="Corner coffee shop")))
    res.append(("a stale page (a changed building) fails against the current spec", stale.returncode == 1 and "B3" in stale.stdout))
else:
    print("SKIP  headless browser checks: no Chrome or Edge found")

# 4. The USGS fetch guard (no network in this harness)
r = run(FETCH, "ground", "--bbox", "-77.2321,39.8302,-77.2301,39.8316", "--nx", "30", "--ny", "30", "--out", os.path.join(T, "g.json"), "--dry-run")
res.append(("fetch refuses more than 400 points", r.returncode == 1 and "400" in r.stdout))
r = run(FETCH, "ground", "--bbox", "-77.2321,39.8302,-77.2301,39.8316", "--nx", "3", "--ny", "3", "--out", os.path.join(T, "g.json"), "--dry-run")
res.append(("fetch --dry-run lists the USGS addresses and fetches nothing", r.returncode == 0 and "epqs.nationalmap.gov" in r.stdout and not os.path.exists(os.path.join(T, "g.json"))))
r = run(FETCH, "image", "--bbox", "-77.2321,39.8302,-77.2301,39.8316", "--out", os.path.join(T, "o.png"), "--dry-run")
res.append(("image --dry-run names the USGS NAIP service and a pixel size under the cap", r.returncode == 0 and "imagery.nationalmap.gov" in r.stdout and "USGSNAIPImagery" in r.stdout))
r = run(FETCH, "image", "--bbox", "-77.2318,39.8303,-77.2304,39.8315", "--out", os.path.join(T, "o.png"), "--dry-run")
res.append(("image pixels are square in degrees, so the service returns the box asked for (619 by 531)", "619 by 531 px" in r.stdout))
r = run(FETCH, "image", "--bbox", "-77.30,39.80,-77.10,39.90", "--out", os.path.join(T, "o.png"), "--dry-run")
res.append(("image refuses an area too large for a site", r.returncode == 1))
ft = open(FETCH, encoding="utf-8").read() if os.path.exists(FETCH) else ""
res.append(("fetch caps every download at 20 MB", "20 * 1024 * 1024" in ft or "20_000_000" in ft))
res.append(("fetch talks only to USGS hosts", "nationalmap.gov" in ft and not re.search(r"openstreetmap|google|bing|mapbox", ft)))

# 5. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: site-model\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/site-model.md", "reads the override"),
                    ("Reference/Exemplars/site-model/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"),
                    ("AI policy", "AI policy line"), ("save_product.py", "save gate"), ("00 Inbox", "builds in the inbox"),
                    ("--stage sources", "sources inventory gate before any building"), ("visual-reviewer", "runs the visual reviewer"),
                    ("ledger", "keeps the corrections ledger"), ("estimated", "marks estimates"), ("20 MB", "download cap"),
                    ("<this skill's folder>/scripts/", "script paths"), ("Label assisted work", "labeling rule"), ("_archive", "archives an older version"),
                    ("public domain", "public domain rule")):
    res.append((label, need in txt))
res.append(("cites the research it stands on", all(n in txt for n in ("FGDC", "USGS", "Biljecki", "WCAG"))))
res.append(("standard file ships", os.path.exists(os.path.join(SK, "references", "standard.md"))))
res.append(("spec reference ships", os.path.exists(os.path.join(SK, "references", "spec.md"))))
res.append(("no em or en dashes in SKILL.md", "—" not in txt and "–" not in txt))
res.append(("SKILL.md under 500 lines", 0 < txt.count("\n") < 500))
eng = open(os.path.join(SC, "site_engine.html"), encoding="utf-8").read() if os.path.exists(os.path.join(SC, "site_engine.html")) else ""
res.append(("the engine template carries no product (no building data)", "__SITE__" in eng and '"buildings"' not in eng))
res.append(("the skill folder holds no finished product", not [f for f in glob.glob(os.path.join(SK, "**", "*"), recursive=True)
                                                            if f.endswith((".png", ".jpg")) or (f.endswith(".html") and os.path.basename(f) != "site_engine.html")]))
cases = json.load(open(os.path.join(H, "site-model", "cases.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "site-model", "cases.json")) else []
res.append(("cases.json: house format", bool(cases) and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:site-model"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
