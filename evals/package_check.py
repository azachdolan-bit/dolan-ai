#!/usr/bin/env python3
"""Build the package and check it from the outside: unzip it to a fresh folder and run the install checks there,
so the test is what the installer receives, not the repo. Exit 0 = the built file would install."""
import glob, json, os, re, shutil, subprocess, sys, tempfile, zipfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = []
r = subprocess.run(["bash", os.path.join(ROOT, "scripts", "package.sh")], capture_output=True, text=True)
res.append(("package builds", r.returncode == 0))
pk = os.path.join(ROOT, "dist", "dolan-ai.plugin")
if r.returncode == 0 and os.path.exists(pk):
    t = tempfile.mkdtemp()
    with zipfile.ZipFile(pk) as z:
        names = z.namelist()
        z.extractall(t)
    res.append(("manifest at .claude-plugin/plugin.json", ".claude-plugin/plugin.json" in names))
    pj = json.load(open(os.path.join(t, ".claude-plugin", "plugin.json")))
    res.append(("manifest names dolan-ai, Dolan AI", pj.get("name") == "dolan-ai" and pj.get("displayName") == "Dolan AI"))
    res.append(("no bin, no evals, no CLAUDE.md in the package", not any(n.startswith(("bin/", "evals/")) or n == "CLAUDE.md" for n in names)))
    for f in ("LICENSE", "DISCLAIMER.md", "STANDARDS.md"):
        res.append((f"{f} ships", f in names))
    bad = []
    for f in glob.glob(os.path.join(t, "skills", "*", "SKILL.md")) + glob.glob(os.path.join(t, "agents", "*.md")):
        m = re.match(r"^---\n(.*?)\n---\n", open(f, encoding="utf-8").read(), re.S)
        try:
            fm = yaml.safe_load(m.group(1)) if m else None
            if not fm or not fm.get("name") or not fm.get("description"):
                bad.append(os.path.relpath(f, t))
        except Exception:
            bad.append(os.path.relpath(f, t))
    res.append((f"every skill and agent frontmatter parses in the built file ({len(glob.glob(os.path.join(t, 'skills', '*', 'SKILL.md')))} skills, {len(glob.glob(os.path.join(t, 'agents', '*.md')))} agents)", not bad))
    cli = shutil.which("claude")
    if cli:
        v = subprocess.run([cli, "plugin", "validate", "--strict", t], capture_output=True, text=True)
        out = v.stdout + v.stderr
        if "only `claude -p" not in out:
            res.append(("claude plugin validate --strict on the unzipped package", v.returncode == 0 and "Validation passed" in out))
    shutil.rmtree(t)
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
