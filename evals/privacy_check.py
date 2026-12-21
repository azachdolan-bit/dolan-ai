#!/usr/bin/env python3
"""Deterministic evals for privacy-check: the name substitution script and the file name scan. Exit 0 = all pass."""
import os, re, shutil, subprocess, sys, tempfile, zipfile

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
    sids = set(re.findall(r'\*\*\[([A-Z0-9]+-\d+)\]\*\*', open(os.path.join(S, "references", "sources.md"), encoding="utf-8").read())) if os.path.exists(os.path.join(S, "references", "sources.md")) else set()
    flagged = [ln for ln in out.split("## Green", 1)[0].splitlines() if ln.startswith("- ") and ln != "- none"]
    tags = [re.search(r"\[([A-Z0-9]+-\d+)\]$", ln) for ln in flagged]
    res.append(("marine folder: every Red and Yellow reason ends with a source ID that exists", flagged and all(t and t.group(1) in sids for t in tags)))

else:
    res.append(("folder_scan.py exists", False))

# The Marine card: three tiers, each line traced to a quoted source, and a spillage path.
card = os.path.join(S, "references", "marine-card.md")
srcf = os.path.join(S, "references", "sources.md")
ctxt = open(card, encoding="utf-8").read() if os.path.exists(card) else ""
stxt = open(srcf, encoding="utf-8").read() if os.path.exists(srcf) else ""
res.append(("marine card exists", bool(ctxt)))
res.append(("sources file exists", bool(stxt)))
for tier in ("Never in a personal account", "GenAI.mil only", "Fine here"):
    res.append((f"marine card tier: {tier}", f"**{tier}" in ctxt))
for cite in ("MARADMIN 018/26", "NAVMC 5239.1", "DoDI 5200.48", "MCO 3070.2A", "MARADMIN 194/25", "32 CFR 2002.4",
             "32 CFR 2001.48", "NIST SP 800-122", "DoDI 5230.24"):
    res.append((f"sources cite {cite}", cite in stxt))
# Every source: an ID, a document line with a paragraph, and an exact quote in quotation marks on the next line.
entries = dict(re.findall(r'\*\*\[([A-Z0-9]+-\d+)\]\*\* .*\n> "(.+)"\n', stxt))
ids_declared = re.findall(r"\*\*\[([A-Z0-9]+-\d+)\]\*\*", stxt)
res.append(("every source ID carries a quote in quotation marks", ids_declared and set(ids_declared) == set(entries)))
res.append(("GENAI-1 quotes GenAI.mil's limits", "is not approved for handling Personally Identifiable Information" in entries.get("GENAI-1", "")))
res.append(("CLASS-2 quotes the duty to report", "shall immediately report" in entries.get("CLASS-2", "")))
res.append(("CUI-1 quotes the definition of CUI", entries.get("CUI-1", "").startswith("Controlled Unclassified Information (CUI) is information")))
# Every line of the never and fine tiers names at least one source, and every named source exists.
tiers = ctxt.split("**Never in a personal account.**", 1)[-1].split("When unsure", 1)[0]
lines = [ln for ln in tiers.splitlines() if ln.startswith("- ") and "made up scenario" not in ln and "General questions" not in ln]
unsourced = [ln[:60] for ln in lines if not re.search(r"\[[A-Z0-9]+-\d+\]", ln)]
res.append(("every tier line names a source", lines and not unsourced))
named = set(re.findall(r"\[([A-Z0-9]+-\d+)\]", ctxt))
res.append(("every source the card names exists", named and named <= set(entries)))
res.append(("marine card: spillage goes to the security manager, never repeated",
            "security manager" in ctxt and "Do not repeat" in ctxt and "[CLASS-2]" in ctxt))
res.append(("marine card: on a spill, delete nothing until the security manager directs containment",
            "Do not delete the chat or the file" in ctxt and "directs containment" in ctxt))
res.append(("marine card: the command's stricter policy wins", "stricter" in ctxt))
res.append(("marine card: CUI already pasted goes to the security manager, quoting CUI-6", "CUI already pasted" in ctxt and "[CUI-6]" in ctxt))
res.append(("marine card: never claims pasted material was not read", "do not claim it was not read" in ctxt))

sk = os.path.join(S, "SKILL.md")
txt = open(sk, encoding="utf-8").read() if os.path.exists(sk) else ""
res.append(("skill cites its standard", "NIST SP 800-122" in txt))
res.append(("skill reads the rules file policy line", "AI policy" in txt and "not recorded" in txt))
res.append(("skill loads the Marine card for service material", "references/marine-card.md" in txt))
flag = txt.split("## How to flag", 1)[-1].split("\n## ", 1)[0] if "## How to flag" in txt else ""
res.append(("how to flag: what stops, the source, its exact words, why this matches",
            all(p in flag for p in ("**What stops.**", "**The source.**", "**Its exact words.**", "**Why this matches.**"))))
res.append(("how to flag: never a quote from memory, never repeat the detail", "never a quote from memory" in flag and "never the detail itself" in flag))
civil = txt.split("## The card", 1)[-1].split("## How to flag", 1)[0]
res.append(("civilian card: Yellow and Red name their sources", "**Yellow: strip and go.** [PII-1]" in civil and "**Red: stop.** [STD-13]" in civil))
shutil.rmtree(t)
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
