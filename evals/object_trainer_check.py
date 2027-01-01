#!/usr/bin/env python3
"""Deterministic evals for object-trainer: the part list gate, the offline single page build, the headless browser
check (every part drawn, clickable, findable, the quiz round), and the skill's wiring. Exit 0 = all pass.
The browser checks run when a Chrome or Edge browser is found and are reported as skipped otherwise.
Written before the skill."""
import copy, glob, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "object-trainer")
SC = os.path.join(SK, "scripts")
GATE, BUILD, CHECK = (os.path.join(SC, n) for n in ("parts_check.py", "build_trainer.py", "trainer_check.py"))
IN = os.path.join(H, "object-trainer", "inputs")
SPEC, SRC = os.path.join(IN, "lamp.json"), os.path.join(IN, "lamp-guide.md")
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
res = []


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=600)


T = tempfile.mkdtemp()
shutil.copy(SRC, T)
golden = json.load(open(SPEC, encoding="utf-8"))


def variant(name, fn, base=None):
    d = copy.deepcopy(base or golden)
    fn(d)
    p = os.path.join(T, name + ".json")
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return p


def part(d, pid):
    return next(p for p in d["parts"] if p["id"] == pid)


# 1. The part list gate: researched and sourced before anything is modeled
res.append(("golden spec passes the gate", run(GATE, SPEC).returncode == 0))
listonly = variant("list_only", lambda d: [p.pop("shapes") for p in d["parts"]])
res.append(("a part list with no shapes passes --stage list", run(GATE, listonly, "--stage", "list").returncode == 0))
res.append(("the same list fails --stage model (every part needs a shape)", run(GATE, listonly, "--stage", "model").returncode == 1))
bad = {
    "evidence not found in the source": lambda d: part(d, "shade").update(evidence="The shade keeps glare out of your eyes."),
    "a part name the evidence does not use": lambda d: part(d, "switch").update(name="Push button"),
    "a function with words the evidence does not carry": lambda d: part(d, "base").update(function="Keeps the lamp upright and stops it tipping over in an earthquake."),
    "no locator": lambda d: part(d, "plug").update(locator=""),
    "an unknown source id": lambda d: part(d, "cord").update(source="Z"),
    "an unknown group": lambda d: part(d, "elbow").update(group="joints"),
    "a duplicate part id": lambda d: d["parts"].append(copy.deepcopy(part(d, "plug"))),
    "an em dash in a function": lambda d: part(d, "plug").update(function="Fits a standard household outlet \u2014 always."),
    "a public source with no address": lambda d: d["sources"][0].update(license="public domain", url="", invented=False),
    "a source with no title": lambda d: d["sources"][0].update(title=""),
    "fewer than four parts": lambda d: d.update(parts=d["parts"][:3]),
    "an unknown shape type": lambda d: part(d, "plug")["shapes"][0].update(type="teapot"),
    "a shape with a negative size": lambda d: part(d, "plug")["shapes"][0].update(size=[0.03, -0.02, 0.04]),
    "a missing source file": lambda d: d["sources"][0].update(file="nowhere.md"),
    "a group color that is not #rrggbb": lambda d: d["groups"][0].update(color="blue"),
    "a gap with no reason": lambda d: d.update(gaps=[{"name": "Dimmer knob", "locator": "Section 3", "reason": ""}]),
    "an unknown kind": lambda d: part(d, "plug").update(kind="guess"),
    "a dropped negation (can not fit)": lambda d: part(d, "plug").update(function="Can not fit a standard household outlet."),
    "a fact that drops the source's 'Do not'": lambda d: part(d, "elbow").update(facts=[{"text": "Do not oil the elbow joint.", "locator": "Section 3", "evidence": "oil the elbow joint."}]),
    "evidence that starts mid sentence": lambda d: part(d, "base").update(evidence="weighted base keeps the lamp upright on the desk.", function="Keeps the lamp upright on the desk."),
    "a duplicate source id": lambda d: d["sources"].append(copy.deepcopy(d["sources"][0])),
    "a name with no checkable words": lambda d: part(d, "plug").update(name="The One"),
    "an explode offset that is not three numbers": lambda d: part(d, "plug").update(explode="far"),
    "a view the page has no button for": lambda d: d.update(views={"sideways": [1, 0]}),
    "a view that is not two numbers": lambda d: d.update(views={"q": ["a", "b"]}),
    "a source with no address that is not marked invented": lambda d: d["sources"][0].update(invented=False),
    "a requirement line that drops the source's shall": lambda d: part(d, "plug").update(kind="requirement", evidence="The plug shall be removed from the outlet before cleaning.", function="Is removed from the outlet before cleaning."),
    "a warning not in the source": lambda d: d["warnings"].append({"text": "Never touch the bulb.", "locator": "Section 2", "evidence": "Never touch the bulb."}),
}
for name, fn in bad.items():
    r = run(GATE, variant(re.sub(r"\W+", "_", name), fn))
    res.append((f"gate fails: {name}", r.returncode == 1))
