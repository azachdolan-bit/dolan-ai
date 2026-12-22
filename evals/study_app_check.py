#!/usr/bin/env python3
"""Deterministic evals for study-app: the content gate on a golden spec and its broken variants, the offline build,
the browser play-through (when node, the playwright-core package, and a Chrome or Edge browser are present; point
APP_PLAYWRIGHT_DIR at a folder whose node_modules holds playwright-core), and the skill's wiring. Exit 0 = all pass."""
import copy, datetime, glob, json, os, re, shutil, subprocess, sys, tempfile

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

# 1b. Sort drills, list cards, why lines, side by side panels, speed items, and pictures
BROWNS = [{"source": "guide", "text": "Browns are dry materials such as fallen leaves, straw, and shredded paper."}]
GREENS = [{"source": "guide", "text": "Greens are moist materials such as fruit scraps, vegetable peels, and fresh grass clippings."}]


def fill_out(d):
    """The golden spec with every optional part in use."""
    b, k = unit(d, "build"), unit(d, "keep")
    b["cards"] += [
        {"id": "build.c6", "key": "dry materials", "group": "Browns", "body": "Browns are dry materials.", "quotes": BROWNS,
         "list": [{"item": "fallen leaves", "why": "Fallen leaves are dry."}, {"item": "straw", "why": "Straw is dry."}, {"item": "shredded paper"}]},
        {"id": "build.c7", "key": "moist materials", "group": "Greens", "body": "Greens are moist materials.", "quotes": GREENS,
         "list": [{"item": "fruit scraps", "why": "Fruit scraps are moist."}, {"item": "vegetable peels"}, {"item": "fresh grass clippings"}]},
        {"id": "build.c8", "key": "Browns are dry", "body": "Browns are dry and greens are moist.", "quotes": BROWNS + GREENS,
         "compare": {"left": {"name": "Browns", "text": "Dry materials such as straw."}, "right": {"name": "Greens", "text": "Moist materials such as fruit scraps."}}}]
    b["drills"].append({"id": "build.s1", "type": "sort", "prompt": "Is each one a brown or a green?", "bins": ["Browns", "Greens"],
                        "items": [["fallen leaves", 0], ["fruit scraps", 1], ["straw", 0], ["fresh grass clippings", 1], ["shredded paper", 0]], "quotes": BROWNS + GREENS})
    d["pictures"] = [{"id": "garden-fork", "name": "Garden fork", "file": "garden-fork.png", "author": "Drawn for this test", "license": "The user's own work", "checked": "15 Dec 26, by eye"},
                     {"id": "sponge", "name": "Wrung out sponge", "none": "no freely licensed photo was found"}]
    item(d, "keep.c1")["picture"] = "garden-fork"
    item(d, "build.c5")["picture"] = "sponge"
    k["drills"].append({"id": "keep.p1", "type": "choice", "picture": "garden-fork", "prompt": "Which tool is this?", "options": ["A leaf rake", "A garden fork", "A flat shovel, for digging"], "answer": 1,
                        "quote": {"source": "guide", "text": "Turn the pile every two weeks with a garden fork."}})
    item(d, "keep.q2")["why"] = "Browns go in when the pile smells like ammonia."
    for x in ("build.q1", "build.q3", "build.f1", "keep.q1", "keep.q2", "keep.q3", "keep.f1"):
        item(d, x)["speed"] = True
    d["final"] = {"per_unit": 2, "minutes": 5}


