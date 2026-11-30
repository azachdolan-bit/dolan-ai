#!/usr/bin/env python3
"""Deterministic evals for simulator: the screen map gate, the HTML build, the headless autopilot, and the
skill's wiring. Exit 0 = all pass. The autopilot checks run when a Chrome or Edge browser is found and are
reported as skipped otherwise. Written before the skill."""
import copy, glob, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "simulator")
SC = os.path.join(SK, "scripts")
CHECK, BUILD, AUTO = (os.path.join(SC, n) for n in ("map_check.py", "build_sim.py", "autopilot.py"))
IN = os.path.join(H, "simulator", "inputs")
SRC, MAP = os.path.join(IN, "manual.md"), os.path.join(IN, "screen-map.json")
res = []


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=300)


T = tempfile.mkdtemp()
golden = json.load(open(MAP, encoding="utf-8"))


def variant(name, fn):
    d = copy.deepcopy(golden)
    fn(d)
    p = os.path.join(T, name + ".json")
    json.dump(d, open(p, "w", encoding="utf-8"))
    return p


# 1. The map gate
r = run(CHECK, MAP, "--source", SRC)
res.append(("golden map passes the gate", r.returncode == 0))
res.append(("gate counts screens, transitions, and paths", re.search(r"7 screens", r.stdout) is not None and "3 paths" in r.stdout))
r = run(CHECK, MAP, "--readback")
res.append(("read back lists every screen and its keys for the user to confirm", r.returncode == 0 and all(s in r.stdout for s in golden["screens"]) and "TIME COOK" in r.stdout))
bad = {
    "an unreachable screen": ("unreachable", lambda d: d["screens"].update(timer={"display": ["TIMER"], "source": "Page 4", "keys": {"stop": "home"}})),
    "a dead end (no way back to the start)": ("dead end", lambda d: d["screens"]["end"].update(keys={})),
    "a trap (keys that never lead back)": ("dead end", lambda d: d["screens"]["paused"].update(keys={"start": "paused"})),
    "a key leading to a screen not in the map": ("not in the map", lambda d: d["screens"]["home"]["keys"].update(power="defrost")),
    "a key not on the keypad": ("not on the keypad", lambda d: d["screens"]["home"]["keys"].update(popcorn="cook_time")),
    "a path step that lands on the wrong screen": ("expected", lambda d: d["paths"][0]["steps"][0].update(expect="home")),
    "a path step using a key the screen does not document": ("not documented", lambda d: d["paths"][1]["steps"][2].update(keys=["start"])),
    "a display line not in the source": ("not in the source", lambda d: d["screens"]["paused"].update(display=["PAUSED, PRESS START"])),
    "a step text not in the source": ("not in the source", lambda d: d["paths"][0]["steps"][0].update(say="Press and hold CLOCK.")),
    "an invented key whose label hides inside a word (LOCK in CLOCK)": ("not in the source", lambda d: (d["keypad"].append([{"id": "lock", "label": "LOCK"}]), d["screens"]["home"]["keys"].update(lock="clock_set"))),
    "an invented one character key": ("not in the source", lambda d: (d["keypad"].append([{"id": "plus", "label": "+"}]), d["screens"]["home"]["keys"].update(plus="clock_set"))),
    "an entry hint not in the source": ("hint", lambda d: d["screens"]["clock_set"]["entry"].update(hint="HH:MM")),
    "a screen with no source locator": ("source", lambda d: d["screens"]["end"].update(source="")),
    "a missing start screen": ("start", lambda d: d.update(start="standby")),
    "a path with no steps": ("steps", lambda d: d["paths"][0].update(steps=[])),
}
for name, (word, fn) in bad.items():
    r = run(CHECK, variant(re.sub(r"\W+", "_", name), fn), "--source", SRC)
    res.append((f"gate fails and names it: {name}", r.returncode == 1 and word in (r.stdout + r.stderr).lower()))

r = run(CHECK, MAP, "--source", MAP)
res.append(("the gate refuses the map itself as its source", r.returncode == 1 and "never the map" in r.stdout))
r = run(CHECK, MAP, "--readback")
res.append(("read back shows where each key leads in the screen's own words", "CLOCK -> ENTER TIME" in r.stdout))
r = run(CHECK, MAP, "--source", SRC)
res.append(("the gate says unused moves are unchecked, not covered", "Nothing checks a move against the source" in r.stdout))

