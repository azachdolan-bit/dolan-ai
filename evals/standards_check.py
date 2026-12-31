#!/usr/bin/env python3
"""Standards wiring: STANDARDS.md carries thirteen numbered standards and a version line, every skill reads it,
the rules file template carries the same version and thirteen lines, start runs the disclaimer and version check,
the disclaimer is linked from the README, and no file in the chain carries a dash. Standard 9 (American spelling)
is checked across the plugin's own text.
Usage: python3 evals/standards_check.py"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "plugins", "dolan-ai")
fails, n = [], 0


def ok(cond, msg):
    global n
    n += 1
    if not cond:
        fails.append(msg)


def read(*parts):
    p = os.path.join(*parts)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else ""


std = read(P, "STANDARDS.md")
m = re.search(r"^Dolan AI standards: (\d+\.\d+\.\d+)$", std, re.M)
ok(m, "STANDARDS.md: no 'Dolan AI standards: x.y.z' line")
ver = m.group(1) if m else "?"
ok(len(re.findall(r"^\d+\. \*\*", std, re.M)) == 13, "STANDARDS.md: expected thirteen numbered standards")
ok("DISCLAIMER.md" in std and "Dolan AI disclaimer acknowledged:" in std, "STANDARDS.md: does not run the disclaimer check")
ok("archive the rules file first" in std, "STANDARDS.md: the disclaimer check does not archive the rules file before writing to it")

for f in sorted(glob.glob(os.path.join(P, "skills", "*", "SKILL.md"))):
    ok("../../STANDARDS.md" in read(f), f"{os.path.relpath(f, P)}: does not read STANDARDS.md")

tpl = read(P, "skills", "rules-file", "references", "template.md")
ok(re.search(rf"^- Dolan AI standards: {re.escape(ver)}$", tpl, re.M), f"template.md: standards line does not match STANDARDS.md {ver}")
ok("- struck: <number>" in read(P, "skills", "start", "SKILL.md"), "start: does not honor a struck standard")
ok("- Dolan AI disclaimer acknowledged:" in tpl, "template.md: no disclaimer acknowledgment line")
ok("Label assisted work:" in tpl, "template.md: no 'Label assisted work:' line (standard 13 reads it)")
ok(re.search(r"^Updated: ", tpl, re.M), "template.md: no Updated line")

# The debrief offer (decided 16 Dec 26): one shared rule in STANDARDS.md, one reminder line in each tool, never a hook
ok("## The debrief offer" in std and 'Say "debrief" if you\'d like me to capture what we learned.' in std, "STANDARDS.md: no debrief offer with its fixed line")
ok("once per chat" in std and "Never run it unasked" in std and "thanks, that's all" in std, "STANDARDS.md: the debrief offer is not once per chat, unasked, and at wrap up words")
OFFER = "End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`."
for f in sorted(glob.glob(os.path.join(P, "skills", "*", "SKILL.md"))):
    name = os.path.basename(os.path.dirname(f))
    has = OFFER in read(f)
    ok(has == (name not in ("debrief", "capture-lesson", "inspect")), f"{name}: debrief offer line {'present' if has else 'missing'}")
ok("Offer the debrief once per chat" in tpl, "template.md: the Lessons section does not carry the debrief offer")
ok(not os.path.exists(os.path.join(P, "hooks")), "plugin carries hooks, which run only in Claude Code")

dis = read(P, "DISCLAIMER.md")
ok(re.search(r"^Disclaimer version: \d+$", dis, re.M), "DISCLAIMER.md: no 'Disclaimer version: N' line")
ok(not re.search("[–—;]", dis), "DISCLAIMER.md: carries a dash or a semicolon")
ok("setup produces nothing until you acknowledge" in dis and "Installing or using Dolan AI means" not in dis, "DISCLAIMER.md: acceptance is not tied to the acknowledgment gate")
ok("section 8" in dis and "liable" in dis, "DISCLAIMER.md: the limit on liability is not in words")
ok("human resources" in dis and re.search(r"^Disclaimer version: [34]$", dis, re.M), "DISCLAIMER.md: version 3 names human resources advice (decided 01 Dec 26)")
ok(re.search(r"^Disclaimer version: 4$", dis, re.M) and "Department of War" in dis and "CUI" in dis and "does not write an award, a fitness report, or a counseling record for you" in dis,
   "DISCLAIMER.md: version 4 names the Department of War, CUI, and that the award, fitrep, and counseling tools coach (decided 16 Dec 26)")
short = dis.split("## The short version")[-1].split("\n## ")[0]
ok(short.count("\n- **") == 6 and all(w in short for w in ("Department of War", "no warranty", "liable", "accountable", "CUI", "human resources", "does not write them")),
   "DISCLAIMER.md: the short version does not carry its six points (decided 22 Dec 26)")
ok("Replace each name with a label" in dis, "DISCLAIMER.md: the label line implies automatic name stripping")
ok("You are accountable for the result" in dis and "You own the result" not in dis, "DISCLAIMER.md: the heading claims ownership the body denies")
ok("verify and own" not in read(ROOT, "README.md"), "README.md: summary claims ownership")
ok("plugins/dolan-ai/DISCLAIMER.md" in read(ROOT, "README.md"), "README.md: does not link the disclaimer")

start = read(P, "skills", "start", "SKILL.md")
ok(start, "start: SKILL.md missing")
ok("../../DISCLAIMER.md" in start, "start: does not show DISCLAIMER.md first")
ok("Standards check" in start, "start: no standards check")

pj = read(P, ".claude-plugin", "plugin.json")
pv = re.search(r'"version":\s*"([^"]+)"', pj)
pv = pv.group(1) if pv else "0.0.0"
ok(m and tuple(map(int, ver.split("."))) <= tuple(map(int, pv.split("."))), f"STANDARDS.md {ver} is newer than plugin.json {pv}")
for f in (os.path.join(P, "STANDARDS.md"), os.path.join(P, "skills", "rules-file", "references", "template.md")):
    ok(not re.search("[–—]", read(f)), f"{os.path.relpath(f, P)}: carries an em or en dash")

dash_hits = [os.path.relpath(f, ROOT) for f in glob.glob(os.path.join(P, "**", "*.md"), recursive=True) if re.search("[\u2013\u2014]", read(f))]
ok(not dash_hits, f"em or en dash in the plugin's own text: {dash_hits}")

BRITISH = ["manoeuvre", "organisation", "organise", "centre", "colour", "labelled", "metre", "kilometre", "analysed",
           "analysing", "defence", "recognise", "catalogue", "cancelled", "favour", "behaviour", "programme", "licence", "practise",
           "honour", "modelled", "travelled", "summarise", "prioritise", "apologise"]
hits = []
for f in sorted(glob.glob(os.path.join(P, "**", "*.md"), recursive=True) + glob.glob(os.path.join(P, "**", "*.py"), recursive=True)
                + glob.glob(os.path.join(ROOT, "evals", "**", "*.md"), recursive=True) + glob.glob(os.path.join(ROOT, "*.md"))):
    if os.path.basename(f) == "LICENSE":
        continue
    for ln in read(f).lower().splitlines():
        if ln.lstrip().startswith(">"):
            continue   # a block quote reproduces its source verbatim
        ln = re.sub(r"https?://\S+", "", ln)  # a web address is spelled as its owner spells it
        if os.path.basename(f) == "rules.md":
            ln = re.sub(r'"[^"]*"', "", ln)  # a rules file quotes its sources word for word, their spelling included
        for w in BRITISH:
            for mm in re.finditer(r"(?<![a-z])" + w + r"[a-z]*", ln):
                hits.append(f"{os.path.relpath(f, ROOT)}: {mm.group(0)}")
ok(not hits, "British spelling (standard 9):\n    " + "\n    ".join(hits[:40]))

print(f"STANDARDS CHECK: {n} items")
for f in fails:
    print("  FAIL ", f)
print(f"-> {n - len(fails)} of {n} pass")
sys.exit(1 if fails else 0)
