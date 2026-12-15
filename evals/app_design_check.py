#!/usr/bin/env python3
"""Deterministic evals for app-design: the static design gate on a golden two screen app and its broken variants, the
phone screenshot measurer (when node, the playwright-core package, and a Chrome or Edge browser are present; point
APP_PLAYWRIGHT_DIR at a folder whose node_modules holds playwright-core), and the skill's wiring. Exit 0 = all pass."""
import json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "app-design")
CHECK, SCREENS = os.path.join(SK, "scripts", "design_check.py"), os.path.join(SK, "scripts", "screens.mjs")
GOOD = os.path.join(H, "app-design", "inputs", "good")
res = []
T = tempfile.mkdtemp()


def check(path, *a):
    if not os.path.exists(CHECK):
        return subprocess.CompletedProcess([], 9, "design_check.py missing", "")
    return subprocess.run([sys.executable, CHECK, path, *a], capture_output=True, text=True, timeout=120)


def variant(name, rel, old, new, add=None):
    d = os.path.join(T, name)
    shutil.copytree(GOOD, d)
    if rel:
        p = os.path.join(d, rel)
        t = open(p, encoding="utf-8").read()
        assert old in t, (name, old)
        open(p, "w", encoding="utf-8").write(t.replace(old, new))
    if add:
        open(os.path.join(d, add[0]), "w", encoding="utf-8").write(add[1])
    return d


# 1. Static gate
res.append(("golden app passes as a tool app", check(GOOD, "--kind", "tool").returncode == 0))
res.append(("golden app passes as a study app", check(GOOD, "--kind", "study").returncode == 0))
bad = {
    "text under 13px": (("app.css", ".muted { color: var(--muted); font-size: 14px; }", ".muted { color: var(--muted); font-size: 11px; }"), "under 13px"),
    "text under 13px in rem": (("app.css", "font-size: 14px; }", "font-size: 0.7rem; }"), "under 13px"),
    "an emoji in the interface": (("index.html", "<h1>Next meeting</h1>", "<h1>Next meeting \U0001F4DA</h1>"), "emoji"),
    "an exclamation mark in the page text": (("index.html", "See the reading list</a>", "See the reading list!</a>"), "exclamation"),
    "a color hard coded outside the theme": (("app.css", ".card { background: var(--card);", ".card { background: #ffffff;"), "hard coded"),
    "a font named outside a variable": (("app.css", "h1 { font-family: var(--fd);", "h1 { font-family: Georgia, serif;"), "font named"),
    "a font loaded from the network": (("index.html", '<link rel="stylesheet" href="app.css">', '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter"><link rel="stylesheet" href="app.css">'), "network"),
}
for i, (label, ((rel, old, new), word)) in enumerate(bad.items()):
    r = check(variant(f"b{i}", rel, old, new), "--kind", "study")
    res.append((f"{label} fails and is named", r.returncode == 1 and word in r.stdout.lower()))
# no dark theme needs every dark marker gone
nd = variant("nodark", "app.css", "  color-scheme: light dark;\n", "")
t = open(os.path.join(nd, "app.css"), encoding="utf-8").read()
open(os.path.join(nd, "app.css"), "w", encoding="utf-8").write(re.sub(r"light-dark\(([^,]+),[^)]+\)", r"\1", t))
r = check(nd)
res.append(("an app with no dark theme anywhere fails", r.returncode == 1 and "dark theme" in r.stdout.lower()))
js_bang = variant("jsbang", None, None, None, ("app.js", "const msg = 'Great job, keep going!';\nif (a !== b) run();\n"))
res.append(("an exclamation mark in a JavaScript string fails", check(js_bang).returncode == 1))
js_ok = variant("jsok", None, None, None, ("app.js", "if (a !== b && !done) run();\nconst msg = 'Saved to the list.';\n"))
res.append(("code operators are not read as exclamation marks", check(js_ok).returncode == 0))
streak = variant("streak", "index.html", "<p class=\"muted\">", "<p class=\"muted\">Your streak: 4 meetings. ")
res.append(("a streak in a tool app fails", check(streak, "--kind", "tool").returncode == 1))
res.append(("a streak in a study app passes", check(streak, "--kind", "study").returncode == 0))
face = variant("face", None, None, None, ("face.css", '@font-face {\n  font-family: "AppText";\n  src: url("fonts/text.woff2") format("woff2");\n}\n'))
res.append(("a bundled typeface declared in @font-face passes", check(face, "--kind", "study").returncode == 0))
hard = variant("hardfont", None, None, None, ("face.css", '.x { font-family: "AppText"; }\n'))
res.append(("a font named outside a variable still fails", check(hard, "--kind", "study").returncode == 1))
okmark = variant("okmark", "app.css", ".muted { color: var(--muted); font-size: 14px; }", ".axis { font-size: 11px; } /* design-ok: graph axis label */\n.muted { color: var(--muted); font-size: 14px; }")
r = check(okmark)
res.append(("a design-ok line is skipped and listed", r.returncode == 0 and "SKIP" in r.stdout and "graph axis label" in r.stdout))
res.append(("a bad kind is a usage error", check(GOOD, "--kind", "fancy").returncode == 2))