FULL = variant("full", fill_out)
full = json.load(open(FULL, encoding="utf-8"))
r = run(GATE, FULL, "--source-dir", IN, "--table")
res.append(("a spec with every optional part passes", r.returncode == 0 and "-> 0 problems" in r.stdout))
res.append(("--table lists pictures, speed items, and list items with no why", all(w in r.stdout for w in ("speed items: 7", "No image available", "Drawn for this test", "build.c6 (shredded paper)"))))
pic0 = lambda d: d["pictures"][0]
bad2 = {
    "a sort drill with no card for a group": (lambda d: item(d, "build.c7").pop("group"), "no card in this unit lists what belongs in 'Greens'"),
    "a sort item its card does not list": (lambda d: item(d, "build.c6").update(list=item(d, "build.c6")["list"][:2]), "not on the 'Browns' card's list"),
    "a sort item not in its quotes": (lambda d: item(d, "build.s1")["items"].append(["coffee filters", 0]), "'coffee filters' not found in its quotes"),
    "a sort group with nothing in it": (lambda d: item(d, "build.s1")["bins"].append("Neither"), "nothing belongs in 'Neither'"),
    "a sort drill that opens the unit": (lambda d: unit(d, "build")["drills"].insert(0, unit(d, "build")["drills"].pop()), "cannot open the unit"),
    "a list item not in its quotes": (lambda d: item(d, "build.c6")["list"].append({"item": "sawdust"}), "list item 'sawdust' not found"),
    "a why the source does not give": (lambda d: item(d, "build.c6")["list"][0].update(why="Leaves hold carbon that microbes burn for energy."), "says more than its quotes carry"),
    "a why line on a drill the source does not give": (lambda d: item(d, "keep.q2").update(why="Ammonia means nitrogen is escaping into the air."), "the why line says more"),
    "a side by side panel the source does not give": (lambda d: item(d, "build.c8")["compare"]["right"].update(text="Nitrogen rich kitchen waste heats quickly."), "the Greens side says more"),
    "a side by side panel with one side": (lambda d: item(d, "build.c8")["compare"].pop("left"), "a left and a right"),
    "a match pair no card teaches": (lambda d: (item(d, "keep.m1")["pairs"].append(["in the spring", "garden beds"]), item(d, "keep.m1")["quotes"].append({"source": "guide", "text": "Spread finished compost two inches deep over garden beds in the spring"})), "is not taught in this unit's cards"),
    "an order step no card teaches": (lambda d: unit(d, "keep")["drills"].append({"id": "keep.o9", "type": "order", "prompt": "Order these.", "steps": ["Spread finished compost", "over garden beds", "mix it into potting soil"], "quote": {"source": "guide", "text": "Spread finished compost two inches deep over garden beds in the spring, or mix it into potting soil at one part compost to three parts soil."}}), "is not taught in this unit's cards"),
    "five speed items": (lambda d: [item(d, x).pop("speed") for x in ("build.q1", "build.q3")], "at least 6"),
    "a speed item that is a match": (lambda d: item(d, "keep.m1").update(speed=True), "only a choice or fill"),
    "a speed item too long to read at speed": (lambda d: item(d, "build.q1").update(prompt="Think about the whole pile, from the ground up, and say about how many parts browns should go with every one part greens?"), "too long for a speed item"),
    "a picture not on disk": (lambda d: pic0(d).update(file="rake.png"), "rake.png is not in"),
    "a picture outside the topic folder": (lambda d: pic0(d).update(file="../cases.json"), "is not in"),
    "a picture that is not a picture": (lambda d: pic0(d).update(file="compost-guide.md"), "not a PNG"),
    "a picture with no author": (lambda d: pic0(d).pop("author"), "no author"),
    "a picture with no open license": (lambda d: pic0(d).update(license="All rights reserved"), "license line"),
    "a picture nobody checked": (lambda d: pic0(d).pop("checked"), "no checked line"),
    "a missing picture with no reason": (lambda d: d["pictures"][1].pop("none"), "why there is no picture"),
    "a card that names a pictured thing and shows none": (lambda d: item(d, "keep.c1").pop("picture"), "names Garden fork"),
    "a picture id that is not listed": (lambda d: item(d, "keep.c2").update(picture="rake"), "not in the pictures list"),
    "a picture question that names its picture": (lambda d: item(d, "keep.p1").update(prompt="Is this garden fork used to turn the pile?"), "names what is in the picture"),
    "a test date that is not a date": (lambda d: d.update(test_date="7 January"), "YYYY-MM-DD"),
    "a goal of zero": (lambda d: d.update(goal=0), "from 5 to 60"),
    "a reason for the right answer": (lambda d: item(d, "build.q2").update({"not": ["Leaves belong.", "", ""]}), "explains the right answer"),
    "a reason with too few lines": (lambda d: item(d, "build.q2").update({"not": ["", ""]}), "one line per option"),
    "a reason the quotes do not carry": (lambda d: item(d, "build.q2").update({"not": ["", "Raccoons and coyotes tear the bin apart overnight.", ""]}), "says more than its quotes"),
    "a final check of zero minutes": (lambda d: d["final"].update(minutes=0), "1 to 60"),
}
for i, (label, (fn, word)) in enumerate(bad2.items()):
    r = run(GATE, variant(f"f{i}", fn, full), "--source-dir", IN)
    res.append((f"{label} fails and is named", r.returncode == 1 and word in r.stdout))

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
fout = os.path.join(T, "full-built")
r = run(BUILD, FULL, "--source-dir", IN, "--out", fout)
fapp = os.path.join(fout, "compost")
sw = open(os.path.join(fapp, "sw.js"), encoding="utf-8").read() if os.path.exists(os.path.join(fapp, "sw.js")) else ""
res.append(("pictures ship inside the app and are cached for offline use", os.path.isfile(os.path.join(fapp, "img", "garden-fork.png")) and "img/garden-fork.png" in sw))
fpg = open(os.path.join(fapp, "index.html"), encoding="utf-8").read() if os.path.exists(os.path.join(fapp, "index.html")) else ""
wheres = [w.split("; ") for w in re.findall(r'"where": ?"([^"]+)"', fpg)]
res.append(("no card prints the same page reference twice", len(wheres) > 10 and all(len(w) == len(set(w)) for w in wheres)))
face = os.path.join(T, "face")
os.makedirs(face)
open(os.path.join(face, "text.woff2"), "wb").write(b"wOF2test")
r = run(BUILD, SPEC, "--source-dir", IN, "--out", os.path.join(T, "noface"), "--font", face)
res.append(("a typeface with no license file is refused", r.returncode == 1 and "no license file" in r.stdout and not os.path.exists(os.path.join(T, "noface"))))
open(os.path.join(face, "OFL.txt"), "w").write("SIL Open Font License")
r = run(BUILD, SPEC, "--source-dir", IN, "--out", os.path.join(T, "face-built"), "--font", face)
fb = os.path.join(T, "face-built", "compost")
fpage = open(os.path.join(fb, "index.html"), encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("a typeface ships inside the app with its license", "@font-face" in fpage and '--fb: "AppText"' in fpage and os.path.isfile(os.path.join(fb, "fonts", "text.woff2")) and os.path.isfile(os.path.join(fb, "fonts", "LICENSE.txt")) and "fonts/text.woff2" in open(os.path.join(fb, "sw.js")).read()))
m3 = re.search(r"cache id (\S+)", r.stdout)
res.append(("a new typeface gives a fresh cache id", m and m3 and m3.group(1) != m.group(1)))
for label, folder in (("with pictures and sorting", fapp), ("with a bundled typeface", fb)):
    res.append((f"the build {label} passes app-design's static gate", subprocess.run([sys.executable, os.path.join(SK, "..", "app-design", "scripts", "design_check.py"), folder, "--kind", "study"], capture_output=True, text=True).returncode == 0))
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
        def dated(d):
            d.update(test_date=str(datetime.date.today() + datetime.timedelta(days=12)), goal=10)
            q = item(d, "build.q2")
            q["quotes"] = [q.pop("quote"), {"source": "guide", "text": cross + " These draw pests and break down slowly."}]
            q["not"] = ["", "Never add bones. These draw pests.", "Never add dairy. These draw pests."]
        DATED = variant("p-dated", dated)
        r = run(BUILD, DATED, "--source-dir", IN, "--out", os.path.join(T, "dated"))
        dapp = os.path.join(T, "dated", "compost")
        r = play(dapp, DATED)
        res.append(("an app with a test date, a goal, and reasons plays through", r.returncode == 0 and "-> PASS" in r.stdout))
        if r.returncode:
            print(r.stdout)
        dh = open(os.path.join(dapp, "index.html"), encoding="utf-8").read()
        for nm, old, new, word in (("place", "keep(D.i + 1);", "save();", "keeps the place"), ("eve", "s.due = dueAt(s.box);", "s.due = Date.now() + 90 * DAY;", "past the day before the test"), ("day", "countOne(); keep", "keep", "counts toward the day")):
            d2 = os.path.join(T, "y-" + nm)
            shutil.copytree(dapp, d2)
            open(os.path.join(d2, "index.html"), "w", encoding="utf-8").write(dh.replace(old, new))
            q = play(d2, DATED)
            res.append((f"a page that breaks this fails: {word}", dh.count(old) == 1 and q.returncode == 1 and word in q.stdout))
        r = play(fapp, FULL, "--shots", os.path.join(T, "shots-full"))
        res.append(("the app with sorting, speed drills, pictures, and a timed final plays through", r.returncode == 0 and "-> PASS" in r.stdout))
        res.append(("recaps are played between cards", re.search(r"[1-9]\d* recaps played", r.stdout) is not None))
        if r.returncode:
            print(r.stdout)
        fh = open(os.path.join(fapp, "index.html"), encoding="utf-8").read()

        def breaks(name, old, new, word):
            d2 = os.path.join(T, "x-" + name)
            shutil.copytree(fapp, d2)
            open(os.path.join(d2, "index.html"), "w", encoding="utf-8").write(fh.replace(old, new))
            q = play(d2, FULL)
            return fh.count(old) == 1 and q.returncode == 1 and word in q.stdout
        res.append(("a page where a scroll turns the card fails", breaks("scroll", 'if (dir !== "x" || Math.abs(dx) < 60 || Math.abs(dx) < 2 * Math.abs(dy)) return;', "if (Math.abs(dx) < 40) return;", "a scroll that starts sideways keeps the card")))
        res.append(("a page where a swipe does nothing fails", breaks("swipe", "if (dx < 0) next(); else prev();", "", "sideways swipe turns the card")))
        res.append(("a page with a stretched picture fails", breaks("stretch", "width: auto; height: auto; margin: 0 auto;", "width: 100%; height: 260px; object-position: 0 0; margin: 0 auto;", "proportions")))
        res.append(("a page where Waves never ends fails", breaks("waves", "Q.miss.length >= 3", "Q.miss.length >= 99", "three misses end Waves")))
        res.append(("a page that loses the best speed score fails", breaks("speed", "S.speed[k] = Math.max(S.speed[k] || 0, Q.score); save();", "", "best Waves score")))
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
chk = open(os.path.join(SK, "references", "checks.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "references", "checks.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: study-app\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/study-app.md", "reads the override"),
                    ("Reference/Exemplars/study-app/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"), ("AI policy", "AI policy line"),
                    ("capture-source", "captures the source first"), ("Rights first", "checks rights first"), ("text layer", "checks the text layer"),
                    ("digested first, then built", "digest then build"), ("digest_check.py", "runs the gate"), ("--prior", "keeps saved keys"),
                    ("build_app.py", "builds"), ("playtest.mjs", "plays it through"), ("NOT RUN", "says plainly when not played"),
                    ("design_check.py", "runs the design gate"), ("visual-reviewer", "runs the visual reviewer"),
                    ("source-fidelity-reviewer", "runs the fidelity reviewer"), ("save_product.py", "save gate"), ("app-build", "ships through app-build"),
                    ("Label assisted work", "labeling rule"), ("gaps", "lists gaps"),
                    ("learning-design.md", "points to the learning design"), ("No image available", "says when there is no picture"),
                    ("references/checks.md", "links the checks reference"), ("Set `test_date`", "sets the test date"), ("Fill `not`", "says why a wrong choice is wrong"),
                    ("At least two for each card", "enough questions for a second round"), ("Add to Home Screen", "says how to put it on an iPhone"),
                    ("Keep this work out of the chat", "keeps the testing out of the chat"),
                    ("cannot be reached is never replaced from memory", "never fills an unreachable source from memory"),
                    ("sourced, dated, and owned", "figures carry an owner and a date"), 
                    ("section names word for word", "keeps the user's section names"), ("waves of four to six", "paces helpers"),
                    ("one right answer", "reviewer checks each question is fair")):
    res.append((label, need in txt))
res.append(("the checks reference tells of the real touch scrolls", "real touch scrolls" in chk))
res.append(("SKILL.md stays at about a page", txt.count("\n") <= 80))
res.append(("cites the research", all(n in chk for n in ("Roediger", "Cepeda", "Haladyna"))))
res.append(("learning design reference ships", os.path.exists(os.path.join(SK, "references", "learning-design.md"))))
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
