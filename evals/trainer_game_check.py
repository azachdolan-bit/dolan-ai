#!/usr/bin/env python3
"""Deterministic evals for trainer-game: the decision gate, the offline single page build, the reference scoring,
the headless playtest (every coached step played, scored rounds on a virtual clock judged against the reference
arithmetic), and the skill's wiring. Exit 0 = all pass. The browser checks run when a Chrome or Edge browser is
found and are reported as skipped otherwise. Written before the skill."""
import copy, glob, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "trainer-game")
SC = os.path.join(SK, "scripts")
GATE, BUILD, PLAY = (os.path.join(SC, n) for n in ("game_check.py", "build_game.py", "playtest.py"))
IN = os.path.join(H, "trainer-game", "inputs")
SPEC, SRC = os.path.join(IN, "tool-library.json"), os.path.join(IN, "tool-library-guide.md")
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
res = []


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=900)


T = tempfile.mkdtemp()
shutil.copy(SRC, T)
golden = json.load(open(SPEC, encoding="utf-8"))


def variant(name, fn, base=None):
    d = copy.deepcopy(base or golden)
    fn(d)
    p = os.path.join(T, name + ".json")
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return p


def step(d, sid):
    return next(s for s in d["steps"] if s["id"] == sid)


def gate(p):
    return run(GATE, p, "--source-dir", IN)


