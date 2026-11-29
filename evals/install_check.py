#!/usr/bin/env python3
"""The checks the plugin installer and the skill authoring guidance apply, run here before any package ships.

Carried from an earlier plugin, where a real install failed with eight errors while five harnesses passed.
Added for Dolan AI from the plugin manifest reference and the skill authoring best practices, read 29 Nov 26:
reserved names, display name, no bin folder, no CLAUDE.md at the plugin root, SKILL.md body under 500 lines,
references one level deep, a table of contents in any reference over 100 lines, third person descriptions,
forward slashes in paths, and `claude plugin validate --strict` when the CLI is present.
Usage: python3 evals/install_check.py      Exit 0 = the package would install.
"""
import ast
import glob
import json
import os
import re
import shutil
import subprocess
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "dolan-ai"
DISPLAY = "Dolan AI"
P = os.path.join(ROOT, "plugins", NAME)
M = os.path.join(ROOT, ".claude-plugin", "marketplace.json")

PLUGIN_DESC_MAX = 500      # the installer refused 683 characters on an earlier plugin; 478 installed
DESC_MAX = 1024            # skill and agent description limit, skill authoring best practices
NAME_MAX = 64              # skill name limit, same source
BODY_MAX = 500             # SKILL.md body lines, same source
TOC_AT = 100               # a reference longer than this carries a table of contents, same source
XML = re.compile(r"</?[A-Za-z][A-Za-z0-9_-]*(?:\s[^>]*)?>")
XML_ALLOWED_IN_AGENT_DESC = {"example", "commentary"}
FIRST_PERSON = {"i", "i'm", "you", "your", "we", "let's", "let"}
WIN_PATH = re.compile(r"(?<![A-Za-z])[A-Za-z]:\\|\b[\w.-]+\\[\w.-]+\.(?:py|md|json|txt|sh)\b")

fails, checked = [], 0


def ok(cond, msg):
    global checked
    checked += 1
    if not cond:
        fails.append(msg)


