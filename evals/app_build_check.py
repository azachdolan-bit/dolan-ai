#!/usr/bin/env python3
"""Deterministic evals for app-build: the repository gate (rules file, secrets, install fields, offline, build sources
kept out of the deploy, tests), the live check (LIVE, NOT LIVE, NOT RUN), and the skill's wiring.
Secret shaped strings are assembled at run time so no fixture carries one. Exit 0 = all pass."""
import json, os, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "app-build")
REPO, LIVE = (os.path.join(SK, "scripts", n) for n in ("repo_check.py", "live_check.py"))
GOOD = os.path.join(H, "app-build", "inputs", "good-app")
res = []


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, f"{os.path.basename(script)} missing", "")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=120)


T = tempfile.mkdtemp()


def variant(name, fn):
    d = os.path.join(T, name)
    shutil.copytree(GOOD, d)
    fn(d)
    return d


def w(d, rel, text):
    p = os.path.join(d, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)


def edit(d, rel, old, new):
    p = os.path.join(d, rel)
    t = open(p, encoding="utf-8").read()
    assert old in t, (rel, old)
    open(p, "w", encoding="utf-8").write(t.replace(old, new))


# 1. The repository gate
r = run(REPO, GOOD)
res.append(("golden app passes the repository gate", r.returncode == 0))
r = run(REPO, GOOD, "--json")
try:
    res.append(("--json reports pass and fail lists", set(json.loads(r.stdout)) == {"pass", "fail"}))
except ValueError:
    res.append(("--json reports pass and fail lists", False))

secret = "sk_" + "live_" + "4eC39HqLyjWDarjtT1zdp7dc"
bad = {
    "no rules file": (lambda d: os.remove(os.path.join(d, "CLAUDE.md")), "claude.md"),
    "a rules file without Never": (lambda d: edit(d, "CLAUDE.md", "## Never", "## Notes"), "never"),
    "a rules file without Before saying done": (lambda d: edit(d, "CLAUDE.md", "## Before saying done", "## Later"), "before saying done"),
    "a secret in a browser variable": (lambda d: w(d, "config.js", "const k = process.env.NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY;\n"), "browser"),
    "a committed env file with a value": (lambda d: w(d, ".env.local", "DATABASE_URL=postgres://example\n"), ".env.local"),
    "a live payment secret in a file": (lambda d: w(d, "pay.js", f"const key = '{secret}';\n"), "payment"),
    "a manifest with no 512 icon": (lambda d: edit(d, "manifest.webmanifest", '"512x512"', '"256x256"'), "512"),
    "a manifest whose display is browser": (lambda d: edit(d, "manifest.webmanifest", '"standalone"', '"browser"'), "display"),
    "a manifest with no start_url": (lambda d: edit(d, "manifest.webmanifest", '"start_url": "./", ', ""), "start_url"),
    "a manifest that prefers a store app": (lambda d: edit(d, "manifest.webmanifest", '"display"', '"prefer_related_applications": true, "display"'), "prefer_related"),
    "an installable app with no manifest": (lambda d: os.remove(os.path.join(d, "manifest.webmanifest")), "manifest"),
    "an installable app with no service worker": (lambda d: os.remove(os.path.join(d, "sw.js")), "sw.js"),
    "a cache name with no version": (lambda d: edit(d, "sw.js", '"shelf-2026-12-02-a"', '"shelf"'), "cache"),
    "build sources shipped in the deploy": (lambda d: os.remove(os.path.join(d, ".vercelignore")), "vercelignore"),
    "no tests": (lambda d: shutil.rmtree(os.path.join(d, "source", "tests")), "tests"),
}
for i, (label, (fn, word)) in enumerate(bad.items()):
    r = run(REPO, variant(f"v{i}", fn))
    res.append((f"{label} fails and is named", r.returncode == 1 and word in r.stdout.lower()))
ok_env = variant("envex", lambda d: w(d, ".env.example", "DATABASE_URL=\nAPI_KEY=put-yours-here\n"))
res.append(("an .env.example passes", run(REPO, ok_env).returncode == 0))
nm = variant("nodemods", lambda d: w(d, "node_modules/x/index.js", f"const k='{secret}'\n"))
res.append(("node_modules is not scanned", run(REPO, nm).returncode == 0))
res.append(("a missing folder is a usage error", run(REPO, os.path.join(T, "nope")).returncode == 2))

# 2. The live check
url = "file://" + GOOD.replace(os.sep, "/") + "/"
r = run(LIVE, url, "--expect", "shelf-2026-12-02-a")
res.append(("the served cache id reads LIVE", r.returncode == 0 and r.stdout.startswith("LIVE")))
r = run(LIVE, url, "--expect", "shelf-2026-12-09-b")
res.append(("a cache id not served reads NOT LIVE", r.returncode == 1 and r.stdout.startswith("NOT LIVE")))
r = run(LIVE, "http://127.0.0.1:9/", "--expect", "x")
res.append(("an address that cannot be reached reads NOT RUN", r.returncode == 3 and "NOT RUN" in r.stdout))

# 3. Wiring
txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: app-build\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/app-build.md", "reads the override"),
                    ("How I want app work done", "reads the rules file's app section"), ("CLAUDE.md", "reads the app's rules file"),
                    ("INDEX.md", "searches INDEX.md"), ("AI policy", "AI policy line"), ("Research before building", "researches first"),
                    ("decision", "choices go to the user"), ("exact case the user reported", "tests the reported case"),
                    ("Merge only at the user's word", "merge gate"), ("live database", "database gate"), ("AI over personal data", "AI gate"),
                    ("A merge is not a deploy", "merge is not a deploy"), ("repo_check.py", "runs the repository gate"),
                    ("live_check.py", "runs the live check"), ("demo mode", "demo mode first"), ("never lost", "data never lost"),
                    ("cache id", "fresh cache id"), ("app-design", "hands design to app-design"), ("app-walkthrough-test", "hands testing on"),
                    ("close and reopen", "tells the user to reopen"),
                    ("ask once per pull request", "one choice per pull request"), ("Say when the build started", "says when the build started"),
                    ("Find every copy", "fixes every copy of shared code"), ("waves of four to six", "paces helpers"),
                    ("A personal detail sent to an outside service", "asks before personal details go out"), ("`study-app`", "sends study apps to study-app"),
                    ("make the build fail if it is missing again", "guards what went missing once")):
    res.append((label, need in txt))
for ref in ("setups.md", "shipping.md"):
    res.append((f"reference {ref} ships", os.path.exists(os.path.join(SK, "references", ref))))
sh = open(os.path.join(SK, "references", "shipping.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "references", "shipping.md")) else ""
res.append(("shipping carries the install text for both phones", "Add to Home Screen" in sh and "Android" in sh))
res.append(("shipping dates its host limits", "as last checked" in sh.lower() and "Read 14 Dec 26" in sh))
res.append(("no em or en dashes in SKILL.md", "—" not in txt and "–" not in txt))
res.append(("SKILL.md under 500 lines", 0 < txt.count("\n") < 500))
cases = json.load(open(os.path.join(H, "app-build", "cases.json"), encoding="utf-8"))
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:app-build"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for nme, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {nme}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