# 1. The decision gate: every decision traces to a line in the source
res.append(("golden spec passes the gate", gate(SPEC).returncode == 0))
bad = {
    "evidence not found in the source": lambda d: step(d, "card").update(evidence="Members without a card are turned away."),
    "evidence that starts mid sentence": lambda d: step(d, "tag").update(evidence="no tag stays at the desk until staff tag it.", rule="No tag stays at the desk until staff tag it."),
    "a rule with words the evidence does not carry": lambda d: step(d, "tag").update(rule="A tool with no tag stays at the desk until a manager signs a waiver."),
    "a rule with a number the evidence does not carry": lambda d: step(d, "due").update(rule="Large tools such as tile saws are due in 5 days."),
    "a correct option with a number the evidence does not carry": lambda d: step(d, "fee").update(options=["14 dollars.", "12 dollars.", "7 dollars."]),
    "a correct option with words the evidence and situation do not carry": lambda d: step(d, "card").update(options=["Phone the member's employer to confirm who they are.", "Send the member home for the card.", "Lend the drill and write down the name."]),
    "a rule that drops the source's 'Do not'": lambda d: step(d, "cord").update(rule="Lend a power tool with a cut cord."),
    "a rule that drops the source's 'Never'": lambda d: step(d, "inspect").update(rule="Look the tool over in front of the member. Sign in a tool after the member has left."),
    "an answer index out of range": lambda d: step(d, "tag").update(answer=5),
    "only one option": lambda d: step(d, "tag").update(options=["No, it stays at the desk until staff tag it."], answer=0),
    "six options": lambda d: step(d, "due").update(options=["In 1 days.", "In 3 days.", "In 4 days.", "In 5 days.", "In 6 days.", "In 7 days."]),
    "two options the same": lambda d: step(d, "due").update(options=["In 7 days.", "In 3 days.", "In 7 days."]),
    "a duplicate step id": lambda d: d["steps"].append(copy.deepcopy(step(d, "fee"))),
    "an unknown source id": lambda d: step(d, "fee").update(source="Z"),
    "no locator": lambda d: step(d, "fee").update(locator=""),
    "a section the source does not use as a heading": lambda d: step(d, "fee").update(section="Section 9. Fees"),
    "decisions out of the source's order": lambda d: d.update(steps=[d["steps"][1], d["steps"][0]] + d["steps"][2:]),
    "fewer than four decisions": lambda d: d.update(steps=d["steps"][:3]),
    "an em dash in a situation": lambda d: step(d, "card").update(situation="A member brings a drill — no card."),
    "a public source with no address": lambda d: d["sources"][0].update(invented=False, license="public domain", url=""),
    "a missing source file": lambda d: d["sources"][0].update(file="nowhere.md"),
    "a duplicate source id": lambda d: d["sources"].append(copy.deepcopy(d["sources"][0])),
    "a think prompt with a number the evidence does not carry": lambda d: step(d, "card").update(think="Which of the 12 steps covers a member with no card?"),
    "a wrong answer that earns points": lambda d: d["scoring"].update(wrong=10),
    "a correct answer worth nothing": lambda d: d["scoring"].update(correct=0),
    "no time limit": lambda d: d["scoring"].update(time_limit=0),
    "levels not in rising order": lambda d: d["scoring"].update(levels=[[0, "A"], [600, "B"], [300, "C"]]),
    "a first level above zero": lambda d: d["scoring"].update(levels=[[100, "A"], [300, "B"]]),
    "a level no round can reach": lambda d: d["scoring"].update(levels=[[0, "A"], [5000, "B"]]),
    "a top level above what 1 second a decision earns": lambda d: d["scoring"].update(levels=[[0, "A"], [880, "B"]]),
    "no question": lambda d: step(d, "fee").update(question=""),
    "every right answer in the same position": lambda d: [x.update(options=[x["options"][x["answer"]]] + [o for k, o in enumerate(x["options"]) if k != x["answer"]], answer=0) for x in d["steps"]],
    "a hint that repeats nothing but is empty": lambda d: step(d, "fee").update(think=""),
    "a correct option that reverses the source's 'Do not'": lambda d: step(d, "cord").update(options=["Lend the power tool with the cut cord.", "Lend it and warn the member.", "Tape the cord and lend it."]),
    "a rule that moves the negation to another verb": lambda d: step(d, "inspect").update(rule="Never look the tool over in front of the member. Sign in a tool after the member has left."),
    "a rule that swaps two numbers between clauses": lambda d: step(d, "due").update(evidence="Set the due date 7 days from today. Large tools such as tile saws are due in 3 days.", rule="Set the due date 3 days from today. Large tools such as tile saws are due in 7 days."),
    "a quote cut before the exception": lambda d: step(d, "fee").update(evidence="Charge a late fee of 1 dollar per day", rule="Charge a late fee of 1 dollar per day", options=["14 dollars.", "1 dollar per day.", "7 dollars."], answer=1),
    "a field the page never shows (hint)": lambda d: step(d, "fee").update(hint="Look at the fees."),
    "the right answer in one position in more than half the decisions": lambda d: [x.update(options=[x["options"][x["answer"]]] + [o for k, o in enumerate(x["options"]) if k != x["answer"]], answer=0) for x in d["steps"][:4]],
    "a partial heading (Section 2.)": lambda d: step(d, "fee").update(section="Section 2."),
    "gaps that are not a list of sentences": lambda d: d.update(gaps="none"),
}
for name, fn in bad.items():
    r = gate(variant(re.sub(r"\W+", "_", name), fn))
    res.append((f"gate fails: {name}", r.returncode == 1))
r = gate(variant("named", bad["a rule with a number the evidence does not carry"]))
res.append(("gate output names the decision that failed", "due" in r.stdout))
res.append(("gate output has no semicolons", ";" not in gate(variant("semi", bad["no locator"])).stdout))
r = run(GATE, SPEC, "--source-dir", IN, "--table")
res.append(("--table prints the decision list for review (situation, answer, locator)", r.returncode == 0 and "tile saw" in r.stdout and "Section 1, step 4" in r.stdout))
res.append(("--table shows the coached stages (worked, hint, alone)", all(w in r.stdout for w in ("worked", "hint", "alone"))))
res.append(("--table shows the best possible score", "Best possible score" in r.stdout))
stems = variant("stems", lambda d: step(d, "tag").update(rule="Tools with no tags stay at the desk until staff tag them."))
res.append(("plural and verb endings match loosely (tool, tools)", gate(stems).returncode == 0))
res.append(("the gate needs the source folder or says it cannot check", run(GATE, SPEC).returncode in (0, 1, 2)))

