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

    # A Marine's working folder: classification, CUI, OPSEC, and a Marine's records are Red by name.
    shutil.rmtree(d); os.makedirs(d)
    marine = {"red": {"CONOP Exercise Steel Rain.pptx": "OPSEC", "OPORD 2-27.docx": "OPSEC",
                      "Recall roster Dec.xlsx": "OPSEC", "Deployment schedule FY27.xlsx": "OPSEC",
                      "NJP package draft.pdf": "record", "SRB scan.pdf": "record", "CUI training plan.docx": "CUI",
                      "SECRET brief slides.pptx": "classification", "PHA results.pdf": "health"},
              "yellow": {"Platoon roster.xlsx": "", "Fitrep notes Q3.md": "", "Field exercise photo.jpg": "location"},
              "green": {"MCO 1610.7B.pdf": ""}}
    for v in marine.values():
        for n in v:
            open(os.path.join(d, n), "w").write("x")
    r = run(SCAN, d)
    out = r.stdout
    red = section("## Red")
    res.append(("marine folder: Red by name", r.returncode == 1 and all(n in red for n in marine["red"])))
    res.append(("marine folder: Yellow by name", all(n in section("## Yellow") for n in marine["yellow"])))
    res.append(("marine folder: a published order is Green", all(n in section("## Green") for n in marine["green"])))
    reasons = {ln.split(": ", 1)[0][2:]: ln.split(": ", 1)[-1] for ln in out.splitlines() if ln.startswith("- ")}
    res.append(("marine folder: each reason names its category",
                all(w.lower() in reasons.get(n, "").lower() for t in ("red", "yellow") for n, w in marine[t].items() if w)))
    res.append(("marine folder: scan still opens nothing", "opened 0 files" in out))

else:
    res.append(("folder_scan.py exists", False))

# The Marine card: three tiers, each traced to the order that sets it, and a spillage path.
card = os.path.join(S, "references", "marine-card.md")
ctxt = open(card, encoding="utf-8").read() if os.path.exists(card) else ""
res.append(("marine card exists", bool(ctxt)))
for tier in ("Never in a personal account", "GenAI.mil only", "Fine here"):
    res.append((f"marine card tier: {tier}", f"**{tier}" in ctxt))
for cite in ("MARADMIN 018/26", "NAVMC 5239.1", "DoDI 5200.48", "MCO 3070.2A", "MARADMIN 194/25"):
    res.append((f"marine card cites {cite}", cite in ctxt))
res.append(("marine card: GenAI.mil is not for PII, PHI, or classified", "not approved for PII, PHI, or classified" in ctxt))
res.append(("marine card: spillage goes to the security manager, never repeated",
            "security manager" in ctxt and "Do not repeat" in ctxt))
res.append(("marine card: on a spill, delete nothing until the security manager directs containment",
            "Do not delete the chat or the file" in ctxt and "directs containment" in ctxt))
res.append(("marine card: the command's stricter policy wins", "stricter" in ctxt))

sk = os.path.join(S, "SKILL.md")
txt = open(sk, encoding="utf-8").read() if os.path.exists(sk) else ""
res.append(("skill cites its standard", "NIST SP 800-122" in txt))
res.append(("skill reads the rules file policy line", "AI policy" in txt and "not recorded" in txt))
res.append(("skill loads the Marine card for service material", "references/marine-card.md" in txt))
shutil.rmtree(t)
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
