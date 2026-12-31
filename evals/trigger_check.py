#!/usr/bin/env python3
"""Trigger check: one owner for each thing a user says, and descriptions short enough to survive the skill list.

Claude picks a skill by its description. Claude Code gives the whole list about 1 percent of the context window
and drops descriptions past that (code.claude.com/docs/en/skills, read 15 Dec 26), so each description opens
with the user's words and stays short. Fails when:
- a description is over EACH characters, or all of them together are over TOTAL
- the first quoted phrase starts after character FIRST, or there are fewer than three quoted phrases
- two skills claim the same phrase, or one skill's phrase sits whole inside another skill's phrase
- a request in trigger/owners.json is not claimed by its owner, or is claimed by another skill
- a description or owners.json names a skill this plugin does not carry
- a skill has no row in README.md or no place in start's references/tools.md
Usage: python3 evals/trigger_check.py      Exit 0 = all pass."""
import glob
import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EACH, TOTAL, FIRST = 330, 13000, 45   # 12600 to 13000 on 22 Dec 26 for read-order. 12000 to 12600 on 21 Dec 26 for edit and email. TOTAL 11500 to 12000 on 16 Dec 26 for the four tools added in 0.8.0. The listing
# budget is 1 percent of the model's context window and drops the least used descriptions first (docs read 16 Dec 26)
fails, n = [], 0


def ok(c, m):
    global n
    n += 1
    if not c:
        fails.append(m)


def norm(p):
    return re.sub(r"[^a-z0-9' -]", "", p.lower()).strip()


def inside(a, b):
    return re.search(r"(?<![a-z0-9'-])" + re.escape(a) + r"(?![a-z0-9'-])", b) is not None


D = {}
for f in sorted(glob.glob(os.path.join(ROOT, "plugins", "dolan-ai", "skills", "*", "SKILL.md"))):
    fm = yaml.safe_load(open(f, encoding="utf-8").read().split("---")[1])
    D[fm["name"]] = " ".join(str(fm["description"]).split())
P = {s: [norm(x) for x in re.findall(r'"([^"]+)"', d)] for s, d in D.items()}

for s, d in D.items():
    ok(len(d) <= EACH, f"{s}: description is {len(d)} characters, limit {EACH}")
    ok(0 <= d.find('"') <= FIRST, f"{s}: the user's words start at character {d.find(chr(34))}, limit {FIRST}")
    ok(len(P[s]) >= 3, f"{s}: {len(P[s])} quoted phrases, at least 3")
    for other in re.findall(r", use ([a-z]+(?:-[a-z]+)*)[.,]", re.sub(r'"[^"]*"', "", d)):
        ok(other in D, f"{s}: sends the user to {other}, which this plugin does not carry")
total = sum(map(len, D.values()))
ok(total <= TOTAL, f"all descriptions: {total} characters, limit {TOTAL}")
readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
table = open(os.path.join(ROOT, "plugins", "dolan-ai", "skills", "start", "references", "tools.md"), encoding="utf-8").read()
table = " ".join(ln for ln in table.splitlines() if ln.startswith("| "))
for s in D:
    ok(f"| `{s}` |" in readme, f"{s}: no row in README.md")
    ok(s == "start" or re.search(r"(?<![a-z-])" + s + r"(?![a-z-])", table), f"{s}: not in start's table of tools (references/tools.md)")
names = sorted(D)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        for x in P[a]:
            for y in P[b]:
                ok(not (inside(x, y) or inside(y, x)), f'{a} and {b} both answer to "{x}" / "{y}"')
owners = json.load(open(os.path.join(ROOT, "evals", "trigger", "owners.json"), encoding="utf-8"))
for o in owners:
    req, own = norm(o["request"]), o["owner"]
    ok(own in D, f"owners.json: {own} is not in this plugin")
    claim = sorted(s for s in D if any(inside(p, req) for p in P[s]))
    ok(claim == [own], f'"{o["request"]}" belongs to {own}, claimed by {", ".join(claim) or "no skill"}')

print(f"TRIGGER CHECK: {len(D)} skills, {total} characters, {len(owners)} owned requests")
for f in fails:
    print("  FAIL ", f)
print(f"-> {n - len(fails)} of {n} pass")
sys.exit(1 if fails else 0)
