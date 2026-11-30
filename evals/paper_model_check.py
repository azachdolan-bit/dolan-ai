#!/usr/bin/env python3
"""Deterministic evals for paper-model: the spec gate, the scale fit, the fold closure in three dimensions, the
HTML layout, the PDF read back, the page image, and the skill's wiring. Exit 0 = all pass. The PDF and image
checks run when a Chrome or Edge browser is found and are reported as skipped otherwise. Written before the skill."""
import copy, glob, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "paper-model")
SC = os.path.join(SK, "scripts")
CHECK, BUILD = os.path.join(SC, "model_check.py"), os.path.join(SC, "build_model.py")
IN = os.path.join(H, "paper-model", "inputs")
BARN, LIB = os.path.join(IN, "barn.json"), os.path.join(IN, "library.json")
LETTER_IN = (8.5, 11.0)
res = []


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=240)


T = tempfile.mkdtemp()
barn = json.load(open(BARN, encoding="utf-8"))
lib = json.load(open(LIB, encoding="utf-8"))


def variant(name, fn, base=None):
    d = copy.deepcopy(base or barn)
    fn(d)
    p = os.path.join(T, name + ".json")
    json.dump(d, open(p, "w", encoding="utf-8"))
    return p


# 1. The gate
res.append(("golden gable barn passes the gate", run(CHECK, BARN).returncode == 0))
res.append(("golden flat roof library passes the gate", run(CHECK, LIB).returncode == 0))
bad = {
    "a stated scale too large for one letter sheet": lambda d: d.update(scale="1:24"),
    "a gable ridge at or below the wall height": lambda d: d.update(ridge_height=12),
    "a gable roof with no ridge height": lambda d: d.pop("ridge_height"),
    "an unknown roof type": lambda d: d.update(roof="dome"),
    "unknown units": lambda d: d.update(units="cubits"),
    "a zero or negative dimension": lambda d: d.update(width=0),
    "a feature outside its face": lambda d: d["features"][1].update(from_left=35),
    "a feature on an unknown face": lambda d: d["features"][1].update(face="attic"),
    "a model too small to fold (walls under 10 mm printed)": lambda d: d.update(scale="1:1000"),
    "a roof label over 12 characters": lambda d: d.update(roof_label="THE BIG RED BARN"),
    "an em dash in the name": lambda d: d.update(name="Red Barn — north"),
    "a scale that is not 1:N or fit": lambda d: d.update(scale="quarter inch"),
}
for name, fn in bad.items():
    r = run(CHECK, variant(re.sub(r"\W+", "_", name), fn))
    res.append((f"gate fails: {name}", r.returncode == 1))
# red team round: inputs that must fail with a message, never a traceback
odd = {
    "scale 1:0": lambda d: d.update(scale="1:0"),
    "features null is allowed": None,
    "features as a list of words": lambda d: d.update(features=["door"]),
    "units as a list": lambda d: d.update(units=["ft"]),
    "a name that is not text": lambda d: d.update(name=42),
    "seam_letters as the word false": lambda d: d.update(seam_letters="false"),
    "a door touching the eaves": lambda d: d["features"][1].update(sill=9, height=3),
    "a window touching a corner": lambda d: d["features"][1].update(from_left=0),
    "a roof label too long for its roof": lambda d: d.update(length=12, roof_label="SCHOOLHOUSE"),
}
for name, fn in odd.items():
    if fn is None:
        r = run(CHECK, variant("fnull", lambda d: d.update(features=None)))
        res.append(("features null builds with no doors or windows", r.returncode == 0))
        continue
    r = run(CHECK, variant(re.sub(r"\W+", "_", name), fn))
    res.append((f"gate fails with a message, no traceback: {name}", r.returncode == 1 and "Traceback" not in r.stderr))
