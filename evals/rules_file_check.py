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
res.append(("skill reads the standards", "../../STANDARDS.md" in sk))
res.append(("skill archives the rules file before any edit", "Before any edit to the rules file" in sk and "_archive" in sk))
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