# 2. Phone screenshots and measures
node = shutil.which("node")
pwdir = os.environ.get("APP_PLAYWRIGHT_DIR", os.getcwd())


def screens(path, out, *a):
    return subprocess.run([node, SCREENS, "--url", "file://" + path.replace(os.sep, "/") + "/", "--routes", "index.html,settings.html", "--out", out, "--wait", "200", *a],
                          capture_output=True, text=True, timeout=600, cwd=pwdir)


if node and os.path.exists(SCREENS):
    o1 = os.path.join(T, "shots-good")
    r = screens(GOOD, o1)
    if r.returncode == 3:
        print("SKIP  phone screenshots: " + r.stdout.strip())
    else:
        res.append(("golden app passes on both phones in light and dark", r.returncode == 0))
        firsts = [f for f in os.listdir(o1) if f.endswith("first screen.png")] if os.path.isdir(o1) else []
        res.append(("eight first screenful shots and eight full page shots", len(firsts) == 8 and len([f for f in os.listdir(o1) if f.endswith("full.png")]) == 8))
        rep = json.load(open(os.path.join(o1, "report.json"))) if os.path.exists(os.path.join(o1, "report.json")) else {"shots": []}
        res.append(("report.json measures screenfuls, numbers, and actions", rep["shots"] and all({"screenfuls", "numbers_first_screen", "actions"} <= set(s) for s in rep["shots"])))
        sb = {
            "a tap target under 44": ("app.css", "min-height: 52px;", "min-height: 30px; height: 30px;", "tap targets"),
            "text under 13px on screen": ("app.css", ".muted { color: var(--muted); font-size: 14px; }", ".muted { color: var(--muted); font-size: 10px; }", "under 13px"),
            "a page wider than the phone": ("index.html", "<h1>Next meeting</h1>", '<h1>Next meeting</h1><div style="width:900px;height:4px"></div>', "wider"),
            "an emoji on screen": ("settings.html", "<h1>Settings</h1>", "<h1>Settings ⚙️</h1>", "emoji"),
            "an exclamation mark on screen": ("settings.html", "Your name shows on the hosting list.", "Your name shows on the hosting list!", "exclamation"),
        }
        for i, (label, (rel, old, new, word)) in enumerate(sb.items()):
            r = screens(variant(f"s{i}", rel, old, new), os.path.join(T, f"shots-s{i}"))
            res.append((f"{label} fails on screen", r.returncode == 1 and word in r.stdout.lower()))
        dense = variant("dense", "index.html", "<p class=\"big\">Thursday</p>", "<p class=\"big\">Thursday</p>" + "<div class=\"card\"><p>Dues 12, seats 30, books 4, votes 9</p></div>" * 6)
        r = screens(dense, os.path.join(T, "shots-dense"), "--before", os.path.join(o1, "report.json"))
        res.append(("a screen denser than before fails with --before", r.returncode == 1 and "denser than before" in r.stdout))
        r = screens(dense, os.path.join(T, "shots-dense2"), "--before", os.path.join(o1, "report.json"), "--allow-denser")
        res.append(("--allow-denser lets an asked for denser screen pass", r.returncode == 0))
        plain = variant("plain", "settings.html", '<a class="btn soft" href="index.html">Back to home</a>', '<a href="index.html" style="display:block;padding:14px 0">Back to home</a>')
        r = screens(plain, os.path.join(T, "shots-plain"))
        res.append(("an action shown as plain text is warned", "WARN" in r.stdout and "plain text" in r.stdout))
else:
    print("SKIP  phone screenshots: node or screens.mjs not found")

# 3. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: app-design\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/app-design.md", "reads the override"),
                    ("Reference/Exemplars/app-design/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"), ("CLAUDE.md", "reads the app's rules file"),
                    ("Tool app", "names the tool kind"), ("Study or game app", "names the study kind"), ("what is this buying us", "asks what each part buys"),
                    ("one home", "one home for each thing"), ("large filled button", "actions are filled buttons"), ("never folded", "no folded choice"),
                    ("light and dark", "light and dark"), ("44 by 44", "tap target size"), ("13px", "text size"), ("design_check.py", "runs the static gate"),
                    ("screens.mjs", "runs the screenshots"), ("--before", "compares with before"), ("NOT RUN", "says plainly when screens did not run"),
                    ("design-ok", "explains the skip marker"), ("Gotchas", "carries gotchas"), ("app-build", "points to the build loop"),
                    ("Scrolling never turns a card", "scroll never turns a card"), ("touch-action: pan-y", "names the touch setting"),
                    ("only these three", "scopes what changes by app kind"), ("No image available", "says when there is no picture")):
    res.append((label, need in txt))
res.append(("cites WCAG and Apple", "WCAG" in txt and "Apple" in txt))
res.append(("standard reference ships", os.path.exists(os.path.join(SK, "references", "standard.md"))))
res.append(("no em or en dashes in SKILL.md", "—" not in txt and "–" not in txt))
res.append(("SKILL.md under 500 lines", 0 < txt.count("\n") < 500))
cases = json.load(open(os.path.join(H, "app-design", "cases.json"), encoding="utf-8"))
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:app-design"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for nme, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {nme}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