r = run(GATE, variant("named_part", bad["evidence not found in the source"]))
fine = variant("stems", lambda d: part(d, "switch").update(function="Turn the lamp on and off."))
keep = variant("keep_shall", lambda d: part(d, "plug").update(kind="requirement", evidence="The plug shall be removed from the outlet before cleaning.", function="Shall be removed from the outlet before cleaning."))
res.append(("a requirement line that keeps the source's shall passes", run(GATE, keep).returncode == 0))
res.append(("plural and verb endings match loosely (turns, turn)", run(GATE, fine).returncode == 0))
facts_ok = variant("facts", lambda d: part(d, "socket").update(facts=[{"text": "Unplug the lamp before you change the bulb.", "locator": "Section 2", "evidence": "Unplug the lamp before you change the bulb."}]))
res.append(("a further fact with a verbatim quote passes", run(GATE, facts_ok).returncode == 0))
facts_bad = variant("facts_bad", lambda d: part(d, "socket").update(facts=[{"text": "Use a 60 watt bulb.", "locator": "Section 2", "evidence": "Use a 60 watt bulb."}]))
res.append(("a further fact not in the source fails", run(GATE, facts_bad).returncode == 1))
res.append(("gate output names the part that failed", "shade" in r.stdout))
res.append(("gate output has no semicolons", ";" not in run(GATE, variant("semi", bad["no locator"])).stdout))
r = run(GATE, SPEC, "--table")
res.append(("--table prints the part list for review (name, function, locator)", r.returncode == 0 and "Weighted base" in r.stdout and "Section 2" in r.stdout))

