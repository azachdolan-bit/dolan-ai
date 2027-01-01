#!/usr/bin/env python3
"""Deterministic evals for the procedure skill: the procedure checker on golden and broken procedures, single
rules on small procedures, the readings worksheet, and the skill's wiring (the standard, the two verbatim
extracts, the house steps). Exit 0 = all pass. Written before the skill."""
import glob, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "procedure")
CHECK = os.path.join(SK, "scripts", "procedure_check.py")
IN = os.path.join(H, "procedure", "inputs")
res = []


def run(path, *a):
    if not os.path.exists(CHECK):
        return subprocess.CompletedProcess([], 9, "procedure_check.py missing", "")
    return subprocess.run([sys.executable, CHECK, path, *a], capture_output=True, text=True, encoding="utf-8")


def body(text, *a):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
    r = run(f.name, *a)
    os.unlink(f.name)
    return r


def has(r, *needles):
    out = r.stdout.lower()
    missing = [n for n in needles if n.lower() not in out]
    if missing:
        print("  not found:", missing)
    return not missing


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


HEAD = """# Opening the Tool Lending Shed

Procedure ID: SHED-01
Revision: 0
Date: December 3, 2026
Kind: standing
Review by: December 2027
Owner: Shed coordinator
Approved by: Garden club board (not yet approved)

## Purpose

Open the tool lending shed for Saturday lending.

## Scope

Use this procedure every Saturday at 8:45 a.m. before lending starts at 9 a.m.

## Responsibilities

- Volunteer on duty: steps 1 to 3.

## What you need

- The shed key in the lockbox by the gate.

## Steps

"""
TAIL = """
## Done when

- The shed door is open and the sign reads OPEN.

## Records

The volunteer on duty initials the Saturday sheet. The coordinator keeps the sheets for 12 months.
"""
OK_STEPS = "1. Unlock the shed door with the shed key.\n2. Prop the shed door open with the wooden wedge.\n3. Turn the sign on the door to OPEN.\n"


def proc(steps=OK_STEPS, head=HEAD, tail=TAIL):
    return head + steps + tail


# 1. The golden procedure passes and names its kind and step count
r = run(os.path.join(IN, "laptop_good.md"))
res.append(("laptop_good passes as a standing procedure with 13 steps", r.returncode == 0 and has(r, "standing", "13 steps")))

# 2. Broken procedures fail for the stated reasons
r = run(os.path.join(IN, "pool_bad.md"))
res.append(("pool_bad fails on the header: generic title, no Approved by, review past 24 months, a name as owner",
            r.returncode == 1 and has(r, "title", "approved by", "24 months", "name")))
res.append(("pool_bad fails on steps: not an imperative, two actions, condition after its action, vague words, semicolon",
            has(r, "imperative", "two actions", "condition after", "as needed", "approximately", "semicolon")))
res.append(("pool_bad fails on logic: unless, AND mixed with OR, and/or, a role not in Responsibilities, a step that does not exist",
            has(r, "unless", "and with or", "and/or", "gate attendant", "step 14")))
res.append(("pool_bad fails on callouts and numbering: a warning that gives an order, a caution with no step after it, out of sequence",
            has(r, "gives an order", "no step after", "sequence")))
res.append(("pool_bad fails on parts and references: no Done when, [2] cited and not listed, [1] listed and not cited, a code, a dash, a check with no failure path",
            has(r, "done when", "[2]", "[1]", "code", "dash", "fails")))
res.append(("pool_bad warns on background in Purpose and a Scope with no when", has(r, "background", "when")))
r = run(os.path.join(IN, "structure_bad.md"))
res.append(("structure_bad fails: date form, kind, parts missing and out of order, a numbering gap, a reference never cited",
            r.returncode == 1 and has(r, "month spelled out", "kind", "responsibilities", "records", "order", "sequence", "[1]")))

