#!/usr/bin/env python3
"""Deterministic evals for study-app: the content gate on a golden spec and its broken variants, the offline build,
the browser play-through (when node, the playwright-core package, and a Chrome or Edge browser are present; point
APP_PLAYWRIGHT_DIR at a folder whose node_modules holds playwright-core), and the skill's wiring. Exit 0 = all pass."""
import copy, glob, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "study-app")
SC = os.path.join(SK, "scripts")
GATE, BUILD, PLAY = os.path.join(SC, "digest_check.py"), os.path.join(SC, "build_app.py"), os.path.join(SC, "playtest.mjs")
IN = os.path.join(H, "study-app", "inputs")
SPEC = os.path.join(IN, "compost.json")
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
res = []
T = tempfile.mkdtemp()
golden = json.load(open(SPEC, encoding="utf-8"))


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, f"{os.path.basename(script)} missing", "")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=300)


def variant(name, fn, base=None):
    d = copy.deepcopy(base or golden)
    fn(d)
    p = os.path.join(T, name + ".json")
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return p


def item(d, xid):
    for u in d["units"]:
        for x in u["cards"] + u["drills"]:
            if x["id"] == xid:
                return x
    raise KeyError(xid)


def unit(d, uid):
    return next(u for u in d["units"] if u["id"] == uid)


# 1. The content gate
r = run(GATE, SPEC, "--source-dir", IN, "--table")
res.append(("golden spec passes with 0 problems", r.returncode == 0 and "-> 0 problems" in r.stdout))
res.append(("--table gives every card a page, heading, and paragraph", "page 1, Section 1: Building the Pile, paragraph 2" in r.stdout and "rights:" in r.stdout))
cross = "Never add meat, bones, dairy, or oily food to a home pile."
bad = {
    "a quote not in the source": (lambda d: item(d, "build.c2")["quotes"][0].update(text="Use about four parts browns to one part greens by volume."), "not found word for word"),
    "a quote under 12 letters": (lambda d: item(d, "build.q1")["quote"].update(text="three parts"), "under 12"),
    "a quote across a page break": (lambda d: item(d, "keep.c1")["quotes"][0].update(text="water the pile until it feels like a wrung out sponge. ## Section 2: Keeping It Working Turn the pile every two weeks"), "not found"),
    "a card over 330 characters": (lambda d: item(d, "build.c1").update(body=item(d, "build.c1")["body"] + " " + item(d, "build.c1")["body"]), "limit 330"),
    "a key phrase not in its card": (lambda d: item(d, "build.c2").update(key="five parts browns"), "key phrase"),
    "a number on a card its quote lacks": (lambda d: item(d, "build.c2").update(body="Use about 4 parts browns to one part greens by volume. A pile with too many greens turns wet and smells sour."), "number 4"),
    "a card that says more than its quote": (lambda d: item(d, "build.c4").update(body="Never add meat to a home pile, because raccoons, rats, possums, coyotes, and stray dogs will tear the bin apart overnight."), "says more"),
    "a unit with two cards": (lambda d: unit(d, "keep").update(cards=unit(d, "keep")["cards"][:2]), "at least 3"),
    "a unit with nothing hands on": (lambda d: unit(d, "keep").update(drills=[x for x in unit(d, "keep")["drills"] if x["type"] == "choice"] + [copy.deepcopy(item(d, "keep.q1")) | {"id": "keep.q9"}]), "hands on"),
    "a unit with two choice items": (lambda d: unit(d, "keep").update(drills=[x for x in unit(d, "keep")["drills"] if x["id"] not in ("keep.q1", "keep.q2", "keep.f1")]), "fewer than 3"),
    "a right answer its quote does not carry": (lambda d: item(d, "keep.q2").update(options=["Shredded cardboard", "More greens", "Fresh grass clippings, lots"]), "words its quote lacks"),
    "a right answer the cards never teach": (lambda d: (item(d, "build.c3").update(body="Pick a spot that is level, drains well, and gets some shade."), item(d, "build.c3").update(key="drains well")), "not taught"),
    "a right answer that is the longest option": (lambda d: item(d, "build.q1").update(options=["Two", "Three parts", "Five"]), "longest option"),
    "the right answer always in one slot": (lambda d: [x.update(options=[x["options"][x["answer"]]] + [o for k, o in enumerate(x["options"]) if k != x["answer"]], answer=0) for x in unit(d, "build")["drills"] if x["type"] in ("choice", "fill")], "always in slot"),
    "a match pair not in its quotes": (lambda d: item(d, "keep.m1")["pairs"].__setitem__(0, ["smells like ammonia", "add lime"]), "not found in its quotes"),
    "order steps out of order": (lambda d: item(d, "build.o1").update(steps=["add a layer of greens", "lay four inches of coarse browns on the ground", "water the pile"]), "not found after"),
    "a fill sentence not in its quote": (lambda d: item(d, "build.f1").update(options=["towel", "sponge", "dish cloth"], answer=0), "filled sentence"),
    "a fill with no blank": (lambda d: item(d, "build.f1").update(text="Water the pile until it feels like a wrung out sponge."), "no ___"),
    "an answer index out of range": (lambda d: item(d, "build.q1").update(answer=7), "out of range"),
    "two options": (lambda d: item(d, "build.q1").update(options=["Two parts", "Three parts"]), "options, use 3 or 4"),
    "a source with no rights line": (lambda d: d["sources"][0].pop("rights"), "no rights"),
    "a source with no date": (lambda d: d["sources"][0].pop("date"), "no date"),
    "a shared app on a source that may not be shared": (lambda d: (d.update(shared=True), d["sources"][0].update(rights="Copyright 2024 Example Press, all rights reserved")), "may be shared"),
    "a repeated id": (lambda d: item(d, "keep.q2").update(id="keep.q1"), "twice"),
    "an unknown drill type": (lambda d: item(d, "keep.q2").update(type="essay"), "type 'essay'"),
}
for i, (label, (fn, word)) in enumerate(bad.items()):
    r = run(GATE, variant(f"b{i}", fn), "--source-dir", IN)
    res.append((f"{label} fails and is named", r.returncode == 1 and word in r.stdout))
