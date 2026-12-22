#!/usr/bin/env python3
"""add-exemplar harness: the scrub check passes a clean pattern and the plugin's own example, catches every
planted name and identifier in a dirty one (a name after an honorific, after Dear, under a closing, on the
Approved by line, an email, a phone number, a street address, a long ID number, and a blocked sentence), never
reads a placeholder or a generic salutation as a name, exempts a Dropped line, prints no semicolon, and the
skill carries the house steps. Fixtures are fictional, on a community garden plot and a school bake sale.
Usage: python evals/add_exemplar_check.py      Exit 0 = all pass."""
import glob, json, os, re, subprocess, sys, tempfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "plugins", "dolan-ai", "skills", "add-exemplar")
SC = os.path.join(SK, "scripts", "scrub_check.py")
EV = os.path.join(ROOT, "evals", "add-exemplar")
fails, n = [], 0


def ok(c, m):
    global n
    n += 1
    if not c:
        fails.append(m)


def done():
    print("ADD EXEMPLAR CHECK: %d items" % n)
    for f in fails:
        print("  FAIL ", f)
    print("-> %d of %d pass" % (n - len(fails), n))
    sys.exit(1 if fails else 0)


need = [os.path.join(SK, "SKILL.md"), SC, os.path.join(SK, "scripts", "common_checks.py"), os.path.join(SK, "references", "example.md")]
for p in need:
    ok(os.path.isfile(p), os.path.relpath(p, ROOT) + " is missing")
if fails:
    done()