# 2. The reference scoring
sys.path.insert(0, SC)
try:
    import game_lib as GL
    sc = golden["scoring"]
    n = len(golden["steps"])
    right = [s["answer"] for s in golden["steps"]]
    wrong = [(s["answer"] + 1) % len(s["options"]) for s in golden["steps"]]
    r1 = GL.score(golden, right, 10, 1)
    res.append(("all correct in 10 seconds: 600 points plus 50 seconds left times 5", r1["total"] == 600 + 50 * 5 and r1["level"] == "Desk lead" and r1["correct"] == n))
    r2 = GL.score(golden, right[:3] + wrong[3:], 20, 1)
    res.append(("three right, three wrong: 300 minus 150 plus half of 40 seconds left times 5 (the bonus scales with the share right)", r2["total"] == 300 - 150 + 100 and r2["wrong"] == 3))
    r3 = GL.score(golden, wrong, 5, 1)
    res.append(("all wrong: the total never goes below zero", r3["total"] == 0 and r3["level"] == "Getting started"))
    r4 = GL.score(golden, right[:4] + [None, None], 60, 1)
    res.append(("clock ran out after four: 400 points, no bonus, two missed", r4["total"] == 400 and r4["missed"] == 2 and r4["bonus"] == 0 and r4["expired"]))
    r5 = GL.score(golden, right, 90, 2)
    res.append(("double clock, done in 90 seconds: no time out, no bonus past the standard clock", r5["total"] == 600 and not r5["expired"]))
    r6 = GL.score(golden, right, 30, 2)
    res.append(("double clock, done in 30 seconds: bonus counts against the standard clock", r6["total"] == 600 + 30 * 5))
    r7 = GL.score(golden, right, 5, None)
    res.append(("clock off: no bonus, no time out", r7["total"] == 600 and r7["bonus"] == 0 and not r7["expired"]))
    r8 = GL.score(golden, right, 10.9, 1)
    res.append(("seconds left are whole seconds (60 minus 10.9 counts as 49)", r8["bonus"] == 49 * 5))
    res.append(("best possible score is at 1 second a decision", GL.best(golden) == 600 + (60 - 6) * 5))
    res.append(("coached stages split in thirds", GL.stages(6) == ["worked"] * 2 + ["hint"] * 2 + ["alone"] * 2 and GL.stages(4) == ["worked", "worked", "hint", "alone"]))
except Exception as e:
    res.append((f"game_lib loads and scores ({e.__class__.__name__}: {e})", False))

