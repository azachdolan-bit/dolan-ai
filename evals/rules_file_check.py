#!/usr/bin/env python3
"""Static evals for rules-file: the template, the filled example, and the interview. Exit 0 = all pass."""
import os, re, sys

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "rules-file")
res = []


def rd(*p):
    f = os.path.join(R, *p)
    return open(f, encoding="utf-8").read() if os.path.exists(f) else ""


tpl, ex, sk = rd("references", "template.md"), rd("references", "example.md"), rd("SKILL.md")
heads = lambda t: [re.sub(r"\s*\(.*", "", h).strip() for h in re.findall(r"^## (.+)$", t, re.M)]
res.append(("template order: Security, standards, Folder discipline", heads(tpl)[:3] == ["Security", "Dolan AI standards", "Folder discipline"]))
res.append(("example exists", bool(ex)))
res.append(("example carries the template's sections in order", heads(ex) == heads(tpl)))
res.append(("example is filled, not the template", "[" not in "".join(l for l in ex.splitlines() if l.startswith("- ") and "standards" not in l.lower() and "Folder" not in l and "python" not in l)))
def sec(t, name):
    m = re.search(r"^## " + re.escape(name) + r".*?(?=^## |\Z)", t, re.M | re.S)
    return m.group(0) if m else None
res.append(("example standards and folder blocks match the template", bool(ex) and all(sec(ex, n) == sec(tpl, n) and sec(tpl, n) for n in ("Dolan AI standards", "Folder discipline"))))
res.append(("example canary is filled", bool(re.search(r"Rules \d{1,2} [A-Z][a-z]{2} \d{2}, Dolan AI \d+\.\d+\.\d+, read from ", ex))))
res.append(("template under 150 lines", len(tpl.splitlines()) < 150))
res.append(("skill offers three depths", all(d in sk for d in ("**Light**", "**Standard**", "**Full**"))))
res.append(("skill writes Folder discipline third", "Folder discipline block comes third" in sk))
res.append(("skill never infers a skipped field", "Never fill a skipped field" in sk))
res.append(("skill asks the AI policy and label", "AI policy" in sk and "Label assisted work" in sk))
res.append(("skill bumps the canary on every edit", "Canary" in sk and "bumps" in sk))
res.append(("skill shows a diff on update", "Show the diff" in sk))
res.append(("the plugin version comes from plugin.json, not STANDARDS.md", "plugin version from `STANDARDS.md`" not in sk and ".claude-plugin/plugin.json" in sk))
_st = open(os.path.join(R, "..", "start", "SKILL.md"), encoding="utf-8").read()
_mods = re.findall(r"^\| [^|]+ \| ([a-z ]+) \| ", _st, re.M)
res.append(("question 4 and the template offer every module start offers: " + ", ".join(_mods), len(_mods) >= 6 and all(re.search(r"\b" + m + r" \(", sk) for m in _mods) and all(m in re.search(r"^## Modules.*?\n- \[(.+?)\]", tpl, re.M | re.S).group(1).split(" | ") for m in _mods)))
res.append(("skill reads the standards", "../../STANDARDS.md" in sk))
res.append(("skill archives the rules file before any edit", "Before any edit to the rules file" in sk and "_archive" in sk))

# Block 0 defect: the archive copy is always named with a (DD Mon YY) date, whatever the Updated line holds.
import shutil, subprocess, tempfile, time
AR = os.path.join(R, "scripts", "archive_rules.py")
st = open(os.path.join(R, "..", "start", "SKILL.md"), encoding="utf-8").read()
res.append(("archive_rules.py exists", os.path.exists(AR)))
for name, s in (("rules-file", sk), ("start", st)):
    res.append((f"{name} archives through archive_rules.py, never a hand named copy", "archive_rules.py" in s and "<its Updated date>" not in s))


def arch(updated_line, mtime=None):
    t = tempfile.mkdtemp()
    f = os.path.join(t, "CLAUDE.md")
    open(f, "w", encoding="utf-8").write(f"# CLAUDE.md\n\n{updated_line}\n\n## Security\n- x\n")
    if mtime:
        os.utime(f, (mtime, mtime))
    r = subprocess.run([sys.executable, AR, f], capture_output=True, text=True)
    out = sorted(os.listdir(os.path.join(t, "_archive"))) if os.path.isdir(os.path.join(t, "_archive")) else []
    again = subprocess.run([sys.executable, AR, f], capture_output=True, text=True)
    out2 = sorted(os.listdir(os.path.join(t, "_archive"))) if out else []
    shutil.rmtree(t)
    return r.returncode, out, again.returncode, out2


if os.path.exists(AR):
    cases = [("Depth: Light   Updated: 2026-11-29", "CLAUDE (rules 29 Nov 26).md"),
             ("Depth: Light   Updated: 29 Nov 26", "CLAUDE (rules 29 Nov 26).md"),
             ("Depth: Light   Updated: 3 Dec 2026", "CLAUDE (rules 03 Dec 26).md"),
             ("Depth: Light   Updated: November 29, 2026", "CLAUDE (rules 29 Nov 26).md"),
             ("Depth: Light   Updated: 11/29/2026", "CLAUDE (rules 29 Nov 26).md")]
    for line, want in cases:
        rc, out, _, _ = arch(line)
        res.append((f"archive name from '{line.split('Updated: ')[1]}' is {want}", rc == 0 and out == [want]))
    mt = time.mktime((2026, 10, 5, 12, 0, 0, 0, 0, -1))
    rc, out, _, _ = arch("Depth: Light", mtime=mt)
    res.append(("no Updated line: the file's modified date, as DD Mon YY", rc == 0 and out == ["CLAUDE (rules 05 Oct 26).md"]))
    rc, out, rc2, out2 = arch("Depth: Light   Updated: 29 Nov 26")
    res.append(("same day, same content: no second copy", rc2 == 0 and out2 == out))
    res.append(("every archive name passes the folder check date form", all(re.fullmatch(r"CLAUDE \(rules \d{2} [A-Z][a-z]{2} \d{2}\)\.md", n) for n in out)))
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