def run(path):
    r = subprocess.run([sys.executable, SC, path], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def body(text):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
    r = run(f.name)
    os.unlink(f.name)
    return r


# the scrub check
code, out = run(os.path.join(EV, "inputs", "clean-pattern.md"))
ok(code == 0 and "clean" in out, "the clean pattern must pass:\n" + out)
code, out = run(os.path.join(EV, "inputs", "dirty-pattern.md"))
ok(code == 1, "the dirty pattern must exit 1")
for key, what in (("Pemberton", "a name after an honorific"), ("Rosalind", "a name after Dear"),
                  ("Larkspur", "a name under a closing"), ("Approved by", "a name on the Approved by line"),
                  ("email", "an email address"), ("phone", "a phone number"), ("street address", "a street address"),
                  ("ID number", "a long ID number"), ("divorce", "the blocked family sentence")):
    ok(key in out, "the dirty pattern must name " + what + ":\n" + out)
ok(";" not in out, "scrub_check.py output carries a semicolon")
code, out = run(os.path.join(SK, "references", "example.md"))
ok(code == 0, "the plugin's own example must pass its own scrub check:\n" + out)

code, out = body("<PERSON> led the cleanup. Ms. <LAST> counted the bags. Dear Selection Committee, thank you.\n"
                 "Sincerely,\n<PERSON>\nApproved by: the parks coordinator\n")
ok(code == 0, "placeholders and generic salutations must not read as names:\n" + out)
code, out = body("- Dropped: one paragraph on a health matter.\n")
ok(code == 0, "a Dropped line must be exempt from the blocked content scan:\n" + out)
code, out = body("<PERSON> came back the week after surgery.\n")
ok(code == 1 and "blocked" in out, "a health detail outside a Dropped line must fail")
code, out = body("Dear Hiring Manager,\nCall the front desk at 555-010-2020.\n")
ok(code == 1 and "phone" in out, "a phone number must fail even with a generic salutation")
code, out = body("Approved by: Hiring Manager Dana Whitfield\n")
ok(code == 1 and "Approved by" in out, "an Approved by line must name a role starting with the, a, or a placeholder")

# the misses the blind review found, each one caught
for label, text, key in (
        ("a Source line naming a person", "Source: the letter Dana Whitfield kept in 02 Projects/Bake Sale\n", "Source"),
        ("a Source line with a possessive name", "Source: Dana's copy in 02 Projects/Bake Sale\n", "Source"),
        ("a signature after a blank line", "Thank you for your Saturday.\nBest wishes,\n\nTheo Larkspur\n", "closing"),
        ("Warm regards", "Warm regards,\nTheo Larkspur\n", "closing"),
        ("an untitled name after a verb", "<PERSON> trained with Maria Okonkwo for six weeks.\n", "Okonkwo"),
        ("a name beside a role on Approved by", "Approved by: the director, Dana Whitfield\n", "Whitfield"),
        ("a name before a verb", "Dana Whitfield said the tables were ready.\n", "Whitfield"),
        ("an injury", "<PERSON> ran the stand despite an ankle injury.\n", "blocked"),
        ("alcohol", "<PERSON> stopped drinking alcohol last year.\n", "blocked"),
        ("counseling", "<PERSON> left early for counseling.\n", "blocked")):
    code, out = body(text)
    ok(code == 1 and key in out, "the scrub check must catch " + label + ":\n" + out)
for label, text in (
        ("numbered placeholders", "<PERSON 1> counted the bags and <PERSON 2> carried them to the curb.\n"),
        ("a folder path on the Source line", "Source: the user's copy in 02 Projects/Garden Plot, never copied here\n"),
        ("a place in prose", "The cleanup met at Riverside Park on Saturday with the Parks Department.\n"),
        ("a custom label", "Approved by: <NEIGHBOR>\n<NEIGHBOR> raked the leaves.\n")):
    code, out = body(text)
    ok(code == 0, "the scrub check must pass " + label + ":\n" + out)

# the skill's text
sk = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read()
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
ok(fm.get("name") == "add-exemplar", "SKILL.md name is add-exemplar")
ok(str((fm.get("metadata") or {}).get("version")) == "0.3.0", "SKILL.md metadata.version is 0.3.0")
ok("../../STANDARDS.md" in sk and "thirteen standards" in sk, "SKILL.md reads STANDARDS.md and its thirteen standards")
ok("Overrides/add-exemplar.md" in sk and "what it changed" in sk, "reads Overrides/add-exemplar.md first and says what it changed")
ok("Reference/Exemplars/<tool>/" in sk, "reads and writes the tool's Reference/Exemplars folder")
ok("INDEX.md" in sk and "standard 11" in sk, "searches INDEX.md for an existing pattern (standard 11)")
ok(re.search(r"AI policy[^\n]*standard 13", sk), "checks the AI policy line before employer or school material (standard 13)")
ok('00 Inbox' in sk and re.search(r'save_product\.py <file> "Reference/Exemplars/<tool>" --move', sk), "builds in 00 Inbox and saves with save_product.py --move")
ok(re.search(r"no `_build/save_product\.py`[^\n]*dated name", sk), "a fallback save under a new dated name where save_product.py is absent")
ok("python3 <this skill's folder>/scripts/scrub_check.py" in sk, "the scrub check is called by path from the skill's folder")
ok("<PERSON>" in sk and "privacy-check" in sk and "conventions" in sk, "names become <PERSON> under the privacy-check convention")
ok("LEARNINGS.md" in sk, "points lessons at LEARNINGS.md")
ok("Label assisted work" in sk and "Drafted with AI assistance (Dolan AI). The author owns the words." in sk, "carries the labeling rule")
ok(re.search(r"Label assisted work[^\n]*(?:last line|footer)", sk) and "second line" not in sk, "the label goes at the foot of the pattern, never on the Source line")
ok(re.search(r"[Aa]sk me each time[^\n]*ask before each product", sk), "ask me each time means ask before each product")
ok(re.search(r"Working label", sk) and "<PERSON 1>" in sk and "<PERSON 2>" in sk, "uses the rules file's Working label and numbers people in one pattern")
ok(re.search(r"exits 0[^\n]*Source line[^\n]*capitalized word", sk), "after the scrub check passes, the Source line and every capitalized word are read")
ok(re.search(r"INDEX\.md[^\n]*\n?[^\n]*show[^\n]*stop[^\n]*new dated", sk), "on an INDEX hit, shows the filed pattern and asks to stop or file a new dated one")
ok("never replaced" in sk and "_archive" not in sk, "a filed pattern is never replaced or archived, as save_product.py refuses for Reference")
for h in ("# Exemplar:", "Source:", "Approved by:", "Use for:", "## Why it worked", "## Shape", "## Skeleton",
          "## Ask the user for", "## Check before it goes", "## Dropped"):
    ok(h in sk, "the pattern file template carries " + h)
ex = open(os.path.join(SK, "references", "example.md"), encoding="utf-8").read()
for h in ("# Exemplar:", "## Why it worked", "## Shape", "## Skeleton", "## Ask the user for", "## Check before it goes"):
    ok(h in ex, "the example carries " + h)
ok("<PERSON>" in ex, "the example works on <PERSON>")
skel = ex.split("## Skeleton", 1)[-1].split("\n## ", 1)[0]
ok(not re.search(r"\d", skel) and len(re.findall(r"\[[A-Z]", skel)) >= 8, "the example's skeleton carries blanks and no old number")
ok("Every old number becomes a blank" in sk, "old numbers never reach the skeleton")
ok("archive_rules.py" in sk and "on the user's yes" in sk, "the rules file pointer is written only on a yes, rules file archived first")
ok("becomes a blank. Parts of the same kind" in sk, "old conclusions become blanks, and like parts become one general paragraph")
ok("holds private details, do not copy from it" in sk, "the Source line warns when the original holds private details")
ok(len(sk.splitlines()) <= 90, "SKILL.md stays at about a page")
for gone in ("aar", "security-check", "library/", "find_order"):
    ok(not re.search(r"(?<![\w-])" + re.escape(gone) + r"(?![\w-])", sk), "SKILL.md names a skill this repo does not carry: " + gone)

files = [os.path.join(SK, "SKILL.md")] + glob.glob(os.path.join(SK, "references", "*.md")) + glob.glob(os.path.join(SK, "scripts", "*.py"))
ok(not re.search(r"(?<![\w-])python (?=\S)", sk), "SKILL.md calls scripts with python3, never python")
for f in files:
    t = open(f, encoding="utf-8").read()
    ok(not re.search("[\u2013\u2014]", t), os.path.relpath(f, ROOT) + " carries an em or en dash")
for f in [os.path.join(SK, "SKILL.md")] + glob.glob(os.path.join(SK, "references", "*.md")):
    prose = "\n".join(l for l in open(f, encoding="utf-8").read().splitlines() if not l.lstrip().startswith(("|", "`", "    ")))
    prose = re.sub(r"`[^`]*`", "", prose)
    ok(";" not in prose, os.path.relpath(f, ROOT) + " carries a semicolon in prose")

cs = json.load(open(os.path.join(EV, "cases.json"), encoding="utf-8"))
ok(all(c.get("skills") == ["dolan-ai:add-exemplar"] for c in cs), "every case names dolan-ai:add-exemplar")
ok(all(c.get("id") and c.get("query") and c.get("expected_behavior") for c in cs), "every case has an id, a query, and expected behavior")
ok(sum(1 for c in cs if "grader" not in c) >= 3, "at least three judgment cases")
done()