p_nan = os.path.join(T, "nan.json")
open(p_nan, "w", encoding="utf-8").write(open(BARN, encoding="utf-8").read().replace('"length": 36', '"length": NaN'))
r = run(CHECK, p_nan)
res.append(("gate fails with a message, no traceback: a NaN length", r.returncode == 1 and "Traceback" not in r.stderr))
r = run(CHECK, variant("thin", lambda d: d.update(length=400, width=30, wall_height=8, roof="flat", scale="fit", features=[])))
res.append(("too small at the largest scale that fits: says no scale fits and folds, offers larger paper", r.returncode == 1 and "larger paper" in r.stdout and "no scale both fits and folds" in r.stdout.lower()))
labnull = variant("labnull", lambda d: d.update(roof_label=None))
rl = run(BUILD, labnull, "--out", os.path.join(T, "labnull"), "--no-pdf")
hn = "".join(open(x, encoding="utf-8").read() for x in glob.glob(os.path.join(T, "labnull", "*.html")))
res.append(("a null roof label prints nothing on the roof, never None", rl.returncode == 0 and ">None<" not in hn))
shed = variant("shedfit", lambda d: d.update(length=12, width=10, wall_height=8, ridge_height=11, features=[]))
g1 = re.search(r"1:(\d+)", run(CHECK, shed, "--label").stdout)
g2 = re.search(r"at 1:(\d+)", run(BUILD, shed, "--out", os.path.join(T, "shedlab"), "--no-pdf", "--label").stdout)
res.append(("the gate with --label reports the scale the labeled build uses", bool(g1 and g2 and g1.group(1) == g2.group(1))))
r = run(CHECK, variant("too_big", bad["a stated scale too large for one letter sheet"]))
low = r.stdout.lower()
res.append(("a scale that does not fit names the largest standard scale that does", re.search(r"largest[^\n]*1:\d+", low) is not None))
res.append(("a scale that does not fit is never shrunk or split", "split" not in low.replace("never split", "") and "shrink" not in low.replace("never shrink", "")))
r = run(CHECK, LIB)
res.append(("a stated scale that fits is kept (library at 1:250)", "1:250" in r.stdout))

# 2. The fit and the fold, through the library
sys.path.insert(0, SC)
try:
    import model_lib as M
    have_lib = True
except Exception as e:
    have_lib = False
    res.append((f"model_lib imports ({e})", False))
if have_lib:
    sb = M.load_spec(BARN)
    d = M.resolve_scale(sb)
    nxt = [s for s in M.SCALES if s < d]
    res.append(("fit picks a standard scale", d in M.SCALES))
    res.append(("fit picks the largest standard scale that fits", M.fits(sb, d) and (not nxt or not M.fits(sb, max(nxt)))))
    net = M.build_net(sb, d)
    names = set(net["panels"])
    res.append(("gable net is one piece: end, front, end, two roof slopes, back", names == {"left", "front", "right", "roof 1", "roof 2", "back"}))
    res.append(("flat net is one piece: end, front, end, roof, back", set(M.build_net(M.load_spec(LIB), 250)["panels"]) == {"left", "front", "right", "roof", "back"}))
    res.append(("no glue tabs or flaps in the net", not any(re.search(r"tab|flap", n) for n in names)))
    res.append(("the folded barn closes: every cut edge meets one other or sits on the ground", M.closure(net) == []))
    res.append(("the folded library closes", M.closure(M.build_net(M.load_spec(LIB), 250)) == []))
    res.append(("every printed face points outward when folded", M.outward(net) == []))
    broken = copy.deepcopy(net)
    poly = broken["panels"]["back"]["poly"]
    far = max(p[1] for p in poly)
    broken["panels"]["back"]["poly"] = [(x, y - 3.0 if abs(y - far) < 1e-6 else y) for x, y in poly]
    res.append(("a back wall 3 mm short fails the closure", M.closure(broken) != []))
    broken2 = copy.deepcopy(net)
    poly = broken2["panels"]["right"]["poly"]
    broken2["panels"]["right"]["poly"] = [(x + (2.0 if x > min(q[0] for q in poly) + 1e-6 else 0), y) for x, y in poly]
    res.append(("an end wall 2 mm too wide fails the closure", M.closure(broken2) != []))
    sl = dict(M.load_spec(LIB), scale="fit")
    dl = M.resolve_scale(sl)
    strip_best = next((x for x in M.SCALES if M.placement(sl, x, M.build_net(sl, x, "strip")) is not None), None)
    res.append(("flat roof: fit picks the cross layout when it prints larger than the strip", M.build_net(sl, dl)["layout"] == "cross" and strip_best and dl < strip_best))
    res.append(("fit steps in round denominators (multiples of 5 or a named scale)", all(x % 5 == 0 or x in M.NAMED for x in M.SCALES)))
    res.append(("the cross layout closes with the print outside", M.closure(M.build_net(sl, dl)) == [] and M.outward(M.build_net(sl, dl)) == []))
    res.append(("a gable roof keeps the strip layout", M.build_net(sb, d)["layout"] == "strip"))
    def feats_on_faces(spec, n):
        for f in spec.get("features", []):
            poly = n["panels"][f["face"]]["poly"]
            if not all(M.inside(poly, M.face_to_net(n, f["face"], spec, p, n["dims"]["k"])) for p in M.feature_rect(f)):
                return False
        return True
    lt = dict(sl, features=[{"face": fc, "kind": "window", "from_left": 1, "width": 2, "height": 1, "sill": 1} for fc in ("front", "back", "left", "right")])
    res.append(("every door and window lands on its own wall in both layouts", feats_on_faces(sb, net) and feats_on_faces(lt, M.build_net(lt, 150, "cross")) and feats_on_faces(lt, M.build_net(lt, 250, "strip"))))
    bw, bh = net["bbox"][2] - net["bbox"][0], net["bbox"][3] - net["bbox"][1]
    want_w = (2 * sb["width"] + sb["length"]) * 304.8 / d
    res.append(("net width is two ends plus the long wall at scale", abs(bw - want_w) < 0.05))