# 3. Single rules on small procedures
res.append(("a minimal procedure passes", body(proc()).returncode == 0))
r = body(proc(head=HEAD.replace("Kind: standing\nReview by: December 2027", "Kind: temporary")))
res.append(("a temporary procedure with no Expires line fails", r.returncode == 1 and has(r, "expires")))
r = body(proc(head=HEAD.replace("Kind: standing\nReview by: December 2027", "Kind: temporary\nExpires: when the new shed opens")))
res.append(("a temporary procedure with an Expires condition passes", r.returncode == 0 and has(r, "temporary")))
r = body(proc(head=HEAD.replace("Review by: December 2027", "Review by: June 2029")))
res.append(("a review date past 24 months fails", r.returncode == 1 and has(r, "24 months")))
r = body(proc(head=HEAD.replace("Review by: December 2027\n", "")))
res.append(("a standing procedure with no Review by fails", r.returncode == 1 and has(r, "review by")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n\nNOTE: The wedge is in the bucket.\n\nCAUTION: A door left unwedged can slam and crack the frame.\n\n2. Prop the shed door open with the wooden wedge.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("a NOTE ahead of a CAUTION at the same point fails", r.returncode == 1 and has(r, "note")))
r = body(proc(steps=OK_STEPS + "\nNOTE: The sign is two sided.\n"))
res.append(("a NOTE that ends the steps with no step after it fails", r.returncode == 1 and has(r, "no step after")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. IF the shed door sticks, lift the handle.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("an IF with no THEN fails", r.returncode == 1 and has(r, "then")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. If the shed door sticks, then lift the handle.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("a lowercase if warns to capitalize the logic words and passes", r.returncode == 0 and has(r, "capital")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Make sure the shed door stays open.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("make sure warns and passes", r.returncode == 0 and has(r, "make sure")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Clean the counter.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("a cleaning step with no standard warns", r.returncode == 0 and has(r, "standard")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Press and hold the light switch for 3 seconds.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("a known pair of verbs (press and hold) passes", r.returncode == 0))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Sweep and mop the shed floor.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("two verbs joined by and fail as two actions", r.returncode == 1 and has(r, "two actions")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Prop the shed door open with the wooden wedge. Turn on the shed light.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("two sentences of action in one step fail", r.returncode == 1 and has(r, "two actions")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Treasurer: Count the cash box.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("a role prefix not in Responsibilities fails, and a count with no failure path fails", r.returncode == 1 and has(r, "treasurer", "fails")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Count the cash box.\n3. IF the cash box holds less than $20, THEN text the shed coordinator.\n"))
res.append(("a count followed by an IF line passes", r.returncode == 0))
r = body(proc(steps=OK_STEPS.replace("Turn the sign", "Ask Ms. Ferreira to turn the sign")))
res.append(("a courtesy title and surname fails", r.returncode == 1 and has(r, "name")))
r = body(proc(steps=OK_STEPS + "4. Give the cash box to Jordan for the deposit.\n"))
res.append(("a first name in a step fails", r.returncode == 1 and has(r, "name")))
res.append(("an SSN shaped number fails", body(proc(steps=OK_STEPS + "4. Write 123-45-6789 on the sheet.\n")).returncode == 1))
r = body(proc(steps="1. Unlock the shed door with the shed key. [CONFIRM: which key]\n2. Prop the shed door open with the wooden wedge.\n3. Turn the sign on the door to OPEN.\n", head="[CONFIRM: the opening time]\n" + HEAD))
res.append(("open CONFIRM marks warn with their count and pass", r.returncode == 0 and has(r, "2 confirm mark")))
OQ_TAIL = TAIL + "\n## Open questions\n\n1. Which key opens the shed door?\n"
r = body(proc(tail=OQ_TAIL, steps=OK_STEPS.replace("with the shed key.", "with the shed key. [CONFIRM 1]")))
res.append(("an Open questions part at the end with a [CONFIRM 1] mark passes and counts the open question", r.returncode == 0 and has(r, "1 confirm mark")))
r = body(proc(tail=OQ_TAIL, steps=OK_STEPS.replace("with the shed key.", "with the shed key. [CONFIRM 2]")))
res.append(("a [CONFIRM n] mark with no question n fails", r.returncode == 1 and has(r, "confirm 2")))
r = body(proc(steps="".join(f"{i}. Turn the sign on the door to OPEN. [CONFIRM: sign {i}]\n" for i in range(1, 7))))
res.append(("more than five inline CONFIRM marks warns to number them in Open questions", r.returncode == 0 and has(r, "open questions part")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Water the plants as required.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("a vague term in a step fails", r.returncode == 1 and has(r, "as required")))
r = body(proc(tail=TAIL.replace("The shed door is open and the sign reads OPEN.", "The shed looks tidy enough.")))
res.append(("a judgment word in Done when fails", r.returncode == 1 and has(r, "enough")))
r = body(proc(tail=TAIL.replace("The coordinator keeps the sheets for 12 months.", "The coordinator files the sheets.")))
res.append(("Records with no retention warns", r.returncode == 0 and has(r, "how long")))
# Red team findings, 30 Nov 26: names, codes, failure paths, approval, and false fails on correct lines
r = body(proc(head=HEAD.replace("- Volunteer on duty: steps 1 to 3.", "- Volunteer on duty: steps 1 and 3.\n- Deshawn: step 2."),
              steps=OK_STEPS.replace("2. Prop", "2. Deshawn: Prop")))
res.append(("a name used as a role, in Responsibilities and as a prefix, fails", r.returncode == 1 and has(r, "deshawn", "name")))
r = body(proc(head=HEAD.replace("- Volunteer on duty: steps 1 to 3.", "- Volunteer on duty (Tanisha): steps 1 to 3.")))
res.append(("a name in parentheses beside a role fails", r.returncode == 1 and has(r, "tanisha")))
r = body(proc(head=HEAD.replace("Owner: Shed coordinator", "Owner: Tanisha")))
res.append(("a one word name as Owner fails", r.returncode == 1 and has(r, "owner")))
r = body(proc(steps=OK_STEPS + "4. Call the shed coordinator at 555-867-5309.\n"))
res.append(("a phone number fails", r.returncode == 1 and has(r, "phone")))
r = body(proc(steps=OK_STEPS + "4. Type 4271 on the alarm keypad.\n"))
res.append(("a code with no keyword beside the keypad fails", r.returncode == 1 and has(r, "code or password")))
r = body(proc(steps=OK_STEPS + "4. Log in to the shed tablet with the password latte2go.\n"))
res.append(("a password fails", r.returncode == 1 and has(r, "code or password")))
r = body(proc(steps=OK_STEPS + "4. Write zip code 22134 on the return label.\n"))
res.append(("a zip code passes", r.returncode == 0))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Check the hose reel for leaks.\n3. Turn the sign on the door to OPEN.\n",
              tail="\n## If something goes wrong\n\n- IF the power is out, THEN text the shed coordinator.\n" + TAIL))
res.append(("an If something goes wrong entry about something else does not excuse a check", r.returncode == 1 and has(r, "no path")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Check the hose reel for leaks.\n3. Turn the sign on the door to OPEN.\n",
              tail="\n## If something goes wrong\n\n- IF the hose reel leaks, THEN text the shed coordinator.\n" + TAIL))
res.append(("an If something goes wrong entry about the same thing answers the check", r.returncode == 0))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Open the tool cabinet.\n   a. Count the trowels in the bin.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("a check in a substep needs a failure path", r.returncode == 1 and has(r, "step 2a", "no path")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Count the trowels in the bin.\n\n| IF | THEN |\n|---|---|\n| fewer than 4 trowels are in the bin | write the count on the Saturday sheet |\n| 4 or more trowels are in the bin | GO TO step 3 |\n\n3. Turn the sign on the door to OPEN.\n"))
res.append(("an if-then table after a check passes", r.returncode == 0))
r = body(proc(steps=OK_STEPS.replace("3. Turn the sign on the door to OPEN.", "3. Turn on the three lights: the porch light, the shed light, and the path light.")))
res.append(("a step with a colon list passes", r.returncode == 0))
r = body(proc(steps=OK_STEPS + "4. Write the time when you open the door on the Saturday sheet.\n"))
res.append(("'the time when' is not read as a condition", r.returncode == 0))
r = body(proc(steps=OK_STEPS + "4. Put the empty pots in the Kelly green bin.\n"))
res.append(("a color word after a first name is not read as a person", r.returncode == 0))
r = body(proc(head=HEAD.replace("(not yet approved)", "(approved November 30, 2026)"), steps=OK_STEPS.replace("shed key.", "shed key. [CONFIRM: which key]")))
res.append(("approval claimed while a CONFIRM mark is open fails", r.returncode == 1 and has(r, "claims approval")))
r = body(proc(head=HEAD.replace("Approved by: Garden club board (not yet approved)", "Approved by: yes")))
res.append(("'Approved by: yes' fails", r.returncode == 1 and has(r, "approver")))
r = body(proc(steps=OK_STEPS + "4. Shed light off.\n"))
res.append(("a step with no verb fails as not an imperative", r.returncode == 1 and has(r, "imperative")))
r = body(proc(tail="\n## If something goes wrong\n\n- IF the lock sticks, THEN text the coordinator unless the board chair is there.\n" + TAIL))
res.append(("unless in If something goes wrong fails", r.returncode == 1 and has(r, "unless")))
r = body(proc(tail=TAIL.replace("The shed door is open and the sign reads OPEN.", "Everything is put away.")))
res.append(("'everything is put away' in Done when fails", r.returncode == 1 and has(r, "done when")))
r = body(proc(tail=TAIL.replace("The coordinator keeps the sheets for 12 months.", "The coordinator keeps the sheets.")))
res.append(("Records that says keeps with no duration warns", r.returncode == 0 and has(r, "how long")))
# Step logic from the three model blind test: references to steps that do not exist or to the step itself,
# a role given the wrong step, and steps after the one that ends the procedure
r = body(proc(steps=OK_STEPS.replace("with the wooden wedge.", "with the wooden wedge, as step 2 says.")))
res.append(("a step that refers to itself fails", r.returncode == 1 and has(r, "step 2 refers to itself")))
r = body(proc(head=HEAD.replace("steps 1 to 3.", "steps 1 to 5.")))
res.append(("Responsibilities naming a step that does not exist fails", r.returncode == 1 and has(r, "responsibilities", "step 5", "does not exist")))
r = body(proc(head=HEAD.replace("- Volunteer on duty: steps 1 to 3.", "- Volunteer on duty: steps 1 and 2.\n- Shed coordinator: step 4.")))
res.append(("Responsibilities giving a role a step that does not exist fails", r.returncode == 1 and has(r, "step 4", "does not exist")))
r = body(proc(tail=TAIL.replace("The shed door is open and the sign reads OPEN.", "The shed door is open and step 9 is done.")))
res.append(("Done when naming a step that does not exist fails", r.returncode == 1 and has(r, "done when", "step 9", "does not exist")))
r = body(proc(head=HEAD.replace("- Volunteer on duty: steps 1 to 3.", "- Volunteer on duty: steps 1 and 3.\n- Shed coordinator: step 3."),
              steps=OK_STEPS.replace("2. Prop", "2. Shed coordinator: Prop")))
res.append(("a role prefix on a step Responsibilities gives another number warns", has(r, "step 2", "shed coordinator", "responsibilities gives")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. Lock up and leave.\n3. Turn the sign on the door to OPEN.\n"))
res.append(("a step after the step that ends the procedure warns", any("WARN" in l and "ends the procedure" in l for l in r.stdout.splitlines())))
r = body(proc(steps=OK_STEPS + "4. Lock up and leave.\n", head=HEAD.replace("steps 1 to 3.", "steps 1 to 4.")))
res.append(("an ending step that comes last draws no warning", "ends the procedure" not in r.stdout))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. IF the shed door is jammed, THEN close the shed for the day.\n3. Prop the shed door open with the wooden wedge.\n4. Turn the sign on the door to OPEN.\n", head=HEAD.replace("steps 1 to 3.", "steps 1 to 4.")))
res.append(("a step that ends the procedure on a condition, with steps after it and no STOP, warns", has(r, "step 2", "ends the procedure", "stop")))
r = body(proc(steps="1. Unlock the shed door with the shed key.\n2. IF the shed door is jammed, THEN close the shed for the day AND STOP.\n3. Prop the shed door open with the wooden wedge.\n4. Turn the sign on the door to OPEN.\n", head=HEAD.replace("steps 1 to 3.", "steps 1 to 4.")))
res.append(("the same step with STOP draws no warning", "ends the procedure" not in r.stdout))

ex = read(os.path.join(SK, "references", "exemplar.md"))
lifted =re.search(r"<!-- lifted -->\s*\n(.+?)\n", ex)
if lifted:
    r = body(proc(steps=OK_STEPS + "4. " + re.sub(r"^\s*\d+\.\s*", "", lifted.group(1).strip()) + "\n"))
    res.append(("a step lifted from the exemplar fails", r.returncode == 1 and has(r, "lifted")))
else:
    res.append(("the exemplar marks a line the checker treats as lifted", False))
r = run(os.path.join(IN, "laptop_good.md"), "--readings")
res.append(("--readings lists every step for the inconvenient reading pass", r.returncode == 0 and all(f"step {n}" in r.stdout.lower() for n in range(1, 14)) and has(r, "inconvenient")))
lines = []
for f in ("pool_bad.md", "structure_bad.md"):
    lines += [l for l in run(os.path.join(IN, f)).stdout.splitlines() if l.strip()]
res.append(("checker output carries no semicolons", lines and not any(";" in l for l in lines)))

# 4. The skill's wiring
sk = read(os.path.join(SK, "SKILL.md"))
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
meta = (fm or {}).get("metadata", {}) or {}
res.append(("frontmatter: name procedure, version 0.2.0, signed tier", (fm or {}).get("name") == "procedure" and str(meta.get("version")) == "0.2.0" and meta.get("tier") == "signed"))
res.append(("SKILL.md under 500 lines", 0 < len(sk.splitlines()) < 500))
for h in ("## Standards", "## Your own material", "## What the method stands on", "## Before you draft", "## Workflow", "## Rules", "## Scripts", "## Sources"):
    res.append((f"SKILL.md has {h}", h in sk))
res.append(("standards paragraph points to STANDARDS.md and thirteen standards", "../../STANDARDS.md" in sk and "thirteen standards" in sk))
res.append(("reads Overrides/procedure.md first and says what it changed", "Overrides/procedure.md" in sk and "one line" in sk))
res.append(("reads Reference/Exemplars/procedure/ before the plugin's exemplar", "Reference/Exemplars/procedure/" in sk))
res.append(("searches INDEX.md first", "INDEX.md" in sk))
res.append(("checks the AI policy line", "AI policy" in sk))
res.append(("save gate: 00 Inbox and save_product.py --move", "00 Inbox" in sk and "save_product.py" in sk and "--move" in sk and "_archive" in sk))
res.append(("labeling line, and ask me each time means ask before each product", "Drafted with AI assistance (Dolan AI). The author owns the words." in sk and "ask before each product, and the answer covers that product only" in sk.lower()))
res.append(("script calls are paths from the skill folder with python3", "python3 <this skill's folder>/scripts/procedure_check.py" in sk and not re.search(r"(?<![\w/])python (?!3)", sk)))
res.append(("runs the precision check from qc-gates with --directive", "../qc-gates/scripts/precision_check.py" in sk and "--directive" in sk))
res.append(("four rules: assume it already failed, red team", "Assume it already failed" in sk and "red-team" in sk))
res.append(("the inconvenient reading pass is a step", re.search(r"most inconvenient compliant", sk, re.I) is not None and "--readings" in sk))
res.append(("another person is a role, never a name, and no codes", "<PERSON>" in sk and "substitute.py" in sk and re.search(r"\bcode", sk, re.I) is not None))
own = sk.split("## Your own material", 1)[-1].split("\n## ", 1)[0]
res.append(("Your own material: the exemplar is located first and read only after the fact list is confirmed", re.search(r"(?i)located first", own) is not None and re.search(r"(?i)read only after the (numbered )?fact list is confirmed", own) is not None))
wf = sk.split("## Workflow", 1)[-1].split("\n## ", 1)[0]
steps = re.findall(r"^- \[ \] (\d+)\. (.+)$", wf, re.M)
conf = next((int(n) for n, t in steps if re.search(r"(?i)fact list", t) and re.search(r"(?i)confirms", t)), None)
exr = next((int(n) for n, t in steps if re.match(r"(?i)read the exemplar", t)), None)
res.append(("workflow: reading the exemplar is its own numbered step, right after the fact list is confirmed", conf is not None and exr == conf + 1 and not any(re.search(r"(?i)exemplar", t) for n, t in steps if int(n) == conf)))
res.append(("workflow: no step before the fact confirmation reads the exemplar", conf is not None and not any(re.search(r"(?i)read.*exemplar", t) for n, t in steps if int(n) < conf)))
res.append(("someone other than the writer follows it once", re.search(r"someone who did not write", sk, re.I) is not None))

std = read(os.path.join(SK, "references", "standard.md"))
res.append(("standard has the finding table", "| Finding | Source | What the tool does |" in std))
res.append(("standard says what the research changed", "## What the research changed" in std))
res.append(("standard is numbered and sourced with URLs", re.search(r"^1\. ", std, re.M) is not None and len(re.findall(r"https?://", std)) >= 4))
res.append(("standard was chosen while the user was away, for review", "while" in std and "away" in std and "review" in std))
res.append(("standard stands on EPA QA/G-6 and the plain language guidelines", "QA/G-6" in std and "Federal Plain Language Guidelines" in std))
res.append(("a reference over 100 lines carries contents", all(("## Contents" in read(p)) for p in glob.glob(os.path.join(SK, "references", "*.md")) if len(read(p).splitlines()) > 100)))
pl = read(os.path.join(SK, "references", "plain-language.md"))
res.append(("plain language extract ships verbatim with its public domain basis", "Present the steps chronologically, in the order your user and your agency will follow them." in pl and "public domain" in pl.lower()))
ep = read(os.path.join(SK, "references", "epa-sop.md"))
res.append(("EPA extract ships verbatim with its public domain basis", "The active voice and present verb tense should be used." in ep and "public domain" in ep.lower()))
for p in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    t = read(p)
    rel = os.path.relpath(p, SK)
    if "—" in t or "–" in t:
        res.append((f"no em or en dash in {rel}", False))
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
