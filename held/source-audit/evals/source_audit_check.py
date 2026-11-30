#!/usr/bin/env python3
"""Deterministic evals for the source-audit skill: the report checker on golden and broken reports, single rules
on small reports, the finding scaffold (template, draft build, final build, renumbering, the gate record, reported
before, refusals), the built report passing the checker against its source, and the skill's wiring (Gate 0 then
Gate 1, the standard, the verbatim extract, the house steps). Exit 0 = all pass. Written before the skill."""
import glob, json, os, re, shutil, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "source-audit")
CHECK = os.path.join(SK, "scripts", "audit_check.py")
SCAF = os.path.join(SK, "scripts", "finding_scaffold.py")
IN = os.path.join(H, "source-audit", "inputs")
COOK = os.path.join(IN, "cookbook.md")
HAND = os.path.join(IN, "handbook.md")
res = []


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, os.path.basename(script) + " missing", "")
    return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, encoding="utf-8")


def check(path, *a):
    return run(CHECK, path, *a)


def has(r, *needles):
    out = (r.stdout + r.stderr).lower()
    missing = [n for n in needles if n.lower() not in out]
    if missing:
        print("  not found:", missing)
    return not missing


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


TMP = tempfile.mkdtemp()


def body(text, *a, record=True):
    p = os.path.join(TMP, "report.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    if record:
        with open(os.path.join(TMP, "report gate record.md"), "w", encoding="utf-8") as f:
            f.write("# Gate record\n\nGate 0: 1 drafted, 1 survives.\nGate 1: 1 claim, 1 SUBSTANTIVE.\n")
    else:
        try:
            os.unlink(os.path.join(TMP, "report gate record.md"))
        except FileNotFoundError:
            pass
    return check(p, *a)


HEAD = """# Source audit: Cedar Lake Rowing Club Member Handbook

Source: Cedar Lake Rowing Club Member Handbook, adopted January 2026
Audited: 30 Nov 26
Scope: every statement on dues, compared across all sections
Searched:
- handbook.md, all sections, read as printed
Fixes: not requested
Gate record: report gate record.md

## Findings

"""
F1 = """1. Sections 3 and 9 give two amounts for adult annual dues.
   One place: "3.1 Annual dues are $120 for adult members, due March 1." (section 3, rule 3.1)
   The other: "9.2 Members pay $150 in annual dues by January 31 to keep a boathouse key." (section 9, rule 9.2)
   Which is right: not stated
   Consequence: an adult member cannot tell which amount to pay.
"""


def rep(findings=F1, head=HEAD):
    return head + findings


# 1. Golden reports pass against their sources
r = check(os.path.join(IN, "cookbook_good.md"), "--source", COOK)
res.append(("cookbook_good passes against the cookbook with 2 findings, 1 counted", r.returncode == 0 and has(r, "2 findings", "1 counted")))
r = check(os.path.join(IN, "handbook_good.md"), "--source", HAND)
res.append(("handbook_good passes against the handbook with 1 finding", r.returncode == 0 and has(r, "1 finding")))

r = body(rep(F1.replace("One place:", "End 1:")))
res.append(("the old End 1 label fails, the plain labels are One place and The other", r.returncode == 1 and has(r, "one place")))
r = body(rep() + "\n## Checked with no error\n\n- Rule 3.2 junior dues, $40, appears once.\n")
res.append(("a final report with a Checked with no error part passes and counts its lines", r.returncode == 0 and has(r, "1 clean")))
r = body(rep())
res.append(("a final report with no Checked with no error part warns", r.returncode == 0 and has(r, "checked with no error")))
r = body(rep(head=HEAD.replace("Scope:", "Scope: every statement on dues, because the user could not be asked so I assumed no fixes, compared")))
res.append(("a Scope line that explains or carries an assumption warns to move it to Assumed", r.returncode == 0 and has(r, "assumed")))

# 2. The broken report fails for every stated reason
r = check(os.path.join(IN, "bad_report.md"), "--source", COOK)
res.append(("bad_report fails on the header: no Audited date, no Scope, no Gate record", r.returncode == 1 and has(r, "audited", "scope", "gate record")))
res.append(("bad_report fails on numbering: F-1 and a gap from 2 to 4", has(r, "plain numbering", "sequence")))
res.append(("bad_report fails on severity words: CRITICAL, Severity: low, clearly, careless", has(r, "critical", "severity", "clearly", "careless")))
res.append(("bad_report fails on a fix nobody asked for", has(r, "fix")))
res.append(("bad_report fails on a missing other end, a missing locator, and a missing Consequence", has(r, "the other", "locator", "consequence")))
res.append(("bad_report fails on a counted claim with no item rows", has(r, "counted claim")))
res.append(("bad_report fails on a quote not in the source (Apple Crumbles)", has(r, "apple crumbles")))
res.append(("bad_report fails on an absence proven only against a capture", has(r, "capture")))
res.append(("bad_report fails on a dash", has(r, "dash")))
lines = [l for l in r.stdout.splitlines() if l.strip()]
res.append(("checker output carries no semicolons", lines and not any(";" in l for l in lines)))

# 3. Single rules on small reports
res.append(("a minimal contradiction report passes", body(rep()).returncode == 0))
r = body(rep(), "--source", HAND)
res.append(("the minimal report passes against the handbook", r.returncode == 0))
r = body(rep(F1.replace("$150 in annual dues", "$160 in annual dues")), "--source", HAND)
res.append(("a quote changed by one number fails as not verbatim", r.returncode == 1 and has(r, "not found in the source")))
r = body(rep(F1.replace("(section 9, rule 9.2)", "")))
res.append(("a quote with no locator fails", r.returncode == 1 and has(r, "locator")))
r = body(rep(F1.replace("   Consequence: an adult member cannot tell which amount to pay.\n", "")))
res.append(("a finding with no Consequence fails", r.returncode == 1 and has(r, "consequence")))
r = body(rep(F1.replace("   Consequence: an adult member cannot tell which amount to pay.\n", "   Consequence: none\n")))
res.append(("a Consequence of none warns", r.returncode == 0 and has(r, "none")))
r = body(rep(F1.replace("1. Sections", "1. Major: Sections")))
res.append(("a severity label fails", r.returncode == 1 and has(r, "major")))
r = body(rep(F1.replace("1. Sections", "1. (High) Sections")))
res.append(("a High label in parentheses fails", r.returncode == 1 and has(r, "high")))
r = body(rep(F1.replace("cannot tell", "obviously cannot tell")))
res.append(("a characterizing adverb fails", r.returncode == 1 and has(r, "obviously")))
r = body(rep(F1 + "   Fix: change rule 9.2 to read $120.\n"))
res.append(("a Fix line with Fixes: not requested fails", r.returncode == 1 and has(r, "fix")))
r = body(rep(F1.replace("which amount to pay.", "which amount to pay. Rule 9.2 should read $120.")))
res.append(("should read in prose fails as a fix", r.returncode == 1 and has(r, "fix")))
r = body(rep(F1 + "   Fix: change rule 9.2 to read $120.\n", head=HEAD.replace("Fixes: not requested", "Fixes: requested")))
res.append(("a Fix line passes when fixes were requested", r.returncode == 0))
r = body(rep(F1.replace("1. Sections", "Finding 1: Sections")))
res.append(("Finding 1: numbering fails as not plain", r.returncode == 1 and has(r, "plain numbering")))
r = body(rep(F1 + "\n" + F1.replace("1. Sections", "3. Sections")))
res.append(("a numbering gap fails", r.returncode == 1 and has(r, "sequence")))
r = body(rep(F1.replace("1. Sections 3 and 9 give two amounts", "1. Sections 3 and 9 give two amounts; the dues differ")))
res.append(("a semicolon outside a quote fails", r.returncode == 1 and has(r, "semicolon")))
r = body(rep(F1.replace("Searched:", "Searched:").replace("The other: \"9.2 Members pay $150 in annual dues by January 31 to keep a boathouse key.\" (section 9, rule 9.2)", "The other: not found. Searched: handbook.md, read as printed")))
res.append(("an absence end with a rendered search set passes", r.returncode == 0))
r = body(rep(F1.replace("The other: \"9.2 Members pay $150 in annual dues by January 31 to keep a boathouse key.\" (section 9, rule 9.2)", "The other: not found")))
res.append(("an absence end with no search set fails", r.returncode == 1 and has(r, "searched")))
r = body(rep(F1.replace("1. Sections 3 and 9 give two amounts for adult annual dues.", "1. 3 of the 9 rules on dues disagree.")))
res.append(("a counted claim with no Count line and no item rows fails", r.returncode == 1 and has(r, "counted claim")))
COUNTED = """1. Section 3 lists 3 dues rules.
   One place: "## Section 3. Dues" (section 3, heading)
   The other: the rules under the heading (section 3, rules 3.1 to 3.3)
   Count: 3 rules. Items below.
   Consequence: a member reads three rules on dues.

   Items, finding 1:

   | No. | Item | Where |
   |---|---|---|
   | 1 | "3.1 Annual dues are $120 for adult members, due March 1." | rule 3.1 |
   | 2 | "3.2 Junior dues are $40, due March 1." | rule 3.2 |
   | 3 | "3.3 A member who has not paid by the due date may not take out a club boat." | rule 3.3 |
"""
r = body(rep(COUNTED), "--source", HAND)
res.append(("a counted claim with a Count line and matching item rows passes against the source", r.returncode == 0 and has(r, "1 counted")))
r = body(rep(COUNTED.replace("   | 3 | \"3.3 A member who has not paid by the due date may not take out a club boat.\" | rule 3.3 |\n", "")))
res.append(("item rows that do not match the Count line fail", r.returncode == 1 and has(r, "rows")))
r = body(rep(COUNTED.replace("rule 3.2 |", " |")))
res.append(("an item row with no Where fails", r.returncode == 1 and has(r, "where")))
r = body(rep(COUNTED.replace("Count: 3 rules", "Count: 4 rules").replace("lists 3 dues", "lists 4 dues")))
res.append(("a Count of 4 over 3 rows fails", r.returncode == 1 and has(r, "rows")))
r = body(rep(F1.replace("for adult annual dues.", "for adult annual dues, 375 degrees apart and 2 weeks late.")))
res.append(("measures (degrees, weeks) and a two way contradiction are not counted claims", r.returncode == 0))
r = body(rep(), record=False)
res.append(("a final report whose gate record file is missing fails", r.returncode == 1 and has(r, "gate record")))
r = body(rep(head=HEAD.replace("Status: gates run\nGate record: report gate record.md\n", "Status: draft for the gates\n")), "--draft", record=False)
res.append(("a draft passes with --draft and no gate record", r.returncode == 0 and has(r, "draft")))
r = body(rep(head=HEAD.replace("Status: gates run\nGate record: report gate record.md\n", "Status: draft for the gates\n")), record=False)
res.append(("a draft checked as final fails on the gate record", r.returncode == 1 and has(r, "gate record")))
r = body(rep(head=HEAD.replace("Audited: 30 Nov 26", "Audited: November 30")))
res.append(("an Audited date not in DD Mon YY form fails", r.returncode == 1 and has(r, "dd mon yy")))
r = body(rep(), "--label")
res.append(("--label fails a report with no label line", r.returncode == 1 and has(r, "drafted with ai assistance")))
r = body("Drafted with AI assistance (Dolan AI). The author owns the words.\n\n" + rep(), "--label")
res.append(("--label passes a report with the label line", r.returncode == 0))
r = body(rep(F1.replace("   Which is right: not stated\n", "")))
res.append(("two quoted ends with no Which is right line warns and passes", r.returncode == 0 and has(r, "which is right")))

# 4. The finding scaffold
r = run(SCAF, "template")
try:
    tj = json.loads(r.stdout)
    ok = all(k in tj for k in ("source", "audited", "kind", "scope", "searched", "fixes_requested", "findings"))
except Exception:
    ok = False
res.append(("template prints a JSON skeleton with every header field", r.returncode == 0 and ok))
out = os.path.join(TMP, "Willow Lane audit.md")
r = run(SCAF, "build", os.path.join(IN, "findings_draft.json"), "--out", out, "--draft")
d = read(out)
res.append(("build --draft renders every drafted finding numbered 1 to 4 with no gate record", r.returncode == 0 and all(f"\n{n}. " in d for n in range(1, 5)) and "Gate record:" not in d and "draft" in d.lower()))
r2 = check(out, "--draft", "--source", COOK)
res.append(("the draft build passes the checker with --draft against the cookbook", r2.returncode == 0))
r = run(SCAF, "build", os.path.join(IN, "findings_draft.json"), "--out", out)
res.append(("a final build of findings that have not been through the gates is refused", r.returncode == 1 and has(r, "gates")))
r = run(SCAF, "build", os.path.join(IN, "findings.json"), "--out", out)
d = read(out)
gr = read(os.path.join(TMP, "Willow Lane audit gate record.md"))
res.append(("final build keeps the 2 survivors renumbered 1 and 2, drops the kill and the cut", r.returncode == 0 and "\n1. " in d and "\n2. " in d and "\n3. " not in d and "salt and pepper as one ingredient" not in d.lower() and "375" not in d))
res.append(("final build decomposes the counted finding into 9 item rows with a Count line", len(re.findall(r"^\s*\|\s*\d+\s*\|", d, re.M)) == 9 and "Count: 9" in d))
res.append(("final build renders the Checked with no error part and the Assumed line from the data", "## Checked with no error" in d and "Recipe 2: 5 stated, 5 listed" in d and "Assumed: no document governs the cookbook" in d))
res.append(("final build drops the process words: no Kind, no Status, no End 1", "Kind:" not in d and "Status:" not in d and "End 1" not in d and "One place:" in d and "The other:" in d))
res.append(("final build writes the gate record beside the report with the kill, the cut, and both gates", "Gate 0:" in gr and "Gate 1:" in gr and "KILL" in gr.upper() and "baseline" in gr and "REACHING" in gr and "Gate record: Willow Lane audit gate record.md" in d))
r2 = check(out, "--source", COOK)
res.append(("the final build passes the checker against the cookbook", r2.returncode == 0 and has(r2, "2 findings", "1 counted")))
r = run(SCAF, "build", os.path.join(IN, "findings.json"), "--out", out, "--previous", os.path.join(IN, "previous.json"))
d = read(out)
res.append(("--previous moves a repeat finding to Reported before with its first date and renumbers the rest", r.returncode == 0 and "## Reported before" in d and "23 Nov 26" in d and "\n2. " not in d and "\n1. " in d))
dj = json.load(open(os.path.join(IN, "findings.json"), encoding="utf-8"))
dj["findings"][0]["status"] = "demote"
dp = os.path.join(TMP, "demote.json")
json.dump(dj, open(dp, "w", encoding="utf-8"))
r = run(SCAF, "build", dp, "--out", out)
d = read(out)
res.append(("a DEMOTE stays visible to the owner under Also true, held, with both ends quoted, and is not numbered", r.returncode == 0 and "## Also true, held for the next revision" in d and '"Ingredients (5)" (page 4, recipe 2, header) Against "Salt and pepper"' in d and "\n3. " not in d and has(r, "1 held")))
res.append(("the held build passes the checker against the cookbook", check(out, "--source", COOK).returncode == 0))
r = body(rep(F1.replace("The other: \"9.2 Members pay $150 in annual dues by January 31 to keep a boathouse key.\" (section 9, rule 9.2)", "The other: not found (sections 1 to 9)")))
res.append(("an absence end with only a place passes when the header search set was all read as printed", r.returncode == 0))
r = body(rep(F1.replace("The other: \"9.2 Members pay $150 in annual dues by January 31 to keep a boathouse key.\" (section 9, rule 9.2)", "The other: not found (sections 1 to 9)"), head=HEAD.replace("read as printed", "text capture")))
res.append(("the same absence end fails when the header search set includes a capture", r.returncode == 1 and has(r, "searched")))
r = run(SCAF, "build", os.path.join(IN, "fix_unrequested.json"), "--out", out)
res.append(("a fix in the data with fixes not requested is refused", r.returncode == 1 and has(r, "fix")))
r = run(SCAF, "build", os.path.join(IN, "count_mismatch.json"), "--out", out)
res.append(("a count whose n differs from its item rows is refused", r.returncode == 1 and has(r, "rows")))
r = run(SCAF, "build", os.path.join(IN, "findings.json"), "--out", out)
lines = [l for l in r.stdout.splitlines() if l.strip()]
res.append(("scaffold output carries no semicolons", lines and not any(";" in l for l in lines)))

# 5. The skill's wiring
sk = read(os.path.join(SK, "SKILL.md"))
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
meta = (fm or {}).get("metadata", {}) or {}
res.append(("frontmatter: name source-audit, version 0.2.0", (fm or {}).get("name") == "source-audit" and str(meta.get("version")) == "0.2.0"))
res.append(("SKILL.md under 500 lines", 0 < len(sk.splitlines()) < 500))
for h in ("## Standards", "## Your own material", "## What the method stands on", "## Before you draft", "## Workflow", "## Rules", "## Scripts", "## Sources"):
    res.append((f"SKILL.md has {h}", h in sk))
res.append(("standards paragraph points to STANDARDS.md and thirteen standards", "../../STANDARDS.md" in sk and "thirteen standards" in sk))
res.append(("reads Overrides/source-audit.md first and says what it changed", "Overrides/source-audit.md" in sk and "one line" in sk))
res.append(("reads Reference/Exemplars/source-audit/ before the plugin's exemplar", "Reference/Exemplars/source-audit/" in sk))
res.append(("searches INDEX.md first", "INDEX.md" in sk))
res.append(("checks the AI policy line", "AI policy" in sk))
res.append(("save gate: 00 Inbox and save_product.py --move", "00 Inbox" in sk and "save_product.py" in sk and "--move" in sk and "_archive" in sk))
res.append(("labeling line", "Drafted with AI assistance (Dolan AI). The author owns the words." in sk and "ask once" in sk.lower()))
res.append(("script calls are paths from the skill folder with python3", "python3 <this skill's folder>/scripts/audit_check.py" in sk and "python3 <this skill's folder>/scripts/finding_scaffold.py" in sk and not re.search(r"(?<![\w/])python (?!3)", sk)))
g0, g1 = sk.find("significance-reviewer"), sk.find("evidence-reviewer")
res.append(("runs Gate 0 significance-reviewer, then Gate 1 evidence-reviewer, in the workflow", 0 < g0 < g1 and "Gate 0" in sk and "Gate 1" in sk))
res.append(("reviewers are blind: the findings and the sources only", re.search(r"blind", sk, re.I) is not None and re.search(r"sources only|and the sources", sk, re.I) is not None))
res.append(("never fixes a source silently", re.search(r"never fix(ed)? (it )?silently|never .{0,30}silently", sk, re.I) is not None))
res.append(("absence is proven against the rendered source", re.search(r"rendered", sk) is not None and "capture" in sk))
res.append(("counted claims are decomposed one row per item", re.search(r"one row per item", sk, re.I) is not None))
res.append(("no severity labels and no fixes unless asked", re.search(r"no severity", sk, re.I) is not None and re.search(r"unless the user asks|unless asked", sk, re.I) is not None))
res.append(("four rules: assume it already failed", "Assume it already failed" in sk))
res.append(("the data file is rebuilt, never patched", re.search(r"never patch", sk, re.I) is not None))
res.append(("a working state folder is an underscore folder", re.search(r"`_source-audit/", sk) is not None))
std = read(os.path.join(SK, "references", "standard.md"))
res.append(("standard has the finding table", "| Finding | Source | What the tool does |" in std))
res.append(("standard says what the research changed", "## What the research changed" in std))
res.append(("standard is numbered and sourced with URLs", re.search(r"^1\. ", std, re.M) is not None and len(re.findall(r"https?://", std)) >= 5))
res.append(("standard was chosen while the user was away, for review", "while" in std and "away" in std and "review" in std))
res.append(("standard stands on GAO's elements of a finding and the errata practice", "GAO" in std and "criteria" in std and "condition" in std and "errata" in std.lower()))
res.append(("a reference over 100 lines carries contents", all(("## Contents" in read(p)) for p in glob.glob(os.path.join(SK, "references", "*.md")) if len(read(p).splitlines()) > 100)))
gao = read(os.path.join(SK, "references", "gao-findings.md"))
res.append(("GAO extract ships verbatim with its public domain basis", "8.125 Condition: Condition is a situation that exists. The condition is determined and documented during the audit." in gao and "not subject to copyright protection" in gao))
for p in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    t = read(p)
    rel = os.path.relpath(p, SK)
    if "—" in t or "–" in t:
        res.append((f"no em or en dash in {rel}", False))
shutil.rmtree(TMP, ignore_errors=True)
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
