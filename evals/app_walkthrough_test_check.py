#!/usr/bin/env python3
"""Deterministic evals for app-walkthrough-test: the findings gate on a golden walkthrough and replay and their broken
variants, and the skill's wiring. Exit 0 = all pass."""
import copy, json, os, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "app-walkthrough-test")
GATE = os.path.join(SK, "scripts", "findings_check.py")
IN = os.path.join(H, "app-walkthrough-test", "inputs")
FIND, REPLAY = os.path.join(IN, "findings.json"), os.path.join(IN, "replay.json")
res = []
T = tempfile.mkdtemp()
shutil.copytree(os.path.join(IN, "_shots"), os.path.join(T, "_shots"))
golden = json.load(open(FIND, encoding="utf-8"))
gold_r = json.load(open(REPLAY, encoding="utf-8"))


def run(*a):
    if not os.path.exists(GATE):
        return subprocess.CompletedProcess([], 9, "findings_check.py missing", "")
    return subprocess.run([sys.executable, GATE, *a], capture_output=True, text=True, timeout=60)


def variant(name, fn, base=None):
    d = copy.deepcopy(base or golden)
    fn(d)
    p = os.path.join(T, name + ".json")
    json.dump(d, open(p, "w", encoding="utf-8"))
    return p


def f(d, fid):
    return next(x for x in d["findings"] if x["id"] == fid)


res.append(("golden walkthrough passes", run(FIND).returncode == 0))
r = run(FIND, "--table")
res.append(("--table lists fixes in rank order with needs", r.returncode == 0 and r.stdout.index("Reading list") < r.stdout.index("Home:") and "[database]" in r.stdout))
res.append(("golden replay passes against the earlier findings", run(REPLAY, "--prior", FIND).returncode == 0))
bad = {
    "no app version": (lambda d: d.pop("app_version"), "app_version"),
    "no not tested list": (lambda d: d.pop("not_tested"), "not_tested"),
    "an unknown check": (lambda d: d.update(check="vibe check"), "check is"),
    "a finding with no screen": (lambda d: f(d, "F2").update(screen=""), "no screen"),
    "a finding with no description": (lambda d: f(d, "F2").pop("what"), "no description"),
    "a grade outside A, B, C": (lambda d: f(d, "F2").update(grade="D"), "grade"),
    "a grade A finding with no picture": (lambda d: f(d, "F1").pop("picture"), "no picture"),
    "a picture not on disk": (lambda d: f(d, "F1").update(picture="_shots/missing.png"), "not on disk"),
    "a satisfaction score": (lambda d: f(d, "F2").update(score=7), "score"),
    "a rating in the text": (lambda d: f(d, "F2").update(what="The glancer rated the list 6/10."), "score or rating"),
    "a repeated fix rank": (lambda d: f(d, "F3").update(fix_rank=1), "repeats"),
    "a fix rank of zero": (lambda d: f(d, "F3").update(fix_rank=0), "positive"),
    "a repeated id": (lambda d: f(d, "F3").update(id="F2"), "twice"),
    "an unknown need": (lambda d: f(d, "F3").update(needs=["budget"]), "unknown need"),
    "simulated use with no seed": (lambda d: d.update(check="simulated use", cast=["cast/a.md"]), "seed"),
    "simulated use with no cast": (lambda d: d.update(check="simulated use", seed=11), "cast"),
}
for i, (label, (fn, word)) in enumerate(bad.items()):
    r = run(variant(f"b{i}", fn))
    res.append((f"{label} fails and is named", r.returncode == 1 and word in r.stdout.lower()))
res.append(("simulated use with seed and cast passes", run(variant("sim", lambda d: d.update(check="simulated use", seed=11, cast=["cast/a.md"]))).returncode == 0))
drop = variant("drop", lambda d: d["findings"].pop(2), gold_r)
r = run(drop, "--prior", FIND)
res.append(("a replay that drops an earlier finding fails", r.returncode == 1 and "F3" in r.stdout and "missing from the replay" in r.stdout))
nostat = variant("nostat", lambda d: f(d, "F2").pop("status"), gold_r)
res.append(("a replay finding with no status fails", run(nostat).returncode == 1))
res.append(("not JSON fails", (open(os.path.join(T, "x.json"), "w").write("{nope"), run(os.path.join(T, "x.json")).returncode)[1] == 1))
res.append(("a missing file is a usage error", run(os.path.join(T, "none.json")).returncode == 2))

txt = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: app-walkthrough-test\n")))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/app-walkthrough-test.md", "reads the override"),
                    ("CLAUDE.md", "reads the app's rules file"), ("INDEX.md", "searches INDEX.md"), ("review only", "review only"),
                    ("demo mode", "never the live app"), ("Page pass", "page pass"), ("Persona walkthrough", "persona walkthrough"),
                    ("Simulated use", "simulated use"), ("Play-through", "play-through"), ("Replay", "replay"), ("seed", "sealed seed"),
                    ("no-app twin", "no-app twin"), ("findings_check.py", "runs the findings gate"), ("--prior", "replay against prior"),
                    ("screens.mjs", "uses the phone shots"), ("usage", "says the usage cost"), ("save_product.py", "save gate"),
                    ("Never score satisfaction", "no invented ratings"), ("real touch scrolls", "tests swipes with real touches"), ("app-build", "fixes go through app-build")):
    res.append((label, need in txt))
res.append(("simulated use reference ships", os.path.exists(os.path.join(SK, "references", "simulated-use.md"))))
res.append(("no em or en dashes in SKILL.md", "—" not in txt and "–" not in txt))
res.append(("SKILL.md under 500 lines", 0 < txt.count("\n") < 500))
cases = json.load(open(os.path.join(H, "app-walkthrough-test", "cases.json"), encoding="utf-8"))
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:app-walkthrough-test"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for nme, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {nme}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
