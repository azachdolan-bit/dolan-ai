#!/usr/bin/env python3
"""Static evals for qc-gates and the six reviewer agents. Exit 0 = all pass."""
import os, re, sys

import yaml

H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, "..", "plugins", "dolan-ai")
AGENTS = ["red-team", "significance-reviewer", "evidence-reviewer", "source-fidelity-reviewer", "visual-reviewer", "researcher"]
res = []


def read(*p):
    f = os.path.join(P, *p)
    return open(f, encoding="utf-8").read() if os.path.isfile(f) else ""


for a in AGENTS:
    t = read("agents", a + ".md")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", t, re.S)
    fm = yaml.safe_load(m.group(1)) if m else {}
    head = m.group(1) if m else ""
    res.append((f"{a}: frontmatter", bool(m) and fm.get("name") == a and fm.get("model") and fm.get("tools")))
    res.append((f"{a}: description is a block scalar", bool(re.search(r"^description: \|", head, re.M))))
    blind = a == "researcher" or re.search(r"\bblind\b|not told|do not receive|You are not shown", t, re.I)
    res.append((f"{a}: works blind", bool(blind)))
    res.append((f"{a}: has an output shape", "```" in (m.group(2) if m else "")))
rt = read("agents", "red-team.md")
res.append(("red-team never scores", "You do not score" in rt and "never scores" in rt))
qc = read("skills", "qc-gates", "SKILL.md")
res.append(("qc-gates exists", bool(qc)))
res.append(("qc-gates routes to every reviewer", all(a in qc for a in AGENTS[:5])))
for kind in ("Phone app", "Trainer, simulator, or game", "Paper model or map"):
    res.append((f"qc-gates names the gates for: {kind}", f"| {kind}" in qc))
res.append(("qc-gates saves a gate report", "A gate that leaves no artifact did not run" in qc and "SAVED" in qc))
res.append(("qc-gates decomposes counted claims", "one row per item" in qc))
res.append(("qc-gates keeps scratch out", "Scratch gets nothing" in qc))
res.append(("qc-gates never passes the reasoning", "Never pass them the drafting reasoning" in qc))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
