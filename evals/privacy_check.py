#!/usr/bin/env python3
"""Deterministic evals for privacy-check: the name substitution script and the file name scan. Exit 0 = all pass."""
import os, shutil, subprocess, sys, tempfile, zipfile

H = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "privacy-check")
SUB, SCAN = os.path.join(S, "scripts", "substitute.py"), os.path.join(S, "scripts", "folder_scan.py")
res = []


def run(*a, **kw):
    return subprocess.run([sys.executable, *a], capture_output=True, text=True, **kw)


t = tempfile.mkdtemp()
if os.path.exists(SUB):
    open(f"{t}/c.txt", "w").write("FOR <PERSON_CAPS>. <LAST>'S IDEA. <PERSON> led the book drive.")
    r = run(SUB, f"{t}/c.txt", "--out", f"{t}/n.txt", input="Ana M. Reyes\n")
    res.append(("substitute text", r.returncode == 0 and open(f"{t}/n.txt").read() == "FOR ANA M. REYES. Reyes'S IDEA. Ana M. Reyes led the book drive." and "<PERSON>" in open(f"{t}/c.txt").read()))
    with zipfile.ZipFile(f"{t}/l.docx", "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("word/document.xml", "<w:document><w:body><w:p><w:r><w:t>Thank you, &lt;PERSON&gt;, for the book drive.</w:t></w:r></w:p></w:body></w:document>")
    with zipfile.ZipFile(f"{t}/l.docx", "a") as z:
        z.writestr("docProps/core.xml", "<cp:coreProperties><dc:title>Thanks to &lt;PERSON&gt;</dc:title></cp:coreProperties>")
    r = run(SUB, f"{t}/l.docx", "--out", f"{t}/ln.docx", input="Ana M. Reyes\n")
    x = zipfile.ZipFile(f"{t}/ln.docx").read("word/document.xml").decode()
    o = zipfile.ZipFile(f"{t}/l.docx").read("word/document.xml").decode()
    res.append(("substitute docx", r.returncode == 0 and "Ana M. Reyes" in x and "PERSON" not in x and "PERSON" in o))
    res.append(("substitute docx title in docProps", "PERSON" not in zipfile.ZipFile(f"{t}/ln.docx").read("docProps/core.xml").decode()))
    open(f"{t}/f.txt", "w").write("Dear <FIRST>, thank you. <PERSON> covered three shifts.")
    r = run(SUB, f"{t}/f.txt", "--out", f"{t}/fn.txt", input="Ana Van Dyke\n")
    res.append(("<FIRST> fills the first name", r.returncode == 0 and open(f"{t}/fn.txt").read() == "Dear Ana, thank you. Ana Van Dyke covered three shifts."))
    open(f"{t}/g.txt", "w").write("Ms. <LAST> led it.")
    r = run(SUB, f"{t}/g.txt", "--label", "<LAST>", "--out", f"{t}/gn.txt", input="Van Dyke\n")
    res.append(("a label's own key wins over the surname form", r.returncode == 0 and open(f"{t}/gn.txt").read() == "Ms. Van Dyke led it."))
    r = run(SUB, f"{t}/c.txt", "--out", f"{t}/e.txt", input="\n")
    res.append(("no name, nothing written", r.returncode != 0 and not os.path.exists(f"{t}/e.txt")))
else:
    res.append(("substitute.py exists", False))

if os.path.exists(SCAN):
    d = f"{t}/folder"
    os.makedirs(d)
    names = {"red": ["passwords export.csv", "Payroll 2026.xlsx", "Client contract (NDA).pdf"],
             "yellow": ["Team roster.xlsx", "Reference letter for Jordan Lee.docx"],
             "green": ["Banana bread recipe.md", "Lecture 4 notes.md"]}
    for v in names.values():
        for n in v:
            open(os.path.join(d, n), "w").write("x")
    r = run(SCAN, d)
    out = r.stdout
    def section(h):
        s = out.split(h, 1)[1] if h in out else ""
        return s.split("\n## ", 1)[0]
    res.append(("scan exits 1 when anything is red", r.returncode == 1))
    res.append(("red files listed red", all(n in section("## Red") for n in names["red"])))
    res.append(("yellow files listed yellow", all(n in section("## Yellow") for n in names["yellow"])))
    res.append(("green files listed green", all(n in section("## Green") for n in names["green"])))
    res.append(("scan reads names only", "opened 0 files" in out))
    shutil.rmtree(d); os.makedirs(d); open(os.path.join(d, "notes.md"), "w").write("x")
    res.append(("clean folder exits 0", run(SCAN, d).returncode == 0))
else:
    res.append(("folder_scan.py exists", False))

sk = os.path.join(S, "SKILL.md")
txt = open(sk, encoding="utf-8").read() if os.path.exists(sk) else ""
res.append(("skill cites its standard", "NIST SP 800-122" in txt))
res.append(("skill reads the rules file policy line", "AI policy" in txt and "not recorded" in txt))
shutil.rmtree(t)
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
