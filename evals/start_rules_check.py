#!/usr/bin/env python3
"""Static evals for the rules file (part of start since 0.9.0): the template, the filled example, and the interview. Exit 0 = all pass."""
import os, re, sys

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "start")
res = []


def rd(*p):
    f = os.path.join(R, *p)
    return open(f, encoding="utf-8").read() if os.path.exists(f) else ""


tpl, ex, sk = rd("references", "rules-template.md"), rd("references", "rules-example.md"), rd("references", "rules-file.md")
heads = lambda t: [re.sub(r"\s*\(.*", "", h).strip() for h in re.findall(r"^## (.+)$", t, re.M)]
res.append(("template order: Security first, the user's own sections, Folder discipline and Dolan AI last", heads(tpl)[0] == "Security" and heads(tpl)[-2:] == ["Folder discipline", "Dolan AI"]))
res.append(("example exists", bool(ex)))
res.append(("example carries the template's sections in order", heads(ex) == heads(tpl)))
res.append(("example is filled, not the template", "[" not in "".join(l for l in ex.splitlines() if l.startswith("- ") and "standards" not in l.lower() and "Folder" not in l and "python" not in l)))
def sec(t, name):
    m = re.search(r"^## " + re.escape(name) + r".*?(?=^## |\Z)", t, re.M | re.S)
    return m.group(0) if m else None
res.append(("example standards and folder blocks match the template", bool(ex) and all(sec(ex, n) and re.sub(r"(?m)^- Modules.*$", "", sec(ex, n)) == re.sub(r"(?m)^- Modules.*$", "", sec(tpl, n)) for n in ("Folder discipline", "Dolan AI"))))
res.append(("example Updated line is filled", bool(re.search(r"^Updated: \d{1,2} [A-Z][a-z]{2} \d{2}$", ex, re.M))))
# 22 Dec 26: the blind test found the file half standard text and the interview 15 questions (62 to 89).
res.append(("template and example under 60 lines", 0 < len(tpl.splitlines()) < 60 and 0 < len(ex.splitlines()) < 60))
res.append(("skill is one page: 70 lines or fewer", 0 < len(sk.splitlines()) <= 70))
res.append(("ten questions or fewer, in two messages", "Two messages" in sk and 5 <= len(re.findall(r"^\d+\. .*\?", sk, re.M)) <= 10))
res.append(("skill keeps Security first and Folder discipline last", "Security stays first and is never softened" in sk and "Folder discipline and the Dolan AI section stay last" in sk))
res.append(("skill shows the whole file before saving", "Show the whole file in the chat" in sk))
res.append(("the disclaimer line is written only when it was shown and accepted", "only when the disclaimer was shown in setup" in sk))
res.append(("a maybe is not a yes, and a code stays out", "is not a yes" in sk and "A password, a code" in sk))
res.append(("warns on weekly work that could be CUI", "could be CUI" in sk))
res.append(("skill never infers a skipped field", "Never fill a skipped field" in sk))
res.append(("skill asks the AI policy and label", "policy on AI tools" in sk and "carry a line that says so" in sk and "Label assisted work:" in tpl))
res.append(("skill changes the Updated date on every edit", "change the Updated date" in sk))
res.append(("skill shows the old and new line on update", "show the old line and the new one" in sk))
_mods = ["learn", "check", "write", "run my folder", "build", "build apps", "military writing"]
res.append(("the skill and the template name every module: " + ", ".join(_mods), all(re.search(r"\b" + m + r" \(", sk) for m in _mods) and all(m in re.search(r"Modules I need: \[(.+?)\]", tpl).group(1).split(" | ") for m in _mods)))
res.append(("start sends a rules file request straight to it, with no tour", "read `references/rules-file.md` and do that alone" in rd("SKILL.md")))
res.append(("skill archives the rules file before any edit", "Before any edit to the rules file" in sk and "_archive" in sk))

# Block 0 defect: the archive copy is always named with a (DD Mon YY) date, whatever the Updated line holds.
import shutil, subprocess, tempfile, time
AR = os.path.join(R, "scripts", "archive_rules.py")
st = open(os.path.join(R, "..", "start", "SKILL.md"), encoding="utf-8").read()
res.append(("archive_rules.py exists", os.path.exists(AR)))
for name, s in (("the rules file step", sk), ("start", st)):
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