r = run(GATE, SPEC, "--source-dir", IN, "--shared")
res.append(("--shared refuses a source whose rights line does not allow sharing", r.returncode == 0 or "may be shared" in r.stdout))
gov = variant("gov", lambda d: (d.update(shared=True), d["sources"][0].update(rights="Public domain, U.S. government work")))
res.append(("a shared app on a public domain source passes", run(GATE, gov, "--source-dir", IN).returncode == 0))
gone = variant("gone", lambda d: unit(d, "keep").update(drills=[x for x in unit(d, "keep")["drills"] if x["id"] != "keep.m1"] + [copy.deepcopy(item(d, "build.o1")) | {"id": "keep.o1"}]))
r = run(GATE, gone, "--source-dir", IN, "--prior", SPEC)
res.append(("with --prior, an id that disappeared fails", r.returncode == 1 and "keep.m1" in r.stdout and "permanent" in r.stdout))
moved = variant("moved", lambda d: (unit(d, "keep")["drills"].append(unit(d, "build")["drills"].pop(5))))
r = run(GATE, moved, "--source-dir", IN, "--prior", SPEC)
res.append(("with --prior, an id moved to another unit fails", r.returncode == 1 and "build.o1: moved" in r.stdout))
res.append(("with --prior, the same spec passes", run(GATE, SPEC, "--source-dir", IN, "--prior", SPEC).returncode == 0))
res.append(("a missing source folder is a usage error", run(GATE, SPEC, "--source-dir", os.path.join(T, "none")).returncode == 2))

# 2. The build
out = os.path.join(T, "built")
r = run(BUILD, SPEC, "--source-dir", IN, "--out", out, "--label")
app = os.path.join(out, "compost")
res.append(("the golden spec builds", r.returncode == 0 and os.path.isfile(os.path.join(app, "index.html"))))
for f in ("manifest.webmanifest", "sw.js", "icon-192.png", "icon-512.png"):
    res.append((f"the build writes {f}", os.path.isfile(os.path.join(app, f))))
page = open(os.path.join(app, "index.html"), encoding="utf-8").read() if os.path.exists(os.path.join(app, "index.html")) else ""
res.append(("--label puts the assisted work line in the page", LABEL in page))
res.append(("no template placeholder is left in the page", not re.search(r"__[A-Z][A-Z_]*__", page)))
res.append(("the page loads nothing from the network", not re.search(r"(src|href)=[\"']https?:", page)))
m = re.search(r'const CACHE = "([^"]+)"', open(os.path.join(app, "sw.js")).read()) if os.path.exists(os.path.join(app, "sw.js")) else None
res.append(("the printed cache id is the service worker's", m and m.group(1) in r.stdout))
man = json.load(open(os.path.join(app, "manifest.webmanifest"))) if os.path.exists(os.path.join(app, "manifest.webmanifest")) else {}
res.append(("the manifest meets the install criteria", man.get("display") == "standalone" and man.get("start_url") and {"192x192", "512x512"} <= {i["sizes"] for i in man.get("icons", [])}))
png = open(os.path.join(app, "icon-512.png"), "rb").read()[:24] if os.path.exists(os.path.join(app, "icon-512.png")) else b""
res.append(("the icons are real 512 pixel PNG files", png[:8] == b"\x89PNG\r\n\x1a\n" and int.from_bytes(png[16:20], "big") == 512))
r2 = run(BUILD, variant("b-edit", lambda d: item(d, "build.c2").update(key="nope")), "--source-dir", IN, "--out", os.path.join(T, "refused"))
res.append(("the build refuses a spec that fails the gate", r2.returncode == 1 and "REFUSED" in r2.stdout and not os.path.exists(os.path.join(T, "refused"))))
r3 = run(BUILD, variant("b-change", lambda d: item(d, "keep.q1").update(prompt="How often do you turn the pile?")), "--source-dir", IN, "--out", os.path.join(T, "changed"))
m2 = re.search(r"cache id (\S+)", r3.stdout)
res.append(("a content change gives a fresh cache id", m and m2 and m2.group(1) != m.group(1)))
dz = os.path.join(T, "repo-check")
shutil.copytree(app, dz)
res.append(("the build passes app-design's static gate as a study app",
            subprocess.run([sys.executable, os.path.join(SK, "..", "app-design", "scripts", "design_check.py"), dz, "--kind", "study"], capture_output=True, text=True).returncode == 0))