# 3. The build: one offline file
out = os.path.join(T, "out")
r = run(BUILD, SPEC, "--out", out, "--source-dir", IN)
html_files = glob.glob(os.path.join(out, "*.html"))
h = open(html_files[0], encoding="utf-8").read() if html_files else ""
res.append(("build writes one HTML file", r.returncode == 0 and len(html_files) == 1))
res.append(("file named for the spec title", bool(html_files) and os.path.basename(html_files[0]) == "Tool Library Desk Trainer.html"))
code = re.sub(r'<script id="spec" type="application/json">.*?</script>', "", h, flags=re.S)
res.append(("a content security policy that blocks the network", "default-src 'none'" in h))
res.append(("no external script, style, import, or address in the code", bool(h) and not re.search(r"<script[^>]+src=|<link[^>]+href=|@import|\bimport\s*\(|fetch\(|XMLHttpRequest|WebSocket|sendBeacon|https?://", code)))
res.append(("no test hook: the page never reads its address", bool(h) and not re.search(r"location\.(search|hash)|URLSearchParams|selftest", code)))
plain = h.replace("\\u0027", "'").replace("\\\"", '"')
res.append(("every situation, question, option, rule, locator, and quote is in the page", bool(h) and all(all(x in plain for x in [s["situation"], s["question"], s["rule"], s["locator"], s["evidence"], *s["options"]]) for s in golden["steps"])))
res.append(("the source title is in the page", golden["sources"][0]["title"] in plain))
res.append(("an invented source is marked on the page", "Invented example" in h))
res.append(("no em or en dash in the page", bool(h) and "—" not in h and "–" not in h))
res.append(("respects reduced motion", "prefers-reduced-motion" in h))
res.append(("feedback is announced (aria-live)", "aria-live" in h))
res.append(("coached and timed modes, and a clock choice including off", all(f'data-mode="{m}"' in h for m in ("coached", "timed")) and all(f'data-clock="{c}"' in h for c in ("1", "2", "10", "off"))))
res.append(("no label line unless asked", bool(h) and LABEL not in h))
r = run(BUILD, variant("gapped", lambda d: d.update(gaps=["Dimmer knob repair: the guide does not say."])), "--out", os.path.join(T, "gap"), "--source-dir", IN)
hg = open(glob.glob(os.path.join(T, "gap", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("the gaps are shown to the learner on the page", "Dimmer knob repair" in hg and 'gl.id = "gaps"' in hg))
r = run(BUILD, variant("noted", lambda d: d.update(notes=["The shop sign gives 5 days for tile saws. The guide, newer, gives 3."])), "--out", os.path.join(T, "note"), "--source-dir", IN)
hn = open(glob.glob(os.path.join(T, "note", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("a note on a source conflict is shown on the page", "The shop sign gives 5 days" in hn and 'nl.id = "notes"' in hn))
r = run(BUILD, SPEC, "--out", os.path.join(T, "lab"), "--source-dir", IN, "--label")
hl = open(glob.glob(os.path.join(T, "lab", "*.html"))[0], encoding="utf-8").read() if r.returncode == 0 else ""
res.append(("label line in the footer when asked", LABEL in hl))
res.append(("build refuses a spec that fails the gate", run(BUILD, variant("b_bad", bad["a rule with a number the evidence does not carry"]), "--out", os.path.join(T, "bb"), "--source-dir", IN).returncode != 0))
res.append(("page under 2 MB", 0 < len(h.encode("utf-8")) < 2_000_000))
res.append(("the build has no switch that skips the gate", os.path.exists(BUILD) and not re.search(r"no-gate|skip", open(BUILD, encoding="utf-8").read())))

# 4. The headless playtest
try:
    browser = GL.find_browser()
except Exception:
    browser = None
if browser and html_files:
    rep = os.path.join(T, "playtest.json")
    r = run(PLAY, html_files[0], "--spec", SPEC, "--source-dir", IN, "--report", rep, "--shots", os.path.join(T, "shots"))
    print(r.stdout[-2500:])
    res.append(("golden page passes the playtest", r.returncode == 0))
    st = json.load(open(rep, encoding="utf-8")) if os.path.exists(rep) else {}
    co = st.get("coached", {})
    res.append(("every coached step played, no script errors", st.get("errors") == [] and co.get("played") == len(golden["steps"])))
    res.append(("coached stages seen in order: worked, hint, alone", co.get("stages") == GL.stages(len(golden["steps"]))))
    res.append(("a wrong pick is refused at every coached step that has one", co.get("refused") == len(golden["steps"])))
    res.append(("coached mode shows no score and no clock", co.get("score_hidden") is True))
    res.append(("timed mode unlocks after the coached run", co.get("unlocked") is True))
    runs = st.get("runs", [])
    res.append(("five or more scored rounds on a virtual clock (correct, mixed, timed out, double, off)", len(runs) >= 5))
    res.append(("every round's score, level, and counts match the reference arithmetic", bool(runs) and all(x.get("match") for x in runs)))
    res.append(("a round where the clock ran out says so and lists the missed decisions", any(x.get("expected", {}).get("expired") and x.get("match") for x in runs)))
    res.append(("number keys answer a question", st.get("keyboard") is True))
    res.append(("a second wrong coached pick shows the rule and the quote", co.get("second_miss_teaches") is True))
    res.append(("answer rows say right and wrong in words, not color alone", "Your pick: wrong" in h and "Right answer" in h and "Not this one" in h))
    res.append(("a missed decision in the review is marked as the learner's wrong answer, not styled as right", "Your answer (wrong)" in h))
    shots = glob.glob(os.path.join(T, "shots", "*.png"))
    res.append(("screenshots for the visual reviewer: coached, timed, results, at desktop and phone width", len(shots) >= 6))
    broken = os.path.join(T, "broken.html")
    open(broken, "w", encoding="utf-8").write(h.replace("function render", "function render(", 1))
    res.append(("a page whose script fails is caught", run(PLAY, broken, "--spec", SPEC, "--source-dir", IN).returncode == 1))
    ext = os.path.join(T, "ext.html")
    open(ext, "w", encoding="utf-8").write(h.replace("</head>", '<script src="https://example.org/lib.js"></script></head>'))
    res.append(("a page that loads anything from the network fails", run(PLAY, ext, "--spec", SPEC, "--source-dir", IN).returncode == 1))
    stale = run(PLAY, html_files[0], "--spec", variant("stale", lambda d: step(d, "due").update(question="When is the tile saw due?")), "--source-dir", IN)
    res.append(("a stale page (a changed line in the spec) fails and names the decision", stale.returncode == 1 and "due" in stale.stdout))
    nopen = os.path.join(T, "nopenalty.html")
    open(nopen, "w", encoding="utf-8").write(h.replace("S.scoring.wrong", "0"))
    r = run(PLAY, nopen, "--spec", SPEC, "--source-dir", IN)
    res.append(("a page whose scoring drops the wrong answer penalty fails the arithmetic check", "S.scoring.wrong" in h and r.returncode == 1 and "score" in r.stdout.lower()))
    nofloor = os.path.join(T, "noclamp.html")
    open(nofloor, "w", encoding="utf-8").write(h.replace("Math.max(0, raw", "(raw"))
    r = run(PLAY, nofloor, "--spec", SPEC, "--source-dir", IN)
    res.append(("a page whose total can go below zero fails", "Math.max(0, raw" in h and r.returncode == 1))
else:
    print("SKIP  headless playtest: no Chrome or Edge found")

# 5. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: trainer-game\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/trainer-game.md", "reads the override"),
                    ("Reference/Exemplars/trainer-game/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"),
                    ("AI policy", "AI policy line"), ("save_product.py", "save gate"), ("00 Inbox", "builds in the inbox"),
                    ("references/capture.md", "captures the source first"), ("--table", "decision list shown before building"),
                    ("visual-reviewer", "runs the visual reviewer"), ("source-fidelity-reviewer", "runs the fidelity reviewer"),
                    ("<this skill's folder>/scripts/", "script paths"), ("Label assisted work", "labeling rule"), ("_archive", "archives an older version"),
                    ("playtest.py", "runs the playtest"), ("NOT RUN", "says plainly when the playtest did not run")):
    res.append((label, need in txt))
res.append(("cites the research it stands on", all(n in txt for n in ("Renkl", "Shute", "WCAG"))))
res.append(("standard file ships", os.path.exists(os.path.join(SK, "references", "standard.md"))))
res.append(("spec reference ships", os.path.exists(os.path.join(SK, "references", "spec.md"))))
res.append(("no em or en dashes in SKILL.md", "—" not in txt and "–" not in txt))
res.append(("SKILL.md under 500 lines", 0 < txt.count("\n") < 500))
eng = open(os.path.join(SC, "engine.html"), encoding="utf-8").read() if os.path.exists(os.path.join(SC, "engine.html")) else ""
res.append(("the engine template carries no product (no decision data)", "__SPEC__" in eng and '"steps"' not in eng))
res.append(("the skill folder holds no finished product", not [f for f in glob.glob(os.path.join(SK, "**", "*.html"), recursive=True) if os.path.basename(f) != "engine.html"]))
cases = json.load(open(os.path.join(H, "trainer-game", "cases.json"), encoding="utf-8"))
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:trainer-game"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for nme, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {nme}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