# 3. The layout
out = os.path.join(T, "out")
r = run(BUILD, BARN, "--out", out, "--no-pdf")
html = glob.glob(os.path.join(out, "*.html"))
h = open(html[0], encoding="utf-8").read() if html else ""
res.append(("build writes the HTML", r.returncode == 0 and bool(h)))
res.append(("letter page", re.search(r"size:\s*(8\.5in 11in|11in 8\.5in|letter)", h) is not None))
res.append(("drawing sized in millimeters, not fit to the window", re.search(r'<svg[^>]*width="[\d.]+mm"', h) is not None))
plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))
res.append(("the sheet carries the name, scale, and dimensions", "Red Barn" in plain and "1:" in plain and "36" in plain and "24" in plain))
res.append(("the scale is also given in plain words (1 in = N ft)", "1:100 (1 in = 8.33333 ft)" in plain or re.search(r"1:100 \(1 in = [\d.]+ ft\)", plain) is not None))
res.append(("the roof carries only its label", h.count(">BARN<") == 2))
res.append(("line key: cut solid, fold dash dot", re.search(r"(?i)cut solid", plain) and re.search(r"(?i)fold dash dot", plain)))
seam = re.findall(r'data-role="seam"[^>]*>([A-Z])<', h)
res.append(("each taped seam carries one letter on both of its edges (barn: 6 seams)", len(seam) == 12 and all(seam.count(x) == 2 for x in set(seam))))
res.append(("a scale check bar is drawn", re.search(r'(?i)data-role="scale-bar"', h) is not None))
res.append(("fold lines are dashed, cut lines are solid", re.search(r'data-role="fold"[^>]*stroke-dasharray', h) is not None and re.search(r'data-role="cut"(?![^>]*dasharray)', h) is not None))
res.append(("no instructions or 3D render on the sheet", not re.search(r"(?i)step 1|instructions|3d view", plain)))
r = run(BUILD, BARN, "--out", os.path.join(T, "lab"), "--no-pdf", "--label")
hl = open(glob.glob(os.path.join(T, "lab", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 and glob.glob(os.path.join(T, "lab", "*.html")) else ""
res.append(("label line at the foot when asked", "Drafted with AI assistance (Dolan AI). The author owns the words." in hl))
res.append(("build refuses a spec that fails the gate", run(BUILD, variant("b_bad", bad["a stated scale too large for one letter sheet"]), "--out", os.path.join(T, "bb"), "--no-pdf").returncode != 0))

# 4. The PDF, read back, and the page image
try:
    browser = M.find_browser() if have_lib else None
except Exception:
    browser = None
if browser:
    for tag, spec_p in (("barn", BARN), ("library", LIB)):
        o = os.path.join(T, "pdf_" + tag)
        r = run(BUILD, spec_p, "--out", o, "--png")
        pdfs = glob.glob(os.path.join(o, "*.pdf"))
        res.append((f"{tag}: PDF built and read back", r.returncode == 0 and len(pdfs) == 1 and "read back" in r.stdout.lower()))
        if not pdfs:
            continue
        try:
            rb = M.read_pdf(pdfs[0])
            w, h_ = rb["page_in"]
            res.append((f"{tag}: one letter page", rb["pages"] == 1 and sorted((round(w, 2), round(h_, 2))) == sorted(LETTER_IN)))
            spec = M.load_spec(spec_p)
            d = M.resolve_scale(spec)
            net = M.build_net(spec, d)
            probs = M.compare_readback(rb, spec, d, net)
            res.append((f"{tag}: every stroke inside the printable area, net at the stated scale, cut and fold lines as built", probs == []))
            res.append((f"{tag}: the scale bar reads back at 2 inches", abs(rb["scale_bar_mm"] - 50.8) < 0.3))
            res.append((f"{tag}: name and roof label found in the PDF text", spec["name"] in rb["text"] and spec.get("roof_label", "") in rb["text"]))
        except Exception as e:
            res.append((f"{tag}: PDF readable ({e})", False))
        res.append((f"{tag}: one page image for the visual reviewer", len(glob.glob(os.path.join(o, "_pages", "*.png"))) == 1))
    # a tampered PDF must fail the read back: the build printed at 90 percent
    if have_lib and glob.glob(os.path.join(T, "pdf_barn", "*.pdf")):
        rb = M.read_pdf(glob.glob(os.path.join(T, "pdf_barn", "*.pdf"))[0])
        shrunk = copy.deepcopy(rb)
        shrunk["segments"] = [(k, (a[0] * 0.9, a[1] * 0.9), (b[0] * 0.9, b[1] * 0.9)) for k, a, b in rb["segments"]]
        spec = M.load_spec(BARN)
        res.append(("a sheet printed at 90 percent fails the read back", M.compare_readback(shrunk, spec, M.resolve_scale(spec), M.build_net(spec, M.resolve_scale(spec))) != []))
else:
    print("SKIP  PDF and page image checks: no Chrome or Edge found")

# 5. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: paper-model\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/paper-model.md", "reads the override"),
                    ("Reference/Exemplars/paper-model/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"),
                    ("AI policy", "AI policy line"), ("save_product.py", "save gate"), ("00 Inbox", "builds in the inbox"),
                    ("visual-reviewer", "runs the visual reviewer"), ("print/", "saves to print"), ("not blocking", "says which visual findings block"),
                    ("<this skill's folder>/scripts/", "script paths"), ("actual size", "tells the user to print at actual size"),
                    ("Label assisted work", "labeling rule")):
    res.append((label, need in txt))
res.append(("cites the research it stands on", all(n in txt for n in ("Yoshizawa", "ISO 5455"))))
res.append(("standard file ships", os.path.exists(os.path.join(SK, "references", "standard.md"))))
res.append(("spec reference ships", os.path.exists(os.path.join(SK, "references", "spec.md"))))
res.append(("no em or en dashes", "—" not in txt and "–" not in txt))
res.append(("python3 in every script call", "python " not in txt))
cases = json.load(open(os.path.join(H, "paper-model", "cases.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "paper-model", "cases.json")) else []
res.append(("cases.json: house format", bool(cases) and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:paper-model"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))
out_txt = ""
for s in glob.glob(os.path.join(SC, "*.py")):
    out_txt += "".join(re.findall(r'print\(f?"([^"]*)"', open(s, encoding="utf-8").read()))
res.append(("no semicolons in user facing script output", ";" not in out_txt))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