def frontmatter(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError("no frontmatter block")
    return yaml.safe_load(m.group(1)), m.group(2)


def reserved(name):
    n = re.sub(r"[-_\s]+", "-", name.lower())
    if re.match(r"^(claude|anthropic|anthropics|cc-plugin)-", n) or n in {"claude", "anthropic", "anthropics", "claude-code", "claude-mods"}:
        return "error"
    if re.search(r"(^|-)(claude|anthropic|anthropics)(-|$)", n):
        return "warning"
    return ""


# 1. manifests
try:
    pj = json.load(open(os.path.join(P, ".claude-plugin", "plugin.json"), encoding="utf-8"))
except Exception as e:
    pj = {}
    ok(False, f"plugin.json: not valid JSON ({e})")
try:
    mj = json.load(open(M, encoding="utf-8"))
except Exception as e:
    mj = {"plugins": []}
    ok(False, f"marketplace.json: not valid JSON ({e})")
entry = next((p for p in mj.get("plugins", []) if p.get("name") == NAME), {})
ok(pj.get("name") == NAME, f"plugin.json: name is not {NAME}")
ok(not reserved(pj.get("name", "")), "plugin.json: name reads as one of Anthropic's own")
ok(pj.get("displayName") == DISPLAY, f"plugin.json: displayName is not {DISPLAY}")
ok(entry, f"marketplace.json: no entry named {NAME}")
ok(entry.get("displayName") == DISPLAY, f"marketplace.json: displayName is not {DISPLAY} (the entry overrides plugin.json)")
ok(entry.get("version") == pj.get("version"), f"version mismatch: plugin.json {pj.get('version')}, marketplace.json {entry.get('version')}")
ok(mj.get("metadata", {}).get("version") == pj.get("version"), "marketplace.json metadata version differs from plugin.json")
for who, d in (("plugin.json", pj.get("description", "")), ("marketplace.json", entry.get("description", ""))):
    ok(0 < len(d) <= PLUGIN_DESC_MAX, f"{who}: description is {len(d)} chars, limit {PLUGIN_DESC_MAX}")
ok(pj.get("license") == "Apache-2.0", "plugin.json: license is not Apache-2.0")

# 2. layout the apps refuse
ok(not os.path.exists(os.path.join(P, "bin")), "plugin has a bin folder: claude.ai and Cowork do not install it")
ok(not os.path.exists(os.path.join(P, "CLAUDE.md")), "plugin root has a CLAUDE.md: it is never loaded")
for f in ("LICENSE", "DISCLAIMER.md", "STANDARDS.md"):
    ok(os.path.isfile(os.path.join(P, f)), f"plugin root has no {f}")

# 3. skills
skills = sorted(glob.glob(os.path.join(P, "skills", "*", "SKILL.md")))
for f in skills:
    d = os.path.dirname(f)
    rel = "skills/" + os.path.basename(d)
    try:
        fm, body = frontmatter(f)
    except Exception as e:
        ok(False, f"{rel}: frontmatter {str(e).splitlines()[0][:70]}")
        continue
    nm = str(fm.get("name", ""))
    ok(nm == os.path.basename(d), f"{rel}: name '{nm}' does not match its directory")
    ok(re.fullmatch(r"[a-z0-9-]{1,%d}" % NAME_MAX, nm or "-" * 99), f"{rel}: name must be 1 to {NAME_MAX} lowercase letters, digits, hyphens")
    ok(not re.search(r"claude|anthropic", nm), f"{rel}: name contains a reserved word")
    desc = str(fm.get("description", "")).strip()
    ok(desc, f"{rel}: no description")
    ok(len(desc) <= DESC_MAX, f"{rel}: description is {len(desc)} chars, limit {DESC_MAX}")
    ok(not XML.findall(desc), f"{rel}: description contains XML tags")
    first = desc.split()[0].lower().strip(",.") if desc else ""
    ok(first not in FIRST_PERSON, f"{rel}: description is not in the third person (starts '{first}')")
    ok(body.count("\n") < BODY_MAX, f"{rel}: SKILL.md body is {body.count(chr(10))} lines, limit {BODY_MAX}")
    for g in glob.glob(os.path.join(d, "**", "*.md"), recursive=True):
        text = open(g, encoding="utf-8").read()
        r2 = os.path.relpath(g, P)
        for m in WIN_PATH.finditer(text):
            ok(False, f"{r2}: backslash path '{m.group(0)}' (use forward slashes)")
    refs = os.path.join(d, "references")
    if os.path.isdir(refs):
        ok(not [x for x in os.listdir(refs) if os.path.isdir(os.path.join(refs, x))], f"{rel}/references: nested folders (keep references one level deep)")
        for g in glob.glob(os.path.join(refs, "*.md")):
            lines = open(g, encoding="utf-8").read().splitlines()
            if len(lines) > TOC_AT:
                ok(any(re.match(r"^#+\s*(Contents|Table of contents)\b", x, re.I) for x in lines[:25]),
                   f"{os.path.relpath(g, P)}: {len(lines)} lines and no table of contents in the first 25")
    for g in glob.glob(os.path.join(d, "scripts", "*.py")):
        try:
            ast.parse(open(g, encoding="utf-8").read(), filename=g)
            ok(True, "")
        except SyntaxError as e:
            ok(False, f"{os.path.relpath(g, P)}: syntax error line {e.lineno} ({e.msg})")

# 4. agents
for f in sorted(glob.glob(os.path.join(P, "agents", "*.md"))):
    rel = "agents/" + os.path.basename(f)
    try:
        fm, _ = frontmatter(f)
    except Exception as e:
        ok(False, f"{rel}: frontmatter {str(e).splitlines()[0][:70]} (an <example> at column 1 reads as a YAML key; use 'description: |')")
        continue
    ok(fm.get("name") == os.path.basename(f)[:-3], f"{rel}: name does not match the file")
    desc = str(fm.get("description", ""))
    ok(0 < len(desc) <= DESC_MAX, f"{rel}: description is {len(desc)} chars, limit {DESC_MAX}")
    bad = {t.strip("</>").split()[0] for t in XML.findall(desc)} - XML_ALLOWED_IN_AGENT_DESC
    ok(not bad, f"{rel}: description contains unexpected XML tags {sorted(bad)[:3]}")

# 5. the authoritative check
cli = shutil.which("claude")
if cli:
    for target in (P, ROOT):
        r = subprocess.run([cli, "plugin", "validate", "--strict", target], capture_output=True, text=True)
        out = r.stdout + r.stderr
        if "only `claude -p" in out or "unknown command" in out.lower():
            print("  note: this claude CLI cannot run plugin validate here; run the check where it can")
            break
        ok(r.returncode == 0 and "Validation passed" in out and "Validation failed" not in out,
           f"claude plugin validate --strict {os.path.relpath(target, ROOT) or '.'}: " + (out.strip().splitlines() or ["no output"])[-1])
else:
    print("  note: claude CLI not found, claude plugin validate --strict was not run")

print(f"INSTALL CHECK: {checked} items, {len(skills)} skills, {len(glob.glob(os.path.join(P, 'agents', '*.md')))} agents")
for x in fails:
    print(f"  FAIL  {x}")
if not fails:
    print("  clean, the package would install")
print(f"-> {checked - len(fails)} of {checked} pass")
sys.exit(1 if fails else 0)