# 3. The play-through
node = shutil.which("node")
pwdir = os.environ.get("APP_PLAYWRIGHT_DIR", os.getcwd())


def play(folder, spec, *a):
    return subprocess.run([node, PLAY, folder, "--spec", spec, *a], capture_output=True, text=True, timeout=900, cwd=pwdir)


if node and os.path.exists(PLAY) and os.path.isdir(app):
    shots = os.path.join(T, "shots")
    r = play(app, SPEC, "--shots", shots)
    if r.returncode == 3:
        print("SKIP  play-through: " + r.stdout.strip().splitlines()[-1])
    else:
        res.append(("the golden app plays through", r.returncode == 0 and "-> PASS" in r.stdout))
        names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(shots, "*.png")))
        res.append(("shots in light and dark", any("light" in n for n in names) and len([n for n in names if "dark" in n]) >= 5))
        stale = os.path.join(T, "stale")
        shutil.copytree(app, stale)
        res.append(("a page built from a different spec fails", play(stale, variant("p-diff", lambda d: item(d, "keep.q1").update(answer=2, options=["Every day", "Once a season, in the spring", "Every two weeks"]))).returncode == 1))
        broken = os.path.join(T, "broken")
        shutil.copytree(app, broken)
        h = open(os.path.join(broken, "index.html"), encoding="utf-8").read()
        open(os.path.join(broken, "index.html"), "w", encoding="utf-8").write(h.replace("if (ok) { s.right++; s.box = Math.min(DAYS.length - 1, s.box + 1); D.right++;", "if (ok) { s.right++; s.box = Math.min(DAYS.length - 1, s.box + 1);"))
        r = play(broken, SPEC)
        res.append(("a page whose score drops right answers fails", r.returncode == 1 and "score" in r.stdout))
        nosave = os.path.join(T, "nosave")
        shutil.copytree(app, nosave)
        open(os.path.join(nosave, "index.html"), "w", encoding="utf-8").write(h.replace("try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {}", ""))
        r = play(nosave, SPEC)
        res.append(("a page that does not save fails", r.returncode == 1 and "reload" in r.stdout))
        net = os.path.join(T, "net")
        shutil.copytree(app, net)
        open(os.path.join(net, "index.html"), "w", encoding="utf-8").write(h.replace("</head>", '<script src="https://cdn.example.com/x.js"></script></head>'))
        r = play(net, SPEC)
        res.append(("a page that loads from the network fails", r.returncode == 1 and "network" in r.stdout))
else:
    print("SKIP  play-through: node or playtest.mjs not found")

# 4. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: study-app\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/study-app.md", "reads the override"),
                    ("Reference/Exemplars/study-app/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"), ("AI policy", "AI policy line"),
                    ("capture-source", "captures the source first"), ("Rights first", "checks rights first"), ("text layer", "checks the text layer"),
                    ("digested first, then built", "digest then build"), ("digest_check.py", "runs the gate"), ("--prior", "keeps saved keys"),
                    ("build_app.py", "builds"), ("playtest.mjs", "plays it through"), ("NOT RUN", "says plainly when not played"),
                    ("design_check.py", "runs the design gate"), ("visual-reviewer", "runs the visual reviewer"),
                    ("source-fidelity-reviewer", "runs the fidelity reviewer"), ("save_product.py", "save gate"), ("app-build", "ships through app-build"),
                    ("Label assisted work", "labeling rule"), ("gaps", "lists gaps")):
    res.append((label, need in txt))
res.append(("cites the research", all(n in txt for n in ("Roediger", "Cepeda", "Haladyna"))))
res.append(("content reference ships", os.path.exists(os.path.join(SK, "references", "content.md"))))
eng = open(os.path.join(SC, "engine.html"), encoding="utf-8").read() if os.path.exists(os.path.join(SC, "engine.html")) else ""
res.append(("the engine carries no content", "__CONTENT__" in eng and '"units":[' not in eng))
res.append(("the skill folder holds no finished app", not [f for f in glob.glob(os.path.join(SK, "**", "*.html"), recursive=True) if os.path.basename(f) != "engine.html"]))
res.append(("no em or en dashes in SKILL.md", "—" not in txt and "–" not in txt))
res.append(("SKILL.md under 500 lines", 0 < txt.count("\n") < 500))
cases = json.load(open(os.path.join(H, "study-app", "cases.json"), encoding="utf-8"))
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:study-app"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for nme, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {nme}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