# 2. The build
out = os.path.join(T, "out")
r = run(BUILD, MAP, "--out", out, "--source", SRC)
html = glob.glob(os.path.join(out, "*.html"))
h = open(html[0], encoding="utf-8").read() if html else ""
res.append(("build writes one HTML file", r.returncode == 0 and len(html) == 1))
res.append(("named for the device, plain name", bool(html) and os.path.basename(html[0]) == "Countertop microwave, model MW-20 - simulator.html"))
res.append(("offline: no external script, style, or link", h and not re.search(r"""(src|href)\s*=\s*["']?(https?:)?//""", h, re.I) and "@import" not in h))
res.append(("no browser storage", h and not re.search(r"localStorage|sessionStorage|indexedDB", h)))
res.append(("guided mode and free mode", 'data-mode="guided"' in h and 'data-mode="free"' in h))
res.append(("the map is embedded whole", 'id="screen-map"' in h and all(s["display"][0] in h for s in golden["screens"].values())))
res.append(("every path is offered in guided mode", all(p["name"] in h for p in golden["paths"])))
res.append(("a self test button in the page", 'id="self-test"' in h))
res.append(("keys are real buttons (keyboard operable)", h.count("<button") >= 1 and "keydown" in h))
res.append(("an undocumented key says so and does nothing", "not documented" in h.lower()))
res.append(("fidelity notes state it is built from the user's map", "fidelity" in h.lower() and "screen map" in h.lower()))
res.append(("no label line unless asked", "Drafted with AI assistance" not in h))
r = run(BUILD, MAP, "--out", os.path.join(T, "lab"), "--label")
hl = open(glob.glob(os.path.join(T, "lab", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("label line when asked", "Drafted with AI assistance (Dolan AI). The author owns the words." in hl))
res.append(("build refuses a map that fails the gate", run(BUILD, variant("b_bad", bad["an unreachable screen"][1]), "--out", os.path.join(T, "bb")).returncode != 0
            and not glob.glob(os.path.join(T, "bb", "*.html"))))
res.append(("no em or en dashes in the built page", h and "—" not in h and "–" not in h))


# 3. The autopilot, headless in Chrome or Edge
def tamper(name, fn):
    """Write a copy of the built page whose embedded map was changed, the way a hand edit or a stale build would."""
    m = re.search(r'(<script id="screen-map" type="application/json">)(.*?)(</script>)', h, re.S)
    d = json.loads(m.group(2))
    fn(d)
    p = os.path.join(T, name + ".html")
    open(p, "w", encoding="utf-8").write(h[:m.start(2)] + json.dumps(d).replace("</", "<\\/") + h[m.end(2):])
    return p


sys.path.insert(0, SC)
try:
    import sim_lib
    browser = sim_lib.find_browser()
except Exception:
    browser = None
if browser and html:
    r = run(AUTO, html[0], "--map", MAP)
    res.append(("autopilot passes the golden build", r.returncode == 0))
    res.append(("autopilot reports every path, screen, and transition", "3 of 3 paths" in r.stdout and "7 of 7 screens" in r.stdout and "transitions" in r.stdout))
    res.append(("autopilot ran in a headless browser", "headless" in r.stdout.lower()))
    cases = {
        "a screen not in the map": ("not in the map", lambda d: (d["screens"].update(defrost={"display": ["DEFROST"], "source": "x", "keys": {"stop": "home"}}), d["screens"]["home"]["keys"].update(power="defrost"))),
        "a dead end": ("dead end", lambda d: d["screens"]["end"].update(keys={"stop": "end"})),
        "a screen the page cannot reach": ("unreachable", lambda d: d["screens"]["home"]["keys"].pop("clock")),
        "display text that differs from the map": ("differs", lambda d: d["screens"]["paused"].update(display=["PAUSE"])),
        "a path that no longer completes": ("path", lambda d: d["screens"]["cook_time"]["keys"].update(power="home")),
    }
    for name, (word, fn) in cases.items():
        r = run(AUTO, tamper(re.sub(r"\W+", "_", name), fn), "--map", MAP)
        res.append((f"autopilot fails and names it: {name}", r.returncode == 1 and word in r.stdout.lower()))
    undoc = 'if (t === undefined) return { screen: screenId, entry: entry, documented: false };'
    p = os.path.join(T, "loose.html")
    open(p, "w", encoding="utf-8").write(h.replace(undoc, 'if (t === undefined) { const any = Object.values(scr.keys || {})[0]; return { screen: any || screenId, entry: "", documented: false }; }', 1))
    r = run(AUTO, p, "--map", MAP)
    res.append(("autopilot fails a page where an undocumented key moves the screen", undoc in h and r.returncode == 1 and "undocumented" in r.stdout.lower()))
    res.append(("the shipped page carries no test hook", "UNDOC_MOVES" not in h and "eval harness" not in h))
    p = os.path.join(T, "nokbd.html")
    open(p, "w", encoding="utf-8").write(h.replace('document.addEventListener("keydown"', 'document.addEventListener("keyup"', 1))
    r = run(AUTO, p, "--map", MAP)
    res.append(("autopilot fails a page whose computer keyboard keys do nothing", r.returncode == 1 and "keyboard" in r.stdout.lower()))
    p = os.path.join(T, "net.html")
    open(p, "w", encoding="utf-8").write(h.replace("build();\nsetMode", "fetch(\"data:,x\");\nbuild();\nsetMode", 1))
    r = run(AUTO, p, "--map", MAP)
    res.append(("autopilot fails a page whose script reaches the network", "fetch(" in open(p, encoding="utf-8").read() and r.returncode == 1 and "network" in r.stdout.lower()))
    p = os.path.join(T, "entrytext.html")
    open(p, "w", encoding="utf-8").write(h.replace('const c = document.createElement("span"); c.className = "cursor"; c.textContent = "_";', 'const c = document.createElement("span"); c.className = "cursor"; c.textContent = " CHILD LOCK_";', 1))
    r = run(AUTO, p, "--map", MAP)
    res.append(("autopilot fails invented text in the entry area", r.returncode == 1 and "entry area" in r.stdout.lower()))
    p = os.path.join(T, "midstep.html")
    open(p, "w", encoding="utf-8").write(h.replace("const want = st.keys[S.sub];\n    if (key !== want) {", "const want = st.keys[S.sub];\n    if (key !== want && S.sub === 0) {", 1))
    r = run(AUTO, p, "--map", MAP)
    res.append(("autopilot tries wrong keys partway through a multi press step", r.returncode == 1 and "wrong key" in r.stdout.lower()))
    r = run(AUTO, html[0], "--map", MAP, "--png", os.path.join(T, "_pages"))
    res.append(("--png writes a desktop and a phone image for the visual reviewer", r.returncode == 0 and len(glob.glob(os.path.join(T, "_pages", "*.png"))) == 2))
    r = run(AUTO, os.path.join(T, "missing.html"), "--map", MAP)
    res.append(("autopilot fails plainly on a missing page", r.returncode != 0))
    r = run(AUTO, html[0], "--map", os.path.join(T, "nomap.json"))
    res.append(("autopilot fails plainly on a missing map file", r.returncode == 1 and "no map file" in r.stdout))
    p = os.path.join(T, "behavior.html")
    open(p, "w", encoding="utf-8").write(h.replace("const ent = scr.entry;", 'const ent = scr.entry; if (screenId === "end") return { screen: "end", entry: "", documented: true };', 1))
    r = run(AUTO, p, "--map", MAP)
    res.append(("autopilot drives the page itself: a behavior only dead end fails though the embedded map is intact", "dead end" in r.stdout.lower() and "embedded" not in r.stdout.lower() and r.returncode == 1))
    p = os.path.join(T, "rigged.html")
    open(p, "w", encoding="utf-8").write(h.replace("const ent = scr.entry;", 'const ent = scr.entry; if (screenId === "end") return { screen: "end", entry: "", documented: true };', 1).replace("function runAutopilot() {", "function runAutopilot() { return {paths: [], visited: {}, edges: []};", 1))
    r = run(AUTO, p, "--map", MAP)
    res.append(("a page whose own test code is rigged still fails", r.returncode == 1))
    p = os.path.join(T, "highlight.html")
    open(p, "w", encoding="utf-8").write(h.replace('b.classList.toggle("next", b.dataset.key === want)', 'b.classList.toggle("next", false)', 1))
    r = run(AUTO, p, "--map", MAP)
    res.append(("autopilot fails a guided mode that highlights no key", r.returncode == 1 and "highlight" in r.stdout.lower()))
    p = os.path.join(T, "extrakey.html")
    open(p, "w", encoding="utf-8").write(h.replace("MAP.keypad.forEach(row => {", 'MAP.keypad = MAP.keypad.concat([[{id: "popcorn", label: "POPCORN"}]]); MAP.screens.home.keys.popcorn = "cook_time"; MAP.keypad.forEach(row => {', 1))
    r = run(AUTO, p, "--map", MAP)
    res.append(("autopilot fails a page with a key not on the map's keypad", r.returncode == 1 and "not on the map's keypad" in r.stdout))
    res.append(("a wrong key is tried at every guided step", re.search(r"refused before every guided press \((\d+) tried", run(AUTO, html[0], "--map", MAP).stdout) is not None))
    res.append(("the page shows no developer text", "map_check" not in h and "autopilot.py" not in h.split("<script")[0]))
    res.append(("arrow keys answer UP and DOWN keys", "ArrowUp" in h))
    noted = variant("noted", lambda d: d.update(notes=["The guide gives 12:00 as an example only."]))
    nd = os.path.join(T, "noted_out")
    run(BUILD, noted, "--out", nd)
    hn = glob.glob(os.path.join(nd, "*.html"))
    r = run(AUTO, hn[0], "--map", MAP) if hn else None
    res.append(("a page built with notes passes against the user's map without them", r is not None and r.returncode == 0))
    hnt = open(hn[0], encoding="utf-8").read() if hn else ""
    res.append(("notes show in the page's fidelity panel, opened", "notes.length" in hnt and "fidelity\").open = true" in hnt))
    srcbad = os.path.join(T, "src_short.md")
    open(srcbad, "w", encoding="utf-8").write(open(SRC, encoding="utf-8").read().replace("PAUSED", "HOLDING"))
    r = run(AUTO, html[0], "--map", MAP, "--source", srcbad)
    res.append(("autopilot with --source fails text not in the source", r.returncode == 1 and "not in the source" in r.stdout))
else:
    print("SKIP  autopilot checks: no Chrome or Edge found, or no build")

# 4. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: simulator\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/simulator.md", "reads the override"),
                    ("Reference/Exemplars/simulator/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"),
                    ("AI policy", "AI policy line"), ("save_product.py", "save gate"), ("00 Inbox", "builds in the inbox"),
                    ("03 Study/", "saves to the study folder"), ("<this skill's folder>/scripts/", "script paths"),
                    ("--readback", "read back gate before the build"), ("autopilot.py", "runs the autopilot"),
                    ("Label assisted work", "labeling rule"), ("_build/simulator/", "gives the user a rerunnable autopilot"), ("visual-reviewer", "runs the visual reviewer"), ("source-fidelity-reviewer", "runs the source fidelity reviewer"), ("never write a source file from the map", "the source is never written from the map")):
    res.append((label, need in txt))
res.append(("never invents a screen or menu", re.search(r"(?i)never invent", txt) is not None))
res.append(("cites the research it stands on", all(n in txt for n in ("ISTQB", "Renkl", "WCAG"))))
res.append(("standard file ships", os.path.exists(os.path.join(SK, "references", "standard.md"))))
res.append(("screen map spec ships", os.path.exists(os.path.join(SK, "references", "screen-map.md"))))
res.append(("no finished product in the skill folder", not glob.glob(os.path.join(SK, "**", "*simulator.html"), recursive=True)))
res.append(("SKILL.md under 500 lines", 0 < txt.count("\n") < 500))
res.append(("no em or en dashes in the skill", "—" not in txt and "–" not in txt))
cases = json.load(open(os.path.join(H, "simulator", "cases.json"), encoding="utf-8")) if os.path.exists(os.path.join(H, "simulator", "cases.json")) else []
res.append(("cases.json: house format", bool(cases) and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:simulator"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