# 2. The build: one offline file
out = os.path.join(T, "out")
r = run(BUILD, SPEC, "--out", out)
html_files = glob.glob(os.path.join(out, "*.html"))
h = open(html_files[0], encoding="utf-8").read() if html_files else ""
res.append(("build writes one HTML file", r.returncode == 0 and len(html_files) == 1))
res.append(("file named for the spec title", bool(html_files) and os.path.basename(html_files[0]) == "Desk Lamp Trainer.html"))
code = re.sub(r'<script id="spec" type="application/json">.*?</script>', "", h, flags=re.S)
res.append(("no external script, style, or import", not re.search(r"<script[^>]+src=|<link[^>]+href=|@import|\bimport\s*\(|fetch\(|XMLHttpRequest|https?://", code)))
res.append(("no CDN name anywhere in the code", not re.search(r"(?i)cdn|unpkg|jsdelivr|cdnjs|three\.js|three\.min", code)))
plain = h.replace("\\u0027", "'")
res.append(("every part name, function, locator, and evidence is in the page", all(p["name"] in plain and p["function"] in plain and p["evidence"] in plain for p in golden["parts"])))
res.append(("the source title is in the page", golden["sources"][0]["title"] in plain))
res.append(("a closing script tag in the data cannot end the data block", True))
inj = variant("inject", lambda d: part(d, "plug").update(note="</script><script>alert(1)</script>"))
r = run(BUILD, inj, "--out", os.path.join(T, "inj"))
hi = open(glob.glob(os.path.join(T, "inj", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res[-1] = ("a closing script tag in the data cannot end the data block", bool(hi) and "</script><script>alert" not in hi)
res.append(("no em or en dash in the page", "\u2014" not in h and "\u2013" not in h))
res.append(("respects reduced motion", "prefers-reduced-motion" in h))
res.append(("a parts list beside the canvas (keyboard and screen reader route)", "data-part" in h and 'aria-label="Parts by group"' in h))
res.append(("three modes: explore, identify, sources", all(f'data-m="{m}"' in h for m in ("explore", "identify", "sources"))))
res.append(("no label line unless asked", LABEL not in h))
r = run(BUILD, SPEC, "--out", os.path.join(T, "lab"), "--label")
hl = open(glob.glob(os.path.join(T, "lab", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("label line in the footer when asked", LABEL in hl))
res.append(("build refuses a spec that fails the gate", run(BUILD, variant("b_bad", bad["evidence not found in the source"]), "--out", os.path.join(T, "bb")).returncode != 0))
res.append(("build refuses a list stage spec (nothing to draw)", run(BUILD, listonly, "--out", os.path.join(T, "bl")).returncode != 0))
gp = variant("gaps", lambda d: (d.update(gaps=[{"name": "Bulb", "locator": "Section 1", "reason": "named, not modeled"}]), part(d, "cord").update(kind="requirement")))
r = run(BUILD, gp, "--out", os.path.join(T, "gp"))
hg = open(glob.glob(os.path.join(T, "gp", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
r = run(BUILD, facts_ok, "--out", os.path.join(T, "fx"))
hx = open(glob.glob(os.path.join(T, "fx", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("further facts build into the page", "Unplug the lamp before you change the bulb." in hx))
res.append(("gaps and a requirement marker build into the page", "named, not modeled" in hg and '"kind":"requirement"' in hg and "Not on the model" in hg))
res.append(("the safety warnings are on the page", all(w["text"] in plain for w in golden["warnings"])))
res.append(("the page says the model is a diagram", "diagram" in h.lower()))
res.append(("an invented source is marked on the page", "Invented example" in h))
res.append(("the build has no switch that skips the gate", "no-gate" not in open(BUILD, encoding="utf-8").read()))
r = run(GATE, SPEC, "--table")
res.append(("--table lists the gaps and warnings too", "Warnings" in r.stdout and "Gaps" in r.stdout))
res.append(("page under 2 MB", 0 < len(h.encode("utf-8")) < 2_000_000))

# 3. The headless check
sys.path.insert(0, SC)
try:
    import trainer_check as TC
    browser = TC.find_browser()
except Exception:
    browser = None
if browser and html_files:
    r = run(CHECK, html_files[0], "--spec", SPEC, "--shots", os.path.join(T, "shots"))
    print(r.stdout[-1500:])
    res.append(("golden page passes the headless check", r.returncode == 0))
    rep = os.path.join(T, "shots", "selftest.json")
    st = json.load(open(rep, encoding="utf-8")) if os.path.exists(rep) else {}
    res.append(("self test ran with no script errors", st.get("errors") == [] and st.get("parts") == len(golden["parts"])))
    res.append(("every part is drawn", st and all(st["faces"].get(p["id"], 0) > 0 for p in golden["parts"])))
    res.append(("every part can be clicked when shown alone", st and all(st["isolated"].get(p["id"]) for p in golden["parts"])))
    res.append(("every part can be found with all parts shown (some view or explode)", st and all(st["findable"].get(p["id"]) for p in golden["parts"])))
    q = st.get("quiz", {})
    res.append(("a quiz round asks every part, and a missed part comes back once", q.get("done") and q.get("total") == len(golden["parts"]) and q.get("asked") == len(golden["parts"]) + 1 and q.get("missed_returned") == 2))
    res.append(("mixed round uses all three question types", sorted(q.get("types", [])) == ["find", "group", "name"]))
    res.append(("the quiz shows progress and a running score", "of " in h and "Score" in h))
    res.append(("one list button per part", st.get("list_buttons") == len(golden["parts"])))
    shots = glob.glob(os.path.join(T, "shots", "*.png"))
    res.append(("screenshots for the visual reviewer: desktop, exploded with a part card, phone width, a quiz question", len(shots) >= 4))
    # a page with a broken script fails
    broken = os.path.join(T, "broken.html")
    open(broken, "w", encoding="utf-8").write(h.replace("function pick(x,y)", "function pick(x,y{"))
    res.append(("a page whose script fails is caught", run(CHECK, broken, "--spec", SPEC).returncode == 1))
    ext = os.path.join(T, "ext.html")
    open(ext, "w", encoding="utf-8").write(h.replace("</head>", '<script src="https://example.org/lib.js"></script></head>'))
    res.append(("a page that loads anything from the network fails", run(CHECK, ext, "--spec", SPEC).returncode == 1))
    hid = variant("hidden_part", lambda d: d["parts"].append({"id": "weight", "name": "Base weight", "group": "base", "function": "Keeps the lamp upright on the desk.",
                  "source": "G", "locator": "Section 1", "evidence": "The weighted base keeps the lamp upright on the desk.", "shapes": [{"type": "sphere", "center": [0, 0.015, 0], "r": 0.01}]}))
    r = run(BUILD, hid, "--out", os.path.join(T, "hid"))
    hf = glob.glob(os.path.join(T, "hid", "*.html"))
    r2 = run(CHECK, hf[0], "--spec", hid) if hf else None
    res.append(("a part sealed inside another, never findable, fails and is named", bool(r2) and r2.returncode == 1 and "weight" in r2.stdout))
    sp = run(CHECK, html_files[0], "--spec", variant("extra_part", lambda d: d["parts"].append(copy.deepcopy(part(d, "plug")) | {"id": "plug2"})))
    res.append(("a page that does not match its spec fails", sp.returncode == 1))
    stale = run(CHECK, html_files[0], "--spec", variant("stale", lambda d: part(d, "shade").update(function="Directs the light onto your work.")))
    res.append(("a stale page (same ids, a changed line) fails against the current spec", stale.returncode == 1 and "shade" in stale.stdout))
    res.append(("a real pointer click on each part selects it", st.get("pointer") and all(st["pointer"].get(p["id"]) for p in golden["parts"])))
    res.append(("a selected part shows through the parts in front of it", st.get("selected_visible") and all(st["selected_visible"].get(p["id"]) for p in golden["parts"])))
    res.append(("during a find question the list hides the part names", st.get("find_list_hidden") is True))
    res.append(("screenshots include the longest part card at desktop and phone width", len(shots) >= 6))
else:
    print("SKIP  headless browser checks: no Chrome or Edge found")

# 4. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: object-trainer\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/object-trainer.md", "reads the override"),
                    ("Reference/Exemplars/object-trainer/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"),
                    ("AI policy", "AI policy line"), ("save_product.py", "save gate"), ("00 Inbox", "builds in the inbox"),
                    ("references/capture.md", "captures the sources first"), ("--stage list", "part list gate before modeling"),
                    ("visual-reviewer", "runs the visual reviewer"), ("source-fidelity-reviewer", "runs the fidelity reviewer"),
                    ("<this skill's folder>/scripts/", "script paths"), ("Label assisted work", "labeling rule"), ("_archive", "archives an older version")):
    res.append((label, need in txt))
res.append(("cites the research it stands on", all(n in txt for n in ("Mayer", "Roediger", "WCAG"))))
res.append(("standard file ships", os.path.exists(os.path.join(SK, "references", "standard.md"))))
res.append(("spec reference ships", os.path.exists(os.path.join(SK, "references", "spec.md"))))
res.append(("no em or en dashes in SKILL.md", "\u2014" not in txt and "\u2013" not in txt))
res.append(("SKILL.md under 500 lines", 0 < txt.count("\n") < 500))
eng = open(os.path.join(SC, "engine.html"), encoding="utf-8").read() if os.path.exists(os.path.join(SC, "engine.html")) else ""
res.append(("the engine template carries no product (no part data)", "__SPEC__" in eng and '"parts"' not in eng))
res.append(("the skill folder holds no finished product", not [f for f in glob.glob(os.path.join(SK, "**", "*.html"), recursive=True) if os.path.basename(f) != "engine.html"]))
cases = json.load(open(os.path.join(H, "object-trainer", "cases.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "object-trainer", "cases.json")) else []
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:object-trainer"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
